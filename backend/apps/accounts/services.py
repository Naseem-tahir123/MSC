"""Public service layer for the accounts module.

Other modules must call these functions instead of touching this module's models.
"""

import uuid
from typing import Any

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from .emails import frontend_url, queue_email
from .models import TokenPurpose, User
from .tokens import consume_token, issue_token


class EmailAlreadyRegistered(Exception):
    """An account with this email exists (AUTH-04)."""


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
