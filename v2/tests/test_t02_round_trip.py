from decimal import Decimal

from qs_v2.demo import run_accounting
from qs_v2.evaluate import score_book
from qs_v2.money import money


def test_coinbase_round_trip_nets_to_fixture():
    snap = run_accounting("coinbase")
    score = score_book(snap)
    assert snap["cash"] == "9998.97"
    assert score["ending_cash"] == "9998.97"
    assert score["net"] == "-1.03"
    assert score["fees"] == "6.03"
    holds = [event for event in snap["events"] if event["kind"] == "decision" and event["outcome"] == "hold"]
    assert len(holds) == 1
    fills = [event for event in snap["events"] if event["kind"] == "fill"]
    assert fills[0]["price"] == "100.00"
    assert fills[1]["price"] == "101.00"
    assert fills[0]["fee"] == "3.00"
    assert fills[1]["fee"] == "3.03"


def test_kraken_counterfactual_is_a_separate_ledger():
    coinbase = run_accounting("coinbase")
    kraken = run_accounting("kraken")
    assert kraken["cash"] == "10000.98"
    assert score_book(kraken)["net"] == "0.98"
    assert coinbase["book_id"] != kraken["book_id"]
    assert coinbase["cash"] != kraken["cash"]


def test_next_decision_sees_the_same_net_cash():
    snap = run_accounting("coinbase")
    assert snap["cash"] == snap["score"]["ending_cash"]
    assert money(snap["cash"]) == Decimal("9998.97")
