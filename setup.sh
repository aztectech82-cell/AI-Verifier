#!/usr/bin/env bash
# AI-Verifier setup script — works on Linux, macOS, Android (Termux), and Windows (Git Bash/WSL)
set -e

echo "=== AI-Verifier Setup ==="

# 1. Check Python
if ! command -v python3 &>/dev/null; then
  echo "ERROR: python3 not found. Install Python 3.8+ first."
  exit 1
fi
echo "Python: $(python3 --version)"

# 2. Install dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

# 3. Create .env if missing
if [ ! -f .env ]; then
  cp .env.example .env
  echo ""
  echo "Created .env from .env.example"
  echo "NEXT STEP: Open .env and fill in your API keys before running verifier.py"
else
  echo ".env already exists — skipping"
fi

# 4. Ollama check (optional, local AI)
if command -v ollama &>/dev/null; then
  echo "Ollama found: $(ollama --version 2>/dev/null || echo 'installed')"
  echo "  Pull a model if needed: ollama pull llama3.2"
else
  echo "Ollama not found (optional). Install from https://ollama.com for free local AI."
fi

echo ""
echo "=== Setup Complete ==="
echo "Run:  python3 verifier.py"
