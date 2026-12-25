from unittest import mock

import pytest

pytestmark = pytest.mark.django_db

ME = "/api/v1/me"


def test_me_requires_auth(api_client):
    response = api_client.get(ME)
    assert response.status_code == 401
    assert response["Content-Type"] == "application/problem+json"


def test_me_shape(api_client, make_user):
    user = make_user(email_verified=True)
    api_client.force_login(user)
    response = api_client.get(ME)
    assert response.status_code == 200
    assert response.json() == {
        "data": {
            "id": str(user.id),
            "email": "asma@example.com",
            "status": "applicant",
            "email_verified": True,
            "otp_enabled": False,
            "permissions": [],
        },
        "meta": {},
    }


def test_me_lists_effective_permissions_sorted(api_client, make_user):
    api_client.force_login(make_user())
    with mock.patch(
        "apps.accounts.services.effective_permissions", return_value={"dues.verify", "audit.read"}
    ):
        data = api_client.get(ME).json()["data"]
    assert data["permissions"] == ["audit.read", "dues.verify"]


def test_me_rejects_unsafe_methods(api_client, make_user):
    api_client.force_login(make_user())
    assert api_client.post(ME).status_code == 405
