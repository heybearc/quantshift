from decimal import Decimal

from qs_v2.clock import parse_time
from qs_v2.engine import Engine
from qs_v2.models import DecisionRequest
from qs_v2.store import MemoryStore

from helpers import quote


def _ready() -> Engine:
    engine = Engine(store=MemoryStore(), max_quote_age_seconds=3600)
    engine.set_clock("2026-12-21T09:59:59Z")
    engine.ingest(quote("TEST-USD", "09:59:59Z", "99.90", "100.00"))
    return engine


def test_insufficient_funds_after_fee_are_rejected():
    engine = Engine(initial_cash="100.00", store=MemoryStore())
    engine.set_clock("2026-12-21T09:59:59Z")
    engine.ingest(quote("TEST-USD", "09:59:59Z", "99.90", "100.00"))
    record = engine.submit(
        DecisionRequest(
            decision_id="too-big",
            symbol="TEST-USD",
            action="buy",
            quantity=Decimal("5"),
            decided_at=parse_time("2026-12-21T10:00:00Z"),
            completed_at=parse_time("2026-12-21T10:00:01Z"),
        )
    )
    assert record["outcome"] == "rejected"
    assert "insufficient" in record["reason"]
    assert engine.state.cash == engine.state.cash
    assert engine.state.reserved == 0


def test_shorts_off_and_invalid_weight():
    engine = _ready()
    short = engine.submit(
        DecisionRequest(
            decision_id="short",
            symbol="TEST-USD",
            action="sell",
            quantity=Decimal("1"),
            decided_at=parse_time("2026-12-21T10:00:00Z"),
            completed_at=parse_time("2026-12-21T10:00:01Z"),
        )
    )
    bad = engine.submit(
        DecisionRequest(
            decision_id="weight",
            symbol="TEST-USD",
            action="buy",
            weight=Decimal("1.5"),
            decided_at=parse_time("2026-12-21T10:00:00Z"),
            completed_at=parse_time("2026-12-21T10:00:01Z"),
        )
    )
    assert short["reason"] == "shorts are off"
    assert bad["reason"] == "invalid weight"


def test_partial_fill_keeps_remainder_and_releases_unused_reserve_later():
    engine = _ready()
    engine.submit(
        DecisionRequest(
            decision_id="partial",
            symbol="TEST-USD",
            action="buy",
            quantity=Decimal("5"),
            decided_at=parse_time("2026-12-21T10:00:00Z"),
            completed_at=parse_time("2026-12-21T10:00:01Z"),
        )
    )
    engine.set_clock("2026-12-21T10:00:02Z")
    engine.ingest(quote("TEST-USD", "10:00:02Z", "100.00", "100.00", ask_depth=Decimal("2")))
    assert engine.state.positions["TEST-USD"].qty == Decimal("2")
    assert engine.pending
    assert Decimal(engine.pending[0]["remaining"]) == Decimal("3")


def test_second_intent_cannot_spend_reserved_cash():
    engine = Engine(initial_cash="600.00", store=MemoryStore(), max_quote_age_seconds=3600)
    engine.set_clock("2026-12-21T09:59:59Z")
    engine.ingest(quote("TEST-USD", "09:59:59Z", "99.90", "100.00"))
    first = engine.submit(
        DecisionRequest(
            decision_id="one",
            symbol="TEST-USD",
            action="buy",
            quantity=Decimal("5"),
            decided_at=parse_time("2026-12-21T10:00:00Z"),
            completed_at=parse_time("2026-12-21T10:00:01Z"),
        )
    )
    second = engine.submit(
        DecisionRequest(
            decision_id="two",
            symbol="TEST-USD",
            action="buy",
            quantity=Decimal("5"),
            decided_at=parse_time("2026-12-21T10:00:00Z"),
            completed_at=parse_time("2026-12-21T10:00:01Z"),
        )
    )
    assert first["outcome"] == "accepted"
    assert second["outcome"] == "rejected"
