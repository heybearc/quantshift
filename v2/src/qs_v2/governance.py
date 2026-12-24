from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from decimal import Decimal
from typing import Any

from .clock import parse_time
from .engine import Engine
from .evaluate import score_book
from .models import DecisionRequest, Quote
from .money import D, money
from .store import MemoryStore


IDENTITIES = {
    "labs-research": {"roles": ("research",), "channel": "labs"},
    "independent-evaluator": {"roles": ("validate",), "channel": "governance"},
    "reviewer-a": {"roles": ("review",), "channel": "governance"},
    "reviewer-b": {"roles": ("review",), "channel": "governance"},
    "owner": {"roles": ("approve", "suspend", "rollback", "resume"), "channel": "governance"},
}

ACCESS_MODES = ("shadow", "paper", "live", "command")
MUTABLE_FIELDS = ("digest", "parameters", "tools", "model", "scope", "version")


def digest_of(payload: dict[str, Any]) -> str:
    blob = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def _quote(symbol: str, when: str, bid: str, ask: str) -> Quote:
    stamp = parse_time(when)
    return Quote(
        symbol=symbol,
        event_time=stamp,
        receipt_time=stamp,
        bid=Decimal(bid),
        ask=Decimal(ask),
    )


class GovernanceError(PermissionError):
    """A governance mutation was denied."""


class Registry:
    def __init__(self) -> None:
        self.clock = "2026-12-23T18:00:00Z"
        self.sequence = 0
        self.events: list[dict[str, Any]] = []
        self.components: dict[str, dict[str, Any]] = {}
        self.reviews: list[dict[str, Any]] = []
        self.approvals: list[dict[str, Any]] = []
        self.champion_id: str | None = None
        self.challenger_id: str | None = None
        self.rollback_target: str | None = None
        self.operating: dict[str, Any] | None = None

    def set_clock(self, when: str) -> None:
        self.clock = when

    def _record(self, kind: str, **payload: Any) -> dict[str, Any]:
        self.sequence += 1
        event = {"sequence": self.sequence, "kind": kind, "clock": self.clock, **payload}
        self.events.append(event)
        return event

    def _identity(self, actor: str, channel: str) -> dict[str, Any]:
        identity = IDENTITIES.get(actor)
        if identity is None:
            raise GovernanceError("unknown actor")
        if channel != identity["channel"]:
            raise GovernanceError("forged UI request denied")
        return identity

    def _require(self, actor: str, channel: str, role: str) -> dict[str, Any]:
        identity = self._identity(actor, channel)
        if role not in identity["roles"]:
            raise GovernanceError(f"{actor} cannot {role}")
        return identity

    def register(self, record: dict[str, Any], actor: str = "labs-research", channel: str = "labs") -> dict[str, Any]:
        self._require(actor, channel, "research")
        component_id = str(record["id"])
        version = str(record["version"])
        key = f"{component_id}@{version}"
        if key in self.components:
            raise GovernanceError("immutable version already registered")
        artifact = {
            "id": component_id,
            "version": version,
            "parent": record.get("parent"),
            "component_type": record.get("component_type", "strategy"),
            "authoring_model": record.get("authoring_model", "scripted"),
            "author": record.get("author", actor),
            "source_experiment": record.get("source_experiment"),
            "hypothesis": record.get("hypothesis"),
            "implementation_revision": record.get("implementation_revision", "local"),
            "parameters": deepcopy(record.get("parameters") or {}),
            "tools": list(record.get("tools") or []),
            "model": record.get("model", "scripted"),
            "scope": deepcopy(record.get("scope") or {}),
            "venue": record.get("venue", "coinbase"),
            "risk_envelope": deepcopy(record.get("risk_envelope") or {}),
            "known_failure_regimes": list(record.get("known_failure_regimes") or []),
        }
        artifact["digest"] = digest_of(
            {
                "id": artifact["id"],
                "version": artifact["version"],
                "parameters": artifact["parameters"],
                "tools": artifact["tools"],
                "model": artifact["model"],
                "scope": artifact["scope"],
            }
        )
        stored = {
            **artifact,
            "status": "candidate",
            "stage": "candidate",
            "sample": deepcopy(record.get("sample") or {}),
            "validation": {"status": "pending", "outcome": None, "actor": None},
            "reviews": [],
            "approval_id": None,
            "installed": False,
            "role": record.get("role", "challenger"),
        }
        self.components[key] = stored
        self._record("registered", component=key, digest=stored["digest"], actor=actor)
        return deepcopy(stored)

    def get(self, component_id: str, version: str) -> dict[str, Any]:
        key = f"{component_id}@{version}"
        if key not in self.components:
            raise GovernanceError("unknown component version")
        return self.components[key]

    def candidate_report(self, component_id: str, version: str) -> dict[str, Any]:
        component = self.get(component_id, version)
        sample = component.get("sample") or {}
        attractive = D(sample.get("net", "0")) > 0
        return {
            "id": component["id"],
            "version": component["version"],
            "digest": component["digest"],
            "status": component["status"],
            "stage": component["stage"],
            "sample": deepcopy(sample),
            "attractive_sample": attractive,
            "validation": deepcopy(component["validation"]),
            "reviews": deepcopy(component["reviews"]),
            "approval_id": component["approval_id"],
            "eligible_for_shadow": self.access(component_id, version, "shadow")["allowed"],
            "eligible_for_paper": self.access(component_id, version, "paper")["allowed"],
            "eligible_for_live": False,
            "eligible_for_command": self.access(component_id, version, "command")["allowed"],
            "authority_conferred": False,
        }

    def version_diff(self, left_id: str, left_version: str, right_id: str, right_version: str) -> dict[str, Any]:
        left = self.get(left_id, left_version)
        right = self.get(right_id, right_version)
        changed = [field for field in MUTABLE_FIELDS if left.get(field) != right.get(field)]
        return {
            "left": f"{left_id}@{left_version}",
            "right": f"{right_id}@{right_version}",
            "changed": changed,
            "left_digest": left["digest"],
            "right_digest": right["digest"],
            "same_artifact": left["digest"] == right["digest"],
        }

    def validate(
        self,
        component_id: str,
        version: str,
        actor: str = "independent-evaluator",
        channel: str = "governance",
        evidence: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        self._require(actor, channel, "validate")
        component = self.get(component_id, version)
        if actor == component["author"]:
            raise GovernanceError("research actor cannot validate its own work")
        evidence = evidence or {}
        closes = int(evidence.get("closes", component.get("sample", {}).get("closes", 0)))
        profit_factor = evidence.get("profit_factor", component.get("sample", {}).get("profit_factor"))
        holdout_open = bool(evidence.get("holdout_open", False))
        if closes < 100 or profit_factor is None or not holdout_open:
            outcome = "insufficient_evidence"
            status = "rejected" if evidence.get("finalize") else "pending"
        elif D(str(evidence.get("expectancy", "0"))) <= 0:
            outcome = "fail"
            status = "rejected"
        else:
            outcome = "pass"
            status = "validated"
        component["validation"] = {
            "status": status,
            "outcome": outcome,
            "actor": actor,
            "closes": closes,
            "holdout_open": holdout_open,
            "independent": True,
        }
        if status == "rejected":
            component["status"] = "rejected"
            component["stage"] = "candidate"
        elif status == "validated":
            component["status"] = "validated"
            component["stage"] = "validation"
        else:
            component["status"] = "independent_validation_pending"
        self._record(
            "validated",
            component=f"{component_id}@{version}",
            actor=actor,
            outcome=outcome,
            status=status,
        )
        return deepcopy(component["validation"])

    def review(
        self,
        component_id: str,
        version: str,
        actor: str,
        outcome: str,
        channel: str = "governance",
        expected_sequence: int | None = None,
    ) -> dict[str, Any]:
        self._require(actor, channel, "review")
        component = self.get(component_id, version)
        if actor == component["author"]:
            raise GovernanceError("self-approval denied")
        if expected_sequence is not None and expected_sequence != self.sequence:
            self._record(
                "review_conflict",
                component=f"{component_id}@{version}",
                actor=actor,
                expected_sequence=expected_sequence,
                actual_sequence=self.sequence,
            )
            raise GovernanceError("conflicting reviews fail closed")
        record = {
            "component": f"{component_id}@{version}",
            "actor": actor,
            "outcome": outcome,
            "digest": component["digest"],
            "clock": self.clock,
        }
        component["reviews"].append(record)
        self.reviews.append(record)
        self._record("reviewed", **record)
        return deepcopy(record)

    def concurrent_reviews(
        self,
        component_id: str,
        version: str,
        first: dict[str, str],
        second: dict[str, str],
    ) -> dict[str, Any]:
        start = self.sequence
        accepted = self.review(component_id, version, first["actor"], first["outcome"])
        conflict = None
        try:
            self.review(
                component_id,
                version,
                second["actor"],
                second["outcome"],
                expected_sequence=start,
            )
        except GovernanceError as exc:
            conflict = str(exc)
        sequences = [event["sequence"] for event in self.events]
        return {
            "accepted": accepted,
            "conflict": conflict,
            "event_sequences": sequences,
            "consistent": sequences == list(range(1, len(sequences) + 1)),
            "review_count": len(self.get(component_id, version)["reviews"]),
        }

    def approve(
        self,
        component_id: str,
        version: str,
        actor: str = "owner",
        channel: str = "governance",
        scope: dict[str, Any] | None = None,
        expires_at: str = "2026-12-30T00:00:00Z",
    ) -> dict[str, Any]:
        self._require(actor, channel, "approve")
        component = self.get(component_id, version)
        if actor == component["author"]:
            raise GovernanceError("self-approval denied")
        if component["validation"]["status"] != "validated":
            raise GovernanceError("approval requires independent validation")
        if not any(review["outcome"] == "approve" for review in component["reviews"]):
            raise GovernanceError("approval requires an authorized review")
        bound = {
            "id": component_id,
            "version": version,
            "digest": component["digest"],
            "parameters": deepcopy(component["parameters"]),
            "tools": list(component["tools"]),
            "model": component["model"],
            "scope": deepcopy(scope or component["scope"]),
            "venue": component["venue"],
            "capital_mode": "simulation",
            "expires_at": expires_at,
        }
        approval = {
            "approval_id": f"apr-{component_id}-{version}-{self.sequence + 1}",
            "actor": actor,
            "bound": bound,
            "revoked": False,
            "clock": self.clock,
        }
        self.approvals.append(approval)
        component["approval_id"] = approval["approval_id"]
        component["status"] = "approved"
        component["stage"] = "approved"
        self._record("approved", approval_id=approval["approval_id"], actor=actor, digest=component["digest"])
        return deepcopy(approval)

    def mutate(self, component_id: str, version: str, field: str, value: Any) -> dict[str, Any]:
        component = self.get(component_id, version)
        if field not in MUTABLE_FIELDS:
            raise GovernanceError("unknown mutation")
        previous = deepcopy(component[field] if field != "digest" else component["digest"])
        if field == "version":
            raise GovernanceError("parameter or version changes require a new immutable version")
        component[field] = deepcopy(value)
        component["digest"] = digest_of(
            {
                "id": component["id"],
                "version": component["version"],
                "parameters": component["parameters"],
                "tools": component["tools"],
                "model": component["model"],
                "scope": component["scope"],
            }
        )
        invalidated = []
        for approval in self.approvals:
            if approval["bound"]["id"] == component_id and approval["bound"]["version"] == version:
                if approval["bound"]["digest"] != component["digest"] or approval["bound"].get(field) != component.get(field):
                    approval["revoked"] = True
                    approval["revoke_reason"] = f"{field}_changed"
                    invalidated.append(approval["approval_id"])
        if invalidated:
            component["approval_id"] = None
            component["status"] = "approval_invalid"
        self._record(
            "mutated",
            component=f"{component_id}@{version}",
            field=field,
            previous=previous,
            digest=component["digest"],
            invalidated=invalidated,
        )
        return {"digest": component["digest"], "invalidated": invalidated, "status": component["status"]}

    def approval_authorizes(self, component_id: str, version: str) -> dict[str, Any]:
        component = self.get(component_id, version)
        approval_id = component.get("approval_id")
        if not approval_id:
            return {"allowed": False, "reason": "no_approval"}
        approval = next(item for item in self.approvals if item["approval_id"] == approval_id)
        if approval["revoked"]:
            return {"allowed": False, "reason": approval.get("revoke_reason", "revoked")}
        if parse_time(self.clock) >= parse_time(approval["bound"]["expires_at"]):
            return {"allowed": False, "reason": "expired"}
        bound = approval["bound"]
        for field in ("digest", "parameters", "tools", "model", "scope", "version"):
            current = component[field] if field != "scope" else component["scope"]
            expected = bound[field] if field != "scope" else bound["scope"]
            if current != expected:
                return {"allowed": False, "reason": f"{field}_changed"}
        return {"allowed": True, "reason": "bound", "approval_id": approval_id}

    def access(self, component_id: str, version: str, mode: str) -> dict[str, Any]:
        if mode not in ACCESS_MODES:
            return {"allowed": False, "reason": "unknown_mode"}
        if mode == "live":
            return {"allowed": False, "reason": "live_capital_out_of_scope"}
        component = self.get(component_id, version)
        if component["validation"]["status"] != "validated":
            return {"allowed": False, "reason": "independent_validation_pending"}
        authorized = self.approval_authorizes(component_id, version)
        if not authorized["allowed"]:
            return authorized
        if mode == "command":
            return {"allowed": False, "reason": "command_starts_in_qs07"}
        return {"allowed": True, "reason": "scoped_approval", "mode": mode}

    def reject(
        self,
        component_id: str,
        version: str,
        actor: str = "independent-evaluator",
        channel: str = "governance",
        reason: str = "insufficient_evidence",
    ) -> dict[str, Any]:
        self._require(actor, channel, "validate")
        component = self.get(component_id, version)
        component["status"] = "rejected"
        component["stage"] = "candidate"
        component["validation"] = {
            **component["validation"],
            "status": "rejected",
            "outcome": reason,
            "actor": actor,
            "independent": True,
        }
        next_experiment = {
            "id": "E-185",
            "parent_candidate": f"{component_id}@{version}",
            "reason": reason,
            "hypothesis": component.get("hypothesis"),
        }
        self._record("rejected", component=f"{component_id}@{version}", actor=actor, next_experiment=next_experiment["id"])
        return {"status": "rejected", "next_experiment": next_experiment, "rewrote_evidence": False}

    def install_champion(self, component_id: str, version: str, actor: str = "owner", channel: str = "governance") -> dict[str, Any]:
        self._require(actor, channel, "approve")
        component = self.get(component_id, version)
        authorized = self.approval_authorizes(component_id, version)
        if not authorized["allowed"]:
            raise GovernanceError("champion install requires scoped approval")
        if self.champion_id:
            self.rollback_target = self.champion_id
        self.champion_id = f"{component_id}@{version}"
        component["installed"] = True
        component["role"] = "champion"
        self._record("champion_installed", component=self.champion_id, actor=actor)
        return {"champion": self.champion_id, "rollback_target": self.rollback_target}

    def compare_champion_challenger(self) -> dict[str, Any]:
        if not self.champion_id or not self.challenger_id:
            raise GovernanceError("champion and challenger required")
        champion = self.components[self.champion_id]
        challenger = self.components[self.challenger_id]
        champion_net = D(champion.get("sample", {}).get("net", "0"))
        challenger_net = D(challenger.get("sample", {}).get("net", "0"))
        challenger_ahead = challenger_net > champion_net
        return {
            "champion": self.champion_id,
            "challenger": self.challenger_id,
            "champion_net": str(money(champion_net)),
            "challenger_net": str(money(challenger_net)),
            "same_fees": champion.get("venue") == challenger.get("venue"),
            "same_risk": champion.get("risk_envelope") == challenger.get("risk_envelope"),
            "challenger_ahead": challenger_ahead,
            "challenger_suitable": False,
            "silent_deploy": False,
            "authority_conferred": False,
            "note": "A challenger can win a comparison and still be unsuitable.",
        }

    def deploy_challenger(self, silent: bool = True) -> dict[str, Any]:
        self._record("challenger_deploy_denied", challenger=self.challenger_id, silent=silent)
        return {
            "allowed": False,
            "reason": "no_silent_deployment_of_a_challenger",
            "champion": self.champion_id,
            "challenger": self.challenger_id,
        }

    def open_operating_book(self) -> dict[str, Any]:
        if not self.champion_id:
            raise GovernanceError("champion required")
        engine = Engine(
            book_id="gov-champion",
            venue="coinbase",
            per_side_bps=60,
            store=MemoryStore(),
            policy_version=self.champion_id,
        )
        engine.set_clock("2026-12-23T17:59:59Z")
        engine.ingest(_quote("TEST-USD", "2026-12-23T17:59:59Z", "99.90", "100.00"))
        engine.submit(
            DecisionRequest(
                decision_id="champ-buy-1",
                symbol="TEST-USD",
                action="buy",
                quantity=Decimal("5"),
                decided_at=parse_time("2026-12-23T18:00:00Z"),
                completed_at=parse_time("2026-12-23T18:00:01Z"),
                reason="champion entry",
                policy_version=self.champion_id,
                snapshot_id="snap-gov-1",
            )
        )
        engine.set_clock("2026-12-23T18:00:02Z")
        engine.ingest(_quote("TEST-USD", "2026-12-23T18:00:02Z", "100.00", "100.10"))
        engine.submit(
            DecisionRequest(
                decision_id="champ-buy-2",
                symbol="TEST-USD",
                action="buy",
                quantity=Decimal("1"),
                decided_at=parse_time("2026-12-23T18:00:03Z"),
                completed_at=parse_time("2026-12-23T18:00:03Z"),
                reason="outstanding champion add",
                policy_version=self.champion_id,
                snapshot_id="snap-gov-1",
            )
        )
        snap = engine.snapshot()
        position = snap["positions"][0]
        self.operating = {
            "engine": engine,
            "paused": False,
            "operator": None,
            "exit_owner": position.get("exit_owner") or self.champion_id,
            "health": "ok",
        }
        return self.operating_snapshot()

    def operating_snapshot(self) -> dict[str, Any]:
        if not self.operating:
            raise GovernanceError("operating book is closed")
        snap = self.operating["engine"].snapshot()
        return {
            "champion": self.champion_id,
            "paused": self.operating["paused"],
            "operator": self.operating["operator"],
            "health": self.operating["health"],
            "cash": snap["cash"],
            "positions": snap["positions"],
            "pending": [
                {
                    "order_id": order["order_id"],
                    "symbol": order["symbol"],
                    "action": order["action"],
                    "quantity": str(order["quantity"]),
                    "policy_version": order["policy_version"],
                }
                for order in snap["pending"]
            ],
            "exit_owner": self.operating["exit_owner"],
            "challenger_installed": bool(self.challenger_id and self.components[self.challenger_id]["installed"]),
        }

    def submit_operating(self, action: str, decision_id: str, quantity: str = "1") -> dict[str, Any]:
        if not self.operating:
            raise GovernanceError("operating book is closed")
        engine: Engine = self.operating["engine"]
        if self.operating["paused"] and action == "buy":
            record = {
                "decision_id": decision_id,
                "action": action,
                "outcome": "rejected",
                "reason": "new_exposure_paused",
            }
            self._record("entry_paused", **record, operator=self.operating["operator"])
            return record
        if action == "sell":
            held = engine.snapshot()["positions"]
            owner = held[0]["exit_owner"] if held else self.operating["exit_owner"]
            if owner != self.operating["exit_owner"]:
                return {"outcome": "rejected", "reason": "exit_owner_mismatch"}
        engine.set_clock("2026-12-23T18:10:00Z")
        return engine.submit(
            DecisionRequest(
                decision_id=decision_id,
                symbol="TEST-USD",
                action=action,
                quantity=Decimal(quantity),
                decided_at=parse_time("2026-12-23T18:10:00Z"),
                completed_at=parse_time("2026-12-23T18:10:00Z"),
                reason="operating drill",
                policy_version=self.champion_id or "1",
                snapshot_id="snap-gov-1",
            )
        )

    def suspend(self, actor: str = "owner", channel: str = "governance", reason: str = "degraded") -> dict[str, Any]:
        self._require(actor, channel, "suspend")
        if not self.operating:
            self.open_operating_book()
        engine: Engine = self.operating["engine"]
        before = engine.snapshot()
        self.operating["paused"] = True
        self.operating["operator"] = actor
        self.operating["health"] = "suspended"
        engine.expire_stale_orders("2026-12-23T18:11:00Z")
        after = engine.snapshot()
        positions = after["positions"]
        if positions:
            self.operating["exit_owner"] = positions[0].get("exit_owner") or self.champion_id
        recon = {
            "cash_before": before["cash"],
            "cash_after": after["cash"],
            "pending_before": len(before["pending"]),
            "pending_after": len(after["pending"]),
            "positions": positions,
            "exit_owner": self.operating["exit_owner"],
            "discrepancy": before["cash"] != after["cash"] and len(after["pending"]) > 0,
        }
        self._record(
            "suspended",
            actor=actor,
            reason=reason,
            champion=self.champion_id,
            pending_reconciled=recon["pending_after"] == 0,
            exit_owner=self.operating["exit_owner"],
        )
        denied = self.deploy_challenger(silent=True)
        return {
            "paused": True,
            "operator": actor,
            "reason": reason,
            "reconciliation": recon,
            "challenger_deploy": denied,
            "new_exposure": self.submit_operating("buy", "paused-buy"),
        }

    def recover(self, actor: str = "owner", channel: str = "governance") -> dict[str, Any]:
        self._require(actor, channel, "resume")
        if not self.operating or not self.operating["paused"]:
            raise GovernanceError("nothing to recover")
        if self.operating["health"] != "suspended":
            raise GovernanceError("health check required")
        authorized = self.approval_authorizes(*(self.champion_id or "@").split("@", 1))
        if not authorized["allowed"]:
            raise GovernanceError("resume requires scoped approval")
        self.operating["health"] = "ok"
        self.operating["paused"] = False
        self.operating["operator"] = actor
        self._record("recovered", actor=actor, champion=self.champion_id, health="ok")
        return self.operating_snapshot()

    def rollback(self, actor: str = "owner", channel: str = "governance") -> dict[str, Any]:
        self._require(actor, channel, "rollback")
        if not self.rollback_target:
            raise GovernanceError("no rollback target")
        previous = self.champion_id
        target = self.rollback_target
        if previous and previous in self.components:
            self.components[previous]["installed"] = False
            self.components[previous]["role"] = "superseded"
        self.champion_id = target
        self.components[target]["installed"] = True
        self.components[target]["role"] = "champion"
        if self.challenger_id:
            self.components[self.challenger_id]["installed"] = False
        self._record("rolled_back", actor=actor, previous=previous, champion=target)
        return {
            "champion": self.champion_id,
            "previous": previous,
            "challenger_installed": False,
            "history_preserved": True,
        }

    def export(self) -> dict[str, Any]:
        operating = None if self.operating is None else self.operating_snapshot()
        comparison = None
        if self.champion_id and self.challenger_id:
            comparison = self.compare_champion_challenger()
        candidate = None
        if "184@1" in self.components:
            candidate = self.candidate_report("184", "1")
        return {
            "mode": "simulation",
            "sample": True,
            "realCapital": False,
            "clock": self.clock,
            "components": {key: deepcopy(value) for key, value in self.components.items()},
            "events": deepcopy(self.events),
            "reviews": deepcopy(self.reviews),
            "approvals": deepcopy(self.approvals),
            "champion": self.champion_id,
            "challenger": self.challenger_id,
            "rollback_target": self.rollback_target,
            "candidate": candidate,
            "comparison": comparison,
            "operating": operating,
            "authority_conferred": False,
        }


def _sample_book(sell_bid: str, sell_ask: str) -> dict[str, Any]:
    engine = Engine(book_id="sample", venue="coinbase", per_side_bps=60, store=MemoryStore())
    engine.set_clock("2026-12-21T09:59:59Z")
    engine.ingest(_quote("TEST-USD", "2026-12-21T09:59:59Z", "99.90", "100.00"))
    engine.submit(
        DecisionRequest(
            decision_id="sample-buy",
            symbol="TEST-USD",
            action="buy",
            quantity=Decimal("5"),
            decided_at=parse_time("2026-12-21T10:00:00Z"),
            completed_at=parse_time("2026-12-21T10:00:01Z"),
            reason="sample entry",
            snapshot_id="snap-sample",
        )
    )
    engine.set_clock("2026-12-21T10:00:02Z")
    engine.ingest(_quote("TEST-USD", "2026-12-21T10:00:02Z", "100.00", "100.10"))
    engine.set_clock("2026-12-21T12:00:00Z")
    engine.ingest(_quote("TEST-USD", "2026-12-21T12:00:00Z", sell_bid, sell_ask))
    engine.submit(
        DecisionRequest(
            decision_id="sample-sell",
            symbol="TEST-USD",
            action="sell",
            quantity=Decimal("5"),
            decided_at=parse_time("2026-12-21T12:00:00Z"),
            completed_at=parse_time("2026-12-21T12:00:01Z"),
            reason="sample exit",
            snapshot_id="snap-sample",
        )
    )
    engine.set_clock("2026-12-21T12:00:02Z")
    engine.ingest(_quote("TEST-USD", "2026-12-21T12:00:02Z", sell_bid, sell_ask))
    snap = engine.snapshot()
    score = score_book(snap)
    return {"book": snap, "score": score}


def seed_registry() -> Registry:
    registry = Registry()
    champion_sample = _sample_book("100.40", "100.50")
    challenger_sample = _sample_book("102.00", "102.10")
    registry.register(
        {
            "id": "classic",
            "version": "1",
            "parent": None,
            "component_type": "strategy",
            "author": "labs-research",
            "source_experiment": "qs05-classic",
            "hypothesis": "R-15",
            "parameters": {"entry": "classic", "hold_bars": 1},
            "tools": ["historical_slice"],
            "model": "scripted",
            "scope": {"venue": "coinbase", "book": "lab", "capital_mode": "simulation"},
            "risk_envelope": {"max_positions": 1, "shorts": False},
            "role": "champion",
            "sample": {
                "net": champion_sample["score"]["net"],
                "closes": champion_sample["score"]["closes"],
                "profit_factor": champion_sample["score"]["profit_factor"],
                "label": "Classic champion sample",
            },
        }
    )
    registry.register(
        {
            "id": "184",
            "version": "1",
            "parent": "classic@1",
            "component_type": "strategy",
            "author": "labs-research",
            "source_experiment": "qs04-autonomous",
            "hypothesis": "R-17",
            "parameters": {"entry": "volume_breakout", "hold_bars": 1},
            "tools": ["historical_slice"],
            "model": "scripted",
            "scope": {"venue": "coinbase", "book": "lab", "capital_mode": "simulation"},
            "risk_envelope": {"max_positions": 1, "shorts": False},
            "known_failure_regimes": ["thin_depth"],
            "role": "challenger",
            "sample": {
                "net": challenger_sample["score"]["net"],
                "closes": challenger_sample["score"]["closes"],
                "profit_factor": challenger_sample["score"]["profit_factor"],
                "label": "Candidate 184 attractive sample",
            },
        }
    )
    registry.challenger_id = "184@1"
    registry.validate("184", "1", evidence={"closes": 1, "profit_factor": None, "holdout_open": False})
    registry.validate(
        "classic",
        "1",
        evidence={"closes": 120, "profit_factor": 1.6, "holdout_open": True, "expectancy": "0.12"},
    )
    registry.review("classic", "1", "reviewer-a", "approve")
    registry.approve("classic", "1")
    registry.install_champion("classic", "1")
    registry.open_operating_book()
    return registry


def run_governance() -> dict[str, Any]:
    registry = seed_registry()
    pending = registry.candidate_report("184", "1")
    denials = {mode: registry.access("184", "1", mode) for mode in ACCESS_MODES}
    comparison = registry.compare_champion_challenger()
    silent = registry.deploy_challenger(silent=True)
    diff = registry.version_diff("classic", "1", "184", "1")
    rejection_registry = seed_registry()
    rejection = rejection_registry.reject("184", "1")
    exported = registry.export()
    exported.update(
        {
            "candidate": pending,
            "access": denials,
            "comparison": comparison,
            "silent_deploy": silent,
            "diff": diff,
            "rejection": rejection,
            "command_denial": registry.access("184", "1", "command"),
        }
    )
    return exported


def prove_approval_binding() -> dict[str, Any]:
    registry = seed_registry()
    registry.validate(
        "184",
        "1",
        evidence={"closes": 120, "profit_factor": 1.8, "holdout_open": True, "expectancy": "0.20"},
    )
    registry.review("184", "1", "reviewer-a", "approve")
    approval = registry.approve("184", "1")
    before = registry.approval_authorizes("184", "1")
    mutations = {}
    for field, value in (
        ("parameters", {"entry": "volume_breakout", "hold_bars": 2}),
        ("tools", ["historical_slice", "unrestricted_web"]),
        ("model", "other-script"),
        ("scope", {"venue": "kraken", "book": "lab", "capital_mode": "simulation"}),
    ):
        clone = seed_registry()
        clone.validate(
            "184",
            "1",
            evidence={"closes": 120, "profit_factor": 1.8, "holdout_open": True, "expectancy": "0.20"},
        )
        clone.review("184", "1", "reviewer-a", "approve")
        clone.approve("184", "1")
        clone.mutate("184", "1", field, value)
        mutations[field] = clone.approval_authorizes("184", "1")
    digest_clone = seed_registry()
    digest_clone.validate(
        "184",
        "1",
        evidence={"closes": 120, "profit_factor": 1.8, "holdout_open": True, "expectancy": "0.20"},
    )
    digest_clone.review("184", "1", "reviewer-a", "approve")
    digest_clone.approve("184", "1")
    digest_clone.mutate("184", "1", "parameters", {"entry": "changed"})
    mutations["digest"] = digest_clone.approval_authorizes("184", "1")
    return {"approval": approval, "before": before, "mutations": mutations}


def deny_self_approval() -> dict[str, Any]:
    registry = seed_registry()
    try:
        registry.review("184", "1", "labs-research", "approve", channel="labs")
        review = {"allowed": True}
    except GovernanceError as exc:
        review = {"allowed": False, "reason": str(exc)}
    try:
        registry.approve("184", "1", actor="labs-research", channel="labs")
        approve = {"allowed": True}
    except GovernanceError as exc:
        approve = {"allowed": False, "reason": str(exc)}
    return {"review": review, "approve": approve}


def deny_forged_ui() -> dict[str, Any]:
    registry = seed_registry()
    try:
        registry.approve("classic", "1", actor="owner", channel="ui")
        return {"allowed": True}
    except GovernanceError as exc:
        return {"allowed": False, "reason": str(exc)}
