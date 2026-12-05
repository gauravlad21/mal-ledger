# Acceptance-criteria review and abandoned approaches

## Criteria that should be rejected

1. **“E7 causes exactly one overdraft fee to be assessed, on Day 2.” — REJECTED.** Under the documented backdated-fee scan, E7 makes the Day 2, Day 4, and Day 5 closes negative after considering existing entries and the Day 2 fee cascade. It therefore triggers three account/day fee assessments, not exactly one. The fee scan is limited to days that have occurred by the event processing day. E9 does not delete those already-booked fees.
2. **“After E9, all balances and fees return to their pre-E7 values.” — REJECTED.** E9 appends a compensating credit for E7; it does not delete E7 or any fees already assessed. Ledger balances are affected by the reversal, while fee entries remain. This is the essential append-only distinction.
3. **“The three BHD instalments in E10 must each be BHD 3.334.” — REJECTED.** Three amounts of 3.334 sum to 10.002, not 10.000. Exact allocation is 3.334 + 3.333 + 3.333 = 10.000.
4. **“If the rounded daily interest accruals do not sum to the capitalized total, the remainder is discarded.” — REJECTED.** The capitalized total is defined as the sum of rounded daily accruals. Discarding a remainder violates the explicit reconciliation requirement and loses value.

## Criteria confirmed

1. **“The Day 2 closing ledger balance, evaluated at end of Day 5 and before any fee is assessed, is AED −370.00.” — CONFIRMED for that stated snapshot.** Immediately before assessing fees triggered by E7, the Day 2 balance is AED 250.00 − 620.00 = −370.00. This is not the final Day 2 close after the full stream: E9 arrives on Day 6 with the same Day 2 value date, and the Day 2 fee remains booked. The final post-replay Day 2 balance is AED 225.00.
2. **“The Day 4 settlement of Auth-A must be accepted.” — CONFIRMED.** Auth-A was approved on Day 2: 250.00 ledger less a 200.00 hold leaves 50.00 available. A settlement of 185.00 is within its 200.00 hold, so it is accepted and 15.00 remains held.
3. **“Any settlement referencing an authorization ID not present in the ledger must be rejected and the funds must not leave the account.” — CONFIRMED.** Auth-Z has no preceding authorization. E6 is rejected, no ledger debit is posted, and an error is reported.
4. **“If Auth-B is approved, its hold reduces available balance but not ledger balance.” — CONFIRMED as a conditional rule.** Holds are tracked separately from ledger entries. In this scenario Auth-B is declined because the available balance at its decision point is negative; no hold is created.

## Approaches abandoned during the build

- **Mutating or deleting E7 on reversal:** abandoned because it violates append-only history. E9 is a separate positive ledger entry.
- **Treating the reversal as a fee refund:** abandoned because the event explicitly reverses E7, not the system-generated fee entries. A separate fee-refund event would be required.
- **Sorting events by value date before replay:** abandoned because the exercise explicitly says to replay in supplied order. Value date controls balance inclusion, not event arrival order.
- **Rounding all three BHD installments upward to 3.334:** abandoned because the sum would exceed the instructed total.
- **Using float for money:** abandoned because binary floating-point cannot guarantee exact minor-unit arithmetic.
- **Approving an authorization from ledger balance alone:** abandoned because active holds must be subtracted from available balance.
