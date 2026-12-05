# Numbers and constants

| Constant | Value | Why this value; why not half? |
|---|---:|---|
| Replay window | Days 1–6 | Fixed by the exercise; shortening it omits E9 and interest capitalization. |
| AED precision | 2 decimal places | AED is specified at two minor-unit decimals; half precision is not a valid currency amount. |
| BHD precision | 3 decimal places | BHD is specified at three decimals; two-decimal rounding loses valid fils precision. |
| Overdraft fee | AED 25.00; BHD 25.000 | The exercise gives AED 25.00 and no separate BHD fee. The implementation uses the numeric 25 in the account currency as an explicit assumption, not half (12.5), which would invent a different fee. |
| Daily interest | 0.04% = 0.0004 | Explicitly specified; halving it would violate the requirement. |
| Authorization holds | Auth-A 200.00; Auth-B 90.00 | Supplied event amounts; holds are not halved or posted as ledger movements. |
| Settlement | Auth-A 185.00; Auth-Z 180.00 | Supplied event amounts. |
| Reversal | E7, value date Day 2 | Supplied event; reversal amount is exactly the inverse of E7's signed amount. |
| BHD credit | 10.000 in 3 installments | Supplied event. Rounded split is 3.334, 3.333, 3.333 so the sum remains exactly 10.000. |
| Rounding | ROUND_HALF_UP | Explicit deterministic financial rounding policy. |
| Interest capitalization | One credit on Day 6 | Required by the exercise; daily rounded accruals are summed, not discarded. |

The scenario's event values are fixtures, not hidden policy constants. Fee currency equivalence, interest day-count convention, and whether fee assessment is triggered retroactively are assumptions documented in `AMBIGUITIES.md`.
