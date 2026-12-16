# 02 Audit Log: Requirements

## Purpose
Make every change to members, money and roles attributable to a person, a time and an IP
address (BR-09). It also provides structured JSON logs with request IDs for observability. Every
later spec calls the audit service.

## SRS references
FR-ADM-02, FR-ADM-03, SEC-16, §11.1 `AUDIT_LOG`, §11.3 (DB-role grants), §11.4 indexes,
§11.5 retention, NFR-11, §18.4 logs.

## User stories
- As the Advisory Council, I want a tamper-proof record of who changed what, so that I can
  oversee the cabinet.
- As a maintainer, I want structured logs with request IDs, so that I can trace a failing request.

## Functional requirements
| ID | Priority | Requirement |
|----|----------|-------------|
| FR-ADM-02 | Must | The audit log shall record every create/update/state change on members, applications, appointments, roles, ledger entries, expenses, events and announcements: actor, action, entity, before/after values, IP, timestamp. |
| FR-ADM-03 | Must | Audit log entries cannot be modified or deleted by any role. |
| SEC-16 | Must | The audit log covers all sensitive actions, including logins of cabinet roles and every permission denial on finance endpoints. |
| NFR-11 | Must | Structured JSON logs with request ID; errors reported to an error tracker (Sentry) within 1 minute. |

## Acceptance criteria
- **AC-1** Calling `audit.services.record(...)` inside a transaction writes exactly one row with
  actor, action, entity_type, entity_id, before/after JSON, IP and timestamp. If the transaction
  rolls back, the audit row rolls back too.
- **AC-2** No API endpoint or admin action can update or delete an `AuditLog` row; the Django admin
  is read-only for it.
- **AC-3** At the DB level, the application role has only `INSERT, SELECT` on `audit_auditlog`; a
  raw `UPDATE`/`DELETE` fails (test with a restricted role).
- **AC-4** Every log line is a JSON object with `request_id`, `level`, `logger`, `message`, `ts`.
- **AC-5** `before`/`after` never contain password hashes, tokens or OTP secrets (redaction list).

## Permissions
| Action | Permission | Who |
|--------|-----------|-----|
| Write audit entries | n/a (services only) | System |
| Read audit log | `audit.view` | Defined in spec 03; viewer UI in spec 09 |

## Out of scope
- Audit search API and UI (spec 09).
- The `audit.view` permission itself (spec 03).

## Open questions
- ⚠ TO CONFIRM: retention of 7 years for audit and financial records (SRS §11.5, check legal
  requirements, Q9).
