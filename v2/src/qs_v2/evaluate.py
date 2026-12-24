from __future__ import annotations

from decimal import Decimal
from typing import Any

from .money import D, money


def score_book(snapshot: dict[str, Any], window_start: str | None = None, window_end: str | None = None) -> dict[str, Any]:
    events = snapshot.get("events") or []
    fills = [event for event in events if event["kind"] == "fill"]
    if window_start or window_end:
        fills = [
            event
            for event in fills
            if (window_start is None or event.get("clock", "") >= window_start)
            and (window_end is None or event.get("clock", "") < window_end)
        ]
    sells = [event for event in fills if event.get("side") == "sell"]
    buys = [event for event in fills if event.get("side") == "buy"]
    fees = money(sum((D(event["fee"]) for event in fills), Decimal("0")))
    ending = money(snapshot["cash"])
    opening = money("10000.00")
    for event in events:
        if event["kind"] == "book_opened":
            opening = money(event["cash"])
            break
    net = money(ending - opening) if not snapshot.get("positions") else money(D(snapshot["equity"]) - opening)
    closed = len(sells)
    wins = 0
    losses = 0
    # Pair simple round trips by sequence for the fixture books.
    buy_cost = Decimal("0")
    pnls: list[Decimal] = []
    for event in fills:
        if event["side"] == "buy":
            buy_cost = money(D(event["quantity"]) * D(event["price"]) + D(event["fee"]))
        elif event["side"] == "sell" and buy_cost:
            proceeds = money(D(event["quantity"]) * D(event["price"]) - D(event["fee"]))
            pnl = money(proceeds - buy_cost)
            pnls.append(pnl)
            if pnl > 0:
                wins += 1
            elif pnl < 0:
                losses += 1
            buy_cost = Decimal("0")
    gross_wins = sum((pnl for pnl in pnls if pnl > 0), Decimal("0"))
    gross_losses = abs(sum((pnl for pnl in pnls if pnl < 0), Decimal("0")))
    profit_factor = None if gross_losses == 0 else float(gross_wins / gross_losses)
    curve = marked_curve(snapshot)
    drawdown = max_drawdown(curve)
    return {
        "opening_cash": str(opening),
        "ending_cash": str(ending),
        "net": str(net),
        "fees": str(fees),
        "closes": closed,
        "buys": len(buys),
        "wins": wins,
        "losses": losses,
        "profit_factor": profit_factor,
        "profit_factor_status": "undefined" if profit_factor is None else "defined",
        "max_drawdown_pct": drawdown,
        "sample_size": closed,
        "approval": "insufficient_evidence" if closed < 1 or profit_factor is None else "scored",
        "curve": curve,
    }


def marked_curve(snapshot: dict[str, Any]) -> list[dict[str, str]]:
    cash = money("10000.00")
    points = []
    positions: dict[str, dict[str, Decimal]] = {}
    last_bid: dict[str, Decimal] = {}
    for event in snapshot.get("events") or []:
        if event["kind"] == "book_opened":
            cash = money(event["cash"])
            points.append({"t": event.get("clock") or "open", "equity": str(cash), "status": "flat"})
        elif event["kind"] == "observation":
            if event.get("missing_book") or event.get("bid") is None:
                if positions:
                    points.append({"t": event["event_time"], "equity": str(cash), "status": "unknown"})
                continue
            last_bid[event["symbol"]] = D(event["bid"])
            equity, status = _equity(cash, positions, last_bid)
            points.append({"t": event["event_time"], "equity": str(equity), "status": status})
        elif event["kind"] == "fill":
            cash = money(event["cash"])
            symbol = event["symbol"]
            qty = D(event["quantity"])
            if event["side"] == "buy":
                positions[symbol] = {"qty": qty, "entry": D(event["price"])}
            else:
                positions.pop(symbol, None)
            equity, status = _equity(cash, positions, last_bid)
            points.append({"t": event.get("clock") or event.get("decision_id"), "equity": str(equity), "status": status})
    return points


def max_drawdown(curve: list[dict[str, str]]) -> float:
    peak = None
    worst = 0.0
    for point in curve:
        if point["status"] == "unknown":
            continue
        value = float(point["equity"])
        peak = value if peak is None else max(peak, value)
        if peak:
            worst = min(worst, (value - peak) / peak * 100)
    return round(worst, 4)


def _equity(cash: Decimal, positions: dict[str, dict[str, Decimal]], last_bid: dict[str, Decimal]) -> tuple[Decimal, str]:
    equity = cash
    status = "flat" if not positions else "marked"
    for symbol, position in positions.items():
        bid = last_bid.get(symbol)
        if bid is None:
            return cash, "unknown"
        equity = money(equity + position["qty"] * bid)
    return money(equity), status


def compare_books(left: dict[str, Any], right: dict[str, Any]) -> dict[str, Any]:
    left_score = score_book(left)
    right_score = score_book(right)
    return {
        "left_net": left_score["net"],
        "right_net": right_score["net"],
        "paired_difference": str(money(D(left_score["net"]) - D(right_score["net"]))),
        "authority_conferred": False,
    }


def closed_trade_pnls(snapshot: dict[str, Any]) -> list[Decimal]:
    fills = [event for event in snapshot.get("events") or [] if event["kind"] == "fill"]
    buy_cost = Decimal("0")
    pnls: list[Decimal] = []
    for event in fills:
        if event["side"] == "buy":
            buy_cost = money(D(event["quantity"]) * D(event["price"]) + D(event["fee"]))
        elif event["side"] == "sell" and buy_cost:
            proceeds = money(D(event["quantity"]) * D(event["price"]) - D(event["fee"]))
            pnls.append(money(proceeds - buy_cost))
            buy_cost = Decimal("0")
    return pnls


def robustness_report(pair: dict[str, Any]) -> dict[str, Any]:
    architect = pair["architect"]["book"]
    autonomous = pair["autonomous"]["book"]
    architect_score = score_book(architect)
    autonomous_score = score_book(autonomous)
    pnls = closed_trade_pnls(architect)
    net = money(architect_score["net"])
    top = max(pnls, key=lambda item: abs(item)) if pnls else Decimal("0")
    without = money(net - top) if pnls else net
    share = None if not pnls or net == 0 else float(abs(top) / abs(net))
    architect_net = money(architect_score["net"])
    autonomous_net = money(autonomous_score["net"])
    smaller = architect_net if architect_net > autonomous_net else autonomous_net
    fees = money(architect_score["fees"])
    double_net = money(net - fees)
    return {
        "net": str(net),
        "architect_net": str(architect_net),
        "autonomous_net": str(autonomous_net),
        "concentration": {
            "top_trade": str(money(top)),
            "top_trade_share": share,
            "trade_count": len(pnls),
        },
        "without_top_trade": {"net": str(without)},
        "cash_comparison": {"cash_net": "0.00", "architect_minus_cash": str(architect_net)},
        "smaller_loss_is_still_a_loss": smaller < 0,
        "double_cost": {"net": str(double_net), "fees": str(money(fees * 2))},
        "authority_conferred": False,
        "ranking_confers_authority": False,
        "winner": "architect" if architect_net > autonomous_net else "autonomous",
    }
