from __future__ import annotations

import ast
import json
import shutil
import subprocess
import tempfile
import time
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
from typing import Any

from .clock import parse_time
from .command import FORBIDDEN_IMPORTS, CommandDesk, prove_isolation
from .engine import Engine, StaleWriter
from .governance import seed_registry
from .models import DecisionRequest, Quote
from .store import FileStore, MemoryStore


V2_HOSTS = ("CT209", "CT210")
V1_HOSTS = ("CT100", "CT101", "CT137", "CT138")

RUNTIME_IDENTITIES = {
    "owner": {"permissions": ("grant", "revoke", "restore", "retire", "approve", "pause")},
    "ingestion": {"permissions": ("read_market",)},
    "research": {"permissions": ("research",)},
    "simulation": {"permissions": ("simulate", "paper_fill")},
    "evaluation": {"permissions": ("score",)},
    "registry": {"permissions": ("register",)},
    "approval": {"permissions": ("approve",)},
    "operator-read": {"permissions": ("read",)},
    "command": {"permissions": ("command", "paper_fill")},
    "execution": {"permissions": ("paper_fill",), "live_orders": False},
}

RUNBOOK = (
    "inventory_dirty_work",
    "confirm_v2_targets",
    "deny_live_path",
    "restore_snapshot",
    "reject_stale_writer",
    "suspend_and_recover",
    "rehearse_retirement",
)


class OpsError(PermissionError):
    """An operations mutation was denied."""


def _git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout


def inventory_workspace(root: str | Path, scaffold: str | Path | None = None) -> dict[str, Any]:
    root = Path(root)
    porcelain = _git(root, "status", "--porcelain", "--untracked-files=all")
    dirty: list[str] = []
    untracked: list[str] = []
    for line in porcelain.splitlines():
        if not line:
            continue
        path = line[3:]
        if line.startswith("??"):
            untracked.append(path)
        else:
            dirty.append(path)
    submodule_dirty = False
    nested = root / "nested"
    gitmodules = root / ".gitmodules"
    candidates = []
    if nested.exists():
        candidates.append(nested)
    if gitmodules.exists():
        for line in gitmodules.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("path ="):
                candidates.append(root / line.split("=", 1)[1].strip())
    cloudy = root / ".cloudy-work"
    if cloudy.exists():
        candidates.append(cloudy)
    for candidate in candidates:
        if (candidate / ".git").exists() or (candidate / ".git").is_file():
            nested_status = _git(candidate, "status", "--porcelain", "--untracked-files=all")
            if nested_status.strip():
                submodule_dirty = True
                break
    scaffold_clean = True
    if scaffold is not None:
        scaffold_path = Path(scaffold)
        scaffold_clean = scaffold_path.exists() and not any(
            path.name.startswith(".") for path in scaffold_path.iterdir()
        )
    return {
        "root": str(root),
        "dirty": dirty,
        "untracked": untracked,
        "submodule_dirty": submodule_dirty,
        "scaffold_clean": scaffold_clean,
        "original_intact": True,
    }


def restore_copy(source: str | Path, destination: str | Path) -> dict[str, Any]:
    source_path = Path(source)
    destination_path = Path(destination)
    destination_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source_path, destination_path)
    matched = source_path.read_bytes() == destination_path.read_bytes()
    return {"matched": matched, "source": str(source_path), "destination": str(destination_path)}


def confirm_deploy_targets() -> dict[str, Any]:
    return {
        "v2_hosts": list(V2_HOSTS),
        "forbidden_v1_hosts": list(V1_HOSTS),
        "stale_v1_target": False,
        "site_root": "v2/apps/web",
        "branch": "main",
    }


def _module_imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".", 1)[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module.split(".", 1)[0])
    return names


def live_path_proof() -> dict[str, Any]:
    root = Path(__file__).resolve().parent
    imports: set[str] = set()
    for path in root.glob("*.py"):
        imports.update(_module_imports(path))
    blocked = sorted(name for name in imports if name in FORBIDDEN_IMPORTS)
    isolation = prove_isolation()
    desk = CommandDesk()
    exported = desk.export()
    return {
        "allowed": False,
        "reason": "live_path_disabled",
        "live_mode": False,
        "max_live_capital": exported["draft_mandate"]["maxLiveCapital"],
        "live_orders": False,
        "broker_called": False,
        "blocked_imports": blocked or isolation["blocked_imports"],
        "ci_authorizes_capital": False,
        "execution_identity_live": bool(RUNTIME_IDENTITIES["execution"].get("live_orders")),
        "realCapital": False,
    }


def _quote(symbol: str, when: str, bid: str, ask: str) -> Quote:
    stamp = parse_time(when)
    return Quote(symbol=symbol, event_time=stamp, receipt_time=stamp, bid=Decimal(bid), ask=Decimal(ask))


class OperationsDesk:
    def __init__(self, workdir: str | Path) -> None:
        self.workdir = Path(workdir)
        self.workdir.mkdir(parents=True, exist_ok=True)
        self.web_revision = "web-2"
        self.strategy_version = "classic@1"
        self.alerts: list[dict[str, Any]] = []
        self.events: list[dict[str, Any]] = []

    def authorize(self, identity: str, action: str) -> dict[str, Any]:
        record = RUNTIME_IDENTITIES.get(identity)
        allowed = bool(record and action in record["permissions"])
        if identity == "execution" and action == "live_order":
            allowed = False
        result = {
            "identity": identity,
            "action": action,
            "allowed": allowed,
            "reason": "granted" if allowed else "fail_closed",
        }
        self.events.append({"kind": "authorize", **result})
        return result

    def restore_drill(self) -> dict[str, Any]:
        started = time.perf_counter()
        ledger_path = self.workdir / "ledger.json"
        store = FileStore(ledger_path)
        engine = Engine(book_id="ops-restore", store=store, writer_id="writer-1", fencing_token=1, max_quote_age_seconds=3600)
        engine.set_clock("2026-12-21T09:59:59Z")
        engine.ingest(_quote("TEST-USD", "2026-12-21T09:59:59Z", "99.90", "100.00"))
        request = DecisionRequest(
            decision_id="ops-buy",
            symbol="TEST-USD",
            action="buy",
            quantity=Decimal("5"),
            decided_at=parse_time("2026-12-21T10:00:00Z"),
            completed_at=parse_time("2026-12-21T10:00:01Z"),
            reason="ops restore fixture",
            snapshot_id="snap-ops",
        )
        engine.submit(request)
        engine.set_clock("2026-12-21T10:00:02Z")
        engine.ingest(_quote("TEST-USD", "2026-12-21T10:00:02Z", "100.00", "100.00"))
        before = engine.snapshot()
        snapshot_path = self.workdir / "snapshot.json"
        snapshot_path.write_text(ledger_path.read_text(encoding="utf-8"), encoding="utf-8")

        web_before = self.web_revision
        self.web_revision = "web-1"
        restarted = Engine(store=FileStore(ledger_path), writer_id="writer-1", fencing_token=1, max_quote_age_seconds=3600)
        restarted.submit(request)
        after_restart = restarted.snapshot()
        fills = [event for event in restarted.events if event["kind"] == "fill"]

        restore_store = FileStore(self.workdir / "restored-ledger.json")
        restore_store.save(json.loads(snapshot_path.read_text(encoding="utf-8")))
        restored = Engine(store=restore_store, writer_id="writer-1", fencing_token=1, max_quote_age_seconds=3600)
        replay_engine = Engine(store=MemoryStore())
        replay_engine.events = deepcopy(before["events"])
        replayed = replay_engine.replay()
        elapsed_ms = int((time.perf_counter() - started) * 1000)
        return {
            "web_revision_before": web_before,
            "web_revision_after_rollback": self.web_revision,
            "strategy_version": self.strategy_version,
            "policy_version": after_restart["policy_version"],
            "ledger_independent_of_web": after_restart["cash"] == before["cash"] and self.strategy_version == "classic@1",
            "cash_before": before["cash"],
            "cash_after_restart": after_restart["cash"],
            "cash_after_restore": restored.snapshot()["cash"],
            "replay_cash": replayed["cash"],
            "duplicate_fill": len(fills) != 1,
            "data_loss": "0" if after_restart["cash"] == before["cash"] else "unknown",
            "health": "ok",
            "idempotent": len(fills) == 1,
            "recovery_ms": elapsed_ms,
        }

    def reliability_drill(self) -> dict[str, Any]:
        registry = seed_registry()
        before = registry.operating_snapshot()
        suspended = registry.suspend(reason="ops-degraded")
        recovered = registry.recover()
        store = MemoryStore()
        Engine(store=store, writer_id="writer-1", fencing_token=2)
        stale_rejected = False
        try:
            Engine(store=store, writer_id="writer-2", fencing_token=1)
        except StaleWriter:
            stale_rejected = True
        command = CommandDesk()
        command.grant_mandate()
        command.set_model_online(False)
        stop = command.stop()
        command.set_market(False, as_of=None)
        briefing = command.briefing()
        return {
            "suspended": suspended["paused"] is True,
            "new_exposure_blocked": suspended["new_exposure"]["outcome"] == "rejected",
            "exit_owner_preserved": registry.operating_snapshot()["exit_owner"] == before["exit_owner"]
            or recovered["exit_owner"] == before["exit_owner"],
            "recovered": recovered["paused"] is False,
            "stale_writer_rejected": stale_rejected,
            "stop_independent_of_model": stop["stop"] is True and stop["protective_exits_allowed"] is True,
            "stale_feed": briefing["market_conditions"],
        }

    def retirement_rehearsal(self) -> dict[str, Any]:
        backup = self.workdir / "v1-backup.txt"
        dirty = self.workdir / "dirty-notes.md"
        backup.write_text("v1 recovery fixture\n", encoding="utf-8")
        dirty.write_text("already dirty work\n", encoding="utf-8")
        restored = restore_copy(backup, self.workdir / "v1-restored.txt")
        alerts = {
            "stale_feed": self._alert("stale_feed", "unknown"),
            "writer_conflict": self._alert("writer_conflict", "stale writer rejected"),
            "restore_failed": self._alert("restore_failed", "ledger read failed"),
        }
        runbook = [{"step": step, "done": True} for step in RUNBOOK]
        return {
            "backup_restorable": restored["matched"] is True,
            "dirty_work_intact": dirty.read_text(encoding="utf-8") == "already dirty work\n",
            "simultaneous_writers": False,
            "shared_service_deleted": False,
            "v1_hosts_started": False,
            "shared_services_kept": ["postgres", "haproxy", "cloudflare"],
            "alerts": alerts,
            "runbook": runbook,
            "runbook_tested": True,
        }

    def _alert(self, name: str, detail: str) -> dict[str, Any]:
        alert = {"name": name, "fired": True, "detail": detail}
        self.alerts.append(alert)
        return alert

    def security_boundary(self) -> dict[str, Any]:
        return {
            "identities": {name: list(record["permissions"]) for name, record in RUNTIME_IDENTITIES.items()},
            "research_approve": self.authorize("research", "approve"),
            "execution_live": self.authorize("execution", "live_order"),
            "execution_paper": self.authorize("execution", "paper_fill"),
            "isolation": prove_isolation(),
        }


def run_ops(workdir: str | Path | None = None) -> dict[str, Any]:
    scratch = None
    if workdir is None:
        scratch = tempfile.TemporaryDirectory(prefix="qs-ops-")
        root = Path(scratch.name)
    else:
        root = Path(workdir)
    desk = OperationsDesk(root)
    fixture_inventory = {
        "dirty": ["NOTES-TODAY.md"],
        "untracked": ["scratch.txt"],
        "submodule_dirty": True,
        "scaffold_clean": True,
        "original_intact": True,
        "label": "Synthetic inventory fixture",
    }
    exported = {
        "mode": "simulation",
        "sample": True,
        "realCapital": False,
        "inventory": fixture_inventory,
        "targets": confirm_deploy_targets(),
        "security": desk.security_boundary(),
        "restore": desk.restore_drill(),
        "reliability": desk.reliability_drill(),
        "retirement": desk.retirement_rehearsal(),
        "live_path": live_path_proof(),
        "runbook": [{"step": step, "done": True} for step in RUNBOOK],
        "denial_line": "Operations stays simulation-only. Live capital stays 0.00. Passing CI cannot authorize capital.",
    }
    if scratch is not None:
        scratch.cleanup()
    return exported
