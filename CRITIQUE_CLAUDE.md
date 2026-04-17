# Claude's Critique — AI-Verifier Stack
**Reviewer:** Claude Sonnet 4.6  
**Date:** 2026-04-16  
**Files reviewed:** verifier.py, cross_verifier.py, stacks/{base,ollama,groq,deepseek,openrouter}_stack.py

---

## CRITICAL

### 1. Relative path breaks on CWD mismatch (verifier.py:31)
```python
AI_TOOL_PATH = Path("../AI-TOOL")
```
This resolves relative to wherever you run the script, not where the script lives. Run it from Desktop and it silently fails. Fix:
```python
AI_TOOL_PATH = Path(__file__).parent.parent / "AI-TOOL"
```

### 2. No token/size limit before sending to LLMs (verifier.py:203, all stacks)
Large files (500+ lines) will silently exceed model context windows. No truncation, no warning, no chunking. The LLM will either error or silently truncate its own input — and you won't know which.

### 3. xAI/Grok key exists in .env but NO Grok stack exists
`XAI_API_KEY` is set but there is zero code that reads it. The most capable key in your stack is completely unused. You need a `grok_stack.py`.

---

## HIGH

### 4. Keyword scorer has rampant false positives (cross_verifier.py:32-35)
```python
def _score(text: str) -> dict:
    t = text.lower()
    return {level: sum(1 for kw in kws if kw in t) ...}
```
Substring match with no word boundaries. The word `"low"` matches inside `"below"`, `"flow"`, `"allow"`, `"ellow"`. `"high"` matches `"highlight"`. Disagreement scores are meaningless noise.

### 5. Magic threshold with no basis (cross_verifier.py:52)
```python
if vals and max(vals) - min(vals) > 3:
```
Why 3? Not documented, not configurable. With broken scoring above, this threshold fires on garbage data.

### 6. META_REVIEWER_PROMPT variable name is wrong (cross_verifier.py:86-89)
```python
prompt = META_REVIEWER_PROMPT.format(
    ...
    reviewer_name=subject_name,   # BUG: passes subject as "reviewer_name"
)
```
The template field is named `reviewer_name` but receives `subject_name`. The prompt tells the AI "Produced by: {subject}" but uses the wrong variable — confusing and likely to produce wrong audit attribution.

### 7. Sequential blocking — no concurrency (verifier.py:66-73)
Every file, every stack, every cross-audit is synchronous. With 4 stacks on 20 files that's 80+ serial HTTP calls. Should use `concurrent.futures.ThreadPoolExecutor` per-file or per-stack.

### 8. Ollama cold-start silently times out (ollama_stack.py:72)
`timeout=180` — if the model is loading for the first time, Ollama will exceed this and the stack silently returns an error string. No retry, no warm-up ping before sending code.

---

## MEDIUM

### 9. No run checkpointing (verifier.py:198-221)
If the run crashes on file 18 of 20, all results are lost. No partial save, no resume. Should write results per-file as they complete.

### 10. Report is overwritten with no backup (verifier.py:225)
```python
REPORT_PATH.write_text(report, encoding="utf-8")
```
Each run destroys the previous report. Should timestamp: `verification_report_2026-04-16_14-30.md`.

### 11. GroqStack reads XAI key as Groq key (groq_stack.py:24)
The .env previously had the xAI key stored under `GROQ_API_KEY`. The stack just does `bool(self.api_key)` — it would have tried to authenticate to Groq's API with an xAI token and silently failed on every model until returning a generic error. No key format validation.

### 12. analyze() interface abused for cross-audit (cross_verifier.py:95)
```python
meta[key] = reviewer_stack.analyze("", f"[AUDIT] {filename}", prompt)
```
Passes empty string as `code` and stuffs the entire audit task into `persona_prompt`. The interface contract is broken. Cross-audit should be a separate method.

### 13. OpenRouter free model list will go stale (openrouter_stack.py:11-17)
Hardcoded list of `:free` models. OpenRouter rotates these. Should query `/api/v1/models` at runtime and filter for `pricing.prompt == "0"`.

---

## LOW

### 14. `is_available()` called redundantly (verifier.py:68, 176)
`available` list is pre-filtered at line 176, then `run_stacks` calls `is_available()` again on line 69 for each stack. Not harmful but wasteful.

### 15. DeepSeek has no model fallback (deepseek_stack.py)
Single model `deepseek-chat` with no alternative. If DeepSeek releases a new model or deprecates this one, the stack dies silently.

### 16. No logging — only stdout prints
`print()` throughout with no log levels. Can't redirect, filter, or persist logs independently of the report.

---

## Risk Rating: **MEDIUM → HIGH**

The architecture is sound and the concept is strong. The cross-audit loop is genuinely clever. But the three criticals (broken path, no token limits, unused Grok key) and the false-positive scorer make the output unreliable in its current state. The tool would consistently report disagreements that are artifacts of bad keyword matching, not real divergence between stacks.

**Priority fixes:** path resolution (#1), add grok_stack.py (#3), word-boundary scoring (#4), token limit (#2).

---
*This critique is staged for cross-verification by Codex. See CRITIQUE_CODEX.md when available.*
