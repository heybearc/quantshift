/** Honest evaluation of closed trades. Win rate is a diagnostic, never a gate. */

export const FILL_COST_RATES: Record<string, number> = {
  "quantshift-equity": 0.0001,
  "quantshift-crypto": 0.006,
  "quantshift-kraken": 0.004,
  "quantshift-kraken-sprint": 0.004,
  "quantshift-ai-equity": 0.0001,
  "quantshift-ai-crypto": 0.006,
  "quantshift-ai-kraken": 0.004,
  "quantshift-ai-kraken-sprint": 0.004,
};

export type TradeScoreInput = {
  botName: string;
  pnl: number;
  quantity: number;
  entryPrice: number;
  exitPrice?: number | null;
};

export type Score = {
  trades: number;
  wins: number;
  losses: number;
  winRate: number;
  avgWin: number | null;
  avgLoss: number | null;
  payoff: number | null;
  profitFactor: number | null;
  expectancy: number | null;
  totalPnl: number;
  maxDrawdownPct: number;
};

export function fillCost(botName: string, notional: number): number {
  const rate = FILL_COST_RATES[botName] ?? 0;
  return Math.round(Math.abs(notional) * rate * 100) / 100;
}

export function afterCostPnl(trade: TradeScoreInput): number {
  const entryCost = fillCost(trade.botName, Math.abs(trade.quantity) * Math.abs(trade.entryPrice || 0));
  const exitPrice = trade.exitPrice == null ? trade.entryPrice : trade.exitPrice;
  const exitCost = fillCost(trade.botName, Math.abs(trade.quantity) * Math.abs(exitPrice || 0));
  return trade.pnl - entryCost - exitCost;
}

export function scorePnls(pnls: number[], startingCapital = 10000): Score {
  const wins = pnls.filter((pnl) => pnl > 0);
  const losses = pnls.filter((pnl) => pnl < 0);
  const decided = wins.length + losses.length;
  const avgWin = wins.length ? wins.reduce((sum, pnl) => sum + pnl, 0) / wins.length : null;
  const avgLoss = losses.length ? Math.abs(losses.reduce((sum, pnl) => sum + pnl, 0) / losses.length) : null;
  const grossWin = wins.reduce((sum, pnl) => sum + pnl, 0);
  const grossLoss = Math.abs(losses.reduce((sum, pnl) => sum + pnl, 0));
  let expectancy: number | null = null;
  if (decided && avgWin != null) {
    expectancy = (wins.length / decided) * avgWin - (losses.length / decided) * (avgLoss || 0);
  } else if (decided && avgLoss != null) {
    expectancy = -((losses.length / decided) * avgLoss);
  }
  return {
    trades: pnls.length,
    wins: wins.length,
    losses: losses.length,
    winRate: pnls.length ? (wins.length / pnls.length) * 100 : 0,
    avgWin,
    avgLoss,
    payoff: avgWin != null && avgLoss ? avgWin / avgLoss : null,
    profitFactor: grossLoss > 0 ? grossWin / grossLoss : null,
    expectancy,
    totalPnl: pnls.reduce((sum, pnl) => sum + pnl, 0),
    maxDrawdownPct: drawdownPct(pnls, startingCapital),
  };
}

export function scoreTrades(trades: TradeScoreInput[], startingCapital = 10000): Score {
  return scorePnls(trades.map(afterCostPnl), startingCapital);
}

function drawdownPct(pnls: number[], startingCapital: number): number {
  if (startingCapital <= 0) return 0;
  let cumulative = 0;
  let peak = 0;
  let worst = 0;
  for (const pnl of pnls) {
    cumulative += pnl;
    if (cumulative > peak) peak = cumulative;
    const peakEquity = startingCapital + peak;
    const equity = startingCapital + cumulative;
    if (peakEquity <= 0 || equity >= peakEquity) continue;
    const decline = ((peakEquity - equity) / peakEquity) * 100;
    if (decline > worst) worst = decline;
  }
  return worst;
}

export function shouldStandDown(score: Score, minCloses = 30): boolean {
  if (score.trades < minCloses) return false;
  if (score.expectancy != null && score.expectancy <= 0) return true;
  return score.profitFactor != null && score.profitFactor < 1;
}
