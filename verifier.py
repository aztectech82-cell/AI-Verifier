"""
AI-Verifier: Multi-Stack, Multi-Persona Code Verification System

Stack priority (free first):
  1. Ollama       — local, always free, zero API cost
  2. Groq         — free tier cloud (fast), GROQ_API_KEY in .env
  3. OpenRouter   — free models cloud,    OPENROUTER_API_KEY in .env
  4. DeepSeek     — cheap cloud,          DEEPSEEK_API_KEY in .env

Personas applied to every available stack:
  - Copilot  — pragmatic inline review
  - Codex    — correctness and contract verification
  - Claude   — holistic safety and maintainability

Two-stack-deep meta-verification:
  Stack B audits Stack A's Claude-persona output → finds blind spots and over-flags.
"""

import ast
import sys
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from cross_verifier import compare_stacks, meta_verify
from personas import PERSONAS
from stacks.deepseek_stack import DeepSeekStack
from stacks.groq_stack import GroqStack
from stacks.ollama_stack import OllamaStack
from stacks.openrouter_stack import OpenRouterStack

load_dotenv()

AI_TOOL_PATH = Path("../AI-TOOL")
REPORT_PATH = Path("verification_report.md")

# Directories to skip inside AI-TOOL
SKIP_DIRS = {"venv", "__pycache__", ".git", ".claude", "node_modules", "htmlcov"}


def check_syntax(code: str) -> tuple[bool, str]:
    try:
        ast.parse(code)
        return True, "OK"
    except SyntaxError as e:
        return False, f"SyntaxError at line {e.lineno}: {e.msg}"


def collect_py_files(root: Path) -> list[Path]:
    files = []
    for f in root.rglob("*.py"):
        if not any(skip in f.parts for skip in SKIP_DIRS):
            files.append(f)
    return sorted(files)


def run_stacks(stacks: list, code: str, filename: str) -> dict:
    """Run every available stack with every persona. Returns nested dict."""
    results = {}
    for stack in stacks:
        if not stack.is_available():
            continue
        results[stack.name] = {}
        for persona_name, persona_prompt in PERSONAS.items():
            print(f"    [{stack.name}] → {persona_name}...")
            results[stack.name][persona_name] = stack.analyze(code, filename, persona_prompt)
    return results


def generate_report(file_data: dict, available: list, elapsed: float) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    stack_names = ", ".join(s.name for s in available)
    persona_names = " | ".join(PERSONAS.keys())

    lines = [
        "# AI-TOOL Multi-Stack Verification Report",
        "",
        f"**Generated:** {now}",
        f"**Stacks:** {stack_names or 'NONE AVAILABLE'}",
        f"**Personas:** {persona_names}",
        f"**Method:** Two-stack-deep cross-verification (each stack audits another's output)",
        f"**Files analyzed:** {len(file_data)}",
        f"**Runtime:** {elapsed:.1f}s",
        "",
        "---",
        "",
    ]

    for filename, data in file_data.items():
        lines.append(f"## `{filename}`")
        lines.append("")

        if "error" in data:
            lines.append(f"> **Read error:** {data['error']}")
            lines.append("")
            lines.append("---")
            lines.append("")
            continue

        ok, syntax_msg = data["syntax_ok"], data["syntax_msg"]
        lines.append(f"**Syntax:** {'✅ OK' if ok else f'❌ {syntax_msg}'}")
        lines.append("")

        # --- Per-stack, per-persona results ---
        for stack_name, persona_results in data.get("stack_results", {}).items():
            lines.append(f"### Stack: {stack_name}")
            lines.append("")
            for persona_name, analysis in persona_results.items():
                lines.append(f"<details><summary><strong>{persona_name} Persona</strong></summary>")
                lines.append("")
                lines.append(analysis)
                lines.append("")
                lines.append("</details>")
                lines.append("")

        # --- Cross-stack comparison ---
        comp = data.get("comparison", {})
        if comp.get("disagreements"):
            lines.append("### ⚠️ Cross-Stack Disagreements")
            lines.append("")
            for d in comp["disagreements"]:
                lines.append(f"- {d}")
            lines.append("")

        if comp.get("severity_table"):
            lines.append("### Severity Agreement Matrix")
            lines.append("")
            tbl = comp["severity_table"]
            all_keys = []
            for level_data in tbl.values():
                all_keys.extend(level_data.keys())
            col_headers = sorted(set(all_keys))
            lines.append("| Level | " + " | ".join(col_headers) + " |")
            lines.append("|---|" + "---|" * len(col_headers))
            for level, counts in tbl.items():
                row = f"| {level.upper()} | " + " | ".join(str(counts.get(h, 0)) for h in col_headers) + " |"
                lines.append(row)
            lines.append("")

        # --- Two-stack-deep meta-verification ---
        meta = data.get("meta_results", {})
        if meta:
            lines.append("### Two-Stack-Deep Meta-Verification")
            lines.append("")
            lines.append("> *Each stack audited the Claude-persona output of another stack.*")
            lines.append("")
            for reviewer_label, audit_text in meta.items():
                lines.append(f"<details><summary><strong>{reviewer_label}</strong></summary>")
                lines.append("")
                lines.append(audit_text)
                lines.append("")
                lines.append("</details>")
                lines.append("")

        lines.append("---")
        lines.append("")

    return "\n".join(lines)


def print_stack_status(stacks: list):
    print("\nStack availability:")
    for s in stacks:
        if s.is_available():
            model_info = getattr(s, "model", "")
            print(f"  ✅ {s.name}" + (f" [{model_info}]" if model_info else ""))
        else:
            msg = getattr(s, "status_message", lambda: "no API key in .env")()
            first_line = msg.split("\n")[0]
            print(f"  ❌ {s.name} — {first_line}")


def main():
    import time

    stacks = [
        OllamaStack(),       # free, local — always try first
        GroqStack(),         # free cloud
        OpenRouterStack(),   # free cloud models
        DeepSeekStack(),     # cheap cloud
    ]

    print("=" * 65)
    print("  AI-VERIFIER  |  Multi-Stack  |  Copilot × Codex × Claude")
    print("=" * 65)
    print_stack_status(stacks)

    available = [s for s in stacks if s.is_available()]

    if not available:
        print("\n❌ No stacks available!")
        print("Options to enable at least one:")
        for s in stacks:
            print(f"  {s.name}:", getattr(s, "status_message", lambda: "add API key to .env")())
        sys.exit(1)

    print(f"\nPersonas: {' | '.join(PERSONAS.keys())}")
    print(f"Two-stack-deep meta: {'YES' if len(available) >= 2 else 'NO (need 2+ stacks)'}")

    if not AI_TOOL_PATH.exists():
        print(f"\n❌ AI-TOOL not found at {AI_TOOL_PATH.resolve()}")
        sys.exit(1)

    py_files = collect_py_files(AI_TOOL_PATH)
    print(f"\nFound {len(py_files)} Python files in AI-TOOL\n")

    file_data = {}
    t0 = time.time()

    for i, py_file in enumerate(py_files, 1):
        rel = str(py_file.relative_to(AI_TOOL_PATH))
        print(f"[{i}/{len(py_files)}] {rel}")

        try:
            code = py_file.read_text(encoding="utf-8", errors="replace")
        except Exception as e:
            file_data[rel] = {"error": str(e)}
            continue

        ok, msg = check_syntax(code)
        print(f"  Syntax: {'OK' if ok else msg}")

        # Layer 1: all stacks × all personas
        stack_results = run_stacks(available, code, rel)

        # Layer 2: cross-stack comparison
        comparison = compare_stacks(stack_results)

        # Layer 2: meta-verification (each stack audits another)
        meta_results = meta_verify(stack_results, available, rel) if len(available) >= 2 else {}

        file_data[rel] = {
            "syntax_ok": ok,
            "syntax_msg": msg,
            "stack_results": stack_results,
            "comparison": comparison,
            "meta_results": meta_results,
        }

    elapsed = time.time() - t0
    report = generate_report(file_data, available, elapsed)
    REPORT_PATH.write_text(report, encoding="utf-8")

    print(f"\n{'='*65}")
    print(f"  Report saved → {REPORT_PATH.resolve()}")
    print(f"  Runtime: {elapsed:.1f}s | Files: {len(file_data)}")
    print(f"{'='*65}\n")


if __name__ == "__main__":
    main()
