from collections.abc import Callable

from django.http import HttpRequest, HttpResponse

from .context import (
    RequestContext,
    client_ip,
    context_from_request,
    get_current_request_context,
    request_actor,
    reset_current_request_context,
    set_current_request_context,
)
from .request_id import clean_incoming, new_ulid

REQUEST_ID_HEADER = "X-Request-ID"


class RequestIDMiddleware:
    """Expose a request ID on ``request.request_id``, echo it in the response header and
    enter the request context with the ID and client IP."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        request_id = clean_incoming(request.headers.get(REQUEST_ID_HEADER)) or new_ulid()
        request.request_id = request_id  # type: ignore[attr-defined]
        token = set_current_request_context(
            RequestContext(request_id=request_id, ip=client_ip(request))
        )
        try:
            response = self.get_response(request)
        finally:
            reset_current_request_context(token)
        response[REQUEST_ID_HEADER] = request_id
        return response


class RequestContextMiddleware:
    """Add the authenticated actor to the request context.

    Must run after AuthenticationMiddleware so ``request.user`` is resolved, and after
    RequestIDMiddleware so the request ID and IP are already in the context.
    """

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        current = get_current_request_context() or context_from_request(request)
        context = RequestContext(
            request_id=current.request_id,
            ip=current.ip,
            actor=request_actor(request),
        )
        token = set_current_request_context(context)
        try:
            return self.get_response(request)
        finally:
            reset_current_request_context(token)
