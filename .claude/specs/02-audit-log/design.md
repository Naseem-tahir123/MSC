# 02 Audit Log: Design

## Data model
### AuditLog (`apps.audit.models`): append-only, never soft-deleted
| Field | Type | Constraints |
|-------|------|-------------|
| id | bigint | PK (BigAutoField) |
| actor | FK User | null (system jobs), `on_delete=PROTECT` |
| action | varchar(64) | e.g. `members.application.approve`, `finance.ledger.reverse`, `auth.login` |
| entity_type | varchar(64) | e.g. `members.application` |
| entity_id | varchar(64) | uuid or other PK as text |
| before_state | jsonb | null |
| after_state | jsonb | null |
| ip | inet | null |
| request_id | varchar(128) | null |
| flagged | bool | default false (e.g. Super Admin appointment, FR-ORG-06) |
| at | timestamptz | default now, indexed |

Indexes: `(entity_type, entity_id, at)`, `(actor_id, at)`.

### DB-level immutability
A `RunSQL` migration revokes write access from the app role:
`REVOKE UPDATE, DELETE, TRUNCATE ON audit_auditlog FROM <app_role>;`.
The app role is read from the env var `DB_APP_ROLE`. The migration is a no-op when it is unset,
for example in local dev where the role owns the tables. The production setup (documented in the
RUNBOOK) runs migrations as an owner role and the app as a restricted role. Spec 05 reuses the
same mechanism for the ledger.

## Services (`apps.audit.services`)
| Function | Purpose |
|----------|---------|
| `record(*, actor, action, entity, before=None, after=None, request=None, flagged=False)` | Write one row. `entity` is a model instance or a `(type, id)` tuple. Redacts sensitive keys. |
| `snapshot(instance, fields=None) -> dict` | JSON-safe dict of model fields, used for before/after |
| `record_denial(request, permission_code)` | SEC-16 permission denials (called by the spec 03 permission class for `finance.*`/`dues.*`/`expenses.*`). Writes `action="auth.permission_denied"`, entity `("permission", permission_code)`, after-state `{permission_code, method, path}`, actor = signed-in user or null. |

`request` gives the actor, IP (`X-Forwarded-For` first hop from Caddy, then `REMOTE_ADDR`)
and the request ID. A thread-local/contextvar set by middleware lets services called deep in the
stack find the current request.

## Logging (`config/settings/base.py`)
- A `JsonFormatter` in `apps.common.logging`, using stdlib only.
- A `RequestIDFilter` that reads the contextvar set by `RequestIDMiddleware` (spec 01).
- Sentry: already initialized in prod settings. Add `release` = git SHA env var.

## Admin
`AuditLogAdmin`: list display and filters. `has_add/change/delete_permission` → False.

## Cross-module
- Login of a user holding any cabinet appointment → `auth.login` audit (hook added in spec 03
  once appointments exist; this spec provides `record`).

## Testing strategy
- Service writes and rolls back with the transaction.
- Redaction test.
- Immutability: create a restricted role in the test DB, apply the REVOKE, assert that UPDATE
  raises `ProgrammingError` (marked `@pytest.mark.db_privileges`).
- Admin read-only test. Log format test with `caplog`.
