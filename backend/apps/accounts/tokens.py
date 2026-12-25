"""One-time email tokens: hashed at rest, expiring, single use, superseded on re-issue."""

import hashlib
import secrets
from datetime import timedelta

from django.utils import timezone

from .models import EmailToken, TokenPurpose, User

TOKEN_TTL = {
    TokenPurpose.VERIFY_EMAIL: timedelta(hours=24),  # FR-MEM-02
    TokenPurpose.PASSWORD_RESET: timedelta(hours=1),
}


class TokenError(Exception):
    """Base for token failures. Views turn these into 422 problem details."""


class InvalidToken(TokenError):
    """Unknown, already used, superseded or issued for another purpose."""


class ExpiredToken(TokenError):
    """Valid token whose lifetime has passed. The user can ask for a new one."""

    def __init__(self, user: User) -> None:
        super().__init__("Token expired")
        self.user = user


def hash_token(raw: str) -> str:
    return hashlib.sha256(raw.encode()).hexdigest()


def issue_token(user: User, purpose: TokenPurpose) -> str:
    """Create a token for ``purpose`` and invalidate the user's older unused ones.

    Returns the raw token; it is only ever placed in the emailed link.
    """
    now = timezone.now()
    EmailToken.objects.filter(user=user, purpose=purpose, used_at__isnull=True).update(used_at=now)
    raw = secrets.token_urlsafe(32)
    EmailToken.objects.create(
        user=user,
        purpose=purpose,
        token_hash=hash_token(raw),
        expires_at=now + TOKEN_TTL[purpose],
    )
    return raw


def consume_token(raw: str, purpose: TokenPurpose) -> User:
    """Mark the token used and return its user, or raise InvalidToken / ExpiredToken."""
    if not raw:
        raise InvalidToken("Token missing")
    token = (
        EmailToken.objects.select_for_update()
        .select_related("user")
        .filter(token_hash=hash_token(raw), purpose=purpose)
        .first()
    )
    if token is None or token.used_at is not None:
        raise InvalidToken("Token invalid or already used")
    now = timezone.now()
    if token.expires_at <= now:
        raise ExpiredToken(token.user)
    token.used_at = now
    token.save(update_fields=["used_at", "updated_at"])
    return token.user
