from decimal import Decimal

from qs_v2.clock import parse_time
from qs_v2.models import Quote


def quote(symbol: str, when: str, bid: str | None, ask: str | None, **kwargs) -> Quote:
    stamp = parse_time(when if "T" in when else f"2026-12-21T{when}")
    return Quote(
        symbol=symbol,
        event_time=stamp,
        receipt_time=stamp,
        bid=None if bid is None else Decimal(bid),
        ask=None if ask is None else Decimal(ask),
        **kwargs,
    )
