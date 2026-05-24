from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AuthenticatedUser:
    id: int
    name: str | None = None


@dataclass(frozen=True)
class AuthenticationResult:
    user: AuthenticatedUser
    refreshed_access_token: str | None = None