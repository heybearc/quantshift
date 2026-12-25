from __future__ import annotations

import json
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .clock import iso

BASE = "https://api.exchange.coinbase.com"
USER_AGENT = "QuantShiftPaperLab/0.1"
SYMBOLS = (
    "BTC-USD",
    "ETH-USD",
    "SOL-USD",
    "XRP-USD",
    "DOGE-USD",
    "ADA-USD",
    "AVAX-USD",
    "LINK-USD",
)
WINDOW_MINUTES = 30
GRANULARITY = 60


class CaptureError(RuntimeError):
    """Public Coinbase capture failed. No invented quotes are substituted."""


def recording_path() -> Path:
    return Path(__file__).resolve().parents[2] / "data" / "recordings" / "coinbase-public.json"


def fetch_json(url: str) -> Any:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.load(response)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise CaptureError(f"Coinbase public request failed: {url}") from exc


def _stamp(unix_seconds: int) -> str:
    return iso(datetime.fromtimestamp(unix_seconds, tz=timezone.utc))


def capture_coinbase_public(
    symbols: tuple[str, ...] = SYMBOLS,
    window_minutes: int = WINDOW_MINUTES,
) -> dict[str, Any]:
    captured_at = datetime.now(timezone.utc)
    quotes: list[dict[str, Any]] = []
    tickers: dict[str, Any] = {}
    for symbol in symbols:
        candles = fetch_json(f"{BASE}/products/{symbol}/candles?granularity={GRANULARITY}")
        if not isinstance(candles, list) or not candles:
            raise CaptureError(f"no public candles for {symbol}")
        ordered = sorted(candles, key=lambda row: int(row[0]))
        cutoff = int((captured_at - timedelta(minutes=window_minutes)).timestamp())
        captured_unix = int(captured_at.timestamp())
        kept = [
            row
            for row in ordered
            if int(row[0]) >= cutoff and int(row[0]) + GRANULARITY <= captured_unix
        ]
        if len(kept) < 2:
            raise CaptureError(f"not enough public candles for {symbol}")
        for row in kept:
            start = int(row[0])
            close = str(row[4])
            event_time = _stamp(start + GRANULARITY)
            quotes.append(
                {
                    "symbol": symbol,
                    "event_time": event_time,
                    "receipt_time": event_time,
                    "bid": close,
                    "ask": close,
                    "last": close,
                    "open": str(row[3]),
                    "high": str(row[2]),
                    "low": str(row[1]),
                    "volume": str(row[5]),
                    "kind": "candle",
                    "price_kind": "last_trade",
                    "spread": "unavailable_on_candle",
                }
            )
        ticker = fetch_json(f"{BASE}/products/{symbol}/ticker")
        if not ticker.get("bid") or not ticker.get("ask"):
            raise CaptureError(f"public ticker missing bid/ask for {symbol}")
        ticker_time = ticker.get("time") or iso(captured_at)
        if ticker_time.endswith("Z") and "." in ticker_time:
            ticker_time = ticker_time.split(".", 1)[0] + "Z"
        tickers[symbol] = {
            "bid": str(ticker["bid"]),
            "ask": str(ticker["ask"]),
            "price": str(ticker["price"]),
            "time": ticker_time,
            "volume": str(ticker.get("volume") or ""),
        }
        quotes.append(
            {
                "symbol": symbol,
                "event_time": ticker_time,
                "receipt_time": ticker_time,
                "bid": str(ticker["bid"]),
                "ask": str(ticker["ask"]),
                "last": str(ticker["price"]),
                "kind": "ticker",
                "price_kind": "bid_ask",
                "spread": "observed",
            }
        )
    quotes.sort(key=lambda row: (row["event_time"], row["symbol"], row["kind"]))
    return {
        "source": "coinbase_exchange_public",
        "endpoint": BASE,
        "captured_at": iso(captured_at),
        "live_feed": False,
        "read_only": True,
        "broker": False,
        "symbols": list(symbols),
        "candle_granularity_seconds": GRANULARITY,
        "window_minutes": window_minutes,
        "notes": [
            "Public Coinbase Exchange REST. No API key. No orders.",
            "Candles are last-trade OHLC. Historical bid/ask is not published on the candle endpoint.",
            "Ticker rows carry the bid and ask observed at capture.",
        ],
        "tickers": tickers,
        "quotes": quotes,
    }


def write_recording(path: Path | None = None) -> Path:
    target = path or recording_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = capture_coinbase_public()
    target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return target


def main() -> None:
    print(write_recording())


if __name__ == "__main__":
    main()
