# 04 Membership: Requirements

## Purpose
One authoritative register of members (BR-01–03). Students from Mashabrum Tehsil apply online,
the cabinet approves or rejects each application with a recorded reason, and every member has a
status and a history. It also covers the member directory, CSV export, privacy rules, account
deletion and the import of existing members at go-live.

## SRS references
FR-MEM-01, FR-MEM-03–10, §8.1 workflow, §11.1 MEMBER_PROFILE / MEMBERSHIP_APPLICATION /
VILLAGE / MEMBERSHIP_STATUS_HISTORY, §11.4 indexes, §12.2 Members rows, §12.3 approve example,
§13.3 Application review screen, §13.4 forms, §14.2 privacy, §16.2 data migration, §15.3.

## User stories
- As Zainab (18, FSc student in Khaplu, slow internet), I want to apply from my phone in
  under 5 minutes.
- As the General Secretary, I want a review queue where I approve, reject with a reason or ask
  for more information.
- As a member, I want to edit my profile and choose whether I appear in the directory.
- As the Secretariat, I want to suspend members, mark them alumni or left with a reason, and
  export the member list.

## Functional requirements
| ID | Priority | Requirement |
|----|----------|-------------|
| FR-MEM-01 | Must | A visitor shall register with full name, email, mobile number (Pakistani format, +92), password, village (from a configurable list of Mashabrum Tehsil villages plus "Other"), current institution, level of study (Matric, FSc/A-level, BS, MS/MPhil, PhD, Other) and city of residence. |
| FR-MEM-03 | Must | Submitting creates a membership application in status `submitted`. Optional attachment: student ID card image (JPEG/PNG/PDF, max 2 MB). |
| FR-MEM-04 | Must | Reviewers shall approve, reject (reason required, sent to applicant) or request more information (message required). Every decision records reviewer and timestamp. |
| FR-MEM-05 | Must | On approval, the user becomes `active`, receives a member number (format `MSC-YYYY-NNNN`, sequential per year) and dues obligations start from the first day of the approval month. |
| FR-MEM-06 | Must | Members shall edit their own profile except name, member number and status. A name change requires a Secretariat edit. |
| FR-MEM-07 | Must | The member directory shall show name, photo (if provided), village, institution and level only, to logged-in active members. Members may hide themselves from the directory. |
| FR-MEM-08 | Must | Secretariat shall change status to `suspended`, `alumni` or `left`, with a reason; dues obligations stop from the next month for alumni and left. |
| FR-MEM-09 | Must | The system shall keep membership history (every status change with date, actor, reason). |
| FR-MEM-10 | Should | Secretariat shall export the member list (CSV) with the fields they are allowed to see. |
| MEM-11 | Must | Registration requires agreeing to a privacy notice (version recorded). |
| MEM-12 | Must | Account deletion request: deactivate immediately; anonymize personal fields after 30 days ("Former member #MSC-2027-0042"); ledger/audit kept. |
| MEM-13 | Must | Go-live import: a CSV of existing members (management command) creates active members with member numbers and sends invite emails to set a password. |
| MEM-14 | Must | An application idle 30 days in `info_requested` is auto-closed with a notice. Secretariat gets a daily digest of pending applications. |
| MEM-15 | Must | The student ID card image is deleted 90 days after the application decision. |

## Validation (§8.1)
Name 3–100 chars; mobile `+923XXXXXXXXX` (unique); email unique; village from the list or
"Other" + text; password per spec 01. Only an email-verified user can submit.

## Acceptance criteria
- **AC-1** Given a submitted application, when a Secretariat user approves it, then the user
  status is `active`, a unique `MSC-YYYY-NNNN` is assigned, one obligation for the current month
  exists (once spec 05 lands), and an audit entry records the reviewer.
- **AC-2** Given the reviewer is the applicant, approval returns 403 and nothing changes.
- **AC-3** Given an already-approved application, a second approval returns 409.
- **AC-4** Rejecting without a reason, or requesting info without a message, returns 422. The
  applicant receives an email for received / decision / info-requested.
- **AC-5** Member numbers are sequential per year with no duplicates under concurrent approvals.
- **AC-6** The directory API returns only name, photo URL, village, institution and level, for
  active members with `directory_visible = true`; email/phone appear only with
  `members.contact.view`.
- **AC-7** A status change to `alumni`/`left` writes history and stops obligations from the next
  month. Arrears stay visible and payable.
- **AC-8** A member PATCHing `full_name`, `member_no` or `status` on `/me/profile` gets 422 for
  those fields.
- **AC-9** The CSV export contains only fields the exporter may see.

## Permissions
| Action | Permission |
|--------|-----------|
| Register / submit own application | Public / Applicant (own) |
| Review queue, decide | `members.application.review` |
| Change status, edit names | `members.status.change` |
| Directory | `members.directory.view` |
| Contact fields, export with contacts | `members.contact.view` |

## Privacy (§14.2)
| Data | Visible to |
|------|-----------|
| Name, village, institution, photo | Members (unless hidden); public only for leadership holders |
| Email, phone | Self, Secretariat, Finance, President |
| ID card image | Self, reviewers, until deleted at 90 days |

No CNIC, date of birth, home address, gender or family details are collected.

## Out of scope
- Dues obligations themselves (spec 05 hooks into approval).
- Alumni features (Phase 3).

## Open questions
- ⚠ TO CONFIRM (Q5): what proof of Mashabrum origin is acceptable.
- ⚠ TO CONFIRM: the village list (seed with known villages incl. Machulo; editable via spec 09 settings).
- ⚠ TO CONFIRM (Q4): whether membership lapses after N unpaid months (not built).
- ⚠ TO CONFIRM: WhatsApp group link in the welcome email (stored as a system setting).
