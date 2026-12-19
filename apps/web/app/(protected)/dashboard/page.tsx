"use client";

import { useEffect, useState } from "react";
import { Navigation } from "@/components/navigation";
import { ReleaseBanner } from "@/components/release-banner";
import { useAuth } from "@/lib/auth-context";
import { useLiveRefresh } from "@/lib/use-live-refresh";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { TrendingUp, TrendingDown, DollarSign, Activity, AlertCircle, Zap, BarChart2, Bitcoin } from "lucide-react";
import { ExpectancyCard } from "@/components/dashboard/ExpectancyCard";
import { PerformanceBooks, PerformanceBook } from "@/components/dashboard/PerformanceBooks";
import { QuietHour } from "@/components/dashboard/QuietHour";
import { Sparkline } from "@/components/dashboard/Sparkline";
import { MaxDrawdownCard } from "@/components/dashboard/MaxDrawdownCard";
import { StrategyCard } from "@/components/dashboard/StrategyCard";
import { RegimeIndicator } from "@/components/dashboard/RegimeIndicator";
import { UsersStatsCard } from "@/components/dashboard/admin/UsersStatsCard";
import { SessionsStatsCard } from "@/components/dashboard/admin/SessionsStatsCard";
import { AuditStatsCard } from "@/components/dashboard/admin/AuditStatsCard";
import { SystemHealthCard } from "@/components/dashboard/admin/SystemHealthCard";
import { EmergencyStopButton } from "@/components/emergency-stop-button";
import EmergencyStopControl from "@/components/admin/EmergencyStopControl";
import { SentimentOverview } from "@/components/dashboard/SentimentOverview";

type BotTab = 'all' | 'quantshift-equity' | 'quantshift-crypto' | 'quantshift-kraken' | 'quantshift-kraken-sprint';

interface BotStatus {
  botName: string;
  status: string;
  lastHeartbeat: string | null;
  accountEquity: number;
  accountCash: number;
  buyingPower: number;
  portfolioValue: number;
  unrealizedPl: number;
  realizedPl: number;
  positionsCount: number;
  tradesCount: number;
  errorMessage?: string | null;
}

interface BotMetrics {
  winRate: number;
  totalWins: number;
  totalLosses: number;
  totalTrades: number;
  expectancy?: number | null;
  profitFactor?: number | null;
  maxDrawdown: number | null;
  maxDrawdownAmount: number | null;
  avgTradesPerDay: number;
  lastTradeTime: string | null;
  currentStrategy: string;
  strategySuccessRate: number;
  openUnrealizedPl?: number;
  openUnrealizedByBot?: Record<string, number>;
  books?: {
    closedPnl: number;
    openPnl: number;
    result: number;
    estimatedCost: number;
    afterCost: number;
    byBot: Record<string, PerformanceBook>;
  };
  aiBooks?: {
    closedPnl: number;
    openPnl: number;
    result: number;
    estimatedCost: number;
    afterCost: number;
    byBot: Record<string, PerformanceBook>;
    labels: Record<string, string>;
  };
  byBot?: Record<string, Omit<BotMetrics, 'byBot' | 'openUnrealizedPl' | 'openUnrealizedByBot' | 'books' | 'lastTradeTime'> & { lastTradeTime?: string | null }>;
}

interface AdminStats {
  users: { total: number; active: number; pending: number; inactive: number };
  sessions: { current: number; peakToday: number; avgDuration: number };
  auditLogs: { last24h: number; critical: number; warnings: number };
  systemHealth: { status: 'healthy' | 'degraded' | 'down'; uptime: number };
}

export default function DashboardPage() {
  const { user, loading, logout } = useAuth();
  const router = useRouter();
  const [allBotStatus, setAllBotStatus] = useState<BotStatus[]>([]);
  const [botMetrics, setBotMetrics] = useState<BotMetrics | null>(null);
  const [adminStats, setAdminStats] = useState<AdminStats | null>(null);
  const [dataLoading, setDataLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<BotTab>('all');

  useEffect(() => {
    if (!loading && !user) router.push("/login");
  }, [user, loading, router]);

  useEffect(() => {
    if (user) {
      fetchAllBotStatus();
      fetchBotMetrics();
      if (user.role?.toUpperCase() === 'ADMIN' || user.role?.toUpperCase() === 'SUPER_ADMIN') {
        fetchAdminStats();
      }
    }
  }, [user]);

  useLiveRefresh(() => {
    fetchAllBotStatus();
    fetchBotMetrics();
    const role = user?.role?.toUpperCase();
    if (role === "ADMIN" || role === "SUPER_ADMIN") fetchAdminStats();
  }, Boolean(user));

  const sessionExpired = async (res: Response) => {
    if (res.status !== 401) return false;
    await logout();
    return true;
  };

  const fetchAllBotStatus = async () => {
    try {
      const res = await fetch("/api/bot/status/all");
      if (await sessionExpired(res)) return;
      if (res.ok) { setAllBotStatus((await res.json()).bots || []); setError(null); }
      else setError("Failed to fetch bot status");
    } catch { setError("Error connecting to bots"); }
    finally { setDataLoading(false); }
  };

  const fetchBotMetrics = async () => {
    try {
      const res = await fetch("/api/bot/metrics");
      if (await sessionExpired(res)) return;
      if (res.ok) setBotMetrics(await res.json());
    } catch { /* silent */ }
  };

  const fetchAdminStats = async () => {
    try {
      const res = await fetch("/api/admin/stats");
      if (await sessionExpired(res)) return;
      if (res.ok) setAdminStats(await res.json());
    } catch { /* silent */ }
  };

  const fmt = (v: number) => new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", minimumFractionDigits: 2 }).format(v);
  const botUnrealized = (bot: BotStatus | undefined) => {
    if (!bot) return 0;
    return bot.unrealizedPl !== 0 ? bot.unrealizedPl : (botMetrics?.openUnrealizedByBot?.[bot.botName] || 0);
  };
  const fmtHb = (ts: string | null) => ts
    ? new Date(ts).toLocaleString('en-US', { timeZone: 'America/New_York', hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: true })
    : 'No heartbeat';

  if (loading) return (
    <div className="min-h-screen flex items-center justify-center bg-slate-900">
      <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-cyan-500" />
    </div>
  );
  if (!user) return null;

  const equityBot = allBotStatus.find(b => b.botName === 'quantshift-equity');
  const cryptoBot = allBotStatus.find(b => b.botName === 'quantshift-crypto');
  const krakenBot = allBotStatus.find(b => b.botName === 'quantshift-kraken');
  const sprintBot = allBotStatus.find(b => b.botName === 'quantshift-kraken-sprint');
  const totalEquity = (equityBot?.accountEquity || 0) + (cryptoBot?.portfolioValue || 0) + (krakenBot?.portfolioValue || 0) + (sprintBot?.portfolioValue || 0);
  const statusUnrealized = (equityBot?.unrealizedPl || 0) + (cryptoBot?.unrealizedPl || 0) + (krakenBot?.unrealizedPl || 0) + (sprintBot?.unrealizedPl || 0);
  const openUnrealized = botMetrics?.openUnrealizedPl || 0;
  const totalPl = botMetrics?.books?.result ?? ((equityBot?.realizedPl || 0) + (statusUnrealized !== 0 ? statusUnrealized : openUnrealized));
  const totalPositions = (equityBot?.positionsCount || 0) + (cryptoBot?.positionsCount || 0) + (krakenBot?.positionsCount || 0) + (sprintBot?.positionsCount || 0);
  const totalTrades = (equityBot?.tradesCount || 0) + (cryptoBot?.tradesCount || 0) + (krakenBot?.tradesCount || 0) + (sprintBot?.tradesCount || 0);
  const isAdmin = user?.role?.toUpperCase() === 'ADMIN' || user?.role?.toUpperCase() === 'SUPER_ADMIN';

  const StatusDot = ({ status }: { status: string }) => {
    const running = status === 'RUNNING' || status === 'PRIMARY' || status === 'STANDBY';
    const stale = status === 'STALE';
    return (
      <div className="flex items-center gap-1.5">
        <span className={`w-2 h-2 rounded-full inline-block ${running ? 'bg-green-400 animate-pulse' : stale ? 'bg-yellow-400' : 'bg-red-400'}`} />
        <span className={`text-xs font-semibold ${running ? 'text-green-400' : stale ? 'text-yellow-400' : 'text-red-400'}`}>{status}</span>
      </div>
    );
  };

  const borderFor = (s: string) => (s === 'RUNNING' || s === 'PRIMARY' || s === 'STANDBY') ? 'border-green-700/40' : s === 'STALE' ? 'border-yellow-700/40' : 'border-slate-700';

  const BotDetail = ({ bot, botType }: { bot: BotStatus | undefined; botType: 'equity' | 'crypto' | 'kraken' | 'sprint' }) => {
    if (!bot) return <div className="text-center text-slate-500 py-16">No data available yet — bot may not have heartbeated.</div>;
    
    const botConfig = {
      equity: { name: 'Equity Bot', desc: 'Alpaca Paper · Washout + volatility break · Long only · One decision per finished day', maxPos: 10 },
      crypto: { name: 'Crypto Bot', desc: 'Coinbase Dry-Run · BollingerBounce + RSIMeanReversion · Multi-Strategy', maxPos: 8 },
      kraken: { name: 'Kraken Bot', desc: 'Kraken Simulation · RSI + Bollinger · Margin Trading (2x Leverage)', maxPos: 6 },
      sprint: { name: 'Kraken Sprint', desc: 'Separate $5,000 paper book · 15-minute break · 1% minimum target · No leverage', maxPos: 6 }
    }[botType];
    const unrealized = bot.unrealizedPl !== 0
      ? bot.unrealizedPl
      : (botMetrics?.openUnrealizedByBot?.[bot.botName] || 0);
    
    return (
      <div className="space-y-4">
        <div className={`rounded-xl p-4 border flex items-center justify-between bg-slate-800/30 ${borderFor(bot.status)}`}>
          <div>
            <p className="text-white font-semibold">{botConfig.name}</p>
            <p className="text-slate-400 text-xs mt-0.5">{botConfig.desc}</p>
          </div>
          <div className="text-right">
            <StatusDot status={bot.status} />
            <p className="text-slate-500 text-xs mt-1">Heartbeat: {fmtHb(bot.lastHeartbeat)}</p>
          </div>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="bg-slate-800/50 rounded-xl p-4 border border-slate-700">
            <p className="text-slate-400 text-xs mb-1">Portfolio Value</p>
            <p className="text-white text-xl font-bold">{fmt(bot.portfolioValue)}</p>
            <p className="text-slate-500 text-xs mt-1">{botType === 'equity' ? `Cash: ${fmt(bot.accountCash)}` : botType === 'kraken' || botType === 'sprint' ? 'Simulated' : 'Paper balance'}</p>
          </div>
          <div className="bg-slate-800/50 rounded-xl p-4 border border-slate-700">
            <p className="text-slate-400 text-xs mb-1">Unrealized P&L</p>
            <p className={`text-xl font-bold ${unrealized >= 0 ? 'text-green-400' : 'text-red-400'}`}>{fmt(unrealized)}</p>
            {botType === 'equity' && <p className="text-slate-500 text-xs mt-1">Realized: {fmt(bot.realizedPl)}</p>}
          </div>
          <div className="bg-slate-800/50 rounded-xl p-4 border border-slate-700">
            <p className="text-slate-400 text-xs mb-1">Open Positions</p>
            <p className="text-white text-xl font-bold">{bot.positionsCount}</p>
            <p className="text-slate-500 text-xs mt-1">Max {botConfig.maxPos} allowed</p>
          </div>
          <div className="bg-slate-800/50 rounded-xl p-4 border border-slate-700">
            <p className="text-slate-400 text-xs mb-1">Total Trades</p>
            <p className="text-white text-xl font-bold">{bot.tradesCount}</p>
            <p className="text-slate-500 text-xs mt-1">Rows on Trades</p>
          </div>
        </div>

        {botType === 'equity' && (
          <div className="bg-slate-800/50 rounded-xl p-4 border border-slate-700 flex items-center justify-between">
            <div>
              <p className="text-slate-400 text-xs">Buying Power</p>
              <p className="text-white text-lg font-bold">{fmt(bot.buyingPower)}</p>
            </div>
            <Activity className="h-5 w-5 text-blue-400" />
          </div>
        )}

        {botMetrics && (() => {
          const metrics = botMetrics.byBot?.[bot.botName] ?? {
            winRate: 0,
            totalWins: 0,
            totalLosses: 0,
            totalTrades: 0,
            expectancy: null,
            profitFactor: null,
            maxDrawdown: null,
            maxDrawdownAmount: null,
            avgTradesPerDay: 0,
            currentStrategy: 'No recorded strategy',
            strategySuccessRate: 0,
          };
          return (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <ExpectancyCard expectancy={metrics.expectancy ?? null} profitFactor={metrics.profitFactor ?? null} totalTrades={metrics.totalTrades} formatCurrency={fmt} />
            <MaxDrawdownCard maxDrawdown={metrics.maxDrawdown} maxDrawdownAmount={metrics.maxDrawdownAmount} formatCurrency={fmt} />
            <StrategyCard currentStrategy={metrics.currentStrategy} strategySuccessRate={metrics.strategySuccessRate} avgTradesPerDay={metrics.avgTradesPerDay} />
          </div>
          );
        })()}

        {bot.errorMessage && (
          <div className="bg-red-900/20 border border-red-700/50 rounded-xl p-4 flex items-start gap-3">
            <AlertCircle className="h-4 w-4 text-red-400 mt-0.5 shrink-0" />
            <p className="text-red-400 text-sm">{bot.errorMessage}</p>
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="flex h-screen bg-slate-900">
      <Navigation />
      <main className="flex-1 lg:ml-64 overflow-y-auto">
        {user && <ReleaseBanner userId={user.id} />}
        <div className="p-8">
          <div className="space-y-6">

            <div>
              <h1 className="text-3xl font-bold text-white">Dashboard</h1>
              <p className="text-slate-400 mt-1">Live performance across all trading bots</p>
            </div>

            {error && (
              <div className="bg-red-900/20 border border-red-700 rounded-xl p-4 flex items-center gap-3">
                <AlertCircle className="h-5 w-5 text-red-400" />
                <p className="text-red-400">{error}</p>
              </div>
            )}

            {dataLoading ? (
              <div className="flex items-center justify-center h-64">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-cyan-500" />
              </div>
            ) : (
              <>
                {/* COMBINED PORTFOLIO HEADER — always visible */}
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  <div className="bg-gradient-to-br from-cyan-900/50 to-blue-900/50 rounded-xl p-5 border border-cyan-700/50">
                    <p className="text-cyan-300 text-xs font-medium mb-1">Total Portfolio</p>
                    <p className="text-white text-2xl font-bold">{fmt(totalEquity)}</p>
                    <p className="text-cyan-400 text-xs mt-1">All bots combined</p>
                  </div>
                  <div className="bg-gradient-to-br from-purple-900/50 to-pink-900/50 rounded-xl p-5 border border-purple-700/50">
                    <p className="text-purple-300 text-xs font-medium mb-1">Total P&L</p>
                    <p className={`text-2xl font-bold ${totalPl >= 0 ? 'text-green-400' : 'text-red-400'}`}>{fmt(totalPl)}</p>
                    <p className="text-purple-400 text-xs mt-1">Closed trades + open book</p>
                  </div>
                  <div className="bg-slate-800/50 rounded-xl p-5 border border-slate-700">
                    <p className="text-slate-400 text-xs font-medium mb-1">Open Positions</p>
                    <p className="text-white text-2xl font-bold">{totalPositions}</p>
                    <p className="text-slate-500 text-xs mt-1">Across all bots</p>
                  </div>
                  <div className="bg-slate-800/50 rounded-xl p-5 border border-slate-700">
                    <p className="text-slate-400 text-xs font-medium mb-1">Total Trades</p>
                    <p className="text-white text-2xl font-bold">{totalTrades}</p>
                    <p className="text-slate-500 text-xs mt-1">Rows on the Trades page</p>
                  </div>
                </div>

                {botMetrics?.books && <PerformanceBooks books={botMetrics.books} formatCurrency={fmt} />}
                {botMetrics?.aiBooks && (
                  <PerformanceBooks
                    books={botMetrics.aiBooks}
                    formatCurrency={fmt}
                    title="AI house"
                    note="The model trades its own paper beside the rule books. It does not spend house cash."
                    labels={botMetrics.aiBooks.labels}
                  />
                )}
                <ResultSparkline />
                <QuietHour />

                {/* REGIME INDICATOR — Phase 5 */}
                <RegimeIndicator botName={activeTab === 'all' ? 'quantshift-equity' : activeTab} />

                {/* BOT TAB SWITCHER */}
                <div>
                  <div className="flex items-center gap-1 bg-slate-800/50 rounded-xl p-1 border border-slate-700 w-fit mb-4">
                    {([
                      { id: 'all' as BotTab, label: 'All Bots', icon: null, bot: undefined },
                      { id: 'quantshift-equity' as BotTab, label: 'Equity Bot', icon: <BarChart2 className="h-3.5 w-3.5" />, bot: equityBot },
                      { id: 'quantshift-crypto' as BotTab, label: 'Crypto Bot', icon: <Bitcoin className="h-3.5 w-3.5" />, bot: cryptoBot },
                      { id: 'quantshift-kraken' as BotTab, label: 'Kraken Bot', icon: <Zap className="h-3.5 w-3.5" />, bot: krakenBot },
                      { id: 'quantshift-kraken-sprint' as BotTab, label: 'Kraken Sprint', icon: <Activity className="h-3.5 w-3.5" />, bot: sprintBot },
                    ]).map(({ id, label, icon, bot }) => (
                      <button
                        key={id}
                        onClick={() => setActiveTab(id)}
                        className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                          activeTab === id ? 'bg-cyan-600 text-white shadow' : 'text-slate-400 hover:text-white hover:bg-slate-700'
                        }`}
                      >
                        {icon}
                        {label}
                        {bot && (
                          <span className={`w-1.5 h-1.5 rounded-full inline-block ${
                            bot.status === 'RUNNING' ? 'bg-green-400' : bot.status === 'STALE' ? 'bg-yellow-400' : 'bg-red-400'
                          }`} />
                        )}
                      </button>
                    ))}
                  </div>

                  {/* ALL BOTS — side-by-side summary */}
                  {activeTab === 'all' && (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      {([
                        { bot: equityBot, botType: 'equity' as const, tab: 'quantshift-equity' as BotTab, label: 'Equity Bot', sub: 'Alpaca Paper · Washout + volatility break · Long only', iconBg: 'bg-blue-900/50 border-blue-700/50', icon: <BarChart2 className="h-5 w-5 text-blue-400" /> },
                        { bot: cryptoBot, botType: 'crypto' as const, tab: 'quantshift-crypto' as BotTab, label: 'Crypto Bot', sub: 'Coinbase Dry-Run · BollingerBounce + RSIMeanReversion · Multi-Strategy', iconBg: 'bg-orange-900/50 border-orange-700/50', icon: <Bitcoin className="h-5 w-5 text-orange-400" /> },
                        { bot: krakenBot, botType: 'kraken' as const, tab: 'quantshift-kraken' as BotTab, label: 'Kraken Bot', sub: 'Kraken Simulation · RSI + Bollinger · Margin Trading (2x)', iconBg: 'bg-purple-900/50 border-purple-700/50', icon: <Zap className="h-5 w-5 text-purple-400" /> },
                        { bot: sprintBot, botType: 'sprint' as const, tab: 'quantshift-kraken-sprint' as BotTab, label: 'Kraken Sprint', sub: 'Separate $5,000 paper · 15-minute break · 1% minimum target', iconBg: 'bg-cyan-900/50 border-cyan-700/50', icon: <Activity className="h-5 w-5 text-cyan-400" /> },
                      ]).map(({ bot, botType, tab, label, sub, iconBg, icon }) => (
                        <div key={tab} className={`bg-slate-800/50 rounded-xl p-5 border ${borderFor(bot?.status || 'UNKNOWN')}`}>
                          <div className="flex items-center justify-between mb-4">
                            <div className="flex items-center gap-3">
                              <div className={`w-9 h-9 rounded-lg border flex items-center justify-center ${iconBg}`}>{icon}</div>
                              <div>
                                <p className="text-white font-semibold text-sm">{label}</p>
                                <p className="text-slate-500 text-xs">{sub}</p>
                              </div>
                            </div>
                            <StatusDot status={bot?.status || 'UNKNOWN'} />
                          </div>
                          <div className="grid grid-cols-3 gap-3 mb-4">
                            <div>
                              <p className="text-slate-400 text-xs">Portfolio</p>
                              <p className="text-white font-semibold text-sm">{fmt(bot?.portfolioValue || 0)}</p>
                            </div>
                            <div>
                              <p className="text-slate-400 text-xs">Result</p>
                              <p className={`font-semibold text-sm ${(botMetrics?.books?.byBot?.[tab]?.result ?? botUnrealized(bot)) >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                                {fmt(botMetrics?.books?.byBot?.[tab]?.result ?? botUnrealized(bot))}
                              </p>
                            </div>
                            <div>
                              <p className="text-slate-400 text-xs">Positions</p>
                              <p className="text-white font-semibold text-sm">{bot?.positionsCount || 0}</p>
                            </div>
                          </div>
                          <div className="flex items-center justify-between border-t border-slate-700 pt-3">
                            <p className="text-slate-600 text-xs">Heartbeat: {fmtHb(bot?.lastHeartbeat || null)}</p>
                            <button onClick={() => setActiveTab(tab)} className="text-xs text-cyan-400 hover:text-cyan-300 transition-colors">
                              View details →
                            </button>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}

                  {activeTab === 'quantshift-equity' && <BotDetail bot={equityBot} botType="equity" />}
                  {activeTab === 'quantshift-crypto' && <BotDetail bot={cryptoBot} botType="crypto" />}
                  {activeTab === 'quantshift-kraken' && <BotDetail bot={krakenBot} botType="kraken" />}
                  {activeTab === 'quantshift-kraken-sprint' && <BotDetail bot={sprintBot} botType="sprint" />}
                </div>

                {/* MARKET SENTIMENT — AI-powered sentiment analysis */}
                <SentimentOverview />

                {/* EMERGENCY STOP CONTROLS — admin only */}
                {isAdmin && <EmergencyStopControl />}

                {/* ADMIN SYSTEM OVERVIEW — bottom, admin only */}
                {isAdmin && adminStats && (
                  <div>
                    <h2 className="text-lg font-semibold text-white mb-4">System Overview</h2>
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                      <UsersStatsCard total={adminStats.users.total} active={adminStats.users.active} pending={adminStats.users.pending} inactive={adminStats.users.inactive} />
                      <SessionsStatsCard current={adminStats.sessions.current} peakToday={adminStats.sessions.peakToday} avgDuration={adminStats.sessions.avgDuration} />
                      <AuditStatsCard last24h={adminStats.auditLogs.last24h} critical={adminStats.auditLogs.critical} warnings={adminStats.auditLogs.warnings} />
                      <SystemHealthCard status={adminStats.systemHealth.status} uptime={adminStats.systemHealth.uptime} />
                    </div>
                  </div>
                )}

                {/* QUICK ACTIONS */}
                <div className="flex flex-wrap gap-3">
                  <Link href="/trades" className="px-4 py-2 text-sm font-medium text-white bg-slate-700 hover:bg-slate-600 rounded-lg transition-colors">View Trades</Link>
                  <Link href="/performance" className="px-4 py-2 text-sm font-medium text-white bg-slate-700 hover:bg-slate-600 rounded-lg transition-colors">Performance</Link>
                  <Link href="/evaluation" className="px-4 py-2 text-sm font-medium text-white bg-slate-700 hover:bg-slate-600 rounded-lg transition-colors">Evaluation</Link>
                  <Link href="/settings/notifications" className="px-4 py-2 text-sm font-medium text-white bg-slate-700 hover:bg-slate-600 rounded-lg transition-colors">Email Settings</Link>
                  {isAdmin && <Link href="/users" className="px-4 py-2 text-sm font-medium text-white bg-slate-700 hover:bg-slate-600 rounded-lg transition-colors">User Management</Link>}
                </div>
              </>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}

function ResultSparkline() {
  const [values, setValues] = useState<number[]>([]);

  useEffect(() => {
    let cancelled = false;
    fetch("/api/bot/performance?days=90")
      .then((response) => (response.ok ? response.json() : null))
      .then((data) => {
        if (!cancelled && Array.isArray(data?.curve)) {
          setValues(data.curve.map((point: { value: number }) => point.value));
        }
      })
      .catch(() => undefined);
    return () => {
      cancelled = true;
    };
  }, []);

  if (values.length < 2) return null;

  return (
    <div className="bg-slate-800/50 rounded-xl border border-slate-700 p-5">
      <div className="flex items-center justify-between gap-4">
        <div>
          <p className="text-white font-semibold">Result over time</p>
          <p className="text-slate-400 text-xs mt-1">Closed trades for the last 90 days. Estimated fill cost stays beside the result.</p>
        </div>
        <div className="w-40">
          <Sparkline values={values} width={160} height={40} />
        </div>
      </div>
    </div>
  );
}
