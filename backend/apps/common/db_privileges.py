"""Helpers for append-only tables enforced by PostgreSQL privileges (SRS §11.3).

Migrations run as the table owner, while the Django runtime connects as a restricted
``DB_APP_ROLE`` in production. The app role is only allowed to INSERT/SELECT append-only
tables; UPDATE/DELETE/TRUNCATE are revoked from it. Local dev runs as the owner and
leaves ``DB_APP_ROLE`` unset, so the revoke is a no-op there (see docs/RUNBOOK.md).
"""

import os
import re

from django.db import migrations

_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_$]*$")


def app_role() -> str | None:
    role = os.environ.get("DB_APP_ROLE", "").strip()
    return role or None


def _quote_identifier(name: str) -> str:
    if not _IDENTIFIER.match(name):
        raise ValueError(f"Unsafe SQL identifier: {name!r}")
    return f'"{name}"'


def revoke_write_sql(table: str, role: str | None = None) -> str | None:
    """SQL that revokes UPDATE, DELETE and TRUNCATE on ``table`` from the app role.

    Returns ``None`` when ``DB_APP_ROLE`` is unset (and no explicit ``role`` is given).
    """
    resolved_role = role if role is not None else app_role()
    if not resolved_role:
        return None
    return (
        f"REVOKE UPDATE, DELETE, TRUNCATE ON {_quote_identifier(table)} "
        f"FROM {_quote_identifier(resolved_role)};"
    )


def revoke_write_operations(table: str) -> list[migrations.RunSQL]:
    """Migration operations applying ``revoke_write_sql`` (empty when role unset)."""
    sql = revoke_write_sql(table)
    if sql is None:
        return []
    return [migrations.RunSQL(sql=sql, reverse_sql=migrations.RunSQL.noop)]
