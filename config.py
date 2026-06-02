from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _as_list(value: str | None, default: list[str]) -> list[str]:
    if value is None:
        return default

    resolved = [item.strip() for item in value.split(",") if item.strip()]
    return resolved or default


class Config:
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.getenv("SECRET_KEY", "chat-api-secret")
    PORT = int(os.getenv("PORT", "5000"))
    CORS_ALLOWED_ORIGINS = _as_list(
        os.getenv("CORS_ALLOWED_ORIGINS"),
        ["http://localhost:4200"],
    )
    CORS_ALLOW_HEADERS = _as_list(
        os.getenv("CORS_ALLOW_HEADERS"),
        ["Authorization", "Content-Type", "X-Refresh-Token"],
    )
    CORS_EXPOSE_HEADERS = _as_list(
        os.getenv("CORS_EXPOSE_HEADERS"),
        ["X-Access-Token"],
    )
    JWT_SECRET_KEY = os.getenv(
        "JWT_SECRET_KEY",
        "development-jwt-secret-key-with-32-bytes",
    )
    JWT_ALGORITHMS = _as_list(os.getenv("JWT_ALGORITHMS"), ["HS256"])
    API_BASE_URL = os.getenv(
        "API_BASE_URL",
        "http://host.docker.internal:5000",
    )
    AUTH_API_REFRESH_PATH = os.getenv("AUTH_API_REFRESH_PATH", "/auth/refresh")
    REQUEST_TIMEOUT_SECONDS = float(os.getenv("REQUEST_TIMEOUT_SECONDS", "5"))
    PROPAGATE_EXCEPTIONS = False


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    PROPAGATE_EXCEPTIONS = True


class ProductionConfig(Config):
    pass


CONFIG_MAP = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def get_config(config_name: str | None = None) -> type[Config]:
    resolved_name = (config_name or os.getenv("FLASK_ENV") or "development").lower()
    return CONFIG_MAP.get(resolved_name, DevelopmentConfig)