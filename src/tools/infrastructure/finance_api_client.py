from typing import Any

import requests

from config import Config


class FinanceApiClient:
    __headers: dict[str, str]

    def __init__(self, token: str):
        self.__headers = {"Authorization": self._build_authorization_header(token)}

    @staticmethod
    def _build_authorization_header(token: str) -> str:
        if token.lower().startswith("bearer "):
            return token
        return f"Bearer {token}"
    
    def get(self, path: str, params: dict | None = None) -> Any:
        response = requests.get(
            url=f"{Config.API_BASE_URL}/{path}",
            headers=self.__headers,
            params=params,
            timeout=Config.REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        return response.json()

    def post(self, path: str, body: dict) -> Any:
        response = requests.post(
            url=f"{Config.API_BASE_URL}/{path}",
            headers=self.__headers,
            json=body,
            timeout=Config.REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        return response.json()
