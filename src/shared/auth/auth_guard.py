from __future__ import annotations

from functools import wraps

from flask import current_app, g, request

from src.shared.auth.models import AuthenticatedUser
from src.shared.errors import UnauthorizedError


def require_authentication(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        authentication_service = current_app.extensions["authentication_service"]
        result = authentication_service.authenticate(
            authorization_header=get_token(),
            refresh_token=request.headers.get("X-Refresh-Token"),
        )
        g.authenticated_user = result.user
        g.refreshed_access_token = result.refreshed_access_token
        return view_func(*args, **kwargs)

    return wrapped


def get_authenticated_user() -> AuthenticatedUser:
    user = getattr(g, "authenticated_user", None)
    if user is None:
        raise UnauthorizedError("No authenticated user in request context.")
    return user

def get_token() -> str:
    token = request.headers.get("Authorization")
    if not token:
        raise UnauthorizedError("No token provided in Authorization header.")
    return token