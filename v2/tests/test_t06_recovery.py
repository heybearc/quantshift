from decimal import Decimal

import pytest

from qs_v2.clock import parse_time
from qs_v2.demo import run_accounting
from qs_v2.engine import Engine, StaleWriter, load_or_fail
from qs_v2.models import DecisionRequest
from qs_v2.store import LedgerUnavailable, MemoryStore

from helpers import quote


def test_duplicate_decision_does_not_double_fill():
    engine = Engine(store=MemoryStore(), max_quote_age_seconds=3600)
    engine.set_clock("2026-12-21T09:59:59Z")
    engine.ingest(quote("TEST-USD", "09:59:59Z", "99.90", "100.00"))
    request = DecisionRequest(
        decision_id="dup",
        symbol="TEST-USD",
        action="buy",
        quantity=Decimal("5"),
        decided_at=parse_time("2026-12-21T10:00:00Z"),
        completed_at=parse_time("2026-12-21T10:00:01Z"),
    )
    engine.submit(request)
    engine.set_clock("2026-12-21T10:00:02Z")
    engine.ingest(quote("TEST-USD", "10:00:02Z", "100.00", "100.00"))
    engine.submit(request)
    fills = [event for event in engine.events if event["kind"] == "fill"]
    assert len(fills) == 1


def test_replay_rebuilds_the_same_cash():
    snap = run_accounting("coinbase")
    engine = Engine(store=MemoryStore())
    engine.events = snap["events"]
    rebuilt = engine.replay()
    assert rebuilt["cash"] == "9998.97"


def test_stale_writer_is_rejected():
    store = MemoryStore()
    Engine(store=store, writer_id="writer-1", fencing_token=2)
    with pytest.raises(StaleWriter):
        Engine(store=store, writer_id="writer-2", fencing_token=1)


def test_failed_read_does_not_open_a_fresh_book():
    store = MemoryStore()
    Engine(store=store)
    store.fail_reads = True
    with pytest.raises(LedgerUnavailable):
        load_or_fail(store)
