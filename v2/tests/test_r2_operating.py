from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from qs_v2.live_feed import poll_public_tickers
from qs_v2.live_paper import advance_live_paper, read_live_snapshot
from qs_v2.operating.app import AccessDenied, OperatingApp
from qs_v2.operating.freshness import classify_quote, classify_sequence
from qs_v2.operating.gates import gate_status
from qs_v2.operating.paper_adapter import PaperAdapter, RecordingTransport, assert_paper_url
from qs_v2.operating.store import TenantStore
from qs_v2.operating.worker import WorkerFenceError, claim_lease, tick


NOW = datetime(2026, 12, 26, 12, 0, 0, tzinfo=timezone.utc)


def _app(tmp_path: Path) -> OperatingApp:
    return OperatingApp(TenantStore(tmp_path / "op.sqlite"))


def test_gates_default_off_and_real_capital_stays_off(monkeypatch):
    monkeypatch.delenv("QS_GATE_BROKER_CONNECT", raising=False)
    monkeypatch.delenv("QS_GATE_PAPER_ORDERS", raising=False)
    monkeypatch.setenv("QS_GATE_REAL_CAPITAL", "1")
    status = gate_status()
    assert status["gates"]["broker_connect"] is False
    assert status["gates"]["paper_orders"] is False
    assert status["gates"]["real_capital"] is False
    assert status["qs09"] is False


def test_empty_workspace_has_no_demo_cash(tmp_path: Path):
    app = _app(tmp_path)
    overview = app.overview("ws-owner", "owner")
    assert overview["demo"] is False
    assert overview["example_cash"] is None
    assert overview["paper"]["connected"] is False
    assert overview["paper"]["cash"] is None
    assert overview["paper"]["reason"] == "Paper account disconnected"
    labs = app.labs("ws-owner", "owner")
    assert labs["experiments"] == []
    assert labs["demo"] is False


def test_hypothesis_experiment_survives_restart(tmp_path: Path):
    db = tmp_path / "op.sqlite"
    app = OperatingApp(TenantStore(db))
    hyp = app.save_hypothesis("ws-owner", "researcher", {"title": "Held-out momentum", "question": "Does lookback survive costs?"})
    version = app.freeze_version("ws-owner", "researcher", {"hypothesis_id": hyp["id"]})
    experiment = app.run_experiment("ws-owner", "researcher", version["id"])
    digest = version["version_hash"]
    output = experiment["output_hash"]
    app.store.close()
    restarted = OperatingApp(TenantStore(db))
    restored = restarted.store.get_record("ws-owner", "version", version["id"])
    restored_exp = restarted.store.get_record("ws-owner", "experiment", experiment["id"])
    assert restored["version_hash"] == digest
    assert restored_exp["output_hash"] == output
    assert restored_exp["held_out"] is True
    assert restored_exp["future_data"] is False
    assert restored_exp["authority_granted"] is False
    assert set(restored_exp["baselines"]) == {"cash", "btc", "baseline"}


def test_researcher_cannot_self_approve_and_reviewer_can_return(tmp_path: Path):
    app = _app(tmp_path)
    version = app.freeze_version("ws-owner", "researcher", {})
    experiment = app.run_experiment("ws-owner", "researcher", version["id"])
    app.submit_evidence("ws-owner", "researcher", version["id"], experiment["id"])
    denied = app.review("ws-owner", "researcher", version["id"], "approve", "looks good")
    assert denied["allowed"] is False
    assert denied["reason"] == "self_approval_refused"
    returned = app.review("ws-owner", "reviewer", version["id"], "reject", "held-out sample too thin")
    assert returned["allowed"] is True
    assert returned["version"]["status"] == "rejected"
    assert returned["version"]["approval"]["reasons"] == "held-out sample too thin"


def test_material_edit_invalidates_approval_and_blocks_mandate(tmp_path: Path):
    app = _app(tmp_path)
    version = app.freeze_version("ws-owner", "researcher", {})
    experiment = app.run_experiment("ws-owner", "researcher", version["id"])
    app.submit_evidence("ws-owner", "researcher", version["id"], experiment["id"])
    approved = app.review("ws-owner", "reviewer", version["id"], "approve", "independent")
    assert approved["version"]["status"] == "approved"
    mandate = app.grant_mandate("ws-owner", "owner", version["id"])
    assert mandate["allowed"] is True
    edited = app.edit_version("ws-owner", "researcher", version["id"], {"lookback": 9})
    old = app.store.get_record("ws-owner", "version", version["id"])
    assert old["status"] == "invalidated"
    blocked = app.grant_mandate("ws-owner", "owner", version["id"])
    assert blocked["allowed"] is False
    risk = app.risk_check("ws-owner", mandate["mandate"]["id"], {"notional": "10"}, {"symbol": "BTC-USD"})
    assert risk["allowed"] is False
    assert edited["approval"] is None


def test_second_workspace_cannot_read_or_export(tmp_path: Path):
    app = _app(tmp_path)
    version = app.freeze_version("ws-owner", "researcher", {})
    other = app.onboard("Second", "guest", disclosure=True)
    try:
        app.labs(other["workspace_id"], "owner")
        raise AssertionError("cross-account read should fail")
    except AccessDenied:
        pass
    try:
        app.export(other["workspace_id"], "owner")
        raise AssertionError("cross-account export of owner records should fail")
    except AccessDenied:
        pass
    guest_labs = app.labs(other["workspace_id"], "guest")
    assert guest_labs["versions"] == []
    app.revoke("ws-owner", "researcher", "owner")
    try:
        app.overview("ws-owner", "researcher")
        raise AssertionError("revoked member should fail")
    except AccessDenied:
        pass
    assert version["id"]


def test_freshness_blocks_missing_future_stale_crossed_and_out_of_order():
    missing = classify_quote({"symbol": "BTC-USD", "bid": "1", "ask": "2", "receipt_time": NOW.isoformat()}, now=NOW)
    assert missing["reason"] == "missing_event_time"
    future = classify_quote(
        {
            "symbol": "BTC-USD",
            "bid": "1",
            "ask": "2",
            "event_time": (NOW + timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "receipt_time": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
        now=NOW,
        use="execution",
    )
    assert future["reason"] == "future_event_time"
    stale = classify_quote(
        {
            "symbol": "BTC-USD",
            "bid": "1",
            "ask": "2",
            "event_time": (NOW - timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "receipt_time": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
        now=NOW,
        use="execution",
    )
    assert stale["reason"] == "stale"
    crossed = classify_quote(
        {
            "symbol": "BTC-USD",
            "bid": "3",
            "ask": "2",
            "event_time": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "receipt_time": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"),
        },
        now=NOW,
    )
    assert crossed["reason"] == "crossed_book"
    ordered = classify_sequence(
        [
            {
                "symbol": "BTC-USD",
                "bid": "1",
                "ask": "2",
                "event_time": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "receipt_time": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"),
            },
            {
                "symbol": "BTC-USD",
                "bid": "1",
                "ask": "2",
                "event_time": (NOW - timedelta(seconds=5)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "receipt_time": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"),
            },
        ],
        now=NOW,
    )
    assert ordered[1]["reason"] == "out_of_order"


def test_live_feed_missing_and_future_times_are_not_fresh():
    books = {
        "BTC-USD": {"bid": "100.00", "ask": "100.10", "price": "100.00", "volume": "1"},
    }
    poll = poll_public_tickers(symbols=("BTC-USD",), fetch=lambda url: books["BTC-USD"], now=NOW)
    assert poll["quotes"][0]["stale"] is True
    assert poll["quotes"][0]["freshness"] == "missing_event_time"
    future_books = {
        "BTC-USD": {
            "bid": "100.00",
            "ask": "100.10",
            "price": "100.00",
            "time": (NOW + timedelta(minutes=10)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "volume": "1",
        }
    }
    future = poll_public_tickers(symbols=("BTC-USD",), fetch=lambda url: future_books["BTC-USD"], now=NOW)
    assert future["quotes"][0]["stale"] is True
    assert future["quotes"][0]["freshness"] == "future_event_time"


def test_ui_read_does_not_advance_live_books(tmp_path: Path):
    books = {
        symbol: {
            "bid": "200.00",
            "ask": "200.20",
            "price": "200.00",
            "time": NOW.strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
            "volume": "1",
        }
        for symbol in ("BTC-USD", "ETH-USD", "SOL-USD", "XRP-USD", "DOGE-USD", "ADA-USD", "AVAX-USD", "LINK-USD")
    }

    def fetch(url: str):
        if "/market/products" in url:
            rows = []
            for index, symbol in enumerate(books):
                base, quote = symbol.split("-")
                rows.append(
                    {
                        "product_id": symbol,
                        "base_currency_id": base,
                        "quote_currency_id": quote,
                        "status": "online",
                        "trading_disabled": False,
                        "approximate_quote_24h_volume": str(1000 - index),
                    }
                )
            return {"products": rows, "pagination": {"has_next": False}}
        symbol = url.split("/products/")[1].split("/")[0]
        return books[symbol]

    first = advance_live_paper(root=tmp_path, fetch=fetch, now=NOW, force=True)
    snap = read_live_snapshot(root=tmp_path)
    assert snap is not None
    assert snap["advanced"] is False
    assert snap["polled_at"] == first["polled_at"]
    again = read_live_snapshot(root=tmp_path)
    assert again["polled_at"] == first["polled_at"]
    assert again["runs"]["live"]["events"] == first["runs"]["live"]["events"]


def test_worker_continues_without_viewers_and_fences_second_owner(tmp_path: Path):
    store = TenantStore(tmp_path / "op.sqlite")
    OperatingApp(store)
    first = tick(store, live_path=tmp_path / "live", advance_feed=False)
    assert first["orders_submitted"] is False
    try:
        claim_lease(store, "ws-owner", "worker-other")
        raise AssertionError("second worker should be fenced")
    except WorkerFenceError:
        pass
    second = tick(store, owner="worker-local", live_path=tmp_path / "live", advance_feed=False)
    assert second["lease"]["owner"] == "worker-local"


def test_paper_adapter_refuses_live_endpoint_and_stays_disconnected():
    try:
        assert_paper_url("https://api.alpaca.markets")
        raise AssertionError("live endpoint should be refused")
    except RuntimeError:
        pass
    adapter = PaperAdapter()
    status = adapter.connection()
    assert status["connected"] is False
    assert status["cash"] is None
    submitted = adapter.submit({"client_order_id": "cli-1"})
    assert submitted["allowed"] is False
    assert submitted["manufactured"] is False


def test_expired_mandate_and_limits_deny_dispatch(tmp_path: Path, monkeypatch):
    app = _app(tmp_path)
    version = app.freeze_version("ws-owner", "researcher", {})
    experiment = app.run_experiment("ws-owner", "researcher", version["id"])
    app.submit_evidence("ws-owner", "researcher", version["id"], experiment["id"])
    app.review("ws-owner", "reviewer", version["id"], "approve", "ok")
    granted = app.grant_mandate("ws-owner", "owner", version["id"], hours=24)
    mandate_id = granted["mandate"]["id"]
    mandate = app.store.get_record("ws-owner", "mandate", mandate_id)
    mandate["expires_at"] = "2020-01-01T00:00:00Z"
    app.store.put_record("ws-owner", "mandate", mandate_id, mandate)
    quote = {
        "symbol": "BTC-USD",
        "bid": "100.00",
        "ask": "100.10",
        "event_time": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "receipt_time": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    expired = app.risk_check("ws-owner", mandate_id, {"notional": "10"}, quote)
    assert expired["reason"] == "mandate_expired"
    mandate["expires_at"] = (datetime.now(timezone.utc) + timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    app.store.put_record("ws-owner", "mandate", mandate_id, mandate)
    over = app.risk_check("ws-owner", mandate_id, {"notional": "9999"}, quote)
    assert over["reason"] == "position_limit"


def test_ack_interrupt_reconciles_without_duplicate_and_partial_updates(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("QS_GATE_BROKER_CONNECT", "1")
    monkeypatch.setenv("QS_GATE_PAPER_ORDERS", "1")
    transport = RecordingTransport(
        {
            "environment": "paper",
            "account_alias": "paper-test",
            "cash": "10000.00",
            "positions": [],
            "open_orders": [],
        }
    )
    transport.fail_ack = True
    app = OperatingApp(TenantStore(tmp_path / "op.sqlite"), PaperAdapter(transport))
    version = app.freeze_version("ws-owner", "researcher", {})
    experiment = app.run_experiment("ws-owner", "researcher", version["id"])
    app.submit_evidence("ws-owner", "researcher", version["id"], experiment["id"])
    app.review("ws-owner", "reviewer", version["id"], "approve", "ok")
    mandate = app.grant_mandate("ws-owner", "owner", version["id"])
    quote = {
        "symbol": "BTC-USD",
        "bid": "100.00",
        "ask": "100.10",
        "event_time": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "receipt_time": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    intent = app.persist_intent(
        "ws-owner",
        "operator",
        mandate["mandate"]["id"],
        {"symbol": "BTC/USD", "qty": "0.01", "notional": "10", "client_order_id": "cli-ack"},
        quote,
    )
    assert intent["status"] == "ack_interrupted"
    transport.fail_ack = False
    transport.orders["cli-ack"] = {
        "id": "prov-cli-ack",
        "client_order_id": "cli-ack",
        "status": "accepted",
        "fills": [],
    }
    reconciled = app.reconcile_intent("ws-owner", "operator", "cli-ack")
    assert reconciled["provider_order_id"] == "prov-cli-ack"
    assert len(transport.submissions) == 1
    partial = app.apply_provider_update(
        "ws-owner",
        {
            "client_order_id": "cli-ack",
            "status": "partially_filled",
            "fills": [{"id": "f1", "qty": "0.004", "price": "100.10"}],
        },
    )
    duplicate = app.apply_provider_update(
        "ws-owner",
        {
            "client_order_id": "cli-ack",
            "status": "partially_filled",
            "fills": [{"id": "f1", "qty": "0.004", "price": "100.10"}],
        },
    )
    assert len(partial["intent"]["fills"]) == 1
    assert len(duplicate["intent"]["fills"]) == 1
    rejected = app.apply_provider_update("ws-owner", {"client_order_id": "cli-ack", "status": "rejected", "fills": []})
    replay = app.apply_provider_update("ws-owner", {"client_order_id": "cli-ack", "status": "accepted", "fills": []})
    assert rejected["intent"]["status"] == "rejected"
    assert replay["intent"]["status"] == "rejected"
    assert replay["intent"]["manufactured"] is False


def test_restore_rebuilds_without_replaying_orders(tmp_path: Path):
    app = _app(tmp_path)
    app.save_hypothesis("ws-owner", "researcher", {"title": "keep"})
    backup = tmp_path / "backup.sqlite"
    app.store.backup(backup)
    rebuilt = app.rebuild_projections("ws-owner", "owner")
    assert rebuilt["orders_replayed"] is False
    restored = OperatingApp(TenantStore(backup))
    assert restored.labs("ws-owner", "owner")["hypotheses"]


def test_feedback_creates_new_research_question(tmp_path: Path):
    app = _app(tmp_path)
    app.store.put_record("ws-owner", "journal", "jnl-1", {"id": "jnl-1", "status": "rejected"})
    follow = app.feedback_to_labs("ws-owner", "researcher", "jnl-1", "Why was the paper entry rejected?")
    assert follow["observation_id"] == "jnl-1"
    arena = app.arena("ws-owner", "owner")
    assert arena["research_only"] is True
    assert arena["paid_calls"] is False
