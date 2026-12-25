import time
from unittest import mock

import pytest
from django_otp.oath import TOTP
from django_otp.plugins.otp_static.models import StaticToken
from django_otp.plugins.otp_totp.models import TOTPDevice
from rest_framework.test import APIClient

from .conftest import PASSWORD

# Several 2FA endpoints are non-atomic (throttle counters must survive errors).
pytestmark = pytest.mark.django_db(transaction=True)

SETUP = "/api/v1/me/2fa/setup"
CONFIRM = "/api/v1/me/2fa/confirm"
DISABLE = "/api/v1/me/2fa/disable"
LOGIN = "/api/v1/auth/login"
LOGIN_OTP = "/api/v1/auth/login/otp"
ME = "/api/v1/me"


def code_for(device: TOTPDevice, steps_ahead: int = 0) -> str:
    """A valid code; ``steps_ahead`` avoids django-otp's no-reuse rule within one test."""
    totp = TOTP(device.bin_key, device.step, device.t0, device.digits, device.drift)
    totp.time = time.time() + steps_ahead * device.step
    return f"{totp.token():06d}"


@pytest.fixture
def user(make_user):
    return make_user()


@pytest.fixture
def client_for(user):
    client = APIClient()
    client.force_login(user)
    return client


@pytest.fixture
def enrolled(client_for, user):
    """User with 2FA on; returns (device, recovery_codes)."""
    client_for.post(SETUP)
    device = TOTPDevice.objects.get(user=user)
    codes = client_for.post(CONFIRM, {"code": code_for(device)}, format="json").json()["data"]
    device.refresh_from_db()
    return device, codes["recovery_codes"]


def _password_step(client):
    return client.post(LOGIN, {"email": "asma@example.com", "password": PASSWORD}, format="json")


# Enrolment
def test_setup_returns_secret_and_qr(client_for, user):
    response = client_for.post(SETUP)
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["otpauth_url"].startswith("otpauth://totp/")
    assert "issuer=MSC" in data["otpauth_url"]
    assert data["qr_svg"].startswith("data:image/svg+xml;base64,")
    assert len(data["secret"]) >= 16
    assert TOTPDevice.objects.get(user=user).confirmed is False


def test_setup_again_replaces_unconfirmed_device(client_for, user):
    client_for.post(SETUP)
    client_for.post(SETUP)
    assert TOTPDevice.objects.filter(user=user).count() == 1


def test_confirm_enables_2fa_and_returns_10_recovery_codes(client_for, user, enrolled):
    device, codes = enrolled
    assert device.confirmed is True
    assert len(codes) == 10
    assert len(set(codes)) == 10
    assert client_for.get(ME).json()["data"]["otp_enabled"] is True


def test_confirm_wrong_code_is_422(client_for, user):
    client_for.post(SETUP)
    response = client_for.post(CONFIRM, {"code": "000000"}, format="json")
    assert response.status_code == 422
    assert "code" in response.json()["errors"]
    assert TOTPDevice.objects.get(user=user).confirmed is False


def test_confirm_without_setup_is_409(client_for):
    assert client_for.post(CONFIRM, {"code": "123456"}, format="json").status_code == 409


def test_setup_when_already_enabled_is_409(client_for, enrolled):
    assert client_for.post(SETUP).status_code == 409


@pytest.mark.parametrize("path", [SETUP, CONFIRM, DISABLE])
def test_2fa_endpoints_require_auth(api_client, path):
    assert api_client.post(path, {"code": "123456"}, format="json").status_code == 401


# AC-8: login with 2FA
def test_password_alone_gives_partial_session_only(enrolled):
    client = APIClient()
    response = _password_step(client)
    assert response.status_code == 200
    assert response.json()["data"] == {"otp_required": True}
    assert client.get(ME).status_code == 401


def test_valid_code_completes_login(enrolled):
    device, _ = enrolled
    client = APIClient()
    _password_step(client)
    response = client.post(LOGIN_OTP, {"code": code_for(device, 1)}, format="json")
    assert response.status_code == 200
    assert response.json()["data"]["otp_enabled"] is True
    assert client.get(ME).status_code == 200


def test_recovery_code_completes_login_once(enrolled):
    _, codes = enrolled
    first = APIClient()
    _password_step(first)
    response = first.post(LOGIN_OTP, {"code": codes[0].upper()}, format="json")
    assert response.status_code == 200
    assert StaticToken.objects.count() == 9

    second = APIClient()
    _password_step(second)
    assert second.post(LOGIN_OTP, {"code": codes[0]}, format="json").status_code == 401


def test_wrong_code_is_401_and_no_session(enrolled):
    client = APIClient()
    _password_step(client)
    response = client.post(LOGIN_OTP, {"code": "000000"}, format="json")
    assert response.status_code == 401
    assert response.json()["detail"] == "Code incorrect."
    assert client.get(ME).status_code == 401


def test_otp_step_without_password_step_is_401(api_client, enrolled):
    device, _ = enrolled
    response = api_client.post(LOGIN_OTP, {"code": code_for(device, 1)}, format="json")
    assert response.status_code == 401


def test_five_wrong_codes_restart_login(enrolled):
    device, _ = enrolled
    client = APIClient()
    _password_step(client)
    for i in range(5):
        # skip django-otp's own back-off so we test the attempt cap
        TOTPDevice.objects.filter(pk=device.pk).update(throttling_failure_count=0)
        client.post(LOGIN_OTP, {"code": "000000"}, format="json", REMOTE_ADDR=f"10.9.0.{i}")
    TOTPDevice.objects.filter(pk=device.pk).update(throttling_failure_count=0)
    response = client.post(
        LOGIN_OTP, {"code": code_for(device, 1)}, format="json", REMOTE_ADDR="10.9.1.1"
    )
    assert response.status_code == 401
    assert response.json()["type"] == "/problems/not-authenticated"


def test_pending_login_expires(enrolled, settings):
    device, _ = enrolled
    client = APIClient()
    _password_step(client)
    with mock.patch("apps.accounts.api.views.time.time", return_value=time.time() + 301):
        response = client.post(LOGIN_OTP, {"code": code_for(device, 1)}, format="json")
    assert response.status_code == 401


def test_otp_code_must_be_present(enrolled):
    client = APIClient()
    _password_step(client)
    assert client.post(LOGIN_OTP, {}, format="json").status_code == 422


def test_password_step_rotates_session(enrolled):
    client = APIClient()
    client.get("/api/v1/auth/csrf")
    session = client.session
    session.save()
    client.cookies["sessionid"] = session.session_key
    _password_step(client)
    assert client.cookies["sessionid"].value != session.session_key


# Disable
def test_disable_with_code_removes_devices(client_for, user, enrolled):
    device, _ = enrolled
    response = client_for.post(DISABLE, {"code": code_for(device, 1)}, format="json")
    assert response.status_code == 204
    assert not TOTPDevice.objects.filter(user=user).exists()
    assert not StaticToken.objects.exists()
    assert client_for.get(ME).json()["data"]["otp_enabled"] is False


def test_disable_with_recovery_code(client_for, enrolled):
    _, codes = enrolled
    assert client_for.post(DISABLE, {"code": codes[3]}, format="json").status_code == 204


def test_disable_wrong_code_is_422(client_for, enrolled):
    response = client_for.post(DISABLE, {"code": "000000"}, format="json")
    assert response.status_code == 422


def test_disable_when_not_enabled_is_409(client_for):
    assert client_for.post(DISABLE, {"code": "123456"}, format="json").status_code == 409
