# 04 Membership: Tasks

## Backend
- [ ] 1. `Village` + seed, `MemberProfile`, `MemberNumberSequence`, `MembershipApplication`, `MembershipStatusHistory` models + `pg_trgm` indexes. Test: `apps/members/tests/test_models.py`
- [ ] 2. Private upload helper (size/type sniffing, image re-encode, random keys, signed URL view). Test: `apps/common/tests/test_uploads.py`
- [ ] 3. Registration with profile fields + validation (FR-MEM-01, MEM-11). Test: `test_register_validation`
- [ ] 4. Submit / resubmit application with ID card (FR-MEM-03). Test: `test_submit_requires_verified_email`
- [ ] 5. Review queue + approve (member number, history, audit, finance hook stub) (FR-MEM-04/05). Test: `test_approve` (AC-1/2/3/5)
- [ ] 6. Reject / request info + emails (AC-4). Test: `test_reject_requires_reason`
- [ ] 7. Own profile read/update, photo upload (FR-MEM-06). Test: `test_member_cannot_edit_name` (AC-8)
- [ ] 8. Directory + member detail with field filtering (FR-MEM-07). Test: `test_directory_fields_by_permission` (AC-6)
- [ ] 9. Status change + name edit + history (FR-MEM-08/09). Test: `test_status_change_history` (AC-7)
- [ ] 10. CSV export (FR-MEM-10). Test: `test_export_fields` (AC-9)
- [ ] 11. Scheduled jobs: idle close, digest, ID card purge, anonymization (MEM-12/14/15). Test: `apps/members/tests/test_jobs.py`
- [ ] 12. `import_members` command with invite emails (MEM-13). Test: `test_import_members_csv`

## Frontend
- [ ] 13. Join flow (stepper, phone mask, draft autosave, privacy consent). Check: manual at 360 px, < 5 min
- [ ] 14. Own application status page + info-request response. Check: manual
- [ ] 15. Profile page (edit, photo, visibility, deletion request). Check: manual
- [ ] 16. Member directory. Check: manual
- [ ] 17. Manage → Applications queue + review. Check: manual (J1 path)
- [ ] 18. Manage → Members (status change, export). Check: manual

## Wrap-up
- [ ] 19. Full check suite green; README status → `in-review`.
