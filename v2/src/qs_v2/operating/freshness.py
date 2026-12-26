from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from typing import Any

from qs_v2.clock import iso, parse_time


DISPLAY_MAX_AGE_SECONDS = 60
EXECUTION_MAX_AGE_SECONDS = 30
MAX_CLOCK_SKEW_SECONDS = 2


def _decimal(value: Any) -> Decimal | None:
    if value in (None, ""):
        return None
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None


def classify_quote(
    quote: dict[str, Any],
    *,
    now: datetime | None = None,
    use: str = "display",
) -> dict[str, Any]:
    current = now or datetime.now(timezone.utc)
    limit = EXECUTION_MAX_AGE_SECONDS if use == "execution" else DISPLAY_MAX_AGE_SECONDS
    event_raw = quote.get("event_time")
    receipt_raw = quote.get("receipt_time")
    bid = _decimal(quote.get("bid"))
    ask = _decimal(quote.get("ask"))
    result = {
        "symbol": quote.get("symbol"),
        "event_time": event_raw,
        "receipt_time": receipt_raw,
        "bid": None if bid is None else str(bid),
        "ask": None if ask is None else str(ask),
        "use": use,
        "limit_seconds": limit,
        "fresh": False,
        "eligible": False,
        "reason": "unknown",
        "age_seconds": None,
    }
    if not event_raw:
        result["reason"] = "missing_event_time"
        return result
    if not receipt_raw:
        result["reason"] = "missing_receipt_time"
        return result
    try:
        event_time = parse_time(str(event_raw))
        receipt_time = parse_time(str(receipt_raw))
    except (TypeError, ValueError):
        result["reason"] = "invalid_timestamp"
        return result
    if event_time > current + timedelta(seconds=MAX_CLOCK_SKEW_SECONDS):
        result["reason"] = "future_event_time"
        result["event_time"] = iso(event_time)
        return result
    if receipt_time > current + timedelta(seconds=MAX_CLOCK_SKEW_SECONDS):
        result["reason"] = "future_receipt_time"
        result["receipt_time"] = iso(receipt_time)
        return result
    if bid is None or ask is None:
        result["reason"] = "missing_book"
        return result
    if bid <= 0 or ask <= 0:
        result["reason"] = "invalid_book"
        return result
    if bid > ask:
        result["reason"] = "crossed_book"
        return result
    age = (current - event_time).total_seconds()
    result["age_seconds"] = age
    result["event_time"] = iso(event_time)
    result["receipt_time"] = iso(receipt_time)
    if age > limit:
        result["reason"] = "stale"
        return result
    result["fresh"] = True
    result["eligible"] = use != "execution" or age <= EXECUTION_MAX_AGE_SECONDS
    result["reason"] = "fresh"
    if use == "execution" and age > EXECUTION_MAX_AGE_SECONDS:
        result["eligible"] = False
        result["reason"] = "stale_for_execution"
        result["fresh"] = False
    return result


def classify_sequence(quotes: list[dict[str, Any]], *, now: datetime | None = None) -> list[dict[str, Any]]:
    classified: list[dict[str, Any]] = []
    last_event: datetime | None = None
    last_symbol: str | None = None
    for quote in quotes:
        row = classify_quote(quote, now=now, use="execution")
        symbol = str(quote.get("symbol") or "")
        if row.get("event_time") and row["reason"] not in {"missing_event_time", "invalid_timestamp", "future_event_time"}:
            event_time = parse_time(str(row["event_time"]))
            if last_symbol == symbol and last_event and event_time < last_event:
                row["fresh"] = False
                row["eligible"] = False
                row["reason"] = "out_of_order"
            else:
                last_event = event_time
                last_symbol = symbol
        classified.append(row)
    return classified
