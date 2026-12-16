# 09 Admin Dashboard & Settings: Tasks

## Backend
- [ ] 1. `SystemSetting` + registry + cached access + seed `dashboard.view` / `settings.manage` permissions. Test: `apps/common/tests/test_settings.py`
- [ ] 2. Replace hard-coded values (contact email, WhatsApp link, payment accounts, reminder toggle) with settings. Test: existing suites green + `test_dues_reminder_toggle` (AC-3)
- [ ] 3. Settings + villages management API (FR-ADM-04). Test: `test_only_super_admin_manages_settings`
- [ ] 4. Dashboard counters composer + API (FR-ADM-01). Test: `test_dashboard_counters` (AC-1/2)
- [ ] 5. Audit search API (ADM-05). Test: `test_audit_search_filters` (AC-4)
- [ ] 6. `/me/home` composer (ADM-06). Test: `test_member_home_shape`
- [ ] 7. `seed_e2e` command + guarded test clock endpoint. Test: `test_clock_endpoint_absent_in_prod_settings`

## Frontend
- [ ] 8. Member home screen. Check: manual at 360 px; two taps to dues/events/opportunities
- [ ] 9. Manage dashboard. Check: manual
- [ ] 10. Audit log viewer with diff. Check: manual
- [ ] 11. Settings + village editor. Check: manual
- [ ] 12. Playwright setup + J1–J5 specs; CI E2E job (ADM-07, AC-5). Check: CI green

## Wrap-up
- [ ] 13. Full check suite green; README status → `in-review`; MVP exit checklist (§16.2) noted in `docs/RUNBOOK.md`.
