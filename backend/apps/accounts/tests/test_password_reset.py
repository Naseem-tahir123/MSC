from datetime import timedelta

import pytest
from django.core import mail
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import EmailToken, User

from .conftest import PASSWORD, token_from_last_email

pytestmark = pytest.mark.django_db

REQUEST = "/api/v1/auth/password-reset"
CONFIRM = "/api/v1/auth/password-reset/confirm"
NEW_PASSWORD = "apricot-orchard-77"


def _request_reset(client, run_on_commit, email="asma@example.com"):
    with run_on_commit():
        return client.post(REQUEST, {"email": email}, format="json")


def test_request_sends_reset_link(api_client, run_on_commit, make_user):
    make_user()
    response = _request_reset(api_client, run_on_commit, email="ASMA@example.com")
    assert response.status_code == 202
    assert len(mail.outbox) == 1
    assert "/reset-password?token=" in mail.outbox[0].body


@pytest.mark.parametrize("active", [True, False])
def test_request_is_always_202_without_revealing_accounts(
    api_client, run_on_commit, make_user, active
):
    make_user(is_active=active)
    email = "nobody@example.com" if active else "asma@example.com"
    response = _request_reset(api_client, run_on_commit, email=email)
    assert response.status_code == 202
    assert mail.outbox == []


def test_request_422_on_malformed_email(api_client):
    assert api_client.post(REQUEST, {"email": "nope"}, format="json").status_code == 422


def test_confirm_sets_new_password(api_client, run_on_commit, make_user):
    user = make_user()
    _request_reset(api_client, run_on_commit)
    response = api_client.post(
        CONFIRM, {"token": token_from_last_email(), "password": NEW_PASSWORD}, format="json"
    )
    assert response.status_code == 204
    user.refresh_from_db()
    assert user.check_password(NEW_PASSWORD)
    assert not user.check_password(PASSWORD)


def test_reset_invalidates_existing_sessions(run_on_commit, make_user):
    user = make_user()
    other_device = APIClient()
    other_device.force_login(user)

    anonymous = APIClient()
    _request_reset(anonymous, run_on_commit)
    anonymous.post(
        CONFIRM, {"token": token_from_last_email(), "password": NEW_PASSWORD}, format="json"
    )
    assert other_device.post("/api/v1/auth/logout").status_code == 401


def test_reset_clears_lockout(api_client, run_on_commit, make_user):
    user = make_user()
    User.objects.filter(pk=user.pk).update(
        failed_login_count=4, locked_until=timezone.now() + timedelta(minutes=10)
    )
    _request_reset(api_client, run_on_commit)
    api_client.post(
        CONFIRM, {"token": token_from_last_email(), "password": NEW_PASSWORD}, format="json"
    )
    user.refresh_from_db()
    assert user.failed_login_count == 0
    assert user.locked_until is None


def test_reset_token_is_single_use(api_client, run_on_commit, make_user):
    make_user()
    _request_reset(api_client, run_on_commit)
    token = token_from_last_email()
    api_client.post(CONFIRM, {"token": token, "password": NEW_PASSWORD}, format="json")
    response = api_client.post(
        CONFIRM, {"token": token, "password": "another-pass-99"}, format="json"
    )
    assert response.status_code == 422
    assert response.json()["type"] == "/problems/token-invalid"


def test_expired_reset_token_returns_422(api_client, run_on_commit, make_user):
    make_user()
    _request_reset(api_client, run_on_commit)
    EmailToken.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
    response = api_client.post(
        CONFIRM, {"token": token_from_last_email(), "password": NEW_PASSWORD}, format="json"
    )
    assert response.status_code == 422
    assert response.json()["type"] == "/problems/token-expired"


def test_weak_password_is_422_and_keeps_token_usable(api_client, run_on_commit, make_user):
    make_user()
    _request_reset(api_client, run_on_commit)
    token = token_from_last_email()
    weak = api_client.post(CONFIRM, {"token": token, "password": "password123"}, format="json")
    assert weak.status_code == 422
    assert "password" in weak.json()["errors"]
    ok = api_client.post(CONFIRM, {"token": token, "password": NEW_PASSWORD}, format="json")
    assert ok.status_code == 204


def test_verify_token_cannot_reset_password(api_client, run_on_commit, make_user):
    from apps.accounts.services import send_verification_email

    user = make_user()
    with run_on_commit():
        send_verification_email(user)
    response = api_client.post(
        CONFIRM, {"token": token_from_last_email(), "password": NEW_PASSWORD}, format="json"
    )
    assert response.status_code == 422
