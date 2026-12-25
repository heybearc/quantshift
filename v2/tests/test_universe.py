from datetime import datetime, timedelta, timezone
from pathlib import Path

from qs_v2.capture_coinbase import SYMBOLS
from qs_v2.live_feed import FeedError, poll_public_tickers
from qs_v2.live_paper import advance_live_paper
from qs_v2.ops import live_path_proof
from qs_v2.paper import load_recording
from qs_v2.universe import LIVE_CAP, UNIVERSE_ID, rank_usd_universe


NOW = datetime(2026, 12, 25, 12, 0, 0, tzinfo=timezone.utc)


def _product(pid: str, volume: str, status: str = "online") -> dict[str, str | bool]:
    base, quote = pid.split("-")
    return {
        "product_id": pid,
        "base_currency_id": base,
        "quote_currency_id": quote,
        "status": status,
        "is_disabled": False,
        "trading_disabled": False,
        "view_only": False,
        "approximate_quote_24h_volume": volume,
        "price": "10.00",
    }


def _universe_products(count: int = 120) -> list[dict[str, str | bool]]:
    rows = [
        _product("BTC-USD", "900000000"),
        _product("ETH-USD", "400000000"),
        _product("USDT-USD", "800000000"),
        _product("USDC-USD", "700000000"),
        _product("BTC-EUR", "500000000"),
        _product("HALT-USD", "600000000", status="offline"),
    ]
    for index in range(count):
        rows.append(_product(f"ALT{index:03d}-USD", str(1000000 - index)))
    return rows


def _ticker(symbol: str, bid: str, ask: str, when: datetime) -> dict[str, str]:
    return {
        "bid": bid,
        "ask": ask,
        "price": bid,
        "time": when.strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
        "volume": "1",
        "symbol": symbol,
    }


def _fetch_factory(products: list[dict[str, str | bool]], books: dict[str, dict[str, str]], missing: set[str] | None = None):
    missing = missing or set()

    def fetch(url: str):
        if "/market/products" in url:
            return {"products": products, "pagination": {"has_next": False}}
        symbol = url.split("/products/")[1].split("/")[0]
        if symbol in missing:
            return {"price": "1"}
        if symbol not in books:
            raise AssertionError(f"unexpected symbol {symbol}")
        return books[symbol]

    return fetch


def _books(symbols: list[str], when: datetime) -> dict[str, dict[str, str]]:
    books = {symbol: _ticker(symbol, "200.00", "200.20", when) for symbol in symbols}
    if "BTC-USD" in books:
        books["BTC-USD"] = _ticker("BTC-USD", "50000.00", "50010.00", when)
    if "ETH-USD" in books:
        books["ETH-USD"] = _ticker("ETH-USD", "200.00", "200.20", when)
    return books


def test_rank_usd_universe_caps_at_100_and_keeps_btc():
    ranked = rank_usd_universe(_universe_products())
    assert ranked[0] == "BTC-USD"
    assert "ETH-USD" in ranked
    assert "USDT-USD" not in ranked
    assert "USDC-USD" not in ranked
    assert "BTC-EUR" not in ranked
    assert "HALT-USD" not in ranked
    assert "TEST-USD" not in ranked
    assert len(ranked) == LIVE_CAP
    assert LIVE_CAP == 100


def test_scaled_live_poll_reads_ranked_public_tickers():
    products = _universe_products()
    ranked = rank_usd_universe(products)
    poll = poll_public_tickers(
        symbols=tuple(ranked),
        fetch=_fetch_factory(products, _books(ranked, NOW)),
        now=NOW,
        skip_missing=True,
    )
    assert poll["live_feed"] is True
    assert poll["broker"] is False
    assert poll["symbols"] == ranked
    assert len(poll["quotes"]) == 100
    assert poll["tickers"]["BTC-USD"]["bid"] == "50000.00"
    assert "TEST-USD" not in poll["symbols"]
    proof = live_path_proof()
    assert proof["live_orders"] is False


def test_scaled_poll_skips_missing_book_and_does_not_invent_quotes():
    products = _universe_products()
    ranked = rank_usd_universe(products)
    missing = {ranked[-1]}
    poll = poll_public_tickers(
        symbols=tuple(ranked),
        fetch=_fetch_factory(products, _books(ranked, NOW), missing=missing),
        now=NOW,
        skip_missing=True,
    )
    assert ranked[-1] not in poll["symbols"]
    assert ranked[-1] not in poll["tickers"]
    assert all(row["symbol"] != ranked[-1] for row in poll["quotes"])
    assert "BTC-USD" in poll["symbols"]
    assert len(poll["quotes"]) == 99


def test_scaled_poll_fails_closed_without_btc():
    products = _universe_products()
    ranked = rank_usd_universe(products)
    try:
        poll_public_tickers(
            symbols=tuple(ranked),
            fetch=_fetch_factory(products, _books(ranked, NOW), missing={"BTC-USD"}),
            now=NOW,
            skip_missing=True,
        )
        raise AssertionError("missing BTC book should fail closed")
    except FeedError:
        pass


def test_live_paper_scales_toward_100_and_restarts_window(tmp_path: Path):
    products = _universe_products()
    ranked = rank_usd_universe(products)
    first = advance_live_paper(
        root=tmp_path,
        fetch=_fetch_factory(products, _books(ranked, NOW)),
        now=NOW,
        force=True,
    )
    assert first["universe"]["id"] == UNIVERSE_ID
    assert first["universe"]["cap"] == 100
    assert first["universe"]["count"] == 100
    assert first["symbols"] == ranked
    assert first["runs"]["live"]["symbols"] == ranked
    assert first["runs"]["live_discover"]["symbols"] == ranked
    assert first["broker"] is False
    assert first["realCapital"] is False
    assert first["discovery"]["window"]["universe"] == UNIVERSE_ID
    started = first["discovery"]["window"]["started_at"]
    quotes = (tmp_path / "quotes.jsonl").read_text(encoding="utf-8")
    assert "BTC-USD" in quotes
    assert "TEST-USD" not in quotes
    assert "USDT-USD" not in quotes

    later = NOW + timedelta(seconds=12)
    second = advance_live_paper(
        root=tmp_path,
        fetch=_fetch_factory(products, _books(ranked, later)),
        now=later,
        force=True,
    )
    assert second["discovery"]["window"]["started_at"] == started
    history = tmp_path / "window-history.jsonl"
    assert not history.exists() or history.read_text(encoding="utf-8") == ""


def test_window_restarts_when_universe_version_changes(tmp_path: Path):
    products = _universe_products()
    ranked = rank_usd_universe(products)
    first = advance_live_paper(
        root=tmp_path,
        fetch=_fetch_factory(products, _books(ranked, NOW)),
        now=NOW,
        force=True,
    )
    window_path = tmp_path / "window.json"
    payload = first["discovery"]["window"]
    payload["universe"] = "usd-liquid-8"
    window_path.write_text(__import__("json").dumps(payload), encoding="utf-8")
    later = NOW + timedelta(seconds=12)
    second = advance_live_paper(
        root=tmp_path,
        fetch=_fetch_factory(products, _books(ranked, later)),
        now=later,
        force=True,
    )
    assert second["discovery"]["window"]["universe"] == UNIVERSE_ID
    assert second["discovery"]["window"]["started_at"] != payload["started_at"]
    history = (tmp_path / "window-history.jsonl").read_text(encoding="utf-8")
    assert "usd-liquid-8" in history
    assert second["discovery"]["authority_conferred"] is False


def test_recorded_tape_stays_on_the_original_eight_pairs():
    recording = load_recording()
    assert recording["symbols"] == list(SYMBOLS)
    assert len(recording["symbols"]) == 8
    assert "TEST-USD" not in recording["symbols"]
