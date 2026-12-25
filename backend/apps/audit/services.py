"""Public service layer for the audit module.

Other modules must call these functions instead of touching this module's models.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date, datetime, time
from decimal import Decimal
from typing import TYPE_CHECKING, Any
from uuid import UUID

from django.db import models
from django.http import HttpRequest

from apps.audit.models import AuditLog
from apps.common.context import (
    RequestContext,
    context_from_request,
    get_current_request_context,
)

if TYPE_CHECKING:
    from apps.accounts.models import User

REDACTED = "[REDACTED]"

# AC-5: before/after must never contain password hashes, tokens or OTP secrets.
SENSITIVE_KEYS = frozenset(
    {
        "password",
        "password_hash",
        "token",
        "token_hash",
        "otp_secret",
        "secret",
        "key",
        "recovery_codes",
        "recovery_code",
        "code",
        "session_key",
        "api_key",
        "access_token",
        "refresh_token",
        "private_key",
        "csrf_token",
    }
)
_SENSITIVE_FRAGMENTS = ("password", "token", "secret")


def _is_sensitive(key: str) -> bool:
    normalized = key.lower().replace("-", "_")
    return normalized in SENSITIVE_KEYS or any(
        fragment in normalized for fragment in _SENSITIVE_FRAGMENTS
    )


def redact(value: Any) -> Any:
    """Recursively replace sensitive mapping values with ``REDACTED``."""
    if isinstance(value, Mapping):
        return {
            str(key): REDACTED if _is_sensitive(str(key)) else redact(item)
            for key, item in value.items()
        }
    if isinstance(value, (list, tuple, set, frozenset)):
        return [redact(item) for item in value]
    return value


def _json_safe(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    if isinstance(value, (UUID, Decimal)):
        return str(value)
    if isinstance(value, Mapping):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        return [_json_safe(item) for item in value]
    return str(value)


def snapshot(instance: models.Model, fields: Sequence[str] | None = None) -> dict[str, Any]:
    """A JSON-safe dict of the instance's concrete fields for before/after states.

    Foreign keys are stored as their raw id value, UUIDs/dates/decimals become strings,
    and sensitive field values (e.g. ``User.password``) are redacted.
    """
    concrete = {field.name: field for field in instance._meta.concrete_fields}
    if fields is not None:
        missing = [name for name in fields if name not in concrete]
        if missing:
            raise ValueError(f"Unknown fields for {instance._meta.label}: {', '.join(missing)}")
        names = list(fields)
    else:
        names = list(concrete)

    data: dict[str, Any] = {}
    for name in names:
        field = concrete[name]
        if _is_sensitive(name) or _is_sensitive(field.attname):
            data[name] = REDACTED
        else:
            value = field.value_from_object(instance)
            data[name] = redact(_json_safe(value))
    return data


def _resolve_entity(
    entity: models.Model | tuple[str, str | int | UUID],
) -> tuple[str, str]:
    if isinstance(entity, models.Model):
        meta = entity._meta
        if entity.pk is None:
            raise ValueError("Cannot audit an unsaved model instance")
        return f"{meta.app_label}.{meta.model_name}", str(entity.pk)
    entity_type, entity_id = entity
    return str(entity_type), str(entity_id)


def _record_context(request: HttpRequest | None) -> RequestContext | None:
    if request is not None:
        return context_from_request(request)
    return get_current_request_context()


def record(
    *,
    actor: User | None = None,
    action: str,
    entity: models.Model | tuple[str, str | int | UUID],
    before: Mapping[str, Any] | None = None,
    after: Mapping[str, Any] | None = None,
    request: HttpRequest | None = None,
    flagged: bool = False,
) -> AuditLog:
    """Write one audit row inside the caller's transaction (AC-1).

    ``actor`` defaults to the authenticated user of ``request`` or the current request
    context. IP and request ID come from the request or context. Sensitive keys in
    ``before``/``after`` are redacted (AC-5).
    """
    context = _record_context(request)
    resolved_actor = actor if actor is not None else (context.actor if context else None)
    entity_type, entity_id = _resolve_entity(entity)
    return AuditLog.objects.create(
        actor=resolved_actor,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        before_state=_json_safe(redact(before)) if before is not None else None,
        after_state=_json_safe(redact(after)) if after is not None else None,
        ip=context.ip if context else None,
        request_id=context.request_id if context else None,
        flagged=flagged,
    )


def record_denial(request: HttpRequest, permission_code: str) -> AuditLog:
    """Audit a denied permission check (SEC-16).

    Called by the spec 03 permission class for finance, dues and expenses denials.
    The actor is the signed-in user when there is one, otherwise null.
    """
    return record(
        action="auth.permission_denied",
        entity=("permission", permission_code),
        after={
            "permission_code": permission_code,
            "method": request.method,
            "path": request.path,
        },
        request=request,
    )
