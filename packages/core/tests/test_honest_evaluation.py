"""Honest evaluation scores payoff, not win rate."""

from quantshift_core.honest_evaluation import (
    after_cost_pnl,
    paper_window_gate,
    score_pnls,
    should_stand_down,
)
from quantshift_core.strategy_ranker import choose_buy, normalize_close, score_closes
from quantshift_core.strategies.base_strategy import Signal, SignalType
from datetime import datetime, timezone


def test_low_win_rate_can_still_have_positive_expectancy():
    score = score_pnls([300, -100, -100, -100, 300, -100])
    assert score["win_rate"] < 0.5
    assert score["expectancy"] > 0
    assert score["profit_factor"] > 1.3
    assert should_stand_down(score, min_closes=6) is False


def test_high_win_rate_can_still_lose_money():
    score = score_pnls([50, 50, 50, 50, 50, 50, 50, -150, -150, -150])
    assert score["win_rate"] >= 0.65
    assert score["expectancy"] < 0
    assert should_stand_down(score, min_closes=10) is True


def test_after_cost_expectancy_uses_the_book_rate():
    raw = 10.0
    costed = after_cost_pnl("quantshift-crypto", raw, 1, 1000, 1010)
    assert costed < raw


def test_paper_window_ignores_win_rate():
    score = score_pnls([300, -100, -100, -100, 300, -100, 300, -100, 300, -100])
    gate = paper_window_gate(score, weeks_elapsed=4)
    assert score["win_rate"] < 0.45
    assert gate["passed"] is True
    assert gate["win_rate_is_diagnostic"] is True


def test_a_losing_low_hit_rate_setup_stands_down():
    vol = Signal(
        SignalType.BUY,
        "AAPL",
        datetime.now(timezone.utc),
        10,
        metadata={"strategy": "VolatilityBreakoutSetup"},
    )
    closes = [
        normalize_close({"strategy": "VolatilityBreakoutSetup", "pnl": -1, "regime": "bull_trending"}),
        normalize_close({"strategy": "VolatilityBreakoutSetup", "pnl": -2, "regime": "bull_trending"}),
    ]
    score = score_closes(closes, "VolatilityBreakoutSetup", "bull_trending")
    choice = choose_buy([vol], {"VolatilityBreakoutSetup": score}, 2)
    assert choice["reason"] == "stood_down"


def test_a_profitable_low_hit_rate_setup_stays_on():
    vol = Signal(
        SignalType.BUY,
        "AAPL",
        datetime.now(timezone.utc),
        10,
        metadata={"strategy": "VolatilityBreakoutSetup"},
    )
    closes = [
        normalize_close({"strategy": "VolatilityBreakoutSetup", "pnl": 30, "regime": "bull_trending"}),
        normalize_close({"strategy": "VolatilityBreakoutSetup", "pnl": -5, "regime": "bull_trending"}),
        normalize_close({"strategy": "VolatilityBreakoutSetup", "pnl": -5, "regime": "bull_trending"}),
    ]
    score = score_closes(closes, "VolatilityBreakoutSetup", "bull_trending")
    assert score["hit_rate"] < 0.35
    assert score["expectancy"] > 0
    choice = choose_buy([vol], {"VolatilityBreakoutSetup": score}, 2)
    assert choice["reason"] == "scored"
    assert len(choice["signals"]) == 1
