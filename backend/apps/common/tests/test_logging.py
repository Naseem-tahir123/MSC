import io
import json
import logging
from datetime import datetime

import pytest
from django.conf import settings
from django.urls import path
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.common.logging import JsonFormatter, RequestIDFilter

test_logger = logging.getLogger("msc.test.logging")


@api_view(["GET"])
@permission_classes([AllowAny])
def log_view(request):
    test_logger.info("hello %s", "world")
    return Response({"ok": True})


urlpatterns = [path("log", log_view)]

pytestmark = [pytest.mark.urls(__name__)]


@pytest.fixture
def log_lines():
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonFormatter())
    handler.addFilter(RequestIDFilter())
    old_handlers = list(test_logger.handlers)
    old_propagate = test_logger.propagate
    old_level = test_logger.level
    test_logger.handlers = [handler]
    test_logger.propagate = False
    test_logger.setLevel(logging.INFO)
    try:
        yield stream
    finally:
        test_logger.handlers = old_handlers
        test_logger.propagate = old_propagate
        test_logger.setLevel(old_level)


def _parse_lines(stream: io.StringIO) -> list[dict]:
    lines = [line for line in stream.getvalue().splitlines() if line.strip()]
    assert lines
    return [json.loads(line) for line in lines]


@pytest.mark.django_db
def test_log_line_is_json_with_request_id(api_client, log_lines):
    response = api_client.get("/log", HTTP_X_REQUEST_ID="caddy-log-123")
    assert response.status_code == 200

    records = _parse_lines(log_lines)
    assert len(records) == 1
    record = records[0]
    assert set(record) == {"ts", "level", "logger", "message", "request_id"}
    assert record["request_id"] == "caddy-log-123"
    assert record["level"] == "INFO"
    assert record["logger"] == "msc.test.logging"
    assert record["message"] == "hello world"
    ts = datetime.fromisoformat(record["ts"])
    assert ts.tzinfo is not None


def test_log_outside_request_has_null_request_id(log_lines):
    test_logger.warning("background job")

    record = _parse_lines(log_lines)[0]
    assert record["request_id"] is None
    assert record["level"] == "WARNING"
    assert record["message"] == "background job"


def test_log_exception_includes_traceback(log_lines):
    try:
        raise ValueError("boom")
    except ValueError:
        test_logger.exception("failed")

    record = _parse_lines(log_lines)[0]
    assert set(record) == {"ts", "level", "logger", "message", "request_id", "exception"}
    assert record["level"] == "ERROR"
    assert "ValueError: boom" in record["exception"]


def test_base_logging_config_uses_json_formatter_and_request_id_filter():
    handler = settings.LOGGING["handlers"]["console"]
    assert handler["formatter"] == "json"
    assert handler["filters"] == ["request_id"]
    assert settings.LOGGING["formatters"]["json"]["()"] == "apps.common.logging.JsonFormatter"
    assert settings.LOGGING["filters"]["request_id"]["()"] == "apps.common.logging.RequestIDFilter"
    assert settings.LOGGING["root"]["handlers"] == ["console"]
