# 09 Admin Dashboard & Settings: Requirements

## Purpose
Give the cabinet one place to see the state of the organization, give the Advisory Council
oversight of the audit trail, and give the Super Admin system settings that change without a
deploy. It also completes the **member home** screen, which pulls dues, events and opportunities
together, and closes the MVP with the end-to-end journeys J1–J5.

## SRS references
FR-ADM-01, FR-ADM-04, §12.2 Admin rows, §13.1 member/cabinet IA, §13.3 Member home and
Admin dashboard, §15.2 core journeys, §16.2 exit criteria.

## User stories
- As the President, I want counters for active members, pending applications, dues collected
  vs expected, members with 3+ months arrears and upcoming events, each linking to the list.
- As an Advisory Council member, I want to search the audit log.
- As the Super Admin, I want to change the organization name, contact email, village list, dues
  reminder toggle and email sender without a deploy.
- As a member, I want my home screen to show my dues status, next event and newest
  opportunities, each reachable in two taps.

## Functional requirements
| ID | Priority | Requirement |
|----|----------|-------------|
| FR-ADM-01 | Must | A dashboard shall show: active members, pending applications, dues collected this month vs expected, members with 3+ months arrears, upcoming events. |
| FR-ADM-04 | Must | Super Admin shall manage system settings: organization name, contact email, village list, dues reminder toggle, email sender. Also: WhatsApp group link, MSC payment account details (from specs 04/05). |
| ADM-05 | Must | Audit log search by entity type, entity id, actor and date range (`audit.view`). |
| ADM-06 | Must | Member home: dues card ("Paid through Dec 2026" / "Rs 300 due · 3 months") with Pay dues, next registered event, 3 newest opportunities. |
| ADM-07 | Must | Playwright E2E for core journeys J1–J5 run in CI. |

## Acceptance criteria
- **AC-1** Dashboard counters match the underlying lists (test with seeded data); each counter
  links to the filtered list.
- **AC-2** Only cabinet-role holders (any appointment, or Super Admin) can open the dashboard;
  members get 403.
- **AC-3** Changing the `dues_reminder_enabled` setting takes effect on the next job run
  without a restart. The village list edit shows on the registration form.
- **AC-4** Audit search returns entries filtered and paginated (cursor), newest first.
- **AC-5** J1–J5 (§15.2) pass end-to-end against the compose stack:
  - J1 Visitor registers, verifies email, applies; Secretariat approves; member sees member
    number and first month due.
  - J2 Member submits a JazzCash claim for Rs 300; Finance verifies; balance shows paid through
    the right month.
  - J3 President creates next term, appoints Finance Secretary; on start date the new holder
    sees the payments queue and the old holder does not.
  - J4 Portfolio lead creates and publishes a seminar with capacity 2; three members register
    (one waitlisted); one cancels; the waitlisted member is promoted and emailed; attendance
    marked.
  - J5 Publisher posts a scholarship opportunity with a deadline; members receive email; it
    disappears from "open" after the deadline.

## Permissions
| Action | Permission |
|--------|-----------|
| Dashboard | any cabinet role (⚠ add `dashboard.view`, seeded to all cabinet roles + Advisory) |
| Audit search | `audit.view` |
| System settings | `settings.manage` (⚠ new code, Super Admin only) |

## Out of scope
- Analytics dashboards (Phase 4), Prometheus/Grafana.

## Open questions
- ⚠ Should Advisory see the dashboard? (Default: yes, read-only.)
