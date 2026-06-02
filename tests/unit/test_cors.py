from __future__ import annotations


def test_agent_chat_options_includes_cors_headers(client):
    response = client.options(
        "/agent/chat",
        headers={
            "Origin": "http://localhost:4200",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": (
                "Authorization, Content-Type, X-Refresh-Token"
            ),
        },
    )

    assert response.status_code == 200
    assert response.headers["Access-Control-Allow-Origin"] == "http://localhost:4200"
    assert "POST" in response.headers["Access-Control-Allow-Methods"]

    allowed_headers = response.headers["Access-Control-Allow-Headers"]
    assert "Authorization" in allowed_headers
    assert "Content-Type" in allowed_headers
    assert "X-Refresh-Token" in allowed_headers