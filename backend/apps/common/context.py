"""Per-request context available to services, the audit log and logging (spec 02).

RequestIDMiddleware enters the context with the request ID and client IP as soon as a
request starts; RequestContextMiddleware then adds the authenticated actor once
AuthenticationMiddleware has resolved ``request.user``.
"""

from __future__ import annotations

from contextvars import ContextVar, Token
from dataclasses import dataclass
from ipaddress import ip_address
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from django.http import HttpRequest

    from apps.accounts.models import User


@dataclass(frozen=True)
class RequestContext:
    request_id: str | None = None
    ip: str | None = None
    actor: User | None = None


_current: ContextVar[RequestContext | None] = ContextVar("request_context", default=None)


def get_current_request_context() -> RequestContext | None:
    return _current.get()


def set_current_request_context(context: RequestContext) -> Token[RequestContext | None]:
    return _current.set(context)


def reset_current_request_context(token: Token[RequestContext | None]) -> None:
    _current.reset(token)


def current_request_id() -> str | None:
    context = _current.get()
    return context.request_id if context else None


def _valid_ip(value: str) -> str | None:
    value = value.strip()
    if not value:
        return None
    try:
        return str(ip_address(value))
    except ValueError:
        return None


def client_ip(request: HttpRequest) -> str | None:
    """The client IP: first X-Forwarded-For hop from Caddy, else REMOTE_ADDR."""
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        ip = _valid_ip(forwarded.split(",", 1)[0])
        if ip is not None:
            return ip
    return _valid_ip(str(request.META.get("REMOTE_ADDR") or ""))


def request_actor(request: HttpRequest) -> User | None:
    user = getattr(request, "user", None)
    if user is not None and getattr(user, "is_authenticated", False):
        return user  # type: ignore[no-any-return]
    return None


def context_from_request(request: HttpRequest) -> RequestContext:
    return RequestContext(
        request_id=getattr(request, "request_id", None),
        ip=client_ip(request),
        actor=request_actor(request),
    )
