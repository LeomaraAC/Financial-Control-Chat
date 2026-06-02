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

class CadastrarTransactionTool(Tool):
    @property
    def definitions(self) -> ToolDefinition:
        return ToolDefinition(
            name="cadastrar_transacao",
            description="Cadastra uma nova transação. Só chame após a confirmação do usuário. O campo category_id deve ser obtido da listar_categorias. As transações com type 'R' são receitas, e as com type 'D' são despesas. Se o usuário informar um nome de categoria que não existe, retorne uma mensagem informando que a categoria não foi encontrada e perguntando se o usuário deseja utilizar uma das categorias disponíveis ou criar uma nova.",
            parameters={
                "type": "object",
                "properties": {
                    "amount": {"type": "number", "description": "Valor da transação"},
                    "type": {"type": "string", "description": "Tipo da transação. 'R' para receita e 'D' para despesa"},
                    "category_id": {"type": "string", "description": "ID da categoria da transação"},
                    "description": {"type": "string", "description": "Descrição da transação"},
                    "date": {"type": "string", "description": "Data da transação no formato YYYY-MM-DD"},
                },
                "required": ["amount", "type", "category_id", "description", "date"],
            },
        )
    
    def execute(self, token: str, **kwargs) -> dict:
        api = FinanceApiClient(token=token)
        try:
            transacao = api.post(TRANSACTIONS_PATH, body={
                "amount": kwargs["amount"],
                "type": kwargs["type"],
                "category_id": kwargs["category_id"],
                "description": kwargs["description"],
                "date": kwargs["date"],
            })
            return transacao
        except Exception:
            return {"message": "Erro ao cadastrar a transação."}