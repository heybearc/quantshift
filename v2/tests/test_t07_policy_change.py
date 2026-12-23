from decimal import Decimal

from qs_v2.clock import parse_time
from qs_v2.engine import Engine
from qs_v2.models import DecisionRequest
from qs_v2.store import MemoryStore

from helpers import quote


def test_policy_change_keeps_loss_and_assigns_exit_owner():
    engine = Engine(store=MemoryStore(), max_quote_age_seconds=3600, policy_version="14")
    engine.set_clock("2026-12-21T09:59:59Z")
    engine.ingest(quote("TEST-USD", "09:59:59Z", "99.90", "100.00"))
    engine.submit(
        DecisionRequest(
            decision_id="buy",
            symbol="TEST-USD",
            action="buy",
            quantity=Decimal("5"),
            decided_at=parse_time("2026-12-21T10:00:00Z"),
            completed_at=parse_time("2026-12-21T10:00:01Z"),
            policy_version="14",
        )
    )
    engine.set_clock("2026-12-21T10:00:02Z")
    engine.ingest(quote("TEST-USD", "10:00:02Z", "100.00", "100.00"))
    engine.set_clock("2026-12-21T10:10:00Z")
    engine.ingest(quote("TEST-USD", "10:10:00Z", "90.00", "90.10"))
    cash_before = engine.state.cash
    engine.change_policy("15", exit_owner="14")
    assert engine.state.cash == cash_before
    assert engine.state.positions["TEST-USD"].exit_owner == "14"
    assert engine.state.policy_version == "15"
    history = [event for event in engine.events if event["kind"] == "fill"]
    assert history[0]["price"] == "100.00"
