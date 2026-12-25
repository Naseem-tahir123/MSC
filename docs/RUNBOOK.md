# Runbook

Operational procedures for the MSC platform (SRS §18). Fill in each section as the infrastructure is provisioned.

## Deploy
_TODO: tag `vX.Y.Z`, approve the production job in GitHub Actions._

## Rollback
_TODO: `./infra/scripts/deploy.sh rollback` redeploys the previous image tag._

## Restore from backup
_TODO: nightly encrypted `pg_dump` → restore steps, RTO 4 h._

## Rotate secrets
_TODO._

## Database roles (owner vs app role)

Migrations run as the table-owning role (the `POSTGRES_USER` in local Compose, e.g. `msc`).
The Django runtime in production/staging connects as a separate, restricted app role named by
the `DB_APP_ROLE` environment variable. The app role must never own tables.

Append-only tables (`audit_auditlog` now; ledger tables from spec 05) are protected in the
database by revoking `UPDATE`, `DELETE` and `TRUNCATE` from the app role. The revoke runs in
the table's migration and is a **no-op when `DB_APP_ROLE` is unset**, which is the local dev
case where `DATABASE_URL` uses the owner role.

Production setup (run as the database owner):

```sql
CREATE ROLE msc_app LOGIN PASSWORD '<app-role-password>';
GRANT USAGE ON SCHEMA public TO msc_app;
GRANT SELECT, INSERT ON audit_auditlog TO msc_app;
GRANT USAGE, SELECT ON SEQUENCE audit_auditlog_id_seq TO msc_app;
```

- Set `DB_APP_ROLE=msc_app` **before running `manage.py migrate`** for a fresh database, so
  the revoke migration runs. Migrations must always be executed with the owner connection.
- The migration is recorded even when it is a no-op, so changing `DB_APP_ROLE` after it has
  already been applied requires a new migration or running the
  `REVOKE UPDATE, DELETE, TRUNCATE ON audit_auditlog FROM msc_app;` statement manually.
- The runtime `DATABASE_URL` uses `msc_app`; the migration/deploy connection uses the owner.
- Local tests create a temporary restricted role to verify the revoke (`@pytest.mark.db_privileges`).

## Add a Super Admin
_TODO._
