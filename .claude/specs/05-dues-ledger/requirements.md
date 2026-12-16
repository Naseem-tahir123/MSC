# 05 Dues Ledger: Requirements

## Purpose
Dues are the core financial feature: they are **recorded, not collected**. Members pay by
bank transfer, JazzCash or Easypaisa as they do now, upload proof, and Finance verifies it. The
platform keeps an append-only ledger and shows each member their balance. Income and expenses
are reportable monthly to members and the Advisory Council (BR-04, BR-05).

## SRS references
FR-FIN-01–11, §8.2 workflow, §11.1 LEDGER_ENTRY / PAYMENT_CLAIM / EXPENSE / DUES_RATE,
§11.2 ledger rules, §11.3 constraints, §11.4 indexes, §12.2 Finance rows, §12.3 claim/verify
examples, §13.3 Member home dues card / Submit payment / Finance queue, §14.2 visibility,
§15.3 acceptance criteria, NFR-06, §16.2 opening balances.

## User stories
- As Hasan, the Finance Secretary, I want a queue of pending claims with proof thumbnails, so I
  stop scrolling WhatsApp to find screenshots.
- As a member, I want to see "Paid through Dec 2026" or "Rs 300 due · 3 months" and submit a
  payment in under 2 minutes.
- As the Advisory Council, I want a monthly report of dues and expenses.

## Functional requirements
| ID | Priority | Requirement |
|----|----------|-------------|
| FR-FIN-01 | Must | Finance shall configure the dues rate with an effective-from month (today Rs 100). A rate change never alters past obligations. |
| FR-FIN-02 | Must | On the 1st of each month (Asia/Karachi), the system shall create one obligation per active member for that month at the current rate. The job is idempotent. |
| FR-FIN-03 | Must | A member shall submit a payment claim: amount, method (Bank transfer, JazzCash, Easypaisa, Cash to Finance Secretary), transaction reference, date and proof image (required except for cash). |
| FR-FIN-04 | Must | Finance shall verify or reject a claim (reason required). Verified payments allocate automatically to the oldest unpaid months first. Any remainder is held as advance credit. |
| FR-FIN-05 | Must | Finance shall record a payment directly (e.g. cash) on behalf of a member; it is marked recorded_by Finance and needs no proof. |
| FR-FIN-06 | Must | Ledger entries are append-only. Corrections are made by a reversing entry with a reason. No ledger row can be edited or deleted through the UI or API. |
| FR-FIN-07 | Must | A member shall see their own obligations, payments, balance and months in arrears. |
| FR-FIN-08 | Should | Finance shall record expenses: date, amount, category (Event, Printing, Transport, Venue, Refreshments, Other), linked event (optional), description, receipt image. |
| FR-FIN-09 | Must | Monthly report: dues expected, dues received, arrears by member, expenses by category, opening and closing balance. Export as CSV and printable PDF. |
| FR-FIN-10 | Must | Members see a summary report (totals by month and category, no per-member arrears). Finance, President and Advisory see the full report. |
| FR-FIN-11 | Phase 2 | Waivers. **Out of scope**; the `waiver` entry type is reserved in the schema. |
| FIN-12 | Must | Go-live: one `opening_balance` entry per member (arrears or credit), imported from CSV and signed off by Finance. |
| FIN-13 | Must | Pending claims older than 7 days escalate to the President (notification). |
| NFR-06 | Must | Nightly reconciliation: each member's ledger balance equals the sum of entries; a mismatch alerts. |

## Validation (§8.2, §12.3)
`amount_paisa` integer 100–5,000,000 (≤ Rs 50,000); method ∈ {bank, jazzcash, easypaisa, cash};
reference 4–64 chars, required unless cash, unique per method among non-rejected claims;
`paid_on` not in the future and not older than 180 days; proof JPEG/PNG/PDF ≤ 2 MB, required
unless cash, content type sniffed server-side. `Idempotency-Key` supported on claim POST.

## Acceptance criteria
- **AC-1** Given 120 active, 5 suspended and 10 alumni members, when the job runs on the 1st,
  exactly 120 obligations at the current rate are created. Running the job again creates 0 more.
- **AC-2** A rate change effective next month does not alter any existing obligation.
- **AC-3** Given arrears for Oct, Nov, Dec and a verified claim of Rs 250, Oct and Nov are fully
  paid, Dec shows Rs 50 due, and the balance is Rs 50.
- **AC-4** Given a verified claim of Rs 500 with Rs 300 arrears, the balance becomes −Rs 200
  (credit) and the next two obligations are covered automatically.
- **AC-5** No API endpoint or admin screen allows updating or deleting a ledger entry. A direct
  UPDATE by the application DB role fails.
- **AC-6** A Finance Secretary verifying their own claim gets 403.
- **AC-7** Submitting a reference already used by a pending or verified claim with the same
  method returns 422.
- **AC-8** Verifying an already-decided claim returns 409.
- **AC-9** A member approved in month M has exactly one obligation for M (via the spec 04 hook).
- **AC-10** A member can only see their own claims, statement and proof images (SEC-06).
- **AC-11** Repeating a claim POST with the same `Idempotency-Key` returns the original response
  and creates nothing new.

## Permissions
| Action | Permission |
|--------|-----------|
| Own statement, submit claim | `dues.submit_proof` (own) |
| Verification queue, verify/reject, direct payment, reverse | `dues.verify` / `dues.record` |
| Any member's statement | `dues.view_all` |
| Expenses | `expenses.record` |
| Summary / full report | `finance.report.view` / `dues.view_all` |
| Dues rate | `dues.record` ⚠ (SRS says "Finance shall configure") |

## Out of scope
- Online payment collection (excluded until MSC sets a policy).
- Waivers (FR-FIN-11), event fees (FR-EVT-07): Phase 2.
- Dues reminder emails (FR-ANN-07): spec 07.

## Open questions
- ⚠ Q3: which MSC accounts to display on the Submit payment screen (system setting).
- ⚠ Q4: arrears policy (no lapse logic built).
- ⚠ Q6: summary visibility to all members (default yes).
