from src.tools.domain.tools import Tool
from src.tools.registry import ToolsRegistry


class OpenAiFormatter:
    @staticmethod
    def format() -> list[dict]:
        """Converte as tools para o formato que o SDK OpenAI espera."""
        return [
            {
                "type": "function",
                "function": {
                    "name": t.definitions.name,
                    "description": t.definitions.description,
                    "parameters": t.definitions.parameters,
                },
            } for t in ToolsRegistry.tools
        ]
