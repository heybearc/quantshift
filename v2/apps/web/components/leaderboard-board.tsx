"use client";

import { ResearchShell } from "./research-shell";
import { useBundle } from "@/lib/use-bundle";

export function LeaderboardBoard() {
  const { bundle, error } = useBundle();
  if (error) return <p className="p-6 text-loss">Fixture failed to load: {error}</p>;
  if (!bundle) return <p className="p-6 text-mute">Loading leaderboard fixture…</p>;
  const board = bundle.experiments.leaderboard;

  return (
    <ResearchShell path="/labs/leaderboard" title="Leaderboard">
      <section className="rounded-xl border border-line bg-panel p-5">
        <h2 className="text-sm font-semibold">Equal-start $10,000</h2>
        <ol className="mt-3 list-decimal space-y-1 pl-5 text-sm">
          {board.equal_start.map((row) => (
            <li key={row.book}>
              {row.book === "btc" ? "BTC" : row.book} · net {row.net} · {row.protocol}
            </li>
          ))}
        </ol>
      </section>
      <section className="rounded-xl border border-line bg-panel p-5">
        <h2 className="text-sm font-semibold">Moonshot $120</h2>
        <p className="mt-2 text-sm">
          Protocol {board.moonshot.protocol}. Median net {board.moonshot.median_net}. Best-only: {String(board.moonshot.best_only)}.
        </p>
      </section>
      <section className="rounded-xl border border-line bg-panel p-5">
        <h2 className="text-sm font-semibold">Arena</h2>
        <p className="mt-2 text-sm">
          Protocol {board.arena.protocol}. Rank after costs: {board.arena.ranking_after_costs.join(", ")}.
        </p>
        <p className="mt-2 text-sm text-gold">A rank cannot authorize Command. Authority conferred: {String(board.authority_conferred)}.</p>
      </section>
    </ResearchShell>
  );
}
