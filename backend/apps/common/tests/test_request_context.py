import pytest
from django.urls import path
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory

from apps.accounts.models import User
from apps.common.context import (
    current_request_id,
    get_current_request_context,
)
from apps.common.middleware import RequestContextMiddleware, RequestIDMiddleware


@api_view(["GET"])
@permission_classes([AllowAny])
def context_view(request):
    context = get_current_request_context()
    return Response(
        {
            "request_id": context.request_id if context else None,
            "current_request_id": current_request_id(),
            "ip": context.ip if context else None,
            "actor": str(context.actor.pk) if context and context.actor else None,
        }
    )


urlpatterns = [path("context", context_view)]

pytestmark = [pytest.mark.urls(__name__), pytest.mark.django_db]


def test_request_context_has_request_id_and_remote_ip(api_client):
    response = api_client.get("/context")
    data = response.json()["data"]
    assert data["request_id"] == response["X-Request-ID"]
    assert data["current_request_id"] == response["X-Request-ID"]
    assert data["ip"] == "127.0.0.1"
    assert data["actor"] is None


def test_request_context_ip_from_forwarded_for(api_client):
    response = api_client.get("/context", HTTP_X_FORWARDED_FOR="203.0.113.9, 10.0.0.1")
    assert response.json()["data"]["ip"] == "203.0.113.9"


def test_request_context_ip_falls_back_when_forwarded_for_is_invalid(api_client):
    response = api_client.get(
        "/context",
        HTTP_X_FORWARDED_FOR="not-an-ip, 10.0.0.1",
        REMOTE_ADDR="198.51.100.7",
    )
    assert response.json()["data"]["ip"] == "198.51.100.7"


def test_request_context_ip_uses_remote_addr_without_forwarded_for(api_client):
    response = api_client.get("/context", REMOTE_ADDR="198.51.100.7")
    assert response.json()["data"]["ip"] == "198.51.100.7"


def test_request_context_has_signed_in_actor(api_client):
    user = User.objects.create_user(email="asma@example.com", password="glacier-river-2026")
    api_client.force_login(user)

    response = api_client.get("/context")
    assert response.json()["data"]["actor"] == str(user.pk)


def test_request_context_is_reset_after_request(api_client):
    api_client.get("/context")
    assert get_current_request_context() is None


def test_request_id_middleware_resets_context_when_view_raises():
    request = APIRequestFactory().get("/boom")

    def boom(_request):
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError):
        RequestIDMiddleware(boom)(request)
    assert get_current_request_context() is None


def test_request_context_middleware_resets_context_when_view_raises():
    request = APIRequestFactory().get("/boom", REMOTE_ADDR="198.51.100.7")

    def boom(_request):
        assert get_current_request_context() is not None
        raise RuntimeError("boom")

    middleware = RequestContextMiddleware(RequestIDMiddleware(boom))
    with pytest.raises(RuntimeError):
        middleware(request)
    assert get_current_request_context() is None
