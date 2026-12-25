from collections.abc import Callable

from django.http import HttpRequest, HttpResponse

from .request_id import clean_incoming, new_ulid

REQUEST_ID_HEADER = "X-Request-ID"


class RequestIDMiddleware:
    """Expose a request ID on ``request.request_id`` and echo it in the response header."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        request_id = clean_incoming(request.headers.get(REQUEST_ID_HEADER)) or new_ulid()
        request.request_id = request_id  # type: ignore[attr-defined]
        response = self.get_response(request)
        response[REQUEST_ID_HEADER] = request_id
        return response
