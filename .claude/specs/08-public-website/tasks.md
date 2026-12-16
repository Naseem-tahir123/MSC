# 08 Public Website: Tasks

## Backend
- [ ] 1. `SitePage`, `SitePageImage`, `ContactMessage` models + seed pages. Test: `apps/website/tests/test_models.py`
- [ ] 2. Site pages read/update API + images with consent (FR-PUB-03). Test: `test_only_editors_update_pages`
- [ ] 3. Contact endpoint with honeypot, throttle, email (FR-PUB-04). Test: `test_contact_honeypot_and_throttle` (AC-4)
- [ ] 4. Contact messages list/handled + 12-month purge job. Test: `test_purge_old_messages`
- [ ] 5. Public leadership fields (name, photo, position) (FR-PUB-02). Test: `test_public_leadership_changes_on_term_start` (AC-2)

## Frontend
- [ ] 6. Public layout (header/footer, nav), home page with hero and feeds (FR-PUB-01). Check: JS disabled
- [ ] 7. About, Join, Leadership pages. Check: JS disabled
- [ ] 8. Public events and announcements pages. Check: no members-only content (AC-6)
- [ ] 9. Contact page with a no-JS form. Check: manual with JS disabled
- [ ] 10. Sitemap, robots, metadata. Check: build
- [ ] 11. Manage → Site pages editor + contact messages. Check: manual (AC-3)
- [ ] 12. Lighthouse CI + Playwright/axe public smoke in CI (NFR-02, AC-5). Check: CI green

## Wrap-up
- [ ] 13. Full check suite green; README status → `in-review`.
