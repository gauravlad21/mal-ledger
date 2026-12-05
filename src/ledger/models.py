from dataclasses import dataclass, field
from decimal import Decimal

@dataclass(frozen=True)
class Account:
    account_id: str
    currency: str
    opening_balance: Decimal

@dataclass(frozen=True)
class Entry:
    entry_id: str
    account_id: str
    amount: Decimal  # signed: credits positive, debits/fees negative
    value_date: int
    kind: str
    source_event: str

@dataclass
class Authorization:
    auth_id: str
    account_id: str
    amount: Decimal
    status: str
    created_day: int
    settled_amount: Decimal = Decimal("0")

@dataclass(frozen=True)
class Event:
    event_id: str
    processing_day: int
    kind: str
    account_id: str
    value_date: int
    amount: Decimal | None = None
    auth_id: str | None = None
    reference: str | None = None
    installments: int = 1

@dataclass
class ReplayResult:
    entries: list[Entry] = field(default_factory=list)
    authorizations: dict[str, Authorization] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    fees: list[Entry] = field(default_factory=list)
    interest: list[Entry] = field(default_factory=list)
