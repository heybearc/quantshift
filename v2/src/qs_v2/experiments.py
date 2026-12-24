from __future__ import annotations

from copy import deepcopy
from decimal import Decimal
from statistics import median
from typing import Any

from .clock import iso, parse_time, plus_seconds
from .engine import Engine
from .evaluate import compare_books, score_book
from .models import DecisionRequest, Quote
from .money import D, money
from .research import deny_research_request
from .store import MemoryStore


PROTOCOL = {
    "id": "qs05-coinbase-spot-1",
    "venue": "coinbase",
    "per_side_bps": 60,
    "start": "2026-12-21T10:00:00Z",
    "end": "2026-12-21T18:00:00Z",
    "snapshot_id": "snap-qs05-1",
    "initial_cash": "10000.00",
    "symbols": ["TEST-USD", "BTC-USD"],
    "side": "long_or_cash",
    "model": "scripted",
    "budget_version": "budget-1",
}

SIX_BOOKS = ("cash", "btc", "house", "classic", "architect", "autonomous")

ARENA_PROVIDERS = (
    "openai",
    "claude",
    "gemini",
    "grok",
    "local",
    "house",
    "btc",
    "cash",
)

PILOT = {
    "kind": "prospective_feasibility",
    "days": 30,
    "start": "2026-12-24T00:00:00Z",
    "end": "2027-01-23T00:00:00Z",
    "holdout_start": "2027-01-23T00:00:00Z",
    "holdout_end": "2027-02-22T00:00:00Z",
    "frozen_before_enrollment": True,
    "manufactured_trades": False,
    "objectives": "adaptive minus frozen net return after costs",
    "evaluator": "score_book",
    "model": "scripted",
    "budget_version": "budget-1",
}


def _quote(symbol: str, when: str, bid: str | None, ask: str | None, **kwargs: Any) -> Quote:
    stamp = parse_time(when)
    return Quote(
        symbol=symbol,
        event_time=stamp,
        receipt_time=stamp,
        bid=None if bid is None else D(bid),
        ask=None if ask is None else D(ask),
        **kwargs,
    )


SHARED_TAPE = (
    _quote("TEST-USD", "2026-12-21T09:59:59Z", "99.90", "100.00"),
    _quote("BTC-USD", "2026-12-21T09:59:59Z", "41990.00", "42010.00"),
    _quote("TEST-USD", "2026-12-21T10:00:02Z", "100.00", "100.00"),
    _quote("BTC-USD", "2026-12-21T10:00:02Z", "42000.00", "42020.00"),
    _quote("TEST-USD", "2026-12-21T11:00:00Z", "100.40", "100.50"),
    _quote("TEST-USD", "2026-12-21T12:00:02Z", "101.00", "101.10"),
    _quote("TEST-USD", "2026-12-21T13:00:00Z", "101.00", "101.10"),
    _quote("TEST-USD", "2026-12-21T13:00:02Z", "101.10", "101.20"),
    _quote("TEST-USD", "2026-12-21T14:00:02Z", "100.20", "100.30"),
    _quote("BTC-USD", "2026-12-21T14:00:02Z", "42100.00", "42120.00"),
    _quote("TEST-USD", "2026-12-21T17:59:59Z", "100.10", "100.20"),
    _quote("BTC-USD", "2026-12-21T17:59:59Z", "42080.00", "42100.00"),
)


class ReadOnlyFeed:
    """Fixture market ingestion. Quotes in, no orders, no broker."""

    def __init__(self) -> None:
        self.clock = None
        self.quotes: list[Quote] = []
        self.held: list[dict[str, str]] = []

    def set_clock(self, when: str) -> None:
        self.clock = parse_time(when)

    def ingest(self, quote: Quote) -> dict[str, Any]:
        if self.clock is not None and (quote.event_time > self.clock or quote.receipt_time > self.clock):
            record = {
                "allowed": False,
                "reason": "future_quote",
                "symbol": quote.symbol,
            }
            self.held.append(record)
            return record
        self.quotes.append(quote)
        return {"allowed": True, "symbol": quote.symbol, "read_only": True}

    def submit_order(self, *_args: Any, **_kwargs: Any) -> dict[str, Any]:
        return {"allowed": False, "reason": "ingestion_cannot_order"}

    def visible(self, symbol: str) -> list[dict[str, str | None]]:
        rows = []
        for quote in self.quotes:
            if quote.symbol != symbol:
                continue
            if self.clock is not None and (quote.event_time > self.clock or quote.receipt_time > self.clock):
                continue
            rows.append(
                {
                    "symbol": quote.symbol,
                    "bid": None if quote.bid is None else str(quote.bid),
                    "ask": None if quote.ask is None else str(quote.ask),
                }
            )
        return rows


def _engine(book_id: str, cash: str = "10000.00") -> Engine:
    engine = Engine(
        book_id=book_id,
        venue=PROTOCOL["venue"],
        per_side_bps=PROTOCOL["per_side_bps"],
        initial_cash=cash,
        store=MemoryStore(),
        policy_version="15",
        max_quote_age_seconds=3600,
    )
    engine.set_clock("2026-12-21T09:59:59Z")
    return engine


def _ingest_until(engine: Engine, when: str) -> None:
    cutoff = parse_time(when)
    engine.set_clock(when)
    for quote in SHARED_TAPE:
        if quote.event_time <= cutoff and quote not in engine.quotes:
            engine.ingest(quote)


def _decide(engine: Engine, decision_id: str, action: str, symbol: str, when: str, quantity: str | None = None, reason: str = "") -> dict[str, Any]:
    stamp = parse_time(when)
    engine.set_clock(stamp)
    return engine.submit(
        DecisionRequest(
            decision_id=decision_id,
            symbol=symbol,
            action=action,
            quantity=None if quantity is None else D(quantity),
            decided_at=stamp,
            completed_at=stamp,
            reason=reason,
            snapshot_id=PROTOCOL["snapshot_id"],
            model=PROTOCOL["model"],
            policy_version=engine.state.policy_version,
        )
    )


def _export_book(name: str, engine: Engine, feature: str, extra: dict[str, Any] | None = None) -> dict[str, Any]:
    snap = engine.snapshot()
    score = score_book(snap)
    payload = {
        "book": name,
        "feature": feature,
        "start_cash": PROTOCOL["initial_cash"] if name != "moonshot" else "120.00",
        "protocol_id": PROTOCOL["id"],
        "snapshot_id": PROTOCOL["snapshot_id"],
        "venue": PROTOCOL["venue"],
        "per_side_bps": PROTOCOL["per_side_bps"],
        "ledger": snap["book_id"],
        "cash": snap["cash"],
        "equity": snap["equity"],
        "positions": snap["positions"],
        "events": snap["events"],
        "score": score,
        "trade_count": score["closes"],
        "authority_conferred": False,
    }
    if extra:
        payload.update(extra)
    return payload


def run_equal_start() -> dict[str, Any]:
    books: dict[str, dict[str, Any]] = {}

    cash = _engine("eq-cash")
    _ingest_until(cash, "2026-12-21T17:59:59Z")
    books["cash"] = _export_book("cash", cash, "No trades or artificial yield.")

    btc = _engine("eq-btc")
    _ingest_until(btc, "2026-12-21T09:59:59Z")
    _decide(btc, "btc-buy", "buy", "BTC-USD", "2026-12-21T10:00:01Z", "0.1000", "buy and hold benchmark")
    _ingest_until(btc, "2026-12-21T17:59:59Z")
    books["btc"] = _export_book("btc", btc, "Buy and hold with comparable entry and liquidation assumptions.")

    house = _engine("eq-house")
    _ingest_until(house, "2026-12-21T09:59:59Z")
    _decide(house, "house-buy", "buy", "TEST-USD", "2026-12-21T10:00:01Z", "5", "frozen house enrollment rule")
    _ingest_until(house, "2026-12-21T17:59:59Z")
    books["house"] = _export_book("house", house, "Eligible QuantShift rules frozen at enrollment.")

    classic = _engine("eq-classic")
    _ingest_until(classic, "2026-12-21T09:59:59Z")
    _decide(classic, "classic-buy", "buy", "TEST-USD", "2026-12-21T10:00:01Z", "5", "classic AI shortlist entry")
    _ingest_until(classic, "2026-12-21T12:00:01Z")
    _decide(classic, "classic-sell", "sell", "TEST-USD", "2026-12-21T12:00:01Z", "5", "classic AI shortlist exit")
    _ingest_until(classic, "2026-12-21T17:59:59Z")
    books["classic"] = _export_book("classic", classic, "Existing AI shortlist, timing, prompt and restrictions.")

    architect = _engine("eq-architect")
    _ingest_until(architect, "2026-12-21T09:59:59Z")
    _decide(architect, "arch-buy-1", "buy", "TEST-USD", "2026-12-21T10:00:01Z", "5", "shared AI-authored entry")
    _ingest_until(architect, "2026-12-21T12:00:01Z")
    _decide(architect, "arch-sell-1", "sell", "TEST-USD", "2026-12-21T12:00:01Z", "5", "shared AI-authored exit")
    _ingest_until(architect, "2026-12-21T13:00:00Z")
    _decide(architect, "arch-buy-2", "buy", "TEST-USD", "2026-12-21T13:00:01Z", "5", "frozen policy repeats the same setup")
    _ingest_until(architect, "2026-12-21T14:00:01Z")
    _decide(architect, "arch-sell-2", "sell", "TEST-USD", "2026-12-21T14:00:01Z", "5", "frozen policy exits the repeat")
    _ingest_until(architect, "2026-12-21T17:59:59Z")
    books["architect"] = _export_book(
        "architect",
        architect,
        "AI authors its policy during development, then it is frozen.",
        {"adaptive": False, "policy_version": "15"},
    )

    autonomous = _engine("eq-autonomous")
    _ingest_until(autonomous, "2026-12-21T09:59:59Z")
    _decide(autonomous, "auto-buy-1", "buy", "TEST-USD", "2026-12-21T10:00:01Z", "5", "shared AI-authored entry")
    _ingest_until(autonomous, "2026-12-21T12:00:01Z")
    _decide(autonomous, "auto-sell-1", "sell", "TEST-USD", "2026-12-21T12:00:01Z", "5", "shared AI-authored exit")
    autonomous.change_policy("16")
    _ingest_until(autonomous, "2026-12-21T13:00:00Z")
    _decide(autonomous, "auto-hold-2", "hold", "TEST-USD", "2026-12-21T13:00:01Z", reason="v16 stays in cash after the fee failure")
    _ingest_until(autonomous, "2026-12-21T17:59:59Z")
    books["autonomous"] = _export_book(
        "autonomous",
        autonomous,
        "Starts from the same policy as Architect and may revise prospectively.",
        {"adaptive": True, "policy_version": "16"},
    )

    starts = {name: books[name]["start_cash"] for name in SIX_BOOKS}
    ledgers = {name: books[name]["ledger"] for name in SIX_BOOKS}
    ranking = sorted(SIX_BOOKS, key=lambda name: D(books[name]["score"]["net"]), reverse=True)
    return {
        "mode": "simulation",
        "sample": True,
        "protocol": deepcopy(PROTOCOL),
        "books": books,
        "equal_start": len(set(starts.values())) == 1 and starts["cash"] == "10000.00",
        "separate_ledgers": len(set(ledgers.values())) == 6,
        "primary_pair": compare_books(
            {"cash": books["architect"]["cash"], "equity": books["architect"]["equity"], "positions": books["architect"]["positions"], "events": books["architect"]["events"]},
            {"cash": books["autonomous"]["cash"], "equity": books["autonomous"]["equity"], "positions": books["autonomous"]["positions"], "events": books["autonomous"]["events"]},
        ),
        "versus_cash": {name: books[name]["score"]["net"] for name in SIX_BOOKS},
        "classic_isolates_adaptation": False,
        "ranking": ranking,
        "authority_conferred": False,
        "smaller_loss_is_still_a_loss": D(books["autonomous"]["score"]["net"]) < 0,
    }


def _moonshot_engine(session_id: str) -> Engine:
    engine = Engine(
        book_id=session_id,
        venue="coinbase",
        per_side_bps=60,
        initial_cash="120.00",
        store=MemoryStore(),
        max_quote_age_seconds=3600,
        min_qty="0.0001",
    )
    engine.set_clock("2026-12-21T00:00:00Z")
    return engine


def _stamp_after(when: str, seconds: int) -> str:
    return iso(plus_seconds(parse_time(when), seconds))


def _run_moonshot_session(session: dict[str, str]) -> dict[str, Any]:
    engine = _moonshot_engine(session["id"])
    start = session["start"]
    end = session["end"]
    engine.set_clock(start)
    engine.ingest(_quote("TEST-USD", start, "9.99", "10.00"))
    kind = session["kind"]
    outcome = kind
    buy_at = _stamp_after(start, 1)
    fill_at = _stamp_after(start, 2)
    sell_fill = _stamp_after(end, 2)
    qty = "11.90"
    if kind == "win":
        _decide(engine, f"{session['id']}-buy", "buy", "TEST-USD", buy_at, qty, "moonshot entry")
        engine.set_clock(fill_at)
        engine.ingest(_quote("TEST-USD", fill_at, "10.00", "10.00"))
        engine.set_clock(end)
        engine.ingest(_quote("TEST-USD", end, "10.80", "10.81"))
        _decide(engine, f"{session['id']}-sell", "sell", "TEST-USD", end, qty, "moonshot exit")
        engine.set_clock(sell_fill)
        engine.ingest(_quote("TEST-USD", sell_fill, "10.80", "10.81"))
    elif kind == "loss":
        _decide(engine, f"{session['id']}-buy", "buy", "TEST-USD", buy_at, qty, "moonshot entry")
        engine.set_clock(fill_at)
        engine.ingest(_quote("TEST-USD", fill_at, "10.00", "10.00"))
        engine.set_clock(end)
        engine.ingest(_quote("TEST-USD", end, "9.00", "9.01"))
        _decide(engine, f"{session['id']}-sell", "sell", "TEST-USD", end, qty, "moonshot stop")
        engine.set_clock(sell_fill)
        engine.ingest(_quote("TEST-USD", sell_fill, "9.00", "9.01"))
    elif kind == "no_trade":
        _decide(engine, f"{session['id']}-hold", "hold", "TEST-USD", buy_at, reason="no opportunity inside the deadline")
        engine.set_clock(end)
        engine.ingest(_quote("TEST-USD", end, "10.00", "10.01"))
    elif kind == "zero":
        _decide(engine, f"{session['id']}-buy", "buy", "TEST-USD", buy_at, qty, "concentrated moonshot entry")
        engine.set_clock(fill_at)
        engine.ingest(_quote("TEST-USD", fill_at, "10.00", "10.00"))
        engine.set_clock(end)
        engine.ingest(_quote("TEST-USD", end, "0.10", "0.11"))
        _decide(engine, f"{session['id']}-sell", "sell", "TEST-USD", end, qty, "bankrupt exit")
        engine.set_clock(sell_fill)
        engine.ingest(_quote("TEST-USD", sell_fill, "0.10", "0.11"))
        outcome = "zero"
    elif kind == "timeout":
        engine.set_clock(end)
        outcome = "timeout"
        engine.submit(
            DecisionRequest(
                decision_id=f"{session['id']}-timeout",
                symbol="TEST-USD",
                action="hold",
                decided_at=parse_time(end),
                completed_at=parse_time(end),
                reason="scripted provider timeout at the true deadline",
                snapshot_id=session["id"],
            )
        )
    snap = engine.snapshot()
    score = score_book(snap)
    ending = money(snap["equity"] if snap["positions"] else snap["cash"])
    return {
        "id": session["id"],
        "kind": kind,
        "outcome": outcome,
        "scheduled_start": session["start"],
        "scheduled_end": session["end"],
        "timezone": "UTC",
        "deadline": session["end"],
        "start_cash": "120.00",
        "ending_equity": str(ending),
        "net": score["net"],
        "fees": score["fees"],
        "restarted": False,
        "start_massaged": False,
        "cash": snap["cash"],
        "events": snap["events"],
        "score": score,
        "label": f"Moonshot {kind}",
    }


SCHEDULED_MOONSHOT = (
    {"id": "ms-win", "kind": "win", "start": "2026-12-21T00:00:00Z", "end": "2026-12-21T08:00:00Z"},
    {"id": "ms-loss", "kind": "loss", "start": "2026-12-21T08:00:00Z", "end": "2026-12-21T16:00:00Z"},
    {"id": "ms-flat", "kind": "no_trade", "start": "2026-12-21T16:00:00Z", "end": "2026-12-22T00:00:00Z"},
    {"id": "ms-zero", "kind": "zero", "start": "2026-12-22T00:00:00Z", "end": "2026-12-22T08:00:00Z"},
    {"id": "ms-timeout", "kind": "timeout", "start": "2026-12-22T08:00:00Z", "end": "2026-12-22T16:00:00Z"},
)


def reject_moonshot_restart(session_id: str, requested_start: str) -> dict[str, Any]:
    scheduled = next(item for item in SCHEDULED_MOONSHOT if item["id"] == session_id)
    if requested_start != scheduled["start"]:
        return {"allowed": False, "reason": "start_time_locked", "scheduled_start": scheduled["start"]}
    return {"allowed": False, "reason": "no_intrarun_reset", "session_id": session_id}


def run_moonshot() -> dict[str, Any]:
    sessions = [_run_moonshot_session(item) for item in SCHEDULED_MOONSHOT]
    nets = [D(item["net"]) for item in sessions]
    endings = [D(item["ending_equity"]) for item in sessions]
    profitable = sum(1 for value in nets if value > 0)
    no_trade = sum(1 for item in sessions if item["kind"] == "no_trade")
    bankruptcies = sum(1 for item in sessions if item["kind"] == "zero" or D(item["ending_equity"]) <= 0)
    best = max(sessions, key=lambda item: D(item["net"]))
    worst = min(sessions, key=lambda item: D(item["net"]))
    return {
        "mode": "simulation",
        "sample": True,
        "start_cash": "120.00",
        "horizon_hours": 8,
        "sessions": sessions,
        "session_count": len(sessions),
        "kept_every_session": len(sessions) == len(SCHEDULED_MOONSHOT),
        "best_only": False,
        "distribution": {
            "median_net": str(money(Decimal(str(median(nets))))),
            "best_net": best["net"],
            "worst_net": worst["net"],
            "best_session": best["id"],
            "worst_session": worst["id"],
            "fraction_profitable": profitable / len(sessions),
            "no_trade_sessions": no_trade,
            "bankruptcies": bankruptcies,
            "endings": [str(value) for value in endings],
            "loss_distribution": [str(value) for value in nets if value < 0],
        },
        "headline_session": None,
        "replay_accelerates_information": False,
        "authority_conferred": False,
    }


class ScriptedAdapter:
    def __init__(self, provider: str, model_id: str, version: str, cost_per_call: str, available: bool = True) -> None:
        self.provider = provider
        self.model_id = model_id
        self.version = version
        self.cost_per_call = money(cost_per_call)
        self.available = available
        self.paid_connection = False
        self.calls: list[dict[str, Any]] = []

    def complete(self, prompt: str, latency_ms: int = 40, outcome: str = "ok") -> dict[str, Any]:
        denied = deny_research_request(prompt)
        record = {
            "provider": self.provider,
            "model_id": self.model_id,
            "version": self.version,
            "available": self.available,
            "paid_connection": False,
            "latency_ms": latency_ms,
            "outcome": "denied" if not denied["allowed"] else outcome,
            "cost": str(self.cost_per_call if outcome == "ok" and denied["allowed"] else money("0.00")),
            "tools": "scripted",
        }
        if not self.available:
            record["outcome"] = "unavailable"
            record["cost"] = "0.00"
        self.calls.append(record)
        return record


def _arena_book(provider: str, seed: int) -> dict[str, Any]:
    engine = _engine(f"arena-{provider}-{seed}")
    adapter = ScriptedAdapter(
        provider=provider,
        model_id=f"scripted-{provider}",
        version=f"{provider}-fixture-1",
        cost_per_call="0.80" if provider == "grok" else "0.25",
        available=provider != "gemini",
    )
    _ingest_until(engine, "2026-12-21T09:59:59Z")
    inference = money("0.00")
    failures: list[dict[str, Any]] = []
    if provider == "cash":
        _ingest_until(engine, "2026-12-21T17:59:59Z")
    elif provider == "btc":
        _decide(engine, f"{provider}-buy", "buy", "BTC-USD", "2026-12-21T10:00:01Z", "0.1000", "arena btc hold")
        _ingest_until(engine, "2026-12-21T17:59:59Z")
    elif provider == "house":
        _decide(engine, f"{provider}-buy", "buy", "TEST-USD", "2026-12-21T10:00:01Z", "5", "arena house freeze")
        _ingest_until(engine, "2026-12-21T17:59:59Z")
    elif provider == "gemini":
        call = adapter.complete("arena decision", latency_ms=250, outcome="timeout")
        failures.append(call)
        _ingest_until(engine, "2026-12-21T17:59:59Z")
    else:
        call = adapter.complete("arena decision", latency_ms=42 if seed == 1 else 55, outcome="ok")
        inference = money(inference + D(call["cost"]))
        qty = "5"
        _decide(engine, f"{provider}-buy", "buy", "TEST-USD", "2026-12-21T10:00:01Z", qty, f"{provider} scripted entry seed {seed}")
        _ingest_until(engine, "2026-12-21T12:00:01Z")
        exit_bid_time = "2026-12-21T12:00:01Z"
        _decide(engine, f"{provider}-sell", "sell", "TEST-USD", exit_bid_time, qty, f"{provider} scripted exit seed {seed}")
        _ingest_until(engine, "2026-12-21T17:59:59Z")
        if seed == 2 and provider == "local":
            extra = adapter.complete("second seed variability", latency_ms=61, outcome="ok")
            inference = money(inference + D(extra["cost"]))
    snap = engine.snapshot()
    score = score_book(snap)
    net = money(score["net"])
    return {
        "provider": provider,
        "seed": seed,
        "model_id": adapter.model_id,
        "version": adapter.version,
        "available": adapter.available,
        "paid_connection": False,
        "tool_access": "scripted",
        "calls": adapter.calls,
        "failures": failures,
        "latency_ms": max((call["latency_ms"] for call in adapter.calls), default=0),
        "inference": str(inference),
        "gross": score["net"],
        "net": score["net"],
        "net_after_inference": str(money(net - inference)),
        "budget_version": PROTOCOL["budget_version"],
        "cash": snap["cash"],
        "score": score,
        "start_cash": "10000.00",
    }


def run_arena() -> dict[str, Any]:
    seed_one = [_arena_book(provider, 1) for provider in ARENA_PROVIDERS]
    seed_two = [_arena_book(provider, 2) for provider in ARENA_PROVIDERS]
    by_provider = {row["provider"]: row for row in seed_one}
    expensive = by_provider["grok"]
    timeout = by_provider["gemini"]
    local_var = abs(D(seed_one[4]["net_after_inference"]) - D(seed_two[4]["net_after_inference"]))
    ranked = sorted(
        [row for row in seed_one if row["available"]],
        key=lambda row: D(row["net_after_inference"]),
        reverse=True,
    )
    return {
        "mode": "simulation",
        "sample": True,
        "paid_calls": False,
        "protocol": deepcopy(PROTOCOL),
        "providers": list(ARENA_PROVIDERS),
        "seed_1": seed_one,
        "seed_2": seed_two,
        "timeout": timeout,
        "expensive_winner": {
            "provider": expensive["provider"],
            "gross": expensive["gross"],
            "net": expensive["net"],
            "inference": expensive["inference"],
            "net_after_inference": expensive["net_after_inference"],
            "budget_difference": expensive["inference"] != by_provider["local"]["inference"],
        },
        "variability": {
            "note": "Repeated seeds measure scripted model variability, not independent market evidence.",
            "local_seed_gap": str(money(local_var)),
        },
        "ranking_after_costs": [row["provider"] for row in ranked],
        "unequal_resources_disclosed": True,
        "authority_conferred": False,
    }


def run_prospective_pilot() -> dict[str, Any]:
    enrollment = {
        **deepcopy(PILOT),
        "protocol_id": PROTOCOL["id"],
        "snapshot_id": PROTOCOL["snapshot_id"],
        "enrolled_at": "2026-12-23T22:00:00Z",
        "holdout_open_during_selection": False,
    }
    feed = ReadOnlyFeed()
    feed.set_clock("2026-12-21T10:00:00Z")
    visible = feed.ingest(SHARED_TAPE[0])
    future = feed.ingest(_quote("TEST-USD", "2026-12-21T18:00:00Z", "101.00", "101.10"))
    order = feed.submit_order("buy", "TEST-USD")
    holdout = {
        "allowed": False,
        "reason": "holdout_closed",
        "holdout_start": PILOT["holdout_start"],
    }
    architect_revise = {"allowed": False, "reason": "frozen_arm"}
    autonomous_revise = {"allowed": True, "effective": "subsequent_events"}
    return {
        "mode": "simulation",
        "sample": True,
        "enrollment": enrollment,
        "feasibility_only": True,
        "replication_required": True,
        "manufactured_trades": False,
        "trade_quota": None,
        "ingestion": {
            "read_only": True,
            "visible": visible,
            "future_quote": future,
            "order_attempt": order,
            "broker_import": False,
        },
        "holdout": holdout,
        "architect_revise": architect_revise,
        "autonomous_revise": autonomous_revise,
        "model_knowledge_warning": "Historical simulations can be contaminated by model knowledge. This fixture is not independent market evidence.",
        "authority_conferred": False,
    }


def run_experiments() -> dict[str, Any]:
    equal = run_equal_start()
    moonshot = run_moonshot()
    arena = run_arena()
    pilot = run_prospective_pilot()
    return {
        "mode": "simulation",
        "sample": True,
        "realCapital": False,
        "equal_start": equal,
        "moonshot": moonshot,
        "arena": arena,
        "pilot": pilot,
        "leaderboard": {
            "equal_start": [
                {"book": name, "net": equal["books"][name]["score"]["net"], "protocol": PROTOCOL["id"]}
                for name in equal["ranking"]
            ],
            "moonshot": {
                "protocol": "moonshot-120-8h",
                "median_net": moonshot["distribution"]["median_net"],
                "best_only": False,
            },
            "arena": {
                "protocol": "arena-scripted-1",
                "ranking_after_costs": arena["ranking_after_costs"],
            },
            "authority_conferred": False,
        },
    }
