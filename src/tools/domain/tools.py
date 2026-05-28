from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass
class ToolDefinition:
    name: str
    description: str
    parameters: dict


class Tool(ABC, Generic[T]):
    @property
    @abstractmethod
    def definitions(self) -> ToolDefinition: ...

    @abstractmethod
    def execute(self, token: str, **kwargs) -> T: ...
