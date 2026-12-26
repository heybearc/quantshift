from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from qs_v2.clock import iso
from qs_v2.live_paper import advance_live_paper, live_root, read_live_snapshot

from .gates import gate_status, require_gate
from .store import TenantStore


LEASE_ACCOUNT = "labs-research"
LEASE_OWNER_DEFAULT = "worker-local"


class WorkerFenceError(RuntimeError):
    pass


def claim_lease(store: TenantStore, workspace_id: str, owner: str, color: str = "local") -> dict[str, Any]:
    now = iso(datetime.now(timezone.utc))
    current = store.one("SELECT * FROM leases WHERE account_id=?", (LEASE_ACCOUNT,))
    if current and current["owner"] != owner:
        heartbeat = datetime.fromisoformat(current["heartbeat_at"].replace("Z", "+00:00"))
        age = (datetime.now(timezone.utc) - heartbeat).total_seconds()
        if age < 30:
            raise WorkerFenceError("lease_held")
        fence = int(current["fence"]) + 1
    else:
        fence = 1 if not current else int(current["fence"])
        if current and current["owner"] == owner:
            fence = int(current["fence"])
    store.execute(
        "INSERT INTO leases(account_id, workspace_id, owner, fence, heartbeat_at, color) VALUES(?,?,?,?,?,?) "
        "ON CONFLICT(account_id) DO UPDATE SET workspace_id=excluded.workspace_id, owner=excluded.owner, "
        "fence=excluded.fence, heartbeat_at=excluded.heartbeat_at, color=excluded.color",
        (LEASE_ACCOUNT, workspace_id, owner, fence, now, color),
    )
    return store.one("SELECT * FROM leases WHERE account_id=?", (LEASE_ACCOUNT,)) or {}


def heartbeat(store: TenantStore, owner: str) -> dict[str, Any]:
    current = store.one("SELECT * FROM leases WHERE account_id=?", (LEASE_ACCOUNT,))
    if not current or current["owner"] != owner:
        raise WorkerFenceError("lease_not_owned")
    now = iso(datetime.now(timezone.utc))
    store.execute("UPDATE leases SET heartbeat_at=? WHERE account_id=? AND owner=?", (now, LEASE_ACCOUNT, owner))
    return store.one("SELECT * FROM leases WHERE account_id=?", (LEASE_ACCOUNT,)) or {}


def tick(
    store: TenantStore | None = None,
    *,
    workspace_id: str = "ws-owner",
    owner: str = LEASE_OWNER_DEFAULT,
    live_path: Path | None = None,
    advance_feed: bool = True,
) -> dict[str, Any]:
    tenant = store or TenantStore()
    lease = claim_lease(tenant, workspace_id, owner)
    live = None
    if advance_feed:
        live = advance_live_paper(root=live_path or live_root())
    else:
        live = read_live_snapshot(root=live_path or live_root())
    heartbeat(tenant, owner)
    tenant.append_event(
        workspace_id,
        "worker_tick",
        {
            "owner": owner,
            "fence": lease.get("fence"),
            "live_health": None if not live else live.get("health"),
            "paper_orders": gate_status()["gates"]["paper_orders"],
            "pilot": require_gate("unattended_pilot"),
        },
        actor_id=owner,
    )
    return {
        "lease": tenant.one("SELECT * FROM leases WHERE account_id=?", (LEASE_ACCOUNT,)),
        "live": None if not live else {"health": live.get("health"), "polled_at": live.get("polled_at"), "broker": False},
        "orders_submitted": False,
        "gates": gate_status(),
    }
