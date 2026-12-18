"use client";

import { useEffect, useState } from "react";
import { Navigation } from "@/components/navigation";
import { ReleaseBanner } from "@/components/release-banner";
import { useAuth } from "@/lib/auth-context";
import { useLiveRefresh } from "@/lib/use-live-refresh";
import { useRouter } from "next/navigation";
import Link from "next/link";

type Score = {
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

type Evaluation = {
  window: { from: string; until: string; weeksElapsed: number; scoredStrategies: string[] };
  house: Score;
  gate: { passed: boolean; ready: boolean; reasons: string[]; winRateIsDiagnostic: boolean };
  byStrategy: Record<string, Score & { edge: string; standDown: boolean }>;
  shadows: Array<{ botName: string; equity: number; start: number | null; result: number | null; beatsHouse: boolean | null }>;
  ai: { role: string; earnedPlace: boolean; note: string };
  costs: { equity: string; coinbase: string; kraken: string; note: string };
};

const fmt = (v: number) => new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(v);

export default function EvaluationPage() {
  const { user, loading: authLoading } = useAuth();
  const router = useRouter();
  const [data, setData] = useState<Evaluation | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!authLoading && !user) router.push("/login");
  }, [user, authLoading, router]);

  const load = async (silent = false) => {
    try {
      if (!silent) setLoading(true);
      const response = await fetch("/api/bot/evaluation");
      if (response.ok) setData(await response.json());
    } finally {
      if (!silent) setLoading(false);
    }
  };

  useEffect(() => {
    if (user) load();
  }, [user]);

  useLiveRefresh(() => load(true), Boolean(user));

  if (authLoading || !user) return null;

  return (
    <div className="flex h-screen bg-slate-900">
      <Navigation />
      <main className="flex-1 lg:ml-64 overflow-y-auto">
        {user && <ReleaseBanner userId={user.id} />}
        <div className="p-8 space-y-6">
          <div className="flex items-start justify-between gap-4">
            <div>
              <h1 className="text-3xl font-bold text-white">Evaluation</h1>
              <p className="text-slate-400 mt-1">
                The paper window is scored on expectancy after costs. Win rate is shown and never decides a pass.
              </p>
            </div>
            <Link href="/performance" className="px-3 py-2 text-sm text-slate-400 hover:text-white bg-slate-800 border border-slate-700 rounded-lg">
              Performance
            </Link>
          </div>

          {loading || !data ? (
            <div className="flex items-center justify-center h-64">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-cyan-500" />
            </div>
          ) : (
            <>
              <div className={`rounded-xl border p-5 ${data.gate.passed ? "border-green-700 bg-green-900/20" : "border-slate-700 bg-slate-800/50"}`}>
                <p className="text-white font-semibold">
                  {data.gate.passed ? "Window passed" : data.gate.ready ? "Window ready to score" : "Window in progress"}
                </p>
                <p className="text-slate-400 text-sm mt-1">
                  Clock {new Date(data.window.from).toLocaleDateString()} through {new Date(data.window.until).toLocaleDateString()}.
                  {" "}{data.window.weeksElapsed.toFixed(1)} weeks elapsed. Live capital stays off.
                </p>
                {data.gate.reasons.length > 0 && (
                  <ul className="mt-3 text-sm text-slate-300 list-disc pl-5">
                    {data.gate.reasons.map((reason) => (
                      <li key={reason}>{reason}</li>
                    ))}
                  </ul>
                )}
              </div>

              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <Metric label="Expectancy" value={data.house.expectancy == null ? "—" : fmt(data.house.expectancy)} note="After estimated costs" />
                <Metric label="Profit factor" value={data.house.profitFactor == null ? "—" : data.house.profitFactor.toFixed(2)} note="Needs 1.30 or better" />
                <Metric label="Payoff" value={data.house.payoff == null ? "—" : data.house.payoff.toFixed(2)} note="Average win / average loss" />
                <Metric label="Drawdown" value={`${data.house.maxDrawdownPct.toFixed(2)}%`} note="Must stay under 15%" />
              </div>

              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <Metric label="Closes" value={String(data.house.trades)} note="Need 10 across the house books" />
                <Metric label="After-cost P&L" value={fmt(data.house.totalPnl)} note={data.costs.note} />
                <Metric label="Win rate" value={`${data.house.winRate.toFixed(1)}%`} note="Diagnostic only" />
                <Metric label="Wins / losses" value={`${data.house.wins} / ${data.house.losses}`} note="A low hit rate can still pass" />
              </div>

              <section className="bg-slate-800/50 rounded-xl border border-slate-700 overflow-hidden">
                <div className="p-5 border-b border-slate-700">
                  <h2 className="text-white font-semibold">Why each setup is allowed to trade</h2>
                </div>
                <div className="divide-y divide-slate-700/50">
                  {Object.entries(data.byStrategy).map(([name, score]) => (
                    <div key={name} className="p-5">
                      <div className="flex items-start justify-between gap-4">
                        <div>
                          <p className="text-white font-medium">{name}</p>
                          <p className="text-slate-400 text-sm mt-1">{score.edge}</p>
                        </div>
                        <span className={`text-xs px-2 py-1 rounded-full ${score.standDown ? "bg-red-900/50 text-red-400" : "bg-slate-700 text-slate-300"}`}>
                          {score.standDown ? "Stand down" : `${score.trades} closes`}
                        </span>
                      </div>
                      <p className="text-slate-500 text-xs mt-2">
                        Expectancy {score.expectancy == null ? "—" : fmt(score.expectancy)}
                        {" · "}PF {score.profitFactor == null ? "—" : score.profitFactor.toFixed(2)}
                        {" · "}win rate {score.winRate.toFixed(1)}%
                      </p>
                    </div>
                  ))}
                </div>
              </section>

              <section className="bg-slate-800/50 rounded-xl border border-slate-700 p-5">
                <h2 className="text-white font-semibold">Does the AI earn its place?</h2>
                <p className="text-slate-400 text-sm mt-1">{data.ai.note}</p>
                <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-3">
                  {data.shadows.length === 0 ? (
                    <p className="text-slate-500 text-sm">No shadow book equity is stored yet.</p>
                  ) : (
                    data.shadows.map((shadow) => (
                      <div key={shadow.botName} className="bg-slate-900/50 rounded-lg p-4 border border-slate-700">
                        <p className="text-white text-sm font-medium">{shadow.botName}</p>
                        <p className="text-slate-400 text-xs mt-1">
                          Shadow result {shadow.result == null ? "—" : fmt(shadow.result)}
                          {shadow.beatsHouse == null ? "" : shadow.beatsHouse ? " · ahead of the house book" : " · behind the house book"}
                        </p>
                      </div>
                    ))
                  )}
                </div>
              </section>
            </>
          )}
        </div>
      </main>
    </div>
  );
}

function Metric({ label, value, note }: { label: string; value: string; note: string }) {
  return (
    <div className="bg-slate-800/50 rounded-xl p-5 border border-slate-700">
      <p className="text-slate-400 text-xs font-medium mb-2">{label}</p>
      <p className="text-2xl font-bold text-white">{value}</p>
      <p className="text-xs text-slate-500 mt-1">{note}</p>
    </div>
  );
}
