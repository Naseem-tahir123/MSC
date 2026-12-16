# 01 Accounts & Auth: Design

## Overview
`apps.accounts` owns identity. `apps.common` gets the shared API plumbing (envelope renderer,
problem-details exception handler, throttles, request ID). The frontend gets its foundation.

## Data model
### User (`apps.accounts.models.User`): exists, extend
| Field | Type | Constraints |
|-------|------|-------------|
| id | uuid | PK |
| email | citext | unique (switch from EmailField to CIText via `django.contrib.postgres` `CITextExtension` migration, or `db_collation` case-insensitive) |
| phone | varchar(20) | unique, nullable (set by membership) |
| email_verified | bool | default false |
| status | varchar(16) | CHECK in (`applicant`,`active`,`suspended`,`alumni`,`left`), default `applicant`. Transitions are owned by spec 04. |
| failed_login_count | int | default 0 |
| locked_until | timestamptz | null |

### EmailToken (`apps.accounts`)
| Field | Type | Constraints |
|-------|------|-------------|
| id | uuid | PK |
| user | FK User | |
| purpose | varchar | CHECK in (`verify_email`,`password_reset`) |
| token_hash | char(64) | unique; store SHA-256 of a random 32-byte token, never the token |
| expires_at | timestamptz | verify: +24 h, reset: +1 h |
| used_at | timestamptz | null |

Issuing a new token for a purpose marks older unused ones used.

### TOTP: use `django-otp` (`otp_totp`, `otp_static` for recovery codes).

## Services (`apps.accounts.services`)
| Function | Purpose |
|----------|---------|
| `create_user(email, password, **fields) -> User` | Validates password, creates user (used by spec 04 registration) |
| `send_verification_email(user)` / `verify_email(token)` | FR-MEM-02 |
| `authenticate_with_lockout(request, email, password)` | SEC-04 counters + lock |
| `request_password_reset(email)` / `reset_password(token, password)` | Always 202 for request |
| `get_user(user_id)` | For other modules |
| `effective_permissions(user) -> set[str]` | Returns `set()` now; spec 03 replaces the body with a call to `org.services` |

## Shared API plumbing (`apps.common`)
- `renderers.EnvelopeJSONRenderer`: wraps payloads as `{"data": ..., "meta": {...}}`
  (pagination meta included).
- `exceptions.problem_details_handler`: maps DRF/Django errors to RFC 9457
  (`type`, `title`, `status`, `errors`, `request_id`); 422 for validation errors.
- `exceptions.Conflict` (409).
- `middleware.RequestIDMiddleware`: reads `X-Request-ID` (from Caddy) or generates a ULID;
  exposes it on `request.request_id` and in the response header. JSON logging in spec 02.
- `throttles`: `LoginIPThrottle` 5/min, `LoginAccountThrottle` 20/h, `RegisterThrottle` 3/h,
  `UserThrottle` 120/min (default for authenticated).
- Settings: `PASSWORD_HASHERS` Argon2 first (`argon2-cffi`), `SESSION_COOKIE_AGE` 14 days,
  `REST_FRAMEWORK` renderer/handler/throttles registered.

## API (`/api/v1`)
| Method | Path | Permission | Notes |
|--------|------|------------|-------|
| POST | `/auth/register` | Public | Account-only in this spec (email, password, full name). Spec 04 extends with profile fields. 201 |
| POST | `/auth/verify-email` | Public | `{token}`. 200 / 422 expired |
| POST | `/auth/verify-email/resend` | Public | `{email}`. Always 202 |
| GET | `/auth/csrf` | Public | Sets the CSRF cookie for the SPA |
| POST | `/auth/login` | Public | `{email, password}` → 200 or `{otp_required: true}` |
| POST | `/auth/login/otp` | Partial session | `{code}` |
| POST | `/auth/logout` | User | |
| POST | `/auth/password-reset` | Public | Always 202 |
| POST | `/auth/password-reset/confirm` | Public | `{token, password}` |
| GET | `/me` | User | `{id, email, status, email_verified, otp_enabled, permissions: []}` |
| POST | `/me/2fa/setup`, `/me/2fa/confirm`, `/me/2fa/disable` | User | |

## Background jobs
| Task | Trigger | Notes |
|------|---------|-------|
| `accounts.send_email` | on demand | Generic templated email sender with 5 retries + exponential backoff (NFR-05). Reused by every module until spec 07 adds batching. |

## Frontend
**Foundation**
- Design tokens in `globals.css` / Tailwind theme: primary glacier blue, accent apricot orange,
  neutral greys, status colours (green/amber/red). All pairs ≥ 4.5:1. System font stack.
- Install TanStack Query, React Hook Form, Zod. `src/lib/api/client.ts` extended: envelope
  unwrapping, problem-details `ApiError` with field errors, CSRF bootstrap.
- Components in `src/components/ui`: Button, Input, Select, FormField (label + error +
  aria-live), Card, StatusBadge, Toast, ConfirmDialog, EmptyState, Skeleton.
- `src/lib/i18n/en.ts` string catalogue + `t()` helper (NFR-12).
- Layouts: `(public)` header/footer; `(member)` shell with bottom bar (Home, Dues, Events, More)
  on mobile and a left sidebar on desktop, guarded by a session check (redirect to login).

**Pages**
| Route | Screen |
|-------|--------|
| `/register` | Account form (email, name, password) → "check your email" |
| `/verify-email?token=` | Result + resend |
| `/login` | Email/password, then OTP step when required |
| `/forgot-password`, `/reset-password?token=` | Reset flow |
| `/account/security` | Enable/disable 2FA, show recovery codes |

## Cross-module interactions
- Spec 03 replaces `effective_permissions`. Spec 04 calls `create_user` and owns `status`.

## Testing strategy
- Unit: token expiry and single-use, lockout counters, password validators.
- API: each endpoint happy path + 401/403/422/429; CSRF enforced (`APIClient(enforce_csrf_checks=True)`).
- Envelope/problem-details shape snapshot tests.
- Frontend: vitest set up with one test for the API client's error parsing.
