# 03 Organization & RBAC: Design

## Data model (`apps.org`)
### Permission
| Field | Type | Constraints |
|-------|------|-------------|
| code | varchar(64) | PK, e.g. `dues.verify` |
| description | text | |
Seeded and kept in sync by a data migration from `apps/org/permissions.py` (a Python registry,
which is the single source of codes). A check fails if code references a code that is not in the
registry.

### Role
| Field | Type | Constraints |
|-------|------|-------------|
| id | uuid | PK |
| key | slug | unique (`president`, `finance`, …; `member`, `applicant`, `alumni` are baseline) |
| name | varchar | |
| is_baseline | bool | baseline roles are mapped from `User.status` |
| permissions | M2M Permission | through `RolePermission` |

### RolePermission
`(role, permission)` unique, with an optional `scope` field (`full` / `read` / `own`) to encode
R/Own.

### Position
| Field | Type | Constraints |
|-------|------|-------------|
| id | uuid | PK |
| name | varchar | unique |
| kind | varchar | CHECK in (`elected`, `selected`) |
| default_role | FK Role | PROTECT |
| max_holders | int | ≥ 1 |
| sort_order | int | |

### Term
| Field | Type | Constraints |
|-------|------|-------------|
| id | uuid | PK |
| name | varchar | unique, e.g. `2026-27` |
| starts_on / ends_on | date | `ends_on > starts_on` |
| election_note | text | |
Constraint: `EXCLUDE USING gist (daterange(starts_on, ends_on, '[]') WITH &&)` (needs the
`btree_gist` extension migration).

### Appointment
| Field | Type | Constraints |
|-------|------|-------------|
| id | uuid | PK |
| user | FK User | |
| position | FK Position | |
| term | FK Term | |
| starts_on / ends_on | date | within the term's dates |
| ended_early_on | date | null |
| end_reason | text | required when `ended_early_on` is set (CHECK) |
Index: `(user_id, starts_on, ends_on)`. Active on date D ⇔
`starts_on ≤ D ≤ COALESCE(ended_early_on, ends_on)`.

### SuperAdminGrant
`user` (unique), `granted_by`, `granted_at`, `revoked_at`. At most 2 active (checked in the
service). Super Admin is granted outside terms.

All of these except Permission/RolePermission inherit `AuditedModel`.

## Services (`apps.org.services`)
| Function | Purpose |
|----------|---------|
| `effective_permissions(user, on=None) -> frozenset[str]` | baseline(status) ∪ active appointments' roles ∪ super_admin. Cached on the request object. |
| `has_permission(user, code, on=None) -> bool` | |
| `create_position(...)`, `create_term(...)` | Validation + audit |
| `appoint(actor, user, position, term, starts_on=None, ends_on=None)` | Active member, max holders (row lock on the position), one elected post per term, flags Super Admin appointments after bootstrap, audit |
| `end_appointment_early(actor, appointment, on, reason)` | |
| `current_leadership(on=None)`, `leadership_history()` | Read models for the API and the public site |
| `holds_cabinet_role(user)`, `requires_2fa(user)` | For idle timeout / 2FA enforcement |

`accounts.services.effective_permissions` now delegates to `org.services.effective_permissions`.

## Permission enforcement (`apps.common.permissions`)
- `HasPermission(code)` DRF permission class factory; views declare
  `required_permission = "dues.verify"` (or a per-action dict). Denials on `dues.*`,
  `expenses.*` and `finance.*` call `audit.services.record_denial`.
- `PublicEndpoint` marker for views that need no login.
- `TwoFactorEnforcementMiddleware`: if `requires_2fa(user)` and the session is not OTP-verified,
  return 403 `{"type": ".../errors/2fa-required"}` except for an allow-list.
- `CabinetIdleTimeoutMiddleware`: 2-hour idle timeout for cabinet-role sessions; rotate the
  session key when permissions change between requests.
- Management command `createsuperadmin <email>` creates a `SuperAdminGrant` (bootstrap).

## API (`/api/v1`)
| Method | Path | Permission |
|--------|------|------------|
| GET | `/leadership/current` | Public |
| GET | `/leadership/history` | `members.directory.view` |
| GET, POST, PATCH | `/terms`, `/terms/{id}` | `terms.manage` (GET also `positions.view`) |
| GET, POST, PATCH | `/positions`, `/positions/{id}` | `terms.manage` |
| GET, POST | `/terms/{id}/appointments` | `positions.appoint` |
| PATCH | `/appointments/{id}/end` | `positions.appoint` |
| GET, PUT | `/roles`, `/roles/{id}/permissions` | `roles.edit` |
| GET | `/permissions` | `roles.edit` |

## Seed data (data migration)
Permissions from the registry; roles + matrix from requirements.md; positions from §3/§6 (⚠
confirm against the constitution): President, Vice President (elected); General Secretary, Joint
Secretary, Office Secretary, Finance Secretary, Career Counselling Secretary, Information
Secretary, Social Media Secretary, Community Service Secretary, Leadership & Skills Secretary
(selected; default roles per the matrix); Advisory Council Member (selected, Advisory,
`max_holders` 5 ⚠).

## Frontend
| Route | Screen |
|-------|--------|
| `(cabinet)/manage/leadership` | Current term, positions with holders, "Prepare next term" (create term, appoint per position, end early with reason) |
| `(member)/leadership` | History of terms and holders |
| `src/lib/auth/permissions.ts` | `usePermissions()` from `/me`; `<Can permission="...">` hides UI the user can't use |
| `(cabinet)/layout.tsx` | "Manage" menu: items shown only with their permission |

## Testing strategy
- Matrix test (AC-7), URL-walk test (AC-8), `freezegun` term boundary tests (AC-1),
  exclusion-constraint test with raw insert (AC-2), max-holders race test with two transactions.
