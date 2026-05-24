from __future__ import annotations

from flask import Blueprint

from src.chat.application.get_chat_context import GetChatContextUseCase
from src.shared.auth.auth_guard import get_authenticated_user, require_authentication

agent_blueprint = Blueprint("agent", __name__)


def _get_chat_context_use_case() -> GetChatContextUseCase:
    return GetChatContextUseCase()


@agent_blueprint.get("/chat")
@require_authentication
def get_chat() -> tuple[dict, int]:
    import os
    print(os.environ.items(), flush=True) 
    response = _get_chat_context_use_case().execute(get_authenticated_user())
    return response, 200