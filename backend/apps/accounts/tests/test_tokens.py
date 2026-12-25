from datetime import timedelta

import pytest
from django.utils import timezone

from apps.accounts.models import EmailToken, TokenPurpose, User
from apps.accounts.tokens import (
    ExpiredToken,
    InvalidToken,
    consume_token,
    hash_token,
    issue_token,
)

pytestmark = pytest.mark.django_db


@pytest.fixture
def user():
    return User.objects.create_user(email="t@example.com", password="x" * 12)


def test_only_the_hash_is_stored(user):
    raw = issue_token(user, TokenPurpose.VERIFY_EMAIL)
    token = EmailToken.objects.get()
    assert token.token_hash == hash_token(raw)
    assert len(token.token_hash) == 64
    assert raw not in token.token_hash


def test_verify_token_expires_after_24_hours_and_reset_after_1(user):
    before = timezone.now()
    issue_token(user, TokenPurpose.VERIFY_EMAIL)
    issue_token(user, TokenPurpose.PASSWORD_RESET)
    verify = EmailToken.objects.get(purpose=TokenPurpose.VERIFY_EMAIL)
    reset = EmailToken.objects.get(purpose=TokenPurpose.PASSWORD_RESET)
    assert timedelta(hours=24) <= verify.expires_at - before < timedelta(hours=24, minutes=1)
    assert timedelta(hours=1) <= reset.expires_at - before < timedelta(hours=1, minutes=1)


def test_consume_returns_user_and_is_single_use(user):
    raw = issue_token(user, TokenPurpose.VERIFY_EMAIL)
    assert consume_token(raw, TokenPurpose.VERIFY_EMAIL) == user
    with pytest.raises(InvalidToken):
        consume_token(raw, TokenPurpose.VERIFY_EMAIL)


def test_expired_token_raises_with_user(user):
    raw = issue_token(user, TokenPurpose.VERIFY_EMAIL)
    EmailToken.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
    with pytest.raises(ExpiredToken) as exc:
        consume_token(raw, TokenPurpose.VERIFY_EMAIL)
    assert exc.value.user == user
    assert EmailToken.objects.get().used_at is None


def test_new_token_supersedes_older_unused_one(user):
    old = issue_token(user, TokenPurpose.VERIFY_EMAIL)
    new = issue_token(user, TokenPurpose.VERIFY_EMAIL)
    with pytest.raises(InvalidToken):
        consume_token(old, TokenPurpose.VERIFY_EMAIL)
    assert consume_token(new, TokenPurpose.VERIFY_EMAIL) == user


def test_supersede_is_per_purpose(user):
    verify = issue_token(user, TokenPurpose.VERIFY_EMAIL)
    issue_token(user, TokenPurpose.PASSWORD_RESET)
    assert consume_token(verify, TokenPurpose.VERIFY_EMAIL) == user


def test_token_for_other_purpose_is_invalid(user):
    raw = issue_token(user, TokenPurpose.PASSWORD_RESET)
    with pytest.raises(InvalidToken):
        consume_token(raw, TokenPurpose.VERIFY_EMAIL)


@pytest.mark.parametrize("raw", ["", "not-a-token"])
def test_unknown_token_is_invalid(raw):
    with pytest.raises(InvalidToken):
        consume_token(raw, TokenPurpose.VERIFY_EMAIL)
