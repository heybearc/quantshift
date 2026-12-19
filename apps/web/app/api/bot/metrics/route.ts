import { NextResponse } from 'next/server';
import { getCurrentUser } from '@/lib/auth';
import { estimateFillCost, PAPER_COST_FROM } from '@/lib/fill-cost';
import { scoreTrades } from '@/lib/honest-evaluation';
import { AI_BOOK_LABELS, AI_BOOK_START, AI_HOUSE_BOOKS } from '@/lib/paper-window';
import { prisma } from '@/lib/prisma';

export async function GET() {
  try {
    const user = await getCurrentUser();
    if (!user) {
      return NextResponse.json({ error: 'Unauthorized' }, { status: 401 });
    }

    // Same rows the Performance page strategy table uses.
    const strategyRows = await prisma.strategyPerformance.findMany();
    const botStatuses = await prisma.botStatus.findMany();
    const equityByBot = new Map(botStatuses.map((bot) => [bot.botName, bot.portfolioValue || 0]));

    const summarize = (rows: typeof strategyRows) => {
      const totalTrades = rows.reduce((sum, row) => sum + row.totalTrades, 0);
      const totalWins = rows.reduce((sum, row) => sum + row.winningTrades, 0);
      const totalLosses = rows.reduce((sum, row) => sum + row.losingTrades, 0);
      const winRate = totalTrades > 0 ? (totalWins / totalTrades) * 100 : 0;
      const worstDrawdown = rows.reduce<(typeof rows)[number] | null>((worst, row) => {
        if (row.maxDrawdown == null) return worst;
        if (!worst || (worst.maxDrawdown ?? 0) < row.maxDrawdown) return row;
        return worst;
      }, null);
      const maxDrawdown = worstDrawdown?.maxDrawdown ?? null;
      const names = [...new Set(rows.map((row) => row.strategyName))];
      const stamps = rows
        .flatMap((row) => [row.createdAt, row.lastTradeAt, row.updatedAt])
        .filter((value): value is Date => value instanceof Date);
      const avgTradesPerDay = stamps.length > 0
        ? totalTrades / Math.max(1, Math.ceil((Math.max(...stamps.map((d) => d.getTime())) - Math.min(...stamps.map((d) => d.getTime()))) / 86400000))
        : 0;
      const lastTrade = rows
        .map((row) => row.lastTradeAt)
        .filter((value): value is Date => value instanceof Date)
        .sort((a, b) => b.getTime() - a.getTime())[0];
      const drawdownAmount = worstDrawdown?.maxDrawdown == null
        ? null
        : (equityByBot.get(worstDrawdown.botName) || 0) * (worstDrawdown.maxDrawdown / 100);

      return {
        winRate: Math.round(winRate * 100) / 100,
        totalWins,
        totalLosses,
        totalTrades,
        maxDrawdown: maxDrawdown == null ? null : Math.round(maxDrawdown * 100) / 100,
        maxDrawdownAmount: drawdownAmount == null ? null : Math.round(drawdownAmount * 100) / 100,
        avgTradesPerDay: Math.round(avgTradesPerDay * 100) / 100,
        lastTradeTime: lastTrade ? lastTrade.toISOString() : null,
        currentStrategy: names.length > 0 ? names.join(', ') : 'No recorded strategy',
        strategySuccessRate: Math.round(winRate * 100) / 100,
      };
    };

    const grouped = new Map<string, typeof strategyRows>();
    for (const row of strategyRows) {
      const list = grouped.get(row.botName) || [];
      list.push(row);
      grouped.set(row.botName, list);
    }
    const byBot: Record<string, ReturnType<typeof summarize> & { expectancy?: number | null; profitFactor?: number | null }> = {};
    for (const [botName, rows] of grouped) {
      byBot[botName] = summarize(rows);
    }
    const overall = summarize(strategyRows);
    const closedForScore = await prisma.trade.findMany({
      where: { pnl: { not: null }, exitedAt: { not: null } },
      select: { botName: true, pnl: true, quantity: true, entryPrice: true, exitPrice: true },
    });
    const scoreFor = (botName?: string) => {
      const rows = closedForScore.filter((trade) => trade.pnl != null && (!botName || trade.botName === botName));
      return scoreTrades(rows.map((trade) => ({
        botName: trade.botName,
        pnl: trade.pnl as number,
        quantity: trade.quantity,
        entryPrice: trade.entryPrice,
        exitPrice: trade.exitPrice,
      })));
    };
    const overallScore = scoreTrades(
      closedForScore
        .filter((trade) => trade.pnl != null && !trade.botName.startsWith('quantshift-ai-'))
        .map((trade) => ({
          botName: trade.botName,
          pnl: trade.pnl as number,
          quantity: trade.quantity,
          entryPrice: trade.entryPrice,
          exitPrice: trade.exitPrice,
        })),
    );
    for (const botName of Object.keys(byBot)) {
      const scored = scoreFor(botName);
      byBot[botName] = {
        ...byBot[botName],
        expectancy: scored.expectancy,
        profitFactor: scored.profitFactor,
      };
    }

    const openPositions = await prisma.position.groupBy({
      by: ['botName'],
      _sum: { unrealizedPl: true },
    });
    const openUnrealizedByBot: Record<string, number> = {};
    let openUnrealizedPl = 0;
    const houseBookNames = ['quantshift-equity', 'quantshift-crypto', 'quantshift-kraken', 'quantshift-kraken-sprint'];
    for (const row of openPositions) {
      const value = row._sum.unrealizedPl || 0;
      openUnrealizedByBot[row.botName] = value;
      if (houseBookNames.includes(row.botName)) openUnrealizedPl += value;
    }

    const closedByBot: Record<string, number> = {};
    for (const row of strategyRows) {
      closedByBot[row.botName] = (closedByBot[row.botName] || 0) + row.totalPnl;
    }
    const accountByBot = new Map(
      botStatuses.map((bot) => [bot.botName, bot.portfolioValue || bot.accountEquity || 0])
    );
    const paperStart: Record<string, number> = {
      'quantshift-crypto': 10000,
      'quantshift-kraken': 5000,
      'quantshift-kraken-sprint': 5000,
      ...AI_BOOK_START,
    };
    const bookNames = houseBookNames;
    const aiBookNames = [...AI_HOUSE_BOOKS, 'quantshift-ai-kraken-sprint'];
    const cents = (value: number) => Math.round(value * 100) / 100;
    const fills = await prisma.trade.findMany({
      where: {
        botName: { in: [...bookNames, ...aiBookNames] },
        enteredAt: { gte: PAPER_COST_FROM },
        strategy: { notIn: ['unknown', 'Unknown'] },
      },
      select: { botName: true, quantity: true, entryPrice: true },
    });
    const notionalByBot: Record<string, number> = {};
    for (const fill of fills) {
      notionalByBot[fill.botName] = (notionalByBot[fill.botName] || 0) + Math.abs(fill.quantity * fill.entryPrice);
    }
    const aiClosedRows = await prisma.trade.groupBy({
      by: ['botName'],
      where: { botName: { in: aiBookNames }, pnl: { not: null } },
      _sum: { pnl: true },
    });
    const aiClosedByBot: Record<string, number> = {};
    for (const row of aiClosedRows) {
      aiClosedByBot[row.botName] = row._sum.pnl || 0;
    }
    const booksByBot: Record<string, {
      account: number;
      start: number | null;
      fromStart: number | null;
      closedPnl: number;
      openPnl: number;
      result: number;
      estimatedCost: number;
      afterCost: number;
    }> = {};
    for (const botName of bookNames) {
      const closedPnl = cents(closedByBot[botName] || 0);
      const openPnl = cents(openUnrealizedByBot[botName] || 0);
      const account = cents(accountByBot.get(botName) || 0);
      const start = paperStart[botName] ?? null;
      const result = cents(closedPnl + openPnl);
      const estimatedCost = estimateFillCost(botName, notionalByBot[botName] || 0);
      booksByBot[botName] = {
        account,
        start,
        fromStart: start == null ? null : cents(account - start),
        closedPnl,
        openPnl,
        result,
        estimatedCost,
        afterCost: cents(result - estimatedCost),
      };
    }
    for (const botName of aiBookNames) {
      const closedPnl = cents(aiClosedByBot[botName] || 0);
      const openPnl = cents(openUnrealizedByBot[botName] || 0);
      const account = cents(accountByBot.get(botName) || 0);
      const start = paperStart[botName] ?? null;
      const result = cents(closedPnl + openPnl);
      const estimatedCost = estimateFillCost(botName, notionalByBot[botName] || 0);
      booksByBot[botName] = {
        account,
        start,
        fromStart: start == null ? null : cents(account - start),
        closedPnl,
        openPnl,
        result,
        estimatedCost,
        afterCost: cents(result - estimatedCost),
      };
    }
    const closedPnl = cents(bookNames.reduce((sum, name) => sum + booksByBot[name].closedPnl, 0));
    const openPnl = cents(bookNames.reduce((sum, name) => sum + booksByBot[name].openPnl, 0));
    const estimatedCost = cents(bookNames.reduce((sum, name) => sum + booksByBot[name].estimatedCost, 0));
    const aiClosed = cents(aiBookNames.reduce((sum, name) => sum + booksByBot[name].closedPnl, 0));
    const aiOpen = cents(aiBookNames.reduce((sum, name) => sum + booksByBot[name].openPnl, 0));
    const aiCost = cents(aiBookNames.reduce((sum, name) => sum + booksByBot[name].estimatedCost, 0));
    const aiByBot: typeof booksByBot = {};
    for (const name of aiBookNames) aiByBot[name] = booksByBot[name];

    return NextResponse.json({
      ...overall,
      expectancy: overallScore.expectancy,
      profitFactor: overallScore.profitFactor,
      openUnrealizedPl: cents(openUnrealizedPl),
      openUnrealizedByBot,
      byBot,
      books: {
        closedPnl,
        openPnl,
        result: cents(closedPnl + openPnl),
        estimatedCost,
        afterCost: cents(closedPnl + openPnl - estimatedCost),
        byBot: Object.fromEntries(bookNames.map((name) => [name, booksByBot[name]])),
      },
      aiBooks: {
        closedPnl: aiClosed,
        openPnl: aiOpen,
        result: cents(aiClosed + aiOpen),
        estimatedCost: aiCost,
        afterCost: cents(aiClosed + aiOpen - aiCost),
        byBot: aiByBot,
        labels: AI_BOOK_LABELS,
      },
    });
  } catch (error) {
    console.error('Error fetching bot metrics:', error);
    return NextResponse.json(
      { error: 'Failed to fetch bot metrics' },
      { status: 500 }
    );
  }
}
