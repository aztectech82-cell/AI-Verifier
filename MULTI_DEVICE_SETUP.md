# Multi-Device Setup Guide

Connect your **cell phone**, **desktop**, and any other device to this repository and AI tool.

---

## Prerequisites (all devices)

You need:
- Git installed
- Python 3.8+
- Your API keys (from `.env.example`)
- Access to the GitHub repository: `aztectech82-cell/ai-verifier`

---

## Step 1 — Get Your API Keys

You only do this once. Store them somewhere safe (password manager).

| Service | Free? | Get Key At |
|---------|-------|-----------|
| Groq | Yes (free tier) | https://console.groq.com |
| OpenRouter | Yes (free models) | https://openrouter.ai |
| DeepSeek | Low cost | https://platform.deepseek.com |
| Grok/xAI | Paid | https://console.x.ai |
| Ollama | Free, local | No key needed |

---

## Step 2 — Desktop Setup (Windows / Mac / Linux)

```bash
# Clone the repo
git clone https://github.com/aztectech82-cell/ai-verifier.git
cd ai-verifier

# Run setup script
bash setup.sh

# Edit your API keys
nano .env        # or open .env in any text editor

# Run the verifier
python3 verifier.py
```

### VS Code (recommended for desktop)
1. Open the folder in VS Code
2. Install the **Python** extension
3. Open `.env` and paste your keys
4. Run `python3 verifier.py` in the integrated terminal

---

## Step 3 — Cell Phone Setup (Android)

### Option A: Termux (Android — full terminal)
1. Install **Termux** from F-Droid (not Play Store)
2. Open Termux and run:
```bash
pkg update && pkg install git python
pip install --upgrade pip
git clone https://github.com/aztectech82-cell/ai-verifier.git
cd ai-verifier
bash setup.sh
nano .env    # paste your API keys
python verifier.py
```

### Option B: GitHub Mobile (read/browse only)
- Install **GitHub** app from the App Store / Play Store
- Sign in and navigate to `aztectech82-cell/ai-verifier`
- Browse files, view issues, and review PRs from your phone

### Option C: Working Copy (iOS)
1. Install **Working Copy** from the App Store
2. Clone `https://github.com/aztectech82-cell/ai-verifier.git`
3. You can view and edit files; pair with **a-Shell** or **Pythonista** to run scripts

---

## Step 4 — Claude Code (AI tool access on any device)

Claude Code is the AI tool that manages this repository.

### Desktop
```bash
# Install Claude Code CLI
npm install -g @anthropic-ai/claude-code

# Run in the project directory
cd ai-verifier
claude
```

### Web (any device with a browser)
- Go to **https://claude.ai/code**
- Sign in with your Anthropic account
- Open the `aztectech82-cell/ai-verifier` repository

### VS Code Extension
- Search for **Claude Code** in the VS Code Extensions panel
- Install and sign in

---

## Step 5 — Sync Between Devices

Always pull before working, push when done:

```bash
# Before you start working (any device)
git pull origin claude/multi-device-setup-E6rQs

# After making changes
git add .
git commit -m "describe what you changed"
git push -u origin claude/multi-device-setup-E6rQs
```

---

## Security Notes

- **Never commit your `.env` file** — it contains secret API keys
- The `.gitignore` should already exclude `.env`
- If you accidentally push keys, rotate them immediately at the provider's dashboard
- Each device needs its own copy of `.env` — do not share it over git

---

## Quick Reference

| Task | Command |
|------|---------|
| Clone repo | `git clone https://github.com/aztectech82-cell/ai-verifier.git` |
| Install deps | `bash setup.sh` |
| Run verifier | `python3 verifier.py` |
| Pull latest | `git pull origin claude/multi-device-setup-E6rQs` |
| Push changes | `git push -u origin claude/multi-device-setup-E6rQs` |
| Local AI (Ollama) | `ollama pull llama3.2 && ollama serve` |
