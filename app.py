from __future__ import annotations

from src.app_factory import create_app


application = create_app()


if __name__ == "__main__":
    application.run(host="0.0.0.0", port=application.config["PORT"])