import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from qs_v2.live_paper import KEEP_HOURS, KEEP_REJECTS, advance_live_paper, read_live_snapshot

NOW = datetime(2026, 12, 25, 12, 0, 0, tzinfo=timezone.utc)
SYMBOLS = ("BTC-USD", "ETH-USD", "SOL-USD", "XRP-USD", "DOGE-USD", "ADA-USD", "AVAX-USD", "LINK-USD")
ROUTE = Path(__file__).resolve().parents[1] / "apps" / "web" / "app" / "api" / "labs" / "live" / "route.ts"
NODE_DEFAULT_MAX_BUFFER = 1024 * 1024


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


def _books(when: datetime, bump: int) -> dict[str, dict[str, str]]:
    books = {symbol: _ticker(symbol, f"{200 + bump}.00", f"{200 + bump}.20", when) for symbol in SYMBOLS}
    books["BTC-USD"] = _ticker("BTC-USD", f"{50000 + bump}.00", f"{50010 + bump}.00", when)
    return books


def test_live_route_reads_payloads_larger_than_node_default_buffer():
    source = ROUTE.read_text(encoding="utf-8")
    assert "maxBuffer" in source
    assert "1024 * 1024" in source or "8 * 1024 * 1024" in source


def test_live_paper_trims_stale_discovery_decisions_and_keeps_btc_fill(tmp_path: Path):
    polls = 18
    payload = None
    for index in range(polls):
        when = NOW + timedelta(minutes=15 * index)
        payload = advance_live_paper(
            root=tmp_path,
            fetch=_fetch_factory(_books(when, index)),
            now=when,
            force=True,
        )
    assert payload is not None
    discover_decisions = [
        event for event in payload["runs"]["live_discover"]["events"] if event["kind"] == "decision"
    ]
    assert len(discover_decisions) < polls
    kept_after = NOW + timedelta(minutes=15 * (polls - 1)) - timedelta(hours=KEEP_HOURS)
    for event in discover_decisions:
        stamp = event.get("clock") or event.get("completed_at") or event.get("decided_at")
        assert stamp is not None
        assert stamp >= kept_after.strftime("%Y-%m-%dT%H:%M:%SZ")
    fills = [event for event in payload["runs"]["live_btc"]["events"] if event["kind"] == "fill"]
    assert len(fills) == 1
    assert fills[0]["quantity"] == "0.0100"
    btc_decisions = [
        event
        for event in payload["runs"]["live_btc"]["events"]
        if event["kind"] == "decision" and event.get("decision_id") == "live-btc-buy"
    ]
    assert len(btc_decisions) == 1
    journal_lines = [line for line in (tmp_path / "journal.jsonl").read_text(encoding="utf-8").splitlines() if line]
    assert len(journal_lines) == polls
    encoded = json.dumps(payload, default=str)
    assert payload["broker"] is False
    assert payload["realCapital"] is False
    assert payload["orders"] is False
    assert len(encoded) < NODE_DEFAULT_MAX_BUFFER


def test_live_snapshot_caps_reject_flood_without_advancing(tmp_path: Path):
    rejects = [
        {
            "kind": "order_rejected",
            "order_id": f"ord-{index}",
            "reason": "no position to sell",
            "clock": "2026-12-26T22:00:00Z",
        }
        for index in range(KEEP_REJECTS + 40)
    ]
    snapshot = {
        "live_feed": True,
        "broker": False,
        "realCapital": False,
        "orders": False,
        "runs": {
            "live_discover": {
                "events": [{"kind": "book_opened", "cash": "10000.00"}, *rejects],
            }
        },
    }
    (tmp_path / "snapshot.json").write_text(json.dumps(snapshot), encoding="utf-8")
    payload = read_live_snapshot(tmp_path)
    assert payload is not None
    assert payload["advanced"] is False
    assert payload["read_only"] is True
    kept = [event for event in payload["runs"]["live_discover"]["events"] if event["kind"] == "order_rejected"]
    assert len(kept) == KEEP_REJECTS
    assert kept[0]["order_id"] == "ord-40"
    assert kept[-1]["order_id"] == f"ord-{KEEP_REJECTS + 39}"
    stored = json.loads((tmp_path / "snapshot.json").read_text(encoding="utf-8"))
    stored_rejects = [event for event in stored["runs"]["live_discover"]["events"] if event["kind"] == "order_rejected"]
    assert len(stored_rejects) == KEEP_REJECTS + 40
