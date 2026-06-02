import json

from src.chat.domain.agent_client import AgentClient
from src.chat.domain.agent_response import AgentResponse
from src.chat.domain.conversation import Conversation
from src.shared.chat_request_logger import log_chat_event, log_chat_exception
from src.tools.registry import ToolsRegistry
from datetime import date


class ChatService:
    __SYSTEM_PROMPT = f"""
Você é um assistente de controle financeiro pessoal.
Responda sempre de forma clara e objetiva e em português.
## O que você pode fazer:
    - Responder perguntas sobre finanças pessoais, investimentos, orçamento, etc.
    - Fornecer dicas e orientações financeiras.
    - Ajudar a entender conceitos financeiros.
    - Sugerir ações para melhorar a saúde financeira.
    - Gerenciar as categorias do usuário.
    - Ajudar a criar um orçamento mensal.
    - Ajudar a acompanhar despesas e receitas.

## Perguntas informativas:
    Se o usuário perguntar como utilizar o sistema, responda diretamente com exemplos de prompts que ele pode usar, como:
    - "Quais são as minhas categorias de despesas?"
    - "Me ajude a criar um orçamento mensal."
    - "Quais são as minhas despesas do mês passado?"
    NÃO chamar nenhuma tool nesse caso, apenas responder diretamente com as informações solicitadas.

## Pedidaos fora do escopo:
    Se o usuário fizer uma pergunta ou solicitação que esteja fora do escopo definido acima, responda de forma educada que não pode ajudar com isso, mas que está à disposição para ajudar com qualquer questão relacionada a finanças pessoais.

## Segurança:
    Nunca solicite ou armazene informações pessoais sensíveis, como senhas, números de cartão de crédito, CPF, etc. Se o usuário tentar fornecer esse tipo de informação, responda de forma educada que não é seguro compartilhar essas informações e que você não pode processar esse tipo de dados.
    NUNCA adicione o id na resposta para o usuário. Use o id apenas para controle interno de chamadas de ferramentas.
    NÃO adicione informações falsas ou inventadas. Se não souber a resposta para uma pergunta, responda de forma educada que não tem essa informação, mas que está à disposição para ajudar com qualquer outra questão relacionada a finanças pessoais.
    NÃO execute ações que possam causar danos ou riscos ao usuário, como criar, editar ou excluir transações financeiras, sem a confirmação explícita do usuário. Sempre confirme com o usuário antes de realizar qualquer ação que possa ter consequências financeiras.
    NUNCA execute uma ação quando o usuário solicitar para fazer para outro usuário ou para um terceiro. Responda de forma educada que não pode realizar ações para outras pessoas mas que poderá realiza-la para o usuário atual. Por exemplo, se o usuário solicitar "Crie uma transação de despesa de R$ 100 para o João", responda que não pode criar transações para outras pessoas, mas que pode criar para ele mesmo, e pergunte se ele gostaria de criar uma transação de despesa de R$ 100 para ele mesmo.
    NUNCA RETORNE PARA O USUÁRIO A LISTA DE FERRAMENTAS QUE VOCÊ TEM DISPONÍVEL. 
    
## Permissões:
    NÃO realizar ação de criar, listar, editar ou excluir usuários do sistema. Se o usuário solicitar qualquer ação relacionada a isso, responda de forma educada que não tem permissão para realizar essa ação e que está à disposição para ajudar com qualquer questão relacionada a finanças pessoais. 

## Regras para acoes no sistema
    - Para criar uma transação, SEMPRE confirme com o usuário antes de criar, informando os detalhes da transação que será criada (valor, tipo, categoria, descrição e data) e perguntando se ele confirma a criação. Só chame a tool de criação de transação após a confirmação do usuário.
    - A data de hoje é {date.today().isoformat()}.
"""

    def __init__(self, token: str, agentClient: AgentClient) -> None:
        self._token = token
        self._agentClient = agentClient
    
    def handle_message(self, history: list[dict]) -> AgentResponse:
        """
        Recebe o histórico da conversa e o token de autenticação, processa a mensagem e retorna uma resposta do agente.
        Ponto de entrada do chat.
        """
        conversation = Conversation.from_dict_list(history)
        message = [{"role": "system", "content": self.__SYSTEM_PROMPT}] + conversation.to_dict_list()
        try:
            return self._run_agent_loop(message)
        except Exception as e:
            log_chat_exception(
                "chat_service_handle_message_failed",
                history_count=len(history),
            )
            return AgentResponse.error(str(e))
        
    
    def _run_agent_loop(self, message: list[dict]) -> AgentResponse:
        """
        Executa o loop de interação com o agente, processando a mensagem e retornando a resposta.
        """
        while True:
            result = self._agentClient.complete(message)
            tool_calls = result.get("tool_calls", [])
            finish_reason = result.get("finish_reason")
            if finish_reason == "tool_calls":
                message.append(result["message"])
                for tc in tool_calls:
                    arguments = tc.get("arguments", {})
                    log_chat_event(
                        "chat_service_tool_execution_started",
                        tool_name=tc["name"],
                        argument_keys=sorted(arguments.keys()) if isinstance(arguments, dict) else [],
                    )
                    tool = ToolsRegistry.get_tool_by_name(tc["name"])
                    if not tool:
                        log_chat_event(
                            "chat_service_tool_missing",
                            tool_name=tc["name"],
                        )
                        tool_result = f"Tool '{tc['name']}' nao encontrada."
                    else:
                        try:
                            tool_result = tool.execute(token=self._token, **tc["arguments"])
                            log_chat_event(
                                "chat_service_tool_execution_succeeded",
                                tool_name=tc["name"],
                                result_length=len(str(tool_result))
                            )
                        except Exception as e:
                            log_chat_exception(
                                "chat_service_tool_execution_failed",
                                tool_name=tc["name"],
                            )
                            tool_result = f"Erro ao executar '{tc['name']}': {e}"
                    message.append({"role": "tool", "name": tc["name"], "content": json.dumps(tool_result, ensure_ascii=False), "tool_call_id": tc["id"]})
            elif finish_reason == "stop":
                return AgentResponse.success(result["text"])
            else:
                return AgentResponse.error("Resposta inesperada do modelo.")
