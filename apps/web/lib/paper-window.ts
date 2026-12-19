import { Score } from "@/lib/honest-evaluation";

/** New clock. The 2026-12-15 window used a win-rate gate and is closed. */
export const PAPER_WINDOW_FROM = new Date("2026-12-18T00:00:00.000Z");
export const PAPER_WINDOW_UNTIL = new Date("2027-01-15T00:00:00.000Z");
export const WINDOW_WEEKS = 4;
export const MIN_CLOSES = 10;
export const MIN_PROFIT_FACTOR = 1.3;
export const MAX_DRAWDOWN_PCT = 15;
export const SCORED_STRATEGIES = [
  "TradeConfidentSetup",
  "VolatilityBreakoutSetup",
  "BandSnapSetup",
];
export const HOUSE_BOOKS = [
  "quantshift-equity",
  "quantshift-crypto",
  "quantshift-kraken",
];

/** Paper books the model trades beside the rule books. */
export const AI_HOUSE_BOOKS = [
  "quantshift-ai-equity",
  "quantshift-ai-crypto",
  "quantshift-ai-kraken",
];

export const AI_BOOK_START: Record<string, number> = {
  "quantshift-ai-crypto": 10000,
  "quantshift-ai-kraken": 5000,
  "quantshift-ai-kraken-sprint": 5000,
};

export const AI_BOOK_LABELS: Record<string, string> = {
  "quantshift-ai-equity": "AI Equity",
  "quantshift-ai-crypto": "AI Coinbase",
  "quantshift-ai-kraken": "AI Kraken",
  "quantshift-ai-kraken-sprint": "AI Sprint",
};

export const STRATEGY_EDGES: Record<string, string> = {
  TradeConfidentSetup:
    "Buy a washout reversal at a pivot when daily money flow and trend agree. The next pivot is at least twice as far as the stop, so a winner can be larger than a loser.",
  VolatilityBreakoutSetup:
    "Buy a volatility expansion after a squeeze when price still has room to the next pivot. The stop cuts the loser; the pivot is the payoff.",
  BandSnapSetup:
    "Fade a finished 15-minute tag of the outer band back to the middle. The snap is small, so the reward must cover the stop after costs.",
  SprintBreakSetup:
    "Take a 15-minute close beyond the recent range. The target is twice the stop, so the book can lose more often than it wins and still make money.",
};

export function weeksElapsed(now = new Date()): number {
  return (now.getTime() - PAPER_WINDOW_FROM.getTime()) / (7 * 24 * 60 * 60 * 1000);
}

export function paperWindowGate(score: Score, weeks = weeksElapsed()) {
  const reasons: string[] = [];
  if (weeks < WINDOW_WEEKS) reasons.push(`window needs ${WINDOW_WEEKS} weeks`);
  if (score.trades < MIN_CLOSES) reasons.push(`need ${MIN_CLOSES} closes`);
  if (score.expectancy == null || score.expectancy <= 0) {
    reasons.push("expectancy after costs must be positive");
  }
  if (score.profitFactor == null || score.profitFactor < MIN_PROFIT_FACTOR) {
    reasons.push(`profit factor must be at least ${MIN_PROFIT_FACTOR}`);
  }
  if (score.maxDrawdownPct >= MAX_DRAWDOWN_PCT) {
    reasons.push(`drawdown must stay under ${MAX_DRAWDOWN_PCT}%`);
  }
  return {
    passed: reasons.length === 0,
    ready: weeks >= WINDOW_WEEKS && score.trades >= MIN_CLOSES,
    reasons,
    winRateIsDiagnostic: true,
  };
}
