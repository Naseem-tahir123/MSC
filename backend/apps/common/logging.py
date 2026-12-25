"""Structured JSON logging with request IDs (NFR-11, AC-4). Uses only the stdlib."""

import json
import logging
from datetime import UTC, datetime
from typing import Any

from .context import current_request_id


class RequestIDFilter(logging.Filter):
    """Attach the current request's ID to every log record (None outside a request)."""

    def filter(self, record: logging.LogRecord) -> bool:
        if not hasattr(record, "request_id"):
            record.request_id = current_request_id()  # type: ignore[attr-defined]
        return True


class JsonFormatter(logging.Formatter):
    """Format each record as one JSON object with the required observability fields."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.fromtimestamp(record.created, tz=UTC).isoformat().replace("+00:00", "Z"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "request_id": getattr(record, "request_id", current_request_id()),
        }
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        if record.stack_info:
            payload["stack"] = self.formatStack(record.stack_info)
        return json.dumps(payload, default=str)
