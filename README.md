# In-memory account ledger core

A small Python implementation of an append-only, in-memory ledger. It has no web layer, database, persistence, or UI. The scenario replays the supplied ten events in their supplied order and reports each day's closing balances, fee assessments, authorization states, and errors.

## Run

Requires Python 3.10+.

```bash
python -m venv .venv
. .venv/bin/activate          # Windows: .venv\\Scripts\\activate
pip install -e .
python -m ledger.report
python -m unittest discover -s tests -v
```

Alternatively, without installing the package:

```bash
PYTHONPATH=src python -m ledger.report
PYTHONPATH=src python -m unittest discover -s tests -v
```

The test suite has one deliberately `expectedFailure` test. It is a failing assertion against the design, annotated inline: it demonstrates that a reversal entry cannot erase fee entries already booked in an append-only ledger. The suite exits successfully while making this known counterexample visible.

## Reading the output

- **Closing balance** is the account opening balance plus all ledger entries with `value_date <= day`; it includes fee entries and, on Day 6, the interest capitalization entry only after capitalization has been performed. Day 6 closing balance includes the single Day 6 interest capitalization credit; the interest section shows that credit separately.
- **Fee assessments** list fee entries booked for that value date.
- **Authorization states** are the final state after replay, shown on every day for convenient inspection. Holds do not create ledger entries.
- **Errors** identify rejected events; E6 is rejected because Auth-Z does not exist.
- The displayed daily closes are after the full replay. In particular, Day 2 is AED 225.00 after E9 and the Day 2 fee. Immediately after E7, before the fee it triggers is booked, the Day 2 snapshot is AED -370.00; E9 arrives later, on Day 6.

Amounts use `Decimal`, not binary floating point. All event processing follows the exact supplied stream order, even when processing day and value date differ.
