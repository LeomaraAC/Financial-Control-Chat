from __future__ import annotations

from src.shared.auth.models import AuthenticatedUser


class GetChatContextUseCase:
    def execute(self, user: AuthenticatedUser) -> dict:
        return {
            "user": {
                "id": user.id,
                "name": user.name,
            }
        }