from src.tools.domain.tools import Tool


class OpenAiFormatter:
    @staticmethod
    def format(tools: list[Tool]) -> list[dict]:
        """Converte as tools para o formato que o SDK OpenAI espera."""
        return [
            {
                "type": "function",
                "function": {
                    "name": t.definition.name,
                    "description": t.definition.description,
                    "parameters": t.definition.parameters,
                },
            } for t in tools
        ]
