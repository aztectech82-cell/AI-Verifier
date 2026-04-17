"""
xAI Grok — OpenAI-compatible API.
Sign up at https://console.x.ai and add XAI_API_KEY to .env
"""
import os
import requests
from .base import BaseStack

GROK_MODELS = [
    "grok-3",
    "grok-3-fast",
    "grok-3-mini",
]


class GrokStack(BaseStack):
    name = "Grok (xAI)"
    URL = "https://api.x.ai/v1/chat/completions"

    def __init__(self):
        self.api_key = os.getenv("XAI_API_KEY", "").strip()

    def is_available(self) -> bool:
        return bool(self.api_key)

    def status_message(self) -> str:
        return "No XAI_API_KEY in .env. Get key at https://console.x.ai"

    def analyze(self, code: str, filename: str, persona_prompt: str) -> str:
        if not self.is_available():
            return f"[Grok] {self.status_message()}"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        messages = [
            {"role": "system", "content": persona_prompt},
            {"role": "user", "content": f"Analyze this Python code from `{filename}`:\n\n```python\n{code}\n```"},
        ]
        for model in GROK_MODELS:
            try:
                payload = {"model": model, "messages": messages, "max_tokens": 2500, "temperature": 0.1}
                r = requests.post(self.URL, headers=headers, json=payload, timeout=60)
                if r.status_code == 200:
                    return f"[model: {model}]\n\n" + r.json()["choices"][0]["message"]["content"]
                if r.status_code == 429:
                    continue
            except Exception:
                continue
        return "[Grok] All models failed or rate-limited"
