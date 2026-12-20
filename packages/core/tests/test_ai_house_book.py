"""The AI house book records its own opens and closes."""

from quantshift_core.ai_house_book import (
    ai_book_name,
    ledger_moves,
    mark_ledger,
    realized_pnl,
    touch_ai_heartbeat,
)


def test_ai_book_names_stay_off_the_house_books():
    assert ai_book_name("quantshift-equity") == "quantshift-ai-equity"
    assert ai_book_name("quantshift-crypto") == "quantshift-ai-crypto"
    assert ai_book_name("quantshift-kraken") == "quantshift-ai-kraken"
    assert "quantshift-equity" != ai_book_name("quantshift-equity")


def test_a_long_close_and_a_new_short_are_separate_moves():
    before = {"positions": [{"symbol": "AAA", "side": "long", "qty": 2, "entry": 10}]}
    after = {"positions": [{"symbol": "BBB", "side": "short", "qty": 1, "entry": 20}]}
    closes, opens = ledger_moves(before, after, {"AAA": 12, "BBB": 20})
    assert closes[0]["symbol"] == "AAA"
    assert closes[0]["pnl"] == 4
    assert opens[0]["symbol"] == "BBB"
    assert opens[0]["side"] == "SELL"


def test_holding_the_same_side_does_not_reopen_the_trade():
    held = {"symbol": "AAA", "side": "long", "qty": 2, "entry": 10}
    closes, opens = ledger_moves({"positions": [held]}, {"positions": [held]}, {"AAA": 11})
    assert closes == []
    assert opens == []


def test_a_short_close_pays_when_price_falls():
    assert realized_pnl({"qty": 3, "entry": 10, "side": "short"}, 8) == 6


def test_marks_use_the_latest_price():
    marked = mark_ledger(
        {"cash": 80, "equity": 100, "positions": [{"symbol": "AAA", "side": "long", "qty": 2, "entry": 10}]},
        {"AAA": 12},
    )
    assert marked["equity"] == 104
    assert marked["positions"][0]["mark"] == 12


def test_waiting_for_the_next_bar_does_not_need_a_database(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    touch_ai_heartbeat("quantshift-equity")
