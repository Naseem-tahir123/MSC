# 06 Events: Design

## Data model (`apps.events`)
### Event (AuditedModel)
| Field | Type | Constraints |
|-------|------|-------------|
| id | uuid | PK |
| slug | slug | unique |
| title | varchar(150) | |
| type | varchar | CHECK in (seminar, study_tour, counselling, volunteer, meeting, sports, cultural, other) |
| description | text | limited Markdown (sanitized like announcements) |
| venue / online_link / map_link | varchar | at least one of venue or online_link |
| starts_at / ends_at | timestamptz | ends > starts |
| capacity | int | null = unlimited, > 0 |
| reg_deadline | timestamptz | ≤ starts_at |
| audience | varchar | CHECK in (public, members) |
| status | varchar | CHECK in (draft, published, completed, cancelled) |
| cover_key | varchar | public bucket path or signed |
| attendance_unlocked_until | timestamptz | null |
Index: `(status, starts_at)`.

### EventRegistration (AuditedModel)
| Field | Type | Constraints |
|-------|------|-------------|
| id | uuid | PK |
| event | FK Event | |
| user | FK User | |
| status | varchar | CHECK in (registered, waitlisted, cancelled) |
| waitlist_pos | int | null unless waitlisted |
| attendance | varchar | CHECK in (unmarked, present, absent), default unmarked |
| marked_by | FK User | null |
| walk_in | bool | |
Constraint: `UNIQUE (event_id, user_id)`; index `(event_id, status, waitlist_pos)`.
Re-registering after cancelling reuses the row.

## Services (`apps.events.services`)
| Function | Notes |
|----------|-------|
| `create_event`, `update_event` | Editable fields depend on status |
| `publish(actor, event)` / `cancel(actor, event, reason)` | Notifications via the comms hook (spec 07); until then email via `accounts.send_email` |
| `register(user, event)` | Active member, published, before the deadline (422); lock the event; registered or waitlisted at the next position |
| `cancel_registration(user, event)` | Promote the lowest `waitlist_pos`, renumber, email the promoted member |
| `mark_attendance(actor, event, marks)` / `add_walk_in(actor, event, user)` | Window: starts_at → ends_at + 7 d (or unlocked) else 409 |
| `unlock_attendance(actor, event, until)` | audit |
| `complete_due_events()` | published + ended + attendance saved → completed |
| `attended_events(user)` | FR-EVT-05 |
| `registrants(viewer, event)` / `export_csv(viewer, event)` | Field filtering |
| `get_event(id)`, `upcoming(limit)` | For comms/dashboard/website |

## API (`/api/v1`)
| Method | Path | Permission |
|--------|------|------------|
| GET | `/events?when=upcoming\|past`, `/events/{slug}` | Public (audience-filtered) |
| POST, PATCH | `/events`, `/events/{id}` | `events.manage` |
| POST | `/events/{id}/publish`, `/cancel` | `events.manage` |
| POST, DELETE | `/events/{id}/registration` | `events.register` (own) |
| GET | `/me/registrations` | User |
| GET, PUT | `/events/{id}/attendance` | `events.attendance.mark` |
| POST | `/events/{id}/walk-ins` | `events.attendance.mark` |
| POST | `/events/{id}/unlock-attendance` | `events.unlock` |
| GET | `/events/{id}/registrants.csv` | `events.attendance.mark` |
| GET | `/members/{id}/attended-events` | `members.directory.view` / self |

## Background jobs
| Task | Schedule |
|------|----------|
| `events.complete_due_events` | hourly |

## Frontend
| Route | Screen |
|-------|--------|
| `(member)/events` | Tabs: upcoming / my registrations / attended |
| `(member)/events/[slug]` | Date, venue + map link, seats left, registration state; Register / Cancel |
| `(cabinet)/manage/events` | List + create/edit form (cover upload), publish/cancel |
| `(cabinet)/manage/events/[id]/attendance` | Registrant list, present/absent toggles (mobile-friendly), walk-ins, export |
| Public event pages | Built in spec 08 from the same API |

## Testing strategy
- AC-1–8 tests; a concurrency test for capacity; freezegun for the deadline and attendance window.
