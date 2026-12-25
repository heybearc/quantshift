from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

from qs_v2.clock import iso, plus_seconds
from qs_v2.discover import apply_screen, run_discover
from qs_v2.engine import Engine
from qs_v2.live_paper import advance_live_paper
from qs_v2.models import Quote
from qs_v2.ops import live_path_proof
from qs_v2.paper import run_paper_discover
from qs_v2.store import MemoryStore


NOW = datetime(2026, 12, 25, 12, 0, 0, tzinfo=timezone.utc)
SYMBOLS = ("BTC-USD", "ETH-USD", "SOL-USD", "XRP-USD", "DOGE-USD", "ADA-USD", "AVAX-USD", "LINK-USD")


def _engine() -> Engine:
    engine = Engine(
        book_id="discover-test",
        venue="coinbase",
        per_side_bps=60,
        max_quote_age_seconds=60,
        store=MemoryStore(),
        budget_calls=100000,
    )
    engine.set_clock(NOW)
    return engine


def _quote(symbol: str, when: datetime, bid: str, ask: str, stale: bool = False) -> Quote:
    return Quote(
        symbol=symbol,
        event_time=when,
        receipt_time=when,
        bid=Decimal(bid),
        ask=Decimal(ask),
        stale=stale,
    )


def _ingest_flat(engine: Engine, when: datetime, stale: bool = False) -> None:
    engine.set_clock(when)
    for symbol in SYMBOLS:
        if symbol == "BTC-USD":
            engine.ingest(_quote(symbol, when, "50000.00", "50010.00", stale=stale))
        else:
            engine.ingest(_quote(symbol, when, "200.00", "200.20", stale=stale))


def test_screen_holds_until_two_fresh_quotes():
    engine = _engine()
    _ingest_flat(engine, NOW)
    decision = apply_screen(engine, NOW, "discover-1")
    assert decision["action"] == "hold"
    assert decision["outcome"] == "hold"
    assert engine.snapshot()["positions"] == []
    assert engine.snapshot()["cash"] == "10000.00"


def test_screen_buys_when_move_beats_round_trip_cost():
    engine = _engine()
    _ingest_flat(engine, NOW)
    later = NOW + timedelta(seconds=12)
    engine.set_clock(later)
    for symbol in SYMBOLS:
        if symbol == "BTC-USD":
            engine.ingest(_quote(symbol, later, "50000.00", "50010.00"))
        elif symbol == "ETH-USD":
            engine.ingest(_quote(symbol, later, "220.00", "220.20"))
        else:
            engine.ingest(_quote(symbol, later, "200.00", "200.20"))
    decision = apply_screen(engine, later, "discover-2")
    assert decision["action"] == "buy"
    assert decision["symbol"] == "ETH-USD"
    assert decision["outcome"] == "accepted"
    fill_at = later + timedelta(seconds=12)
    engine.set_clock(fill_at)
    engine.ingest(_quote("ETH-USD", fill_at, "220.10", "220.30"))
    fills = [event for event in engine.events if event["kind"] == "fill"]
    assert len(fills) == 1
    assert fills[0]["symbol"] == "ETH-USD"
    assert fills[0]["price"] == "220.30"
    assert engine.snapshot()["positions"][0]["symbol"] == "ETH-USD"


def test_screen_stays_cash_when_move_is_smaller_than_fees():
    engine = _engine()
    _ingest_flat(engine, NOW)
    later = NOW + timedelta(seconds=12)
    engine.set_clock(later)
    for symbol in SYMBOLS:
        if symbol == "BTC-USD":
            engine.ingest(_quote(symbol, later, "50005.00", "50015.00"))
        else:
            engine.ingest(_quote(symbol, later, "200.10", "200.30"))
    decision = apply_screen(engine, later, "discover-fee")
    assert decision["action"] in {"hold", "no_opportunity"}
    assert engine.snapshot()["positions"] == []
    assert engine.snapshot()["cash"] == "10000.00"


def test_screen_fails_closed_on_stale_quote():
    engine = _engine()
    _ingest_flat(engine, NOW)
    later = NOW + timedelta(seconds=12)
    engine.set_clock(later)
    for symbol in SYMBOLS:
        bid, ask = ("220.00", "220.20") if symbol == "ETH-USD" else ("200.00", "200.20")
        if symbol == "BTC-USD":
            engine.ingest(_quote(symbol, later, "51000.00", "51010.00", stale=True))
        else:
            engine.ingest(_quote(symbol, later, bid, ask, stale=True))
    decision = apply_screen(engine, later, "discover-stale")
    assert decision["action"] == "hold"
    assert "stale" in decision["reason"]
    assert engine.snapshot()["positions"] == []


def test_screen_sells_when_held_mid_falls():
    engine = _engine()
    _ingest_flat(engine, NOW)
    up = NOW + timedelta(seconds=12)
    engine.set_clock(up)
    for symbol in SYMBOLS:
        bid, ask = ("220.00", "220.20") if symbol == "ETH-USD" else ("200.00", "200.20")
        if symbol == "BTC-USD":
            engine.ingest(_quote(symbol, up, "50000.00", "50010.00"))
        else:
            engine.ingest(_quote(symbol, up, bid, ask))
    apply_screen(engine, up, "discover-buy")
    filled = up + timedelta(seconds=12)
    engine.set_clock(filled)
    engine.ingest(_quote("ETH-USD", filled, "220.10", "220.30"))
    assert engine.snapshot()["positions"]
    down = filled + timedelta(seconds=12)
    engine.set_clock(down)
    engine.ingest(_quote("ETH-USD", down, "210.00", "210.20"))
    decision = apply_screen(engine, down, "discover-sell")
    assert decision["action"] == "sell"
    assert decision["symbol"] == "ETH-USD"
    sold = down + timedelta(seconds=12)
    engine.set_clock(sold)
    engine.ingest(_quote("ETH-USD", sold, "209.90", "210.10"))
    assert engine.snapshot()["positions"] == []


def _ticker(symbol: str, bid: str, ask: str, when: datetime) -> dict[str, str]:
    return {
        "bid": bid,
        "ask": ask,
        "price": bid,
        "time": when.strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
        "volume": "1",
        "symbol": symbol,
    }


def _fetch_factory(books: dict[str, dict[str, str]]):
    def fetch(url: str):
        if "/market/products" in url:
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
        symbol = url.split("/products/")[1].split("/")[0]
        return books[symbol]

    return fetch


def _books(when: datetime, eth: tuple[str, str] = ("200.00", "200.20")) -> dict[str, dict[str, str]]:
    books = {symbol: _ticker(symbol, "200.00", "200.20", when) for symbol in SYMBOLS}
    books["BTC-USD"] = _ticker("BTC-USD", "50000.00", "50010.00", when)
    books["ETH-USD"] = _ticker("ETH-USD", eth[0], eth[1], when)
    return books


def test_live_discovery_book_keeps_quotes_and_does_not_promote(tmp_path: Path):
    first = advance_live_paper(root=tmp_path, fetch=_fetch_factory(_books(NOW)), now=NOW, force=True)
    assert first["runs"]["live"]["positions"] == []
    assert first["runs"]["live_discover"]["positions"] == []
    assert first["runs"]["live_discover"]["paid_calls"] is False
    assert first["discovery"]["authority_conferred"] is False
    assert first["discovery"]["window"]["days_required"] == 90
    assert first["discovery"]["window"]["closes_required"] == 100
    quotes = (tmp_path / "quotes.jsonl").read_text(encoding="utf-8")
    assert "ETH-USD" in quotes
    assert "TEST-USD" not in quotes

    later = NOW + timedelta(seconds=12)
    second = advance_live_paper(
        root=tmp_path,
        fetch=_fetch_factory(_books(later, ("220.00", "220.20"))),
        now=later,
        force=True,
    )
    decisions = [event for event in second["runs"]["live_discover"]["events"] if event["kind"] == "decision"]
    assert any(event["action"] == "buy" and event["symbol"] == "ETH-USD" for event in decisions)
    fill_at = later + timedelta(seconds=12)
    third = advance_live_paper(
        root=tmp_path,
        fetch=_fetch_factory(_books(fill_at, ("220.10", "220.30"))),
        now=fill_at,
        force=True,
    )
    fills = [event for event in third["runs"]["live_discover"]["events"] if event["kind"] == "fill"]
    assert fills
    assert fills[0]["symbol"] == "ETH-USD"
    assert third["broker"] is False
    assert third["realCapital"] is False
    proof = live_path_proof()
    assert proof["live_orders"] is False


def test_recorded_discovery_replays_public_tape_without_constructed_symbols():
    snap = run_paper_discover()
    assert snap["recorded"] is True
    assert snap["live_feed"] is False
    assert snap["constructed_fixture"] is False
    assert snap["paid_calls"] is False
    assert snap["authority_conferred"] is False
    assert "TEST-USD" not in (snap.get("symbols") or [])
    decisions = [event for event in snap["events"] if event["kind"] == "decision"]
    assert decisions
    assert all(event["model"] == "screen" for event in decisions)


def test_run_discover_records_explicit_hold_on_empty_move():
    quotes = []
    for offset in (0, 12):
        when = NOW + timedelta(seconds=offset)
        for symbol in SYMBOLS:
            quotes.append(
                {
                    "symbol": symbol,
                    "event_time": iso(when),
                    "receipt_time": iso(when),
                    "bid": "200.00",
                    "ask": "200.20",
                }
            )
    snap = run_discover(quotes, book_id="flat-discover", max_quote_age_seconds=60)
    assert snap["positions"] == []
    holds = [event for event in snap["events"] if event["kind"] == "decision" and event["action"] == "hold"]
    assert holds
    assert plus_seconds(NOW, 0) == NOW
