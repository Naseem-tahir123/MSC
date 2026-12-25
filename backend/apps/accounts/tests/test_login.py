from datetime import timedelta

import pytest
from django.core import mail
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User

from .conftest import PASSWORD

# Login is mounted non-atomic (failure counters must survive the 401), so these tests need
# real transactions rather than the per-test rollback wrapper.
pytestmark = pytest.mark.django_db(transaction=True)

LOGIN = "/api/v1/auth/login"
LOGOUT = "/api/v1/auth/logout"
CSRF = "/api/v1/auth/csrf"
GENERIC = "Email or password incorrect."

_ip = iter(range(1, 10_000))


def _login(client, email="asma@example.com", password=PASSWORD):
    # A fresh IP per attempt keeps the 5/min IP throttle out of lockout tests.
    n = next(_ip)
    return client.post(
        LOGIN,
        {"email": email, "password": password},
        format="json",
        REMOTE_ADDR=f"10.1.{n // 250}.{n % 250}",
    )


def test_login_success_returns_me(api_client, make_user):
    make_user()
    response = _login(api_client)
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["email"] == "asma@example.com"
    assert data["permissions"] == []
    assert "sessionid" in response.cookies


def test_login_email_is_case_insensitive(api_client, make_user):
    make_user()
    assert _login(api_client, email="ASMA@Example.com").status_code == 200


@pytest.mark.parametrize(
    ("email", "password"),
    [("asma@example.com", "wrong-password-1"), ("nobody@example.com", PASSWORD)],
)
def test_bad_credentials_give_generic_401(api_client, make_user, email, password):
    make_user()
    response = _login(api_client, email=email, password=password)
    assert response.status_code == 401
    body = response.json()
    assert body["detail"] == GENERIC
    assert body["type"] == "/problems/invalid-credentials"


def test_inactive_user_cannot_log_in(api_client, make_user):
    make_user(is_active=False)
    assert _login(api_client).status_code == 401


def test_login_422_on_missing_fields(api_client):
    response = api_client.post(LOGIN, {"email": "asma@example.com"}, format="json")
    assert response.status_code == 422
    assert "password" in response.json()["errors"]


# AC-3
def test_ten_failures_lock_account_for_15_minutes_and_email_once(api_client, make_user):
    user = make_user()
    for _ in range(9):
        assert _login(api_client, password="wrong-password-1").status_code == 401
    assert mail.outbox == []
    user.refresh_from_db()
    assert user.failed_login_count == 9

    response = _login(api_client, password="wrong-password-1")
    assert response.status_code == 401
    assert response.json()["detail"] == GENERIC
    user.refresh_from_db()
    assert user.locked_until is not None
    remaining = user.locked_until - timezone.now()
    assert timedelta(minutes=14) < remaining <= timedelta(minutes=15)
    assert len(mail.outbox) == 1
    assert "locked" in mail.outbox[0].subject
    assert mail.outbox[0].to == ["asma@example.com"]

    # Locked: even the right password fails with the same generic message, no more emails.
    locked = _login(api_client)
    assert locked.status_code == 401
    assert locked.json()["detail"] == GENERIC
    for _ in range(3):
        _login(api_client, password="wrong-password-1")
    assert len(mail.outbox) == 1


def test_lock_expires_after_15_minutes(api_client, make_user):
    user = make_user()
    User.objects.filter(pk=user.pk).update(locked_until=timezone.now() - timedelta(seconds=1))
    assert _login(api_client).status_code == 200
    user.refresh_from_db()
    assert user.locked_until is None


def test_success_resets_failure_counter(api_client, make_user):
    user = make_user()
    for _ in range(3):
        _login(api_client, password="wrong-password-1")
    assert _login(api_client).status_code == 200
    user.refresh_from_db()
    assert user.failed_login_count == 0


# AC-4
def test_login_ip_rate_limit(api_client, make_user):
    make_user()
    for _ in range(5):
        api_client.post(LOGIN, {"email": "x@example.com", "password": "p"}, format="json")
    response = api_client.post(LOGIN, {"email": "x@example.com", "password": "p"}, format="json")
    assert response.status_code == 429
    assert "Retry-After" in response


# AC-5
def test_session_id_rotates_on_login(make_user):
    make_user()
    client = APIClient()
    client.get(CSRF)
    session = client.session
    session["pre_login"] = True
    session.save()
    before = session.session_key
    client.cookies["sessionid"] = before
    assert _login(client).status_code == 200
    after = client.cookies["sessionid"].value
    assert after and after != before


def test_session_expires_after_14_days(api_client, make_user):
    make_user()
    response = _login(api_client)
    assert response.cookies["sessionid"]["max-age"] == 14 * 24 * 60 * 60
    assert response.cookies["sessionid"]["httponly"]
    assert response.cookies["sessionid"]["samesite"] == "Lax"


def test_logout_destroys_session(api_client, make_user):
    make_user()
    _login(api_client)
    assert api_client.post(LOGOUT).status_code == 204
    assert api_client.post(LOGOUT).status_code == 401


def test_logout_requires_auth(api_client):
    assert api_client.post(LOGOUT).status_code == 401


# AC-6
def test_login_without_csrf_token_is_403(make_user):
    make_user()
    client = APIClient(enforce_csrf_checks=True)
    response = client.post(LOGIN, {"email": "asma@example.com", "password": PASSWORD})
    assert response.status_code == 403
    assert response["Content-Type"] == "application/problem+json"


def test_login_with_csrf_bootstrap_succeeds_and_logout_needs_token(make_user):
    make_user()
    client = APIClient(enforce_csrf_checks=True)
    token = client.get(CSRF).json()["data"]["csrf_token"]
    assert "csrftoken" in client.cookies
    response = client.post(
        LOGIN,
        {"email": "asma@example.com", "password": PASSWORD},
        format="json",
        HTTP_X_CSRFTOKEN=token,
    )
    assert response.status_code == 200
    # The CSRF token rotates on login; the old one is rejected for unsafe requests.
    assert client.post(LOGOUT, HTTP_X_CSRFTOKEN="wrong").status_code == 403
    fresh = client.cookies["csrftoken"].value
    assert client.post(LOGOUT, HTTP_X_CSRFTOKEN=fresh).status_code == 204


def test_register_without_csrf_token_is_403():
    client = APIClient(enforce_csrf_checks=True)
    response = client.post(
        "/api/v1/auth/register",
        {"email": "n@example.com", "password": PASSWORD, "full_name": "New User"},
    )
    assert response.status_code == 403
