from __future__ import annotations

from typing import Any, Protocol
from urllib.parse import urlparse

from .gates import gate_status, require_gate


PAPER_BASE = "https://paper-api.alpaca.markets"
LIVE_HOSTS = {"api.alpaca.markets", "api.alpaca.markets."}


class PaperTransport(Protocol):
    def request(self, method: str, path: str) -> dict[str, Any]:
        ...


class DisconnectedTransport:
    def request(self, method: str, path: str) -> dict[str, Any]:
        raise RuntimeError("paper_account_disconnected")


class RecordingTransport:
    """Test double. Records lookups. Never invents a fill."""

    def __init__(self, account: dict[str, Any] | None = None) -> None:
        self.account = account or {
            "environment": "paper",
            "account_alias": "paper-test",
            "cash": None,
            "positions": [],
            "open_orders": [],
        }
        self.orders: dict[str, dict[str, Any]] = {}
        self.submissions: list[dict[str, Any]] = []
        self.fail_ack = False

    def request(self, method: str, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        if method == "GET" and path == "/v2/account":
            return dict(self.account)
        if method == "GET" and path.startswith("/v2/orders/"):
            client_id = path.rsplit("/", 1)[-1]
            order = self.orders.get(client_id)
            if not order:
                return {"status": "missing"}
            return dict(order)
        if method == "POST" and path == "/v2/orders":
            payload = dict(body or {})
            self.submissions.append(payload)
            if self.fail_ack:
                raise TimeoutError("acknowledgment_interrupted")
            client_id = str(payload["client_order_id"])
            if client_id in self.orders:
                return dict(self.orders[client_id])
            order = {
                "id": f"prov-{client_id}",
                "client_order_id": client_id,
                "status": "accepted",
                "filled_qty": "0",
                "fills": [],
            }
            self.orders[client_id] = order
            return dict(order)
        raise RuntimeError(f"unsupported paper call {method} {path}")


def assert_paper_url(url: str) -> None:
    host = urlparse(url).hostname or ""
    if host in LIVE_HOSTS or "paper-api.alpaca.markets" not in host:
        raise RuntimeError("live_or_unknown_endpoint_refused")


class PaperAdapter:
    def __init__(self, transport: PaperTransport | None = None, base_url: str = PAPER_BASE) -> None:
        assert_paper_url(base_url)
        self.base_url = base_url
        self.transport = transport or DisconnectedTransport()

    def connection(self) -> dict[str, Any]:
        gates = gate_status()
        blocked = require_gate("broker_connect")
        if blocked:
            return {
                "connected": False,
                "environment": "paper",
                "endpoint": self.base_url,
                "account_alias": None,
                "cash": None,
                "positions": [],
                "open_orders": [],
                "last_sync": None,
                "reason": "Paper account disconnected",
                "detail": blocked["reason"],
                "gates": gates["gates"],
            }
        try:
            account = self.transport.request("GET", "/v2/account")
        except Exception as exc:
            return {
                "connected": False,
                "environment": "paper",
                "endpoint": self.base_url,
                "account_alias": None,
                "cash": None,
                "positions": [],
                "open_orders": [],
                "last_sync": None,
                "reason": "Paper account disconnected",
                "detail": str(exc),
                "gates": gates["gates"],
            }
        if account.get("environment") not in (None, "paper"):
            return {
                "connected": False,
                "environment": "refused",
                "reason": "non_paper_environment_refused",
                "cash": None,
                "positions": [],
                "open_orders": [],
            }
        return {
            "connected": True,
            "environment": "paper",
            "endpoint": self.base_url,
            "account_alias": account.get("account_alias") or account.get("id"),
            "cash": account.get("cash"),
            "positions": account.get("positions") or [],
            "open_orders": account.get("open_orders") or [],
            "last_sync": account.get("last_sync"),
            "reason": None,
            "gates": gates["gates"],
        }

    def submit(self, intent: dict[str, Any]) -> dict[str, Any]:
        blocked = require_gate("paper_orders")
        if blocked:
            return {"allowed": False, "reason": blocked["reason"], "fill": None, "manufactured": False}
        connect = require_gate("broker_connect")
        if connect:
            return {"allowed": False, "reason": connect["reason"], "fill": None, "manufactured": False}
        if not hasattr(self.transport, "request"):
            return {"allowed": False, "reason": "paper_account_disconnected", "fill": None}
        try:
            if isinstance(self.transport, RecordingTransport):
                order = self.transport.request("POST", "/v2/orders", intent)
            else:
                order = self.transport.request("POST", "/v2/orders")
        except TimeoutError:
            return {
                "allowed": False,
                "reason": "acknowledgment_interrupted",
                "client_order_id": intent.get("client_order_id"),
                "lookup_required": True,
                "fill": None,
                "manufactured": False,
            }
        except Exception as exc:
            return {"allowed": False, "reason": str(exc), "fill": None, "manufactured": False}
        fills = order.get("fills") or []
        return {
            "allowed": True,
            "provider_order": order,
            "fills": fills,
            "manufactured": False,
            "reason": None if fills else "accepted_unfilled",
        }

    def lookup(self, client_order_id: str) -> dict[str, Any]:
        blocked = require_gate("broker_connect")
        if blocked:
            return {"found": False, "reason": blocked["reason"]}
        try:
            if isinstance(self.transport, RecordingTransport):
                order = self.transport.request("GET", f"/v2/orders/{client_order_id}")
            else:
                order = self.transport.request("GET", f"/v2/orders/{client_order_id}")
        except Exception as exc:
            return {"found": False, "reason": str(exc)}
        if order.get("status") == "missing":
            return {"found": False, "reason": "provider_order_missing"}
        return {"found": True, "order": order, "manufactured": False}
