from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from typing import Any, Callable

from .capture_coinbase import BASE, SYMBOLS, CaptureError, fetch_json
from .clock import iso, parse_time

FetchJson = Callable[[str], Any]
MAX_QUOTE_AGE_SECONDS = 60
TICKER_WORKERS = 4


class FeedError(RuntimeError):
    """Public Coinbase live poll failed. No invented quotes are substituted."""


def _stamp(value: str | None) -> str | None:
    if not value:
        return None
    text = value
    if text.endswith("Z") and "." in text:
        text = text.split(".", 1)[0] + "Z"
    return iso(parse_time(text))


def _ticker_row(symbol: str, ticker: dict[str, Any], polled_at: datetime) -> tuple[dict[str, Any], dict[str, Any]]:
    event_time = _stamp(str(ticker.get("time") or "") or None)
    receipt_time = iso(polled_at)
    bid = str(ticker["bid"])
    ask = str(ticker["ask"])
    stale = True
    freshness = "missing_event_time"
    age = None
    if event_time:
        event_dt = parse_time(event_time)
        age = (polled_at - event_dt).total_seconds()
        if event_dt > polled_at:
            freshness = "future_event_time"
            stale = True
        elif float(bid) > float(ask):
            freshness = "crossed_book"
            stale = True
        elif age > MAX_QUOTE_AGE_SECONDS:
            freshness = "stale"
            stale = True
        else:
            freshness = "fresh"
            stale = False
    row = {
        "symbol": symbol,
        "event_time": event_time,
        "receipt_time": receipt_time,
        "bid": bid,
        "ask": ask,
        "last": str(ticker.get("price") or ticker["bid"]),
        "kind": "ticker",
        "price_kind": "bid_ask",
        "spread": "observed",
        "stale": stale,
        "freshness": freshness,
        "age_seconds": age,
        "timestamp_provenance": "provider" if event_time else "missing",
    }
    book = {
        "bid": row["bid"],
        "ask": row["ask"],
        "price": row["last"],
        "time": event_time,
        "volume": str(ticker.get("volume") or ""),
        "stale": stale,
        "freshness": freshness,
    }
    return row, book


def _read_ticker(getter: FetchJson, symbol: str) -> dict[str, Any]:
    try:
        ticker = getter(f"{BASE}/products/{symbol}/ticker")
    except CaptureError as exc:
        raise FeedError(f"Coinbase public ticker failed for {symbol}") from exc
    except Exception as exc:
        raise FeedError(f"Coinbase public ticker failed for {symbol}") from exc
    if not isinstance(ticker, dict) or not ticker.get("bid") or not ticker.get("ask"):
        raise FeedError(f"public ticker missing bid/ask for {symbol}")
    return ticker


def poll_public_tickers(
    symbols: tuple[str, ...] = SYMBOLS,
    fetch: FetchJson | None = None,
    now: datetime | None = None,
    skip_missing: bool = False,
    workers: int = 1,
) -> dict[str, Any]:
    getter = fetch or fetch_json
    polled_at = now or datetime.now(timezone.utc)
    quotes: list[dict[str, Any]] = []
    tickers: dict[str, Any] = {}
    skipped: list[str] = []
    worker_count = max(1, min(workers, TICKER_WORKERS, len(symbols) or 1))

    def read(symbol: str) -> tuple[str, dict[str, Any] | None, str | None]:
        try:
            return symbol, _read_ticker(getter, symbol), None
        except FeedError as exc:
            return symbol, None, str(exc)

    results: list[tuple[str, dict[str, Any] | None, str | None]]
    if worker_count == 1:
        results = [read(symbol) for symbol in symbols]
    else:
        results = []
        with ThreadPoolExecutor(max_workers=worker_count) as pool:
            futures = [pool.submit(read, symbol) for symbol in symbols]
            for future in as_completed(futures):
                results.append(future.result())

    by_symbol = {symbol: (ticker, error) for symbol, ticker, error in results}
    kept: list[str] = []
    for symbol in symbols:
        ticker, error = by_symbol[symbol]
        if ticker is None:
            if skip_missing and symbol != "BTC-USD":
                skipped.append(symbol)
                continue
            raise FeedError(error or f"public ticker missing bid/ask for {symbol}")
        row, book = _ticker_row(symbol, ticker, polled_at)
        quotes.append(row)
        tickers[symbol] = book
        kept.append(symbol)
    if "BTC-USD" in symbols and "BTC-USD" not in tickers:
        raise FeedError("public ticker missing bid/ask for BTC-USD")
    if not quotes:
        raise FeedError("public ticker poll returned no books")
    quotes.sort(key=lambda row: (row["event_time"], row["symbol"]))
    notes = [
        "Public Coinbase Exchange REST ticker. No API key. No orders.",
        "Quotes are live public bid/ask. This is simulation, not a broker.",
    ]
    if skipped:
        notes.append(f"Skipped {len(skipped)} names with missing public books. No invented quotes.")
    return {
        "source": "coinbase_exchange_public",
        "endpoint": BASE,
        "polled_at": iso(polled_at),
        "live_feed": True,
        "read_only": True,
        "broker": False,
        "symbols": kept,
        "skipped": skipped,
        "notes": notes,
        "tickers": tickers,
        "quotes": quotes,
    }
