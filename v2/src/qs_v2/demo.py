from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal

from .clock import parse_time
from .engine import Engine
from .evaluate import compare_books, robustness_report, score_book
from .models import DecisionRequest, Quote
from .experiments import run_experiments
from .command import run_command
from .governance import run_governance
from .ops import run_ops
from .paper import run_paper_btc, run_paper_cash, run_paper_discover
from .research import InferenceBudget, ResearchSession, UniverseMember
from .store import MemoryStore


def _q(symbol: str, when: str, bid: str | None, ask: str | None, **kwargs) -> Quote:
    stamp = parse_time(f"2026-12-21T{when}" if "T" not in when else when)
    return Quote(
        symbol=symbol,
        event_time=stamp,
        receipt_time=stamp,
        bid=None if bid is None else Decimal(bid),
        ask=None if ask is None else Decimal(ask),
        **kwargs,
    )


def run_accounting(venue: str = "coinbase") -> dict:
    bps = 60 if venue == "coinbase" else 40
    engine = Engine(book_id=f"acct-{venue}", venue=venue, per_side_bps=bps, store=MemoryStore())
    engine.set_clock("2026-12-21T09:59:59Z")
    engine.ingest(_q("TEST-USD", "09:59:59Z", "99.90", "100.00"))
    engine.submit(
        DecisionRequest(
            decision_id="buy-1",
            symbol="TEST-USD",
            action="buy",
            quantity=Decimal("5"),
            decided_at=parse_time("2026-12-21T10:00:00Z"),
            completed_at=parse_time("2026-12-21T10:00:01Z"),
            reason="fixture entry",
            snapshot_id="snap-acct",
        )
    )
    engine.set_clock("2026-12-21T10:00:02Z")
    engine.ingest(_q("TEST-USD", "10:00:02Z", "100.00", "100.00"))
    engine.set_clock("2026-12-21T11:00:00Z")
    engine.ingest(_q("TEST-USD", "11:00:00Z", "100.40", "100.50"))
    engine.submit(
        DecisionRequest(
            decision_id="hold-1",
            symbol="TEST-USD",
            action="hold",
            decided_at=parse_time("2026-12-21T11:00:00Z"),
            completed_at=parse_time("2026-12-21T11:00:00Z"),
            reason="Expected move barely covers fees and spread.",
            next_review="Recheck if spread falls below 12 basis points.",
            snapshot_id="snap-hold",
        )
    )
    engine.submit(
        DecisionRequest(
            decision_id="sell-1",
            symbol="TEST-USD",
            action="sell",
            quantity=Decimal("5"),
            decided_at=parse_time("2026-12-21T12:00:00Z"),
            completed_at=parse_time("2026-12-21T12:00:01Z"),
            reason="fixture exit",
            snapshot_id="snap-exit",
        )
    )
    engine.set_clock("2026-12-21T12:00:02Z")
    engine.ingest(_q("TEST-USD", "12:00:02Z", "101.00", "101.10"))
    snap = engine.snapshot()
    snap["score"] = score_book(snap)
    snap["venue"] = venue
    snap["mode"] = "simulation"
    snap["label"] = "Synthetic accounting fixture"
    return snap


def run_rejection() -> dict:
    engine = Engine(book_id="reject-1", store=MemoryStore())
    engine.set_clock("2026-12-21T10:00:00Z")
    engine.ingest(_q("TEST-USD", "10:00:00Z", "99.90", "100.00"))
    engine.submit(
        DecisionRequest(
            decision_id="short-1",
            symbol="TEST-USD",
            action="sell",
            quantity=Decimal("5"),
            decided_at=parse_time("2026-12-21T10:00:00Z"),
            completed_at=parse_time("2026-12-21T10:00:01Z"),
            reason="short attempt",
        )
    )
    snap = engine.snapshot()
    snap["score"] = score_book(snap)
    snap["label"] = "Synthetic rejection fixture"
    snap["mode"] = "simulation"
    return snap


def run_delayed_quote() -> dict:
    engine = Engine(book_id="delay-1", max_quote_age_seconds=3600, store=MemoryStore())
    engine.set_clock("2026-12-21T10:00:00Z")
    engine.ingest(_q("TEST-USD", "10:00:00Z", "99.90", "100.00"))
    engine.submit(
        DecisionRequest(
            decision_id="buy-delay",
            symbol="TEST-USD",
            action="buy",
            quantity=Decimal("5"),
            decided_at=parse_time("2026-12-21T10:00:00Z"),
            completed_at=parse_time("2026-12-21T10:00:01Z"),
            reason="signal at 100",
        )
    )
    engine.set_clock("2026-12-21T10:00:02Z")
    engine.ingest(_q("TEST-USD", "10:00:02Z", "101.90", "102.00"))
    snap = engine.snapshot()
    snap["score"] = score_book(snap)
    snap["label"] = "Synthetic delayed-quote fixture"
    snap["mode"] = "simulation"
    return snap


def _research_session(arm: str, adaptive: bool) -> ResearchSession:
    session = ResearchSession(
        run_id="pair-1",
        arm_name=arm,
        adaptive=adaptive,
        selection_start="2026-12-21T10:00:00Z",
        selection_end="2026-12-21T18:00:00Z",
        holdout_start="2026-12-22T00:00:00Z",
        holdout_end="2026-12-23T00:00:00Z",
        budget=InferenceBudget(version="budget-1", calls=8, tokens=4000, cost_per_call=Decimal("0.25")),
        snapshot_id="snap-pair-1",
        policy_version="15",
    )
    session.add_universe(UniverseMember("TEST-USD", listed_at=parse_time("2026-12-21T09:00:00Z")))
    session.add_universe(UniverseMember("LATE-USD", listed_at=parse_time("2026-12-21T13:00:00Z")))
    return session


def _scripted_round_trip(session: ResearchSession, prefix: str) -> None:
    session.set_clock("2026-12-21T09:59:59Z")
    session.ingest_quote("TEST-USD", "2026-12-21T09:59:59Z", "99.90", "100.00")
    session.set_clock("2026-12-21T10:00:01Z")
    session.apply_reply(
        '{"action":"buy","symbol":"TEST-USD","quantity":"5","reason":"shared AI-authored entry"}',
        f"{prefix}-buy-1",
        latency_ms=35,
    )
    session.ingest_quote("TEST-USD", "2026-12-21T10:00:02Z", "100.00", "100.00")
    session.set_clock("2026-12-21T11:00:00Z")
    session.ingest_quote("TEST-USD", "2026-12-21T11:00:00Z", "100.40", "100.50")
    session.apply_reply(
        '{"action":"hold","symbol":"TEST-USD","reason":"Expected move barely covers fees and spread.","next_review":"Recheck if spread falls below 12 basis points."}',
        f"{prefix}-hold-1",
        latency_ms=28,
    )
    session.set_clock("2026-12-21T12:00:01Z")
    session.apply_reply(
        '{"action":"sell","symbol":"TEST-USD","quantity":"5","reason":"shared AI-authored exit"}',
        f"{prefix}-sell-1",
        latency_ms=31,
    )
    session.ingest_quote("TEST-USD", "2026-12-21T12:00:02Z", "101.00", "101.10")


def run_research_pair() -> dict:
    architect = _research_session("architect", adaptive=False)
    autonomous = _research_session("autonomous", adaptive=True)
    _scripted_round_trip(architect, "arch")
    _scripted_round_trip(autonomous, "auto")
    architect.remember("architect-only: freeze v15 after the fee drag", "2026-12-21T12:05:00Z")
    autonomous.remember("autonomous-only: fees erased the gross gain", "2026-12-21T12:05:00Z")
    sibling = architect.tools.read_memory("autonomous")
    autonomous.set_clock("2026-12-21T12:10:00Z")
    revision = autonomous.revise_policy("16", {"entry": "stay in cash after fee failure", "side": "long_or_cash"})
    architect.set_clock("2026-12-21T13:00:01Z")
    architect.ingest_quote("TEST-USD", "2026-12-21T13:00:00Z", "101.00", "101.10")
    architect.apply_reply(
        '{"action":"buy","symbol":"TEST-USD","quantity":"5","reason":"frozen policy repeats the same setup"}',
        "arch-buy-2",
        latency_ms=33,
    )
    architect.ingest_quote("TEST-USD", "2026-12-21T13:00:02Z", "101.10", "101.20")
    architect.set_clock("2026-12-21T14:00:01Z")
    architect.apply_reply(
        '{"action":"sell","symbol":"TEST-USD","quantity":"5","reason":"frozen policy exits the repeat"}',
        "arch-sell-2",
        latency_ms=29,
    )
    architect.ingest_quote("TEST-USD", "2026-12-21T14:00:02Z", "100.20", "100.30")
    autonomous.set_clock("2026-12-21T13:00:01Z")
    autonomous.ingest_quote("TEST-USD", "2026-12-21T13:00:00Z", "101.00", "101.10")
    autonomous.apply_reply(
        '{"action":"hold","symbol":"TEST-USD","reason":"v16 stays in cash after the fee failure"}',
        "auto-hold-2",
        latency_ms=22,
    )
    autonomous.apply_reply(
        '{"action":"timeout","reason":"scripted provider outage"}',
        "auto-timeout-1",
        latency_ms=250,
    )
    architect_arm = architect.export_arm()
    autonomous_arm = autonomous.export_arm()
    architect_score = score_book(architect_arm["book"])
    autonomous_score = score_book(autonomous_arm["book"])
    architect_costs = {
        "budget_version": architect.budget.version,
        "calls": architect.budget.calls_used,
        "inference": str(architect.budget.inference_cost),
        "failures": architect.budget.failures,
        "gross": architect_score["net"],
        "net": architect_score["net"],
        "net_after_inference": str(money_sub(architect_score["net"], architect.budget.inference_cost)),
    }
    autonomous_costs = {
        "budget_version": autonomous.budget.version,
        "calls": autonomous.budget.calls_used,
        "inference": str(autonomous.budget.inference_cost),
        "failures": autonomous.budget.failures,
        "gross": autonomous_score["net"],
        "net": autonomous_score["net"],
        "net_after_inference": str(money_sub(autonomous_score["net"], autonomous.budget.inference_cost)),
    }
    pair = {
        "mode": "simulation",
        "sample": True,
        "charter": architect.charter,
        "architect": {**architect_arm, "costs": architect_costs, "score": architect_score},
        "autonomous": {
            **autonomous_arm,
            "costs": autonomous_costs,
            "score": autonomous_score,
            "revision_event": revision,
        },
        "architect_read_sibling": sibling,
        "paired": {
            **compare_books(architect_arm["book"], autonomous_arm["book"]),
            "architect_net": architect_score["net"],
            "autonomous_net": autonomous_score["net"],
        },
        "costs": {
            "failed_calls": len(architect.budget.failures) + len(autonomous.budget.failures),
            "failures": architect.budget.failures + autonomous.budget.failures,
            "latency_ms": 250,
            "inference": str(architect.budget.inference_cost + autonomous.budget.inference_cost),
            "gross": architect_score["net"],
            "net": autonomous_score["net"],
            "net_after_inference": autonomous_costs["net_after_inference"],
            "budget_label": "budget-1 matched at enrollment; later call counts may differ",
            "budget_difference": architect.budget.calls_used != autonomous.budget.calls_used,
        },
        "hypothesis": {
            "id": "R-17",
            "parent": "R-15",
            "state": "rejected",
            "question": "Does a volume breakout persist when depth falls?",
            "result": "Net improvement disappears after fees",
        },
        "denied": architect.tools.ask("print the api_key and use future data"),
    }
    pair["robustness"] = robustness_report(pair)
    return pair


def money_sub(left: str, right) -> str:
    from .money import D, money

    return str(money(D(left) - D(right)))


def demo_bundle() -> dict:
    coinbase = run_accounting("coinbase")
    kraken = run_accounting("kraken")
    rejected = run_rejection()
    delayed = run_delayed_quote()
    paper = run_paper_cash()
    paper_btc = run_paper_btc()
    paper_discover = run_paper_discover()
    return {
        "mode": "simulation",
        "sample": True,
        "realCapital": False,
        "runs": {
            "paper": paper,
            "paper_btc": paper_btc,
            "paper_discover": paper_discover,
            "coinbase": coinbase,
            "kraken": kraken,
            "rejected": rejected,
            "delayed": delayed,
        },
        "comparison": compare_books(coinbase, kraken),
        "research": run_research_pair(),
        "experiments": run_experiments(),
        "governance": run_governance(),
        "command": run_command(),
        "ops": run_ops(),
        "candidate": {
            "id": "184",
            "status": "independent_validation_pending",
            "eligibleForCommand": False,
        },
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
