from abc import ABC, abstractmethod


class BaseStack(ABC):
    name: str = "BaseStack"

    @abstractmethod
    def is_available(self) -> bool:
        pass

    @abstractmethod
    def analyze(self, code: str, filename: str, persona_prompt: str) -> str:
        pass

    @abstractmethod
    def status_message(self) -> str:
        pass
