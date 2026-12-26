"use client";

import Link from "next/link";
import { LabsNav } from "./labs-nav";
import { LABS_RUNS, useLabsSession } from "./labs-session";
import { formatUsd } from "@/lib/ledger";

export function LabsShell({
  current,
  children,
  observation = false,
}: {
  current: string;
  children: React.ReactNode;
  observation?: boolean;
}) {
  const { run, runKey, setRunKey, cursor, maxSeq, playing, following, disconnected, hrefFor, ledger } = useLabsSession();
  const symbol = ledger?.positions[0]?.symbol || ledger?.lastObservation?.symbol || run?.symbols?.[0] || "—";
  const pairCount = run?.symbols?.length || 0;
  const sourceLabel = run?.live_feed
    ? `Live Coinbase public feed · ${pairCount} USD pairs · polled ${run.polled_at || "waiting"} · read-only${run.stale ? " · stale" : ""}`
    : run?.recorded
      ? `Recorded Coinbase public tape · ${pairCount} USD pairs · captured ${run.captured_at || "unknown"} · offline replay`
      : "Constructed fixture · not a market recording";

  return (
    <main className="mx-auto max-w-[1630px] px-4 py-5">
      <header className="mb-4 flex flex-col gap-3 border-b border-line pb-4 lg:flex-row lg:items-center lg:justify-between">
        <div className="flex flex-wrap items-center gap-3">
          <p className="text-xl font-semibold">
            QuantShift <span className="text-gold">Labs</span>
          </p>
          <span className="rounded-md border border-[#524225] bg-[#282113] px-2 py-1 font-mono text-xs uppercase tracking-[0.14em] text-gold">
            Simulation
          </span>
          {observation ? <span className="text-sm text-mute">Observation mode</span> : null}
        </div>
        <div className="flex flex-wrap items-center gap-3 font-mono text-xs text-mute">
          <label>
            Run
            <select
              className="ml-2 max-w-[65vw] rounded-md border border-line bg-panel px-2 py-1 text-sm text-[#F3F3F4]"
              value={runKey}
              onChange={(event) => setRunKey(event.target.value)}
            >
              {LABS_RUNS.map(([key, label]) => (
                <option key={key} value={key}>
                  {label}
                </option>
              ))}
            </select>
          </label>
          <span>{symbol}</span>
          <span>{ledger?.clock || "—"} UTC</span>
          <span>
            Event {String(cursor).padStart(2, "0")} / {String(maxSeq).padStart(2, "0")}
          </span>
          <span className="text-gold">{disconnected ? "Disconnected" : playing ? "Playing · replay" : following ? "Following" : "Paused"}</span>
          <span>Equity {formatUsd(ledger?.equity)}</span>
          <span>Cash {formatUsd(ledger?.cash)}</span>
        </div>
      </header>
      {observation ? (
        <div className="mb-4 flex items-center justify-between text-sm">
          <p className="text-mute">
            Freshness {ledger?.freshness || "unavailable"} · Health {ledger?.health || "unknown"} · {sourceLabel} · No broker
          </p>
          <Link className="text-gold" href={hrefFor("/labs")}>
            Exit to Terminal
          </Link>
        </div>
      ) : (
        <LabsNav current={current} />
      )}
      <p className="sr-only">{run?.label}</p>
      <p className="my-3 text-xs text-mute break-words" data-testid="run-source">
        {run?.label || "Simulation"} · {sourceLabel} · No broker · {ledger?.freshness}
      </p>
      {children}
    </main>
  );
}
