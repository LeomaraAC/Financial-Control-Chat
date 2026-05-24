from __future__ import annotations


class AppError(Exception):
    status_code = 400
    error = "AppError"

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message

    def to_dict(self) -> dict:
        return {"error": self.error, "message": self.message}


class UnauthorizedError(AppError):
    status_code = 401
    error = "Unauthorized"


class InvalidTokenError(UnauthorizedError):
    error = "InvalidToken"


class TokenExpiredError(UnauthorizedError):
    error = "TokenExpired"


class ExternalAuthServiceError(UnauthorizedError):
    error = "AuthRefreshFailed"