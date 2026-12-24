"use client";

import { ResearchShell } from "./research-shell";
import { useBundle } from "@/lib/use-bundle";

type View =
  | "overview"
  | "portfolio"
  | "agents"
  | "strategies"
  | "decisions"
  | "mandates"
  | "approvals"
  | "interventions"
  | "briefings";

const TITLES: Record<View, { path: string; title: string }> = {
  overview: { path: "/command", title: "Command" },
  portfolio: { path: "/command/portfolio", title: "Command portfolio" },
  agents: { path: "/command/agents", title: "Command agents" },
  strategies: { path: "/command/strategies", title: "Command strategies" },
  decisions: { path: "/command/decisions", title: "Command decisions" },
  mandates: { path: "/command/mandates", title: "Mandates" },
  approvals: { path: "/command/approvals", title: "Command approvals" },
  interventions: { path: "/command/interventions", title: "Interventions" },
  briefings: { path: "/command/briefings", title: "Briefings" },
};

export function CommandBoard({ view }: { view: View }) {
  const { bundle, error } = useBundle();
  const meta = TITLES[view];
  if (error) return <p className="p-6 text-loss">Fixture failed to load: {error}</p>;
  if (!bundle?.command) return <p className="p-6 text-mute">Loading Command fixture…</p>;
  const command = bundle.command;
  const positions = Object.entries(command.portfolio.positions);

  return (
    <ResearchShell path={meta.path} title={meta.title} mode="Command / simulation">
      {(view === "overview" || view === "mandates") && (
        <section className="rounded-xl border border-line bg-panel p-5">
          <p className="text-sm text-gold">{command.denial_line}</p>
          <p className="mt-2 text-sm">
            Mandate {command.mandate.id} version {command.mandate.version} is {command.mandate.state}. Draft remains {command.draft_mandate.state}, default {command.draft_mandate.defaultDecision}, max live capital {command.draft_mandate.maxLiveCapital}.
          </p>
          <p className="mt-2 text-sm text-mute">
            Candidate 184 Command access {String(command.candidate_184_command.allowed)} ({command.candidate_184_command.reason}). Live access {String(command.live_access.allowed)}.
          </p>
        </section>
      )}

      {(view === "overview" || view === "portfolio" || view === "decisions") && (
        <section className="rounded-xl border border-line bg-panel p-5">
          <h2 className="text-sm font-semibold">Portfolio arbitration</h2>
          <p className="mt-2 text-sm">
            Cash {command.portfolio.cash}. Residual exposure {command.portfolio.residual_risk.exposure}. Mode {command.mode}.
          </p>
          <p className="mt-2 text-sm text-mute">
            Correlated buys net to {command.arbitration.correlated.nets[0]?.quantity} {command.arbitration.correlated.nets[0]?.action}. Opposite orders net to {command.arbitration.opposite.nets[0]?.action}. Cap veto {String(!command.arbitration.capped.allowed)} ({command.arbitration.capped.veto?.reason}).
          </p>
          <p className="mt-2 text-sm text-mute">
            Shadow cash stayed {command.shadow.cash}. Paper cash {command.paper.cash}. Open positions {positions.length}.
          </p>
        </section>
      )}

      {(view === "overview" || view === "agents") && (
        <section className="overflow-x-auto rounded-xl border border-line bg-panel p-5">
          <h2 className="text-sm font-semibold">Agent roster</h2>
          <table className="mt-3 w-full text-left text-sm">
            <thead className="text-mute">
              <tr>
                <th className="pb-2 font-medium">Role</th>
                <th className="pb-2 font-medium">Status</th>
                <th className="pb-2 font-medium">Model</th>
              </tr>
            </thead>
            <tbody>
              {command.agents.map((agent) => (
                <tr key={agent.id} className="border-t border-line">
                  <td className="py-2">{agent.role}</td>
                  <td className="py-2">{agent.status}</td>
                  <td className="py-2">{agent.model}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}

      {(view === "overview" || view === "strategies" || view === "approvals") && (
        <section className="overflow-x-auto rounded-xl border border-line bg-panel p-5">
          <h2 className="text-sm font-semibold">Strategy board</h2>
          <table className="mt-3 w-full text-left text-sm">
            <thead className="text-mute">
              <tr>
                <th className="pb-2 font-medium">Version</th>
                <th className="pb-2 font-medium">Status</th>
                <th className="pb-2 font-medium">Rationale</th>
              </tr>
            </thead>
            <tbody>
              {Object.values(command.strategies).map((strategy) => (
                <tr key={strategy.id} className="border-t border-line">
                  <td className="py-2">{strategy.id}</td>
                  <td className="py-2">{strategy.status}</td>
                  <td className="py-2">{strategy.rationale}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="mt-3 text-sm text-mute">Approvals bind to digest, parameters, tools, model, scope, and version. A changed artifact cannot keep the old mandate.</p>
        </section>
      )}

      {(view === "overview" || view === "interventions") && (
        <section className="rounded-xl border border-line bg-panel p-5">
          <h2 className="text-sm font-semibold">Protective controls</h2>
          <p className="mt-2 text-sm">
            Revoked dispatch allowed {String(command.revocation.dispatch.allowed)} ({command.revocation.dispatch.reason}). Emergency stop {String(command.stop.stop)}. Cancelled {command.stop.cancelled.length}. Protective exits {String(command.stop.protective_exits_allowed)}.
          </p>
          <p className="mt-2 text-sm text-mute">Pause, reconcile, and revoke stay independent of the model. Isolation blocked imports: {command.isolation.blocked_imports.length}.</p>
        </section>
      )}

      {(view === "overview" || view === "briefings") && (
        <section className="rounded-xl border border-line bg-panel p-5">
          <h2 className="text-sm font-semibold">Briefing and request {command.research_request.id}</h2>
          <p className="mt-2 text-sm">{command.research_request.question}</p>
          <p className="mt-2 text-sm text-mute">
            Market conditions {command.briefing.market_conditions}. Active {command.briefing.active}. Feed {command.research_request.evidence.feed}. Cost share {command.research_request.evidence.cost_share}.
          </p>
          <p className="mt-2 text-sm text-gold">
            Out of scope: {command.research_request.outOfScope.join("; ")}. Policy replaced {String(command.research_request.policy_replaced)}.
          </p>
        </section>
      )}
    </ResearchShell>
  );
}
