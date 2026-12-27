"""Paper-only reads. The web process never constructs an authenticated client."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from http.client import HTTPSConnection
from typing import Protocol

from .gates import require_gate


@dataclass(frozen=True)
class Binding:
    workspace: str
    provider: str
    account_id: str = field(repr=False)


@dataclass(frozen=True)
class Position:
    symbol: str
    quantity: Decimal


@dataclass(frozen=True)
class OpenOrder:
    client_id: str
    symbol: str
    side: str
    status: str
    quantity: Decimal | None
    notional: Decimal | None
    filled: Decimal


@dataclass(frozen=True)
class Snapshot:
    binding: Binding
    cash_usd: Decimal
    positions: tuple[Position, ...]
    orders: tuple[OpenOrder, ...]
    received_at: datetime


class PaperReader(Protocol):
    def read(self, binding: Binding) -> Snapshot: ...


class Unavailable(RuntimeError):
    pass


def _text(row: dict, key: str) -> str:
    value = row[key]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(key)
    return value


def _amount(row: dict, key: str) -> Decimal:
    value = Decimal(_text(row, key))
    if not value.is_finite():
        raise ValueError(key)
    return value


def _order(row: dict) -> OpenOrder:
    qty = _amount(row, "qty") if row.get("qty") is not None else None
    notional = _amount(row, "notional") if row.get("notional") is not None else None
    filled = _amount(row, "filled_qty")
    if ((qty is None) == (notional is None) or (qty or notional or 0) <= 0
            or filled < 0 or (qty is not None and filled > qty) or row["side"] not in ("buy", "sell")):
        raise ValueError("invalid_order")
    return OpenOrder(_text(row, "client_order_id"), _text(row, "symbol"), row["side"],
                     _text(row, "status"), qty, notional, filled)


@dataclass(frozen=True)
class AlpacaPaperReader:
    binding: Binding
    key: str = field(repr=False)
    secret: str = field(repr=False)

    def _get(self, path: str):
        if require_gate("broker_connect") or path not in {
            "/v2/account", "/v2/positions", "/v2/orders?status=open&limit=500"
        }:
            raise Unavailable("paper_read_refused")
        conn = HTTPSConnection("paper-api.alpaca.markets", timeout=5)
        try:
            conn.request("GET", path, headers={
                "APCA-API-KEY-ID": self.key, "APCA-API-SECRET-KEY": self.secret,
                "Accept": "application/json",
            })
            response = conn.getresponse()
            if response.status != 200:
                raise Unavailable("paper_response_refused")
            body = response.read(2_000_001)
            if len(body) > 2_000_000:
                raise Unavailable("paper_response_too_large")
            return json.loads(body)
        finally:
            conn.close()

    def read(self, binding: Binding) -> Snapshot:
        if (binding != self.binding or binding.provider != "alpaca"
                or not all(s.strip() for s in (binding.workspace, binding.account_id, self.key, self.secret))
                or require_gate("broker_connect")):
            raise Unavailable("paper_read_refused")
        try:
            account = self._get("/v2/account")
            if (account["id"] != binding.account_id or account["currency"] != "USD"
                    or account["status"] != "ACTIVE" or account.get("environment", "paper") != "paper"):
                raise Unavailable("paper_account_refused")
            cash = _amount(account, "cash")
            positions = self._get("/v2/positions")
            orders = self._get("/v2/orders?status=open&limit=500")
            if not isinstance(positions, list) or not isinstance(orders, list) or len(orders) >= 500:
                raise Unavailable("incomplete_snapshot")
            holdings = tuple(Position(_text(p, "symbol"), _amount(p, "qty")) for p in positions)
            pending = tuple(_order(o) for o in orders)
            if (len({p.symbol for p in holdings}) != len(holdings)
                    or len({o.client_id for o in pending}) != len(pending)):
                raise Unavailable("duplicate_records")
            return Snapshot(binding, cash, holdings, pending, datetime.now(timezone.utc))
        except Unavailable:
            raise
        except Exception:
            raise Unavailable("paper_snapshot_unavailable") from None


def reconcile(expected: Snapshot, observed: Snapshot, now: datetime) -> tuple[str, ...]:
    """Compare an independent projection with the provider without inferring fills."""
    if expected.binding != observed.binding:
        raise Unavailable("binding_mismatch")
    if not 0 <= (now - observed.received_at).total_seconds() <= 30:
        raise Unavailable("stale_snapshot")
    differences = []
    if expected.cash_usd != observed.cash_usd:
        differences.append("cash")
    if sorted(expected.positions, key=lambda p: p.symbol) != sorted(observed.positions, key=lambda p: p.symbol):
        differences.append("positions")
    if sorted(expected.orders, key=lambda o: o.client_id) != sorted(observed.orders, key=lambda o: o.client_id):
        differences.append("open_orders")
    return tuple(differences)
