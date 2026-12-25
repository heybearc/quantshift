from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path
from typing import Any

from .capture_coinbase import recording_path
from .clock import parse_time, plus_seconds
from .discover import run_discover
from .engine import Engine
from .evaluate import score_book
from .models import DecisionRequest, Quote
from .store import MemoryStore


class RecordingError(RuntimeError):
    """Paper run refused because the recording is missing or invented."""


def load_recording(path: Path | None = None) -> dict[str, Any]:
    target = path or recording_path()
    if not target.exists():
        raise RecordingError(f"recording missing: {target}")
    payload = json.loads(target.read_text(encoding="utf-8"))
    if payload.get("source") != "coinbase_exchange_public":
        raise RecordingError("recording source is not Coinbase public")
    if payload.get("broker") or payload.get("live_feed"):
        raise RecordingError("recording is not an offline public tape")
    symbols = payload.get("symbols") or []
    if "TEST-USD" in symbols:
        raise RecordingError("constructed TEST-USD is not a public recording")
    if not payload.get("quotes"):
        raise RecordingError("recording has no quotes")
    return payload


def _quote_from_row(row: dict[str, Any]) -> Quote:
    stamp = parse_time(row["event_time"])
    receipt = parse_time(row["receipt_time"])
    return Quote(
        symbol=row["symbol"],
        event_time=stamp,
        receipt_time=receipt,
        bid=None if row.get("bid") in (None, "") else Decimal(str(row["bid"])),
        ask=None if row.get("ask") in (None, "") else Decimal(str(row["ask"])),
    )


def _ingest_all(engine: Engine, quotes: list[dict[str, Any]]) -> None:
    for row in quotes:
        stamp = row["receipt_time"]
        engine.set_clock(stamp)
        engine.ingest(_quote_from_row(row))


def _finish(engine: Engine, recording: dict[str, Any], label: str, book: str) -> dict[str, Any]:
    snap = engine.snapshot()
    snap["score"] = score_book(snap)
    snap["venue"] = "coinbase"
    snap["mode"] = "simulation"
    snap["label"] = label
    snap["source"] = recording["source"]
    snap["recorded"] = True
    snap["live_feed"] = False
    snap["constructed_fixture"] = False
    snap["captured_at"] = recording["captured_at"]
    snap["symbols"] = recording["symbols"]
    snap["book"] = book
    snap["notes"] = recording.get("notes", [])
    return snap


def run_paper_cash(path: Path | None = None) -> dict[str, Any]:
    recording = load_recording(path)
    engine = Engine(
        book_id="paper-cash",
        venue="coinbase",
        per_side_bps=60,
        max_quote_age_seconds=3600,
        store=MemoryStore(),
    )
    first = recording["quotes"][0]["receipt_time"]
    engine.set_clock(first)
    _ingest_all(engine, recording["quotes"])
    return _finish(
        engine,
        recording,
        "Recorded Coinbase public tape · cash book",
        "cash",
    )


def run_paper_btc(path: Path | None = None) -> dict[str, Any]:
    recording = load_recording(path)
    engine = Engine(
        book_id="paper-btc",
        venue="coinbase",
        per_side_bps=60,
        max_quote_age_seconds=3600,
        store=MemoryStore(),
    )
    quotes = recording["quotes"]
    btc_seen = 0
    bought = False
    for row in quotes:
        stamp = parse_time(row["receipt_time"])
        engine.set_clock(stamp)
        engine.ingest(_quote_from_row(row))
        if row["symbol"] != "BTC-USD":
            continue
        btc_seen += 1
        if bought or btc_seen < 1:
            continue
        decided = stamp
        completed = plus_seconds(decided, 1)
        engine.set_clock(completed)
        engine.submit(
            DecisionRequest(
                decision_id="paper-btc-buy",
                symbol="BTC-USD",
                action="buy",
                quantity=Decimal("0.0100"),
                decided_at=decided,
                completed_at=completed,
                reason="BTC hold baseline on recorded Coinbase public tape",
                snapshot_id="snap-paper-btc",
                model="baseline",
            )
        )
        bought = True
    if not bought:
        raise RecordingError("BTC-USD quotes missing from recording")
    last = quotes[-1]["receipt_time"]
    engine.set_clock(last)
    return _finish(
        engine,
        recording,
        "Recorded Coinbase public tape · BTC hold baseline",
        "btc_hold",
    )


def run_paper_discover(path: Path | None = None) -> dict[str, Any]:
    recording = load_recording(path)
    snap = run_discover(
        recording["quotes"],
        book_id="paper-discover",
        max_quote_age_seconds=3600,
    )
    snap["venue"] = "coinbase"
    snap["mode"] = "simulation"
    snap["label"] = "Recorded Coinbase public tape · discovery screen"
    snap["source"] = recording["source"]
    snap["recorded"] = True
    snap["live_feed"] = False
    snap["constructed_fixture"] = False
    snap["captured_at"] = recording["captured_at"]
    snap["symbols"] = recording["symbols"]
    snap["book"] = "discover"
    snap["notes"] = recording.get("notes", [])
    return snap
