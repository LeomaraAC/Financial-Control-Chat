from __future__ import annotations

import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


LOG_FILE = Path(__file__).resolve().parents[3] / "logs" / "chat_requests.log"


def _serialize_for_log(value: object) -> str:
    if isinstance(value, Path):
        return str(value)
    return str(value)


def _build_handler() -> RotatingFileHandler:
    handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    return handler


def get_chat_logger() -> logging.Logger:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("chat.requests")
    logger.setLevel(logging.INFO)

    configured_path = str(LOG_FILE)
    current_paths = {
        getattr(handler, "baseFilename", None)
        for handler in logger.handlers
        if isinstance(handler, RotatingFileHandler)
    }

    if configured_path not in current_paths:
        logger.handlers.clear()
        logger.addHandler(_build_handler())

    logger.propagate = False
    return logger


def log_chat_event(event: str, **payload: object) -> None:
    get_chat_logger().info(
        "%s | %s",
        event,
        json.dumps(payload, ensure_ascii=False, default=_serialize_for_log),
    )


def log_chat_exception(event: str, **payload: object) -> None:
    get_chat_logger().exception(
        "%s | %s",
        event,
        json.dumps(payload, ensure_ascii=False, default=_serialize_for_log),
    )