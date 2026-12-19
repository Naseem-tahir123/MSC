import pytest
from django.urls import path
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.common.throttles import LoginAccountThrottle, LoginIPThrottle, RegisterThrottle


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([LoginIPThrottle, LoginAccountThrottle])
def login_view(request):
    return Response({})


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([RegisterThrottle])
def register_view(request):
    return Response({}, status=201)


@api_view(["GET"])
@permission_classes([AllowAny])
def default_view(request):
    return Response({})


urlpatterns = [
    path("login", login_view),
    path("register", register_view),
    path("default", default_view),
]

pytestmark = [pytest.mark.urls(__name__), pytest.mark.django_db]


def _login(client, email, ip="10.0.0.1"):
    return client.post("/login", {"email": email}, format="json", REMOTE_ADDR=ip)


def test_login_rate_limit_returns_429_with_retry_after(api_client):
    for i in range(5):
        assert _login(api_client, f"user{i}@example.com").status_code == 200
    response = _login(api_client, "another@example.com")
    assert response.status_code == 429
    assert response["Content-Type"] == "application/problem+json"
    assert 0 < int(response["Retry-After"]) <= 60
    assert response.json()["type"] == "/problems/throttled"


def test_login_ip_limit_is_per_ip(api_client):
    for _ in range(5):
        _login(api_client, "a@example.com", ip="10.0.0.1")
    assert _login(api_client, "a@example.com", ip="10.0.0.2").status_code == 200


def test_login_account_limit_is_20_per_hour_across_ips(api_client):
    for i in range(20):
        assert _login(api_client, "Target@Example.com", ip=f"10.0.1.{i}").status_code == 200
    response = _login(api_client, "target@example.com ", ip="10.0.2.1")
    assert response.status_code == 429
    assert int(response["Retry-After"]) > 60


def test_register_limit_is_3_per_hour_per_ip(api_client):
    for _ in range(3):
        assert api_client.post("/register", REMOTE_ADDR="10.0.0.9").status_code == 201
    response = api_client.post("/register", REMOTE_ADDR="10.0.0.9")
    assert response.status_code == 429
    assert "Retry-After" in response


def test_default_user_throttle_is_120_per_minute(api_client):
    for _ in range(120):
        assert api_client.get("/default").status_code == 200
    assert api_client.get("/default").status_code == 429
