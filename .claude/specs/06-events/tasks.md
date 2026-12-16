# 06 Events: Tasks

## Backend
- [ ] 1. `Event`, `EventRegistration` models, constraints, indexes; seed the `events.unlock` permission. Test: `apps/events/tests/test_models.py`
- [ ] 2. Create/edit/publish/cancel services + API (FR-EVT-01/02). Test: `test_event_lifecycle`, `test_cancel_notifies_registrants` (AC-7)
- [ ] 3. Public/member listing with audience filtering. Test: `test_members_only_hidden_from_public` (AC-5)
- [ ] 4. Register / cancel with waitlist promotion and locking (FR-EVT-03). Test: `test_waitlist_promotion` (AC-1/2/4/8)
- [ ] 5. Attendance marking, walk-ins, 7-day window, unlock (FR-EVT-04). Test: `test_attendance_window_409` (AC-3)
- [ ] 6. Attended events per member (FR-EVT-05). Test: `test_attended_events`
- [ ] 7. Registrant list/export with field filtering (FR-EVT-06). Test: `test_registrant_fields_by_permission` (AC-6)
- [ ] 8. `complete_due_events` job + event cost from finance (EVT-08). Test: `test_complete_due_events`

## Frontend
- [ ] 9. Member events list + detail with register/cancel. Check: manual (J4 path)
- [ ] 10. Manage → Events create/edit/publish/cancel. Check: manual
- [ ] 11. Attendance screen + export. Check: manual at 360 px

## Wrap-up
- [ ] 12. Full check suite green; README status → `in-review`.
