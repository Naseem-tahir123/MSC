import json
from datetime import UTC, datetime
from uuid import uuid4

import pytest
from django.db import transaction
from django.test import RequestFactory

from apps.audit.models import AuditLog
from apps.audit.services import REDACTED, record, record_denial, snapshot
from apps.common.context import (
    RequestContext,
    reset_current_request_context,
    set_current_request_context,
)

pytestmark = pytest.mark.django_db


def _request(email=None, request_id="caddy-req-1", ip="203.0.113.9"):
    request = RequestFactory().get("/api/v1/example", HTTP_X_FORWARDED_FOR=f"{ip}, 10.0.0.1")
    request.request_id = request_id  # type: ignore[attr-defined]
    if email is not None:
        from apps.accounts.models import User

        request.user = User.objects.get(email=email)
    else:
        request.user = None
    return request


def test_record_writes_row_with_request_actor_ip_and_request_id(make_user):
    user = make_user()

    row = record(
        request=_request(user.email),
        action="members.application.approve",
        entity=("members.application", "app-1"),
        before={"status": "submitted"},
        after={"status": "approved"},
    )

    assert AuditLog.objects.count() == 1
    stored = AuditLog.objects.get()
    assert stored.pk == row.pk
    assert stored.actor == user
    assert stored.action == "members.application.approve"
    assert stored.entity_type == "members.application"
    assert stored.entity_id == "app-1"
    assert stored.before_state == {"status": "submitted"}
    assert stored.after_state == {"status": "approved"}
    assert stored.ip == "203.0.113.9"
    assert stored.request_id == "caddy-req-1"
    assert stored.flagged is False
    assert stored.at is not None


def test_record_uses_current_request_context(make_user):
    user = make_user()
    token = set_current_request_context(
        RequestContext(request_id="ctx-req", ip="198.51.100.4", actor=user)
    )
    try:
        row = record(
            action="members.application.reject",
            entity=("members.application", "app-2"),
            after={"reason": "incomplete"},
        )
    finally:
        reset_current_request_context(token)

    row.refresh_from_db()
    assert row.actor == user
    assert row.ip == "198.51.100.4"
    assert row.request_id == "ctx-req"


def test_record_explicit_request_wins_over_current_context(make_user):
    user = make_user()
    token = set_current_request_context(
        RequestContext(request_id="old-req", ip="10.0.0.1", actor=None)
    )
    try:
        row = record(
            request=_request(user.email, request_id="new-req", ip="203.0.113.50"),
            action="auth.login",
            entity=("accounts.user", str(user.pk)),
        )
    finally:
        reset_current_request_context(token)

    assert row.actor == user
    assert row.request_id == "new-req"
    assert row.ip == "203.0.113.50"


def test_record_explicit_actor_wins_over_request_actor(make_user):
    actor = make_user(email="actor@example.com")
    other = make_user(email="other@example.com")

    row = record(
        actor=actor,
        request=_request(other.email),
        action="org.role.edit",
        entity=("org.role", "finance"),
    )
    assert row.actor == actor


def test_record_model_instance_entity(make_user):
    user = make_user()
    row = record(
        actor=user,
        action="members.profile.update",
        entity=user,
        before=snapshot(user, ["email"]),
        after=snapshot(user, ["email"]),
    )

    assert row.entity_type == "accounts.user"
    assert row.entity_id == str(user.pk)


def test_record_allows_system_actor_and_null_context():
    row = record(
        actor=None,
        action="finance.monthly_obligations",
        entity=("finance.ledger", "monthly"),
    )

    stored = AuditLog.objects.get()
    assert stored.actor is None
    assert stored.ip is None
    assert stored.request_id is None
    assert stored.pk == row.pk


def test_record_with_flagged():
    row = record(
        action="org.super_admin.grant",
        entity=("org.superadmin", "grant-1"),
        flagged=True,
    )
    assert row.flagged is True


def test_record_rolls_back_with_transaction(make_user):
    actor = make_user()

    with pytest.raises(RuntimeError), transaction.atomic():
        record(
            actor=actor,
            action="members.application.approve",
            entity=("members.application", "app-rollback"),
            after={"status": "approved"},
        )
        assert AuditLog.objects.count() == 1
        raise RuntimeError("abort")

    assert AuditLog.objects.count() == 0


def test_snapshot_is_json_safe_and_redacts_password(make_user):
    user = make_user()
    data = snapshot(user)

    assert data["id"] == str(user.pk)
    assert data["email"] == user.email
    assert data["password"] == REDACTED
    assert isinstance(data["date_joined"], str)
    assert data["date_joined"] == user.date_joined.isoformat()
    assert data["last_login"] is None
    json.dumps(data)  # every value is JSON-serializable


def test_snapshot_restricts_fields_and_rejects_unknown(make_user):
    user = make_user()
    assert snapshot(user, ["id", "email"]) == {"id": str(user.pk), "email": user.email}

    with pytest.raises(ValueError, match="Unknown fields"):
        snapshot(user, ["email", "not_a_field"])


def test_redaction_removes_sensitive_values_recursively(make_user):
    user = make_user()
    secrets = {
        "password": "argon2$secret-hash",
        "token": "raw-token-value",
        "token_hash": "abc123hash",
        "otp_secret": "JBSWY3DPEHPK3PXP",
        "secret": "top-secret",
        "key": "totp-device-key",
        "recovery_codes": ["code-one-secret", "code-two-secret"],
        "nested": {"password_hash": "nested-hash", "ok": "visible"},
        "items": [{"access_token": "item-token", "name": "Ali"}],
    }

    row = record(
        actor=user,
        action="accounts.user.update",
        entity=("accounts.user", str(user.pk)),
        before=secrets,
        after={"profile": secrets["nested"], "label": "approved"},
    )

    stored = AuditLog.objects.get(pk=row.pk)
    assert stored.before_state["password"] == REDACTED
    assert stored.before_state["token"] == REDACTED
    assert stored.before_state["token_hash"] == REDACTED
    assert stored.before_state["otp_secret"] == REDACTED
    assert stored.before_state["secret"] == REDACTED
    assert stored.before_state["key"] == REDACTED
    assert stored.before_state["recovery_codes"] == REDACTED
    assert stored.before_state["nested"] == {"password_hash": REDACTED, "ok": "visible"}
    assert stored.before_state["items"] == [{"access_token": REDACTED, "name": "Ali"}]
    assert stored.after_state == {
        "profile": {"password_hash": REDACTED, "ok": "visible"},
        "label": "approved",
    }
    serialized = json.dumps({"before": stored.before_state, "after": stored.after_state})
    for leaked in (
        "argon2$secret-hash",
        "raw-token-value",
        "abc123hash",
        "JBSWY3DPEHPK3PXP",
        "top-secret",
        "totp-device-key",
        "code-one-secret",
        "nested-hash",
        "item-token",
    ):
        assert leaked not in serialized


def test_record_denial_writes_row(make_user):
    user = make_user()
    request = RequestFactory().post(
        "/api/v1/ledger/payments?draft=1", HTTP_X_FORWARDED_FOR="203.0.113.8"
    )
    request.request_id = "caddy-denial-1"  # type: ignore[attr-defined]
    request.user = user

    row = record_denial(request, "dues.record")

    stored = AuditLog.objects.get()
    assert stored.pk == row.pk
    assert stored.actor == user
    assert stored.action == "auth.permission_denied"
    assert stored.entity_type == "permission"
    assert stored.entity_id == "dues.record"
    assert stored.after_state == {
        "permission_code": "dues.record",
        "method": "POST",
        "path": "/api/v1/ledger/payments",
    }
    assert stored.before_state is None
    assert stored.ip == "203.0.113.8"
    assert stored.request_id == "caddy-denial-1"


def test_record_denial_allows_anonymous_request():
    request = RequestFactory().get("/api/v1/reports/monthly")
    request.request_id = "caddy-denial-2"  # type: ignore[attr-defined]

    row = record_denial(request, "finance.report.view")

    assert row.actor is None
    assert row.entity_id == "finance.report.view"
    assert row.request_id == "caddy-denial-2"


def test_record_json_safe_values_in_states():
    receipt_id = uuid4()
    row = record(
        action="events.registration.create",
        entity=("events.registration", receipt_id),
        after={"id": receipt_id, "at": datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)},
    )

    assert row.entity_id == str(receipt_id)
    assert row.after_state == {"id": str(receipt_id), "at": "2026-01-02T03:04:05+00:00"}
