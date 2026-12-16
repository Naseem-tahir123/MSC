# 03 Organization & RBAC: Tasks

## Backend
- [ ] 1. Permission registry (`apps/org/permissions.py`) + `Permission`, `Role`, `RolePermission` models. Test: `test_registry_codes_unique`
- [ ] 2. `Position`, `Term` (btree_gist + exclusion constraint), `Appointment`, `SuperAdminGrant` models + migrations. Test: `test_term_overlap_rejected_by_db`
- [ ] 3. Seed data migration: permissions, roles, matrix, positions. Test: `test_permission_matrix` (AC-7)
- [ ] 4. `effective_permissions` / `has_permission` + delegate from accounts; `/me` returns codes. Test: `apps/org/tests/test_effective_permissions.py` (AC-1)
- [ ] 5. `HasPermission` permission class, `PublicEndpoint`, finance denial auditing. Test: `test_denial_on_finance_is_audited`
- [ ] 6. SEC-05 URL-walk test; annotate existing views. Test: `test_every_view_declares_permission` (AC-8)
- [ ] 7. Term and position services + API. Test: `apps/org/tests/test_terms_api.py` (AC-2)
- [ ] 8. Appointment services + API (max holders, active member, one elected post, end early, Super Admin flag). Test: `apps/org/tests/test_appointments.py` (AC-3–6)
- [ ] 9. Leadership current/history endpoints. Test: `test_leadership_current_public` (AC-10)
- [ ] 10. Roles/permissions editing API (`roles.edit`). Test: `test_only_super_admin_edits_roles`
- [ ] 11. `createsuperadmin` command (max 2 active). Test: `test_createsuperadmin_limit`
- [ ] 12. 2FA enforcement middleware for privileged roles. Test: `test_finance_without_2fa_gets_403` (AC-9)
- [ ] 13. Cabinet idle timeout + session rotation on privilege change; audit cabinet logins. Test: `test_cabinet_idle_timeout`

## Frontend
- [ ] 14. `usePermissions` + `<Can>`; cabinet layout with a permission-filtered Manage menu. Check: build, manual
- [ ] 15. Manage → Leadership & terms screen (create term, appoint, end early). Check: manual (J3 path)
- [ ] 16. Member leadership history page. Check: manual

## Wrap-up
- [ ] 17. Full check suite green; README status → `in-review`.
