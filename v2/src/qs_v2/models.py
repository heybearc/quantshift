from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Any


@dataclass
class Quote:
    symbol: str
    event_time: datetime
    receipt_time: datetime
    bid: Decimal | None = None
    ask: Decimal | None = None
    bid_depth: Decimal | None = None
    ask_depth: Decimal | None = None
    halted: bool = False
    session_open: bool = True
    stale: bool = False
    missing_book: bool = False


@dataclass
class DecisionRequest:
    decision_id: str
    symbol: str
    action: str
    decided_at: datetime
    completed_at: datetime
    quantity: Decimal | None = None
    weight: Decimal | None = None
    reason: str = ""
    next_review: str = ""
    policy_version: str = "1"
    snapshot_id: str = "snap-0"
    model: str = "scripted"
    raw_reply: str | None = None
    latency_ms: int = 0


@dataclass
class Position:
    symbol: str
    qty: Decimal
    entry: Decimal
    side: str = "long"
    exit_owner: str = "1"
    mark: Decimal | None = None
    mark_status: str = "unknown"


@dataclass
class Posting:
    sequence: int
    kind: str
    cash_delta: Decimal
    fee: Decimal
    symbol: str | None
    qty_delta: Decimal
    price: Decimal | None
    note: str


@dataclass
class BookState:
    book_id: str
    cash: Decimal
    reserved: Decimal
    positions: dict[str, Position] = field(default_factory=dict)
    postings: list[Posting] = field(default_factory=list)
    sequence: int = 0
    writer_id: str = "writer-1"
    fencing_token: int = 1
    policy_version: str = "1"
    realized_fees: Decimal = Decimal("0")

    def available_cash(self) -> Decimal:
        return self.cash - self.reserved


def event_dict(**payload: Any) -> dict[str, Any]:
    return payload
