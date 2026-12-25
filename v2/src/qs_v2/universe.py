from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable

from .capture_coinbase import CaptureError, fetch_json
from .clock import iso, parse_time

FetchJson = Callable[[str], Any]

MARKET_PRODUCTS = "https://api.coinbase.com/api/v3/brokerage/market/products?product_type=SPOT&limit=250"
LIVE_CAP = 100
UNIVERSE_ID = "usd-liquid-100"
UNIVERSE_REFRESH = timedelta(minutes=15)
STABLE_BASES = {
    "USDT",
    "USDC",
    "DAI",
    "PYUSD",
    "EURC",
    "USDG",
    "USDS",
    "FDUSD",
    "TUSD",
    "USDP",
    "GUSD",
    "BUSD",
    "PAX",
    "USD1",
}


class UniverseError(RuntimeError):
    """Public Coinbase universe listing failed. No invented symbols are substituted."""


def _quote_volume(row: dict[str, Any]) -> float:
    raw = row.get("approximate_quote_24h_volume")
    try:
        if raw not in (None, ""):
            return float(raw)
    except (TypeError, ValueError):
        pass
    try:
        return float(row.get("volume_24h") or 0) * float(row.get("price") or 0)
    except (TypeError, ValueError):
        return 0.0


def _eligible(row: dict[str, Any]) -> bool:
    pid = str(row.get("product_id") or "")
    if not pid.endswith("-USD") or "-" not in pid:
        return False
    base = str(row.get("base_currency_id") or pid.split("-", 1)[0])
    quote = str(row.get("quote_currency_id") or "USD")
    if quote != "USD" or base in STABLE_BASES:
        return False
    if row.get("status") != "online":
        return False
    if row.get("is_disabled") or row.get("trading_disabled") or row.get("view_only") or row.get("cancel_only"):
        return False
    return True


def rank_usd_universe(products: list[dict[str, Any]], cap: int = LIVE_CAP) -> list[str]:
    eligible = [row for row in products if _eligible(row)]
    eligible.sort(key=lambda row: (_quote_volume(row), str(row.get("product_id"))), reverse=True)
    ranked = [str(row["product_id"]) for row in eligible]
    if "BTC-USD" in ranked:
        ranked = ["BTC-USD"] + [symbol for symbol in ranked if symbol != "BTC-USD"]
    return ranked[:cap]


def list_public_products(fetch: FetchJson | None = None) -> list[dict[str, Any]]:
    getter = fetch or fetch_json
    products: list[dict[str, Any]] = []
    cursor = ""
    for _ in range(8):
        url = MARKET_PRODUCTS if not cursor else f"{MARKET_PRODUCTS}&cursor={cursor}"
        try:
            payload = getter(url)
        except CaptureError as exc:
            raise UniverseError("Coinbase public product list failed") from exc
        if not isinstance(payload, dict) or not isinstance(payload.get("products"), list):
            raise UniverseError("Coinbase public product list was malformed")
        products.extend(row for row in payload["products"] if isinstance(row, dict))
        pagination = payload.get("pagination") or {}
        if not pagination.get("has_next"):
            break
        cursor = str(pagination.get("next_cursor") or "")
        if not cursor:
            break
    if not products:
        raise UniverseError("Coinbase public product list was empty")
    return products


def load_or_rank_universe(
    root: Path,
    fetch: FetchJson | None = None,
    now: datetime | None = None,
    cap: int = LIVE_CAP,
) -> dict[str, Any]:
    current = now or datetime.now(timezone.utc)
    path = root / "universe.json"
    cached: dict[str, Any] | None = None
    if path.exists():
        cached = json.loads(path.read_text(encoding="utf-8"))
        ranked_at = cached.get("ranked_at")
        symbols = cached.get("symbols") or []
        if (
            cached.get("id") == UNIVERSE_ID
            and ranked_at
            and symbols
            and (current - parse_time(ranked_at)) < UNIVERSE_REFRESH
        ):
            return cached
    try:
        products = list_public_products(fetch=fetch)
        symbols = rank_usd_universe(products, cap=cap)
        if "BTC-USD" not in symbols:
            raise UniverseError("ranked universe missing BTC-USD")
        payload = {
            "id": UNIVERSE_ID,
            "cap": cap,
            "count": len(symbols),
            "symbols": symbols,
            "ranked_at": iso(current),
            "source": "coinbase_advanced_public_products",
            "read_only": True,
            "broker": False,
        }
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return payload
    except UniverseError:
        if cached and cached.get("symbols"):
            stale = dict(cached)
            stale["stale"] = True
            return stale
        raise
