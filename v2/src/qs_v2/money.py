from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")
BPS = Decimal("10000")


def D(value) -> Decimal:
    return value if isinstance(value, Decimal) else Decimal(str(value))


def money(value) -> Decimal:
    return D(value).quantize(CENT, rounding=ROUND_HALF_UP)


def fee_for(notional, per_side_bps) -> Decimal:
    return money(D(notional) * D(per_side_bps) / BPS)
