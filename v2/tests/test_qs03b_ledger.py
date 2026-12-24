import json
from pathlib import Path

BUNDLE = Path(__file__).resolve().parents[1] / "apps/web/public/demo/bundle.json"


def _cents(value: str) -> int:
    negative = value.startswith("-")
    whole, frac = value.replace("-", "").split(".")
    cents = int(whole) * 100 + int((frac + "00")[:2])
    return -cents if negative else cents


def _mark_at(run: dict, cursor: int) -> dict:
    cash = "10000.00"
    fees = 0
    qty = 0
    last_fill = None
    bid = None
    missing = False
    for event in run["events"]:
        if event["sequence"] > cursor:
            break
        if event.get("cash"):
            cash = event["cash"]
        if event["kind"] == "observation":
            missing = bool(event.get("missing_book"))
            if event.get("bid"):
                bid = event["bid"]
        if event["kind"] == "fill":
            fees += _cents(event["fee"])
            if event["side"] == "sell":
                qty -= int(float(event["quantity"]))
            else:
                qty += int(float(event["quantity"]))
                last_fill = event["price"]
    if qty <= 0:
        holdings = 0
        equity = _cents(cash)
    else:
        mark = None if missing else (bid or last_fill)
        assert mark is not None
        holdings = int(round(_cents(mark) * qty))
        equity = _cents(cash) + holdings
    return {
        "cash": cash,
        "holdings": holdings,
        "equity": equity,
        "net": equity - 1000000,
        "fees": fees,
        "qty": qty,
    }


def test_coinbase_event_5_marks_fill_not_cash_only_net():
    run = json.loads(BUNDLE.read_text())["runs"]["coinbase"]
    snap = _mark_at(run, 5)
    assert snap["cash"] == "9497.00"
    assert snap["holdings"] == 50000
    assert snap["equity"] == 999700
    assert snap["net"] == -300
    assert snap["fees"] == 300
    assert snap["cash"] != "9997.00"


def test_coinbase_later_marks_follow_bid_and_hide_until_cursor():
    run = json.loads(BUNDLE.read_text())["runs"]["coinbase"]
    at_six = _mark_at(run, 6)
    at_end = _mark_at(run, 10)
    assert at_six["equity"] == 999900
    assert at_end["equity"] == 999897
    assert at_end["qty"] == 0


def test_delayed_fill_marks_last_bid_not_signal_price():
    run = json.loads(BUNDLE.read_text())["runs"]["delayed"]
    snap = _mark_at(run, 5)
    assert snap["cash"] == "9486.94"
    assert snap["holdings"] == 50950
    assert snap["equity"] == 999644
