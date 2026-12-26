from decimal import Decimal

from qs_v2.clock import parse_time
from qs_v2.engine import Engine
from qs_v2.models import DecisionRequest
from qs_v2.store import MemoryStore

from helpers import quote


def test_rejected_sell_is_dropped_and_not_retried():
    engine = Engine(store=MemoryStore(), max_quote_age_seconds=3600)
    engine.set_clock("2026-12-21T10:00:00Z")
    engine.ingest(quote("TEST-USD", "10:00:00Z", "99.90", "100.00"))
    engine.submit(
        DecisionRequest(
            decision_id="buy-1",
            symbol="TEST-USD",
            action="buy",
            quantity=Decimal("1"),
            decided_at=parse_time("2026-12-21T10:00:00Z"),
            completed_at=parse_time("2026-12-21T10:00:01Z"),
        )
    )
    engine.set_clock("2026-12-21T10:00:03Z")
    engine.ingest(quote("TEST-USD", "10:00:03Z", "100.00", "100.10"))
    assert engine.state.positions["TEST-USD"].qty == Decimal("1")

    engine.submit(
        DecisionRequest(
            decision_id="sell-1",
            symbol="TEST-USD",
            action="sell",
            quantity=Decimal("1"),
            decided_at=parse_time("2026-12-21T10:00:03Z"),
            completed_at=parse_time("2026-12-21T10:00:04Z"),
        )
    )
    engine.submit(
        DecisionRequest(
            decision_id="sell-2",
            symbol="TEST-USD",
            action="sell",
            quantity=Decimal("1"),
            decided_at=parse_time("2026-12-21T10:00:03Z"),
            completed_at=parse_time("2026-12-21T10:00:04Z"),
        )
    )
    engine.set_clock("2026-12-21T10:00:06Z")
    engine.ingest(quote("TEST-USD", "10:00:06Z", "100.20", "100.30"))
    rejects = [event for event in engine.events if event["kind"] == "order_rejected"]
    assert len(rejects) == 1
    assert rejects[0]["reason"] == "no position to sell"
    assert engine.pending == []
    assert engine.state.positions == {}

    engine.set_clock("2026-12-21T10:00:08Z")
    engine.ingest(quote("TEST-USD", "10:00:08Z", "100.40", "100.50"))
    rejects = [event for event in engine.events if event["kind"] == "order_rejected"]
    assert len(rejects) == 1
    assert engine.pending == []
