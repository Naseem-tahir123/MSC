"""RFC 9457 problem details for every API error (SRS §12.1)."""

from http import HTTPStatus
from typing import Any

from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.http import Http404
from rest_framework import exceptions, status
from rest_framework.response import Response
from rest_framework.views import set_rollback

PROBLEM_CONTENT_TYPE = "application/problem+json"


class Conflict(exceptions.APIException):
    """The request conflicts with the current state of the resource (409)."""

    status_code = status.HTTP_409_CONFLICT
    default_detail = "The request conflicts with the current state of the resource."
    default_code = "conflict"


class UnprocessableEntity(exceptions.APIException):
    """A well-formed request that cannot be processed, e.g. an expired token (422).

    ``extra`` adds RFC 9457 extension members to the problem body.
    """

    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    default_detail = "The request could not be processed."
    default_code = "unprocessable"

    def __init__(
        self,
        detail: str | None = None,
        code: str | None = None,
        extra: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(detail, code)
        self.extra = extra or {}


def _problem_type(code: str) -> str:
    return f"/problems/{code.replace('_', '-')}"


def _first_code(detail: Any) -> str | None:
    if isinstance(detail, exceptions.ErrorDetail):
        return detail.code
    if isinstance(detail, list) and detail:
        return _first_code(detail[0])
    if isinstance(detail, dict) and detail:
        return _first_code(next(iter(detail.values())))
    return None


def problem_details_handler(exc: Exception, context: dict[str, Any]) -> Response | None:
    """Map DRF/Django exceptions to problem details; unhandled errors fall through to a 500."""
    if isinstance(exc, Http404):
        exc = exceptions.NotFound()
    elif isinstance(exc, DjangoPermissionDenied):
        exc = exceptions.PermissionDenied()
    if not isinstance(exc, exceptions.APIException):
        return None

    headers: dict[str, str] = {}
    if auth_header := getattr(exc, "auth_header", None):
        headers["WWW-Authenticate"] = auth_header
    if wait := getattr(exc, "wait", None):
        headers["Retry-After"] = f"{int(wait)}"

    status_code = exc.status_code
    body: dict[str, Any]
    if isinstance(exc, exceptions.ValidationError):
        status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
        errors = exc.detail if isinstance(exc.detail, dict) else {"non_field_errors": exc.detail}
        body = {
            "type": _problem_type("validation"),
            "title": "Validation failed",
            "status": status_code,
            "detail": "One or more fields are invalid.",
            "errors": errors,
        }
    else:
        detail = exc.detail
        code = getattr(exc, "default_code", None) or "error"
        if isinstance(detail, exceptions.ErrorDetail) and detail.code:
            code = detail.code
        elif isinstance(detail, (dict, list)):
            code = _first_code(detail) or code
        body = {
            "type": _problem_type(code),
            "title": HTTPStatus(status_code).phrase,
            "status": status_code,
            "detail": str(detail) if not isinstance(detail, (dict, list)) else None,
        }
        if isinstance(detail, dict):
            body["errors"] = detail
        if body["detail"] is None:
            body["detail"] = HTTPStatus(status_code).description

    body.update(getattr(exc, "extra", None) or {})
    request = context.get("request")
    body["request_id"] = getattr(request, "request_id", None)

    set_rollback()
    return Response(body, status=status_code, headers=headers, content_type=PROBLEM_CONTENT_TYPE)
