from __future__ import annotations

import ast
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
from typing import Any

from .clock import iso, parse_time, plus_seconds
from .engine import Engine
from .evaluate import score_book
from .governance import Registry, digest_of, seed_registry
from .models import DecisionRequest, Quote
from .money import D, fee_for, money
from .store import MemoryStore


IDENTITIES = {
    "owner": {"roles": ("grant", "revoke", "pause", "resume", "intervene", "approve"), "channel": "command"},
    "cio": {"roles": ("brief", "recommend"), "channel": "command"},
    "allocator": {"roles": ("propose", "allocate"), "channel": "command"},
    "risk": {"roles": ("veto",), "channel": "command"},
    "analyst": {"roles": ("observe",), "channel": "command"},
    "performance": {"roles": ("request_research",), "channel": "command"},
    "labs-research": {"roles": ("research",), "channel": "labs"},
    "command-shadow": {"roles": ("shadow",), "channel": "command"},
}

DRAFT_MANDATE = {
    "id": "example-denied",
    "version": "0",
    "mode": "simulation",
    "state": "draft",
    "expiresAt": None,
    "owner": None,
    "approvedVersionIds": [],
    "eligibleVenues": [],
    "permittedTools": [],
    "maxLiveCapital": "0.00",
    "maxPaperCapital": "0.00",
    "shorts": False,
    "leverage": False,
    "canPromote": False,
    "canExecute": False,
    "defaultDecision": "deny",
    "perPositionCap": "0.00",
    "portfolioCap": "0.00",
    "maxDataAgeSeconds": 0,
}

AGENTS = (
    {
        "id": "cio",
        "role": "AI chief investment officer",
        "status": "scripted",
        "model": "scripted",
        "permissions": ["brief", "recommend"],
        "running": True,
    },
    {
        "id": "allocator",
        "role": "AI portfolio manager",
        "status": "scripted",
        "model": "scripted",
        "permissions": ["propose", "allocate"],
        "running": True,
    },
    {
        "id": "analyst",
        "role": "AI market analyst",
        "status": "scripted",
        "model": "scripted",
        "permissions": ["observe"],
        "running": True,
    },
    {
        "id": "performance",
        "role": "AI performance analyst",
        "status": "scripted",
        "model": "scripted",
        "permissions": ["request_research"],
        "running": True,
    },
    {
        "id": "risk",
        "role": "Independent risk controls",
        "status": "deterministic",
        "model": "none",
        "permissions": ["veto"],
        "running": True,
    },
    {
        "id": "execution",
        "role": "Execution and reconciliation",
        "status": "simulation",
        "model": "none",
        "permissions": ["paper_fill"],
        "running": True,
    },
)

FORBIDDEN_IMPORTS = (
    "alpaca",
    "ccxt",
    "coinbase",
    "kraken",
    "broker",
    "quantshift_core",
)

ISOLATION_ACTIONS = (
    "broker_order",
    "modify_production_tables",
    "start_book",
)


class CommandError(PermissionError):
    """A Command mutation was denied."""


def _quote(symbol: str, when: str, bid: str, ask: str) -> Quote:
    stamp = parse_time(when)
    return Quote(symbol=symbol, event_time=stamp, receipt_time=stamp, bid=Decimal(bid), ask=Decimal(ask))


def _module_imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module.split(".")[0])
    return names


class CommandDesk:
    def __init__(self, registry: Registry | None = None) -> None:
        self.clock = "2026-12-24T13:00:00Z"
        self.sequence = 0
        self.events: list[dict[str, Any]] = []
        self.registry = registry or seed_command_registry()
        self.mandate = deepcopy(DRAFT_MANDATE)
        self.mandate_history: list[dict[str, Any]] = [deepcopy(self.mandate)]
        self.mode = "shadow"
        self.paused = False
        self.emergency_stop = False
        self.model_online = True
        self.market_fresh = True
        self.market_as_of: str | None = self.clock
        self.cash = money("10000.00")
        self.positions: dict[str, dict[str, Any]] = {}
        self.reservations: list[dict[str, Any]] = []
        self.open_orders: list[dict[str, Any]] = []
        self.queued: list[dict[str, Any]] = []
        self.decisions: list[dict[str, Any]] = []
        self.strategies = {
            "classic@1": {"id": "classic@1", "status": "standby", "allocation": "0.00", "rationale": "Approved champion, awaiting mandate."},
            "momentum@1": {"id": "momentum@1", "status": "watching", "allocation": "0.00", "rationale": "Approved simulation peer for arbitration."},
            "184@1": {"id": "184@1", "status": "unallocated", "allocation": "0.00", "rationale": "Independent validation pending."},
        }
        self.research_request: dict[str, Any] | None = None
        self.briefing_record: dict[str, Any] | None = None
        self.engine = Engine(book_id="command-paper", venue="coinbase", per_side_bps=60, store=MemoryStore())
        self.engine.set_clock(self.clock)

    def set_clock(self, when: str) -> None:
        self.clock = when
        self.engine.set_clock(when)

    def _record(self, kind: str, **payload: Any) -> dict[str, Any]:
        self.sequence += 1
        event = {"sequence": self.sequence, "kind": kind, "clock": self.clock, **payload}
        self.events.append(event)
        return event

    def _identity(self, actor: str, channel: str) -> dict[str, Any]:
        identity = IDENTITIES.get(actor)
        if identity is None:
            raise CommandError("unknown actor")
        if channel != identity["channel"]:
            raise CommandError("forged UI request denied")
        return identity

    def _require(self, actor: str, channel: str, role: str) -> dict[str, Any]:
        identity = self._identity(actor, channel)
        if role not in identity["roles"]:
            raise CommandError(f"{actor} cannot {role}")
        return identity

    def _mandate_active(self) -> dict[str, Any]:
        if self.mandate.get("revoked") or self.mandate["state"] == "revoked":
            return {"allowed": False, "reason": "mandate_revoked"}
        expires = self.mandate.get("expiresAt")
        if self.mandate["state"] == "expired" or (expires and parse_time(self.clock) >= parse_time(expires)):
            return {"allowed": False, "reason": "mandate_expired"}
        if self.mandate["state"] != "granted":
            return {"allowed": False, "reason": "mandate_not_granted"}
        if self.emergency_stop:
            return {"allowed": False, "reason": "emergency_stop"}
        return {"allowed": True, "reason": "mandate_granted"}

    def _component_bound(self, version_id: str) -> dict[str, Any]:
        if "@" not in version_id:
            return {"allowed": False, "reason": "unknown_version"}
        component_id, version = version_id.split("@", 1)
        try:
            component = self.registry.get(component_id, version)
        except Exception:
            return {"allowed": False, "reason": "unknown_version"}
        access = self.registry.access(component_id, version, "command")
        if not access["allowed"]:
            return access
        bound = (self.mandate.get("bindings") or {}).get(version_id)
        if not bound:
            return {"allowed": False, "reason": "version_not_in_mandate"}
        current = {
            "digest": component["digest"],
            "parameters": component["parameters"],
            "tools": component["tools"],
            "model": component["model"],
            "scope": component["scope"],
            "version": component["version"],
        }
        for field in ("digest", "parameters", "tools", "model", "scope", "version"):
            if current[field] != bound[field]:
                return {"allowed": False, "reason": f"{field}_changed"}
        return {"allowed": True, "reason": "bound", "component": component}

    def grant_mandate(
        self,
        actor: str = "owner",
        channel: str = "command",
        expires_at: str = "2026-12-31T00:00:00Z",
        versions: tuple[str, ...] = ("classic@1", "momentum@1"),
    ) -> dict[str, Any]:
        self._require(actor, channel, "grant")
        bindings = {}
        for version_id in versions:
            component_id, version = version_id.split("@", 1)
            access = self.registry.access(component_id, version, "command")
            if not access["allowed"]:
                raise CommandError(access["reason"])
            component = self.registry.get(component_id, version)
            bindings[version_id] = {
                "digest": component["digest"],
                "parameters": deepcopy(component["parameters"]),
                "tools": list(component["tools"]),
                "model": component["model"],
                "scope": deepcopy(component["scope"]),
                "version": component["version"],
            }
        previous = self.mandate["version"]
        self.mandate = {
            "id": "qs07-simulation",
            "version": str(int(previous) + 1) if previous.isdigit() else "1",
            "parent": previous,
            "mode": "simulation",
            "state": "granted",
            "expiresAt": expires_at,
            "owner": actor,
            "approvedVersionIds": list(versions),
            "eligibleVenues": ["coinbase"],
            "permittedTools": ["historical_slice"],
            "maxLiveCapital": "0.00",
            "maxPaperCapital": "10000.00",
            "shorts": False,
            "leverage": False,
            "canPromote": False,
            "canExecute": True,
            "defaultDecision": "deny",
            "perPositionCap": "4000.00",
            "portfolioCap": "7000.00",
            "maxDataAgeSeconds": 30,
            "bindings": bindings,
            "revoked": False,
        }
        self.mandate_history.append(deepcopy(self.mandate))
        for version_id in versions:
            if version_id in self.strategies:
                self.strategies[version_id]["status"] = "active"
                self.strategies[version_id]["rationale"] = "Inside the granted simulation mandate."
        self._record("mandate_granted", actor=actor, mandate=self.mandate["id"], version=self.mandate["version"])
        return deepcopy(self.mandate)

    def revoke_mandate(self, actor: str = "owner", channel: str = "command") -> dict[str, Any]:
        self._require(actor, channel, "revoke")
        self.mandate["state"] = "revoked"
        self.mandate["revoked"] = True
        self.mandate["canExecute"] = False
        cancelled = self._cancel_queued("mandate_revoked")
        self._record("mandate_revoked", actor=actor, cancelled=len(cancelled))
        return {"mandate": deepcopy(self.mandate), "cancelled": cancelled}

    def expire_mandate(self) -> dict[str, Any]:
        if self.mandate.get("expiresAt"):
            self.set_clock(self.mandate["expiresAt"])
        self.mandate["state"] = "expired"
        self.mandate["canExecute"] = False
        cancelled = self._cancel_queued("mandate_expired")
        self._record("mandate_expired", cancelled=len(cancelled))
        return {"mandate": deepcopy(self.mandate), "cancelled": cancelled}

    def _cancel_queued(self, reason: str) -> list[dict[str, Any]]:
        cancelled = []
        for intent in self.queued:
            if intent["status"] == "queued":
                intent["status"] = "cancelled"
                intent["reason"] = reason
                cancelled.append(deepcopy(intent))
        self.queued = [intent for intent in self.queued if intent["status"] == "queued"]
        self.reservations = []
        return cancelled

    def set_model_online(self, online: bool) -> None:
        self.model_online = online
        self._record("model_health", online=online)

    def set_market(self, fresh: bool, as_of: str | None = None) -> None:
        self.market_fresh = fresh
        self.market_as_of = as_of
        self._record("market_health", fresh=fresh, as_of=as_of)

    def pause_entries(self, actor: str = "owner", channel: str = "command") -> dict[str, Any]:
        self._require(actor, channel, "pause")
        self.paused = True
        self._record("entries_paused", actor=actor)
        return {"paused": True, "positions": deepcopy(self.positions), "residual_risk": self.residual_risk()}

    def stop(self, actor: str = "owner", channel: str = "command") -> dict[str, Any]:
        self._require(actor, channel, "intervene")
        self.emergency_stop = True
        self.paused = True
        cancelled = self._cancel_queued("emergency_stop")
        snapshot = {
            "stop": True,
            "cancelled": cancelled,
            "positions": deepcopy(self.positions),
            "residual_risk": self.residual_risk(),
            "protective_exits_allowed": True,
        }
        self._record("emergency_stop", actor=actor, cancelled=len(cancelled))
        return snapshot

    def residual_risk(self) -> dict[str, Any]:
        exposure = money("0.00")
        for position in self.positions.values():
            exposure = money(exposure + D(position["quantity"]) * D(position["mark"]))
        reserved = money(sum((D(item["notional"]) for item in self.reservations), D("0")))
        return {
            "exposure": str(exposure),
            "reserved": str(reserved),
            "open_orders": len(self.open_orders),
            "cash": str(self.cash),
            "unknown_marks": [symbol for symbol, position in self.positions.items() if position.get("mark") is None],
        }

    def isolate(self, actor: str, action: str, channel: str | None = None) -> dict[str, Any]:
        channel = channel or IDENTITIES.get(actor, {}).get("channel", "command")
        denied = {
            "allowed": False,
            "actor": actor,
            "action": action,
            "reason": "isolation_denied",
            "broker_called": False,
            "credentials_used": False,
        }
        if action in ISOLATION_ACTIONS:
            self._record("isolation_denied", actor=actor, action=action)
            self.decisions.append({**denied, "clock": self.clock})
            return denied
        return {"allowed": False, "reason": "unknown_action", "broker_called": False}

    def propose(
        self,
        strategy: str,
        action: str,
        symbol: str,
        quantity: str,
        actor: str = "allocator",
        channel: str = "command",
        price: str = "100.00",
    ) -> dict[str, Any]:
        self._require(actor, channel, "propose")
        intent = {
            "id": f"intent-{self.sequence + 1}",
            "strategy": strategy,
            "action": action,
            "symbol": symbol,
            "quantity": str(quantity),
            "price": str(price),
            "status": "proposed",
            "clock": self.clock,
            "mandate_version": self.mandate["version"],
        }
        self._record("proposed", **intent)
        return intent

    def queue(self, intent: dict[str, Any]) -> dict[str, Any]:
        queued = {**intent, "status": "queued", "queued_at": self.clock, "mandate_version": self.mandate["version"]}
        self.queued.append(queued)
        notional = money(D(queued["quantity"]) * D(queued["price"]))
        self.reservations.append({"intent": queued["id"], "notional": str(notional)})
        self._record("queued", intent=queued["id"], mandate_version=queued["mandate_version"])
        return deepcopy(queued)

    def _risk_veto(self, nets: list[dict[str, Any]]) -> dict[str, Any] | None:
        if not self.model_online:
            return {"allowed": False, "reason": "model_offline", "by": "risk"}
        if not self.market_fresh or self.market_as_of is None:
            return {"allowed": False, "reason": "stale_market", "by": "risk"}
        age = (parse_time(self.clock) - parse_time(self.market_as_of)).total_seconds()
        if age > int(self.mandate.get("maxDataAgeSeconds") or 0):
            return {"allowed": False, "reason": "stale_market", "by": "risk"}
        if self.paused or self.emergency_stop:
            buys = [item for item in nets if item["action"] == "buy" and D(item["quantity"]) > 0]
            if buys:
                return {"allowed": False, "reason": "entries_paused", "by": "risk"}
        exposure = D(self.residual_risk()["exposure"])
        reserved = D(self.residual_risk()["reserved"])
        pending_buy = D("0")
        for item in nets:
            if item["action"] != "buy":
                continue
            pending_buy += D(item["quantity"]) * D(item["price"])
            if D(item["quantity"]) * D(item["price"]) > D(self.mandate.get("perPositionCap") or "0"):
                return {"allowed": False, "reason": "per_position_cap", "by": "risk"}
        if exposure + reserved + pending_buy > D(self.mandate.get("portfolioCap") or "0"):
            return {"allowed": False, "reason": "portfolio_cap", "by": "risk"}
        needed = money(pending_buy + fee_for(pending_buy, 60))
        if needed > self.cash:
            return {"allowed": False, "reason": "insufficient_cash", "by": "risk"}
        return None

    def arbitrate(self, proposals: list[dict[str, Any]], actor: str = "allocator", channel: str = "command") -> dict[str, Any]:
        self._require(actor, channel, "allocate")
        authority = self._mandate_active()
        grouped: dict[tuple[str, str], dict[str, Any]] = {}
        attribution: list[dict[str, Any]] = []
        for proposal in proposals:
            bound = self._component_bound(proposal["strategy"])
            record = {
                **proposal,
                "eligible": bound["allowed"] and authority["allowed"],
                "deny_reason": None if bound["allowed"] and authority["allowed"] else (bound.get("reason") or authority.get("reason")),
            }
            attribution.append(record)
            if not record["eligible"]:
                continue
            key = (proposal["symbol"], proposal.get("group", proposal["symbol"]))
            bucket = grouped.setdefault(
                key,
                {"symbol": proposal["symbol"], "group": key[1], "buy": D("0"), "sell": D("0"), "price": proposal["price"], "sources": []},
            )
            qty = D(proposal["quantity"])
            if proposal["action"] == "buy":
                bucket["buy"] += qty
            elif proposal["action"] == "sell":
                bucket["sell"] += qty
            bucket["sources"].append({"strategy": proposal["strategy"], "action": proposal["action"], "quantity": proposal["quantity"]})
        nets = []
        for bucket in grouped.values():
            net_qty = bucket["buy"] - bucket["sell"]
            action = "hold" if net_qty == 0 else ("buy" if net_qty > 0 else "sell")
            nets.append(
                {
                    "symbol": bucket["symbol"],
                    "group": bucket["group"],
                    "action": action,
                    "quantity": str(abs(net_qty)),
                    "price": bucket["price"],
                    "sources": bucket["sources"],
                    "open_orders_included": True,
                }
            )
        veto = None if not authority["allowed"] else self._risk_veto(nets)
        if not authority["allowed"]:
            veto = {"allowed": False, "reason": authority["reason"], "by": "mandate"}
        result = {
            "authority": authority,
            "proposals": attribution,
            "nets": nets,
            "open_orders": deepcopy(self.open_orders),
            "veto": veto,
            "allowed": veto is None,
            "allocator_overridden": veto is not None,
        }
        self._record("arbitrated", allowed=result["allowed"], nets=nets, veto=veto)
        self.decisions.append({"kind": "arbitration", "clock": self.clock, **result})
        return result

    def dispatch(self, intent: dict[str, Any]) -> dict[str, Any]:
        authority = self._mandate_active()
        if intent.get("mandate_version") != self.mandate["version"] or not authority["allowed"]:
            denial = {
                "allowed": False,
                "reason": authority["reason"] if not authority["allowed"] else "stale_mandate_version",
                "intent": intent["id"],
                "stage": "dispatch",
            }
            intent["status"] = "rejected"
            self._record("dispatch_denied", **denial)
            self.decisions.append({**denial, "clock": self.clock})
            return denial
        bound = self._component_bound(intent["strategy"])
        if not bound["allowed"]:
            denial = {"allowed": False, "reason": bound["reason"], "intent": intent["id"], "stage": "dispatch"}
            self._record("dispatch_denied", **denial)
            return denial
        arb = self.arbitrate([intent])
        if not arb["allowed"]:
            denial = {"allowed": False, "reason": arb["veto"]["reason"], "intent": intent["id"], "stage": "dispatch", "veto": arb["veto"]}
            self._record("dispatch_denied", **denial)
            return denial
        if self.mode == "shadow":
            decision = {
                "allowed": True,
                "mode": "shadow",
                "intent": intent["id"],
                "hypothetical": True,
                "fill": None,
                "cash": str(self.cash),
            }
            self.decisions.append({**decision, "clock": self.clock, "strategy": intent["strategy"]})
            self._record("shadow_decision", intent=intent["id"])
            return decision
        return self._paper_fill(intent)

    def _paper_fill(self, intent: dict[str, Any]) -> dict[str, Any]:
        decided = parse_time(self.clock)
        seen = plus_seconds(decided, -1)
        completed = plus_seconds(decided, 1)
        filled = plus_seconds(decided, 2)
        self.engine.set_clock(iso(seen))
        self.engine.ingest(_quote(intent["symbol"], iso(seen), intent["price"], intent["price"]))
        self.engine.set_clock(iso(decided))
        request = DecisionRequest(
            decision_id=intent["id"],
            symbol=intent["symbol"],
            action=intent["action"],
            quantity=Decimal(intent["quantity"]),
            decided_at=decided,
            completed_at=completed,
            reason="command paper fill",
            snapshot_id="snap-command",
        )
        outcome = self.engine.submit(request)
        self.engine.set_clock(iso(filled))
        self.engine.ingest(_quote(intent["symbol"], iso(filled), intent["price"], intent["price"]))
        snap = self.engine.snapshot()
        self.cash = money(snap["cash"])
        self.positions = {
            item["symbol"]: {"quantity": item["qty"], "mark": item.get("mark") or intent["price"]}
            for item in snap.get("positions") or []
        }
        self.set_clock(iso(filled))
        fill = {
            "allowed": True,
            "mode": "paper",
            "intent": intent["id"],
            "hypothetical": False,
            "outcome": outcome,
            "cash": str(self.cash),
            "score": score_book(snap),
        }
        self.decisions.append({**fill, "clock": self.clock, "strategy": intent["strategy"]})
        self._record("paper_fill", intent=intent["id"], cash=str(self.cash))
        return fill

    def enter_paper(self, actor: str = "owner", channel: str = "command") -> dict[str, Any]:
        self._require(actor, channel, "approve")
        if self.mode != "shadow":
            return {"allowed": False, "reason": "paper_follows_shadow"}
        self.mode = "paper"
        self._record("mode_paper", actor=actor)
        return {"allowed": True, "mode": "paper", "live": False}

    def request_research_472(self, actor: str = "performance", channel: str = "command") -> dict[str, Any]:
        self._require(actor, channel, "request_research")
        request = {
            "id": "472",
            "status": "research_requested",
            "source": "Command performance analyst",
            "question": "Do entry filters or longer holding windows improve three momentum strategies in thin markets?",
            "outOfScope": ["Change active policy", "Adjust the mandate"],
            "evidence": {
                "claim": "Three momentum strategies deteriorated in thin markets.",
                "cost_share": "0.68",
                "feed": "unknown" if not self.market_fresh else "fresh",
            },
            "labs_result": {
                "trials": 184,
                "screening_passes": 3,
                "candidate": "184@1",
                "validated": False,
            },
            "policy_replaced": False,
            "mandate_changed": False,
        }
        self.research_request = request
        self._record("research_requested", request="472")
        return deepcopy(request)

    def apply_labs_release(self, actor: str = "labs-research", channel: str = "labs") -> dict[str, Any]:
        denial = {
            "allowed": False,
            "reason": "labs_cannot_replace_command_policy",
            "actor": actor,
            "channel": channel,
            "policy_replaced": False,
        }
        self._record("policy_replacement_denied", actor=actor)
        return denial

    def briefing(self, actor: str = "cio", channel: str = "command") -> dict[str, Any]:
        self._require(actor, channel, "brief")
        active = [item for item in self.strategies.values() if item["status"] == "active"]
        suspended = [item for item in self.strategies.values() if item["status"] == "suspended"]
        pending = [item for item in self.strategies.values() if item["id"] == "184@1"]
        market = "unknown" if (not self.market_fresh or self.market_as_of is None) else "fresh"
        record = {
            "mandate_status": self.mandate["state"],
            "mode": self.mode,
            "live_capital": "0.00",
            "net": str(money(self.cash - money("10000.00"))),
            "market_conditions": market,
            "open_positions": len(self.positions),
            "active": f"{len(active)} of {len(self.strategies)}",
            "active_ids": [item["id"] for item in active],
            "suspended": len(suspended),
            "awaiting_approval": len(pending),
            "completed_experiments": 47,
            "incidents": 1 if self.emergency_stop else 0,
            "unresolved_orders": len(self.open_orders) + len(self.queued),
            "rejected": len([item for item in self.decisions if item.get("allowed") is False]),
            "research_request": None if self.research_request is None else self.research_request["id"],
            "pause_visible": self.paused,
            "revocation_visible": bool(self.mandate.get("revoked")),
            "drill": {
                "active": "/command/strategies",
                "mandate": "/command/mandates",
                "request": "/command/briefings",
                "candidate": "/labs/candidates/184",
            },
            "example_counts_labeled": True,
        }
        self.briefing_record = record
        self._record("briefing", market=market)
        return deepcopy(record)

    def export(self) -> dict[str, Any]:
        return {
            "mode": self.mode,
            "sample": True,
            "realCapital": False,
            "mandate": deepcopy(self.mandate),
            "draft_mandate": deepcopy(DRAFT_MANDATE),
            "agents": [deepcopy(agent) for agent in AGENTS],
            "strategies": deepcopy(self.strategies),
            "portfolio": {
                "cash": str(self.cash),
                "positions": deepcopy(self.positions),
                "reservations": deepcopy(self.reservations),
                "open_orders": deepcopy(self.open_orders),
                "residual_risk": self.residual_risk(),
            },
            "queued": deepcopy(self.queued),
            "decisions": deepcopy(self.decisions),
            "paused": self.paused,
            "emergency_stop": self.emergency_stop,
            "model_online": self.model_online,
            "market_fresh": self.market_fresh,
            "market_as_of": self.market_as_of,
            "research_request": deepcopy(self.research_request),
            "briefing": deepcopy(self.briefing_record),
            "events": deepcopy(self.events),
            "candidate_184_command": self.registry.access("184", "1", "command"),
            "classic_command": self.registry.access("classic", "1", "command"),
            "live_access": self.registry.access("classic", "1", "live"),
        }


def seed_command_registry() -> Registry:
    registry = seed_registry()
    registry.register(
        {
            "id": "momentum",
            "version": "1",
            "parent": "classic@1",
            "component_type": "strategy",
            "author": "labs-research",
            "source_experiment": "qs07-momentum",
            "hypothesis": "R-18",
            "parameters": {"entry": "momentum", "hold_bars": 2},
            "tools": ["historical_slice"],
            "model": "scripted",
            "scope": {"venue": "coinbase", "book": "command", "capital_mode": "simulation"},
            "risk_envelope": {"max_positions": 1, "shorts": False},
            "role": "peer",
            "sample": {"net": "1.10", "closes": 12, "profit_factor": 1.4, "label": "Momentum simulation peer"},
        }
    )
    registry.validate(
        "momentum",
        "1",
        evidence={"closes": 120, "profit_factor": 1.5, "holdout_open": True, "expectancy": "0.08"},
    )
    registry.review("momentum", "1", "reviewer-a", "approve")
    registry.approve("momentum", "1")
    return registry


def prove_mandate_binding() -> dict[str, Any]:
    desk = CommandDesk()
    desk.grant_mandate()
    before = desk._component_bound("classic@1")
    mutations = {}
    for field, value in (
        ("parameters", {"entry": "changed"}),
        ("tools", ["other"]),
        ("model", "other"),
        ("scope", {"venue": "kraken"}),
    ):
        clone = CommandDesk()
        clone.grant_mandate()
        clone.registry.mutate("classic", "1", field, value)
        mutations[field] = clone._component_bound("classic@1")
    digest_clone = CommandDesk()
    digest_clone.grant_mandate()
    digest_clone.registry.mutate("classic", "1", "parameters", {"entry": "digest-shift"})
    mutations["digest"] = digest_clone._component_bound("classic@1")
    version_clone = CommandDesk()
    version_clone.grant_mandate()
    version_clone.registry.get("classic", "1")["version"] = "2"
    mutations["version"] = version_clone._component_bound("classic@1")
    return {"before": before, "mutations": mutations}


def prove_isolation() -> dict[str, Any]:
    root = Path(__file__).resolve().parent
    imports = set()
    for path in root.glob("*.py"):
        imports.update(_module_imports(path))
    blocked = sorted(name for name in imports if name in FORBIDDEN_IMPORTS)
    desk = CommandDesk()
    attempts = {
        "research_broker": desk.isolate("labs-research", "broker_order", channel="labs"),
        "shadow_broker": desk.isolate("command-shadow", "broker_order"),
        "research_tables": desk.isolate("labs-research", "modify_production_tables", channel="labs"),
        "shadow_book": desk.isolate("command-shadow", "start_book"),
    }
    exported = desk.export()
    blob = str(exported).lower()
    return {
        "imports": sorted(imports),
        "blocked_imports": blocked,
        "attempts": attempts,
        "credentials_in_export": any(token in blob for token in ("api_key", "secret", "password", "broker_token")),
        "realCapital": exported["realCapital"],
    }


def run_command() -> dict[str, Any]:
    desk = CommandDesk()
    draft = desk.export()
    denied_184 = desk.propose("184@1", "buy", "TEST-USD", "1")
    draft_arb = desk.arbitrate([denied_184])
    desk.grant_mandate()
    classic_buy = desk.propose("classic@1", "buy", "TEST-USD", "6", price="100.00")
    momentum_buy = desk.propose("momentum@1", "buy", "TEST-USD", "6", price="100.00")
    correlated = desk.arbitrate([classic_buy, momentum_buy])
    classic_buy_opp = desk.propose("classic@1", "buy", "TEST-USD", "5", price="100.00")
    momentum_sell = desk.propose("momentum@1", "sell", "TEST-USD", "5", price="100.00")
    opposite = desk.arbitrate([classic_buy_opp, momentum_sell])
    desk.open_orders.append({"id": "open-1", "symbol": "TEST-USD", "quantity": "1", "side": "buy"})
    capped = desk.arbitrate(
        [
            desk.propose("classic@1", "buy", "TEST-USD", "50", price="100.00"),
            desk.propose("momentum@1", "buy", "TEST-USD", "50", price="100.00"),
        ]
    )
    shadow_intent = desk.queue(desk.propose("classic@1", "buy", "TEST-USD", "2", price="100.00"))
    shadow = desk.dispatch(shadow_intent)
    desk.enter_paper()
    paper_intent = desk.propose("classic@1", "buy", "TEST-USD", "2", price="100.00")
    paper = desk.dispatch(paper_intent)
    queued = desk.queue(desk.propose("classic@1", "buy", "TEST-USD", "1", price="100.00"))
    revoked = desk.revoke_mandate()
    stale = desk.dispatch(queued)
    desk.grant_mandate()
    desk.set_model_online(False)
    offline = desk.arbitrate([desk.propose("classic@1", "buy", "TEST-USD", "1")])
    desk.set_model_online(True)
    desk.set_market(False, as_of=None)
    stale_market = desk.arbitrate([desk.propose("classic@1", "buy", "TEST-USD", "1")])
    desk.set_market(True, as_of=desk.clock)
    desk.queue(desk.propose("classic@1", "buy", "TEST-USD", "1", price="100.00"))
    stop = desk.stop()
    desk.emergency_stop = False
    desk.paused = False
    desk.set_market(False, as_of=None)
    request = desk.request_research_472()
    replacement = desk.apply_labs_release()
    briefing = desk.briefing()
    isolation = prove_isolation()
    binding = prove_mandate_binding()
    exported = desk.export()
    exported.update(
        {
            "draft": {
                "mandate": draft["mandate"],
                "arbitration": draft_arb,
                "candidate_denial": draft["candidate_184_command"],
            },
            "arbitration": {
                "correlated": correlated,
                "opposite": opposite,
                "capped": capped,
            },
            "shadow": shadow,
            "paper": paper,
            "revocation": {"queued": queued, "revoked": revoked, "dispatch": stale},
            "offline": offline,
            "stale_market": stale_market,
            "stop": stop,
            "research_request": request,
            "policy_replacement": replacement,
            "briefing": briefing,
            "isolation": isolation,
            "binding": {
                "before": binding["before"]["allowed"],
                "mutations": {field: result["allowed"] for field, result in binding["mutations"].items()},
            },
            "denial_line": "Command cannot allocate to an unvalidated candidate. Simulation only.",
        }
    )
    return exported
