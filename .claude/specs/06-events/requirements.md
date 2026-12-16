# 06 Events: Requirements

## Purpose
Seminars, study tours, counselling sessions and volunteer drives are announced, registered for
and attended on the platform (BR-06). Capacity is enforced with a waitlist, and attendance builds
each member's record.

## SRS references
FR-EVT-01–07, §8.4 lifecycle, §11.1 EVENT / EVENT_REGISTRATION, §11.3 unique registration,
§11.4 indexes, §12.2 Events rows, §13.3 Event detail, §6 data-access boundary, §15.3.

## User stories
- As a Portfolio Lead, I want to publish a seminar with a capacity and deadline and mark
  attendance afterwards.
- As a member, I want to register in two taps and be told if I'm waitlisted.
- As a waitlisted member, I want to be promoted and emailed automatically when a seat frees up.

## Functional requirements
| ID | Priority | Requirement |
|----|----------|-------------|
| FR-EVT-01 | Must | Users with `events.manage` shall create events: title, type (Seminar, Study tour, Career counselling session, Volunteer drive, Meeting, Sports, Cultural, Other), description, venue or online link, start/end, capacity (optional), registration deadline, audience (Public, Members only), cover image. |
| FR-EVT-02 | Must | Events move through draft → published → completed or cancelled. Cancelling notifies all registrants. Publishing notifies members. |
| FR-EVT-03 | Must | Active members shall register and cancel until the deadline. When capacity is reached, further registrations join a waitlist, promoted in order on cancellation. |
| FR-EVT-04 | Must | Organizers shall mark attendance per registrant (present/absent) and add walk-ins who are members, up to 7 days after the event ends. After that the event is locked; a President can unlock it (audit-logged). |
| FR-EVT-05 | Must | Each member's profile shall list events attended. |
| FR-EVT-06 | Must | Organizers shall export the registrant list (name, institution, and phone only if they hold `members.contact.view`). |
| FR-EVT-07 | Phase 2 | Study tour fees through the ledger. **Out of scope** (⚠ Q7). |
| EVT-08 | Must | Expenses linked to an event show its total cost to cabinet roles (reads `finance.services`). |

## Acceptance criteria
- **AC-1** Given capacity N, the (N+1)th registration is waitlisted with position 1. When any
  registrant cancels, the waitlisted member becomes registered and receives one email.
- **AC-2** Registration after the deadline returns 422.
- **AC-3** Attendance edits more than 7 days after the end return 409 unless unlocked.
- **AC-4** Concurrent registrations never exceed capacity (row lock on the event).
- **AC-5** Members-only events are not returned to anonymous users; public events are.
- **AC-6** Portfolio Leads without `members.contact.view` see only names and institutions of
  registrants.
- **AC-7** Cancelling an event emails every registered and waitlisted member once.
- **AC-8** A member cannot register twice (unique constraint → 409).

## Permissions
| Action | Permission |
|--------|-----------|
| List/detail public events | `events.view_public` (Public) |
| Members-only events | active member |
| Create/edit/publish/cancel | `events.manage` |
| Register/cancel own | `events.register` |
| Attendance, export | `events.attendance.mark` |
| Unlock attendance | President role (⚠ add a permission code `events.unlock`; seed to President) |

## Out of scope
- Event fees (Phase 2), portfolio scoping (Phase 2), event reminders (spec 07).

## Open questions
- ⚠ Q12: should organizers see phone numbers for study tours (safety)?
