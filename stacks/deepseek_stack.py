import os
import requests
from .base import BaseStack


class DeepSeekStack(BaseStack):
    name = "DeepSeek API"
    URL = "https://api.deepseek.com/v1/chat/completions"

    def __init__(self):
        self.api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()

    def is_available(self) -> bool:
        return bool(self.api_key)

    def status_message(self) -> str:
        return "No DEEPSEEK_API_KEY in .env. Sign up at https://platform.deepseek.com"

    def analyze(self, code: str, filename: str, persona_prompt: str) -> str:
        if not self.is_available():
            return "[DeepSeek] No DEEPSEEK_API_KEY in .env"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": "deepseek-chat",
            "messages": [
                {"role": "system", "content": persona_prompt},
                {"role": "user", "content": f"Analyze this Python code from `{filename}`:\n\n```python\n{code}\n```"},
            ],
            "max_tokens": 2500,
            "temperature": 0.1,
        }
        try:
            r = requests.post(self.URL, headers=headers, json=payload, timeout=90)
            if r.status_code == 200:
                return r.json()["choices"][0]["message"]["content"]
            return f"[DeepSeek HTTP {r.status_code}] {r.text[:300]}"
        except Exception as e:
            return f"[DeepSeek error] {e}"
