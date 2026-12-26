from __future__ import annotations

import fcntl
import json
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any

from .capture_coinbase import SYMBOLS
from .clock import iso, parse_time, plus_seconds
from .discover import SCREEN_ID, apply_screen
from .engine import Engine
from .evaluate import score_book
from .live_feed import MAX_QUOTE_AGE_SECONDS, TICKER_WORKERS, FeedError, poll_public_tickers
from .models import DecisionRequest, Quote
from .paper_keys import paper_key_status, refuse_broker_orders
from .store import FileStore
from .universe import LIVE_CAP, UNIVERSE_ID, UniverseError, load_or_rank_universe

MIN_POLL_SECONDS = 8
KEEP_HOURS = 2
KEEP_QUOTES_PER_SYMBOL = 8
KEEP_REJECTS = 20
KEEP_DAYS = 90
WINDOW_DAYS = 90
WINDOW_CLOSES = 100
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


def _engine(book_id: str, store_path: Path, budget_calls: int = 100) -> Engine:
    return Engine(
        book_id=book_id,
        venue="coinbase",
        per_side_bps=60,
        max_quote_age_seconds=MAX_QUOTE_AGE_SECONDS,
        store=FileStore(store_path),
        budget_calls=budget_calls,
    )


def _already_quoted(engine: Engine, row: dict[str, Any]) -> bool:
    if not row.get("event_time"):
        return True
    stamp = parse_time(row["event_time"])
    for quote in reversed(engine.quotes):
        if quote.symbol != row["symbol"]:
            continue
        return quote.event_time == stamp and str(quote.bid) == str(row["bid"]) and str(quote.ask) == str(row["ask"])
    return False


def _trim(engine: Engine, now: datetime) -> None:
    cutoff = now - timedelta(hours=KEEP_HOURS)
    kept_quotes: list[Quote] = []
    seen: dict[str, int] = {}
    for quote in reversed(engine.quotes):
        if quote.receipt_time < cutoff:
            continue
        count = seen.get(quote.symbol, 0)
        if count >= KEEP_QUOTES_PER_SYMBOL:
            continue
        seen[quote.symbol] = count + 1
        kept_quotes.append(quote)
    engine.quotes = list(reversed(kept_quotes))
    kept_stamps = {(quote.symbol, iso(quote.receipt_time), iso(quote.event_time)) for quote in engine.quotes}
    filled_decision_ids = {
        event.get("decision_id")
        for event in engine.events
        if event["kind"] == "fill" and event.get("decision_id")
    }
    kept_events = []
    for event in engine.events:
        if event["kind"] in {"book_opened", "fill"}:
            kept_events.append(event)
            continue
        clock = (
            event.get("clock")
            or event.get("receipt_time")
            or event.get("event_time")
            or event.get("completed_at")
            or event.get("decided_at")
        )
        if event["kind"] == "observation":
            stamp = (
                event.get("symbol"),
                event.get("receipt_time"),
                event.get("event_time"),
            )
            if stamp in kept_stamps:
                kept_events.append(event)
            continue
        if event["kind"] in {"decision", "order_expired"}:
            if event.get("decision_id") in filled_decision_ids:
                kept_events.append(event)
                continue
            if clock and parse_time(clock) >= cutoff:
                kept_events.append(event)
            continue
        if clock and parse_time(clock) >= cutoff:
            kept_events.append(event)
    engine.events = _cap_rejects(kept_events)
    engine.pending = [
        order
        for order in engine.pending
        if not (
            order.get("action") == "sell"
            and (
                engine.state.positions.get(order["symbol"]) is None
                or engine.state.positions[order["symbol"]].qty <= 0
            )
        )
    ]
    engine._persist()


def _cap_rejects(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    reject_indexes = [index for index, event in enumerate(events) if event.get("kind") == "order_rejected"]
    if len(reject_indexes) <= KEEP_REJECTS:
        return events
    drop = set(reject_indexes[:-KEEP_REJECTS])
    return [event for index, event in enumerate(events) if index not in drop]


def _append_journal(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, default=str) + "\n")


def _keep_quotes(root: Path, quotes: list[dict[str, Any]], now: datetime) -> None:
    path = root / "quotes.jsonl"
    rows: list[dict[str, Any]] = []
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(json.loads(line))
    cutoff = now - timedelta(days=KEEP_DAYS)
    if rows and parse_time(rows[0]["receipt_time"]) < cutoff:
        kept = [row for row in rows if parse_time(row["receipt_time"]) >= cutoff]
        kept.extend(quotes)
        path.write_text("".join(json.dumps(row, default=str) + "\n" for row in kept), encoding="utf-8")
        return
    with path.open("a", encoding="utf-8") as handle:
        for row in quotes:
            handle.write(json.dumps(row, default=str) + "\n")


def _window(root: Path, discover: Engine, now: datetime) -> dict[str, Any]:
    path = root / "window.json"
    if path.exists():
        payload = json.loads(path.read_text(encoding="utf-8"))
    else:
        payload = {"started_at": iso(now), "universe": UNIVERSE_ID}
    if payload.get("universe") not in (None, UNIVERSE_ID):
        history = root / "window-history.jsonl"
        with history.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload, default=str) + "\n")
        payload = {"started_at": iso(now), "universe": UNIVERSE_ID}
    elif not payload.get("universe"):
        history = root / "window-history.jsonl"
        with history.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload, default=str) + "\n")
        payload = {"started_at": iso(now), "universe": UNIVERSE_ID}
    started = parse_time(payload["started_at"])
    elapsed = max((now - started).total_seconds() / 86400, 0)
    closes = int(score_book(discover.snapshot())["closes"])
    payload.update(
        {
            "started_at": payload["started_at"],
            "universe": UNIVERSE_ID,
            "days_elapsed": round(elapsed, 4),
            "days_required": WINDOW_DAYS,
            "closes": closes,
            "closes_required": WINDOW_CLOSES,
            "complete": elapsed >= WINDOW_DAYS and closes >= WINDOW_CLOSES,
            "ranking_cannot_promote": True,
            "authority_conferred": False,
        }
    )
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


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
    snap["symbols"] = list(poll.get("symbols") or SYMBOLS)
    snap["book"] = book
    snap["stale"] = stale
    snap["notes"] = poll.get("notes", [])
    snap["paid_calls"] = False
    snap["authority_conferred"] = False
    if book == "discover":
        snap["screen"] = SCREEN_ID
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
        if not row.get("event_time") or row.get("freshness") in {"missing_event_time", "future_event_time", "crossed_book"}:
            continue
        if _already_quoted(engine, row):
            continue
        stamp = row["receipt_time"]
        engine.set_clock(stamp)
        engine.ingest(_quote_from_row(row))


def _corrupt_discover(engine: Engine) -> bool:
    return any(position.qty > 0 and position.entry <= 0 for position in engine.state.positions.values())


def _archive_discover(root: Path, now: datetime) -> None:
    stamp = iso(now).replace(":", "")
    source = root / "discover.json"
    if source.exists():
        source.replace(root / f"discover-corrupt-{stamp}.json")
    window = root / "window.json"
    if window.exists():
        payload = json.loads(window.read_text(encoding="utf-8"))
        history = root / "window-history.jsonl"
        with history.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload, default=str) + "\n")
        window.unlink()


def _load_cached(root: Path) -> dict[str, Any] | None:
    path = root / "snapshot.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def read_live_snapshot(root: Path | None = None) -> dict[str, Any] | None:
    """Read the last worker snapshot. Never polls or advances books."""
    refuse_broker_orders()
    cached = _load_cached(live_root(root))
    if not cached:
        return None
    payload = dict(cached)
    runs = payload.get("runs")
    if isinstance(runs, dict):
        trimmed_runs = {}
        for name, run in runs.items():
            if not isinstance(run, dict):
                trimmed_runs[name] = run
                continue
            copied = dict(run)
            events = copied.get("events")
            if isinstance(events, list):
                copied["events"] = _cap_rejects(events)
            trimmed_runs[name] = copied
        payload["runs"] = trimmed_runs
    payload["read_only"] = True
    payload["advanced"] = False
    payload["broker"] = False
    payload["realCapital"] = False
    payload["orders"] = False
    return payload


def _write_snapshot(root: Path, payload: dict[str, Any]) -> None:
    root.mkdir(parents=True, exist_ok=True)
    tmp = root / "snapshot.tmp"
    tmp.write_text(json.dumps(payload, default=str), encoding="utf-8")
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
        try:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            cached = _load_cached(target)
            if cached and not force:
                return cached
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        cached = _load_cached(target)
        current = now or datetime.now(timezone.utc)
        if cached and not force:
            polled = cached.get("polled_at")
            has_discover = bool(cached.get("runs", {}).get("live_discover"))
            if (
                has_discover
                and polled
                and (current - parse_time(polled)).total_seconds() < MIN_POLL_SECONDS
            ):
                return cached
        cash = _engine("live-cash", target / "cash.json")
        btc = _engine("live-btc", target / "btc.json")
        discover = _engine("live-discover", target / "discover.json", budget_calls=100000)
        if _corrupt_discover(discover):
            _archive_discover(target, current)
            discover = _engine("live-discover", target / "discover.json", budget_calls=100000)
        try:
            universe = load_or_rank_universe(target, fetch=fetch, now=current, cap=LIVE_CAP)
            poll = poll_public_tickers(
                symbols=tuple(universe["symbols"]),
                fetch=fetch,
                now=current,
                skip_missing=True,
                workers=TICKER_WORKERS,
            )
        except (FeedError, UniverseError):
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
        _ingest_poll(discover, poll["quotes"])
        last_receipt = parse_time(poll["quotes"][-1]["receipt_time"])
        discover.set_clock(poll["polled_at"])
        discover._try_fills()
        _maybe_buy_btc(btc, last_receipt)
        apply_screen(discover, last_receipt, f"live-discover-{iso(last_receipt)}")
        cash.set_clock(poll["polled_at"])
        btc.set_clock(poll["polled_at"])
        discover.set_clock(poll["polled_at"])
        cash._try_fills()
        btc._try_fills()
        discover._try_fills()
        cash._mark()
        btc._mark()
        discover._mark()
        _trim(cash, current)
        _trim(btc, current)
        _trim(discover, current)
        _keep_quotes(target, poll["quotes"], current)
        window = _window(target, discover, current)
        _append_journal(
            target / "journal.jsonl",
            {
                "polled_at": poll["polled_at"],
                "quotes": poll["quotes"],
                "cash": cash.snapshot()["cash"],
                "btc_cash": btc.snapshot()["cash"],
                "btc_positions": btc.snapshot()["positions"],
                "discover_cash": discover.snapshot()["cash"],
                "discover_positions": discover.snapshot()["positions"],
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
            "symbols": list(poll["symbols"]),
            "universe": {
                "id": universe["id"],
                "cap": universe["cap"],
                "count": len(poll["symbols"]),
                "ranked_at": universe.get("ranked_at"),
                "skipped": poll.get("skipped") or [],
            },
            "runs": {
                "live": _finish(cash, poll, "Live Coinbase public feed · cash book", "cash", False),
                "live_btc": _finish(btc, poll, "Live Coinbase public feed · BTC hold baseline", "btc_hold", False),
                "live_discover": _finish(
                    discover,
                    poll,
                    "Live Coinbase public feed · discovery screen",
                    "discover",
                    False,
                ),
            },
            "discovery": {
                "screen": SCREEN_ID,
                "paid_calls": False,
                "authority_conferred": False,
                "window": window,
            },
        }
        _write_snapshot(target, payload)
        return payload


def main() -> None:
    snapshot = read_live_snapshot()
    if snapshot is None:
        print(
            json.dumps(
                {
                    "error": "live snapshot unavailable",
                    "live_feed": True,
                    "read_only": True,
                    "advanced": False,
                    "broker": False,
                    "realCapital": False,
                    "orders": False,
                }
            )
        )
        return
    print(json.dumps(snapshot, default=str))


if __name__ == "__main__":
    main()
