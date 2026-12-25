import re

import pytest
from django.http import Http404
from django.urls import path
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.common.exceptions import Conflict
from apps.common.pagination import PagePagination
from apps.common.request_id import new_ulid

ULID = re.compile(r"^[0-9A-HJKMNP-TV-Z]{26}$")


class _Payload(serializers.Serializer):
    name = serializers.CharField(max_length=5)


@api_view(["GET"])
@permission_classes([AllowAny])
def ok_view(request):
    return Response({"hello": "world"})


@api_view(["GET"])
@permission_classes([AllowAny])
def list_view(request):
    paginator = PagePagination()
    page = paginator.paginate_queryset(list(range(30)), request)
    return paginator.get_paginated_response(page)


@api_view(["POST"])
@permission_classes([AllowAny])
def validate_view(request):
    _Payload(data=request.data).is_valid(raise_exception=True)
    return Response(status=204)


@api_view(["POST"])
@permission_classes([AllowAny])
def conflict_view(request):
    raise Conflict("Already verified.")


@api_view(["GET"])
@permission_classes([AllowAny])
def missing_view(request):
    raise Http404


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def private_view(request):
    return Response({})


urlpatterns = [
    path("ok", ok_view),
    path("list", list_view),
    path("validate", validate_view),
    path("conflict", conflict_view),
    path("missing", missing_view),
    path("private", private_view),
]

pytestmark = [pytest.mark.urls(__name__), pytest.mark.django_db]


def _assert_problem(response, status):
    assert response.status_code == status
    assert response["Content-Type"] == "application/problem+json"
    body = response.json()
    assert {"type", "title", "status", "detail", "request_id"} <= body.keys()
    assert body["status"] == status
    assert body["request_id"] == response["X-Request-ID"]
    return body


def test_success_is_wrapped_in_envelope(api_client):
    response = api_client.get("/ok")
    assert response.status_code == 200
    assert response.json() == {"data": {"hello": "world"}, "meta": {}}


def test_pagination_meta_goes_into_envelope(api_client):
    body = api_client.get("/list?page=2&page_size=10").json()
    assert body["data"] == list(range(10, 20))
    assert body["meta"] == {"page": 2, "page_size": 10, "total": 30, "total_pages": 3}


def test_no_content_has_empty_body(api_client):
    response = api_client.post("/validate", {"name": "abc"}, format="json")
    assert response.status_code == 204
    assert response.content == b""


def test_validation_error_is_422_problem_with_field_errors(api_client):
    response = api_client.post("/validate", {"name": "too long"}, format="json")
    body = _assert_problem(response, 422)
    assert body["type"] == "/problems/validation"
    assert body["title"] == "Validation failed"
    assert list(body["errors"]) == ["name"]


def test_conflict_is_409_problem(api_client):
    body = _assert_problem(api_client.post("/conflict"), 409)
    assert body["type"] == "/problems/conflict"
    assert body["detail"] == "Already verified."


def test_not_found_is_404_problem(api_client):
    body = _assert_problem(api_client.get("/missing"), 404)
    assert body["type"] == "/problems/not-found"


def test_unauthenticated_is_401_problem(api_client):
    response = api_client.get("/private")
    body = _assert_problem(response, 401)
    assert body["type"] == "/problems/not-authenticated"
    assert response["WWW-Authenticate"] == "Session"


def test_request_id_is_generated_as_ulid(api_client):
    response = api_client.get("/ok")
    assert ULID.match(response["X-Request-ID"])


def test_request_id_is_taken_from_upstream_header(api_client):
    response = api_client.get("/ok", HTTP_X_REQUEST_ID="caddy-abc-123")
    assert response["X-Request-ID"] == "caddy-abc-123"


def test_unsafe_upstream_request_id_is_replaced(api_client):
    response = api_client.get("/ok", HTTP_X_REQUEST_ID="bad id\twith spaces")
    assert ULID.match(response["X-Request-ID"])


def test_ulids_are_unique_and_sortable():
    ids = [new_ulid() for _ in range(50)]
    assert len(set(ids)) == 50
    assert all(ULID.match(i) for i in ids)
