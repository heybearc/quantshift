"""The AI house book trades paper beside the rule books.

A model decision never spends house cash and never sends a broker order.
Closes land in the trades table under a separate bot name so Evaluation
can score them the same way it scores the house window.
"""

import logging
import os
import uuid
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

AI_BOOK_NAMES = {
    "quantshift-equity": "quantshift-ai-equity",
    "quantshift-crypto": "quantshift-ai-crypto",
    "quantshift-kraken": "quantshift-ai-kraken",
    "quantshift-kraken-sprint": "quantshift-ai-kraken-sprint",
}

AI_STRATEGY = "AiHouseBook"


def ai_book_name(house_bot: Optional[str]) -> Optional[str]:
    if not house_bot:
        return None
    return AI_BOOK_NAMES.get(house_bot)


def realized_pnl(position: Dict[str, Any], exit_price: float) -> float:
    qty = abs(float(position.get("qty") or 0))
    entry = float(position.get("entry") or 0)
    if str(position.get("side") or "long") == "short":
        return (entry - exit_price) * qty
    return (exit_price - entry) * qty


def ledger_moves(
    before: Dict[str, Any],
    after: Dict[str, Any],
    prices: Dict[str, float],
) -> Tuple[List[dict], List[dict]]:
    """Positions that closed and positions that opened between two ledgers."""
    before_map = {str(item["symbol"]): item for item in before.get("positions") or []}
    after_map = {str(item["symbol"]): item for item in after.get("positions") or []}
    closes: List[dict] = []
    opens: List[dict] = []
    for symbol, held in before_map.items():
        nxt = after_map.get(symbol)
        if nxt and nxt.get("side") == held.get("side"):
            continue
        price = float(prices.get(symbol) or held.get("entry") or 0)
        closes.append({
            "symbol": symbol,
            "side": "SELL" if held.get("side") != "short" else "BUY",
            "quantity": abs(float(held.get("qty") or 0)),
            "entry": float(held.get("entry") or 0),
            "exit": price,
            "pnl": realized_pnl(held, price),
        })
    for symbol, nxt in after_map.items():
        prev = before_map.get(symbol)
        if prev and prev.get("side") == nxt.get("side"):
            continue
        opens.append({
            "symbol": symbol,
            "side": "SELL" if nxt.get("side") == "short" else "BUY",
            "quantity": abs(float(nxt.get("qty") or 0)),
            "entry": float(nxt.get("entry") or prices.get(symbol) or 0),
            "position_side": nxt.get("side") or "long",
        })
    return closes, opens


def mark_ledger(ledger: Dict[str, Any], prices: Dict[str, float]) -> Dict[str, Any]:
    """Refresh open marks. Cash stays the paper cash of the AI book."""
    positions = []
    marked = 0.0
    for item in ledger.get("positions") or []:
        row = dict(item)
        price = float(prices.get(row["symbol"]) or row.get("entry") or 0)
        row["mark"] = price
        qty = abs(float(row.get("qty") or 0))
        entry = float(row.get("entry") or 0)
        if row.get("side") == "short":
            marked += qty * (2 * entry - price)
        else:
            marked += qty * price
        positions.append(row)
    cash = float(ledger.get("cash") or 0)
    return {"cash": cash, "equity": cash + marked, "positions": positions}


def touch_ai_heartbeat(house_bot: Optional[str]) -> None:
    """Keep the AI book alive while it waits for the next finished bar."""
    book = ai_book_name(house_bot)
    if not book:
        return
    url = os.environ.get("DATABASE_URL", "").strip()
    if not url:
        return
    try:
        import psycopg2
        conn = psycopg2.connect(url)
    except Exception as exc:
        logger.warning("ai house book heartbeat failed: %s", exc)
        return
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE bot_status
            SET last_heartbeat = NOW(), updated_at = NOW()
            WHERE bot_name = %s
            """,
            (book,),
        )
        conn.commit()
    except Exception as exc:
        logger.warning("ai house book heartbeat write failed: %s", exc)
        conn.rollback()
    finally:
        conn.close()


def sync_ai_house_book(
    house_bot: Optional[str],
    before: Dict[str, Any],
    after: Dict[str, Any],
    prices: Dict[str, float],
) -> None:
    """Write the AI paper book. A missing database leaves the journal in place."""
    book = ai_book_name(house_bot)
    if not book:
        return
    url = os.environ.get("DATABASE_URL", "").strip()
    if not url:
        return
    closes, opens = ledger_moves(before, after, prices)
    try:
        import psycopg2
        conn = psycopg2.connect(url)
    except Exception as exc:
        logger.warning("ai house book database failed: %s", exc)
        return
    try:
        cursor = conn.cursor()
        for close in closes:
            cursor.execute(
                """
                UPDATE trades SET
                    exit_price = %s,
                    status = 'CLOSED',
                    exit_reason = %s,
                    exited_at = NOW(),
                    pnl = %s,
                    pnl_percent = CASE WHEN entry_price > 0
                        THEN %s / NULLIF(entry_price * quantity, 0) * 100
                        ELSE NULL END,
                    updated_at = NOW()
                WHERE id = (
                    SELECT id FROM trades
                    WHERE bot_name = %s AND symbol = %s AND status = 'OPEN'
                    ORDER BY entered_at DESC
                    LIMIT 1
                )
                """,
                (
                    close["exit"],
                    "AI house book closed the position",
                    close["pnl"],
                    close["pnl"],
                    book,
                    close["symbol"],
                ),
            )
        held_opens = list(opens)
        known = {item["symbol"] for item in held_opens}
        for item in after.get("positions") or []:
            symbol = str(item["symbol"])
            if symbol in known:
                continue
            held_opens.append({
                "symbol": symbol,
                "side": "SELL" if item.get("side") == "short" else "BUY",
                "quantity": abs(float(item.get("qty") or 0)),
                "entry": float(item.get("entry") or 0),
            })
        for opened in held_opens:
            cursor.execute(
                """
                INSERT INTO trades (
                    id, bot_name, symbol, side, quantity, entry_price,
                    status, strategy, signal_type, entry_reason,
                    entered_at, created_at, updated_at
                )
                SELECT %s, %s, %s, %s, %s, %s, 'OPEN', %s, %s, %s, NOW(), NOW(), NOW()
                WHERE NOT EXISTS (
                    SELECT 1 FROM trades
                    WHERE bot_name = %s AND symbol = %s AND status = 'OPEN'
                )
                """,
                (
                    str(uuid.uuid4()),
                    book,
                    opened["symbol"],
                    opened["side"],
                    opened["quantity"],
                    opened["entry"],
                    AI_STRATEGY,
                    opened["side"].lower(),
                    "AI house book paper fill",
                    book,
                    opened["symbol"],
                ),
            )
        _replace_positions(cursor, book, after, prices)
        _upsert_status(cursor, book, after)
        conn.commit()
    except Exception as exc:
        logger.warning("ai house book write failed: %s", exc)
        conn.rollback()
    finally:
        conn.close()


def _replace_positions(cursor, book: str, ledger: Dict[str, Any], prices: Dict[str, float]) -> None:
    cursor.execute("DELETE FROM positions WHERE bot_name = %s", (book,))
    for item in ledger.get("positions") or []:
        symbol = str(item["symbol"])
        qty = abs(float(item.get("qty") or 0))
        entry = float(item.get("entry") or 0)
        price = float(prices.get(symbol) or item.get("mark") or entry)
        side = item.get("side") or "long"
        pnl = realized_pnl({"qty": qty, "entry": entry, "side": side}, price)
        market = qty * price
        cursor.execute(
            """
            INSERT INTO positions (
                id, bot_name, symbol, quantity, entry_price, current_price,
                market_value, cost_basis, unrealized_pl, unrealized_pl_pct,
                side, strategy, entered_at, created_at, updated_at
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW(), NOW())
            """,
            (
                str(uuid.uuid4()),
                book,
                symbol,
                qty,
                entry,
                price,
                market,
                qty * entry,
                pnl,
                (pnl / (qty * entry) * 100) if qty and entry else 0,
                side,
                AI_STRATEGY,
            ),
        )


def _upsert_status(cursor, book: str, ledger: Dict[str, Any]) -> None:
    cursor.execute("SELECT COALESCE(SUM(pnl), 0), COUNT(*) FROM trades WHERE bot_name = %s AND pnl IS NOT NULL", (book,))
    realized, closed_count = cursor.fetchone()
    cursor.execute("SELECT COUNT(*) FROM trades WHERE bot_name = %s", (book,))
    trades_count = int(cursor.fetchone()[0] or 0)
    positions = list(ledger.get("positions") or [])
    unrealized = 0.0
    for item in positions:
        price = float(item.get("mark") or item.get("entry") or 0)
        unrealized += realized_pnl(item, price)
    cursor.execute(
        """
        INSERT INTO bot_status (
            id, bot_name, status, last_heartbeat, account_equity, account_cash,
            buying_power, portfolio_value, unrealized_pl, realized_pl,
            positions_count, trades_count, created_at, updated_at
        )
        VALUES (%s, %s, 'PRIMARY', NOW(), %s, %s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
        ON CONFLICT (bot_name) DO UPDATE SET
            status = EXCLUDED.status,
            last_heartbeat = EXCLUDED.last_heartbeat,
            account_equity = EXCLUDED.account_equity,
            account_cash = EXCLUDED.account_cash,
            buying_power = EXCLUDED.buying_power,
            portfolio_value = EXCLUDED.portfolio_value,
            unrealized_pl = EXCLUDED.unrealized_pl,
            realized_pl = EXCLUDED.realized_pl,
            positions_count = EXCLUDED.positions_count,
            trades_count = EXCLUDED.trades_count,
            updated_at = NOW()
        """,
        (
            book,
            book,
            float(ledger.get("equity") or 0),
            float(ledger.get("cash") or 0),
            float(ledger.get("cash") or 0),
            float(ledger.get("equity") or 0),
            unrealized,
            float(realized or 0),
            len(positions),
            trades_count,
        ),
    )
    logger.info(
        "ai_house_book book=%s positions=%s closed=%s",
        book,
        len(positions),
        int(closed_count or 0),
    )
