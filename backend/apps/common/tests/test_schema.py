import pytest
import yaml
from django.core.management import call_command


@pytest.fixture
def schema(tmp_path):
    out = tmp_path / "schema.yml"
    call_command("spectacular", "--validate", "--fail-on-warn", "--file", str(out))
    return yaml.safe_load(out.read_text(encoding="utf-8"))


def test_schema_generates(schema):
    """Generation with --fail-on-warn raises on any warning; the schema is valid OpenAPI."""
    paths = schema["paths"]
    for path in [
        "/api/v1/auth/register",
        "/api/v1/auth/verify-email",
        "/api/v1/auth/verify-email/resend",
        "/api/v1/auth/csrf",
        "/api/v1/auth/login",
        "/api/v1/auth/login/otp",
        "/api/v1/auth/logout",
        "/api/v1/auth/password-reset",
        "/api/v1/auth/password-reset/confirm",
        "/api/v1/me",
        "/api/v1/me/2fa/setup",
        "/api/v1/me/2fa/confirm",
        "/api/v1/me/2fa/disable",
    ]:
        assert path in paths, path


def test_schema_documents_envelope(schema):
    body = schema["paths"]["/api/v1/me"]["get"]["responses"]["200"]["content"]["application/json"]
    assert body["schema"]["required"] == ["data", "meta"]
    assert body["schema"]["properties"]["data"] == {"$ref": "#/components/schemas/Me"}


@pytest.mark.django_db
def test_schema_endpoint_serves(api_client):
    assert api_client.get("/api/schema").status_code == 200
