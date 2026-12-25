# Specs

Spec-driven development: each spec turns part of `docs/SRS.pdf` into
`requirements.md` (what), `design.md` (how) and `tasks.md` (ordered, one commit each).
Implement with `/spec-dev <nn>`; write a new spec with `/spec-write`.

## Status
`todo` → `in-progress` → `in-review` (PR open into `development`) → `done` (PR merged).

| #  | Spec | SRS refs | Depends on | Status | Branch |
|----|------|----------|------------|--------|--------|
| 01 | [accounts-auth](01-accounts-auth/) | FR-MEM-02, §12.1, SEC-01–04, §13.2 | — | in-review | `spec/01-accounts-auth` |
| 02 | [audit-log](02-audit-log/) | FR-ADM-02/03, SEC-16, NFR-11 | 01 | in-progress | `spec/02-audit-log` |
| 03 | [org-rbac](03-org-rbac/) | §6, FR-ORG-01–06, SEC-03/05 | 01, 02 | todo | `spec/03-org-rbac` |
| 04 | [membership](04-membership/) | FR-MEM-01, 03–10, §8.1, §14.2 | 01, 02, 03 | todo | `spec/04-membership` |
| 05 | [dues-ledger](05-dues-ledger/) | FR-FIN-01–10, §8.2, §11.2–11.3 | 03, 04 | todo | `spec/05-dues-ledger` |
| 06 | [events](06-events/) | FR-EVT-01–06, §8.4 | 03, 04 | todo | `spec/06-events` |
| 07 | [announcements](07-announcements/) | FR-ANN-01–07, §8.5 | 03, 04, 06 | todo | `spec/07-announcements` |
| 08 | [public-website](08-public-website/) | FR-PUB-01–05 | 03, 06, 07 | todo | `spec/08-public-website` |
| 09 | [admin-dashboard](09-admin-dashboard/) | FR-ADM-01/04, §13.3 | 02–08 | todo | `spec/09-admin-dashboard` |

Later phases (volunteers, counselling requests, resources, feedback, portfolio scoping,
alumni; SRS §7.3) get specs written with `/spec-write` once Phase 1 exits.

## Conventions
- IDs (FR-*, BR-*, NFR-*, SEC-*) are copied from the SRS and never renumbered.
- Items marked **⚠ TO CONFIRM** depend on cabinet answers (SRS §19.4) or were inferred.
  Build the stated default, but keep it easy to change (settings or seed data, not code).
- Priority tags follow SRS §16.1: **[Must]**, **[Should]**, **[Phase 2]** (out of scope).
- A spec may be edited during implementation, but only in its own commit
  (`Update spec 05: ...`) and only after the user agrees.
