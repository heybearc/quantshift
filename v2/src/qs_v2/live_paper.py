from __future__ import annotations

import fcntl
import json
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any

from .capture_coinbase import SYMBOLS
from .clock import iso, parse_time, plus_seconds
from .engine import Engine
from .evaluate import score_book
from .live_feed import MAX_QUOTE_AGE_SECONDS, FeedError, poll_public_tickers
from .models import DecisionRequest, Quote
from .paper_keys import paper_key_status, refuse_broker_orders
from .store import FileStore

MIN_POLL_SECONDS = 8
KEEP_HOURS = 2
BTC_QTY = Decimal("0.0100")
BTC_DECISION_ID = "live-btc-buy"


def live_root(path: Path | None = None) -> Path:
    return path or Path(__file__).resolve().parents[2] / "data" / "live"


def _quote_from_row(row: dict[str, Any]) -> Quote:
    return Quote(
        symbol=row["symbol"],
        event_time=parse_time(row["event_time"]),
        receipt_time=parse_time(row["receipt_time"]),
        bid=None if row.get("bid") in (None, "") else Decimal(str(row["bid"])),
        ask=None if row.get("ask") in (None, "") else Decimal(str(row["ask"])),
        stale=bool(row.get("stale")),
    )


def _engine(book_id: str, store_path: Path) -> Engine:
    return Engine(
        book_id=book_id,
        venue="coinbase",
        per_side_bps=60,
        max_quote_age_seconds=MAX_QUOTE_AGE_SECONDS,
        store=FileStore(store_path),
    )


def _already_quoted(engine: Engine, row: dict[str, Any]) -> bool:
    stamp = parse_time(row["event_time"])
    for quote in reversed(engine.quotes):
        if quote.symbol != row["symbol"]:
            continue
        return quote.event_time == stamp and str(quote.bid) == str(row["bid"]) and str(quote.ask) == str(row["ask"])
    return False


def _trim(engine: Engine, now: datetime) -> None:
    cutoff = now - timedelta(hours=KEEP_HOURS)
    engine.quotes = [quote for quote in engine.quotes if quote.receipt_time >= cutoff]
    kept_events = []
    for event in engine.events:
        if event["kind"] in {"book_opened", "decision", "fill", "order_expired"}:
            kept_events.append(event)
            continue
        clock = event.get("clock") or event.get("receipt_time") or event.get("event_time")
        if clock and parse_time(clock) >= cutoff:
            kept_events.append(event)
    engine.events = kept_events
    engine._persist()


def _append_journal(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, default=str) + "\n")


def _finish(engine: Engine, poll: dict[str, Any], label: str, book: str, stale: bool) -> dict[str, Any]:
    snap = engine.snapshot()
    snap["score"] = score_book(snap)
    snap["venue"] = "coinbase"
    snap["mode"] = "simulation"
    snap["label"] = label
    snap["source"] = poll.get("source", "coinbase_exchange_public")
    snap["recorded"] = False
    snap["live_feed"] = True
    snap["constructed_fixture"] = False
    snap["polled_at"] = poll.get("polled_at")
    snap["symbols"] = list(SYMBOLS)
    snap["book"] = book
    snap["stale"] = stale
    snap["notes"] = poll.get("notes", [])
    return snap


def _maybe_buy_btc(engine: Engine, stamp: datetime) -> None:
    if BTC_DECISION_ID in engine.seen_keys:
        return
    if any(position.symbol == "BTC-USD" for position in engine.state.positions.values()):
        return
    if not any(quote.symbol == "BTC-USD" and quote.ask is not None and not quote.stale for quote in engine.quotes):
        return
    completed = plus_seconds(stamp, 1)
    engine.set_clock(completed)
    engine.submit(
        DecisionRequest(
            decision_id=BTC_DECISION_ID,
            symbol="BTC-USD",
            action="buy",
            quantity=BTC_QTY,
            decided_at=stamp,
            completed_at=completed,
            reason="BTC hold baseline on live Coinbase public feed",
            snapshot_id="snap-live-btc",
            model="baseline",
        )
    )


def _ingest_poll(engine: Engine, quotes: list[dict[str, Any]]) -> None:
    for row in quotes:
        if _already_quoted(engine, row):
            continue
        stamp = row["receipt_time"]
        engine.set_clock(stamp)
        engine.ingest(_quote_from_row(row))


def _load_cached(root: Path) -> dict[str, Any] | None:
    path = root / "snapshot.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _write_snapshot(root: Path, payload: dict[str, Any]) -> None:
    root.mkdir(parents=True, exist_ok=True)
    tmp = root / "snapshot.tmp"
    tmp.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
    tmp.replace(root / "snapshot.json")


def advance_live_paper(
    root: Path | None = None,
    fetch=None,
    now: datetime | None = None,
    force: bool = False,
) -> dict[str, Any]:
    refuse_broker_orders()
    key_status = paper_key_status()
    target = live_root(root)
    target.mkdir(parents=True, exist_ok=True)
    lock_path = target / "advance.lock"
    with lock_path.open("a+", encoding="utf-8") as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        cached = _load_cached(target)
        current = now or datetime.now(timezone.utc)
        if cached and not force:
            polled = cached.get("polled_at")
            if polled and (current - parse_time(polled)).total_seconds() < MIN_POLL_SECONDS:
                return cached
        cash = _engine("live-cash", target / "cash.json")
        btc = _engine("live-btc", target / "btc.json")
        try:
            poll = poll_public_tickers(fetch=fetch, now=current)
        except FeedError:
            if cached:
                stale = dict(cached)
                stale["stale"] = True
                stale["health"] = "stale"
                for run in stale.get("runs", {}).values():
                    run["stale"] = True
                return stale
            raise
        _ingest_poll(cash, poll["quotes"])
        _ingest_poll(btc, poll["quotes"])
        last_receipt = parse_time(poll["quotes"][-1]["receipt_time"])
        _maybe_buy_btc(btc, last_receipt)
        cash.set_clock(poll["polled_at"])
        btc.set_clock(poll["polled_at"])
        cash._try_fills()
        btc._try_fills()
        cash._mark()
        btc._mark()
        _trim(cash, current)
        _trim(btc, current)
        _append_journal(
            target / "journal.jsonl",
            {
                "polled_at": poll["polled_at"],
                "quotes": poll["quotes"],
                "cash": cash.snapshot()["cash"],
                "btc_cash": btc.snapshot()["cash"],
                "btc_positions": btc.snapshot()["positions"],
            },
        )
        payload = {
            "mode": "simulation",
            "live_feed": True,
            "read_only": True,
            "broker": False,
            "realCapital": False,
            "paper_credentials_present": key_status["paper_credentials_present"],
            "orders": False,
            "stale": False,
            "health": "fresh",
            "polled_at": poll["polled_at"],
            "source": poll["source"],
            "symbols": list(SYMBOLS),
            "runs": {
                "live": _finish(cash, poll, "Live Coinbase public feed · cash book", "cash", False),
                "live_btc": _finish(btc, poll, "Live Coinbase public feed · BTC hold baseline", "btc_hold", False),
            },
        }
        _write_snapshot(target, payload)
        return payload


def main() -> None:
    print(json.dumps(advance_live_paper(), default=str))


if __name__ == "__main__":
    main()
