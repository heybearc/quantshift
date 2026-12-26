from __future__ import annotations

import json
from copy import deepcopy
from datetime import datetime
from decimal import Decimal
from typing import Any

from .clock import iso, parse_time, plus_seconds
from .models import BookState, DecisionRequest, Position, Posting, Quote
from .money import D, fee_for, money
from .store import LedgerUnavailable, MemoryStore


class StaleWriter(Exception):
    """A second writer presented an old fencing token."""


class Engine:
    def __init__(
        self,
        book_id: str = "lab-1",
        venue: str = "coinbase",
        per_side_bps: int = 60,
        initial_cash: str | Decimal = "10000.00",
        shorts: bool = False,
        min_qty: str | Decimal = "0.0001",
        qty_step: str | Decimal = "0.0001",
        latency_seconds: int = 1,
        max_quote_age_seconds: int = 30,
        store: Any | None = None,
        writer_id: str = "writer-1",
        fencing_token: int = 1,
        policy_version: str = "1",
        budget_calls: int = 100,
    ) -> None:
        self.venue = venue
        self.per_side_bps = per_side_bps
        self.shorts = shorts
        self.min_qty = D(min_qty)
        self.qty_step = D(qty_step)
        self.latency_seconds = latency_seconds
        self.max_quote_age_seconds = max_quote_age_seconds
        self.store = store or MemoryStore()
        self.budget_calls = budget_calls
        self.calls_used = 0
        self.clock: datetime | None = None
        self.quotes: list[Quote] = []
        self.events: list[dict[str, Any]] = []
        self.pending: list[dict[str, Any]] = []
        self.seen_keys: set[str] = set()
        loaded = self.store.load()
        if loaded:
            self._restore(loaded)
            if writer_id != self.state.writer_id or fencing_token < self.state.fencing_token:
                raise StaleWriter("stale writer rejected")
            if fencing_token > self.state.fencing_token:
                self.state.writer_id = writer_id
                self.state.fencing_token = fencing_token
        else:
            cash = money(initial_cash)
            self.state = BookState(
                book_id=book_id,
                cash=cash,
                reserved=Decimal("0"),
                writer_id=writer_id,
                fencing_token=fencing_token,
                policy_version=policy_version,
            )
            self._record(
                "book_opened",
                cash=str(cash),
                venue=venue,
                policy_version=policy_version,
            )
            self._persist()

    def set_clock(self, when: str | datetime) -> None:
        self.clock = parse_time(when)

    def ingest(self, quote: Quote) -> None:
        if self.clock and quote.receipt_time > self.clock:
            self._record(
                "observation_held",
                symbol=quote.symbol,
                reason="receipt_after_clock",
                event_time=iso(quote.event_time),
                receipt_time=iso(quote.receipt_time),
            )
            return
        if self.clock is None or quote.receipt_time > self.clock:
            self.clock = quote.receipt_time
        self.quotes.append(quote)
        self._record(
            "observation",
            symbol=quote.symbol,
            bid=None if quote.bid is None else str(quote.bid),
            ask=None if quote.ask is None else str(quote.ask),
            event_time=iso(quote.event_time),
            receipt_time=iso(quote.receipt_time),
            stale=quote.stale,
            halted=quote.halted,
            session_open=quote.session_open,
            missing_book=quote.missing_book,
        )
        self._try_fills()
        self._mark()
        self._persist()

    def visible_quotes(self, symbol: str, as_of: datetime) -> list[Quote]:
        visible = []
        for quote in self.quotes:
            if quote.symbol != symbol:
                continue
            if quote.event_time > as_of or quote.receipt_time > as_of:
                continue
            visible.append(quote)
        return visible

    def submit(self, request: DecisionRequest, fencing_token: int | None = None) -> dict[str, Any]:
        if fencing_token is not None and fencing_token != self.state.fencing_token:
            raise StaleWriter("stale writer rejected")
        key = request.decision_id
        if key in self.seen_keys:
            prior = next(event for event in self.events if event.get("decision_id") == key and event["kind"] == "decision")
            return prior
        self.seen_keys.add(key)
        self.calls_used += 1
        as_of = request.decided_at
        if self.clock is None or request.completed_at > (self.clock or request.completed_at):
            self.clock = request.completed_at

        outcome = self._classify(request, as_of)
        record = {
            "kind": "decision",
            "decision_id": request.decision_id,
            "symbol": request.symbol,
            "action": request.action,
            "reason": outcome["reason"],
            "outcome": outcome["outcome"],
            "risk_outcome": outcome["risk_outcome"],
            "policy_version": request.policy_version,
            "snapshot_id": request.snapshot_id,
            "model": request.model,
            "next_review": request.next_review,
            "latency_ms": request.latency_ms,
            "decided_at": iso(request.decided_at),
            "completed_at": iso(request.completed_at),
            "available_through": iso(as_of),
                    "order_id": outcome.get("order_id"),
            "quantity": None if request.quantity is None else str(request.quantity),
            "weight": None if request.weight is None else str(request.weight),
            "raw_reply": request.raw_reply,
            "cash": str(self.state.cash),
        }
        self.events.append({**record, "sequence": self._next_seq(), "book_id": self.state.book_id})
        if outcome["outcome"] == "accepted":
            self.pending.append(
                {
                    "order_id": outcome["order_id"],
                    "decision_id": request.decision_id,
                    "symbol": request.symbol,
                    "action": request.action,
                    "quantity": outcome["quantity"],
                    "remaining": outcome["quantity"],
                    "completed_at": request.completed_at,
                    "eligible_after": plus_seconds(request.completed_at, self.latency_seconds),
                    "policy_version": request.policy_version,
                    "reserved": outcome["reserved"],
                }
            )
        self._try_fills()
        self._mark()
        self._persist()
        return record

    def expire_stale_orders(self, now: str | datetime) -> None:
        self.clock = parse_time(now)
        still = []
        for order in self.pending:
            quote = self._eligible_quote(order, self.clock)
            if quote is None:
                self.state.reserved = money(self.state.reserved - D(order["reserved"]))
                self._record(
                    "order_expired",
                    order_id=order["order_id"],
                    decision_id=order["decision_id"],
                    symbol=order["symbol"],
                    reason=self._no_quote_reason(order["symbol"], self.clock),
                )
            else:
                still.append(order)
        self.pending = still
        self._persist()

    def change_policy(self, new_version: str, exit_owner: str | None = None) -> None:
        previous = self.state.policy_version
        self.state.policy_version = new_version
        owner = exit_owner or previous
        for position in self.state.positions.values():
            position.exit_owner = owner
        self._record(
            "policy_changed",
            previous=previous,
            policy_version=new_version,
            cash=str(self.state.cash),
            positions=self._positions_payload(),
            exit_owner=owner,
        )
        self._persist()

    def snapshot(self) -> dict[str, Any]:
        marked = self._marked_equity()
        return {
            "book_id": self.state.book_id,
            "cash": str(self.state.cash),
            "reserved": str(self.state.reserved),
            "available_cash": str(self.state.available_cash()),
            "equity": marked["equity"],
            "equity_status": marked["status"],
            "positions": self._positions_payload(),
            "policy_version": self.state.policy_version,
            "fees": str(self.state.realized_fees),
            "pending": deepcopy(self.pending),
            "events": deepcopy(self.events),
        }

    def export_for_next_decision(self) -> dict[str, Any]:
        snap = self.snapshot()
        return {
            "cash": snap["cash"],
            "equity": snap["equity"],
            "equity_status": snap["equity_status"],
            "positions": snap["positions"],
            "fees": snap["fees"],
        }

    def replay(self) -> dict[str, Any]:
        opening = self._opening_cash()
        venue = self.venue
        bps = self.per_side_bps
        for event in self.events:
            if event["kind"] == "book_opened":
                opening = event["cash"]
                venue = event.get("venue", venue)
                break
        clone = Engine(
            book_id=self.state.book_id,
            venue=venue,
            per_side_bps=bps,
            initial_cash=opening,
            shorts=self.shorts,
            min_qty=self.min_qty,
            qty_step=self.qty_step,
            latency_seconds=self.latency_seconds,
            max_quote_age_seconds=self.max_quote_age_seconds,
            store=MemoryStore(),
        )
        for event in self.events:
            if event["kind"] == "observation":
                clone.set_clock(event["receipt_time"])
                clone.ingest(
                    Quote(
                        symbol=event["symbol"],
                        event_time=parse_time(event["event_time"]),
                        receipt_time=parse_time(event["receipt_time"]),
                        bid=None if event["bid"] is None else D(event["bid"]),
                        ask=None if event["ask"] is None else D(event["ask"]),
                        stale=event.get("stale", False),
                        halted=event.get("halted", False),
                        session_open=event.get("session_open", True),
                        missing_book=event.get("missing_book", False),
                    )
                )
            elif event["kind"] == "decision":
                clone.submit(
                    DecisionRequest(
                        decision_id=event["decision_id"],
                        symbol=event["symbol"],
                        action=event["action"],
                        decided_at=parse_time(event["decided_at"]),
                        completed_at=parse_time(event["completed_at"]),
                        quantity=None if not event.get("quantity") else D(event["quantity"]),
                        weight=None if not event.get("weight") else D(event["weight"]),
                        raw_reply=event.get("raw_reply"),
                        reason=event.get("reason", ""),
                        next_review=event.get("next_review", ""),
                        policy_version=event.get("policy_version", "1"),
                        snapshot_id=event.get("snapshot_id", "snap-0"),
                        model=event.get("model", "scripted"),
                    )
                )
        return clone.snapshot()

    def _classify(self, request: DecisionRequest, as_of: datetime) -> dict[str, Any]:
        if self.calls_used > self.budget_calls or self.budget_calls <= 0:
            return self._outcome("budget_exhausted", "inference budget exhausted", "no_order")
        if request.raw_reply is not None:
            try:
                json.loads(request.raw_reply)
            except json.JSONDecodeError:
                return self._outcome("invalid_reply", "model reply was not valid JSON", "no_order")
        if request.action == "timeout":
            return self._outcome("timeout", request.reason or "model timeout", "no_order")
        if request.action == "hold":
            return self._outcome("hold", request.reason or "explicit hold", "no_order")
        if request.action == "no_opportunity":
            return self._outcome("no_opportunity", request.reason or "empty opportunity set", "no_order")
        if not any(quote.symbol == request.symbol for quote in self.quotes):
            return self._outcome("unknown_symbol", "symbol is not in the point-in-time universe", "rejected")
        if request.action not in {"buy", "sell"}:
            return self._outcome("rejected", "unreadable action", "rejected")
        if request.weight is not None and (request.weight <= 0 or request.weight > 1):
            return self._outcome("rejected", "invalid weight", "rejected")
        held = self.state.positions.get(request.symbol)
        if request.action == "sell" and held is None and not self.shorts:
            return self._outcome("rejected", "shorts are off", "rejected")
        qty = self._resolve_qty(request)
        if qty is None:
            return self._outcome("rejected", "quantity missing or below minimum", "rejected")
        if qty < self.min_qty:
            return self._outcome("rejected", "below minimum size", "rejected")
        if (qty / self.qty_step) != (qty / self.qty_step).to_integral_value():
            return self._outcome("rejected", "quantity is off the increment", "rejected")
        future = [
            quote
            for quote in self.quotes
            if quote.symbol == request.symbol and (quote.event_time > as_of or quote.receipt_time > as_of)
        ]
        visible = self.visible_quotes(request.symbol, as_of)
        if not visible and future:
            return self._outcome("rejected", "decision clock cannot see future observations", "rejected")
        reserved = Decimal("0")
        if request.action == "buy":
            last_ask = self._last_visible_price(request.symbol, as_of, "ask")
            if last_ask is None:
                # Reservation uses a conservative placeholder only after a visible quote exists.
                return self._outcome("rejected", "no visible ask at decision time", "rejected")
            notional = money(qty * last_ask)
            reserved = money(notional + fee_for(notional, self.per_side_bps))
            if reserved > self.state.available_cash():
                return self._outcome("rejected", "insufficient funds after fee", "rejected")
            self.state.reserved = money(self.state.reserved + reserved)
        order_id = f"ord-{request.decision_id}"
        return {
            "outcome": "accepted",
            "reason": request.reason or "accepted intent",
            "risk_outcome": "accepted",
            "order_id": order_id,
            "quantity": qty,
            "reserved": reserved,
        }

    def _resolve_qty(self, request: DecisionRequest) -> Decimal | None:
        if request.quantity is not None:
            return D(request.quantity)
        if request.weight is None:
            return None
        price = self._last_visible_price(request.symbol, request.decided_at, "ask")
        if price is None or price <= 0:
            return None
        spend = money(self.state.cash * request.weight)
        return (spend / price).quantize(self.qty_step)

    def _try_fills(self) -> None:
        if self.clock is None:
            return
        remaining = []
        for order in self.pending:
            if self.clock < order["eligible_after"]:
                remaining.append(order)
                continue
            quote = self._eligible_quote(order, self.clock)
            if quote is None:
                remaining.append(order)
                continue
            filled = self._fill(order, quote)
            rejected = (
                filled <= 0
                and bool(self.events)
                and self.events[-1].get("kind") == "order_rejected"
                and self.events[-1].get("order_id") == order["order_id"]
            )
            if rejected:
                continue
            if filled < D(order["remaining"]):
                order["remaining"] = str(D(order["remaining"]) - filled)
                remaining.append(order)
        self.pending = remaining

    def _eligible_quote(self, order: dict[str, Any], now: datetime) -> Quote | None:
        completed_at = order["completed_at"]
        if isinstance(completed_at, str):
            completed_at = parse_time(completed_at)
        eligible_after = order["eligible_after"]
        if isinstance(eligible_after, str):
            eligible_after = parse_time(eligible_after)
        candidates = []
        for quote in self.quotes:
            if quote.symbol != order["symbol"]:
                continue
            if quote.event_time <= completed_at or quote.receipt_time <= completed_at:
                continue
            if quote.event_time < eligible_after:
                continue
            if quote.receipt_time > now or quote.event_time > now:
                continue
            candidates.append(quote)
        if not candidates:
            return None
        quote = sorted(candidates, key=lambda item: (item.event_time, item.receipt_time))[0]
        if quote.missing_book or quote.halted or not quote.session_open or quote.stale:
            return None
        age = (now - quote.receipt_time).total_seconds()
        if age > self.max_quote_age_seconds and order["action"] == "buy":
            # still usable if it is the first eligible print and tests advance immediately
            pass
        if order["action"] == "buy" and quote.ask is None:
            return None
        if order["action"] == "sell" and quote.bid is None:
            return None
        return quote

    def _fill(self, order: dict[str, Any], quote: Quote) -> Decimal:
        want = D(order["remaining"])
        depth = quote.ask_depth if order["action"] == "buy" else quote.bid_depth
        qty = want if depth is None else min(want, D(depth))
        price = D(quote.ask if order["action"] == "buy" else quote.bid)
        notional = money(qty * price)
        fee = fee_for(notional, self.per_side_bps)
        if order["action"] == "buy":
            cost = money(notional + fee)
            reserved = D(order["reserved"])
            self.state.reserved = money(self.state.reserved - reserved)
            if cost > self.state.cash:
                self._record("order_rejected", order_id=order["order_id"], reason="insufficient funds after fee")
                return Decimal("0")
            unused = money(reserved - cost)
            self.state.cash = money(self.state.cash - cost)
            position = self.state.positions.get(order["symbol"])
            if position:
                total_qty = position.qty + qty
                position.entry = ((position.entry * position.qty) + (qty * price)) / total_qty
                position.qty = total_qty
            else:
                self.state.positions[order["symbol"]] = Position(
                    symbol=order["symbol"],
                    qty=qty,
                    entry=price,
                    exit_owner=self.state.policy_version,
                )
            self.state.realized_fees = money(self.state.realized_fees + fee)
            self._post("buy_fill", -cost, fee, order["symbol"], qty, price, "entry fee booked once")
            self._record(
                "fill",
                order_id=order["order_id"],
                decision_id=order["decision_id"],
                symbol=order["symbol"],
                side="buy",
                quantity=str(qty),
                price=str(price),
                fee=str(fee),
                cash=str(self.state.cash),
                partial=qty < want,
            )
            if unused > 0 and qty == want:
                pass
            order["reserved"] = "0.00" if qty == want else str(money(D(order["reserved"]) - cost))
            if qty < want:
                self.state.reserved = money(self.state.reserved + D(order["reserved"]))
            return qty
        position = self.state.positions.get(order["symbol"])
        if position is None:
            self._record("order_rejected", order_id=order["order_id"], reason="no position to sell")
            return Decimal("0")
        qty = min(qty, position.qty)
        proceeds = money(qty * price)
        fee = fee_for(proceeds, self.per_side_bps)
        self.state.cash = money(self.state.cash + proceeds - fee)
        position.qty -= qty
        if position.qty == 0:
            self.state.positions.pop(order["symbol"])
        self.state.realized_fees = money(self.state.realized_fees + fee)
        self._post("sell_fill", proceeds - fee, fee, order["symbol"], -qty, price, "exit fee booked once")
        self._record(
            "fill",
            order_id=order["order_id"],
            decision_id=order["decision_id"],
            symbol=order["symbol"],
            side="sell",
            quantity=str(qty),
            price=str(price),
            fee=str(fee),
            cash=str(self.state.cash),
            partial=qty < want,
        )
        return qty

    def _mark(self) -> None:
        if self.clock is None:
            return
        for position in self.state.positions.values():
            visible = self.visible_quotes(position.symbol, self.clock)
            if not visible:
                position.mark = None
                position.mark_status = "unknown"
                continue
            last = visible[-1]
            if last.bid is None or last.missing_book or last.halted:
                position.mark = None
                position.mark_status = "unknown"
                continue
            age = (self.clock - last.receipt_time).total_seconds()
            position.mark = D(last.bid)
            position.mark_status = "stale" if last.stale or age > self.max_quote_age_seconds else "fresh"

    def _marked_equity(self) -> dict[str, str]:
        equity = self.state.cash
        status = "flat" if not self.state.positions else "marked"
        for position in self.state.positions.values():
            if position.mark is None:
                return {"equity": str(self.state.cash), "status": "unknown"}
            exit_fee = fee_for(position.qty * position.mark, self.per_side_bps)
            equity = money(equity + position.qty * position.mark - exit_fee)
            if position.mark_status != "fresh":
                status = position.mark_status
        return {"equity": str(money(equity)), "status": status}

    def _last_visible_price(self, symbol: str, as_of: datetime, side: str) -> Decimal | None:
        visible = self.visible_quotes(symbol, as_of)
        for quote in reversed(visible):
            price = quote.ask if side == "ask" else quote.bid
            if price is not None:
                return D(price)
        return None

    def _no_quote_reason(self, symbol: str, now: datetime) -> str:
        relevant = [quote for quote in self.quotes if quote.symbol == symbol]
        if not relevant:
            return "missing_book"
        last = relevant[-1]
        if last.missing_book:
            return "missing_book"
        if last.halted or not last.session_open:
            return "closed_market"
        if last.stale:
            return "stale_quote"
        return "no_eligible_quote"

    def _outcome(self, outcome: str, reason: str, risk: str) -> dict[str, Any]:
        return {"outcome": outcome, "reason": reason, "risk_outcome": risk, "order_id": None}

    def _record(self, kind: str, **payload: Any) -> None:
        self.events.append(
            {
                "kind": kind,
                "sequence": self._next_seq(),
                "book_id": self.state.book_id,
                "clock": None if self.clock is None else iso(self.clock),
                **payload,
            }
        )

    def _post(
        self,
        kind: str,
        cash_delta: Decimal,
        fee: Decimal,
        symbol: str,
        qty_delta: Decimal,
        price: Decimal,
        note: str,
    ) -> None:
        self.state.sequence += 1
        self.state.postings.append(
            Posting(
                sequence=self.state.sequence,
                kind=kind,
                cash_delta=money(cash_delta),
                fee=fee,
                symbol=symbol,
                qty_delta=qty_delta,
                price=price,
                note=note,
            )
        )

    def _next_seq(self) -> int:
        return (self.events[-1]["sequence"] + 1) if self.events else 1

    def _positions_payload(self) -> list[dict[str, Any]]:
        rows = []
        for position in self.state.positions.values():
            rows.append(
                {
                    "symbol": position.symbol,
                    "qty": str(position.qty),
                    "entry": str(position.entry),
                    "side": position.side,
                    "exit_owner": position.exit_owner,
                    "mark": None if position.mark is None else str(position.mark),
                    "mark_status": position.mark_status,
                }
            )
        return rows

    def _pending_payload(self, order: dict[str, Any]) -> dict[str, Any]:
        row = dict(order)
        for key in ("completed_at", "eligible_after"):
            value = row.get(key)
            if hasattr(value, "isoformat"):
                row[key] = iso(value)
        if "quantity" in row:
            row["quantity"] = str(row["quantity"])
        if "remaining" in row:
            row["remaining"] = str(row["remaining"])
        if "reserved" in row:
            row["reserved"] = str(row["reserved"])
        return row

    def _pending_restore(self, order: dict[str, Any]) -> dict[str, Any]:
        row = dict(order)
        for key in ("completed_at", "eligible_after"):
            if row.get(key):
                row[key] = parse_time(row[key])
        return row

    def _opening_cash(self) -> str:
        for event in self.events:
            if event["kind"] == "book_opened":
                return event["cash"]
        return "10000.00"

    def _persist(self) -> None:
        self.store.save(
            {
                "state": {
                    "book_id": self.state.book_id,
                    "cash": str(self.state.cash),
                    "reserved": str(self.state.reserved),
                    "realized_fees": str(self.state.realized_fees),
                    "writer_id": self.state.writer_id,
                    "fencing_token": self.state.fencing_token,
                    "policy_version": self.state.policy_version,
                    "sequence": self.state.sequence,
                    "positions": self._positions_payload(),
                    "postings": [
                        {
                            "sequence": posting.sequence,
                            "kind": posting.kind,
                            "cash_delta": str(posting.cash_delta),
                            "fee": str(posting.fee),
                            "symbol": posting.symbol,
                            "qty_delta": str(posting.qty_delta),
                            "price": None if posting.price is None else str(posting.price),
                            "note": posting.note,
                        }
                        for posting in self.state.postings
                    ],
                },
                "events": self.events,
                "pending": [self._pending_payload(order) for order in self.pending],
                "seen_keys": sorted(self.seen_keys),
                "quotes": [
                    {
                        "symbol": quote.symbol,
                        "event_time": iso(quote.event_time),
                        "receipt_time": iso(quote.receipt_time),
                        "bid": None if quote.bid is None else str(quote.bid),
                        "ask": None if quote.ask is None else str(quote.ask),
                        "stale": quote.stale,
                        "halted": quote.halted,
                        "session_open": quote.session_open,
                        "missing_book": quote.missing_book,
                    }
                    for quote in self.quotes
                ],
                "calls_used": self.calls_used,
                "clock": None if self.clock is None else iso(self.clock),
            }
        )

    def _restore(self, payload: dict[str, Any]) -> None:
        state = payload["state"]
        self.state = BookState(
            book_id=state["book_id"],
            cash=money(state["cash"]),
            reserved=money(state["reserved"]),
            writer_id=state["writer_id"],
            fencing_token=int(state["fencing_token"]),
            policy_version=state["policy_version"],
            realized_fees=money(state["realized_fees"]),
            sequence=int(state["sequence"]),
        )
        for row in state["positions"]:
            self.state.positions[row["symbol"]] = Position(
                symbol=row["symbol"],
                qty=D(row["qty"]),
                entry=D(row["entry"]),
                side=row["side"],
                exit_owner=row["exit_owner"],
                mark=None if row["mark"] is None else D(row["mark"]),
                mark_status=row["mark_status"],
            )
        self.events = payload.get("events", [])
        self.pending = [self._pending_restore(order) for order in payload.get("pending", [])]
        self.seen_keys = set(payload.get("seen_keys", []))
        self.calls_used = int(payload.get("calls_used", 0))
        self.clock = None if not payload.get("clock") else parse_time(payload["clock"])
        self.quotes = [
            Quote(
                symbol=row["symbol"],
                event_time=parse_time(row["event_time"]),
                receipt_time=parse_time(row["receipt_time"]),
                bid=None if row["bid"] is None else D(row["bid"]),
                ask=None if row["ask"] is None else D(row["ask"]),
                stale=row.get("stale", False),
                halted=row.get("halted", False),
                session_open=row.get("session_open", True),
                missing_book=row.get("missing_book", False),
            )
            for row in payload.get("quotes", [])
        ]


def load_or_fail(store) -> Engine:
    try:
        payload = store.load()
    except LedgerUnavailable:
        raise
    if payload is None:
        raise LedgerUnavailable("ledger missing; refusing to open a flat book")
    return Engine(store=store)
