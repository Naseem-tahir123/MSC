from datetime import timedelta

import pytest
from django.db import connection
from django.db.models.deletion import ProtectedError
from django.utils import timezone

from apps.audit.models import AuditLog

pytestmark = pytest.mark.django_db


def _create(actor=None, **overrides):
    values = {
        "actor": actor,
        "action": "members.application.approve",
        "entity_type": "members.application",
        "entity_id": "6f0c9a6e-2a4e-4f14-9d30-2b4f5e7a1c22",
        "before_state": {"status": "submitted"},
        "after_state": {"status": "approved"},
        "ip": "203.0.113.9",
        "request_id": "01JREQ00000000000000000000",
    }
    values.update(overrides)
    return AuditLog.objects.create(**values)


def test_audit_log_stores_all_fields_and_defaults(make_user):
    actor = make_user()
    row = _create(actor)

    assert row.pk is not None
    assert row.actor == actor
    assert row.action == "members.application.approve"
    assert row.entity_type == "members.application"
    assert row.before_state == {"status": "submitted"}
    assert row.after_state == {"status": "approved"}
    assert row.ip == "203.0.113.9"
    assert row.request_id == "01JREQ00000000000000000000"
    assert row.flagged is False
    assert row.at is not None


def test_audit_log_allows_system_actor_and_null_context():
    row = _create(actor=None, before_state=None, after_state=None, ip=None, request_id=None)

    row.refresh_from_db()
    assert row.actor is None
    assert row.before_state is None
    assert row.after_state is None
    assert row.ip is None
    assert row.request_id is None


def test_audit_log_request_id_holds_128_characters():
    request_id = "r" * 128
    row = _create(request_id=request_id)
    row.refresh_from_db()
    assert row.request_id == request_id
    assert AuditLog._meta.get_field("request_id").max_length == 128


def test_audit_log_ip_is_inet_in_postgres():
    assert AuditLog._meta.get_field("ip").db_type(connection) == "inet"


def test_audit_log_is_ordered_newest_first():
    now = timezone.now()
    older = _create(at=now - timedelta(minutes=5), entity_id="older")
    newer = _create(at=now, entity_id="newer")

    assert list(AuditLog.objects.all()) == [newer, older]


def test_actor_cannot_be_deleted_while_referenced(make_user):
    actor = make_user()
    _create(actor)

    with pytest.raises(ProtectedError):
        actor.delete()


def test_str_names_action_and_entity(make_user):
    row = _create(make_user())
    text = str(row)
    assert "members.application.approve" in text
    assert "members.application:" in text
