# 02 Audit Log: Tasks

## Backend
- [ ] 1. `AuditLog` model + indexes + migration. Test: `apps/audit/tests/test_model.py`
- [ ] 2. Request context: contextvar for the current request (actor, IP, request ID), set in middleware. Test: `test_request_context_ip_from_forwarded_for`
- [ ] 3. `audit.services.record` / `snapshot` / redaction. Test: `apps/audit/tests/test_services.py` (AC-1, AC-5)
- [ ] 4. `record_denial` helper. Test: `test_record_denial_writes_row`
- [ ] 5. DB-privilege migration (`DB_APP_ROLE`) + RUNBOOK section on owner vs app roles. Test: `test_app_role_cannot_update_audit` (AC-3)
- [ ] 6. Read-only `AuditLogAdmin`. Test: `test_audit_admin_is_read_only` (AC-2)
- [ ] 7. JSON log formatter + request-ID filter; Sentry release tag. Test: `test_log_line_is_json_with_request_id` (AC-4)

## Wrap-up
- [ ] 8. Full check suite green; README status → `in-review`.
