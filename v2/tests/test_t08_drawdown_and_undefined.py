from decimal import Decimal

from qs_v2.clock import parse_time
from qs_v2.demo import run_accounting
from qs_v2.engine import Engine
from qs_v2.evaluate import score_book
from qs_v2.models import DecisionRequest
from qs_v2.store import MemoryStore

from helpers import quote


def test_open_loss_hits_drawdown_before_sale():
    engine = Engine(store=MemoryStore(), max_quote_age_seconds=3600)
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
        )
    )
    engine.set_clock("2026-12-21T10:00:02Z")
    engine.ingest(quote("TEST-USD", "10:00:02Z", "100.00", "100.00"))
    engine.set_clock("2026-12-21T10:20:00Z")
    engine.ingest(quote("TEST-USD", "10:20:00Z", "90.00", "90.10"))
    score = score_book(engine.snapshot())
    assert score["max_drawdown_pct"] < 0
    assert engine.snapshot()["positions"]


def test_undefined_profit_factor_cannot_approve():
    engine = Engine(store=MemoryStore())
    score = score_book(engine.snapshot())
    assert score["profit_factor"] is None
    assert score["approval"] == "insufficient_evidence"


def test_fixture_loss_is_still_a_loss():
    score = score_book(run_accounting("coinbase"))
    assert score["net"] == "-1.03"
    assert score["losses"] == 1
