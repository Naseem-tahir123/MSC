import pytest
from django.contrib import admin
from django.test import RequestFactory

from apps.accounts.models import User
from apps.audit.admin import AuditLogAdmin
from apps.audit.models import AuditLog

pytestmark = pytest.mark.django_db


def _row():
    return AuditLog.objects.create(
        action="members.application.approve",
        entity_type="members.application",
        entity_id="app-1",
        before_state={"status": "submitted"},
        after_state={"status": "approved"},
    )


def test_audit_admin_is_registered_and_denies_write_permissions():
    model_admin = admin.site._registry[AuditLog]
    assert isinstance(model_admin, AuditLogAdmin)

    request = RequestFactory().get("/admin/audit/auditlog/")
    request.user = User(email="admin@example.com", is_staff=True, is_superuser=True)
    assert model_admin.has_add_permission(request) is False
    assert model_admin.has_change_permission(request) is False
    assert model_admin.has_delete_permission(request) is False


def test_audit_admin_is_read_only(client):
    superuser = User.objects.create_superuser(
        email="admin@example.com", password="admin-passphrase"
    )
    row = _row()
    client.force_login(superuser)

    changelist = client.get("/admin/audit/auditlog/")
    assert changelist.status_code == 200
    assert "members.application.approve" in changelist.content.decode()

    detail = client.get(f"/admin/audit/auditlog/{row.pk}/change/")
    assert detail.status_code == 200

    assert client.get("/admin/audit/auditlog/add/").status_code == 403
    assert (
        client.post(
            "/admin/audit/auditlog/add/",
            {
                "action": "fake.action",
                "entity_type": "fake",
                "entity_id": "1",
                "flagged": "",
                "at_0": "2026-01-01",
                "at_1": "00:00:00",
            },
        ).status_code
        == 403
    )
    assert (
        client.post(
            f"/admin/audit/auditlog/{row.pk}/change/",
            {
                "action": "tampered",
                "entity_type": "members.application",
                "entity_id": "app-1",
                "at_0": "2026-01-01",
                "at_1": "00:00:00",
            },
        ).status_code
        == 403
    )
    assert client.post(f"/admin/audit/auditlog/{row.pk}/delete/", {}).status_code == 403
    client.post(
        "/admin/audit/auditlog/",
        {"action": "delete_selected", "_selected_action": [str(row.pk)], "post": "yes"},
    )

    assert AuditLog.objects.count() == 1
    stored = AuditLog.objects.get(pk=row.pk)
    assert stored.action == "members.application.approve"
