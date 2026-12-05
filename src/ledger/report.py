from decimal import Decimal
from .scenario import run_scenario

def fmt(value: Decimal, currency: str) -> str:
    places = 2 if currency == "AED" else 3
    return f"{value:,.{places}f}"

def main() -> None:
    ledger = run_scenario()
    print("IN-MEMORY ACCOUNT LEDGER — SIX-DAY REPLAY")
    for day in range(1, 7):
        print(f"\nDAY {day}")
        for account_id, account in ledger.accounts.items():
            print(f"  {account_id} ({account.currency}) closing: {fmt(ledger.balance(account_id, day), account.currency)}")
        fees = [e for e in ledger.result.fees if e.value_date == day]
        print("  Fee assessments:")
        if fees:
            for e in fees:
                ccy = ledger.accounts[e.account_id].currency
                print(f"    {e.account_id}: {fmt(-e.amount, ccy)} {ccy}")
        else:
            print("    none")
        print("  Authorization states:")
        if ledger.result.authorizations:
            for auth in ledger.result.authorizations.values():
                print(f"    {auth.auth_id}: {auth.status} (held {auth.amount}, settled {auth.settled_amount})")
        else:
            print("    none")
        day_errors = [e for e in ledger.result.errors]
        print("  Errors:")
        if day == 4:
            for error in day_errors:
                print(f"    {error}")
        if day != 4 or not day_errors:
            print("    none")
    print("\nINTEREST CAPITALIZATION")
    for entry in ledger.result.interest:
        ccy = ledger.accounts[entry.account_id].currency
        print(f"  {entry.account_id}: +{fmt(entry.amount, ccy)} {ccy} on Day 6")
    print("\nERRORS")
    if ledger.result.errors:
        for error in ledger.result.errors:
            print(f"  {error}")
    else:
        print("  none")

if __name__ == "__main__":
    main()
