"""Public service layer for the accounts module.

Other modules must call these functions instead of touching this module's models.
"""

import uuid
from datetime import timedelta
from typing import Any

from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import F
from django.http import HttpRequest
from django.utils import timezone

from . import otp
from .emails import frontend_url, queue_email
from .models import TokenPurpose, User
from .tokens import consume_token, issue_token


class EmailAlreadyRegistered(Exception):
    """An account with this email exists (AUTH-04)."""


class InvalidCredentials(Exception):
    """Wrong email/password, or the account is locked. Never says which (SEC-04)."""


def split_full_name(full_name: str) -> tuple[str, str]:
    """Store a full name losslessly in first/last name: the last word becomes last_name."""
    parts = " ".join(full_name.split()).rsplit(" ", 1)
    return (parts[0], parts[1]) if len(parts) == 2 else (parts[0], "")


def create_user(email: str, password: str, **fields: Any) -> User:
    """Validate the password (SEC-01) and create the user.

    Raises ``ValidationError({"password": [...]})`` or ``EmailAlreadyRegistered``.
    """
    email = User.objects.normalize_email(email.strip())
    if User.objects.filter(email=email).exists():
        raise EmailAlreadyRegistered(email)
    candidate = User(email=email, **fields)
    try:
        validate_password(password, user=candidate)
    except ValidationError as exc:
        raise ValidationError({"password": exc.messages}) from exc
    try:
        with transaction.atomic():
            return User.objects.create_user(email=email, password=password, **fields)
    except IntegrityError as exc:  # lost a race with a concurrent registration
        raise EmailAlreadyRegistered(email) from exc


def get_user(user_id: uuid.UUID | str) -> User | None:
    return User.objects.filter(pk=user_id).first()


def effective_permissions(user: User) -> set[str]:
    """Permission codes the user holds right now (AUTH-03).

    Empty until spec 03 replaces this body with a call to ``org.services``.
    """
    return set()


def otp_enabled(user: User) -> bool:
    """Whether the user has confirmed two-factor authentication (AUTH-05)."""
    return otp.is_enabled(user)


def verify_otp(user: User, code: str) -> bool:
    """Check a TOTP code or consume a recovery code (AC-8)."""
    return otp.verify(user, code)


def get_user_by_email(email: str) -> User | None:
    return User.objects.filter(email=email.strip()).first()


def send_verification_email(user: User) -> None:
    """Issue a fresh 24-hour verification token (superseding older ones) and email it."""
    token = issue_token(user, TokenPurpose.VERIFY_EMAIL)
    queue_email(
        "verify_email",
        user.email,
        {"name": user.first_name, "link": frontend_url(f"/verify-email?token={token}")},
    )


def resend_verification_email(email: str) -> None:
    """Re-send only when the account exists and is unverified; callers always answer 202."""
    user = get_user_by_email(email)
    if user is not None and not user.email_verified and user.is_active:
        send_verification_email(user)


def verify_email(token: str) -> User:
    """Consume a verification token (FR-MEM-02). Raises InvalidToken / ExpiredToken."""
    user = consume_token(token, TokenPurpose.VERIFY_EMAIL)
    if not user.email_verified:
        user.email_verified = True
        user.save(update_fields=["email_verified"])
    return user


def authenticate_with_lockout(request: HttpRequest, email: str, password: str) -> User:
    """Check the password and apply the SEC-04 lockout.

    Every failure raises ``InvalidCredentials`` so the caller shows one generic message.
    Must run outside a rolled-back transaction, or failure counts would be lost.
    """
    user = get_user_by_email(email)
    now = timezone.now()
    if user is not None and user.locked_until and user.locked_until > now:
        User().set_password(password)  # same hashing cost as a real attempt
        raise InvalidCredentials
    authenticated = authenticate(request, username=email.strip(), password=password)
    if authenticated is None:
        if user is not None:
            _record_failed_login(user)
        raise InvalidCredentials
    assert isinstance(authenticated, User)
    if authenticated.failed_login_count or authenticated.locked_until:
        User.objects.filter(pk=authenticated.pk).update(failed_login_count=0, locked_until=None)
    return authenticated


def _record_failed_login(user: User) -> None:
    threshold = settings.ACCOUNTS_LOCKOUT_THRESHOLD
    minutes = settings.ACCOUNTS_LOCKOUT_MINUTES
    with transaction.atomic():
        User.objects.filter(pk=user.pk).update(failed_login_count=F("failed_login_count") + 1)
        locked = User.objects.filter(pk=user.pk, failed_login_count__gte=threshold).update(
            failed_login_count=0,
            locked_until=timezone.now() + timedelta(minutes=minutes),
        )
        if locked:
            queue_email(
                "account_locked",
                user.email,
                {
                    "name": user.first_name,
                    "attempts": threshold,
                    "minutes": minutes,
                    "reset_link": frontend_url("/forgot-password"),
                },
            )


def request_password_reset(email: str) -> None:
    """Email a 1-hour reset link if the account exists. Callers always answer 202."""
    user = get_user_by_email(email)
    if user is None or not user.is_active:
        return
    token = issue_token(user, TokenPurpose.PASSWORD_RESET)
    queue_email(
        "password_reset",
        user.email,
        {"name": user.first_name, "link": frontend_url(f"/reset-password?token={token}")},
    )


def reset_password(token: str, password: str) -> User:
    """Set a new password from a reset token (AUTH-02).

    Raises InvalidToken / ExpiredToken, or ``ValidationError({"password": [...]})`` without
    using up the token. Changing the password hash invalidates every existing session, and
    the reset also clears any login lockout.
    """
    with transaction.atomic():
        user = consume_token(token, TokenPurpose.PASSWORD_RESET)
        try:
            validate_password(password, user=user)
        except ValidationError as exc:
            raise ValidationError({"password": exc.messages}) from exc
        user.set_password(password)
        user.failed_login_count = 0
        user.locked_until = None
        user.save(update_fields=["password", "failed_login_count", "locked_until"])
    return user
