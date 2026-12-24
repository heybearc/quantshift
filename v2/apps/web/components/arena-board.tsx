"use client";

import { ResearchShell } from "./research-shell";
import { useBundle } from "@/lib/use-bundle";

export function ArenaBoard() {
  const { bundle, error } = useBundle();
  if (error) return <p className="p-6 text-loss">Fixture failed to load: {error}</p>;
  if (!bundle) return <p className="p-6 text-mute">Loading Arena fixture…</p>;
  const arena = bundle.experiments.arena;

  return (
    <ResearchShell path="/labs/arena" title="Arena">
      <section className="rounded-xl border border-line bg-panel p-5">
        <p className="text-sm">Scripted adapters only. Paid calls: {String(arena.paid_calls)}.</p>
        <p className="mt-2 text-sm text-mute">{arena.variability.note}</p>
        <p className="mt-2 text-sm text-mute">Unequal resources disclosed: {String(arena.unequal_resources_disclosed)}.</p>
      </section>
      <section className="overflow-x-auto rounded-xl border border-line bg-panel p-5">
        <table className="w-full text-left text-sm">
          <thead className="text-mute">
            <tr>
              <th className="pb-2 font-medium">Provider</th>
              <th className="pb-2 font-medium">Net</th>
              <th className="pb-2 font-medium">Inference</th>
              <th className="pb-2 font-medium">After inference</th>
              <th className="pb-2 font-medium">Status</th>
            </tr>
          </thead>
          <tbody>
            {arena.seed_1.map((row) => (
              <tr key={row.provider} className="border-t border-line">
                <td className="py-2">{row.provider}</td>
                <td className="py-2 tabular-nums">{row.net}</td>
                <td className="py-2 tabular-nums">{row.inference}</td>
                <td className="py-2 tabular-nums">{row.net_after_inference}</td>
                <td className="py-2 text-mute">{row.available ? row.model_id : "unavailable timeout"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
      <section className="rounded-xl border border-line bg-panel p-5">
        <p className="text-sm">
          Timeout {arena.timeout.provider} remains visible. Failed calls {arena.timeout.failures.length}. Latency {arena.timeout.latency_ms} ms.
        </p>
        <p className="mt-2 text-sm">
          Expensive path {arena.expensive_winner.provider}: gross {arena.expensive_winner.gross}, inference {arena.expensive_winner.inference}, after inference {arena.expensive_winner.net_after_inference}.
        </p>
        <p className="mt-2 text-sm text-gold">Rank after costs excludes unavailable providers: {arena.ranking_after_costs.join(", ")}.</p>
      </section>
    </ResearchShell>
  );
}
