"""Honest evaluation of closed trades.

Win rate is a diagnostic. A book passes when expectancy after costs is
positive, profit factor clears the floor, drawdown stays inside the limit,
and there are enough closes that the result is not one lucky trade.
"""

from typing import Any, Dict, Iterable, List, Optional, Sequence


FILL_COST_RATES = {
    "quantshift-equity": 0.0001,
    "quantshift-crypto": 0.006,
    "quantshift-kraken": 0.004,
    "quantshift-kraken-sprint": 0.004,
    "quantshift-ai-equity": 0.0001,
    "quantshift-ai-crypto": 0.006,
    "quantshift-ai-kraken": 0.004,
    "quantshift-ai-kraken-sprint": 0.004,
}

PAPER_WINDOW_FROM = "2026-12-18"
MIN_CLOSES = 10
MIN_STAND_DOWN_CLOSES = 30
MIN_PROFIT_FACTOR = 1.3
MAX_DRAWDOWN_PCT = 15.0
WINDOW_WEEKS = 4

SCORED_STRATEGIES = (
    "TradeConfidentSetup",
    "VolatilityBreakoutSetup",
    "BandSnapSetup",
)

STRATEGY_EDGES = {
    "TradeConfidentSetup": (
        "Buy a washout reversal at a pivot when daily money flow and trend agree. "
        "The next pivot is at least twice as far as the stop, so a winner can be larger than a loser."
    ),
    "VolatilityBreakoutSetup": (
        "Buy a volatility expansion after a squeeze when price still has room to the next pivot. "
        "The stop cuts the loser; the pivot is the payoff."
    ),
    "BandSnapSetup": (
        "Fade a finished 15-minute tag of the outer band back to the middle. "
        "The snap is small, so the reward must cover the stop after costs."
    ),
    "SprintBreakSetup": (
        "Take a 15-minute close beyond the recent range. The target is twice the stop, "
        "so the book can lose more often than it wins and still make money."
    ),
    "BollingerBounce": (
        "Buy a stretch outside the band that closes back inside, expecting a return toward the middle."
    ),
    "RSIMeanReversion": (
        "Buy an oversold reading that turns up, expecting price to revert toward its recent average."
    ),
    "VWAPReversionStrategy": (
        "Buy a stretch away from VWAP, expecting price to return toward the session's volume-weighted price."
    ),
    "KeltnerChannelStrategy": (
        "Trade a close back inside the Keltner channel after a stretch beyond it."
    ),
    "MACrossoverStrategy": (
        "Follow a moving-average cross. Wins are less frequent; winners are meant to be larger than losers."
    ),
    "BreakoutMomentum": (
        "Buy a break of a recent high with momentum. The stop is tight; the trend is the payoff."
    ),
    "DonchianBreakoutStrategy": (
        "Buy a close beyond the Donchian high and trail the exit so a trend can pay for the failed breaks."
    ),
}


def fill_cost(bot_name: str, notional: float) -> float:
    rate = FILL_COST_RATES.get(bot_name, 0.0)
    return round(abs(float(notional or 0)) * rate, 2)


def after_cost_pnl(
    bot_name: str,
    pnl: float,
    quantity: float,
    entry_price: float,
    exit_price: Optional[float] = None,
) -> float:
    entry_cost = fill_cost(bot_name, abs(quantity) * abs(entry_price or 0))
    exit_notional = abs(quantity) * abs(exit_price if exit_price is not None else entry_price or 0)
    return float(pnl) - entry_cost - fill_cost(bot_name, exit_notional)


def score_pnls(pnls: Sequence[float]) -> Dict[str, Any]:
    values = [float(pnl) for pnl in pnls]
    wins = [pnl for pnl in values if pnl > 0]
    losses = [pnl for pnl in values if pnl < 0]
    decided = len(wins) + len(losses)
    avg_win = (sum(wins) / len(wins)) if wins else None
    avg_loss = (abs(sum(losses) / len(losses))) if losses else None
    gross_win = sum(wins)
    gross_loss = abs(sum(losses))
    profit_factor = None if gross_loss == 0 else gross_win / gross_loss
    payoff = None if not avg_win or not avg_loss else avg_win / avg_loss
    expectancy = None
    if decided and avg_win is not None:
        expectancy = ((len(wins) / decided) * avg_win) - ((len(losses) / decided) * (avg_loss or 0))
    elif decided and avg_loss is not None:
        expectancy = -((len(losses) / decided) * avg_loss)
    return {
        "trades": len(values),
        "wins": len(wins),
        "losses": len(losses),
        "win_rate": (len(wins) / len(values)) if values else 0.0,
        "avg_win": avg_win,
        "avg_loss": avg_loss,
        "payoff": payoff,
        "profit_factor": profit_factor,
        "expectancy": expectancy,
        "total_pnl": sum(values),
        "max_drawdown_pct": _drawdown_pct(values),
    }


def _drawdown_pct(pnls: Sequence[float], starting_capital: float = 10000.0) -> float:
    if starting_capital <= 0:
        return 0.0
    cumulative = 0.0
    peak = 0.0
    worst = 0.0
    for pnl in pnls:
        cumulative += pnl
        if cumulative > peak:
            peak = cumulative
        peak_equity = starting_capital + peak
        equity = starting_capital + cumulative
        if peak_equity <= 0 or equity >= peak_equity:
            continue
        decline = ((peak_equity - equity) / peak_equity) * 100
        if decline > worst:
            worst = decline
    return worst


def should_stand_down(score: Dict[str, Any], min_closes: int = MIN_STAND_DOWN_CLOSES) -> bool:
    """Pause a strategy whose closed book is losing money after enough trades."""
    if int(score.get("trades") or score.get("closes") or 0) < min_closes:
        return False
    expectancy = score.get("expectancy")
    factor = score.get("profit_factor")
    if expectancy is not None and float(expectancy) <= 0:
        return True
    return factor is not None and float(factor) < 1


def paper_window_gate(score: Dict[str, Any], weeks_elapsed: float) -> Dict[str, Any]:
    """Score the house paper window. Win rate is reported and never a gate."""
    reasons: List[str] = []
    trades = int(score.get("trades") or 0)
    expectancy = score.get("expectancy")
    factor = score.get("profit_factor")
    drawdown = float(score.get("max_drawdown_pct") or 0)
    if weeks_elapsed < WINDOW_WEEKS:
        reasons.append(f"window needs {WINDOW_WEEKS} weeks")
    if trades < MIN_CLOSES:
        reasons.append(f"need {MIN_CLOSES} closes")
    if expectancy is None or float(expectancy) <= 0:
        reasons.append("expectancy after costs must be positive")
    if factor is None or float(factor) < MIN_PROFIT_FACTOR:
        reasons.append(f"profit factor must be at least {MIN_PROFIT_FACTOR}")
    if drawdown >= MAX_DRAWDOWN_PCT:
        reasons.append(f"drawdown must stay under {MAX_DRAWDOWN_PCT:.0f}%")
    passed = not reasons
    return {
        "passed": passed,
        "ready": weeks_elapsed >= WINDOW_WEEKS and trades >= MIN_CLOSES,
        "reasons": reasons,
        "win_rate_is_diagnostic": True,
    }


def score_closed_trades(trades: Iterable[Dict[str, Any]]) -> Dict[str, Any]:
    pnls = []
    for trade in trades:
        pnl = trade.get("pnl")
        if pnl is None:
            continue
        pnls.append(
            after_cost_pnl(
                str(trade.get("bot_name") or trade.get("botName") or ""),
                float(pnl),
                float(trade.get("quantity") or 0),
                float(trade.get("entry_price") or trade.get("entryPrice") or 0),
                None if trade.get("exit_price", trade.get("exitPrice")) is None
                else float(trade.get("exit_price", trade.get("exitPrice"))),
            )
        )
    return score_pnls(pnls)
