from __future__ import annotations

from flask import Flask, jsonify, g
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

from config import get_config
from src.shared.auth.auth_client import AuthAPIClient
from src.shared.auth.auth_service import AuthenticationService
from src.shared.auth.token_service import TokenService
from src.shared.errors import AppError
from src.shared.http.http_client import RequestsHttpClient


def create_app(config_name: str | None = None, overrides: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(get_config(config_name))

    if overrides:
        app.config.update(overrides)

    _configure_cors(app)
    _register_services(app)
    _register_error_handlers(app)
    _register_response_hooks(app)
    _register_blueprints(app)

    @app.get("/health")
    def healthcheck() -> tuple[dict, int]:
        return {"status": "ok"}, 200

    return app


def _register_services(app: Flask) -> None:
    http_client = app.config.get("AUTH_HTTP_CLIENT") or RequestsHttpClient()
    token_service = TokenService(
        secret_key=app.config["JWT_SECRET_KEY"],
        algorithms=app.config["JWT_ALGORITHMS"],
    )
    auth_api_client = AuthAPIClient(
        base_url=app.config["API_BASE_URL"],
        refresh_path=app.config["AUTH_API_REFRESH_PATH"],
        timeout=app.config["REQUEST_TIMEOUT_SECONDS"],
        http_client=http_client,
    )
    app.extensions["authentication_service"] = AuthenticationService(
        token_service=token_service,
        auth_api_client=auth_api_client,
    )


def _configure_cors(app: Flask) -> None:
    CORS(
        app,
        resources={
            r"/agent/*": {
                "origins": app.config["CORS_ALLOWED_ORIGINS"],
                "allow_headers": app.config["CORS_ALLOW_HEADERS"],
                "expose_headers": app.config["CORS_EXPOSE_HEADERS"],
            }
        },
    )


def _register_blueprints(app: Flask) -> None:
    from src.chat.routes import agent_blueprint

    app.register_blueprint(agent_blueprint, url_prefix="/agent")


def _register_error_handlers(app: Flask) -> None:
    @app.errorhandler(AppError)
    def handle_app_error(error: AppError):
        return jsonify(error.to_dict()), error.status_code

    @app.errorhandler(HTTPException)
    def handle_http_exception(error: HTTPException):
        return jsonify({"error": error.name, "message": error.description}), error.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception):
        if app.config.get("TESTING"):
            raise error
        return jsonify({"error": "InternalServerError", "message": str(error)}), 500


def _register_response_hooks(app: Flask) -> None:
    @app.after_request
    def propagate_refreshed_token(response):
        refreshed_access_token = getattr(g, "refreshed_access_token", None)
        if refreshed_access_token:
            response.headers["X-Access-Token"] = refreshed_access_token
        return response