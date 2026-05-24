from __future__ import annotations

from datetime import datetime, timedelta, timezone

import jwt
import pytest

from src.app_factory import create_app
from src.shared.http.http_client import HttpResponse


class FakeHttpClient:
    def __init__(self, responses: list[HttpResponse] | None = None):
        self.responses = responses or []
        self.calls: list[dict] = []

    def post(self, url: str, headers=None, timeout=None) -> HttpResponse:
        self.calls.append({"url": url, "headers": headers, "timeout": timeout})
        if not self.responses:
            return HttpResponse(status_code=500, json_body=None, text="")
        return self.responses.pop(0)


@pytest.fixture
def secret_key() -> str:
    return "development-jwt-secret-key-with-32-bytes"


@pytest.fixture
def fake_http_client() -> FakeHttpClient:
    return FakeHttpClient()


@pytest.fixture
def app(secret_key: str, fake_http_client: FakeHttpClient):
    app = create_app(
        "testing",
        overrides={
            "JWT_SECRET_KEY": secret_key,
            "JWT_ALGORITHMS": ["HS256"],
            "AUTH_HTTP_CLIENT": fake_http_client,
            "AUTH_API_BASE_URL": "http://auth-api:5000",
            "AUTH_API_REFRESH_PATH": "/auth/refresh",
        },
    )
    app.config.update(TESTING=True)
    return app


@pytest.fixture
def client(app):
    return app.test_client()


def build_token(
    secret_key: str,
    user_id: int = 1,
    token_type: str = "access",
    expires_in_seconds: int = 3600,
    name: str | None = None,
) -> str:
    issued_at = datetime.now(tz=timezone.utc)
    payload = {
        "sub": str(user_id),
        "type": token_type,
        "iat": issued_at,
        "exp": issued_at + timedelta(seconds=expires_in_seconds),
    }
    if name is not None:
        payload["name"] = name
    return jwt.encode(payload, secret_key, algorithm="HS256")