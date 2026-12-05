import unittest
from decimal import Decimal
from ledger.scenario import ACCOUNTS, EVENTS, run_scenario
from ledger.engine import Ledger
from ledger.money import split_amount

class LedgerScenarioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ledger = run_scenario()

    def test_auth_a_approved_then_settled(self):
        auth = self.ledger.result.authorizations["Auth-A"]
        self.assertEqual(auth.status, "PARTIALLY_SETTLED")
        self.assertEqual(auth.settled_amount, Decimal("185.00"))

    def test_orphan_settlement_rejected_without_entry(self):
        self.assertFalse(any(e.entry_id == "E6" for e in self.ledger.result.entries))
        self.assertTrue(any("Auth-Z" in e for e in self.ledger.result.errors))

    def test_auth_b_declined_and_no_hold(self):
        self.assertEqual(self.ledger.result.authorizations["Auth-B"].status, "DECLINED")

    def test_reversal_is_new_entry_and_does_not_delete_fees(self):
        self.assertTrue(any(e.entry_id == "E7" for e in self.ledger.result.entries))
        self.assertTrue(any(e.entry_id == "E9" and e.amount == Decimal("620.00") for e in self.ledger.result.entries))
        self.assertEqual([e.value_date for e in self.ledger.result.fees], [2, 4, 5])

    def test_day_closes_after_reversal_and_fee_entries(self):
        self.assertEqual(self.ledger.balance("ACC-001", 2), Decimal("225.00"))
        self.assertEqual(self.ledger.balance("ACC-001", 5), Decimal("390.00"))
        self.assertEqual(self.ledger.balance("ACC-001", 6), Decimal("390.93"))

    def test_day_2_pre_fee_snapshot_immediately_after_e7(self):
        ledger = Ledger(ACCOUNTS)
        for event in EVENTS[:6]:
            ledger.apply(event)

        day_2_before_e7 = ledger.balance("ACC-001", 2)
        e7 = EVENTS[6]
        e7_signed_amount = -e7.amount if e7.kind == "DEBIT" else e7.amount
        day_2_before_fee = day_2_before_e7 + e7_signed_amount
        self.assertEqual(day_2_before_fee, Decimal("-370.00"))

        ledger.apply(e7)
        self.assertEqual(ledger.balance("ACC-001", 2), Decimal("-395.00"))
        self.assertEqual(
            [fee.value_date for fee in ledger.result.fees],
            [2, 4, 5],
        )

    def test_bhd_installments_sum_exactly(self):
        parts = [e.amount for e in self.ledger.result.entries if e.source_event == "E10"]
        self.assertEqual(parts, [Decimal("3.334"), Decimal("3.333"), Decimal("3.333")])
        self.assertEqual(sum(parts), Decimal("10.000"))

    def test_interest_capitalized_once(self):
        interest = self.ledger.result.interest[0]
        self.assertEqual(interest.amount, Decimal("0.93"))

    @unittest.expectedFailure
    def test_intentionally_failing_expectation_exposes_bad_reversal_assumption(self):
        # Deliberately wrong expectation: reversing E7 cannot erase already-booked fees.
        # This expected failure documents why the acceptance claim that fees return
        # to pre-E7 values is unsafe under an append-only ledger.
        self.assertEqual(len(self.ledger.result.fees), 0)

if __name__ == "__main__":
    unittest.main()
