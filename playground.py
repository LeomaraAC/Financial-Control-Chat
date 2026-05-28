import json
import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


LOG_DIR = Path(__file__).resolve().parent / "logs"
LOG_FILE = LOG_DIR / "playground.log"


def configure_logger():
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))

    logger = logging.getLogger("playground")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    logger.addHandler(handler)
    logger.propagate = False
    return logger


def serialize_for_log(value):
    if hasattr(value, "model_dump"):
        try:
            return value.model_dump(mode="json")
        except TypeError:
            return value.model_dump()

    if isinstance(value, Path):
        return str(value)

    return str(value)


logger = configure_logger()


def log_event(event, **payload):
    logger.info(
        "%s | %s",
        event,
        json.dumps(payload, ensure_ascii=False, default=serialize_for_log),
    )


load_dotenv()
log_event("dotenv_loaded", log_file=LOG_FILE)

def get_categories_name(**kwargs):
    log_event("get_categories_name_called", kwargs=kwargs)
    categories = [{"id": 1, "name": "Alimentação"}, {"id": 2, "name": "Transporte"}, {"id": 3, "name": "Lazer"}]
    # return "Categorias: \n " + "\n ".join([f"ID {c['id']} | {c['name']}" for c in categories])
    log_event("get_categories_name_completed", result=categories)
    return categories

def get_transactions_by_category(**kwargs):
    log_event("get_transactions_by_category_called", kwargs=kwargs)
    transactions = [
        {"id": 1, "category_id": 1, "amount": 80.0, "description": "Almoço"},
        {"id": 2, "category_id": 2, "amount": 20.0, "description": "Uber"},
        {"id": 3, "category_id": 3, "amount": 100.0, "description": "Cinema"},
        {"id": 4, "category_id": 1, "amount": 30.0, "description": "Café da manhã"}
    ]
    category_id = kwargs.get("category_id")
    filtered_transactions = [t for t in transactions if t["category_id"] == category_id]
    if not filtered_transactions:
        result = "Nenhuma transação encontrada."
        log_event("get_transactions_by_category_completed", result=result)
        return result

    result = "Transações:\n " + "\n ".join([f"ID {t['id']} | {t['description']} | R${t['amount']}" for t in filtered_transactions])
    log_event("get_transactions_by_category_completed", result=result)
    return result


# "description": "Retorna os nomes das categorias disponíveis. CASO NÃO TENHA A LISTA DE CATEGORIAS DISPONÍVEIS, SEMPRE chamar antes de buscar transações por categoria.",
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_categories_name",
            "description": "Retorna os nomes das categorias disponíveis. Use apenas se ainda não houver lista de categorias disponível no histórico desta conversa",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_transactions_by_category",
            "description": "Retorna as transações de uma categoria específica. Depois de obter as transações, responda ao usuário em linguagem natural. REQUER o category_id obtido via get_categories_name.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category_id": {"type": "integer"}
                },
                "required": ["category_id"]
            }
        }
    }
]


# base_url="https://api.groq.com/openai/v1"
client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
)
log_event("openai_client_initialized", base_url="https://openrouter.ai/api/v1")

messages = [
    {"role": "system", "content": "Você é um assistente amigável. Responda sempre ao usuário em linguagem natural, mesmo que a resposta da ferramenta seja um JSON. Se a resposta da ferramenta for um JSON, extraia as informações relevantes e apresente de forma amigável para o usuário. NUNCA adicione o id na resposta para o usuário. Use o id apenas para controle interno de chamadas de ferramentas."}
]

available_functions = {
    "get_categories_name": get_categories_name,
    "get_transactions_by_category": get_transactions_by_category,
}
log_event(
    "playground_initialized",
    tools=tools,
    available_functions=list(available_functions),
)
MODEL = 'z-ai/glm-4.5-air:free'
while True:
    try:
        # print("ROLE:", messages[-1]["role"], flush=True)
        if messages[-1]["role"] == "assistant" or messages[-1]["role"] == "system":
            user_input = input("Você: ")
            log_event("user_input_received", content=user_input)

            if user_input.lower() in ["sair", "exit"]:
                log_event("playground_exit_requested", content=user_input)
                break

            messages.append({
                "role": "user",
                "content": user_input
            })
            log_event("user_message_appended", messages=messages)

        log_event(
            "chat_completion_request_started",
            model=MODEL,
            messages=messages,
            tools=tools,
            tool_choice="auto",
        )
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
            tool_choice="auto",
            extra_body={"reasoning": {"enabled": True}}
        )
        log_event("chat_completion_response_received", response=response)
        choice = response.choices[0]
        ai_msg = choice.message
        # print("Resposta bruta da AI:", choice, flush=True)
        # print('FINISH REASON:', choice.finish_reason, flush=True)
        if ai_msg.tool_calls:
            messages.append(ai_msg) # IMPORTANTE para manter o contexto das tool calls. SE NÃO FIZER ISSO, A AI VAI CHAMAR AS MESMAS FERRAMENTAS INFINITAMENTE, POIS O CONTEXTO DAS CHAMADAS ANTERIORES SE PERDE.
            log_event("assistant_tool_calls_appended", tool_calls=ai_msg.tool_calls, messages=messages)
            # print('LEN TOOL CALLS:', len(ai_msg.tool_calls), flush=True)
            for tc in ai_msg.tool_calls:
                try:
                    args = json.loads(tc.function.arguments or "{}") or {}
                except json.JSONDecodeError:
                    logger.exception("Erro ao decodificar argumentos da tool %s", tc.function.name)
                    raise

                log_event(
                    "tool_call_received",
                    tool_name=tc.function.name,
                    arguments=args,
                    tool_call_id=tc.id,
                )
                if tc.function.name in available_functions:
                    print(f"Executando função {tc.function.name} com argumentos {args}", flush=True)
                    result = available_functions[tc.function.name](**args)
                    log_event(
                        "tool_call_completed",
                        tool_name=tc.function.name,
                        result=result,
                        tool_call_id=tc.id,
                    )
                    # print(f"Resultado da função {tc.function.name}: {result}", flush=True)
                    print("---------------------------------------", flush=True)
                    tool_message = {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "name": tc.function.name,
                        "content": json.dumps(result, ensure_ascii=False),
                    }
                    messages.append(tool_message)
                    log_event("tool_message_appended", tool_message=tool_message, messages=messages)
                else:
                    logger.warning("Tool não encontrada: %s", tc.function.name)
        else:            
            print("AI:", ai_msg.content, flush=True)
            log_event(
                "assistant_response_generated",
                content=ai_msg.content,
                reasoning_details=getattr(ai_msg, "reasoning_details", None),
            )
            messages.append({
                "role": "assistant",
                "content": ai_msg.content,
                "reasoning_details": getattr(ai_msg, "reasoning_details", None)
            })
            log_event("assistant_message_appended", messages=messages)
    except KeyboardInterrupt:
        logger.info("Playground encerrado pelo usuário via KeyboardInterrupt")
        print("\nEncerrando playground.", flush=True)
        break
    except Exception:
        logger.exception("Erro não tratado no playground")
        raise

    # print(ai_msg, flush=True)

    # print("AI:", ai_msg.content)

    # messages.append({
    #     "role": "assistant",
    #     "content": ai_msg
    # })