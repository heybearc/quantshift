"use client";

import { ResearchShell } from "./research-shell";
import { useBundle } from "@/lib/use-bundle";

type View =
  | "overview"
  | "candidates"
  | "candidate"
  | "validation"
  | "registry"
  | "versions"
  | "compare"
  | "rollback"
  | "promotions"
  | "promotion";

const TITLES: Record<View, { path: string; title: string }> = {
  overview: { path: "/governance", title: "Governance" },
  candidates: { path: "/labs/candidates", title: "Candidates" },
  candidate: { path: "/labs/candidates/184", title: "Candidate 184" },
  validation: { path: "/labs/validation", title: "Validation" },
  registry: { path: "/strategies/registry", title: "Strategy registry" },
  versions: { path: "/strategies/registry/184/versions", title: "Registry versions" },
  compare: { path: "/strategies/registry/184/compare", title: "Champion and challenger" },
  rollback: { path: "/strategies/registry/184/rollback", title: "Rollback preview" },
  promotions: { path: "/promotions", title: "Promotions" },
  promotion: { path: "/promotions/184", title: "Promotion 184" },
};

export function GovernanceBoard({ view }: { view: View }) {
  const { bundle, error } = useBundle();
  const meta = TITLES[view];
  if (error) return <p className="p-6 text-loss">Fixture failed to load: {error}</p>;
  if (!bundle?.governance) return <p className="p-6 text-mute">Loading governance fixture…</p>;
  const gov = bundle.governance;
  const candidate = gov.candidate;
  const classic = gov.components["classic@1"];
  const challenger = gov.components["184@1"];

  return (
    <ResearchShell path={meta.path} title={meta.title} mode="Governance / simulation">
      {(view === "overview" || view === "registry") && (
        <section className="rounded-xl border border-line bg-panel p-5">
          <p className="text-sm">
            Champion {gov.champion}. Challenger {gov.challenger}. Rollback target {gov.rollback_target ?? "none until a later install"}.
          </p>
          <p className="mt-2 text-sm text-mute">
            Classic sample {classic.sample.net}. Candidate 184 sample {challenger.sample.net}. Attractive sample cannot confer authority.
          </p>
          <p className="mt-2 text-sm text-gold">Live capital stays out of scope. Command cannot allocate to an unvalidated candidate.</p>
        </section>
      )}

      {(view === "overview" || view === "candidates" || view === "candidate" || view === "validation" || view === "promotion") && (
        <section className="rounded-xl border border-line bg-panel p-5">
          <h2 className="text-sm font-semibold">Candidate 184</h2>
          <p className="mt-2 text-sm">
            Status {candidate.status}. Sample net {candidate.sample.net} on {candidate.sample.closes} close.
            Validation {candidate.validation.outcome}.
          </p>
          <p className="mt-2 text-sm text-mute">
            Shadow {String(candidate.eligible_for_shadow)}. Paper {String(candidate.eligible_for_paper)}. Live {String(candidate.eligible_for_live)}. Command {String(candidate.eligible_for_command)}.
          </p>
          <p className="mt-2 text-sm text-mute">
            Access denied: shadow {gov.access.shadow.reason}, paper {gov.access.paper.reason}, live {gov.access.live.reason}.
          </p>
          <p className="mt-2 text-sm text-gold">
            Rejection links to experiment {gov.rejection.next_experiment.id} without rewriting evidence.
          </p>
        </section>
      )}

      {(view === "overview" || view === "versions") && (
        <section className="overflow-x-auto rounded-xl border border-line bg-panel p-5">
          <h2 className="text-sm font-semibold">Immutable versions</h2>
          <table className="mt-3 w-full text-left text-sm">
            <thead className="text-mute">
              <tr>
                <th className="pb-2 font-medium">Version</th>
                <th className="pb-2 font-medium">Role</th>
                <th className="pb-2 font-medium">Digest</th>
                <th className="pb-2 font-medium">Sample</th>
              </tr>
            </thead>
            <tbody>
              {Object.values(gov.components).map((component) => (
                <tr key={`${component.id}@${component.version}`} className="border-t border-line">
                  <td className="py-2">{component.id}@{component.version}</td>
                  <td className="py-2">{component.role}</td>
                  <td className="py-2 font-mono text-xs">{component.digest.slice(0, 12)}</td>
                  <td className={`py-2 tabular-nums ${Number(component.sample.net) < 0 ? "text-loss" : "text-gain"}`}>{component.sample.net}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="mt-3 text-sm text-mute">Diff fields: {gov.diff.changed.join(", ")}.</p>
        </section>
      )}

      {(view === "overview" || view === "compare") && gov.comparison && (
        <section className="rounded-xl border border-line bg-panel p-5">
          <h2 className="text-sm font-semibold">Champion versus challenger</h2>
          <p className="mt-2 text-sm">
            {gov.comparison.champion} net {gov.comparison.champion_net}. {gov.comparison.challenger} net {gov.comparison.challenger_net}.
          </p>
          <p className="mt-2 text-sm text-mute">
            Same fees {String(gov.comparison.same_fees)}. Same risk {String(gov.comparison.same_risk)}. Challenger ahead {String(gov.comparison.challenger_ahead)}.
          </p>
          <p className="mt-2 text-sm text-gold">{gov.comparison.note} Silent deploy {String(gov.silent_deploy.allowed)}.</p>
        </section>
      )}

      {(view === "overview" || view === "rollback" || view === "promotions") && gov.operating && (
        <section className="rounded-xl border border-line bg-panel p-5">
          <h2 className="text-sm font-semibold">Operating drill</h2>
          <p className="mt-2 text-sm">
            Champion book holds {gov.operating.positions.length} position and {gov.operating.pending.length} outstanding order. Exit owner {gov.operating.exit_owner}.
          </p>
          <p className="mt-2 text-sm text-mute">
            Suspension pauses new exposure, reconciles the outstanding add, and keeps the authorized exit owner. A challenger cannot deploy silently.
          </p>
          <p className="mt-2 text-sm text-mute">
            Rollback restores the last known good champion and preserves history. Promotion 184 has no owner approval.
          </p>
        </section>
      )}
    </ResearchShell>
  );
}
