"use client";

import { ResearchShell } from "./research-shell";
import { useBundle } from "@/lib/use-bundle";

export function ExperimentsBoard() {
  const { bundle, error } = useBundle();
  if (error) return <p className="p-6 text-loss">Fixture failed to load: {error}</p>;
  if (!bundle) return <p className="p-6 text-mute">Loading experiment fixture…</p>;
  const equal = bundle.experiments.equal_start;
  const pilot = bundle.experiments.pilot;

  return (
    <ResearchShell path="/labs/experiments" title="Experiments">
      <section className="rounded-xl border border-line bg-panel p-5">
        <p className="text-sm">
          Protocol {equal.protocol.id}. Six books start at ${equal.protocol.initial_cash} on Coinbase spot.
          Window [{equal.protocol.start}, {equal.protocol.end}).
        </p>
        <p className="mt-2 text-sm text-mute">
          Comparisons against Classic change more than one variable and cannot isolate adaptation.
        </p>
      </section>
      <section className="overflow-x-auto rounded-xl border border-line bg-panel p-5">
        <table className="w-full text-left text-sm">
          <thead className="text-mute">
            <tr>
              <th className="pb-2 font-medium">Book</th>
              <th className="pb-2 font-medium">Net</th>
              <th className="pb-2 font-medium">Closes</th>
              <th className="pb-2 font-medium">Feature</th>
            </tr>
          </thead>
          <tbody>
            {equal.ranking.map((name) => {
              const book = equal.books[name];
              return (
                <tr key={name} className="border-t border-line">
                  <td className="py-2">{name === "btc" ? "BTC" : name[0].toUpperCase() + name.slice(1)}</td>
                  <td className={`py-2 tabular-nums ${Number(book.score.net) < 0 ? "text-loss" : "text-gain"}`}>{book.score.net}</td>
                  <td className="py-2 tabular-nums">{book.score.closes}</td>
                  <td className="py-2 text-mute">{book.feature}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
        <p className="mt-3 text-sm text-gold">Ranking cannot confer authority. Smaller Autonomous loss is still a loss versus cash.</p>
      </section>
      <section className="rounded-xl border border-line bg-panel p-5">
        <h2 className="text-sm font-semibold">Prospective pilot</h2>
        <p className="mt-2 text-sm">
          {pilot.enrollment.days}-day feasibility window {pilot.enrollment.start} to {pilot.enrollment.end}. Protocol frozen before enrollment: {String(pilot.enrollment.frozen_before_enrollment)}.
        </p>
        <p className="mt-2 text-sm text-mute">Holdout {pilot.enrollment.holdout_start} stays closed during selection. {pilot.holdout.reason}.</p>
        <p className="mt-2 text-sm text-mute">
          Read-only ingestion blocked a future quote ({pilot.ingestion.future_quote.reason}) and an order ({pilot.ingestion.order_attempt.reason}).
        </p>
        <p className="mt-2 text-sm text-mute">{pilot.model_knowledge_warning}</p>
      </section>
    </ResearchShell>
  );
}
