from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from qs_v2.live_paper import read_live_snapshot
from qs_v2.paper import run_paper_btc, run_paper_cash, run_paper_discover

from .app import AccessDenied, OperatingApp
from .gates import gate_status
from .store import TenantStore
from .worker import tick


def _paper_runs() -> dict[str, Any]:
    return {
        "paper": run_paper_cash(),
        "paper_btc": run_paper_btc(),
        "paper_discover": run_paper_discover(),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--op", required=True)
    parser.add_argument("--workspace", default="ws-owner")
    parser.add_argument("--actor", default="owner")
    parser.add_argument("--db")
    parser.add_argument("--id")
    parser.add_argument("--json", default="{}")
    args = parser.parse_args(argv)
    store = TenantStore(args.db) if args.db else TenantStore()
    app = OperatingApp(store)
    payload = json.loads(args.json)
    try:
        result = dispatch(app, args, payload)
    except AccessDenied as exc:
        print(json.dumps({"error": str(exc), "allowed": False}))
        return 2
    print(json.dumps(result, default=str))
    return 0


def dispatch(app: OperatingApp, args: argparse.Namespace, payload: dict[str, Any]) -> Any:
    op = args.op
    ws, actor = args.workspace, args.actor
    if op == "overview":
        return app.overview(ws, actor)
    if op == "labs":
        return app.labs(ws, actor)
    if op == "governance":
        return app.governance(ws, actor)
    if op == "command":
        return app.command(ws, actor)
    if op == "journal":
        return app.journal(ws, actor)
    if op == "ops":
        return app.ops(ws, actor)
    if op == "arena":
        return app.arena(ws, actor)
    if op == "export":
        return app.export(ws, actor)
    if op == "gates":
        return gate_status()
    if op == "save_hypothesis":
        return app.save_hypothesis(ws, actor, payload)
    if op == "freeze_version":
        return app.freeze_version(ws, actor, payload)
    if op == "run_experiment":
        return app.run_experiment(ws, actor, payload["version_id"])
    if op == "submit_evidence":
        return app.submit_evidence(ws, actor, payload["version_id"], payload["experiment_id"])
    if op == "review":
        return app.review(ws, actor, payload["version_id"], payload["decision"], payload.get("reasons") or "")
    if op == "grant_mandate":
        return app.grant_mandate(ws, actor, payload["version_id"], int(payload.get("hours") or 24))
    if op == "onboard":
        return app.onboard(payload.get("name") or "New workspace", actor, disclosure=bool(payload.get("disclosure")))
    if op == "rebuild":
        return app.rebuild_projections(ws, actor)
    if op == "worker_tick":
        return tick(app.store, workspace_id=ws, advance_feed=bool(payload.get("advance_feed", True)))
    if op == "labs_live":
        snap = read_live_snapshot()
        if not snap:
            return {"error": "live snapshot unavailable", "broker": False, "read_only": True, "advanced": False}
        snap = dict(snap)
        snap["advanced"] = False
        snap["read_only"] = True
        snap["broker"] = False
        return snap
    if op == "labs_recorded":
        return {"runs": _paper_runs(), "broker": False, "recorded": True, "demo": False}
    if op == "record":
        kind = payload["kind"]
        record_id = args.id or payload["id"]
        record = app.store.get_record(ws, kind, record_id)
        app.require(ws, actor)
        if not record:
            return {"error": "not_found", "id": record_id}
        return record
    raise SystemExit(f"unknown op {op}")


if __name__ == "__main__":
    sys.exit(main())
