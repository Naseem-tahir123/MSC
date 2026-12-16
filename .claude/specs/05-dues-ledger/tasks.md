# 05 Dues Ledger: Tasks

## Backend
- [ ] 1. `DuesRate`, `LedgerEntry`, `PaymentClaim`, `Expense` models, constraints, indexes, `member_balance_v` view, DB-role REVOKE. Test: `apps/finance/tests/test_constraints.py` (AC-5)
- [ ] 2. Sign rules + `balance` / `statement` services. Test: `test_statement_paid_through_and_arrears`
- [ ] 3. Dues rate service + API (FR-FIN-01). Test: `test_rate_change_does_not_alter_past` (AC-2)
- [ ] 4. Monthly obligations job + `create_initial_obligation` (replace the spec 04 stub) (FR-FIN-02). Test: `test_monthly_job_idempotent` (AC-1, AC-9)
- [ ] 5. FIFO allocation engine + credit consumption on new obligations. Test: Hypothesis `test_allocation_properties`, `test_partial_allocation` (AC-3/4)
- [ ] 6. Claim submission (validation, proof upload, idempotency key) (FR-FIN-03). Test: `test_duplicate_reference_422` (AC-7, AC-11)
- [ ] 7. Verify / reject with locking and separation of duties (FR-FIN-04). Test: `test_verify` (AC-6, AC-8)
- [ ] 8. Direct payment + reversal (FR-FIN-05/06). Test: `test_reverse_payment_reverses_allocations`
- [ ] 9. Member statement API + object-level checks (FR-FIN-07). Test: `test_member_sees_only_own` (AC-10)
- [ ] 10. Expenses + reversal (FR-FIN-08). Test: `apps/finance/tests/test_expenses.py`
- [ ] 11. Monthly report JSON/CSV/PDF, summary vs full (FR-FIN-09/10). Test: `test_monthly_report_totals`
- [ ] 12. Stale-claim escalation + nightly reconciliation (FIN-13, NFR-06). Test: `test_reconcile_detects_mismatch`
- [ ] 13. Opening-balance import command (FIN-12). Test: `test_import_opening_balances`

## Frontend
- [ ] 14. `Money` component + dues page (balance card, statement). Check: manual
- [ ] 15. Submit payment form with proof upload. Check: manual, < 2 min on phone (J2 path)
- [ ] 16. Manage → Payments queue (verify/reject/direct payment). Check: manual (J2)
- [ ] 17. Manage → Expenses. Check: manual
- [ ] 18. Reports pages (member summary; cabinet full + downloads). Check: manual

## Wrap-up
- [ ] 19. Coverage ≥ 80% on finance; full check suite green; README status → `in-review`.
