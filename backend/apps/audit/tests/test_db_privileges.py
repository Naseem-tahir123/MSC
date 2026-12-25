import uuid

import pytest
from django.db import ProgrammingError, connection, transaction

from apps.audit.models import AuditLog
from apps.common.db_privileges import app_role, revoke_write_operations, revoke_write_sql

pytestmark = pytest.mark.db_privileges


def test_revoke_write_sql_is_none_when_role_unset(monkeypatch):
    monkeypatch.delenv("DB_APP_ROLE", raising=False)
    assert app_role() is None
    assert revoke_write_sql("audit_auditlog") is None
    assert revoke_write_operations("audit_auditlog") == []


def test_revoke_write_sql_uses_env_role_and_quotes_identifiers(monkeypatch):
    monkeypatch.setenv("DB_APP_ROLE", "msc_app")
    assert app_role() == "msc_app"
    assert (
        revoke_write_sql("audit_auditlog")
        == 'REVOKE UPDATE, DELETE, TRUNCATE ON "audit_auditlog" FROM "msc_app";'
    )
    operations = revoke_write_operations("audit_auditlog")
    assert len(operations) == 1


@pytest.mark.parametrize("identifier", ["bad role", 'x"; DROP TABLE y; --', "", "1role"])
def test_revoke_write_sql_rejects_unsafe_identifiers(identifier):
    with pytest.raises(ValueError, match="Unsafe SQL identifier"):
        revoke_write_sql("audit_auditlog", role=identifier or " ")
    with pytest.raises(ValueError, match="Unsafe SQL identifier"):
        revoke_write_sql(identifier, role="msc_app")


def _has_table_privilege(role: str, privilege: str) -> bool:
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT has_table_privilege(%s, %s, %s)",
            [role, "audit_auditlog", privilege],
        )
        return bool(cursor.fetchone()[0])


@pytest.mark.django_db
def test_app_role_cannot_update_audit():
    role = f"audit_app_{uuid.uuid4().hex[:10]}"
    with connection.cursor() as cursor:
        cursor.execute(f'CREATE ROLE "{role}" NOLOGIN')
        cursor.execute(f'GRANT USAGE ON SCHEMA public TO "{role}"')
        cursor.execute(
            f'GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE ON audit_auditlog TO "{role}"'
        )
        cursor.execute(f'GRANT USAGE, SELECT ON SEQUENCE audit_auditlog_id_seq TO "{role}"')

    assert _has_table_privilege(role, "UPDATE") is True
    assert _has_table_privilege(role, "DELETE") is True
    assert _has_table_privilege(role, "TRUNCATE") is True

    sql = revoke_write_sql("audit_auditlog", role=role)
    assert sql is not None
    with connection.cursor() as cursor:
        cursor.execute(sql)

    assert _has_table_privilege(role, "SELECT") is True
    assert _has_table_privilege(role, "INSERT") is True
    assert _has_table_privilege(role, "UPDATE") is False
    assert _has_table_privilege(role, "DELETE") is False
    assert _has_table_privilege(role, "TRUNCATE") is False

    original = AuditLog.objects.create(
        action="members.application.approve", entity_type="x", entity_id="1"
    )

    try:
        with connection.cursor() as cursor:
            cursor.execute(f'SET ROLE "{role}"')

        # INSERT and SELECT still work as the restricted app role.
        created = AuditLog.objects.create(
            action="auth.permission_denied",
            entity_type="permission",
            entity_id="dues.verify",
        )
        assert AuditLog.objects.count() == 2
        assert AuditLog.objects.get(pk=created.pk).action == "auth.permission_denied"

        statements = [
            "UPDATE audit_auditlog SET action = 'tampered'",
            "DELETE FROM audit_auditlog",
            "TRUNCATE audit_auditlog",
        ]
        for statement in statements:
            with pytest.raises(ProgrammingError, match="permission denied"):
                with transaction.atomic(), connection.cursor() as cursor:
                    cursor.execute(statement)
    finally:
        with connection.cursor() as cursor:
            cursor.execute("RESET ROLE")

    assert AuditLog.objects.count() == 2
    assert list(AuditLog.objects.filter(pk=original.pk).values_list("action", flat=True)) == [
        "members.application.approve"
    ]
