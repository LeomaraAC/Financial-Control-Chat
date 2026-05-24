from __future__ import annotations

from src.shared.http.http_client import HttpResponse
from tests.conftest import build_token


def test_get_agent_chat_returns_authenticated_user(client, secret_key):
    access_token = build_token(secret_key, user_id=1, name="maria")

    response = client.get(
        "/agent/chat",
        headers={"Authorization": f"Bearer {access_token}"},
    )

    assert response.status_code == 200
    assert response.get_json() == {"user": {"id": 1, "name": "maria"}}


def test_get_agent_chat_returns_401_without_token(client):
    response = client.get("/agent/chat")

    assert response.status_code == 401
    assert response.get_json() == {
        "error": "Unauthorized",
        "message": "Authorization header is required.",
    }


def test_get_agent_chat_refreshes_expired_access_token(
    client,
    secret_key,
    fake_http_client,
):
    expired_access_token = build_token(secret_key, expires_in_seconds=-5)
    refreshed_access_token = build_token(secret_key, expires_in_seconds=3600)
    fake_http_client.responses.append(
        HttpResponse(
            status_code=200,
            json_body={"access_token": refreshed_access_token},
            text="",
        )
    )

    response = client.get(
        "/agent/chat",
        headers={
            "Authorization": f"Bearer {expired_access_token}",
            "X-Refresh-Token": "refresh-token-value",
        },
    )

    assert response.status_code == 200
    assert response.get_json() == {"user": {"id": 1, "name": None}}
    assert response.headers["X-Access-Token"] == refreshed_access_token
    assert fake_http_client.calls == [
        {
            "url": "http://auth-api:5000/auth/refresh",
            "headers": {"Authorization": "Bearer refresh-token-value"},
            "timeout": 5,
        }
    ]


def test_get_agent_chat_returns_401_when_refresh_fails(
    client,
    secret_key,
    fake_http_client,
):
    expired_access_token = build_token(secret_key, expires_in_seconds=-5)
    fake_http_client.responses.append(
        HttpResponse(status_code=401, json_body={"error": "Unauthorized"}, text="")
    )

    response = client.get(
        "/agent/chat",
        headers={
            "Authorization": f"Bearer {expired_access_token}",
            "X-Refresh-Token": "refresh-token-value",
        },
    )

    assert response.status_code == 401
    assert response.get_json() == {
        "error": "AuthRefreshFailed",
        "message": "Unable to refresh access token.",
    }