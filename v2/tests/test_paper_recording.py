import json
from pathlib import Path

from qs_v2.capture_coinbase import SYMBOLS, recording_path
from qs_v2.demo import demo_bundle
from qs_v2.ops import live_path_proof
from qs_v2.paper import load_recording, run_paper_btc, run_paper_cash, run_paper_discover

BUNDLE = Path(__file__).resolve().parents[1] / "apps/web/public/demo/bundle.json"


def test_recording_is_public_coinbase_tape_not_constructed_fixture():
    recording = load_recording()
    assert recording["source"] == "coinbase_exchange_public"
    assert recording["read_only"] is True
    assert recording["broker"] is False
    assert recording["live_feed"] is False
    assert recording["symbols"] == list(SYMBOLS)
    assert "TEST-USD" not in recording["symbols"]
    assert recording["quotes"]
    assert all(row["symbol"] in SYMBOLS for row in recording["quotes"])
    ticker = recording["tickers"]["BTC-USD"]
    assert float(ticker["bid"]) > 1000
    assert float(ticker["ask"]) >= float(ticker["bid"])


def test_paper_cash_book_replays_recorded_quotes_and_stays_flat():
    snap = run_paper_cash()
    assert snap["cash"] == "10000.00"
    assert snap["equity"] == "10000.00"
    assert snap["positions"] == []
    assert snap["recorded"] is True
    assert snap["constructed_fixture"] is False
    observations = [event for event in snap["events"] if event["kind"] == "observation"]
    assert observations
    assert {event["symbol"] for event in observations} == set(SYMBOLS)
    assert all(event["symbol"] != "TEST-USD" for event in observations)


def test_paper_btc_hold_fills_on_later_recorded_quote():
    snap = run_paper_btc()
    fills = [event for event in snap["events"] if event["kind"] == "fill"]
    decisions = [event for event in snap["events"] if event["kind"] == "decision"]
    assert len(fills) == 1
    assert fills[0]["symbol"] == "BTC-USD"
    assert fills[0]["quantity"] == "0.0100"
    assert decisions[0]["model"] == "baseline"
    assert snap["positions"][0]["qty"] == "0.0100"
    fill_time = fills[0]["clock"]
    decision_time = decisions[0]["completed_at"]
    assert fill_time > decision_time
    recording = load_recording()
    recorded_asks = {
        row["ask"]
        for row in recording["quotes"]
        if row["symbol"] == "BTC-USD"
    }
    assert fills[0]["price"] in recorded_asks


def test_bundle_keeps_constructed_fixture_and_adds_paper_runs():
    bundle = json.loads(BUNDLE.read_text())
    assert bundle["runs"]["coinbase"]["label"] == "Synthetic accounting fixture"
    event5 = next(event for event in bundle["runs"]["coinbase"]["events"] if event["sequence"] == 5)
    assert event5["cash"] == "9497.00"
    assert bundle["runs"]["paper"]["recorded"] is True
    assert bundle["runs"]["paper_btc"]["source"] == "coinbase_exchange_public"
    assert bundle["runs"]["paper_discover"]["screen"] == "mid-move-after-costs"
    assert bundle["runs"]["paper_discover"]["authority_conferred"] is False
    assert bundle["realCapital"] is False


def test_paper_path_still_has_no_live_broker():
    proof = live_path_proof()
    assert proof["live_orders"] is False
    assert proof["broker_called"] is False
    source = recording_path().read_text()
    assert "api_key" not in source
    assert "TEST-USD" not in source
