# 01 Accounts & Auth: Tasks

## Backend
- [x] 1. Add deps `argon2-cffi`, `django-otp`, `qrcode`; set Argon2 first in `PASSWORD_HASHERS`, session settings (14 days, rotate on login). Test: `test_password_hasher_is_argon2`
- [x] 2. Common API plumbing: envelope renderer, RFC 9457 exception handler, `Conflict`, `RequestIDMiddleware`. Test: `apps/common/tests/test_api_plumbing.py`
- [ ] 3. Throttle classes and settings (§12.1 limits). Test: `test_login_rate_limit_returns_429_with_retry_after`
- [ ] 4. Extend `User` (citext email, status, lockout fields) + migration. Test: `test_email_unique_case_insensitive`
- [ ] 5. `EmailToken` model + token service (hash, expiry, single use, supersede). Test: `apps/accounts/tests/test_tokens.py`
- [ ] 6. `send_email` Celery task with retries + email templates (verify, reset, lockout). Test: `test_send_email_retries`
- [ ] 7. Register + verify-email + resend endpoints (FR-MEM-02, AC-1/2, AUTH-04). Test: `apps/accounts/tests/test_register_verify.py`
- [ ] 8. CSRF bootstrap, login/logout with lockout (AC-3/5/6). Test: `apps/accounts/tests/test_login.py`
- [ ] 9. Password reset request/confirm (AUTH-02). Test: `apps/accounts/tests/test_password_reset.py`
- [ ] 10. `GET /me` + `effective_permissions` stub (AUTH-03). Test: `test_me_requires_auth`, `test_me_shape`
- [ ] 11. TOTP enrolment, confirm, disable, login OTP step, recovery codes (AUTH-05, AC-8). Test: `apps/accounts/tests/test_totp.py`
- [ ] 12. Register accounts URLs under `/api/v1`; check the OpenAPI schema generates without warnings. Test: `test_schema_generates`

## Frontend
- [ ] 13. Install TanStack Query, React Hook Form, Zod, vitest; providers in root layout. Check: build
- [ ] 14. Design tokens + base UI components + i18n helper. Check: lint, typecheck, build
- [ ] 15. API client: envelope unwrap, `ApiError` with field errors, CSRF bootstrap + vitest. Check: `npm test`
- [ ] 16. Public and member layout shells (bottom bar / sidebar, auth guard). Check: manual at 360 px
- [ ] 17. Register + verify-email pages. Check: manual flow against Mailpit
- [ ] 18. Login (with OTP step), logout, forgot/reset password pages. Check: manual
- [ ] 19. Account security page (2FA setup with QR, recovery codes). Check: manual

## Wrap-up
- [ ] 20. Add `npm test` to CI; full check suite green; README status → `in-review`.
