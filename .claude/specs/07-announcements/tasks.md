# 07 Announcements & Notifications: Tasks

## Backend
- [ ] 1. `Notification`, `NotificationPreference`, `EmailDelivery` models + read-only admin. Test: `apps/comms/tests/test_models.py`
- [ ] 2. Delivery pipeline: `deliver_email` with retries, `drain_queue` 50/min, templates. Test: `test_delivery_retries_then_fails` (NFR-05)
- [ ] 3. `notify()` with preferences, force for urgent, dedupe. Test: `test_notify_respects_preferences`
- [ ] 4. Migrate accounts/members/finance/events email sends to `comms`. Test: existing suites stay green
- [ ] 5. Inbox + mark read + preferences API (FR-ANN-06). Test: `test_inbox_mark_read` (AC-3)
- [ ] 6. `Announcement` model, Markdown render + sanitize (SEC-07). Test: `test_markdown_sanitized` (AC-5)
- [ ] 7. Announcement CRUD/publish/archive API with audience resolution (FR-ANN-01/03). Test: `test_publish_to_members` (AC-1/2/6)
- [ ] 8. Opportunities closing soon + auto-archive job (FR-ANN-02). Test: `test_archive_expired` (AC-4)
- [ ] 9. WhatsApp share URL in the API (FR-ANN-04). Test: `test_whatsapp_url` (AC-7)
- [ ] 10. Event reminders job (FR-ANN-05). Test: `test_event_reminder_once` (AC-8)
- [ ] 11. Dues reminders job behind a setting (FR-ANN-07). Test: `test_dues_reminder_only_arrears`

## Frontend
- [ ] 12. Announcements list/detail with share button; unread badge. Check: manual (J5 path)
- [ ] 13. Notification preferences page. Check: manual
- [ ] 14. Manage → Announcements editor with preview. Check: manual

## Wrap-up
- [ ] 15. Full check suite green; README status → `in-review`.
