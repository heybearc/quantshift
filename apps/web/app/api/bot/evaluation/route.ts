import { NextResponse } from 'next/server';
import { getCurrentUser } from '@/lib/auth';
import { prisma } from '@/lib/prisma';
import { scoreTrades, shouldStandDown } from '@/lib/honest-evaluation';
import {
  AI_BOOK_LABELS,
  AI_HOUSE_BOOKS,
  HOUSE_BOOKS,
  PAPER_WINDOW_FROM,
  PAPER_WINDOW_UNTIL,
  SCORED_STRATEGIES,
  STRATEGY_EDGES,
  paperWindowGate,
  weeksElapsed,
} from '@/lib/paper-window';

type ShadowRow = { bot_name: string; equity: number; cash: number };

const SHADOW_START: Record<string, number> = {
  'quantshift-equity': 0,
  'quantshift-crypto': 10000,
  'quantshift-kraken': 5000,
  'quantshift-kraken-sprint': 5000,
};

export async function GET() {
  try {
    const user = await getCurrentUser();
    if (!user) {
      return NextResponse.json({ error: 'Unauthorized' }, { status: 401 });
    }

    const closed = await prisma.trade.findMany({
      where: {
        pnl: { not: null },
        exitedAt: { gte: PAPER_WINDOW_FROM },
        botName: { in: [...HOUSE_BOOKS, 'quantshift-kraken-sprint', ...AI_HOUSE_BOOKS] },
      },
      orderBy: { exitedAt: 'asc' },
      select: {
        botName: true,
        strategy: true,
        pnl: true,
        quantity: true,
        entryPrice: true,
        exitPrice: true,
        exitedAt: true,
      },
    });

    const house = closed.filter(
      (trade) =>
        HOUSE_BOOKS.includes(trade.botName) &&
        SCORED_STRATEGIES.includes(trade.strategy) &&
        trade.pnl != null,
    );
    const houseScore = scoreTrades(
      house.map((trade) => ({
        botName: trade.botName,
        pnl: trade.pnl as number,
        quantity: trade.quantity,
        entryPrice: trade.entryPrice,
        exitPrice: trade.exitPrice,
      })),
    );
    const weeks = weeksElapsed();
    const gate = paperWindowGate(houseScore, weeks);

    const byStrategy: Record<string, ReturnType<typeof scoreTrades> & { edge: string; standDown: boolean }> = {};
    for (const strategy of [...SCORED_STRATEGIES, 'SprintBreakSetup']) {
      const rows = closed.filter((trade) => trade.strategy === strategy && trade.pnl != null);
      const score = scoreTrades(
        rows.map((trade) => ({
          botName: trade.botName,
          pnl: trade.pnl as number,
          quantity: trade.quantity,
          entryPrice: trade.entryPrice,
          exitPrice: trade.exitPrice,
        })),
      );
      byStrategy[strategy] = {
        ...score,
        edge: STRATEGY_EDGES[strategy] || '',
        standDown: shouldStandDown(score, 30),
      };
    }

    let shadows: Array<{
      botName: string;
      equity: number;
      start: number | null;
      result: number | null;
      beatsHouse: boolean | null;
    }> = [];
    try {
      const rows = await prisma.$queryRaw<ShadowRow[]>`
        SELECT bot_name, equity, cash FROM shadow_books
      `;
      const houseByBot = new Map<string, number>();
      for (const trade of house) {
        houseByBot.set(trade.botName, (houseByBot.get(trade.botName) || 0) + (trade.pnl || 0));
      }
      shadows = rows.map((row) => {
        const start = SHADOW_START[row.bot_name] || null;
        const result = start ? row.equity - start : null;
        const houseResult = houseByBot.get(row.bot_name) ?? 0;
        return {
          botName: row.bot_name,
          equity: row.equity,
          start,
          result,
          beatsHouse: result == null ? null : result > houseResult,
        };
      });
    } catch {
      shadows = [];
    }

    const aiTrades = closed.filter(
      (trade) => AI_HOUSE_BOOKS.includes(trade.botName) && trade.pnl != null,
    );
    const aiScore = scoreTrades(
      aiTrades.map((trade) => ({
        botName: trade.botName,
        pnl: trade.pnl as number,
        quantity: trade.quantity,
        entryPrice: trade.entryPrice,
        exitPrice: trade.exitPrice,
      })),
    );
    const aiEarnedPlace = aiScore.trades >= 10 && (aiScore.expectancy || 0) > (houseScore.expectancy || 0);

    return NextResponse.json({
      window: {
        from: PAPER_WINDOW_FROM.toISOString(),
        until: PAPER_WINDOW_UNTIL.toISOString(),
        weeksElapsed: Math.round(weeks * 100) / 100,
        scoredStrategies: SCORED_STRATEGIES,
      },
      house: houseScore,
      gate,
      byStrategy,
      shadows,
      aiHouse: {
        ...aiScore,
        books: AI_HOUSE_BOOKS,
        labels: AI_BOOK_LABELS,
      },
      ai: {
        role: 'paper-book',
        earnedPlace: aiEarnedPlace,
        note: aiEarnedPlace
          ? 'The AI house book beat the rule book after costs on this window. It still does not send broker orders.'
          : 'The AI house book trades its own paper beside the rule books. It does not spend house cash or send broker orders.',
      },
      costs: {
        equity: '1 bp',
        coinbase: '60 bp',
        kraken: '40 bp',
        note: 'Paper score subtracts estimated fill cost from each close. Cash is still uncharged.',
      },
    });
  } catch (error) {
    console.error('Evaluation error:', error);
    return NextResponse.json({ error: 'Failed to score the paper window' }, { status: 500 });
  }
}
