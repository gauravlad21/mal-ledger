# Work log

All timestamps below are UTC. These entries record work completed in this session on 2026-12-05.

- 2026-12-05T08:57:00Z — Initialized the local Git repository; selected Python 3.10+ and `Decimal` for exact currency arithmetic.
- 2026-12-05T08:57:00Z — Implemented append-only ledger entries, event replay, authorization holds, settlement validation, reversal handling, installment allocation, and day-scoped overdraft fee assessment.
- 2026-12-05T08:57:00Z — Added six-day scenario runner, daily report, rounded daily interest and Day 6 capitalization.
- 2026-12-05T08:57:00Z — Added automated tests, including one deliberately expected-failing assertion annotated with the invariant it exposes.
- 2026-12-05T08:57:00Z — Documented constants, policy ambiguities, rejected acceptance criteria, and abandoned implementation approaches.
- 2026-12-05T08:57:00Z — Ran the test suite and scenario script; all ordinary tests passed and the single intentional expected failure was reported as expected.
- 2026-12-05T09:11:45Z — Corrected the review of the Day 2 pre-fee snapshot: −370.00 is valid immediately after E7, while the final post-replay close is 225.00. Added a regression test for both snapshots and the three fee dates.
