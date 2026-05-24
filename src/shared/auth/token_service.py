from __future__ import annotations

from typing import Any

import jwt

from src.shared.auth.models import AuthenticatedUser
from src.shared.errors import InvalidTokenError, TokenExpiredError


class TokenService:
    def __init__(self, secret_key: str, algorithms: list[str]):
        self.secret_key = secret_key
        self.algorithms = algorithms

    def decode_access_token(self, token: str) -> AuthenticatedUser:
        payload = self._decode(token)
        token_type = payload.get("type")

        if token_type != "access":
            raise InvalidTokenError("Provided token is not an access token.")

        return self._build_user(payload)

    def _decode(self, token: str) -> dict[str, Any]:
        try:
            return jwt.decode(
                token,
                self.secret_key,
                algorithms=self.algorithms,
                options={"require": ["exp", "iat", "sub", "type"]},
            )
        except jwt.ExpiredSignatureError as error:
            raise TokenExpiredError("Token has expired.") from error
        except jwt.InvalidTokenError as error:
            raise InvalidTokenError("Token is invalid.") from error

    def _build_user(self, payload: dict[str, Any]) -> AuthenticatedUser:
        subject = payload.get("sub")

        if subject is None:
            raise InvalidTokenError("Token subject is missing.")

        try:
            user_id = int(subject)
        except (TypeError, ValueError) as error:
            raise InvalidTokenError("Token subject is invalid.") from error

        return AuthenticatedUser(
            id=user_id,
            name=payload.get("name") or payload.get("user_name"),
        )