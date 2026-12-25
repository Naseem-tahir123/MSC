from django.db import migrations

from apps.common.db_privileges import revoke_write_operations


class Migration(migrations.Migration):

    dependencies = [
        ("audit", "0001_initial"),
    ]

    # No-op when DB_APP_ROLE is unset (local dev / CI). Production sets DB_APP_ROLE
    # before migrating so the restricted app role loses UPDATE/DELETE/TRUNCATE.
    operations = revoke_write_operations("audit_auditlog")
