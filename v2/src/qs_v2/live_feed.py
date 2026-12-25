from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Callable

from .capture_coinbase import BASE, SYMBOLS, CaptureError, fetch_json
from .clock import iso, parse_time

FetchJson = Callable[[str], Any]
MAX_QUOTE_AGE_SECONDS = 60


class FeedError(RuntimeError):
    """Public Coinbase live poll failed. No invented quotes are substituted."""


def _stamp(value: str | None, fallback: datetime) -> str:
    if not value:
        return iso(fallback)
    text = value
    if text.endswith("Z") and "." in text:
        text = text.split(".", 1)[0] + "Z"
    return iso(parse_time(text))


def poll_public_tickers(
    symbols: tuple[str, ...] = SYMBOLS,
    fetch: FetchJson | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    getter = fetch or fetch_json
    polled_at = now or datetime.now(timezone.utc)
    quotes: list[dict[str, Any]] = []
    tickers: dict[str, Any] = {}
    for symbol in symbols:
        try:
            ticker = getter(f"{BASE}/products/{symbol}/ticker")
        except CaptureError as exc:
            raise FeedError(f"Coinbase public ticker failed for {symbol}") from exc
        if not isinstance(ticker, dict) or not ticker.get("bid") or not ticker.get("ask"):
            raise FeedError(f"public ticker missing bid/ask for {symbol}")
        event_time = _stamp(str(ticker.get("time") or ""), polled_at)
        receipt_time = iso(polled_at)
        age = (polled_at - parse_time(event_time)).total_seconds()
        stale = age > MAX_QUOTE_AGE_SECONDS
        row = {
            "symbol": symbol,
            "event_time": event_time,
            "receipt_time": receipt_time,
            "bid": str(ticker["bid"]),
            "ask": str(ticker["ask"]),
            "last": str(ticker.get("price") or ticker["bid"]),
            "kind": "ticker",
            "price_kind": "bid_ask",
            "spread": "observed",
            "stale": stale,
        }
        quotes.append(row)
        tickers[symbol] = {
            "bid": row["bid"],
            "ask": row["ask"],
            "price": row["last"],
            "time": event_time,
            "volume": str(ticker.get("volume") or ""),
            "stale": stale,
        }
    quotes.sort(key=lambda row: (row["event_time"], row["symbol"]))
    return {
        "source": "coinbase_exchange_public",
        "endpoint": BASE,
        "polled_at": iso(polled_at),
        "live_feed": True,
        "read_only": True,
        "broker": False,
        "symbols": list(symbols),
        "notes": [
            "Public Coinbase Exchange REST ticker. No API key. No orders.",
            "Quotes are live public bid/ask. This is simulation, not a broker.",
        ],
        "tickers": tickers,
        "quotes": quotes,
    }
