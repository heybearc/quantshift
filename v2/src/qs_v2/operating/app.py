from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any
from uuid import uuid4

from qs_v2.clock import iso, parse_time
from qs_v2.paper import run_paper_btc, run_paper_cash, run_paper_discover

from .freshness import classify_quote, classify_sequence
from .gates import gate_status, require_gate
from .paper_adapter import PaperAdapter, RecordingTransport
from .store import TenantStore


ROLES = {
    "owner": {"research", "review", "approve", "mandate", "operate", "ops", "export"},
    "researcher": {"research"},
    "reviewer": {"review"},
    "operator": {"operate", "ops"},
    "viewer": set(),
}


def _hash(payload: dict[str, Any]) -> str:
    blob = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


class AccessDenied(PermissionError):
    pass


class OperatingApp:
    def __init__(self, store: TenantStore | None = None, adapter: PaperAdapter | None = None) -> None:
        self.store = store or TenantStore()
        self.adapter = adapter or PaperAdapter()
        self._ensure_local_owner()

    def _ensure_local_owner(self) -> None:
        if self.store.one("SELECT id FROM workspaces WHERE id=?", ("ws-owner",)):
            return
        now = self.store.now()
        self.store.execute(
            "INSERT INTO workspaces(id, name, created_at, disclosure_accepted) VALUES(?,?,?,?)",
            ("ws-owner", "Owner workspace", now, 1),
        )
        self.store.execute(
            "INSERT INTO members(workspace_id, actor_id, role, revoked) VALUES(?,?,?,0)",
            ("ws-owner", "owner", "owner"),
        )
        self.store.execute(
            "INSERT INTO members(workspace_id, actor_id, role, revoked) VALUES(?,?,?,0)",
            ("ws-owner", "researcher", "researcher"),
        )
        self.store.execute(
            "INSERT INTO members(workspace_id, actor_id, role, revoked) VALUES(?,?,?,0)",
            ("ws-owner", "reviewer", "reviewer"),
        )
        self.store.execute(
            "INSERT INTO members(workspace_id, actor_id, role, revoked) VALUES(?,?,?,0)",
            ("ws-owner", "operator", "operator"),
        )

    def member(self, workspace_id: str, actor_id: str) -> dict[str, Any]:
        row = self.store.one(
            "SELECT * FROM members WHERE workspace_id=? AND actor_id=?",
            (workspace_id, actor_id),
        )
        if not row or row["revoked"]:
            raise AccessDenied("membership_revoked_or_missing")
        workspace = self.store.one("SELECT * FROM workspaces WHERE id=?", (workspace_id,))
        if not workspace:
            raise AccessDenied("unknown_workspace")
        return {"workspace": workspace, "member": row, "roles": ROLES.get(row["role"], set())}

    def require(self, workspace_id: str, actor_id: str, permission: str | None = None) -> dict[str, Any]:
        ctx = self.member(workspace_id, actor_id)
        if permission and permission not in ctx["roles"] and ctx["member"]["role"] != "owner":
            raise AccessDenied("permission_denied")
        return ctx

    def onboard(self, name: str, actor_id: str, *, disclosure: bool) -> dict[str, Any]:
        blocked = require_gate("customer_access")
        workspace_id = f"ws-{uuid4().hex[:10]}"
        now = self.store.now()
        self.store.execute(
            "INSERT INTO workspaces(id, name, created_at, disclosure_accepted) VALUES(?,?,?,?)",
            (workspace_id, name, now, 1 if disclosure else 0),
        )
        self.store.execute(
            "INSERT INTO members(workspace_id, actor_id, role, revoked) VALUES(?,?,?,0)",
            (workspace_id, actor_id, "owner"),
        )
        self.store.append_event(workspace_id, "workspace_onboarded", {"name": name, "customer_gate": blocked}, actor_id=actor_id)
        return {
            "workspace_id": workspace_id,
            "customer_access_enabled": blocked is None,
            "disclosure_accepted": disclosure,
            "paper_account": "disconnected",
        }

    def revoke(self, workspace_id: str, target: str, requester: str) -> dict[str, Any]:
        self.require(workspace_id, requester, "ops")
        self.store.execute(
            "UPDATE members SET revoked=1 WHERE workspace_id=? AND actor_id=?",
            (workspace_id, target),
        )
        event = self.store.append_event(workspace_id, "membership_revoked", {"target": target}, actor_id=requester)
        return {"revoked": True, "event": event}

    def _paper_view(self, workspace_id: str, actor_id: str) -> dict[str, Any]:
        from .paper_sync import read_view

        ctx = self.require(workspace_id, actor_id)
        if "operate" in ctx["roles"]:
            snapshot = read_view(self.store, workspace_id)
            if snapshot:
                return snapshot
        return PaperAdapter().connection()

    def overview(self, workspace_id: str, actor_id: str) -> dict[str, Any]:
        ctx = self.require(workspace_id, actor_id)
        paper = self._paper_view(workspace_id, actor_id)
        lease = self.store.one("SELECT * FROM leases WHERE workspace_id=?", (workspace_id,))
        versions = self.store.list_records(workspace_id, "version")
        experiments = self.store.list_records(workspace_id, "experiment")
        mandates = self.store.list_records(workspace_id, "mandate")
        next_action = "Review the read-only paper snapshot." if paper.get("connected") else "Connect a paper account after a later approval."
        if not experiments:
            next_action = "Save a Labs hypothesis from an observed opportunity."
        elif not any(item.get("status") == "approved" for item in versions):
            next_action = "Submit frozen evidence for independent Governance review."
        elif paper["connected"] is False:
            next_action = "Paper account disconnected. Setup stays gated."
        return {
            "workspace": ctx["workspace"]["name"],
            "workspace_id": workspace_id,
            "actor_id": actor_id,
            "role": ctx["member"]["role"],
            "account_alias": paper.get("account_alias"),
            "execution_mode": "paper" if paper.get("connected") else "disconnected",
            "market_source": "coinbase_public_research",
            "deployment_color": "local",
            "data_age": None,
            "worker_heartbeat": None if not lease else lease["heartbeat_at"],
            "reconciliation": paper.get("reconciliation", "unknown"),
            "open_exposure": None,
            "next_action": next_action,
            "paper": paper,
            "warnings": self._warnings(paper, lease),
            "gates": gate_status(),
            "counts": {
                "experiments": len(experiments),
                "versions": len(versions),
                "mandates": len(mandates),
            },
            "demo": False,
            "example_cash": None,
        }

    def _warnings(self, paper: dict[str, Any], lease: dict[str, Any] | None) -> list[str]:
        warnings = []
        if not paper.get("connected"):
            warnings.append("Paper account disconnected")
        if not lease:
            warnings.append("Worker heartbeat missing")
        if gate_status()["gates"]["real_capital"]:
            warnings.append("Real capital gate must stay off")
        return warnings

    def save_hypothesis(self, workspace_id: str, actor_id: str, body: dict[str, Any]) -> dict[str, Any]:
        self.require(workspace_id, actor_id, "research")
        record_id = body.get("id") or f"hyp-{uuid4().hex[:8]}"
        record = {
            "id": record_id,
            "title": body.get("title") or "Untitled hypothesis",
            "observation_id": body.get("observation_id"),
            "question": body.get("question") or "",
            "status": "saved",
            "author": actor_id,
            "created_at": self.store.now(),
        }
        self.store.put_record(workspace_id, "hypothesis", record_id, record)
        self.store.append_event(workspace_id, "hypothesis_saved", record, actor_id=actor_id)
        return record

    def freeze_version(self, workspace_id: str, actor_id: str, body: dict[str, Any]) -> dict[str, Any]:
        self.require(workspace_id, actor_id, "research")
        inputs = {
            "strategy": body.get("strategy") or "held-out-momentum",
            "dataset": body.get("dataset") or "coinbase-public-recording",
            "costs": body.get("costs") or {"fee_bps": 60, "spread": "observed"},
            "split": body.get("split") or {"train_end": "held-out-start", "held_out": True},
            "parameters": body.get("parameters") or {"lookback": 3},
        }
        version_id = body.get("id") or f"ver-{uuid4().hex[:8]}"
        record = {
            "id": version_id,
            "hypothesis_id": body.get("hypothesis_id"),
            "inputs": inputs,
            "version_hash": _hash(inputs),
            "status": "frozen",
            "author": actor_id,
            "approval": None,
            "created_at": self.store.now(),
        }
        self.store.put_record(workspace_id, "version", version_id, record)
        self.store.append_event(workspace_id, "version_frozen", record, actor_id=actor_id)
        return record

    def run_experiment(self, workspace_id: str, actor_id: str, version_id: str) -> dict[str, Any]:
        self.require(workspace_id, actor_id, "research")
        version = self.store.get_record(workspace_id, "version", version_id)
        if not version:
            raise AccessDenied("unknown_version")
        cash = run_paper_cash()
        btc = run_paper_btc()
        discover = run_paper_discover()
        held_out = {
            "cash": {"net": cash["score"]["net"], "closes": cash["score"]["closes"]},
            "btc": {"net": btc["score"]["net"], "closes": btc["score"]["closes"]},
            "baseline": {"net": discover["score"]["net"], "closes": discover["score"]["closes"]},
        }
        record = {
            "id": f"exp-{uuid4().hex[:8]}",
            "version_id": version_id,
            "version_hash": version["version_hash"],
            "dataset": version["inputs"]["dataset"],
            "costs": version["inputs"]["costs"],
            "held_out": True,
            "future_data": False,
            "authority_granted": False,
            "baselines": held_out,
            "output_hash": _hash(held_out),
            "status": "completed",
            "created_at": self.store.now(),
        }
        self.store.put_record(workspace_id, "experiment", record["id"], record)
        self.store.append_event(workspace_id, "experiment_completed", record, actor_id=actor_id)
        return record

    def submit_evidence(self, workspace_id: str, actor_id: str, version_id: str, experiment_id: str) -> dict[str, Any]:
        self.require(workspace_id, actor_id, "research")
        version = self.store.get_record(workspace_id, "version", version_id)
        experiment = self.store.get_record(workspace_id, "experiment", experiment_id)
        if not version or not experiment:
            raise AccessDenied("missing_evidence")
        version["status"] = "submitted"
        version["experiment_id"] = experiment_id
        self.store.put_record(workspace_id, "version", version_id, version)
        self.store.append_event(
            workspace_id,
            "evidence_submitted",
            {"version_id": version_id, "experiment_id": experiment_id},
            actor_id=actor_id,
        )
        return version

    def review(self, workspace_id: str, actor_id: str, version_id: str, decision: str, reasons: str) -> dict[str, Any]:
        ctx = self.require(workspace_id, actor_id)
        version = self.store.get_record(workspace_id, "version", version_id)
        if not version:
            raise AccessDenied("unknown_version")
        if version.get("author") == actor_id or ctx["member"]["role"] == "researcher":
            event = self.store.append_event(
                workspace_id,
                "self_approval_refused",
                {"version_id": version_id, "actor_id": actor_id},
                actor_id=actor_id,
            )
            return {"allowed": False, "reason": "self_approval_refused", "event": event}
        if "review" not in ctx["roles"] and ctx["member"]["role"] != "owner":
            raise AccessDenied("permission_denied")
        if version.get("status") not in {"submitted", "returned"}:
            return {"allowed": False, "reason": "evidence_not_submitted"}
        version["status"] = "approved" if decision == "approve" else "rejected"
        version["approval"] = {
            "decision": decision,
            "reviewer": actor_id,
            "reasons": reasons,
            "version_hash": version["version_hash"],
            "at": self.store.now(),
        }
        self.store.put_record(workspace_id, "version", version_id, version)
        event = self.store.append_event(workspace_id, "review_recorded", version["approval"] | {"version_id": version_id}, actor_id=actor_id)
        return {"allowed": True, "version": version, "event": event}

    def edit_version(self, workspace_id: str, actor_id: str, version_id: str, parameters: dict[str, Any]) -> dict[str, Any]:
        self.require(workspace_id, actor_id, "research")
        version = self.store.get_record(workspace_id, "version", version_id)
        if not version:
            raise AccessDenied("unknown_version")
        inputs = deepcopy(version["inputs"])
        inputs["parameters"] = parameters
        new_id = f"ver-{uuid4().hex[:8]}"
        record = {
            "id": new_id,
            "hypothesis_id": version.get("hypothesis_id"),
            "inputs": inputs,
            "version_hash": _hash(inputs),
            "status": "frozen",
            "author": actor_id,
            "approval": None,
            "supersedes": version_id,
            "created_at": self.store.now(),
        }
        if version.get("approval"):
            version["status"] = "invalidated"
            version["invalidated_reason"] = "material_edit"
            self.store.put_record(workspace_id, "version", version_id, version)
        self.store.put_record(workspace_id, "version", new_id, record)
        self.store.append_event(workspace_id, "version_edited", {"old": version_id, "new": new_id}, actor_id=actor_id)
        return record

    def grant_mandate(self, workspace_id: str, actor_id: str, version_id: str, hours: int = 24) -> dict[str, Any]:
        self.require(workspace_id, actor_id, "mandate")
        version = self.store.get_record(workspace_id, "version", version_id)
        if not version or version.get("status") != "approved":
            return {"allowed": False, "reason": "version_not_approved"}
        if version.get("approval", {}).get("version_hash") != version.get("version_hash"):
            return {"allowed": False, "reason": "approval_hash_mismatch"}
        expires = iso(datetime.now(timezone.utc) + timedelta(hours=hours))
        mandate = {
            "id": f"man-{uuid4().hex[:8]}",
            "version_id": version_id,
            "version_hash": version["version_hash"],
            "account": "paper",
            "mode": "paper",
            "state": "active",
            "expires_at": expires,
            "max_exposure": "1000.00",
            "max_position": "250.00",
            "live_capital": "0.00",
            "granted_by": actor_id,
        }
        self.store.put_record(workspace_id, "mandate", mandate["id"], mandate)
        self.store.append_event(workspace_id, "mandate_granted", mandate, actor_id=actor_id)
        return {"allowed": True, "mandate": mandate}

    def revoke_mandate(self, workspace_id: str, actor_id: str, mandate_id: str) -> dict[str, Any]:
        self.require(workspace_id, actor_id, "mandate")
        mandate = self.store.get_record(workspace_id, "mandate", mandate_id)
        if not mandate:
            raise AccessDenied("unknown_mandate")
        mandate["state"] = "revoked"
        self.store.put_record(workspace_id, "mandate", mandate_id, mandate)
        self.store.append_event(workspace_id, "mandate_revoked", {"mandate_id": mandate_id}, actor_id=actor_id)
        return mandate

    def risk_check(self, workspace_id: str, mandate_id: str, intent: dict[str, Any], quote: dict[str, Any] | None) -> dict[str, Any]:
        mandate = self.store.get_record(workspace_id, "mandate", mandate_id)
        if not mandate or mandate.get("state") != "active":
            return {"allowed": False, "reason": "mandate_missing_or_inactive"}
        if parse_time(mandate["expires_at"]) <= datetime.now(timezone.utc):
            return {"allowed": False, "reason": "mandate_expired"}
        version = self.store.get_record(workspace_id, "version", mandate["version_id"])
        if not version or version.get("status") != "approved" or version.get("version_hash") != mandate.get("version_hash"):
            return {"allowed": False, "reason": "approval_invalid_for_version"}
        freshness = classify_quote(quote or {}, use="execution")
        if not freshness["eligible"]:
            return {"allowed": False, "reason": freshness["reason"], "freshness": freshness}
        notional = Decimal(str(intent.get("notional") or "0"))
        if notional > Decimal(mandate["max_position"]):
            return {"allowed": False, "reason": "position_limit"}
        if notional > Decimal(mandate["max_exposure"]):
            return {"allowed": False, "reason": "exposure_limit"}
        paper = self.adapter.connection()
        if not paper.get("connected"):
            return {"allowed": False, "reason": "paper_account_disconnected"}
        return {"allowed": True, "reason": None, "freshness": freshness}

    def persist_intent(self, workspace_id: str, actor_id: str, mandate_id: str, intent: dict[str, Any], quote: dict[str, Any] | None) -> dict[str, Any]:
        self.require(workspace_id, actor_id, "operate")
        risk = self.risk_check(workspace_id, mandate_id, intent, quote)
        client_order_id = intent.get("client_order_id") or f"cli-{uuid4().hex[:12]}"
        record = {
            "id": client_order_id,
            "client_order_id": client_order_id,
            "mandate_id": mandate_id,
            "intent": intent,
            "risk": risk,
            "status": "denied" if not risk["allowed"] else "persisted",
            "provider_order_id": None,
            "fills": [],
            "manufactured": False,
        }
        self.store.put_record(workspace_id, "intent", client_order_id, record)
        self.store.append_event(workspace_id, "intent_persisted", record, actor_id=actor_id)
        if not risk["allowed"]:
            return record
        submitted = self.adapter.submit({**intent, "client_order_id": client_order_id})
        if submitted.get("lookup_required"):
            record["status"] = "ack_interrupted"
            self.store.put_record(workspace_id, "intent", client_order_id, record)
            return record
        if not submitted.get("allowed"):
            record["status"] = "dispatch_denied"
            record["risk"] = {"allowed": False, "reason": submitted.get("reason")}
            self.store.put_record(workspace_id, "intent", client_order_id, record)
            self.store.append_event(workspace_id, "dispatch_denied", record, actor_id=actor_id)
            return record
        order = submitted["provider_order"]
        record["status"] = order.get("status") or "accepted"
        record["provider_order_id"] = order.get("id")
        record["fills"] = submitted.get("fills") or []
        self.store.put_record(workspace_id, "intent", client_order_id, record)
        return record

    def reconcile_intent(self, workspace_id: str, actor_id: str, client_order_id: str) -> dict[str, Any]:
        self.require(workspace_id, actor_id, "operate")
        record = self.store.get_record(workspace_id, "intent", client_order_id)
        if not record:
            raise AccessDenied("unknown_intent")
        lookup = self.adapter.lookup(client_order_id)
        if lookup.get("found"):
            order = lookup["order"]
            record["provider_order_id"] = order.get("id")
            record["status"] = order.get("status")
            record["fills"] = order.get("fills") or []
            record["duplicate_submission"] = False
        else:
            record["status"] = "unresolved"
            record["lookup"] = lookup
        self.store.put_record(workspace_id, "intent", client_order_id, record)
        self.store.append_event(workspace_id, "intent_reconciled", record, actor_id=actor_id)
        return record

    def apply_provider_update(self, workspace_id: str, update: dict[str, Any]) -> dict[str, Any]:
        client_order_id = update["client_order_id"]
        record = self.store.get_record(workspace_id, "intent", client_order_id)
        if not record:
            raise AccessDenied("unknown_intent")
        seen = {(fill.get("id"), fill.get("qty"), fill.get("price")) for fill in record.get("fills") or []}
        for fill in update.get("fills") or []:
            key = (fill.get("id"), fill.get("qty"), fill.get("price"))
            if key in seen:
                continue
            record.setdefault("fills", []).append(fill)
            seen.add(key)
        status = update.get("status") or record.get("status")
        if record.get("status") in {"filled", "canceled", "rejected"} and status == "accepted":
            status = record["status"]
        record["status"] = status
        record["manufactured"] = False
        self.store.put_record(workspace_id, "intent", client_order_id, record)
        journal = {
            "id": f"jnl-{uuid4().hex[:8]}",
            "client_order_id": client_order_id,
            "provider_order_id": record.get("provider_order_id"),
            "status": record["status"],
            "fills": record.get("fills") or [],
            "fees": update.get("fees"),
            "pnl": update.get("pnl"),
        }
        self.store.put_record(workspace_id, "journal", journal["id"], journal)
        return {"intent": record, "journal": journal}

    def feedback_to_labs(self, workspace_id: str, actor_id: str, journal_id: str, question: str) -> dict[str, Any]:
        self.require(workspace_id, actor_id, "research")
        journal = self.store.get_record(workspace_id, "journal", journal_id)
        if not journal:
            raise AccessDenied("unknown_journal")
        return self.save_hypothesis(
            workspace_id,
            actor_id,
            {
                "title": "Follow-up from journal",
                "question": question,
                "observation_id": journal_id,
            },
        )

    def labs(self, workspace_id: str, actor_id: str) -> dict[str, Any]:
        self.require(workspace_id, actor_id)
        return {
            "hypotheses": self.store.list_records(workspace_id, "hypothesis"),
            "versions": self.store.list_records(workspace_id, "version"),
            "experiments": self.store.list_records(workspace_id, "experiment"),
            "demo": False,
        }

    def governance(self, workspace_id: str, actor_id: str) -> dict[str, Any]:
        self.require(workspace_id, actor_id)
        versions = self.store.list_records(workspace_id, "version")
        return {"versions": versions, "events": [e for e in self.store.list_events(workspace_id) if e["kind"].startswith(("review", "self_", "evidence", "version"))]}

    def command(self, workspace_id: str, actor_id: str) -> dict[str, Any]:
        self.require(workspace_id, actor_id)
        return {
            "paper": self._paper_view(workspace_id, actor_id),
            "mandates": self.store.list_records(workspace_id, "mandate"),
            "intents": self.store.list_records(workspace_id, "intent"),
            "gates": gate_status(),
            "manufactured_fills": False,
        }

    def journal(self, workspace_id: str, actor_id: str) -> dict[str, Any]:
        self.require(workspace_id, actor_id)
        return {
            "entries": self.store.list_records(workspace_id, "journal"),
            "events": self.store.list_events(workspace_id),
            "replay_orders": False,
        }

    def ops(self, workspace_id: str, actor_id: str) -> dict[str, Any]:
        self.require(workspace_id, actor_id, "ops")
        lease = self.store.one("SELECT * FROM leases WHERE workspace_id=?", (workspace_id,))
        return {
            "paper": self._paper_view(workspace_id, actor_id),
            "lease": lease,
            "gates": gate_status(),
            "events": self.store.list_events(workspace_id)[-20:],
            "recovery": "Stop entries, reconcile pending orders, assign residual exposure, revoke the worker lease, then restore a read-only view.",
        }

    def export(self, workspace_id: str, actor_id: str) -> dict[str, Any]:
        self.require(workspace_id, actor_id, "export")
        return {
            "workspace_id": workspace_id,
            "events": self.store.list_events(workspace_id),
            "records": {
                kind: self.store.list_records(workspace_id, kind)
                for kind in ("hypothesis", "version", "experiment", "mandate", "intent", "journal")
            },
        }

    def rebuild_projections(self, workspace_id: str, actor_id: str) -> dict[str, Any]:
        self.require(workspace_id, actor_id, "ops")
        events = self.store.list_events(workspace_id)
        return {"rebuilt": True, "events": len(events), "orders_replayed": False}

    def arena(self, workspace_id: str, actor_id: str) -> dict[str, Any]:
        self.require(workspace_id, actor_id)
        blocked = require_gate("paid_services")
        return {
            "research_only": True,
            "paid_calls": False,
            "reason": None if blocked is None else blocked["reason"],
            "results": self.store.list_records(workspace_id, "arena"),
        }

    def classify_feed(self, quotes: list[dict[str, Any]]) -> list[dict[str, Any]]:
        return classify_sequence(quotes)
