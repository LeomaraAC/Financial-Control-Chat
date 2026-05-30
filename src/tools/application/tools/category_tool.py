from src.tools.application.tools.utils.domain_paths import CATEGORIES_PATH
from src.tools.domain.tools import ToolDefinition, Tool
from src.tools.infrastructure.finance_api_client import FinanceApiClient
from src.shared.chat_request_logger import log_chat_event, log_chat_exception


class ListarCategoriasTool(Tool[list[dict] | dict]):
    @property
    def definitions(self) -> ToolDefinition:
        return ToolDefinition(
            name="listar_categorias",
            description="Lista todas as categorias com seus IDs. SEMPRE chame antes de criar uma transação. NUNCA ADICIONE O ID NA RESPOSTA PARA O USUÁRIO.",
            parameters={"type": "object", "properties": {}},
        )

    def execute(self, token: str, **kwargs) -> list[dict] | dict:
        api = FinanceApiClient(token=token)
        try:
            categorias = api.get(CATEGORIES_PATH)
            if not categorias:
                return []
            return categorias
        except Exception:
            return {"message": "Erro ao listar categorias."}


class CadastrarCategoriaTool(Tool[dict]):
    @property
    def definitions(self) -> ToolDefinition:
        return ToolDefinition(
            name="cadastrar_categoria",
            description="Cadastra uma nova categoria. Só chame após a confirmação do usuário. A descrição da categoria deve ter no mínimo 3 caracteres e no máximo 100 caracteres. Se já existir uma categoria com a mesma descrição, retorne uma mensagem informando que a categoria já existe e perguntando se o usuário deseja cadastrar outra.",
            parameters={
                "type": "object",
                "properties": {
                    "description": {"type": "string", "description": "Nome da categoria"},
                },
                "required": ["description"],
            },
        )

    def execute(self, token: str, **kwargs) -> dict:
        api = FinanceApiClient(token=token)
        try:
            categoria = api.post(CATEGORIES_PATH, body={"description": kwargs["description"]})
            return categoria
        except Exception as e:
            return {"message": "Erro ao cadastrar categoria."}
