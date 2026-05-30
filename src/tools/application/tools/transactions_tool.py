from src.tools.application.tools.utils.domain_paths import TRANSACTIONS_PATH
from src.tools.domain.tools import Tool, ToolDefinition
from src.tools.infrastructure.finance_api_client import FinanceApiClient


class ListarTransactionsTool(Tool):
    @property
    def definitions(self) -> ToolDefinition:
        return ToolDefinition(
            name="listar_transacoes",
            description="Lista as transações mais recentes do usuário. NUNCA ADICIONE O ID NA RESPOSTA PARA O USUÁRIO. Utilize category_id para informar o nome da categoria da transação, obtido da listar_categorias. As transações com type 'R' são receitas, e as com type 'D' são despesas",
            parameters={"type": "object", "properties": {}},
        )
    
    def execute(self, token: str, **kwargs) -> list[dict] | dict:
        api = FinanceApiClient(token=token)
        try:
            transacoes = api.get(TRANSACTIONS_PATH)
            if not transacoes:
                return []
            return transacoes
        except Exception:
            return {"message": "Erro ao listar as transações."}