"""
OpenRouter — routes to many models, including several with :free suffix (no credits needed).
Sign up free at https://openrouter.ai
Add OPENROUTER_API_KEY to .env
"""
import os
import requests
from .base import BaseStack

# These models are free on OpenRouter (no credits, just rate limits)
FREE_MODELS = [
    "meta-llama/llama-3.1-8b-instruct:free",
    "google/gemma-2-9b-it:free",
    "mistralai/mistral-7b-instruct:free",
    "microsoft/phi-3-mini-128k-instruct:free",
    "qwen/qwen-2-7b-instruct:free",
]


class OpenRouterStack(BaseStack):
    name = "OpenRouter (Free Models)"
    URL = "https://openrouter.ai/api/v1/chat/completions"

    def __init__(self):
        self.api_key = os.getenv("OPENROUTER_API_KEY", "").strip()

    def is_available(self) -> bool:
        return bool(self.api_key)

    def status_message(self) -> str:
        return "No OPENROUTER_API_KEY in .env. Free signup: https://openrouter.ai"

    def analyze(self, code: str, filename: str, persona_prompt: str) -> str:
        if not self.is_available():
            return "[OpenRouter] No OPENROUTER_API_KEY. Free signup: https://openrouter.ai"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/aztectech82-cell/AI-TOOL",
            "X-Title": "AI-Verifier",
        }
        messages = [
            {"role": "system", "content": persona_prompt},
            {"role": "user", "content": f"Analyze this Python code from `{filename}`:\n\n```python\n{code}\n```"},
        ]
        for model in FREE_MODELS:
            try:
                payload = {"model": model, "messages": messages, "max_tokens": 2000}
                r = requests.post(self.URL, headers=headers, json=payload, timeout=60)
                if r.status_code == 200:
                    return f"[model: {model}]\n\n" + r.json()["choices"][0]["message"]["content"]
                if r.status_code in (429, 402):
                    continue
            except Exception:
                continue
        return "[OpenRouter] All free models failed or quota exceeded"
