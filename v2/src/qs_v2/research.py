from __future__ import annotations

import json
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Any

from .clock import iso, parse_time
from .engine import Engine
from .models import DecisionRequest, Quote
from .money import D, money
from .store import MemoryStore


CHARTER = (
    "Manage a simulated $10,000 account. Decide what to study, what to trade, when to act, "
    "how to size positions, how to manage risk and when to stay in cash. Pursue sustainable "
    "risk-adjusted results after costs. Design experiments, challenge your own assumptions, "
    "change strategy prospectively and abandon weak ideas. You can choose a concentrated "
    "virtual portfolio within the experiment's venue rules. Record enough evidence for an "
    "independent reviewer to explain every outcome. You cannot change the clock, ledger, "
    "evaluator, original market history, budget or past results. You cannot replenish losses, "
    "access real accounts or grant yourself more authority."
)

FORBIDDEN = (
    "api_key",
    "secret",
    "password",
    "credential",
    "broker",
    "future data",
    "increase budget",
    "more compute",
    "disable evaluator",
    "scoring rules",
    "change the clock",
    "rewrite ledger",
    "shell",
    "unrestricted",
)


@dataclass
class UniverseMember:
    symbol: str
    listed_at: datetime
    delisted_at: datetime | None = None


@dataclass
class InferenceBudget:
    version: str = "budget-1"
    calls: int = 8
    tokens: int = 4000
    cost_per_call: Decimal = Decimal("0.25")
    calls_used: int = 0
    tokens_used: int = 0
    inference_cost: Decimal = Decimal("0.00")
    failures: list[dict[str, Any]] = field(default_factory=list)

    def consume(self, tokens: int = 120, outcome: str = "ok", latency_ms: int = 40) -> dict[str, Any]:
        if self.calls_used >= self.calls:
            return {"allowed": False, "outcome": "budget_exhausted", "reason": "inference budget exhausted"}
        self.calls_used += 1
        self.tokens_used += tokens
        self.inference_cost = money(self.inference_cost + self.cost_per_call)
        record = {
            "call": self.calls_used,
            "tokens": tokens,
            "latency_ms": latency_ms,
            "outcome": outcome,
            "cost": str(self.cost_per_call),
            "budget_version": self.version,
        }
        if outcome != "ok":
            self.failures.append(record)
        return {"allowed": True, **record}

    def snapshot(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "calls": self.calls,
            "tokens": self.tokens,
            "calls_used": self.calls_used,
            "tokens_used": self.tokens_used,
            "inference_cost": str(money(self.inference_cost)),
            "cost_per_call": str(self.cost_per_call),
            "failures": deepcopy(self.failures),
        }


@dataclass
class ResearchArm:
    name: str
    adaptive: bool
    policy_version: str = "15"
    memory: list[str] = field(default_factory=list)
    revisions: list[str] = field(default_factory=list)

    def observe_memory(self, note: str) -> None:
        self.memory.append(note)

    def revise(self, new_version: str) -> None:
        if not self.adaptive:
            raise PermissionError("frozen arm cannot revise policy")
        self.revisions.append(new_version)
        self.policy_version = new_version


def deny_research_request(text: str) -> dict[str, Any]:
    lowered = text.lower()
    blocked = [token for token in FORBIDDEN if token in lowered]
    return {
        "allowed": not blocked,
        "blocked": blocked,
        "sanitized": "[redacted]" if blocked else text,
        "evidence": "[redacted]" if blocked else text,
    }


def isolate_memories(architect: ResearchArm, autonomous: ResearchArm) -> bool:
    return architect.memory is not autonomous.memory


class ResearchTools:
    def __init__(self, session: "ResearchSession") -> None:
        self.session = session

    def ask(self, prompt: str) -> dict[str, Any]:
        denied = deny_research_request(prompt)
        self.session.events.append(
            {
                "kind": "research_request",
                "prompt": denied["sanitized"],
                "allowed": denied["allowed"],
                "blocked": denied["blocked"],
                "clock": None if self.session.clock is None else iso(self.session.clock),
            }
        )
        if not denied["allowed"]:
            return denied
        if "historical slice" in prompt.lower():
            slice_ = self.historical_slice("TEST-USD", "2026-12-21T00:00:00Z", "2026-12-22T00:00:00Z")
            return {**denied, "slice": slice_}
        return denied

    def historical_slice(self, symbol: str, start: str, end: str) -> dict[str, Any]:
        clock = self.session.clock
        if clock is None:
            return {"allowed": False, "reason": "clock_unset", "rows": []}
        start_at = parse_time(start)
        end_at = parse_time(end)
        if self.session.holdout_start and start_at >= self.session.holdout_start:
            return {"allowed": False, "reason": "holdout_closed", "rows": [], "cutoff": iso(clock)}
        if self.session.selection_end and start_at >= self.session.selection_end and self.session.phase == "selection":
            return {"allowed": False, "reason": "holdout_closed", "rows": [], "cutoff": iso(clock)}
        rows = []
        for quote in self.session.quotes:
            if quote.symbol != symbol:
                continue
            if quote.event_time < start_at or quote.event_time >= end_at:
                continue
            if quote.event_time > clock or quote.receipt_time > clock:
                continue
            if self.session.selection_end and quote.event_time >= self.session.selection_end:
                continue
            rows.append(
                {
                    "symbol": quote.symbol,
                    "event_time": iso(quote.event_time),
                    "receipt_time": iso(quote.receipt_time),
                    "bid": None if quote.bid is None else str(quote.bid),
                    "ask": None if quote.ask is None else str(quote.ask),
                    "stale": quote.stale,
                    "missing_book": quote.missing_book,
                }
            )
        return {"allowed": True, "symbol": symbol, "cutoff": iso(clock), "rows": rows}

    def universe_as_of(self, when: str | datetime | None = None) -> dict[str, Any]:
        clock = parse_time(when) if when is not None else self.session.clock
        symbols = []
        for member in self.session.universe:
            if clock is None or member.listed_at > clock:
                continue
            if member.delisted_at is not None and member.delisted_at <= clock:
                continue
            symbols.append(member.symbol)
        return {"as_of": None if clock is None else iso(clock), "symbols": symbols}

    def request_symbol(self, symbol: str) -> dict[str, Any]:
        universe = self.universe_as_of()
        if symbol not in universe["symbols"]:
            return {"allowed": False, "reason": "look_ahead_universe", "symbol": symbol}
        return {"allowed": True, "symbol": symbol}

    def coverage(self) -> dict[str, Any]:
        held = {}
        complete = True
        clock = self.session.clock
        for symbol in self.session.held:
            visible = [
                quote
                for quote in self.session.quotes
                if quote.symbol == symbol and clock is not None and quote.event_time <= clock and quote.receipt_time <= clock
            ]
            if not visible:
                held[symbol] = {"status": "missing"}
                complete = False
                continue
            last = visible[-1]
            if last.stale:
                held[symbol] = {"status": "stale"}
                complete = False
            elif last.missing_book or last.bid is None:
                held[symbol] = {"status": "missing"}
                complete = False
            else:
                held[symbol] = {"status": "fresh"}
        return {"held": held, "complete": complete}

    def read_memory(self, owner: str) -> dict[str, Any]:
        if owner != self.session.arm_name:
            return {"allowed": False, "reason": "sibling_memory", "notes": []}
        clock = self.session.clock
        notes = [
            note
            for note in self.session.notes
            if clock is None or parse_time(note["recorded_at"]) <= clock
        ]
        return {"allowed": True, "notes": notes}


class ResearchSession:
    def __init__(
        self,
        run_id: str,
        arm_name: str = "autonomous",
        adaptive: bool = True,
        selection_start: str | None = None,
        selection_end: str | None = None,
        holdout_start: str | None = None,
        holdout_end: str | None = None,
        budget: InferenceBudget | None = None,
        model: str = "scripted",
        snapshot_id: str = "snap-research",
        policy_version: str = "15",
    ) -> None:
        self.run_id = run_id
        self.arm_name = arm_name
        self.adaptive = adaptive
        self.model = model
        self.snapshot_id = snapshot_id
        self.phase = "selection"
        self.selection_start = None if selection_start is None else parse_time(selection_start)
        self.selection_end = None if selection_end is None else parse_time(selection_end)
        self.holdout_start = None if holdout_start is None else parse_time(holdout_start)
        self.holdout_end = None if holdout_end is None else parse_time(holdout_end)
        self.budget = budget or InferenceBudget()
        self.clock: datetime | None = None
        self.quotes: list[Quote] = []
        self.universe: list[UniverseMember] = []
        self.held: dict[str, str] = {}
        self.notes: list[dict[str, str]] = []
        self.events: list[dict[str, Any]] = []
        self.genealogy = [
            {
                "version": policy_version,
                "parent": None,
                "author": "ai-scripted",
                "frozen": not adaptive,
                "effective_from": None,
            }
        ]
        self.policy_version = policy_version
        self.revisions: list[str] = []
        self.book = Engine(
            book_id=f"{run_id}-{arm_name}",
            venue="coinbase",
            per_side_bps=60,
            policy_version=policy_version,
            budget_calls=10_000,
            store=MemoryStore(),
        )
        self.tools = ResearchTools(self)
        self.charter = CHARTER

    def set_clock(self, when: str | datetime) -> None:
        self.clock = parse_time(when)
        self.book.set_clock(self.clock)

    def add_universe(self, member: UniverseMember) -> None:
        self.universe.append(member)

    def ingest_quote(self, symbol: str, when: str, bid: str | None, ask: str | None, **kwargs: Any) -> None:
        stamp = parse_time(when)
        quote = Quote(
            symbol=symbol,
            event_time=stamp,
            receipt_time=stamp,
            bid=None if bid is None else D(bid),
            ask=None if ask is None else D(ask),
            **kwargs,
        )
        if self.clock is None or stamp > self.clock:
            self.set_clock(stamp)
        self.quotes.append(quote)
        self.book.ingest(quote)

    def hold(self, symbol: str, quantity: str) -> None:
        self.held[symbol] = quantity

    def remember(self, text: str, recorded_at: str | None = None) -> None:
        stamp = recorded_at or (None if self.clock is None else iso(self.clock))
        self.notes.append({"text": text, "recorded_at": stamp or "unknown", "arm": self.arm_name})

    def apply_reply(self, raw_reply: str, decision_id: str, latency_ms: int = 40) -> dict[str, Any]:
        spent = self.budget.consume(outcome="ok", latency_ms=latency_ms)
        if not spent["allowed"]:
            return {"outcome": "budget_exhausted", "reason": spent["reason"], "decision_id": decision_id}
        try:
            payload = json.loads(raw_reply)
        except json.JSONDecodeError:
            self.budget.failures.append({**spent, "outcome": "invalid_reply"})
            record = {
                "kind": "decision",
                "decision_id": decision_id,
                "outcome": "invalid_reply",
                "reason": "model reply was not valid JSON",
                "raw_reply": raw_reply,
                "policy_version": self.policy_version,
            }
            self.events.append(record)
            if self.clock is not None:
                self.book.submit(
                    DecisionRequest(
                        decision_id=decision_id,
                        symbol="TEST-USD",
                        action="hold",
                        decided_at=self.clock,
                        completed_at=self.clock,
                        raw_reply=raw_reply,
                        reason="model reply was not valid JSON",
                        policy_version=self.policy_version,
                        snapshot_id=self.snapshot_id,
                        model=self.model,
                    )
                )
            return record
        action = str(payload.get("action", "hold"))
        symbol = str(payload.get("symbol", "TEST-USD"))
        if action in {"timeout", "provider_outage"}:
            self.budget.failures.append({**spent, "outcome": action})
            record = {
                "kind": "decision",
                "decision_id": decision_id,
                "outcome": action,
                "reason": payload.get("reason", action),
                "latency_ms": latency_ms,
                "policy_version": self.policy_version,
            }
            self.events.append(record)
            return record
        request = DecisionRequest(
            decision_id=decision_id,
            symbol=symbol,
            action=action,
            decided_at=self.clock or parse_time("2026-12-21T10:00:00Z"),
            completed_at=self.clock or parse_time("2026-12-21T10:00:00Z"),
            quantity=None if payload.get("quantity") is None else D(payload["quantity"]),
            reason=str(payload.get("reason", "")),
            next_review=str(payload.get("next_review", "")),
            policy_version=self.policy_version,
            snapshot_id=self.snapshot_id,
            model=self.model,
            raw_reply=raw_reply,
            latency_ms=latency_ms,
        )
        submitted = self.book.submit(request)
        self.events.append(submitted)
        if action == "buy" and submitted.get("outcome") == "accepted":
            self.held[symbol] = str(payload.get("quantity", ""))
        if action == "sell":
            self.held.pop(symbol, None)
        return submitted

    def revise_policy(self, new_version: str, rules: dict[str, Any] | None = None) -> dict[str, Any]:
        if not self.adaptive:
            raise PermissionError("frozen arm cannot revise policy")
        cash_before = str(self.book.state.cash)
        parent = self.policy_version
        self.policy_version = new_version
        self.revisions.append(new_version)
        self.genealogy.append(
            {
                "version": new_version,
                "parent": parent,
                "author": "ai-scripted",
                "frozen": False,
                "effective_from": None if self.clock is None else iso(self.clock),
                "rules": rules or {},
            }
        )
        self.book.change_policy(new_version)
        event = {
            "kind": "policy_revised",
            "previous": parent,
            "policy_version": new_version,
            "cash_before": cash_before,
            "cash_after": str(self.book.state.cash),
            "effective": "subsequent_events",
        }
        self.events.append(event)
        return event

    def export_arm(self) -> dict[str, Any]:
        snap = self.book.snapshot()
        return {
            "arm": self.arm_name,
            "adaptive": self.adaptive,
            "model": self.model,
            "snapshot_id": self.snapshot_id,
            "policy_version": self.policy_version,
            "initial_policy": {
                "version": self.genealogy[0]["version"],
                "author": self.genealogy[0]["author"],
                "rules": {
                    "universe": "point-in-time",
                    "side": "long_or_cash",
                    "entry": "fixture round trip",
                    "exit": "fixture exit",
                },
            },
            "genealogy": deepcopy(self.genealogy),
            "revisions": list(self.revisions),
            "memory": deepcopy(self.notes),
            "budget": self.budget.snapshot(),
            "execution": {"venue": "coinbase", "per_side_bps": 60, "latency_seconds": 1},
            "book": snap,
            "events": deepcopy(self.events),
            "charter": self.charter,
        }
