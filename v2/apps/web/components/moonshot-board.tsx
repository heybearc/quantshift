"use client";

import { ResearchShell } from "./research-shell";
import { useBundle } from "@/lib/use-bundle";

export function MoonshotBoard() {
  const { bundle, error } = useBundle();
  if (error) return <p className="p-6 text-loss">Fixture failed to load: {error}</p>;
  if (!bundle) return <p className="p-6 text-mute">Loading Moonshot fixture…</p>;
  const moonshot = bundle.experiments.moonshot;
  const dist = moonshot.distribution;

  return (
    <ResearchShell path="/labs/moonshot" title="Moonshot">
      <section className="rounded-xl border border-line bg-panel p-5">
        <p className="text-sm">
          Separate ${moonshot.start_cash} challenge. Each session lasts {moonshot.horizon_hours} hours. Every scheduled session is kept.
        </p>
        <p className="mt-2 text-sm text-mute">Best-only headline: {String(moonshot.best_only)}. Median net {dist.median_net}.</p>
      </section>
      <section className="grid gap-4 md:grid-cols-3">
        <article className="rounded-xl border border-line bg-panel p-5">
          <p className="text-xs uppercase tracking-[0.14em] text-mute">Best</p>
          <p className="mt-2 text-2xl tabular-nums text-gain">{dist.best_net}</p>
        </article>
        <article className="rounded-xl border border-line bg-panel p-5">
          <p className="text-xs uppercase tracking-[0.14em] text-mute">Worst</p>
          <p className="mt-2 text-2xl tabular-nums text-loss">{dist.worst_net}</p>
        </article>
        <article className="rounded-xl border border-line bg-panel p-5">
          <p className="text-xs uppercase tracking-[0.14em] text-mute">Profitable fraction</p>
          <p className="mt-2 text-2xl tabular-nums">{dist.fraction_profitable}</p>
        </article>
      </section>
      <section className="rounded-xl border border-line bg-panel p-5">
        <h2 className="text-sm font-semibold">Scheduled sessions</h2>
        <ul className="mt-3 space-y-2 text-sm">
          {moonshot.sessions.map((session) => (
            <li key={session.id}>
              {session.id} · {session.kind} · {session.scheduled_start} to deadline {session.deadline} · net {session.net} · ending {session.ending_equity}
            </li>
          ))}
        </ul>
        <p className="mt-3 text-sm text-mute">
          No-trade sessions {dist.no_trade_sessions}. Bankruptcies {dist.bankruptcies}. Start times stay locked. No intrarun reset.
        </p>
      </section>
    </ResearchShell>
  );
}
