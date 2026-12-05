from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from .models import Account, Entry, Event, Authorization, ReplayResult
from .money import money, split_amount

DAYS = range(1, 7)
DAILY_INTEREST_RATE = Decimal("0.0004")
OVERDRAFT_FEE = {"AED": Decimal("25.00"), "BHD": Decimal("25.000")}

class Ledger:
    """Append-only, in-memory ledger. Events are consumed in supplied order."""
    def __init__(self, accounts: list[Account]):
        self.accounts = {a.account_id: a for a in accounts}
        self.result = ReplayResult()
        self._entry_ids: set[str] = set()
        self._fee_days: set[tuple[str, int]] = set()
        self._event_ids: set[str] = set()

    def balance(self, account_id: str, day: int) -> Decimal:
        account = self.accounts[account_id]
        return account.opening_balance + sum(
            (e.amount for e in self.result.entries
             if e.account_id == account_id and e.value_date <= day), Decimal(0))

    def _append(self, entry: Entry) -> None:
        if entry.entry_id in self._entry_ids:
            raise ValueError(f"duplicate entry id: {entry.entry_id}")
        self._entry_ids.add(entry.entry_id)
        self.result.entries.append(entry)

    def _assess_overdraft_fees(self, through_day: int) -> None:
        # A newly received backdated posting can make multiple historical day-closes
        # negative. Assess each account/day once; fee entries themselves are append-only.
        for account_id, account in self.accounts.items():
            for day in range(1, through_day + 1):
                key = (account_id, day)
                if key not in self._fee_days and self.balance(account_id, day) < 0:
                    fee = money(OVERDRAFT_FEE[account.currency], account.currency)
                    entry = Entry(f"FEE-{account_id}-D{day}", account_id, -fee,
                                  day, "OVERDRAFT_FEE", "SYSTEM")
                    self._append(entry)
                    self.result.fees.append(entry)
                    self._fee_days.add(key)

    def _active_holds(self, account_id: str) -> Decimal:
        return sum((a.amount - a.settled_amount for a in self.result.authorizations.values()
                    if a.account_id == account_id and a.status == "APPROVED"), Decimal(0))

    def _error(self, event: Event, message: str) -> None:
        self.result.errors.append(f"{event.event_id}: {message}")

    def apply(self, event: Event) -> None:
        if event.event_id in self._event_ids:
            self._error(event, "duplicate event id; ignored")
            return
        self._event_ids.add(event.event_id)
        account = self.accounts.get(event.account_id)
        if account is None:
            self._error(event, "unknown account; ignored")
            return
        if event.kind in {"CREDIT", "DEBIT"}:
            amount = money(event.amount or Decimal(0), account.currency)
            signed = amount if event.kind == "CREDIT" else -amount
            self._append(Entry(event.event_id, event.account_id, signed,
                               event.value_date, event.kind, event.event_id))
            self._assess_overdraft_fees(event.processing_day)
        elif event.kind == "AUTHORIZATION":
            if event.auth_id in self.result.authorizations:
                self._error(event, f"duplicate authorization id {event.auth_id}; rejected")
                return
            amount = money(event.amount or Decimal(0), account.currency)
            available = self.balance(event.account_id, event.value_date) - self._active_holds(event.account_id)
            status = "APPROVED" if available - amount >= 0 else "DECLINED"
            self.result.authorizations[event.auth_id] = Authorization(
                event.auth_id, event.account_id, amount, status, event.processing_day)
        elif event.kind == "SETTLEMENT":
            auth = self.result.authorizations.get(event.auth_id)
            if auth is None or auth.account_id != event.account_id or auth.status != "APPROVED":
                self._error(event, f"settlement references no active approved authorization ({event.auth_id}); rejected, no funds moved")
                return
            amount = money(event.amount or Decimal(0), account.currency)
            remaining = auth.amount - auth.settled_amount
            if amount <= 0 or amount > remaining:
                self._error(event, f"settlement {amount} exceeds remaining hold {remaining}; rejected")
                return
            self._append(Entry(event.event_id, event.account_id, -amount,
                               event.value_date, "SETTLEMENT", event.event_id))
            auth.settled_amount += amount
            auth.status = "SETTLED" if auth.settled_amount == auth.amount else "PARTIALLY_SETTLED"
            self._assess_overdraft_fees(event.processing_day)
        elif event.kind == "REVERSAL":
            original = next((e for e in self.result.entries if e.entry_id == event.reference), None)
            if original is None or original.account_id != event.account_id or original.kind == "REVERSAL":
                self._error(event, f"cannot reverse unknown/non-reversible entry {event.reference}; ignored")
                return
            if any(e.kind == "REVERSAL" and e.source_event == event.reference for e in self.result.entries):
                self._error(event, f"entry {event.reference} already reversed; ignored")
                return
            self._append(Entry(event.event_id, event.account_id, -original.amount,
                               event.value_date, "REVERSAL", event.reference or event.event_id))
            self._assess_overdraft_fees(event.processing_day)
        elif event.kind == "INSTALLMENT_CREDIT":
            total = money(event.amount or Decimal(0), account.currency)
            for index, part in enumerate(split_amount(total, event.installments, account.currency), 1):
                self._append(Entry(f"{event.event_id}-{index}", event.account_id, part,
                                   event.value_date, "CREDIT_INSTALLMENT", event.event_id))
            self._assess_overdraft_fees(event.processing_day)
        else:
            self._error(event, f"unsupported event kind {event.kind}; ignored")

    def capitalize_interest(self) -> None:
        # Compute rounded daily accruals from each day's close before capitalization.
        accruals: dict[str, list[Decimal]] = defaultdict(list)
        for account_id, account in self.accounts.items():
            quantum = Decimal(1).scaleb(-len(str(account.opening_balance).split('.')[-1]))
            for day in DAYS:
                closing = self.balance(account_id, day)
                raw = max(closing, Decimal(0)) * DAILY_INTEREST_RATE
                accruals[account_id].append(raw.quantize(quantum, rounding=ROUND_HALF_UP))
            total = sum(accruals[account_id], Decimal(0))
            if total:
                self._append(Entry(f"INT-{account_id}-D6", account_id, total,
                                   6, "INTEREST_CAPITALIZATION", "SYSTEM"))
                self.result.interest.append(self.result.entries[-1])

    def replay(self, events: list[Event]) -> ReplayResult:
        for event in events:
            self.apply(event)
        self._assess_overdraft_fees(6)
        self.capitalize_interest()
        return self.result
