# CODEX HANDOFF -- AI-VERIFIER BUILD
**Date:** 2026-04-16
**From:** Claude Code (Sonnet 4.6)
**To:** DeepSeek (via VS Code) + any future AI assistant
**Repo:** C:\Users\aztec\AI-Verifier (local, not yet pushed -- see bottom)
**Owner:** Marcos Alvarez | Veteran Fleet Technologies, LLC

---

## WHAT THIS PROJECT IS

AI-Verifier is a standalone Python tool that scans the AI-TOOL project and runs its source code through multiple AI APIs simultaneously. Each API reviews the code independently. The results are compared, disagreements are flagged, and each stack cross-audits the other stack's output (two layers deep).

This is NOT a wrapper around a single model. It is a multi-source verification system designed to catch what any single AI misses.

---

## REPO STATE AS OF THIS HANDOFF

- Location: C:\Users\aztec\AI-Verifier\
- Git: initialized, one commit (2e44f81), branch master
- Remote: NOT yet added -- user needs to create GitHub repo and push
- Last action: emoji purge, personas removed, CLI fixed for Windows encoding

### File Map

```
AI-Verifier\
    verifier.py                  -- main entry point, run this
    cross_verifier.py            -- cross-stack comparison + cross-audit logic
    stacks\
        base.py                  -- BaseStack ABC
        ollama_stack.py          -- Ollama local (free, no API key)
        groq_stack.py            -- Groq cloud (free tier)
        openrouter_stack.py      -- OpenRouter (free models)
        deepseek_stack.py        -- DeepSeek API
    .env                         -- API keys (gitignored, never commit)
    .gitignore                   -- excludes .env, venv, report output
    requirements.txt             -- requests, python-dotenv
    venv\                        -- Python venv (gitignored)
    AI-Verifier.code-workspace   -- VS Code workspace (open this)
    .vscode\
        settings.json            -- interpreter, format-on-save
        tasks.json               -- Ctrl+Shift+B runs verifier.py
        launch.json              -- F5 debugs verifier.py
```

---

## HOW IT WORKS

### Step 1 -- Stack Detection

On startup, verifier.py initializes all four stacks and reports which are available:

```
[OK] Ollama (Local/Free) [codellama]    -- Ollama running with model pulled
[--] Ollama (Local/Free)                -- running but no models pulled yet
[OK] Groq (Free Tier)                   -- GROQ_API_KEY in .env
[OK] OpenRouter (Free Models)           -- OPENROUTER_API_KEY in .env
[OK] DeepSeek API                       -- DEEPSEEK_API_KEY in .env
```

### Step 2 -- Code Review

Each available stack receives the same prompt and each Python file from AI-TOOL:

```
REVIEW_PROMPT (in verifier.py):
  - bugs and logic errors
  - security vulnerabilities (injection, exposed secrets)
  - unhandled edge cases and failure modes
  - API misuse
  - performance problems
  - maintainability
  - overall risk: LOW / MEDIUM / HIGH / CRITICAL
```

### Step 3 -- Cross-Audit (Two Stacks Deep)

After each stack produces its analysis, cross_verifier.py:
1. Scores each result for severity keyword density (critical/high/medium/low)
2. Flags disagreements where stacks diverge more than 3 points on any severity level
3. Has Stack B send Stack A's output through a meta-audit prompt -- asking what was missed, what was overstated, and rating the quality 1-10

### Step 4 -- Report

Output written to verification_report.md containing:
- Per-file: syntax check, each stack's analysis, severity matrix, cross-audit results
- Runtime stats

---

## CURRENT STACK STATUS

| Stack | Status | Notes |
|-------|--------|-------|
| Ollama (local) | Running, NO models | Run: ollama pull codellama |
| DeepSeek | READY | Key in .env |
| Groq | No key | Free signup: console.groq.com -- add GROQ_API_KEY to .env |
| OpenRouter | No key | Free signup: openrouter.ai -- add OPENROUTER_API_KEY to .env |

With only DeepSeek available, the tool runs but cross-audit is disabled (needs 2+ stacks).
Add Groq (free) to get cross-audit working with zero cost.

---

## HOW TO RUN

```bash
cd C:\Users\aztec\AI-Verifier

# Option A: venv python
venv\Scripts\python.exe verifier.py

# Option B: F5 in VS Code (launch.json already configured)

# Option C: Ctrl+Shift+B in VS Code (tasks.json build task)
```

Prerequisites:
- Python venv at AI-Verifier\venv\ (already created)
- requests and python-dotenv installed in venv (already done)
- .env file with at least one API key (DEEPSEEK_API_KEY is set)

---

## WHAT DEEPSEEK / NEXT AI SHOULD DO

### Priority 1 -- Verify the CLI actually runs end-to-end

The CLI was fixed for Windows encoding (cp1252 crash) but the full run was never
confirmed to complete. Run it, watch for errors, fix anything that breaks.

Test command:
```bash
venv\Scripts\python.exe verifier.py
```

Expected output:
```
=================================================================
  AI-VERIFIER  |  Multi-Stack Code Review
=================================================================

Stack availability:
  [--] Ollama (Local/Free) -- Ollama running but NO models installed.
  [--] Groq (Free Tier) -- no API key in .env
  [--] OpenRouter (Free Models) -- no API key in .env
  [OK] DeepSeek API

Active stacks: 1
Cross-audit: NO (need 2+ stacks)

Found N Python files in AI-TOOL

[1/N] filename.py
  Syntax: OK
    [DeepSeek API] analyzing...
...
Report saved -> ...
```

### Priority 2 -- Add Groq (free, takes 2 minutes)

1. Go to console.groq.com, create free account, copy API key
2. Add to .env: GROQ_API_KEY=your_key_here
3. Re-run -- cross-audit will activate automatically

### Priority 3 -- Pull an Ollama model (free, local, permanent)

```bash
ollama pull codellama
```

Once pulled, Ollama becomes Stack 1 (always free, no rate limits, no cost).

### Priority 4 -- Push to GitHub

```bash
cd C:\Users\aztec\AI-Verifier
# Create repo at github.com/aztectech82-cell/AI-Verifier (private)
git remote add origin https://github.com/aztectech82-cell/AI-Verifier.git
git branch -M main
git push -u origin main
```

---

## ARCHITECTURE DECISIONS (DO NOT CHANGE WITHOUT REASON)

1. Each stack is a separate class inheriting BaseStack -- keeps stacks isolated and swappable
2. REVIEW_PROMPT is a single shared prompt in verifier.py -- no persona roleplay, direct code review
3. The cross-audit sends one stack's output to another stack as input -- this is the "two stacks deep" design
4. .env is gitignored -- keys never go in the repo
5. verification_report.md is gitignored -- it's generated output, not source

---

## KNOWN ISSUES LEFT OPEN

| Issue | Location | Notes |
|-------|----------|-------|
| Full CLI run never confirmed | verifier.py | Run it and fix any errors |
| Ollama has no models | ollama serve is running | ollama pull codellama |
| Cross-audit disabled | cross_verifier.py | Need 2+ stacks active |
| Not pushed to GitHub | .git local only | Add remote, push |

---

## ENVIRONMENT

- Machine: Windows 11 Pro, C:\Users\aztec\
- Shell for running: Git Bash or VS Code integrated terminal
- Python: venv at C:\Users\aztec\AI-Verifier\venv\Scripts\python.exe
- System Python: C:\Python313\python.exe (do not use for this project, use the venv)
- Ollama: running at http://localhost:11434, no models loaded
- Target project being verified: C:\Users\aztec\AI-TOOL\
- VS Code workspace: C:\Users\aztec\AI-Verifier\AI-Verifier.code-workspace

---

## RELATED PROJECT CONTEXT

AI-TOOL (the project being verified) is a large automation system for Veteran Fleet Technologies, LLC.
It contains 59+ Python automation scripts (Panopticon intelligence engine, Big Checker, email suite, etc.).
Full context: C:\Users\aztec\AI-TOOL\CLAUDE.md

AI-Verifier exists to scan AI-TOOL code quality. The two projects are siblings:
  C:\Users\aztec\AI-TOOL\       -- target
  C:\Users\aztec\AI-Verifier\   -- verifier (this repo)

verifier.py scans ../AI-TOOL relative to its own directory -- this path is correct on this machine.
