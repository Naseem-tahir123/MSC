# 04 Membership: Design

## Data model (`apps.members`)
### Village
`id` (int), `name` (unique), `active` (bool). Seeded; "Other" is handled as `village = null` +
`village_other` text.

### MemberProfile (AuditedModel)
| Field | Type | Constraints |
|-------|------|-------------|
| user | O2O User | PK |
| full_name | varchar(100) | 3–100 chars |
| member_no | varchar(16) | unique, null until approved |
| village | FK Village | null |
| village_other | varchar(100) | required when village is null (CHECK) |
| institution | varchar(150) | |
| study_level | varchar | CHECK in (`matric`,`fsc`,`bs`,`ms`,`phd`,`other`) |
| city | varchar(80) | |
| joined_on | date | set on approval |
| directory_visible | bool | default true |
| photo_key | varchar | private-bucket key, null |
| privacy_version | varchar | accepted notice version |
| deletion_requested_at | timestamptz | null |
Index: GIN trigram on `full_name`, `institution` (`pg_trgm`).

### MemberNumberSequence
`year` (PK), `last_value`. Incremented with `SELECT … FOR UPDATE` in the approval transaction.

### MembershipApplication (AuditedModel)
| Field | Type | Constraints |
|-------|------|-------------|
| id | uuid | PK |
| user | FK User | |
| status | varchar | CHECK in (`submitted`,`info_requested`,`approved`,`rejected`,`closed`) |
| id_card_key | varchar | null |
| reviewed_by | FK User | null |
| decision_note | text | |
| submitted_at, decided_at | timestamptz | |
Index: `(status, submitted_at)`. A partial unique index allows one open application per user.

### MembershipStatusHistory: append-only
`user`, `from_status`, `to_status`, `reason`, `actor`, `at`.

## Services (`apps.members.services`)
| Function | Notes |
|----------|-------|
| `register(data) -> User` | Transaction: `accounts.create_user` + profile draft + send verification. Phone normalization to `+923XXXXXXXXX`. |
| `submit_application(user, id_card=None)` | Requires `email_verified`; upload validation (≤ 2 MB, sniffed type), image re-encoded / EXIF stripped (SEC-11) |
| `approve(reviewer, application)` | Lock the row; status must be `submitted` (409); reviewer ≠ applicant (403); assign the member number; `user.status = active`; history; **`finance.services.create_initial_obligation(user, month)`**, added by spec 05 (until then a no-op hook guarded by `apps.is_installed`/a feature flag is **not** used: spec 04 leaves a clearly named call to a function that spec 05 implements, initially defined in finance as a stub returning None); welcome email with the WhatsApp link; audit |
| `reject(reviewer, application, reason)` / `request_info(reviewer, application, message)` | |
| `resubmit(user, application, changes)` | `info_requested` → `submitted` |
| `change_status(actor, user, to_status, reason)` | Allowed transitions: active↔suspended, active→alumni, active/suspended→left. History + audit |
| `update_own_profile(user, data)` | Disallowed fields → 422 |
| `directory(viewer, search=None)` / `profile_for(viewer, user)` | Field filtering by permission |
| `is_active_member(user)`, `active_member_ids(on_month)` | For finance/events |
| `export_csv(viewer)` | |
| `request_deletion(user)` / `anonymize_due()` | MEM-12 |
| `import_members(csv_path)` | MEM-13 |

## API (`/api/v1`)
| Method | Path | Permission |
|--------|------|------------|
| POST | `/auth/register` | Public (now includes profile fields; replaces the spec 01 account-only body) |
| GET | `/villages` | Public |
| GET, PATCH | `/me/profile` | User |
| POST | `/me/profile/photo` | User |
| POST | `/me/deletion-request` | User |
| GET, POST, PATCH | `/applications/mine` | Applicant (own) |
| GET | `/applications?status=submitted` | `members.application.review` |
| GET | `/applications/{id}` | `members.application.review` |
| POST | `/applications/{id}/approve`, `/reject`, `/request-info` | `members.application.review` |
| GET | `/members?search=` | `members.directory.view` (fields by permission) |
| GET | `/members/{id}` | `members.directory.view` |
| POST | `/members/{id}/status` | `members.status.change` |
| PATCH | `/members/{id}/name` | `members.status.change` |
| GET | `/members/export.csv` | `members.status.change` |
| GET | `/files/{key}` | Signed-URL redirect after an object-level check (shared helper in `apps.common.storage`) |

## Background jobs
| Task | Schedule |
|------|----------|
| `members.close_idle_info_requests` | daily, 30 days idle → `closed` + email |
| `members.pending_applications_digest` | daily 09:00 PKT, to Secretariat holders |
| `members.purge_id_cards` | daily, decided > 90 days |
| `members.anonymize_deleted` | daily, requested > 30 days |

## Frontend
| Route | Screen |
|-------|--------|
| `(public)/join` | Multi-step registration (Stepper): account → profile → privacy consent; tel input with +92 mask; draft autosaved to localStorage |
| `(member)/application` | Status of own application, respond to info requests, upload ID card |
| `(member)/profile` | Edit profile, photo upload (client-side compression), directory visibility, deletion request |
| `(member)/directory` | Search + cards |
| `(cabinet)/manage/applications` | Queue + detail with ID card preview; Approve / Reject / Ask with ConfirmDialog |
| `(cabinet)/manage/members` | List, filters, status change with reason, name edit, CSV export |

## Testing strategy
- AC tests in `apps/members/tests/`. A concurrency test for member numbers (two threads,
  `transaction=True`). Field-visibility test per role. Upload tests (oversize, wrong type).
