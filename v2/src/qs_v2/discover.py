from __future__ import annotations

from datetime import datetime
from decimal import ROUND_DOWN, Decimal
from typing import Any

from .clock import parse_time, plus_seconds
from .engine import Engine
from .evaluate import score_book
from .models import DecisionRequest, Quote
from .money import D
from .store import MemoryStore

SCREEN_ID = "mid-move-after-costs"
ROUND_TRIP_BPS = Decimal("120")
NOTIONAL = Decimal("500.00")
QTY_STEP = Decimal("0.0001")
MIN_QTY = Decimal("0.0001")
MODEL = "screen"


def _mid(quote: Quote) -> Decimal | None:
    if quote.bid is None or quote.ask is None:
        return None
    return (quote.bid + quote.ask) / Decimal("2")


def _spread_bps(quote: Quote) -> Decimal | None:
    mid = _mid(quote)
    if mid is None or mid <= 0 or quote.bid is None or quote.ask is None:
        return None
    return (quote.ask - quote.bid) / mid * Decimal("10000")


def _fresh(engine: Engine, symbol: str, as_of: datetime) -> list[Quote]:
    rows = []
    for quote in engine.visible_quotes(symbol, as_of):
        if quote.stale or quote.missing_book or quote.halted or not quote.session_open:
            continue
        if quote.bid is None or quote.ask is None or quote.ask < quote.bid:
            continue
        age = (as_of - quote.event_time).total_seconds()
        if age > engine.max_quote_age_seconds:
            continue
        rows.append(quote)
    return rows


def _qty_for(ask: Decimal) -> Decimal | None:
    if ask <= 0:
        return None
    qty = (NOTIONAL / ask).quantize(QTY_STEP, rounding=ROUND_DOWN)
    if qty < MIN_QTY:
        return None
    return qty


def _symbols(engine: Engine) -> list[str]:
    seen: list[str] = []
    for quote in engine.quotes:
        if quote.symbol not in seen:
            seen.append(quote.symbol)
    return seen


def screen(engine: Engine, as_of: datetime) -> dict[str, Any]:
    pending_buy = next((order for order in engine.pending if order.get("action") == "buy"), None)
    if pending_buy is not None:
        return {
            "action": "hold",
            "symbol": pending_buy["symbol"],
            "quantity": None,
            "reason": "pending buy; wait for the fill",
        }
    pending_sell = next((order for order in engine.pending if order.get("action") == "sell"), None)
    if pending_sell is not None:
        return {
            "action": "hold",
            "symbol": pending_sell["symbol"],
            "quantity": None,
            "reason": "pending sell; wait for the fill",
        }
    held = next(iter(engine.state.positions.values()), None)
    if held is not None:
        fresh = _fresh(engine, held.symbol, as_of)
        if not fresh:
            return {
                "action": "hold",
                "symbol": held.symbol,
                "quantity": None,
                "reason": "stale quote; fail closed",
            }
        last = fresh[-1]
        mid = _mid(last)
        if mid is None or last.bid is None:
            return {
                "action": "hold",
                "symbol": held.symbol,
                "quantity": None,
                "reason": "stale quote; fail closed",
            }
        if mid < held.entry:
            return {
                "action": "sell",
                "symbol": held.symbol,
                "quantity": held.qty,
                "reason": "held mid fell below entry after costs",
            }
        return {
            "action": "hold",
            "symbol": held.symbol,
            "quantity": None,
            "reason": "held name still above entry",
        }

    candidates: list[tuple[Decimal, str, Decimal, str]] = []
    saw_fresh = False
    saw_stale = False
    for symbol in _symbols(engine):
        visible = engine.visible_quotes(symbol, as_of)
        if any(quote.stale for quote in visible[-1:]):
            saw_stale = True
        fresh = _fresh(engine, symbol, as_of)
        if len(fresh) < 2:
            continue
        saw_fresh = True
        prev, last = fresh[-2], fresh[-1]
        prev_mid, last_mid = _mid(prev), _mid(last)
        spread = _spread_bps(last)
        if prev_mid is None or last_mid is None or spread is None or prev_mid <= 0 or last.ask is None:
            continue
        ret_bps = (last_mid - prev_mid) / prev_mid * Decimal("10000")
        hurdle = ROUND_TRIP_BPS + spread
        qty = _qty_for(last.ask)
        if qty is None or ret_bps <= hurdle:
            continue
        candidates.append((ret_bps, symbol, qty, f"mid move {ret_bps:.2f} bps beat {hurdle:.2f} bps hurdle"))

    if candidates:
        candidates.sort(key=lambda row: row[0], reverse=True)
        _ret, symbol, qty, reason = candidates[0]
        return {"action": "buy", "symbol": symbol, "quantity": qty, "reason": reason}
    if saw_stale and not saw_fresh:
        anchor = _symbols(engine)[0] if _symbols(engine) else "BTC-USD"
        return {"action": "hold", "symbol": anchor, "quantity": None, "reason": "stale quote; fail closed"}
    if not saw_fresh:
        anchor = _symbols(engine)[0] if _symbols(engine) else "BTC-USD"
        return {
            "action": "hold",
            "symbol": anchor,
            "quantity": None,
            "reason": "need two fresh quotes before a screen",
        }
    anchor = _symbols(engine)[0] if _symbols(engine) else "BTC-USD"
    return {
        "action": "no_opportunity",
        "symbol": anchor,
        "quantity": None,
        "reason": "no name beat round-trip fees and spread",
    }


def apply_screen(engine: Engine, stamp: datetime | str, decision_id: str) -> dict[str, Any]:
    decided = parse_time(stamp)
    completed = plus_seconds(decided, 1)
    engine.set_clock(completed)
    choice = screen(engine, decided)
    engine.submit(
        DecisionRequest(
            decision_id=decision_id,
            symbol=choice["symbol"],
            action=choice["action"],
            quantity=choice["quantity"],
            decided_at=decided,
            completed_at=completed,
            reason=choice["reason"],
            snapshot_id="snap-discover",
            model=MODEL,
        )
    )
    engine._try_fills()
    engine._mark()
    record = next(event for event in engine.events if event.get("decision_id") == decision_id and event["kind"] == "decision")
    return record


def _quote_from_row(row: dict[str, Any]) -> Quote:
    return Quote(
        symbol=row["symbol"],
        event_time=parse_time(row["event_time"]),
        receipt_time=parse_time(row["receipt_time"]),
        bid=None if row.get("bid") in (None, "") else D(row["bid"]),
        ask=None if row.get("ask") in (None, "") else D(row["ask"]),
        stale=bool(row.get("stale")),
    )


def run_discover(
    quotes: list[dict[str, Any]],
    book_id: str = "discover",
    max_quote_age_seconds: int = 60,
) -> dict[str, Any]:
    engine = Engine(
        book_id=book_id,
        venue="coinbase",
        per_side_bps=60,
        max_quote_age_seconds=max_quote_age_seconds,
        store=MemoryStore(),
        budget_calls=100000,
    )
    grouped: list[tuple[str, list[dict[str, Any]]]] = []
    for row in quotes:
        stamp = row["receipt_time"]
        if not grouped or grouped[-1][0] != stamp:
            grouped.append((stamp, [row]))
        else:
            grouped[-1][1].append(row)
    for index, (stamp, rows) in enumerate(grouped, start=1):
        engine.set_clock(stamp)
        for row in rows:
            engine.ingest(_quote_from_row(row))
        apply_screen(engine, stamp, f"{book_id}-{index}")
    if quotes:
        engine.set_clock(quotes[-1]["receipt_time"])
        engine._try_fills()
        engine._mark()
    snap = engine.snapshot()
    snap["score"] = score_book(snap)
    snap["screen"] = SCREEN_ID
    snap["paid_calls"] = False
    snap["authority_conferred"] = False
    return snap
