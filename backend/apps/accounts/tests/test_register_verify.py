from datetime import timedelta

import pytest
from django.core import mail
from django.utils import timezone

from apps.accounts.models import EmailToken, User, UserStatus

from .conftest import PASSWORD, token_from_last_email

pytestmark = pytest.mark.django_db

REGISTER = "/api/v1/auth/register"
VERIFY = "/api/v1/auth/verify-email"
RESEND = "/api/v1/auth/verify-email/resend"


def _register(client, run_on_commit, **overrides):
    payload = {"email": "Asma@Example.com", "password": PASSWORD, "full_name": "Asma Bibi Khan"}
    payload.update(overrides)
    with run_on_commit():
        return client.post(REGISTER, payload, format="json")


# AC-1
def test_register_creates_unverified_user_and_sends_one_email(api_client, run_on_commit):
    response = _register(api_client, run_on_commit)
    assert response.status_code == 201
    data = response.json()["data"]
    assert data["email"] == "Asma@example.com"
    assert data["email_verified"] is False
    assert data["status"] == UserStatus.APPLICANT
    assert "password" not in data

    user = User.objects.get(email="asma@example.com")
    assert user.email_verified is False
    assert user.get_full_name() == "Asma Bibi Khan"
    assert user.check_password(PASSWORD)
    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == ["Asma@example.com"]
    assert "/verify-email?token=" in mail.outbox[0].body


def test_verify_link_sets_email_verified(api_client, run_on_commit):
    _register(api_client, run_on_commit)
    response = api_client.post(VERIFY, {"token": token_from_last_email()}, format="json")
    assert response.status_code == 200
    assert response.json()["data"]["email_verified"] is True
    assert User.objects.get().email_verified is True


def test_verify_link_just_before_24_hours_still_works(api_client, run_on_commit):
    _register(api_client, run_on_commit)
    EmailToken.objects.update(expires_at=timezone.now() + timedelta(minutes=1))
    response = api_client.post(VERIFY, {"token": token_from_last_email()}, format="json")
    assert response.status_code == 200


# AC-2
def test_expired_link_returns_422_with_resend_path(api_client, run_on_commit):
    _register(api_client, run_on_commit)
    EmailToken.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
    response = api_client.post(VERIFY, {"token": token_from_last_email()}, format="json")
    assert response.status_code == 422
    body = response.json()
    assert body["type"] == "/problems/token-expired"
    assert body["resend"] == RESEND
    assert User.objects.get().email_verified is False


def test_resend_issues_new_token_and_invalidates_old(api_client, run_on_commit):
    _register(api_client, run_on_commit)
    old = token_from_last_email()
    with run_on_commit():
        response = api_client.post(RESEND, {"email": "asma@example.com"}, format="json")
    assert response.status_code == 202
    assert len(mail.outbox) == 2
    new = token_from_last_email()
    assert new != old

    stale = api_client.post(VERIFY, {"token": old}, format="json")
    assert stale.status_code == 422
    assert stale.json()["type"] == "/problems/token-invalid"
    assert api_client.post(VERIFY, {"token": new}, format="json").status_code == 200


def test_used_link_returns_422(api_client, run_on_commit):
    _register(api_client, run_on_commit)
    token = token_from_last_email()
    api_client.post(VERIFY, {"token": token}, format="json")
    response = api_client.post(VERIFY, {"token": token}, format="json")
    assert response.status_code == 422


@pytest.mark.parametrize("email", ["nobody@example.com", "asma@example.com"])
def test_resend_is_always_202_and_silent_for_unknown_or_verified(
    api_client, run_on_commit, make_user, email
):
    make_user(email="asma@example.com", email_verified=True)
    with run_on_commit():
        response = api_client.post(RESEND, {"email": email}, format="json")
    assert response.status_code == 202
    assert mail.outbox == []


def test_resend_422_on_malformed_email(api_client):
    response = api_client.post(RESEND, {"email": "not-an-email"}, format="json")
    assert response.status_code == 422


# AUTH-04
def test_duplicate_email_returns_409_account_exists(api_client, run_on_commit, make_user):
    make_user(email="asma@example.com")
    response = _register(api_client, run_on_commit, email="ASMA@example.com")
    assert response.status_code == 409
    body = response.json()
    assert body["type"] == "/problems/account-exists"
    assert body["detail"] == (
        "An account with this email already exists. Log in or reset your password."
    )
    assert set(body) == {"type", "title", "status", "detail", "request_id"}
    assert mail.outbox == []


# AC-7
@pytest.mark.parametrize("password", ["short1!", "password1234", "1234567890123"])
def test_weak_password_is_rejected_with_422(api_client, run_on_commit, password):
    response = _register(api_client, run_on_commit, password=password)
    assert response.status_code == 422
    assert "password" in response.json()["errors"]
    assert not User.objects.exists()


@pytest.mark.parametrize(
    ("field", "value"),
    [("email", "nope"), ("full_name", "Al"), ("full_name", "x" * 101), ("password", "")],
)
def test_invalid_fields_return_422(api_client, run_on_commit, field, value):
    response = _register(api_client, run_on_commit, **{field: value})
    assert response.status_code == 422
    assert field in response.json()["errors"]


def test_register_rate_limited_to_3_per_hour(api_client, run_on_commit):
    for i in range(3):
        assert _register(api_client, run_on_commit, email=f"u{i}@example.com").status_code == 201
    response = _register(api_client, run_on_commit, email="u4@example.com")
    assert response.status_code == 429
    assert "Retry-After" in response
