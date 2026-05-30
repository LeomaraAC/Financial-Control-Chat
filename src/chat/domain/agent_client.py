from abc import ABC, abstractmethod


class AgentClient(ABC):
    @abstractmethod
    def complete(self, message: list[dict]) -> dict: ...