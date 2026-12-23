"use client";

import { ResearchShell } from "./research-shell";
import { useBundle } from "@/lib/use-bundle";

export function PortfolioArm({ arm }: { arm: "architect" | "autonomous" }) {
  const { bundle, error } = useBundle();
  if (error) return <p className="p-6 text-loss">Fixture failed to load: {error}</p>;
  if (!bundle) return <p className="p-6 text-mute">Loading portfolio fixture…</p>;
  const view = bundle.research[arm];
  const path = arm === "architect" ? "/labs/portfolios/architect" : "/labs/portfolios/autonomous";
  const title = arm === "architect" ? "Architect portfolio" : "Autonomous portfolio";
  const fills = view.book.events.filter((event) => event.kind === "fill");
  const decisions = view.book.events.filter((event) => event.kind === "decision");
  const failures = view.events.filter((event) => event.outcome === "timeout" || event.outcome === "invalid_reply" || event.outcome === "provider_outage");

  return (
    <ResearchShell path={path} title={title}>
      <section className="rounded-xl border border-line bg-panel p-5">
        <p className="font-mono text-xs uppercase tracking-[0.14em] text-gold">
          {view.adaptive ? "Adaptive simulation" : "Frozen simulation"}
        </p>
        <p className="mt-3 text-3xl font-semibold tabular-nums">${view.book.cash}</p>
        <p className={`font-mono text-sm ${Number(view.score.net) < 0 ? "text-loss" : "text-gain"}`}>
          Net {view.score.net}
        </p>
        <p className="mt-2 text-sm text-mute">
          Policy {view.policy_version} · model {view.model} · snapshot {view.snapshot_id} · budget {view.budget.version}
        </p>
        <p className="mt-2 text-sm text-mute">
          Initial AI-authored policy {view.initial_policy.version}. Revisions: {view.revisions.length ? view.revisions.join(", ") : "none"}
        </p>
        {arm === "autonomous" ? (
          <p className="mt-2 text-sm text-gold">
            Revision kept cash {bundle.research.autonomous.revision_event.cash_before} and applies to {bundle.research.autonomous.revision_event.effective}.
          </p>
        ) : (
          <p className="mt-2 text-sm text-gold">Architect stays on the frozen policy and cannot revise.</p>
        )}
      </section>

      <section className="rounded-xl border border-line bg-panel p-5">
        <h2 className="text-sm font-semibold">Genealogy</h2>
        <ul className="mt-3 space-y-2 text-sm">
          {view.genealogy.map((row) => (
            <li key={row.version}>
              v{row.version} · parent {row.parent ?? "none"} · {row.author} · {row.frozen ? "frozen" : "adaptive"}
            </li>
          ))}
        </ul>
      </section>

      <section className="rounded-xl border border-line bg-panel p-5">
        <h2 className="text-sm font-semibold">Decisions and fills</h2>
        <div className="mt-3 space-y-2 text-sm">
          {decisions.map((event) => (
            <p key={event.sequence}>
              {event.decision_id} · {event.action} · {event.outcome} · {event.reason}
            </p>
          ))}
          {fills.map((event) => (
            <p key={`fill-${event.sequence}`} className="font-mono text-xs text-mute">
              fill {event.side} {event.quantity} @ {event.price} fee {event.fee} cash {event.cash}
            </p>
          ))}
          {failures.map((event) => (
            <p key={`fail-${String(event.decision_id)}`} className="text-sm text-loss">
              {String(event.decision_id)} · {String(event.outcome)} · {String(event.reason)}
            </p>
          ))}
        </div>
      </section>
    </ResearchShell>
  );
}
