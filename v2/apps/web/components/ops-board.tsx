"use client";

import { ResearchShell } from "./research-shell";
import { useBundle } from "@/lib/use-bundle";

type View = "overview" | "security" | "restore" | "reliability" | "rollout" | "retirement";

const TITLES: Record<View, { path: string; title: string }> = {
  overview: { path: "/ops", title: "Operations" },
  security: { path: "/ops/security", title: "Security boundaries" },
  restore: { path: "/ops/restore", title: "Restore drills" },
  reliability: { path: "/ops/reliability", title: "Reliability" },
  rollout: { path: "/ops/rollout", title: "Rollout targets" },
  retirement: { path: "/ops/retirement", title: "Retirement rehearsal" },
};

export function OpsBoard({ view }: { view: View }) {
  const { bundle, error } = useBundle();
  const meta = TITLES[view];
  if (error) return <p className="p-6 text-loss">Fixture failed to load: {error}</p>;
  if (!bundle?.ops) return <p className="p-6 text-mute">Loading operations fixture…</p>;
  const ops = bundle.ops;

  return (
    <ResearchShell path={meta.path} title={meta.title} mode="Operations / simulation">
      {(view === "overview" || view === "security") && (
        <section className="rounded-xl border border-line bg-panel p-5">
          <p className="text-sm text-gold">{ops.denial_line}</p>
          <p className="mt-2 text-sm">
            Research approve {String(ops.security.research_approve.allowed)}. Execution live order {String(ops.security.execution_live.allowed)}. Paper fill {String(ops.security.execution_paper.allowed)}.
          </p>
          <p className="mt-2 text-sm text-mute">
            Live path {String(ops.live_path.allowed)} ({ops.live_path.reason}). Max live capital {ops.live_path.max_live_capital}. CI authorizes capital {String(ops.live_path.ci_authorizes_capital)}.
          </p>
        </section>
      )}

      {(view === "overview" || view === "restore") && (
        <section className="rounded-xl border border-line bg-panel p-5">
          <h2 className="text-sm font-semibold">Restore drill</h2>
          <p className="mt-2 text-sm">
            Web revision rolled back from {ops.restore.web_revision_before} to {ops.restore.web_revision_after_rollback}. Strategy stayed {ops.restore.strategy_version}.
          </p>
          <p className="mt-2 text-sm text-mute">
            Cash before {ops.restore.cash_before}. After restart {ops.restore.cash_after_restart}. After restore {ops.restore.cash_after_restore}. Replay {ops.restore.replay_cash}.
          </p>
          <p className="mt-2 text-sm text-mute">
            Ledger independent of web {String(ops.restore.ledger_independent_of_web)}. Data loss {ops.restore.data_loss}. Duplicate fill {String(ops.restore.duplicate_fill)}. Health {ops.restore.health}.
          </p>
        </section>
      )}

      {(view === "overview" || view === "reliability") && (
        <section className="rounded-xl border border-line bg-panel p-5">
          <h2 className="text-sm font-semibold">Reliability</h2>
          <p className="mt-2 text-sm">
            Suspended {String(ops.reliability.suspended)}. New exposure blocked {String(ops.reliability.new_exposure_blocked)}. Recovered {String(ops.reliability.recovered)}.
          </p>
          <p className="mt-2 text-sm text-mute">
            Stale writer rejected {String(ops.reliability.stale_writer_rejected)}. Stop independent of model {String(ops.reliability.stop_independent_of_model)}. Stale feed {ops.reliability.stale_feed}.
          </p>
        </section>
      )}

      {(view === "overview" || view === "rollout") && (
        <section className="rounded-xl border border-line bg-panel p-5">
          <h2 className="text-sm font-semibold">Rollout targets</h2>
          <p className="mt-2 text-sm">
            v2 hosts {ops.targets.v2_hosts.join(" and ")}. Site root {ops.targets.site_root}. Branch {ops.targets.branch}.
          </p>
          <p className="mt-2 text-sm text-mute">
            Stale v1 target {String(ops.targets.stale_v1_target)}. Forbidden hosts {ops.targets.forbidden_v1_hosts.join(", ")}.
          </p>
          <p className="mt-2 text-sm text-mute">
            Inventory fixture dirty {ops.inventory.dirty.join(", ")}. Untracked {ops.inventory.untracked.join(", ")}. Submodule dirty {String(ops.inventory.submodule_dirty)}. Scaffold clean {String(ops.inventory.scaffold_clean)}.
          </p>
        </section>
      )}

      {(view === "overview" || view === "retirement") && (
        <section className="rounded-xl border border-line bg-panel p-5">
          <h2 className="text-sm font-semibold">Retirement rehearsal</h2>
          <p className="mt-2 text-sm">
            Backup restorable {String(ops.retirement.backup_restorable)}. Dirty work intact {String(ops.retirement.dirty_work_intact)}. Simultaneous writers {String(ops.retirement.simultaneous_writers)}.
          </p>
          <p className="mt-2 text-sm text-mute">
            Shared service deleted {String(ops.retirement.shared_service_deleted)}. v1 hosts started {String(ops.retirement.v1_hosts_started)}. Runbook tested {String(ops.retirement.runbook_tested)}.
          </p>
          <p className="mt-2 text-sm text-mute">
            Alerts: stale feed {String(ops.retirement.alerts.stale_feed.fired)}, writer conflict {String(ops.retirement.alerts.writer_conflict.fired)}, restore failed {String(ops.retirement.alerts.restore_failed.fired)}.
          </p>
        </section>
      )}
    </ResearchShell>
  );
}
