import requests
from .base import BaseStack

OLLAMA_URL = "http://localhost:11434"
# Priority order — best for code review first
PREFERRED = [
    "codellama", "deepseek-coder", "deepseek-r1",
    "llama3", "llama3.2", "llama3.1",
    "mistral", "phi3", "phi4", "gemma2", "qwen2.5-coder"
]


class OllamaStack(BaseStack):
    name = "Ollama (Local/Free)"

    def __init__(self):
        self.model = None
        self._no_models = False
        self._offline = False
        self._detect()

    def _detect(self):
        try:
            r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
            if r.status_code != 200:
                self._offline = True
                return
            models = r.json().get("models", [])
            if not models:
                self._no_models = True
                return
            names = [m["name"] for m in models]
            # pick best available
            for preferred in PREFERRED:
                for n in names:
                    if preferred in n.lower():
                        self.model = n
                        return
            self.model = names[0]
        except Exception:
            self._offline = True

    def is_available(self) -> bool:
        return self.model is not None

    def status_message(self) -> str:
        if self._offline:
            return "Ollama not running. Start it with: ollama serve"
        if self._no_models:
            return (
                "Ollama running but NO models installed.\n"
                "Pull a free code model:\n"
                "  ollama pull codellama\n"
                "  ollama pull deepseek-coder\n"
                "  ollama pull llama3"
            )
        return f"Ready — model: {self.model}"

    def analyze(self, code: str, filename: str, persona_prompt: str) -> str:
        if not self.is_available():
            return f"[Ollama unavailable] {self.status_message()}"
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": persona_prompt},
                {"role": "user", "content": f"Analyze this Python code from `{filename}`:\n\n```python\n{code}\n```"},
            ],
            "stream": False,
            "options": {"temperature": 0.1, "num_predict": 2000},
        }
        try:
            r = requests.post(f"{OLLAMA_URL}/api/chat", json=payload, timeout=180)
            if r.status_code == 200:
                return r.json()["message"]["content"]
            return f"[Ollama HTTP {r.status_code}] {r.text[:200]}"
        except Exception as e:
            return f"[Ollama error] {e}"
