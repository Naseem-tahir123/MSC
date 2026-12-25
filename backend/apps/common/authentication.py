from typing import Any

from rest_framework import authentication
from rest_framework.request import Request


class SessionAuthentication(authentication.SessionAuthentication):
    """Session auth for the SPA.

    - Answers 401 (not 403) to unauthenticated requests.
    - Enforces CSRF on every unsafe request, including anonymous ones (login, register),
      so login CSRF is blocked too (AC-6). Safe methods pass the CSRF check untouched.
    """

    def authenticate(self, request: Request) -> tuple[Any, None] | None:
        result = super().authenticate(request)
        if result is None:
            self.enforce_csrf(request)
        return result

    def authenticate_header(self, request: Request) -> str:
        return "Session"
