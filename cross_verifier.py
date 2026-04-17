"""
Cross-stack comparison engine.

Layer 1: score each stack's analysis for severity signals.
Layer 2: have Stack B audit Stack A's output to catch blind spots.
"""

import re

SEVERITY_KEYWORDS = {
    "critical": ["critical", "severe", "hardcoded secret", "injection", "rce", "arbitrary code", "plaintext password", "exposed key"],
    "high":     [r"\bhigh\b", "security", "vulnerability", r"\bcrash\b", r"\bbroken\b", "unsafe", "unhandled", "missing validation"],
    "medium":   [r"\bmedium\b", r"\bwarning\b", "deprecat", "should fix", "refactor", "improvement"],
    "low":      [r"\blow\b", r"\bminor\b", r"\bstyle\b", r"\bnaming\b", r"\bcomment\b", "formatting"],
}

META_REVIEWER_PROMPT = """You are a senior code review auditor.
Another AI has already analyzed a piece of code. Your job is to audit THAT analysis -- not the code directly.

1. What did the previous reviewer MISS that is actually important?
2. What did the previous reviewer OVERSTATE or get wrong?
3. Add any unique findings from your own perspective.
4. Rate the previous analysis quality: X/10.

Previous analysis:
---
{analysis}
---

File: {filename}
Produced by: {reviewer_name}"""


def _score(text: str) -> dict:
    t = text.lower()
    return {level: sum(1 for kw in kws if re.search(kw, t)) for level, kws in SEVERITY_KEYWORDS.items()}


def compare_stacks(stack_results: dict) -> dict:
    """stack_results: {stack_name: analysis_text}"""
    if not stack_results:
        return {"stacks_run": [], "disagreements": [], "severity_table": {}}

    all_scores = {name: _score(text) for name, text in stack_results.items()}

    severity_table = {
        label: {name: scores[label] for name, scores in all_scores.items()}
        for label in SEVERITY_KEYWORDS
    }

    disagreements = []
    for level, counts in severity_table.items():
        vals = list(counts.values())
        if vals and max(vals) - min(vals) > 3:
            top = max(counts, key=counts.get)
            bot = min(counts, key=counts.get)
            disagreements.append(
                f"{level.upper()}: {top} flagged {counts[top]}, "
                f"{bot} flagged {counts[bot]} -- large spread, review manually."
            )

    return {
        "stacks_run": list(stack_results.keys()),
        "severity_table": severity_table,
        "disagreements": disagreements,
    }


def meta_verify(stack_results: dict, available_stacks: list, filename: str) -> dict:
    """Each stack audits the next stack's analysis output."""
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

        subject_analysis = stack_results[subject_name]
        if not subject_analysis or subject_analysis.startswith("["):
            continue

        prompt = META_REVIEWER_PROMPT.format(
            analysis=subject_analysis,
            filename=filename,
            reviewer_name=subject_name,  # who produced the analysis being audited
        )

        key = f"{reviewer_name} auditing {subject_name}"
        print(f"    Cross-audit: [{reviewer_name}] -> [{subject_name}]...")
        try:
            # Pass the audit task as the user message, not as system prompt with empty code
            meta[key] = reviewer_stack.analyze(prompt, f"[AUDIT] {filename}", "You are a senior code review auditor. Audit the analysis provided.")
        except Exception as e:
            meta[key] = f"Cross-audit error: {e}"

    return meta
