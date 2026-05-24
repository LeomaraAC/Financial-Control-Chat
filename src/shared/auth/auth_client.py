from __future__ import annotations

from src.shared.errors import ExternalAuthServiceError
from src.shared.http.http_client import HttpClient


class AuthAPIClient:
    def __init__(
        self,
        base_url: str,
        refresh_path: str,
        timeout: float,
        http_client: HttpClient,
    ):
        self.base_url = base_url.rstrip("/")
        self.refresh_path = refresh_path
        self.timeout = timeout
        self.http_client = http_client

    def refresh_access_token(self, refresh_token: str) -> str:
        response = self.http_client.post(
            url=self._build_refresh_url(),
            headers={"Authorization": f"Bearer {refresh_token}"},
            timeout=self.timeout,
        )

        access_token = (response.json_body or {}).get("access_token")
        if response.status_code != 200 or not access_token:
            raise ExternalAuthServiceError("Unable to refresh access token.")

        return access_token

    def _build_refresh_url(self) -> str:
        return f"{self.base_url}/{self.refresh_path.lstrip('/')}"