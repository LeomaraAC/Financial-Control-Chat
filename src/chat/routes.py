from __future__ import annotations

from flask import Blueprint, request

from src.chat.application.chat_service import ChatService
from src.shared.chat_request_logger import log_chat_event, log_chat_exception
from src.chat.infrastructure.open_ai_client import OpenAiClient
from src.shared.auth.auth_guard import (
    get_authenticated_user,
    get_token,
    require_authentication,
)

agent_blueprint = Blueprint("agent", __name__)


@agent_blueprint.route("/chat", methods=["POST"])
@require_authentication
def chat() -> tuple[dict, int]:
    dados = request.get_json(silent=True)

    if not dados or "history" not in dados:
        return {"error": "Campo 'history' obrigatório"}, 400

    try:
        ai_client = OpenAiClient()
        chat_service = ChatService(token=get_token(), agentClient=ai_client)
        response = chat_service.handle_message(history=dados["history"])
    except Exception:
        authenticated_user = get_authenticated_user()
        log_chat_exception(
            "chat_request_unhandled_exception",
            user_id=authenticated_user.id
        )
        return {"error": "Erro interno do servidor"}, 500

    if not response.success:
        return {"error": response.error_message}, 500

    return {"response": response.text}, 200