"""
AI-Verifier: Multi-Stack Code Verification System

Stack priority (free first):
  1. Ollama       -- local, always free, zero API cost
  2. Groq         -- free tier cloud, GROQ_API_KEY in .env
  3. OpenRouter   -- free models cloud, OPENROUTER_API_KEY in .env
  4. DeepSeek     -- low-cost cloud, DEEPSEEK_API_KEY in .env

Each stack runs the same professional code review prompt.
Two stacks cross-audit each other's output to catch blind spots.
"""

import ast
import sys
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from cross_verifier import compare_stacks, meta_verify
from stacks.deepseek_stack import DeepSeekStack
from stacks.grok_stack import GrokStack
from stacks.groq_stack import GroqStack
from stacks.ollama_stack import OllamaStack
from stacks.openrouter_stack import OpenRouterStack

load_dotenv()
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

AI_TOOL_PATH = Path(__file__).parent.parent / "AI-TOOL"
MAX_CODE_CHARS = 12_000  # ~3K tokens — safe for all stacks including llama3.2:1b
SKIP_DIRS = {"venv", "__pycache__", ".git", ".claude", "node_modules", "htmlcov"}

REVIEW_PROMPT = """You are a senior software engineer conducting a thorough code review.
Analyze the provided Python code and report on:

1. Bugs and logic errors
2. Security vulnerabilities (injection, exposed secrets, unsafe operations)
3. Unhandled edge cases and failure modes
4. API misuse or incorrect library usage
5. Performance problems
6. Maintainability and code quality

Be specific. Reference line numbers where possible.
Flag anything that would fail in production.
Conclude with an overall risk rating: LOW / MEDIUM / HIGH / CRITICAL."""


def check_syntax(code: str) -> tuple:
    try:
        ast.parse(code)
        return True, "OK"
    except SyntaxError as e:
        return False, f"SyntaxError at line {e.lineno}: {e.msg}"


def collect_py_files(root: Path) -> list:
    files = []
    for f in root.rglob("*.py"):
        if not any(skip in f.parts for skip in SKIP_DIRS):
            files.append(f)
    return sorted(files)


def run_stacks(stacks: list, code: str, filename: str) -> dict:
    results = {}
    for stack in stacks:
        if not stack.is_available():
            continue
        print(f"    [{stack.name}] analyzing...")
        results[stack.name] = stack.analyze(code, filename, REVIEW_PROMPT)
    return results


def generate_report(file_data: dict, available: list, elapsed: float) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    stack_names = ", ".join(s.name for s in available)

    lines = [
        "# AI-TOOL Verification Report",
        "",
        f"Generated: {now}",
        f"Stacks: {stack_names or 'NONE AVAILABLE'}",
        f"Method: Multi-stack analysis + cross-audit",
        f"Files analyzed: {len(file_data)}",
        f"Runtime: {elapsed:.1f}s",
        "",
        "---",
        "",
    ]

    for filename, data in file_data.items():
        lines.append(f"## {filename}")
        lines.append("")

        if "error" in data:
            lines.append(f"Read error: {data['error']}")
            lines.append("")
            lines.append("---")
            lines.append("")
            continue

        ok, syntax_msg = data["syntax_ok"], data["syntax_msg"]
        lines.append(f"Syntax: {'OK' if ok else 'FAIL -- ' + syntax_msg}")
        lines.append("")

        for stack_name, analysis in data.get("stack_results", {}).items():
            lines.append(f"### {stack_name}")
            lines.append("")
            lines.append(analysis)
            lines.append("")

        comp = data.get("comparison", {})
        if comp.get("disagreements"):
            lines.append("### Cross-Stack Disagreements")
            lines.append("")
            for d in comp["disagreements"]:
                lines.append(f"- {d}")
            lines.append("")

        if comp.get("severity_table"):
            lines.append("### Severity Count Matrix")
            lines.append("")
            tbl = comp["severity_table"]
            all_keys = sorted(set(k for level_data in tbl.values() for k in level_data))
            lines.append("| Level | " + " | ".join(all_keys) + " |")
            lines.append("|---|" + "---|" * len(all_keys))
            for level, counts in tbl.items():
                row = f"| {level.upper()} | " + " | ".join(str(counts.get(h, 0)) for h in all_keys) + " |"
                lines.append(row)
            lines.append("")

        meta = data.get("meta_results", {})
        if meta:
            lines.append("### Cross-Audit (Stack vs Stack)")
            lines.append("")
            for reviewer_label, audit_text in meta.items():
                lines.append(f"#### {reviewer_label}")
                lines.append("")
                lines.append(audit_text)
                lines.append("")

        lines.append("---")
        lines.append("")

    return "\n".join(lines)


def print_stack_status(stacks: list):
    print("\nStack availability:")
    for s in stacks:
        if s.is_available():
            model_info = getattr(s, "model", "")
            suffix = f" [{model_info}]" if model_info else ""
            print(f"  [OK] {s.name}{suffix}")
        else:
            msg = getattr(s, "status_message", lambda: "no API key in .env")()
            first_line = msg.split("\n")[0]
            print(f"  [--] {s.name} -- {first_line}")


def main():
    stacks = [
        OllamaStack(),
        GroqStack(),
        GrokStack(),
        OpenRouterStack(),
        DeepSeekStack(),
    ]

    print("=" * 65)
    print("  AI-VERIFIER  |  Multi-Stack Code Review")
    print("=" * 65)
    print_stack_status(stacks)

    available = [s for s in stacks if s.is_available()]

    if not available:
        print("\nERROR: No stacks available.")
        print("Options:")
        for s in stacks:
            print(f"  {s.name}:", getattr(s, "status_message", lambda: "add API key to .env")())
        sys.exit(1)

    print(f"\nActive stacks: {len(available)}")
    print(f"Cross-audit: {'YES' if len(available) >= 2 else 'NO (need 2+ stacks)'}")

    if not AI_TOOL_PATH.exists():
        print(f"\nERROR: AI-TOOL not found at {AI_TOOL_PATH.resolve()}")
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

        if len(code) > MAX_CODE_CHARS:
            code = code[:MAX_CODE_CHARS] + f"\n\n# [TRUNCATED: file exceeds {MAX_CODE_CHARS} chars]"

        ok, msg = check_syntax(code)
        print(f"  Syntax: {'OK' if ok else msg}")

        stack_results = run_stacks(available, code, rel)
        comparison = compare_stacks(stack_results)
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
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
    report_path = Path(f"verification_report_{timestamp}.md")
    report_path.write_text(report, encoding="utf-8")

    print(f"\n{'='*65}")
    print(f"  Report saved -> {report_path.resolve()}")
    print(f"  Runtime: {elapsed:.1f}s | Files: {len(file_data)}")
    print(f"{'='*65}\n")


if __name__ == "__main__":
    main()
