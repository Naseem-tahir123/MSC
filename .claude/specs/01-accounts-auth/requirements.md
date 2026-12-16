# 01 Accounts & Auth: Requirements

## Purpose
Give every person a secure login identity. This spec delivers registration of the bare
account, email verification, login/logout, password reset, the `/me` endpoint, rate limits and
the security baseline (SEC-01–04). It also lays the **frontend foundation** that every later
spec reuses: design tokens, base components, the API client, form handling and the auth pages.
Organizational data (village, institution…) belongs to the membership spec (04).

## SRS references
§10.3 (auth choice), §11.1 `USER`, §12.1 conventions, §12.2 Auth rows, §13.2 design system,
§13.4 forms, §13.5 accessibility, §14.1 SEC-01–04, FR-MEM-02, NFR-11/12/13.

## User stories
- As a visitor, I want to create an account with my email and password and verify my email,
  so that I can apply for membership.
- As a user, I want to log in and out and reset a forgotten password.
- As a privileged user, I want two-factor authentication so that my account cannot be taken
  over with just a password.

## Functional requirements
| ID | Priority | Requirement |
|----|----------|-------------|
| FR-MEM-02 | Must | Registration shall verify the email address by a one-time link valid for 24 hours before the application can be submitted. Expired links can be re-sent. |
| AUTH-01 | Must | Login with email + password creates a Django session (HttpOnly, Secure in prod, SameSite=Lax). Logout destroys it. |
| AUTH-02 | Must | Password reset by emailed one-time link; reset invalidates other sessions. |
| AUTH-03 | Must | `GET /me` returns the current user, status and effective permission codes (empty list until spec 03 wires RBAC). |
| AUTH-04 | Must | Duplicate email at registration returns "account exists, log in or reset" without revealing more. |
| AUTH-05 | Must | TOTP two-factor authentication: enrolment (QR + confirm code), verification at login, recovery codes. Enforcement for privileged roles is added in spec 03 (SEC-03). |

## Acceptance criteria
- **AC-1** Registering creates an inactive-for-application user (`email_verified = false`) and
  sends exactly one verification email; clicking the link within 24 h sets `email_verified = true`.
- **AC-2** A link older than 24 h returns 422 with a "resend" path; resend issues a new token and
  invalidates the old one.
- **AC-3** 10 failed logins for one account → 15-minute lock and one email to the owner; the
  error message is always the generic "Email or password incorrect".
- **AC-4** Login rate limit 5/min per IP and 20/hour per account; registration 3/hour per IP;
  over the limit returns 429 with `Retry-After`.
- **AC-5** Session ID rotates on login. Sessions expire after 14 days.
- **AC-6** Unsafe requests without a CSRF token return 403.
- **AC-7** Passwords are hashed with Argon2id; passwords < 10 chars or on the common list are
  rejected with 422.
- **AC-8** A user with TOTP enabled must supply a valid code (or recovery code) after the
  password before a full session is granted.
- **AC-9** Errors use RFC 9457 problem details with `request_id`; success uses the `{data, meta}`
  envelope.

## Permissions
| Action | Permission | Who |
|--------|-----------|-----|
| register, verify email, login, password reset | none | Public |
| `/me`, logout, 2FA setup | authenticated | Any user |

## Non-functional / security
- SEC-01: Argon2id, min 10 chars, common-password list, no composition rules.
- SEC-02: session cookie flags, 14-day expiry, rotation on login. (2-hour idle timeout for
  cabinet roles is wired in spec 03 when roles exist.)
- SEC-04: lockout + generic messages.
- NFR-12: UI strings externalized (English first) so Urdu can be added without code change.
- NFR-13: the registration flow works on a phone in under 5 minutes.

## Out of scope
- Profile fields, membership application (spec 04).
- Roles/permissions and 2FA enforcement (spec 03).
- Social login, magic-link login, JWT.

## Open questions
- ⚠ TO CONFIRM: email provider (Brevo / Resend / SES). Dev uses Mailpit.
