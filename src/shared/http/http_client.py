from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Protocol

import requests


@dataclass(frozen=True)
class HttpResponse:
    status_code: int
    json_body: dict[str, Any] | None
    text: str


class HttpClient(Protocol):
    def post(
        self,
        url: str,
        headers: Mapping[str, str] | None = None,
        timeout: float | None = None,
    ) -> HttpResponse:
        raise NotImplementedError


class RequestsHttpClient:
    def post(
        self,
        url: str,
        headers: Mapping[str, str] | None = None,
        timeout: float | None = None,
    ) -> HttpResponse:
        response = requests.post(url, headers=headers, timeout=timeout)

        try:
            json_body = response.json()
        except ValueError:
            json_body = None

        return HttpResponse(
            status_code=response.status_code,
            json_body=json_body,
            text=response.text,
        )