"use client";

import { useEffect, useMemo, useState } from "react";
import { LabsNav } from "./labs-nav";
import { ModeBanner } from "./mode-banner";
import { cashAt, eventsThrough, fillsThrough, lastDecision } from "@/lib/replay";
import { DemoBundle, LabRun } from "@/lib/types";

const RUNS = [
  ["coinbase", "Coinbase fixture"],
  ["kraken", "Kraken counterfactual"],
  ["delayed", "Delayed quote"],
  ["rejected", "Rejected short"],
] as const;

export function LabsTerminal({ initialRun = "coinbase" }: { initialRun?: string }) {
  const [bundle, setBundle] = useState<DemoBundle | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [runKey, setRunKey] = useState(initialRun);
  const [cursor, setCursor] = useState(0);
  const [playing, setPlaying] = useState(false);

  useEffect(() => {
    fetch("/demo/bundle.json")
      .then((response) => {
        if (!response.ok) throw new Error("fixture unavailable");
        return response.json();
      })
      .then((data: DemoBundle) => {
        setBundle(data);
        const max = data.runs[initialRun]?.events.at(-1)?.sequence ?? 0;
        setCursor(max);
      })
      .catch((err: Error) => setError(err.message));
  }, [initialRun]);

  const run: LabRun | undefined = bundle?.runs[runKey];
  const maxSeq = run?.events.at(-1)?.sequence ?? 0;

  useEffect(() => {
    if (!playing || !run) return;
    const timer = window.setInterval(() => {
      setCursor((value) => {
        if (value >= maxSeq) {
          setPlaying(false);
          return maxSeq;
        }
        return value + 1;
      });
    }, 350);
    return () => window.clearInterval(timer);
  }, [playing, run, maxSeq]);

  const visible = useMemo(() => (run ? eventsThrough(run, cursor) : []), [run, cursor]);
  const decision = run ? lastDecision(run, cursor) : undefined;
  const fills = run ? fillsThrough(run, cursor) : [];
  const cash = run ? cashAt(run, cursor) : "—";
  const net = Number(cash) - 10000;

  if (error) {
    return <p className="p-6 text-loss">Fixture failed to load: {error}</p>;
  }
  if (!bundle || !run) {
    return <p className="p-6 text-mute">Loading simulation fixture…</p>;
  }

  return (
    <main className="mx-auto max-w-[1630px] px-4 py-5">
      <header className="mb-5 flex flex-col gap-4 border-b border-line pb-4 lg:flex-row lg:items-center lg:justify-between">
        <div>
          <p className="text-xl font-semibold">
            QuantShift <span className="text-gold">Labs</span>
          </p>
          <p className="text-sm text-mute">{run.label}</p>
        </div>
        <ModeBanner label="Replay / simulation" />
      </header>
      <LabsNav current="/labs" />

      <div className="mt-5 flex flex-wrap items-center gap-3">
        <label className="text-sm text-mute">
          Run
          <select
            className="ml-2 rounded-md border border-line bg-panel px-2 py-1 text-sm"
            value={runKey}
            onChange={(event) => {
              const next = event.target.value;
              setRunKey(next);
              setCursor(bundle.runs[next].events.at(-1)?.sequence ?? 0);
              setPlaying(false);
            }}
          >
            {RUNS.map(([key, label]) => (
              <option key={key} value={key}>
                {label}
              </option>
            ))}
          </select>
        </label>
        <button className="rounded-md bg-gold px-3 py-1 text-sm text-[#1c1506]" onClick={() => setPlaying((value) => !value)}>
          {playing ? "Pause" : "Replay"}
        </button>
        <button
          className="rounded-md border border-line px-3 py-1 text-sm"
          onClick={() => {
            setPlaying(false);
            setCursor(0);
          }}
        >
          Reset
        </button>
        <input
          className="w-56"
          type="range"
          min={0}
          max={maxSeq}
          value={cursor}
          onChange={(event) => {
            setPlaying(false);
            setCursor(Number(event.target.value));
          }}
        />
        <span className="font-mono text-xs text-mute">event {cursor}/{maxSeq}</span>
      </div>

      <section className="mt-5 grid gap-4 lg:grid-cols-[220px_minmax(0,1fr)_280px]">
        <aside className="rounded-xl border border-line bg-panel p-4">
          <h2 className="mb-3 text-sm font-semibold">Roles</h2>
          {["Market scanner", "Researcher", "Backtester", "Portfolio manager", "Risk monitor", "Journal"].map((role) => (
            <div key={role} className="border-b border-line py-2 text-sm last:border-0">
              <p>{role}</p>
              <p className="text-xs text-mute">Driven by fixture events</p>
            </div>
          ))}
        </aside>

        <section className="space-y-4">
          <div className="rounded-xl border border-line bg-panel p-4">
            <p className="font-mono text-xs uppercase tracking-[0.14em] text-gold">Scan → Research → Decide → Validate → Record</p>
            <p className="mt-3 text-3xl font-semibold tabular-nums">${cash}</p>
            <p className={`font-mono text-sm ${net < 0 ? "text-loss" : "text-gain"}`}>
              Net {net >= 0 ? "+" : ""}
              {net.toFixed(2)} from event cash
            </p>
            <p className="mt-2 text-sm text-mute">
              Last decision: {decision ? `${decision.action} · ${decision.outcome} · ${decision.reason}` : "none yet"}
            </p>
            {runKey === "coinbase" && cursor === maxSeq ? (
              <p className="mt-3 text-sm text-loss">Five units at $100 sold at $101 finish at a $1.03 loss after Coinbase fixture fees.</p>
            ) : null}
            {runKey === "kraken" && cursor === maxSeq ? (
              <p className="mt-3 text-sm text-gain">Same path on the Kraken fixture finishes at +$0.98. Ledgers stay separate.</p>
            ) : null}
            {runKey === "delayed" ? (
              <p className="mt-3 text-sm text-gold">A $100 signal fills at the first eligible ask of $102, not at the signal price.</p>
            ) : null}
            {runKey === "rejected" ? (
              <p className="mt-3 text-sm text-loss">Short sale rejected because shorts are off. No fill was invented.</p>
            ) : null}
          </div>

          <div className="rounded-xl border border-line bg-panel p-4">
            <h2 className="mb-3 text-sm font-semibold">Fills and fees</h2>
            {fills.length === 0 ? (
              <p className="text-sm text-mute">No fills at this cursor.</p>
            ) : (
              <table className="w-full text-left font-mono text-xs">
                <thead className="text-mute">
                  <tr>
                    <th className="py-1">Side</th>
                    <th>Qty</th>
                    <th>Price</th>
                    <th>Fee</th>
                    <th>Cash</th>
                  </tr>
                </thead>
                <tbody>
                  {fills.map((fill) => (
                    <tr key={fill.sequence} className="border-t border-line">
                      <td className="py-2">{fill.side}</td>
                      <td>{fill.quantity}</td>
                      <td>{fill.price}</td>
                      <td>{fill.fee}</td>
                      <td>{fill.cash}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </section>

        <aside className="rounded-xl border border-line bg-panel p-4">
          <h2 className="mb-3 text-sm font-semibold">Decision feed</h2>
          <div className="space-y-3">
            {visible
              .filter((event) => event.kind === "decision" || event.kind === "fill" || event.kind === "order_expired")
              .map((event) => (
                <article key={event.sequence} className="border-b border-line pb-2 text-sm last:border-0">
                  <p className="font-medium">
                    {event.kind} {event.action || event.side || ""} · {event.outcome || event.price || ""}
                  </p>
                  <p className="text-xs text-mute">{event.reason || event.symbol}</p>
                  {event.next_review ? <p className="text-xs text-gold">{event.next_review}</p> : null}
                </article>
              ))}
          </div>
        </aside>
      </section>

      <section className="mt-4 rounded-xl border border-line bg-panel p-4">
        <h2 className="mb-2 text-sm font-semibold">Evidence</h2>
        <p className="text-sm text-mute">
          Candidate {bundle.candidate.id} remains {bundle.candidate.status}. Command eligible: {String(bundle.candidate.eligibleForCommand)}.
          Ranking does not confer authority.
        </p>
        <p className="mt-2 font-mono text-xs text-mute">
          Coinbase net {bundle.runs.coinbase.score.net} · Kraken net {bundle.runs.kraken.score.net} · Coinbase minus Kraken{" "}
          {bundle.comparison.paired_difference}
        </p>
      </section>
    </main>
  );
}
