from decimal import Decimal

from qs_v2.clock import parse_time
from qs_v2.engine import Engine
from qs_v2.models import DecisionRequest
from qs_v2.store import MemoryStore

from helpers import quote


def _engine(**kwargs) -> Engine:
    engine = Engine(store=MemoryStore(), **kwargs)
    engine.set_clock("2026-12-21T10:00:00Z")
    engine.ingest(quote("TEST-USD", "10:00:00Z", "99.90", "100.00"))
    return engine


def _req(decision_id: str, action: str, **kwargs) -> DecisionRequest:
    return DecisionRequest(
        decision_id=decision_id,
        symbol=kwargs.pop("symbol", "TEST-USD"),
        action=action,
        decided_at=parse_time("2026-12-21T10:00:00Z"),
        completed_at=parse_time("2026-12-21T10:00:01Z"),
        **kwargs,
    )


def test_hold_empty_unknown_timeout_invalid_and_budget_are_distinct():
    engine = _engine()
    hold = engine.submit(_req("h", "hold", reason="fees too high", next_review="wait"))
    empty = engine.submit(_req("n", "no_opportunity"))
    unknown = engine.submit(_req("u", "buy", symbol="NOPE-USD", quantity=Decimal("1")))
    timeout = engine.submit(_req("t", "timeout"))
    invalid = engine.submit(_req("j", "buy", quantity=Decimal("1"), raw_reply="{"))
    broke = _engine(budget_calls=0).submit(_req("b", "hold"))
    outcomes = {hold["outcome"], empty["outcome"], unknown["outcome"], timeout["outcome"], invalid["outcome"], broke["outcome"]}
    assert outcomes == {"hold", "no_opportunity", "unknown_symbol", "timeout", "invalid_reply", "budget_exhausted"}
    assert hold["next_review"] == "wait"
    assert hold["snapshot_id"]
    assert not any(event["kind"] == "fill" for event in engine.events)
