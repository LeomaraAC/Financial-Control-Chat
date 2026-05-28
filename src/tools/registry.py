from typing import Final

from src.tools.application.tools.category_tool import CadastrarCategoriaTool, ListarCategoriasTool
from src.tools.domain.tools import Tool


class ToolsRegistry:
    @property
    def tools(self) -> list[Tool]:
        _ALL_TOOLS: Final[list[Tool]] = [
            ListarCategoriasTool(),
            CadastrarCategoriaTool()
        ]

    def get_tool_by_name(self, name: str) -> Tool | None:
        return next(
            (t for t in self.tools if t.definitions.name == name),
            None
        )
