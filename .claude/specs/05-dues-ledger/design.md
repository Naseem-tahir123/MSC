# 05 Dues Ledger: Design

## Data model (`apps.finance`)
### DuesRate
`id`, `amount_paisa` (> 0), `effective_from` (date, first of month, unique), `created_by`.
Rate for month M = latest `effective_from ≤ M`.

### LedgerEntry: append-only, never soft-deleted
| Field | Type | Constraints |
|-------|------|-------------|
| id | uuid | PK |
| member | FK User | PROTECT |
| entry_type | varchar | CHECK in (`obligation`,`payment`,`allocation`,`waiver`,`reversal`,`event_fee`,`opening_balance`) |
| amount_paisa | int | CHECK > 0 (type carries the sign), except `opening_balance`, which stores a signed value via a `direction` field ⚠ (see below) |
| period_month | date | first of month; set for obligation/allocation |
| related_entry | FK self | reversal → reversed entry; allocation → obligation |
| claim | FK PaymentClaim | null |
| event_id | uuid | null (Phase 2 fees) |
| note | text | required for reversal |
| created_by | FK User | null for jobs |
| created_at | timestamptz | |
`opening_balance` is stored with `amount_paisa > 0` plus `direction` ∈ {`debit`,`credit`}, so the
CHECK stays uniform.

Constraints/indexes:
- `UNIQUE (member_id, period_month) WHERE entry_type = 'obligation'` (job idempotency)
- `UNIQUE (related_entry_id) WHERE entry_type = 'reversal'` (an entry is reversed at most once)
- indexes `(member_id, period_month)`, `(created_at)`
- DB-role REVOKE UPDATE/DELETE (reuse the spec 02 migration helper)

**Signs** (in one SQL view `member_balance_v` and mirrored in Python):
obligation +, event_fee +, opening_balance(debit) +, payment −, waiver −,
opening_balance(credit) −, reversal = −sign(related), allocation 0 (excluded).
Balance = Σ signed amounts (> 0 means arrears, < 0 means credit).

**Allocation**: after a payment, allocate FIFO to obligations with an outstanding amount
(obligation − Σ allocations − reversed). Each allocation row records the part of the payment
applied to one month. Leftover = credit. When a new obligation is created and the member has
unallocated payment credit, allocate immediately (AC-4). Reversing a payment also reverses its
allocations.

### PaymentClaim (AuditedModel)
| Field | Type | Constraints |
|-------|------|-------------|
| id | uuid | PK |
| member | FK User | |
| amount_paisa | int | CHECK 10000 ≤ x ≤ 5,000,000 |
| method | varchar | CHECK in (bank, jazzcash, easypaisa, cash) |
| reference | varchar(64) | |
| paid_on | date | |
| proof_key | varchar | null only for cash |
| status | varchar | CHECK in (pending, verified, rejected) |
| verified_by | FK User | null |
| reject_reason | text | |
| idempotency_key | varchar(64) | unique per member, null |
Constraints: `UNIQUE (method, reference) WHERE status <> 'rejected'`; partial index
`(status, created_at) WHERE status = 'pending'`.

### Expense (AuditedModel, no delete: corrections via `reverses`)
`spent_on`, `amount_paisa > 0`, `category` CHECK (event, printing, transport, venue,
refreshments, other), `event_id` (nullable, uuid; events.services lookup), `description`,
`receipt_key`, `recorded_by`, `reverses` FK self (unique).

## Services (`apps.finance.services`)
| Function | Notes |
|----------|-------|
| `rate_for(month)`, `set_rate(actor, amount, effective_from)` | Future months only |
| `create_initial_obligation(user, month)` | Called from `members.approve` (replaces the stub) |
| `run_monthly_obligations(month)` | `INSERT … ON CONFLICT DO NOTHING` over `members.active_member_ids(month)`; returns the count created |
| `submit_claim(member, data, proof, idempotency_key)` | Validation (§12.3) |
| `verify_claim(actor, claim)` | `SELECT … FOR UPDATE`; pending else 409; actor ≠ member else 403; payment entry + allocations + audit + email; returns allocated months, credit, balance |
| `reject_claim(actor, claim, reason)` | Never touches the ledger |
| `record_direct_payment(actor, member, amount, method, paid_on, note)` | FR-FIN-05 |
| `reverse_entry(actor, entry, reason)` | FR-FIN-06 |
| `statement(member)` | Per-month rows: due, paid, outstanding; balance; months in arrears; "paid through" month |
| `balance(member)`, `members_in_arrears(min_months)` | For dashboard/reminders |
| `record_expense`, `reverse_expense` | |
| `monthly_report(month, full: bool)` | Expected, received, arrears by member (full only), expenses by category, opening/closing cash position |
| `reconcile()` | NFR-06: compare the view with a Python recomputation; alert via Sentry |
| `import_opening_balances(csv_path, actor)` | FIN-12 |

## API (`/api/v1`)
| Method | Path | Permission |
|--------|------|------------|
| GET | `/me/dues` | own (`dues.submit_proof`) |
| GET, POST | `/payment-claims` (own list / submit, multipart) | `dues.submit_proof` |
| GET | `/payment-claims?status=pending` | `dues.verify` |
| POST | `/payment-claims/{id}/verify`, `/reject` | `dues.verify` |
| POST | `/ledger/payments` | `dues.record` |
| POST | `/ledger/{id}/reverse` | `dues.record` |
| GET | `/members/{id}/dues` | `dues.view_all` |
| GET, POST | `/dues-rates` | `dues.record` |
| GET, POST | `/expenses`; POST `/expenses/{id}/reverse` | `expenses.record` |
| GET | `/reports/monthly?month=YYYY-MM&format=json\|csv\|pdf` | `finance.report.view` (summary) / `dues.view_all` (full) |
| GET | `/payment-accounts` | member (MSC account details from system settings) |

PDF: server-rendered HTML → PDF via WeasyPrint (⚠ check the Docker image size; alternative:
a print stylesheet on a frontend page).

## Background jobs
| Task | Schedule | Notes |
|------|----------|-------|
| `finance.monthly_obligations` | 1st 00:05 PKT | Idempotent; heartbeat ping |
| `finance.escalate_stale_claims` | daily | > 7 days pending → notify the President |
| `finance.reconcile` | nightly | NFR-06 |

## Frontend
| Route | Screen |
|-------|--------|
| `(member)/dues` | Balance card, statement by month, claims with status badges |
| `(member)/dues/pay` | Amount prefilled with arrears, method, reference, date, proof upload (compressed), MSC account details per method |
| `(cabinet)/manage/payments` | Queue: proof thumbnail, member, months covered; Verify ("Verify Rs 300 from Ali Khan for Nov–Jan?") / Reject with reason; direct payment form |
| `(cabinet)/manage/expenses` | List, add, reverse |
| `(cabinet)/manage/reports` | Month picker, summary/full, CSV/PDF download |
| `(member)/reports` | Summary report for members |
| `src/components/ui/Money.tsx` | paisa → "Rs 1,200" |

## Testing strategy
- Property-based tests (Hypothesis): for any sequence of obligations, payments and reversals,
  balance = Σ entries, and no payment is allocated more than its amount.
- AC-1–11 as named tests. DB-role immutability test (reuses the spec 02 fixture).
- ≥ 80% coverage on `apps.finance`.
