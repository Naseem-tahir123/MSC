# 03 Organization & RBAC: Requirements

## Purpose
Tie access rights to **leadership terms**, not to accounts (BR-05). A user holds a position for a
term. Permissions come from that appointment and expire with it, so each election is a data
change, not a code change. This spec also delivers the permission system that every later endpoint
uses: deny by default, with checks by permission code.

## SRS references
§6 (model, roles, matrix, rules), FR-ORG-01–06, §8.3, §11.1 TERM/POSITION/APPOINTMENT/ROLE/
PERMISSION, §11.2 effective permissions, §11.3 term overlap constraint, §11.4 appointment index,
§12.2 Org rows, §13.3 "Leadership & terms" screen, SEC-02 (idle timeout), SEC-03 (2FA), SEC-05.

## User stories
- As the President, I want to create the next term and appoint the new cabinet before
  handover, so that there is no gap in access.
- As an outgoing Finance Secretary, I want to lose access to the payments queue automatically
  when my term ends, with no manual step.
- As a member, I want to see the current and past leadership.
- As the Super Admin, I want to edit which permissions a role bundles, without a deploy.

## Functional requirements
| ID | Priority | Requirement |
|----|----------|-------------|
| FR-ORG-01 | Must | Super Admin or President shall define positions: name, elected/selected, default role, display order, max holders. |
| FR-ORG-02 | Must | President shall create a term with start and end dates. Terms may not overlap. Optional election note. |
| FR-ORG-03 | Must | President shall appoint an active member to a position within a term. The system shall reject an appointment that exceeds the position's max holders. |
| FR-ORG-04 | Must | An appointment grants its role from its start date and revokes it at its end date or on early termination (reason required), checked at request time, not by a batch job. |
| FR-ORG-05 | Must | The leadership history (all past terms and holders) shall be viewable by members. |
| FR-ORG-06 | Must | Bootstrapping: the first President appointment is made by Super Admin; afterwards Super Admin appointments are audit-flagged. |
| RBAC-01 | Must | Permission codes are fixed in code and seeded by migration. Roles are editable bundles (`roles.edit`). Code never checks role names. |
| RBAC-02 | Must | Effective permissions = baseline role from `User.status` ∪ roles of all active appointments. Computed per request, cached for the request only, never stored. |
| RBAC-03 | Must | `super_admin` is a technical role held by at most 2 people, granted outside terms; every use is audit-logged. |
| RBAC-04 | Must | One person may hold at most one **elected** position per term. ⚠ TO CONFIRM (Q2). |
| SEC-03 | Must | TOTP 2FA mandatory for Super Admin, President and Finance roles. A user who holds one without 2FA is limited to the 2FA setup screen. |
| SEC-02 | Must | 2-hour idle session timeout for users with any cabinet role; session rotated on privilege change. |
| SEC-05 | Must | Every API view declares a required permission; a test asserts no view is missing one. |

## Roles (seed data; editable)
| Role | Held by | Purpose |
|------|---------|---------|
| Super Admin | 1–2 technical maintainers | Configuration, role editing, account recovery |
| President | President, Vice President | Full organizational authority except role editing |
| Secretariat | General Secretary, Joint Secretary, Office Secretary | Membership and announcements |
| Finance | Finance Secretary | Dues and expenses |
| Portfolio Lead | Career Counselling, Information, Social Media, Community Service, Leadership & Skills secretaries | Events, opportunities, resources in their area |
| Advisory | Advisory Council members | Read-only oversight |
| Member | Active members (status baseline) | Self-service |
| Applicant | Pending applicants (status baseline) | Own application only |
| Alumni | Graduated former members (status baseline) | Phase 3 features; in MVP: no member permissions beyond own dues |

## Permission matrix (MVP)
⚠ **TO CONFIRM.** The SRS's tick marks could not be extracted from the PDF. This matrix is
**inferred** from the role purposes (§6), the visibility table (§14.2), workflow approvals (§8)
and the endpoint table (§12.2). It is seed data, so corrections need only a data migration.
✓ = allowed · R = read-only variant · Own = own records only · — = no.

| Permission | Super Admin | President | Secretariat | Finance | Portfolio | Advisory | Member | Applicant | Public |
|---|---|---|---|---|---|---|---|---|---|
| `site.content.edit` | ✓ | ✓ | ✓ | — | — | — | — | — | — |
| `members.application.review` | — | ✓ | ✓ | — | — | — | — | — | — |
| `members.status.change` | — | ✓ | ✓ | — | — | — | — | — | — |
| `members.directory.view` | ✓ | ✓ | ✓ | ✓ | ✓ | R | ✓ | — | — |
| `members.contact.view` | ✓ | ✓ | ✓ | ✓ | — | — | Own | Own | — |
| `positions.appoint` | ✓ (bootstrap, flagged) | ✓ | — | — | — | R | — | — | — |
| `terms.manage` | ✓ | ✓ | — | — | — | — | — | — | — |
| `dues.view_all` | — | ✓ | — | ✓ | — | R | — | — | — |
| `dues.record` / `dues.verify` | — | ✓ | — | ✓ | — | — | — | — | — |
| `dues.submit_proof` | — | — | — | — | — | — | ✓ | — | — |
| `expenses.record` | — | — | — | ✓ | — | — | — | — | — |
| `finance.report.view` (summary) | — | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — | — |
| `events.manage` | — | ✓ | ✓ | — | ✓ | — | — | — | — |
| `events.attendance.mark` | — | ✓ | ✓ | — | ✓ | — | — | — | — |
| `events.register` | — | — | — | — | — | — | ✓ | — | — |
| `events.view_public` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `announcements.publish` | — | ✓ | ✓ | — | ✓ | — | — | — | — |
| `audit.view` | ✓ | ✓ | — | — | — | R | — | — | — |
| `roles.edit` | ✓ | — | — | — | — | — | — | — | — |

Notes:
- A cabinet member is also a member, so the Member column applies to them too (own dues,
  registration). Combining their status baseline with their appointment roles gives this
  automatically.
- "R" maps to a separate code where the API needs it (`positions.view`, `audit.view` is already
  read-only). Advisory's `members.directory.view` = same limited fields as members.
- Finance summary visible to all members follows the SRS recommendation (⚠ Q6).

## Rules
- **Separation of duties**: a Finance holder cannot verify their own payment (enforced in spec 05;
  this spec provides `is_same_user` helpers and the 403 convention).
- **No self-approval**: enforced in spec 04.
- Data-access boundaries (Portfolio Leads see only names and institutions of registrants):
  enforced in spec 06.
- Portfolio-scoped permissions: **[Phase 2]**, out of scope.

## Acceptance criteria
- **AC-1** Given an appointment ending 2027-06-30, the holder can call a `dues.verify`
  endpoint on 2027-06-30 and gets 403 on 2027-07-01, with no manual action (freeze time).
- **AC-2** Creating a term that overlaps an existing one returns 422 (and the DB exclusion
  constraint rejects it even when the API check is bypassed).
- **AC-3** Appointing beyond `max_holders` for a position in a term returns 422.
- **AC-4** Appointing a non-active member returns 422.
- **AC-5** Ending an appointment early requires a reason; permissions are revoked from that date.
- **AC-6** A Super Admin creating any appointment after the first President appointment writes an
  audit row with `flagged = true`.
- **AC-7** A parametrized test asserts the permission matrix: every role × every permission code
  in the seed matches the table above.
- **AC-8** A test walks every URL pattern under `/api/v1` and fails if a view has no declared
  permission (SEC-05).
- **AC-9** A Finance holder without 2FA gets 403 `2fa_required` on every endpoint except `/me`,
  `/me/2fa/*` and logout.
- **AC-10** `GET /leadership/current` (public) lists active appointments grouped by position in
  sort order. `GET /leadership/history` (members) lists all terms with their holders.

## Out of scope
- Leadership public page UI (spec 08 renders it from `/leadership/current`).
- Online elections (never in MVP).

## Open questions
- ⚠ TO CONFIRM (Q2): term length, the position list, max holders, and whether one person can hold
  two posts.
- ⚠ TO CONFIRM: the permission matrix above.
- ⚠ TO CONFIRM (Q8): the Advisory Council's powers beyond read-only.
