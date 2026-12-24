"use client";

import { ResearchShell } from "./research-shell";
import { useBundle } from "@/lib/use-bundle";

export function ResearchCompare() {
  const { bundle, error } = useBundle();
  if (error) return <p className="p-6 text-loss">Fixture failed to load: {error}</p>;
  if (!bundle) return <p className="p-6 text-mute">Loading comparison fixture…</p>;
  const research = bundle.research;
  const equal = bundle.experiments.equal_start;

  return (
    <ResearchShell path="/labs/compare" title="Compare portfolios">
      <section className="overflow-x-auto rounded-xl border border-line bg-panel p-5">
        <h2 className="text-sm font-semibold">Six equal-start books</h2>
        <ul className="mt-3 space-y-2 text-sm">
          {equal.ranking.map((name) => (
            <li key={name}>
              {name === "btc" ? "BTC" : name} · net {equal.books[name].score.net} · closes {equal.books[name].score.closes}
            </li>
          ))}
        </ul>
        <p className="mt-3 text-sm text-mute">Classic changes more than adaptation. Moonshot stays on its own $120 protocol.</p>
      </section>
      <section className="grid gap-4 md:grid-cols-2">
        <article className="rounded-xl border border-line bg-panel p-5">
          <h2 className="text-sm font-semibold">Architect frozen v{research.architect.policy_version}</h2>
          <p className="mt-3 text-3xl font-semibold tabular-nums text-loss">{research.paired.architect_net}</p>
          <p className="mt-2 text-sm text-mute">Same start, snapshot, budget, model, and execution as Autonomous.</p>
        </article>
        <article className="rounded-xl border border-line bg-panel p-5">
          <h2 className="text-sm font-semibold">Autonomous adaptive v{research.autonomous.policy_version}</h2>
          <p className="mt-3 text-3xl font-semibold tabular-nums text-loss">{research.paired.autonomous_net}</p>
          <p className="mt-2 text-sm text-mute">Smaller loss after staying in cash. Still a loss versus cash {research.robustness.cash_comparison.cash_net}.</p>
        </article>
      </section>
      <section className="rounded-xl border border-line bg-panel p-5">
        <p className="text-sm">Paired difference {research.paired.paired_difference}. Winner label {research.robustness.winner}.</p>
        <p className="mt-2 text-sm text-gold">Ranking cannot confer authority. Command eligible: {String(bundle.candidate.eligibleForCommand)}.</p>
        <p className="mt-2 text-sm text-mute">
          Without the top Architect trade, net {research.robustness.without_top_trade.net}. Double-cost Architect net {research.robustness.double_cost.net}.
        </p>
        <p className="mt-2 text-sm text-mute">
          Inference {research.costs.inference}. Failed calls {research.costs.failed_calls}. Autonomous net after inference {research.costs.net_after_inference}.
        </p>
      </section>
    </ResearchShell>
  );
}
