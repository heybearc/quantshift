from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

from qs_v2.clock import iso, plus_seconds
from qs_v2.discover import apply_screen, run_discover
from qs_v2.engine import Engine
from qs_v2.live_paper import advance_live_paper
from qs_v2.models import DecisionRequest, Quote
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


def test_screen_does_not_buy_again_while_an_order_is_pending():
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
    first = apply_screen(engine, later, "discover-pending-1")
    assert first["action"] == "buy"
    assert engine.pending
    second = apply_screen(engine, later, "discover-pending-2")
    buys = [event for event in engine.events if event["kind"] == "decision" and event["action"] == "buy"]
    assert second["action"] == "hold"
    assert "pending" in second["reason"]


def test_screen_does_not_sell_again_while_an_exit_is_pending():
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
    bought = apply_screen(engine, later, "discover-sell-pending-buy")
    assert bought["action"] == "buy"
    fill_at = later + timedelta(seconds=12)
    engine.set_clock(fill_at)
    engine.ingest(_quote("ETH-USD", fill_at, "220.10", "220.30"))
    assert engine.snapshot()["positions"][0]["symbol"] == "ETH-USD"
    drop_at = fill_at + timedelta(seconds=12)
    engine.set_clock(drop_at)
    engine.ingest(_quote("ETH-USD", drop_at, "200.00", "200.20"))
    first_sell = apply_screen(engine, drop_at, "discover-sell-pending-1")
    assert first_sell["action"] == "sell"
    assert engine.pending
    second_sell = apply_screen(engine, drop_at, "discover-sell-pending-2")
    sells = [event for event in engine.events if event["kind"] == "decision" and event["action"] == "sell"]
    assert second_sell["action"] == "hold"
    assert "pending sell" in second_sell["reason"]
    assert len(sells) == 1
    assert engine.snapshot()["positions"][0]["symbol"] == "ETH-USD"


def test_subcent_fill_keeps_entry_precision_and_can_sell():
    engine = _engine()
    engine.set_clock(NOW)
    engine.ingest(_quote("NOICE-USD", NOW, "0.00000980", "0.00000990"))
    later = NOW + timedelta(seconds=12)
    engine.set_clock(later)
    engine.ingest(_quote("NOICE-USD", later, "0.00001040", "0.00001050"))
    decision = apply_screen(engine, later, "discover-subcent-buy")
    assert decision["action"] == "buy"
    fill_at = later + timedelta(seconds=12)
    engine.set_clock(fill_at)
    engine.ingest(_quote("NOICE-USD", fill_at, "0.00001040", "0.00001050"))
    position = engine.snapshot()["positions"][0]
    assert position["symbol"] == "NOICE-USD"
    assert Decimal(position["entry"]) == Decimal("0.00001050")
    held_qty = Decimal(position["qty"])
    engine.submit(
        DecisionRequest(
            decision_id="discover-subcent-add",
            symbol="NOICE-USD",
            action="buy",
            quantity=held_qty,
            decided_at=fill_at,
            completed_at=fill_at + timedelta(seconds=1),
            reason="second paper lot",
            snapshot_id="snap-discover",
            model="screen",
        )
    )
    add_at = fill_at + timedelta(seconds=12)
    engine.set_clock(add_at)
    engine.ingest(_quote("NOICE-USD", add_at, "0.00001040", "0.00001050"))
    added = engine.snapshot()["positions"][0]
    assert Decimal(added["qty"]) == held_qty * 2
    assert Decimal(added["entry"]) == Decimal("0.00001050")
    down = fill_at + timedelta(seconds=12)
    engine.set_clock(down)
    engine.ingest(_quote("NOICE-USD", down, "0.00000900", "0.00000910"))
    sell = apply_screen(engine, down, "discover-subcent-sell")
    assert sell["action"] == "sell"
    sold = down + timedelta(seconds=12)
    engine.set_clock(sold)
    engine.ingest(_quote("NOICE-USD", sold, "0.00000890", "0.00000900"))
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
    assert len(fills) == 1
    assert third["runs"]["live_discover"]["positions"][0]["entry"] != "0.00"
    fourth_at = fill_at + timedelta(seconds=12)
    fourth = advance_live_paper(
        root=tmp_path,
        fetch=_fetch_factory(_books(fourth_at, ("220.10", "220.30"))),
        now=fourth_at,
        force=True,
    )
    later_fills = [event for event in fourth["runs"]["live_discover"]["events"] if event["kind"] == "fill"]
    buy_fills = [event for event in later_fills if event["side"] == "buy"]
    assert len(buy_fills) == 1
    assert fourth["runs"]["live_discover"]["positions"] == [] or fourth["runs"]["live_discover"]["positions"][0]["symbol"] == "ETH-USD"
    assert third["broker"] is False
    assert third["realCapital"] is False
    proof = live_path_proof()
    assert proof["live_orders"] is False


def test_live_discovery_restarts_a_zero_entry_book(tmp_path: Path):
    first = advance_live_paper(root=tmp_path, fetch=_fetch_factory(_books(NOW)), now=NOW, force=True)
    started = first["discovery"]["window"]["started_at"]
    path = tmp_path / "discover.json"
    payload = __import__("json").loads(path.read_text(encoding="utf-8"))
    payload["state"]["positions"] = [
        {
            "symbol": "NOICE-USD",
            "qty": "1000",
            "entry": "0.00",
            "side": "long",
            "exit_owner": "1",
            "mark": "0.00000994",
            "mark_status": "stale",
        }
    ]
    path.write_text(__import__("json").dumps(payload), encoding="utf-8")
    later = NOW + timedelta(seconds=12)
    second = advance_live_paper(root=tmp_path, fetch=_fetch_factory(_books(later)), now=later, force=True)
    assert second["runs"]["live_discover"]["positions"] == []
    assert second["runs"]["live_discover"]["cash"] == "10000.00"
    assert second["discovery"]["window"]["started_at"] != started
    assert list(tmp_path.glob("discover-corrupt-*.json"))
    history = (tmp_path / "window-history.jsonl").read_text(encoding="utf-8")
    assert started in history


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
