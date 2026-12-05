from decimal import Decimal, ROUND_HALF_UP

CURRENCY_SCALE = {"AED": 2, "BHD": 3}

def money(value: str | Decimal, currency: str) -> Decimal:
    if currency not in CURRENCY_SCALE:
        raise ValueError(f"Unsupported currency: {currency}")
    quantum = Decimal(1).scaleb(-CURRENCY_SCALE[currency])
    return Decimal(value).quantize(quantum, rounding=ROUND_HALF_UP)

def split_amount(total: Decimal, parts: int, currency: str) -> list[Decimal]:
    """Split exactly; assign any minor-unit remainder to earliest instalments."""
    if parts <= 0:
        raise ValueError("parts must be positive")
    unit = Decimal(1).scaleb(-CURRENCY_SCALE[currency])
    base = (total / parts).quantize(unit, rounding=ROUND_HALF_UP)
    result = [base] * parts
    remainder = total - sum(result)
    # Distribute one minor unit at a time, preserving the exact total.
    sign = Decimal(1) if remainder >= 0 else Decimal(-1)
    while remainder:
        for i in range(parts):
            if not remainder:
                break
            result[i] += sign * unit
            remainder -= sign * unit
    return result
