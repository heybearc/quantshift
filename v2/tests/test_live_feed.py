from datetime import datetime, timedelta, timezone
from pathlib import Path

from qs_v2.live_feed import FeedError, poll_public_tickers
from qs_v2.live_paper import advance_live_paper
from qs_v2.ops import live_path_proof


NOW = datetime(2026, 12, 25, 12, 0, 0, tzinfo=timezone.utc)


def _ticker(symbol: str, bid: str, ask: str, when: datetime) -> dict[str, str]:
    return {
        "bid": bid,
        "ask": ask,
        "price": bid,
        "time": when.strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
        "volume": "1",
        "symbol": symbol,
    }


def _products(books: dict[str, dict[str, str]]) -> dict[str, object]:
    rows = []
    for index, symbol in enumerate(books):
        base, quote = symbol.split("-")
        rows.append(
            {
                "product_id": symbol,
                "base_currency_id": base,
                "quote_currency_id": quote,
                "status": "online",
                "is_disabled": False,
                "trading_disabled": False,
                "view_only": False,
                "approximate_quote_24h_volume": str(1000000 - index),
                "price": books[symbol]["bid"],
            }
        )
    return {"products": rows, "pagination": {"has_next": False}}


def _fetch_factory(books: dict[str, dict[str, str]]):
    def fetch(url: str):
        if "/market/products" in url:
            return _products(books)
        symbol = url.split("/products/")[1].split("/")[0]
        if symbol not in books:
            raise AssertionError(f"unexpected symbol {symbol}")
        return books[symbol]

    return fetch


def test_live_poll_reads_public_bid_ask_and_refuses_missing_book():
    books = {
        symbol: _ticker(symbol, "100.00", "100.10", NOW)
        for symbol in ("BTC-USD", "ETH-USD", "SOL-USD", "XRP-USD", "DOGE-USD", "ADA-USD", "AVAX-USD", "LINK-USD")
    }
    books["BTC-USD"] = _ticker("BTC-USD", "50405.75", "50405.76", NOW)
    poll = poll_public_tickers(fetch=_fetch_factory(books), now=NOW)
    assert poll["live_feed"] is True
    assert poll["broker"] is False
    assert poll["tickers"]["BTC-USD"]["bid"] == "50405.75"
    assert "TEST-USD" not in poll["symbols"]

    broken = dict(books)
    broken["ETH-USD"] = {"price": "1"}
    try:
        poll_public_tickers(fetch=_fetch_factory(broken), now=NOW)
        raise AssertionError("missing bid/ask should fail closed")
    except FeedError:
        pass


def test_live_paper_cash_stays_flat_and_btc_fills_on_later_quote(tmp_path: Path):
    first_books = {
        symbol: _ticker(symbol, "200.00", "200.20", NOW)
        for symbol in ("BTC-USD", "ETH-USD", "SOL-USD", "XRP-USD", "DOGE-USD", "ADA-USD", "AVAX-USD", "LINK-USD")
    }
    first_books["BTC-USD"] = _ticker("BTC-USD", "50000.00", "50010.00", NOW)
    first = advance_live_paper(root=tmp_path, fetch=_fetch_factory(first_books), now=NOW, force=True)
    assert first["runs"]["live"]["cash"] == "10000.00"
    assert first["runs"]["live"]["positions"] == []
    assert first["runs"]["live_btc"]["live_feed"] is True
    assert first["runs"]["live_discover"]["screen"] == "mid-move-after-costs"
    assert first["broker"] is False
    assert first["realCapital"] is False

    later = NOW + timedelta(seconds=12)
    second_books = {
        symbol: _ticker(symbol, "201.00", "201.20", later)
        for symbol in first_books
    }
    second_books["BTC-USD"] = _ticker("BTC-USD", "50020.00", "50030.00", later)
    second = advance_live_paper(root=tmp_path, fetch=_fetch_factory(second_books), now=later, force=True)
    fills = [event for event in second["runs"]["live_btc"]["events"] if event["kind"] == "fill"]
    assert len(fills) == 1
    assert fills[0]["symbol"] == "BTC-USD"
    assert fills[0]["quantity"] == "0.0100"
    assert fills[0]["price"] == "50030.00"
    assert second["runs"]["live"]["positions"] == []
    journal = (tmp_path / "journal.jsonl").read_text(encoding="utf-8")
    assert "TEST-USD" not in journal
    assert "api_key" not in journal
    assert "CDP_API_KEY" not in journal
    assert second["orders"] is False


def test_live_feed_failure_does_not_invent_quotes(tmp_path: Path):
    books = {
        symbol: _ticker(symbol, "200.00", "200.20", NOW)
        for symbol in ("BTC-USD", "ETH-USD", "SOL-USD", "XRP-USD", "DOGE-USD", "ADA-USD", "AVAX-USD", "LINK-USD")
    }
    advance_live_paper(root=tmp_path, fetch=_fetch_factory(books), now=NOW, force=True)

    def boom(url: str):
        raise FeedError("offline")

    later = NOW + timedelta(seconds=12)
    stale = advance_live_paper(root=tmp_path, fetch=boom, now=later, force=True)
    assert stale["stale"] is True
    assert stale["runs"]["live"]["cash"] == "10000.00"
    proof = live_path_proof()
    assert proof["live_orders"] is False
    assert proof["broker_called"] is False
