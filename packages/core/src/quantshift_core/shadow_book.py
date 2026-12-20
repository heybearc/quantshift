"""The AI house book. It journals decisions, records its own paper fills, and never sends an order.

Equity decides once on each finished daily bar and is capped like a person
who trades a few names and then waits. Crypto decides on each finished
15-minute bar and chooses for itself how many of those bars to use.
"""

import json
import logging
import os
import tempfile
import threading
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from .candles import attached_frame

logger = logging.getLogger(__name__)

_EQUITY_NEW_ENTRIES = 2


def build_sheet(market_data: Dict[str, Any], ledger: Dict[str, Any], limits: Dict[str, Any]) -> Optional[dict]:
    """Compact view of one finished bar. Empty when there is nothing to judge."""
    style = limits.get("style") or "equity"
    rows = []
    bar = None
    for symbol, host in market_data.items():
        if str(symbol).startswith("_regime_") or host is None:
            continue
        frame = _decision_frame(host, style)
        if frame is None or len(frame) < 2:
            continue
        frame = frame.rename(columns={column: str(column).lower() for column in frame.columns})
        if "high" not in frame.columns or "low" not in frame.columns:
            continue
        mark = _bar_id(frame)
        if bar is None:
            bar = mark
        close = _close(frame)
        if close is None:
            continue
        previous = _close(frame.iloc[:-1])
        change = ((close - previous) / previous * 100) if previous else 0.0
        window = frame.iloc[-20:]
        row = {
            "symbol": str(symbol),
            "last": round(close, 6),
            "change_pct": round(change, 2),
            "high_20": round(float(window["high"].astype(float).max()), 6),
            "low_20": round(float(window["low"].astype(float).min()), 6),
        }
        trend = _trend(_context_frame(host, frame))
        row.update(trend)
        rows.append(row)
    if not rows or not bar:
        return None
    held = {item["symbol"] for item in ledger.get("positions") or []}
    ranked = sorted(rows, key=lambda item: abs(item["change_pct"]), reverse=True)
    keep = _EQUITY_NEW_ENTRIES * 6 if style == "equity" else 20
    chosen = {item["symbol"]: item for item in ranked[:keep]}
    for item in rows:
        if item["symbol"] in held:
            chosen[item["symbol"]] = item
    equity = float(ledger.get("equity") or 0)
    return {
        "style": style,
        "bar": bar,
        "equity": round(equity, 2),
        "cash": round(float(ledger.get("cash") or 0), 2),
        "max_positions": int(limits.get("max_positions") or 10),
        "max_weight": float(limits.get("max_weight") or 0.05),
        "max_new_entries": limits.get("max_new_entries"),
        "shorts": bool(limits.get("shorts")),
        "positions": list(ledger.get("positions") or []),
        "names": list(chosen.values()),
    }


def opening_ledger(account_equity: float, starting_equity: Optional[float]) -> dict:
    equity = float(starting_equity or account_equity or 0)
    return {"cash": equity, "equity": equity, "positions": []}


def ask_model(sheet: dict) -> dict:
    """Ask Cursor for one shadow decision. A missing key or a bad reply holds the book."""
    key = os.environ.get("CURSOR_API_KEY", "").strip() or os.environ.get("SHADOW_MODEL_API_KEY", "").strip()
    if not key:
        return {"decisions": [], "note": "model key is not set", "model": None}
    model = os.environ.get("SHADOW_MODEL_NAME", "composer-2.5").strip() or "composer-2.5"
    try:
        from cursor_sdk import Agent, AgentOptions, LocalAgentOptions
    except ImportError:
        return {"decisions": [], "note": "cursor sdk is not installed", "model": model}
    prompt = _instructions(sheet) + "\n\n" + json.dumps(_public_sheet(sheet))
    try:
        result = Agent.prompt(
            prompt,
            AgentOptions(
                api_key=key,
                model=model,
                tools=[],
                local=LocalAgentOptions(
                    cwd=tempfile.mkdtemp(prefix="shadow-book-"),
                    setting_sources=[],
                ),
            ),
        )
    except Exception as exc:
        logger.warning("shadow model call failed: %s", exc)
        return {"decisions": [], "note": "model did not answer", "model": model}
    if getattr(result, "status", None) != "finished":
        return {"decisions": [], "note": "model did not answer", "model": model}
    parsed = _parse_decisions(getattr(result, "result", None) or "")
    if parsed is None:
        return {"decisions": [], "note": "model reply was not json", "model": model}
    return {"decisions": parsed, "note": None, "model": model}


def apply_rails(raw: List[dict], ledger: dict, limits: dict) -> tuple:
    """Keep the decisions that fit the book. The rest are recorded and dropped."""
    positions = {item["symbol"]: item for item in ledger.get("positions") or []}
    shorts = bool(limits.get("shorts"))
    max_positions = int(limits.get("max_positions") or 10)
    max_weight = float(limits.get("max_weight") or 0.05)
    new_cap = limits.get("max_new_entries")
    accepted = []
    rejected = []
    opened = 0
    seen = set()
    for item in raw:
        symbol = str(item.get("symbol") or "")
        action = str(item.get("action") or "").lower()
        reason = str(item.get("reason") or "")[:240]
        held = positions.get(symbol)
        if action not in ("buy", "sell", "hold") or not symbol:
            rejected.append({"symbol": symbol, "action": action, "reason": "unreadable"})
            continue
        if symbol in seen:
            rejected.append({"symbol": symbol, "action": action, "reason": "duplicate"})
            continue
        seen.add(symbol)
        if action == "hold":
            continue
        if action == "sell" and held is None and not shorts:
            rejected.append({"symbol": symbol, "action": action, "reason": "shorts are off"})
            continue
        if action == "buy" and held is not None and held.get("side") != "short":
            rejected.append({"symbol": symbol, "action": action, "reason": "already held"})
            continue
        if action == "sell" and held is not None and held.get("side") == "short":
            rejected.append({"symbol": symbol, "action": action, "reason": "already short"})
            continue
        closing = held is not None and (
            (action == "sell" and held.get("side") != "short")
            or (action == "buy" and held.get("side") == "short")
        )
        if closing and _held_too_short(held, limits):
            rejected.append({"symbol": symbol, "action": action, "reason": "hold is still inside the cost window"})
            continue
        if action == "buy" and held is None and len(positions) + opened >= max_positions:
            rejected.append({"symbol": symbol, "action": action, "reason": "position cap"})
            continue
        if action in ("buy", "sell") and held is None and new_cap is not None and opened >= int(new_cap):
            reason_cap = "equity keeps the day small" if limits.get("style") == "equity" else "this bar already opened enough names"
            rejected.append({"symbol": symbol, "action": action, "reason": reason_cap})
            continue
        try:
            weight = float(item.get("weight") or 0)
        except (TypeError, ValueError):
            weight = 0.0
        if action in ("buy", "sell") and held is None:
            weight = min(max(weight, 0.0), max_weight)
            if weight <= 0:
                rejected.append({"symbol": symbol, "action": action, "reason": "no size"})
                continue
            opened += 1
        accepted.append({
            "symbol": symbol,
            "action": action,
            "weight": weight,
            "reason": reason,
        })
    return accepted, rejected


def apply_fills(ledger: dict, accepted: List[dict], prices: Dict[str, float], bar: Optional[str] = None) -> dict:
    """Mark the shadow book at the finished bar. This cash never reaches a broker."""
    positions = {item["symbol"]: dict(item) for item in ledger.get("positions") or []}
    cash = float(ledger.get("cash") or 0)
    equity = float(ledger.get("equity") or cash)
    for order in accepted:
        symbol = order["symbol"]
        price = float(prices.get(symbol) or 0)
        if price <= 0:
            continue
        held = positions.get(symbol)
        if order["action"] == "buy" and held and held.get("side") == "short":
            cash = _cover(cash, held, price)
            positions.pop(symbol, None)
            continue
        if order["action"] == "sell" and held and held.get("side") != "short":
            cash += float(held["qty"]) * price
            positions.pop(symbol, None)
            continue
        spend = min(cash, equity * float(order["weight"]))
        qty = spend / price
        if qty <= 0 or spend <= 0:
            continue
        cash -= spend
        opened = {"symbol": symbol, "qty": qty, "entry": price}
        if bar:
            opened["opened_bar"] = bar
        if order["action"] == "sell":
            opened["side"] = "short"
        else:
            opened["side"] = "long"
        positions[symbol] = opened
    equity = cash + _marked(positions, prices)
    return {"cash": cash, "equity": equity, "positions": list(positions.values())}


def _touch_ai(owner) -> None:
    try:
        from .ai_house_book import touch_ai_heartbeat
        touch_ai_heartbeat(getattr(owner, "bot_name", None))
    except Exception as exc:
        logger.warning("ai house book heartbeat skipped: %s", exc)


def start_shadow(owner, market_data: Dict[str, Any], account) -> None:
    """Start one decision for this bar. Later cycles in the same bar do nothing."""
    limits = getattr(owner, "shadow_limits", None) or {}
    if limits.get("enabled") is False:
        return
    ledger = getattr(owner, "_shadow_ledger", None)
    if ledger is None:
        ledger = load_ledger(
            getattr(owner, "bot_name", None),
            getattr(account, "equity", 0) or 0,
            limits.get("starting_equity"),
        )
        owner._shadow_ledger = ledger
    sheet = build_sheet(market_data, ledger, limits)
    if sheet is None:
        log = getattr(owner, "logger", None)
        if log is not None:
            log.info("shadow_book_skipped", reason="no finished bar")
        _touch_ai(owner)
        return
    if getattr(owner, "_shadow_running", False):
        _touch_ai(owner)
        return
    if getattr(owner, "_shadow_bar", None) == sheet["bar"]:
        _touch_ai(owner)
        return
    if _bar_already_journaled(getattr(owner, "bot_name", None), sheet["bar"]):
        owner._shadow_bar = sheet["bar"]
        _touch_ai(owner)
        return
    limits = dict(limits)
    limits["bar"] = sheet["bar"]
    owner._shadow_running = True
    owner._shadow_bar = sheet["bar"]
    threading.Thread(
        target=_decide,
        args=(owner, sheet, limits),
        daemon=True,
        name="shadow-book",
    ).start()


def _decide(owner, sheet: dict, limits: dict) -> None:
    try:
        _decide_once(owner, sheet, limits)
    finally:
        owner._shadow_running = False


def _decide_once(owner, sheet: dict, limits: dict) -> None:
    from .ai_house_book import mark_ledger, sync_ai_house_book

    ledger = getattr(owner, "_shadow_ledger", None) or opening_ledger(sheet["equity"], None)
    reply = ask_model(sheet)
    accepted, rejected = apply_rails(reply.get("decisions") or [], ledger, limits)
    prices = {item["symbol"]: item["last"] for item in sheet["names"]}
    filled = apply_fills(ledger, accepted, prices, sheet.get("bar")) if accepted else ledger
    updated = mark_ledger(filled, prices)
    owner._shadow_ledger = updated
    journal = {
        "bot_name": getattr(owner, "bot_name", None),
        "bar": sheet["bar"],
        "style": sheet["style"],
        "model": reply.get("model"),
        "note": reply.get("note"),
        "decisions": accepted,
        "rejected": rejected,
        "equity": updated.get("equity"),
        "positions": updated.get("positions"),
    }
    owner.last_shadow = journal
    _store(journal, updated)
    try:
        sync_ai_house_book(getattr(owner, "bot_name", None), ledger, updated, prices)
    except Exception as exc:
        logger.warning("ai house book sync failed: %s", exc)
    logger.info(
        "shadow_book bar=%s style=%s decisions=%s rejected=%s note=%s",
        sheet["bar"],
        sheet["style"],
        len(accepted),
        len(rejected),
        reply.get("note"),
    )


def _bar_already_journaled(bot_name: Optional[str], bar: Optional[str]) -> bool:
    """A restart must not trade the same finished bar a second time."""
    url = os.environ.get("DATABASE_URL", "").strip()
    if not url or not bot_name or not bar:
        return False
    try:
        import psycopg2
        conn = psycopg2.connect(url)
        try:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT 1 FROM shadow_decisions WHERE bot_name = %s AND bar_time = %s",
                (bot_name, bar),
            )
            return cursor.fetchone() is not None
        finally:
            conn.close()
    except Exception:
        return False


def load_ledger(bot_name: Optional[str], account_equity: float, starting_equity: Optional[float]) -> dict:
    """Resume the shadow book after a restart. A missing row starts it flat."""
    url = os.environ.get("DATABASE_URL", "").strip()
    if url and bot_name:
        try:
            import psycopg2
            conn = psycopg2.connect(url)
            try:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT cash, equity, positions FROM shadow_books WHERE bot_name = %s",
                    (bot_name,),
                )
                row = cursor.fetchone()
            finally:
                conn.close()
            if row:
                positions = row[2] if isinstance(row[2], list) else json.loads(row[2] or "[]")
                return {"cash": float(row[0]), "equity": float(row[1]), "positions": positions}
        except Exception:
            logger.debug("shadow ledger not loaded yet")
    return opening_ledger(account_equity, starting_equity)


def _store(journal: dict, ledger: dict) -> None:
    bot = journal.get("bot_name")
    if not bot:
        return
    _store_redis(bot, journal)
    _store_db(bot, journal, ledger)


def _store_redis(bot: str, journal: dict) -> None:
    url = os.environ.get("REDIS_URL", "").strip()
    if not url:
        return
    try:
        import redis
        client = redis.Redis.from_url(url, socket_timeout=3)
        client.setex("shadow-book:" + bot, 7 * 24 * 3600, json.dumps(journal))
    except Exception as exc:
        logger.warning("shadow redis store failed: %s", exc)


def _store_db(bot: str, journal: dict, ledger: dict) -> None:
    url = os.environ.get("DATABASE_URL", "").strip()
    if not url:
        return
    try:
        import psycopg2
        conn = psycopg2.connect(url)
    except Exception as exc:
        logger.warning("shadow database store failed: %s", exc)
        return
    try:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS shadow_books (
                bot_name TEXT PRIMARY KEY,
                cash DOUBLE PRECISION NOT NULL,
                equity DOUBLE PRECISION NOT NULL,
                positions JSONB NOT NULL,
                updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS shadow_decisions (
                id TEXT PRIMARY KEY,
                bot_name TEXT NOT NULL,
                bar_time TEXT NOT NULL,
                style TEXT NOT NULL,
                model TEXT,
                note TEXT,
                decisions JSONB NOT NULL,
                rejected JSONB NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                UNIQUE (bot_name, bar_time)
            )
        """)
        cursor.execute("""
            INSERT INTO shadow_books (bot_name, cash, equity, positions, updated_at)
            VALUES (%s, %s, %s, %s::jsonb, NOW())
            ON CONFLICT (bot_name) DO UPDATE SET
                cash = EXCLUDED.cash,
                equity = EXCLUDED.equity,
                positions = EXCLUDED.positions,
                updated_at = NOW()
        """, (
            bot,
            float(ledger.get("cash") or 0),
            float(ledger.get("equity") or 0),
            json.dumps(ledger.get("positions") or []),
        ))
        cursor.execute("""
            INSERT INTO shadow_decisions (
                id, bot_name, bar_time, style, model, note, decisions, rejected
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb, %s::jsonb)
            ON CONFLICT (bot_name, bar_time) DO NOTHING
        """, (
            str(uuid.uuid4()),
            bot,
            journal.get("bar"),
            journal.get("style") or "equity",
            journal.get("model"),
            journal.get("note"),
            json.dumps(journal.get("decisions") or []),
            json.dumps(journal.get("rejected") or []),
        ))
        conn.commit()
    except Exception as exc:
        logger.warning("shadow database write failed: %s", exc)
        conn.rollback()
    finally:
        conn.close()


def _instructions(sheet: dict) -> str:
    if sheet["style"] == "equity":
        pace = (
            "You decide once a day, the way a person does after the close. "
            "Most days you change nothing. Two new names in a day is a busy day. "
            "You hold for more than a day. You do not scalp. "
            "change_20 and change_60 are the larger move, in percent. "
            "change_pct is only the latest day. range_pos is where the last price sits "
            "between the 20-day low and high, from 0 to 1."
        )
    else:
        pace = (
            "You choose how often to trade. Most 15-minute bars you change nothing. "
            "A new name has to be worth the fill cost: about 60 bp on Coinbase and "
            "40 bp on Kraken, each way. You hold a name for at least an hour unless "
            "the daily trend has turned. You do not scalp. "
            "change_5 and change_20 are the daily trend, in percent. "
            "change_pct is only the latest 15-minute bar. range_pos is where the last "
            "price sits between the 20-day low and high, from 0 to 1."
        )
    shorts = "Shorts are allowed." if sheet["shorts"] else "Shorts are off. A sell only closes a long."
    return (
        "You are the AI house book. You trade a paper book beside the rule bots. "
        "You do not place a broker order. "
        + pace + " " + shorts + " "
        "Reply with JSON only, shaped as "
        '{"decisions":[{"symbol":"","action":"buy","weight":0.02,"reason":""}]}. '
        "action is buy, sell, or hold. weight is the fraction of equity for a new position, "
        "and it must stay at or under max_weight. Omit names you would leave alone."
    )


def _public_sheet(sheet: dict) -> dict:
    return {key: value for key, value in sheet.items() if key != "bar"}


def _parse_decisions(content: str) -> Optional[list]:
    text = content.strip()
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        payload = json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None
    decisions = payload.get("decisions")
    if not isinstance(decisions, list):
        return None
    return [item for item in decisions if isinstance(item, dict)]


def _decision_frame(host, style: str):
    if style == "crypto":
        noise = attached_frame(host, "noise")
        if noise is not None and len(noise) >= 2:
            return noise
    if not hasattr(host, "columns"):
        return None
    return host


def _bar_id(frame) -> str:
    return str(frame.index[-1])


def _context_frame(host, decision):
    """Daily bars behind a faster decision, so the model can see the trend."""
    daily = attached_frame(host, "daily")
    if daily is not None and len(daily) >= 2:
        return daily.rename(columns={column: str(column).lower() for column in daily.columns})
    if host is not decision and hasattr(host, "columns") and len(host) >= 2:
        return host.rename(columns={column: str(column).lower() for column in host.columns})
    return decision


def _trend(frame) -> dict:
    if frame is None or "close" not in getattr(frame, "columns", []):
        return {}
    trend = {}
    for label, bars in (("change_5", 5), ("change_20", 20), ("change_60", 60)):
        move = _move(frame, bars)
        if move is not None:
            trend[label] = move
    if len(frame) >= 2 and "high" in frame.columns and "low" in frame.columns:
        window = frame.iloc[-20:]
        low = float(window["low"].astype(float).min())
        high = float(window["high"].astype(float).max())
        last = _close(frame)
        if last is not None and high > low:
            trend["range_pos"] = round((last - low) / (high - low), 2)
    return trend


def _move(frame, bars: int) -> Optional[float]:
    if len(frame) <= bars:
        return None
    now = _close(frame)
    then = float(frame["close"].astype(float).iloc[-(bars + 1)])
    if now is None or then <= 0:
        return None
    return round((now - then) / then * 100, 2)


def _held_too_short(held: dict, limits: dict) -> bool:
    min_bars = int(limits.get("min_hold_bars") or 0)
    opened = held.get("opened_bar")
    bar = limits.get("bar")
    if min_bars <= 0 or not opened or not bar:
        return False
    try:
        start = datetime.fromisoformat(str(opened).replace("Z", ""))
        now = datetime.fromisoformat(str(bar).replace("Z", ""))
    except ValueError:
        return str(opened) == str(bar)
    minutes = 15 if limits.get("style") == "crypto" else 24 * 60
    return (now - start).total_seconds() < min_bars * minutes * 60


def _close(frame) -> Optional[float]:
    if frame is None or len(frame) == 0:
        return None
    columns = {str(column).lower(): column for column in frame.columns}
    name = columns.get("close")
    if name is None:
        return None
    value = float(frame[name].iloc[-1])
    return value if value > 0 else None


def _cover(cash: float, held: dict, price: float) -> float:
    qty = float(held["qty"])
    entry = float(held["entry"])
    margin = qty * entry
    return cash + margin + ((entry - price) * qty)


def _marked(positions: dict, prices: Dict[str, float]) -> float:
    total = 0.0
    for symbol, held in positions.items():
        price = float(prices.get(symbol) or held["entry"])
        qty = float(held["qty"])
        if held.get("side") == "short":
            total += qty * float(held["entry"]) + (float(held["entry"]) - price) * qty
        else:
            total += qty * price
    return total
