"""
Cross-stack comparison engine.

Layer 1: collect each stack's analysis per persona.
Layer 2 (two-stack-deep): have Stack B review Stack A's output — finds blind spots.
"""

from personas import CLAUDE_ANALYST


SEVERITY_KEYWORDS = {
    "critical": ["critical", "severe", "hardcoded secret", "injection", "rce", "arbitrary code", "plaintext password", "exposed key"],
    "high":     ["high", "security", "vulnerability", "crash", "broken", "unsafe", "unhandled", "missing validation"],
    "medium":   ["medium", "warning", "deprecat", "should fix", "refactor", "improvement"],
    "low":      ["low", "minor", "style", "naming", "comment", "formatting", "nitpick"],
}

META_REVIEWER_PROMPT = """You are a senior code review auditor.
Another AI has already analyzed a piece of code. Your job is to audit THAT analysis — not the code directly.

1. What did the previous reviewer MISS that is actually important?
2. What did the previous reviewer OVERSTATE or get wrong?
3. Add any unique findings from your own perspective.
4. Rate the previous analysis quality: X/10 and briefly explain why.

Previous AI analysis to audit:
---
{analysis}
---

File: {filename}
Reviewer that produced the above: {reviewer_name}"""


def _score(text: str) -> dict[str, int]:
    t = text.lower()
    return {level: sum(1 for kw in kws if kw in t) for level, kws in SEVERITY_KEYWORDS.items()}


def compare_stacks(stack_results: dict) -> dict:
    """
    stack_results: {stack_name: {persona_name: analysis_text}}
    Returns a comparison dict.
    """
    all_scores = {}
    for stack, personas in stack_results.items():
        for persona, text in personas.items():
            all_scores[f"{stack}|{persona}"] = _score(text)

    if not all_scores:
        return {"stacks_run": [], "disagreements": [], "severity_table": {}}

    severity_table = {
        label: {k: v[label] for k, v in all_scores.items()}
        for label in SEVERITY_KEYWORDS
    }

    disagreements = []
    for level, counts in severity_table.items():
        vals = list(counts.values())
        if vals and max(vals) - min(vals) > 3:
            top = max(counts, key=counts.get)
            bot = min(counts, key=counts.get)
            disagreements.append(
                f"**{level.upper()}** severity: {top} found {counts[top]}, "
                f"{bot} found {counts[bot]} — large spread, review manually."
            )

    return {
        "stacks_run": list(stack_results.keys()),
        "severity_table": severity_table,
        "disagreements": disagreements,
    }


def meta_verify(stack_results: dict, available_stacks: list, filename: str) -> dict:
    """
    Two-stack-deep: each available stack reviews the Claude-persona output of the NEXT stack.
    Returns {"{reviewer} auditing {subject}": audit_text}
    """
    meta = {}
    stack_map = {s.name: s for s in available_stacks if s.is_available()}
    names = list(stack_results.keys())

    if len(names) < 2:
        return meta

    for i, subject_name in enumerate(names):
        reviewer_name = names[(i + 1) % len(names)]
        reviewer_stack = stack_map.get(reviewer_name)
        if not reviewer_stack:
            continue

        # Use the Claude-persona output as the primary analysis to audit
        subject_analysis = stack_results[subject_name].get("Claude", "")
        if not subject_analysis or subject_analysis.startswith("["):
            continue

        prompt = META_REVIEWER_PROMPT.format(
            analysis=subject_analysis,
            filename=filename,
            reviewer_name=subject_name,
        )

        key = f"{reviewer_name} auditing {subject_name}"
        print(f"    Meta: [{reviewer_name}] auditing [{subject_name}]...")
        try:
            result = reviewer_stack.analyze("", f"[META] {filename}", prompt)
            meta[key] = result
        except Exception as e:
            meta[key] = f"Meta-verify error: {e}"

    return meta
