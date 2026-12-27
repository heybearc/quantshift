"""One-shot, separately authorized paper sync. Never called by a web request."""
from __future__ import annotations

import json
import os
from dataclasses import asdict
from datetime import datetime, timezone

from .gates import require_gate
from .paper_reader import AlpacaPaperReader, Binding, PaperReader, Snapshot, Unavailable, reconcile
from .store import TenantStore


def binding_from_env() -> Binding:
    return Binding(os.getenv("QS_PAPER_WORKSPACE", ""), "alpaca", os.getenv("QS_PAPER_ACCOUNT_ID", ""))


def sync(store: TenantStore, reader: PaperReader, binding: Binding, expected: Snapshot | None = None) -> None:
    if (require_gate("broker_connect") or not binding.account_id or not binding.workspace
            or not store.one("SELECT id FROM workspaces WHERE id=?", (binding.workspace,))):
        raise Unavailable("paper_read_refused")
    key = (binding.workspace, binding.provider, binding.account_id)
    # Invalidate the previous view before attempting I/O. No writes to the order ledger.
    store.execute("DELETE FROM paper_views WHERE workspace_id=? AND provider=? AND account_id=?", key)
    snap = reader.read(binding)
    now = datetime.now(timezone.utc)
    if snap.binding != binding or not 0 <= (now - snap.received_at).total_seconds() <= 30:
        raise Unavailable("paper_snapshot_refused")
    differences = reconcile(expected, snap, now) if expected is not None else None
    view = {
        "account_alias": f"{binding.provider} paper",
        "cash": str(snap.cash_usd),
        "positions": [asdict(p) for p in snap.positions],
        "open_orders": [asdict(o) for o in snap.orders],
        "last_sync": snap.received_at.isoformat(),
        "reconciliation": "pending" if differences is None else "mismatch" if differences else "matched",
        "differences": differences,
    }
    store.execute("INSERT INTO paper_views(workspace_id, provider, account_id, payload) VALUES(?,?,?,?)",
                  (*key, json.dumps(view, default=str)))


def read_view(store: TenantStore, workspace: str) -> dict | None:
    binding = binding_from_env()
    if require_gate("broker_connect") or binding.workspace != workspace or not binding.account_id:
        return None
    row = store.one("SELECT payload FROM paper_views WHERE workspace_id=? AND provider=? AND account_id=?",
                    (workspace, binding.provider, binding.account_id))
    if not row:
        return None
    try:
        view = json.loads(row["payload"])
        age = (datetime.now(timezone.utc) - datetime.fromisoformat(view["last_sync"])).total_seconds()
        if 0 <= age <= 30:
            return {**view, "connected": True, "environment": "paper", "read_only": True,
                    "reason": None, "valid_for_ms": int((30 - age) * 1000)}
    except (KeyError, ValueError, TypeError):
        pass
    return None


def main() -> int:
    if require_gate("broker_connect"):
        return 2
    binding = binding_from_env()
    client = AlpacaPaperReader(binding, os.getenv("QS_PAPER_KEY", ""), os.getenv("QS_PAPER_SECRET", ""))
    store = TenantStore()
    try:
        sync(store, client, binding)
        return 0
    except Unavailable:
        return 1
    finally:
        store.close()


if __name__ == "__main__":
    raise SystemExit(main())
