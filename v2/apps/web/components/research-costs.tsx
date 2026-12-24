"use client";

import { ResearchShell } from "./research-shell";
import { useBundle } from "@/lib/use-bundle";

export function ResearchCosts() {
  const { bundle, error } = useBundle();
  if (error) return <p className="p-6 text-loss">Fixture failed to load: {error}</p>;
  if (!bundle) return <p className="p-6 text-mute">Loading cost fixture…</p>;
  const costs = bundle.research.costs;
  return (
    <ResearchShell path="/labs/costs" title="Costs">
      <section className="rounded-xl border border-line bg-panel p-5">
        <p className="text-sm">Inference spend {costs.inference} on the matched research pair.</p>
        <p className="mt-2 text-sm">Failed calls {costs.failed_calls}. Timeout remains visible.</p>
        <p className="mt-2 text-sm">Autonomous net {costs.net}. After inference {costs.net_after_inference}.</p>
        <p className="mt-2 text-sm text-mute">{costs.budget_label}</p>
      </section>
    </ResearchShell>
  );
}
