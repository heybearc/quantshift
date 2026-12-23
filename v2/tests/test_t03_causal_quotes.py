from decimal import Decimal

from qs_v2.clock import parse_time
from qs_v2.demo import run_delayed_quote
from qs_v2.engine import Engine
from qs_v2.models import DecisionRequest
from qs_v2.store import MemoryStore

from helpers import quote


def test_signal_at_100_cannot_fill_at_100_when_first_ask_is_102():
    snap = run_delayed_quote()
    fills = [event for event in snap["events"] if event["kind"] == "fill"]
    assert fills[0]["price"] == "102.00"
    assert fills[0]["price"] != "100.00"


def test_missing_eligible_quote_expires():
    engine = Engine(store=MemoryStore(), max_quote_age_seconds=3600)
    engine.set_clock("2026-12-21T10:00:00Z")
    engine.ingest(quote("TEST-USD", "10:00:00Z", "99.90", "100.00"))
    engine.submit(
        DecisionRequest(
            decision_id="buy-miss",
            symbol="TEST-USD",
            action="buy",
            quantity=Decimal("1"),
            decided_at=parse_time("2026-12-21T10:00:00Z"),
            completed_at=parse_time("2026-12-21T10:00:01Z"),
        )
    )
    engine.expire_stale_orders("2026-12-21T10:05:00Z")
    expired = [event for event in engine.events if event["kind"] == "order_expired"]
    assert expired
    assert engine.state.positions == {}


def test_future_receipt_is_invisible_to_the_decision_clock():
    engine = Engine(store=MemoryStore())
    engine.set_clock("2026-12-21T10:00:00Z")
    engine.ingest(quote("TEST-USD", "10:00:00Z", "99.90", "100.00"))
    future = quote("TEST-USD", "10:00:05Z", "109.00", "110.00")
    engine.clock = parse_time("2026-12-21T10:00:00Z")
    engine.ingest(future)
    visible = engine.visible_quotes("TEST-USD", parse_time("2026-12-21T10:00:00Z"))
    assert all(item.ask != Decimal("110.00") for item in visible)


def test_unknown_mark_does_not_imply_zero_risk():
    engine = Engine(store=MemoryStore(), max_quote_age_seconds=3600)
    engine.set_clock("2026-12-21T09:59:59Z")
    engine.ingest(quote("TEST-USD", "09:59:59Z", "99.90", "100.00"))
    engine.submit(
        DecisionRequest(
            decision_id="buy-mark",
            symbol="TEST-USD",
            action="buy",
            quantity=Decimal("5"),
            decided_at=parse_time("2026-12-21T10:00:00Z"),
            completed_at=parse_time("2026-12-21T10:00:01Z"),
        )
    )
    engine.set_clock("2026-12-21T10:00:02Z")
    engine.ingest(quote("TEST-USD", "10:00:02Z", "100.00", "100.00"))
    engine.set_clock("2026-12-21T10:30:00Z")
    engine.ingest(quote("TEST-USD", "10:30:00Z", None, None, missing_book=True))
    snap = engine.snapshot()
    assert snap["positions"][0]["mark_status"] == "unknown"
    assert snap["equity_status"] == "unknown"
    assert snap["positions"][0]["mark"] is None
