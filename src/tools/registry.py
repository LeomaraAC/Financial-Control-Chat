from typing import Final

from src.tools.application.tools.category_tool import CadastrarCategoriaTool, ListarCategoriasTool
from src.tools.application.tools.transactions_tool import CadastrarTransactionTool, ListarTransactionsTool
from src.tools.domain.tools import Tool


class ToolsRegistry:
    tools: list[Tool] = [
        ListarCategoriasTool(),
        CadastrarCategoriaTool(),
        ListarTransactionsTool(),
        CadastrarTransactionTool(),
    ]

    @staticmethod
    def get_tool_by_name(name: str) -> Tool | None:
        return next(
            (t for t in ToolsRegistry.tools if t.definitions.name == name),
            None
        )
