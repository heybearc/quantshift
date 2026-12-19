import { NextRequest, NextResponse } from 'next/server';
import { getCurrentUser } from '@/lib/auth';
import { prisma } from '@/lib/prisma';
import { afterCostPnl, scorePnls } from '@/lib/honest-evaluation';

function accountDrawdown(pnls: number[], startingCapital: number): number {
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

export async function GET(request: NextRequest) {
  try {
    const user = await getCurrentUser();
    if (!user) {
      return NextResponse.json({ error: 'Unauthorized' }, { status: 401 });
    }

    const { searchParams } = new URL(request.url);
    const days = parseInt(searchParams.get('days') || '30');

    const startDate = new Date();
    startDate.setDate(startDate.getDate() - days);

    const botName = searchParams.get('botName');
    const where: any = { date: { gte: startDate } };
    if (botName) where.botName = botName;

    const metrics = await prisma.performanceMetrics.findMany({
      where,
      orderBy: { date: 'asc' },
    });

    const closed = await prisma.trade.findMany({
      where: {
        pnl: { not: null },
        exitedAt: { gte: startDate },
        ...(botName ? { botName } : { NOT: { botName: { startsWith: 'quantshift-ai-' } } }),
      },
      orderBy: { exitedAt: 'asc' },
      select: { botName: true, exitedAt: true, pnl: true, quantity: true, entryPrice: true, exitPrice: true },
    });
    const costed = closed.flatMap((trade) => {
      if (trade.pnl == null) return [];
      return [{
        ...trade,
        pnl: afterCostPnl({
          botName: trade.botName,
          pnl: trade.pnl,
          quantity: trade.quantity,
          entryPrice: trade.entryPrice,
          exitPrice: trade.exitPrice,
        }),
      }];
    });
    let running = 0;
    const curve = costed.flatMap((trade) => {
      if (trade.exitedAt == null) return [];
      running += trade.pnl;
      return [{ date: trade.exitedAt.toISOString(), value: Math.round(running * 100) / 100 }];
    });
    const scored = scorePnls(costed.map((trade) => trade.pnl));
    const wins = costed.filter((trade) => trade.pnl > 0);
    const losses = costed.filter((trade) => trade.pnl < 0);
    const statuses = await prisma.botStatus.findMany();
    const pnlByBot = new Map<string, number[]>();
    for (const trade of costed) {
      const list = pnlByBot.get(trade.botName) ?? [];
      list.push(trade.pnl);
      pnlByBot.set(trade.botName, list);
    }
    let maxDrawdown = 0;
    for (const [name, pnls] of pnlByBot) {
      const status = statuses.find((row) => row.botName === name);
      const closedPnl = pnls.reduce((sum, pnl) => sum + pnl, 0);
      const equity = status?.accountEquity ?? 0;
      const unrealized = status?.unrealizedPl ?? 0;
      const starting = equity - unrealized - closedPnl;
      maxDrawdown = Math.max(maxDrawdown, accountDrawdown(pnls, starting > 0 ? starting : equity));
    }
    const closedPnl = scored.totalPnl;

    return NextResponse.json({
      summary: {
        totalTrades: closed.length,
        winningTrades: wins.length,
        losingTrades: losses.length,
        winRate: scored.winRate,
        profitFactor: scored.profitFactor,
        sharpeRatio: null,
        maxDrawdown: closed.length ? maxDrawdown : null,
        totalPnl: closedPnl,
        totalPnlPct: null,
        source: 'closed' as const,
        avgWin: scored.avgWin,
        avgLoss: scored.avgLoss,
        expectancy: scored.expectancy,
        payoff: scored.payoff,
        afterCost: true,
      },
      curve,
      daily: metrics.map(m => ({
        date: m.date.toISOString().split('T')[0],
        totalTrades: m.totalTrades,
        winningTrades: m.winningTrades,
        losingTrades: m.losingTrades,
        winRate: m.winRate,
        profitFactor: m.profitFactor,
        sharpeRatio: m.sharpeRatio,
        maxDrawdown: m.maxDrawdown,
        totalPnl: m.totalPnl,
        totalPnlPct: m.totalPnlPct,
      })),
    });
  } catch (error) {
    console.error('Get performance error:', error);
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    );
  }
}
