"""
Groq — free tier, very fast inference.
Sign up free at https://console.groq.com
Add GROQ_API_KEY to .env
"""
import os
import requests
from .base import BaseStack

# Free on Groq's free tier (as of 2025-2026)
GROQ_MODELS = [
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "mixtral-8x7b-32768",
    "gemma2-9b-it",
]


class GroqStack(BaseStack):
    name = "Groq (Free Tier)"
    URL = "https://api.groq.com/openai/v1/chat/completions"

    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY", "").strip()

    def is_available(self) -> bool:
        return bool(self.api_key)

    def status_message(self) -> str:
        return "No GROQ_API_KEY in .env. Free signup: https://console.groq.com"

    def analyze(self, code: str, filename: str, persona_prompt: str) -> str:
        if not self.is_available():
            return "[Groq] No GROQ_API_KEY. Free signup: https://console.groq.com"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        messages = [
            {"role": "system", "content": persona_prompt},
            {"role": "user", "content": f"Analyze this Python code from `{filename}`:\n\n```python\n{code}\n```"},
        ]
        for model in GROQ_MODELS:
            try:
                payload = {"model": model, "messages": messages, "max_tokens": 2000, "temperature": 0.1}
                r = requests.post(self.URL, headers=headers, json=payload, timeout=60)
                if r.status_code == 200:
                    return f"[model: {model}]\n\n" + r.json()["choices"][0]["message"]["content"]
                if r.status_code == 429:
                    continue  # rate limit, try next model
            except Exception:
                continue
        return "[Groq] All models failed or rate-limited"
