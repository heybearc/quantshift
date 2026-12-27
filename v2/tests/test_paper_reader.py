from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
import json
from unittest.mock import Mock

import pytest

from qs_v2.operating import paper_reader as reader
from qs_v2.operating.app import OperatingApp
from qs_v2.operating.paper_adapter import assert_paper_url
from qs_v2.operating.paper_sync import sync
from qs_v2.operating.store import TenantStore


@pytest.fixture
def paper(monkeypatch):
    monkeypatch.setenv("QS_GATE_BROKER_CONNECT", "1")
    monkeypatch.setenv("QS_PAPER_WORKSPACE", "ws-owner")
    monkeypatch.setenv("QS_PAPER_ACCOUNT_ID", "account-a")
    binding = reader.Binding("ws-owner", "alpaca", "account-a")
    client = reader.AlpacaPaperReader(binding, "test-key", "test-secret")
    responses = [
        {"id": "account-a", "currency": "USD", "status": "ACTIVE", "cash": "100.01"},
        [{"symbol": "ABC", "qty": "0.125"}],
        [{"client_order_id": "order-a", "symbol": "ABC", "side": "buy", "status": "new",
          "qty": "1", "filled_qty": "0"}],
    ]
    transport = Mock()
    monkeypatch.setattr(reader, "HTTPSConnection", transport)

    def next_response():
        return Mock(status=200, read=lambda limit: json.dumps(responses.pop(0)).encode())

    transport.return_value.getresponse.side_effect = next_response
    return client, binding, transport, responses


def test_disabled(paper, monkeypatch):
    client, binding, transport, _ = paper
    monkeypatch.delenv("QS_GATE_BROKER_CONNECT")
    with pytest.raises(reader.Unavailable):
        client.read(binding)
    transport.assert_not_called()


def test_other_workspace(paper):
    client, binding, transport, _ = paper
    with pytest.raises(reader.Unavailable):
        client.read(replace(binding, workspace="workspace-b"))
    transport.assert_not_called()


def test_only_read_calls_and_exact_amounts(paper):
    client, binding, transport, _ = paper
    snap = client.read(binding)
    assert snap.cash_usd == Decimal("100.01")
    assert snap.positions[0].quantity == Decimal("0.125")
    assert snap.orders[0].client_id == "order-a"
    assert all(c.args == ("paper-api.alpaca.markets",) for c in transport.call_args_list)
    assert [c.args for c in transport.return_value.request.call_args_list] == [
        ("GET", "/v2/account"), ("GET", "/v2/positions"), ("GET", "/v2/orders?status=open&limit=500")
    ]
    assert "test-secret" not in repr(client)
    assert not hasattr(client, "submit")


@pytest.mark.parametrize("change", [{"id": "other"}, {"environment": "live"}, {"cash": "NaN"}])
def test_bad_account_stops_before_positions(paper, change):
    client, binding, transport, responses = paper
    responses[0].update(change)
    with pytest.raises(reader.Unavailable):
        client.read(binding)
    assert transport.call_count == 1


def test_incomplete_orders(paper):
    client, binding, _, responses = paper
    responses[2] *= 500
    with pytest.raises(reader.Unavailable, match="incomplete_snapshot"):
        client.read(binding)


@pytest.mark.parametrize("status", [302, 401, 429, 503])
def test_fail_closed(paper, status):
    client, binding, transport, _ = paper
    transport.return_value.getresponse.side_effect = [Mock(status=status)]
    with pytest.raises(reader.Unavailable):
        client.read(binding)
    assert transport.call_count == 1


@pytest.mark.parametrize("url", ["https://api.alpaca.markets", "http://paper-api.alpaca.markets",
                                 "https://paper-api.alpaca.markets.invalid"])
def test_exact_origin(url):
    with pytest.raises(RuntimeError):
        assert_paper_url(url)


def test_reconcile(paper):
    client, binding, _, _ = paper
    current = client.read(binding)
    expected = replace(current, cash_usd=Decimal("0"), positions=(), orders=())
    assert reader.reconcile(expected, current, current.received_at) == ("cash", "positions", "open_orders")
    with pytest.raises(reader.Unavailable, match="stale"):
        reader.reconcile(expected, current, current.received_at + timedelta(seconds=31))
    with pytest.raises(reader.Unavailable, match="binding"):
        reader.reconcile(replace(expected, binding=replace(binding, workspace="other")), current, current.received_at)


def test_read_model(paper, tmp_path, monkeypatch):
    client, binding, transport, _ = paper
    app = OperatingApp(TenantStore(tmp_path / "test.db"))
    sync(app.store, client, binding)
    view = app.command("ws-owner", "operator")["paper"]
    assert view["cash"] == "100.01" and view["reconciliation"] == "pending"
    assert "account-a" not in json.dumps(view)
    assert app.overview("ws-owner", "owner")["paper"]["connected"]
    assert not app.command("ws-owner", "researcher")["paper"]["connected"]
    assert not app.adapter.connection()["connected"]
    assert not app.store.list_records("ws-owner", "intent")
    monkeypatch.setenv("QS_PAPER_ACCOUNT_ID", "other")
    assert not app.command("ws-owner", "owner")["paper"]["connected"]
    monkeypatch.setenv("QS_PAPER_ACCOUNT_ID", "account-a")
    assert transport.call_count == 3
    transport.return_value.getresponse.side_effect = TimeoutError("test-secret")
    with pytest.raises(reader.Unavailable, match="paper_snapshot_unavailable"):
        sync(app.store, client, binding)
    assert app.command("ws-owner", "owner")["paper"]["cash"] is None
    app.store.close()


def test_snapshot_expires_and_gate_revocation_hides_it(paper, tmp_path, monkeypatch):
    client, binding, transport, _ = paper
    app = OperatingApp(TenantStore(tmp_path / "test.db"))
    current = client.read(binding)
    source = Mock()
    source.read.return_value = current
    sync(app.store, source, binding, expected=current)
    assert app.command("ws-owner", "owner")["paper"]["reconciliation"] == "matched"
    monkeypatch.setenv("QS_GATE_BROKER_CONNECT", "0")
    assert not app.command("ws-owner", "owner")["paper"]["connected"]
    monkeypatch.setenv("QS_GATE_BROKER_CONNECT", "1")
    row = app.store.one("SELECT payload FROM paper_views")
    payload = json.loads(row["payload"])
    payload["last_sync"] = (current.received_at - timedelta(seconds=31)).isoformat()
    app.store.execute("UPDATE paper_views SET payload=?", (json.dumps(payload),))
    assert app.command("ws-owner", "owner")["paper"]["cash"] is None
    assert transport.call_count == 3
    app.store.close()
