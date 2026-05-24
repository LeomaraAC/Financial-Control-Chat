from __future__ import annotations

from src.shared.auth.auth_client import AuthAPIClient
from src.shared.auth.models import AuthenticationResult
from src.shared.auth.token_service import TokenService
from src.shared.errors import TokenExpiredError, UnauthorizedError


class AuthenticationService:
    def __init__(self, token_service: TokenService, auth_api_client: AuthAPIClient):
        self.token_service = token_service
        self.auth_api_client = auth_api_client

    def authenticate(
        self,
        authorization_header: str | None,
        refresh_token: str | None,
    ) -> AuthenticationResult:
        access_token = self._extract_bearer_token(authorization_header)

        try:
            user = self.token_service.decode_access_token(access_token)
            return AuthenticationResult(user=user)
        except TokenExpiredError:
            if not refresh_token:
                raise TokenExpiredError(
                    "Token has expired and no refresh token was provided."
                )

            new_access_token = self.auth_api_client.refresh_access_token(refresh_token)
            user = self.token_service.decode_access_token(new_access_token)
            return AuthenticationResult(
                user=user,
                refreshed_access_token=new_access_token,
            )

    def _extract_bearer_token(self, authorization_header: str | None) -> str:
        if not authorization_header:
            raise UnauthorizedError("Authorization header is required.")

        scheme, _, token = authorization_header.partition(" ")
        if scheme.lower() != "bearer" or not token:
            raise UnauthorizedError("Authorization header must use Bearer token.")

        return token.strip()