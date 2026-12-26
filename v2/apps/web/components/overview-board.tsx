"use client";

import Link from "next/link";
import { AppShell } from "./app-shell";
import { useOperating } from "@/lib/use-operating";

type Overview = {
  workspace: string;
  account_alias: string | null;
  execution_mode: string;
  market_source: string;
  deployment_color: string;
  worker_heartbeat: string | null;
  reconciliation: string;
  open_exposure: string | null;
  next_action: string;
  warnings: string[];
  paper: { connected: boolean; reason: string | null; cash: string | null };
  counts: { experiments: number; versions: number; mandates: number };
};

export function OverviewBoard() {
  const { data, error, reload } = useOperating<Overview>("overview");
  if (error) {
    return (
      <AppShell current="/" title="Overview" mode="Command / disconnected">
        <p className="text-loss">Overview failed to load: {error}</p>
        <button type="button" className="rounded-md border border-gold px-3 py-2 text-sm text-gold" onClick={reload}>
          Retry
        </button>
      </AppShell>
    );
  }
  if (!data) {
    return (
      <AppShell current="/" title="Overview" mode="Command / disconnected">
        <p className="text-mute">Loading workspace…</p>
      </AppShell>
    );
  }

  return (
    <AppShell current="/" title="Overview" mode={`Command / ${data.execution_mode}`}>
      <section className="rounded-xl border border-line bg-panel p-5">
        <p className="text-sm text-gold">{data.paper.connected ? "Paper account connected" : "Paper account disconnected"}</p>
        <dl className="mt-4 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          <Item label="Workspace" value={data.workspace} />
          <Item label="Account alias" value={data.account_alias || "None"} />
          <Item label="Execution mode" value={data.execution_mode} />
          <Item label="Market source" value={data.market_source} />
          <Item label="Deployment color" value={data.deployment_color} />
          <Item label="Worker heartbeat" value={data.worker_heartbeat || "Missing"} />
          <Item label="Reconciliation" value={data.reconciliation} />
          <Item label="Open exposure" value={data.open_exposure || "Unknown"} />
        </dl>
        {data.paper.cash ? null : <p className="mt-4 text-sm text-mute">No paper balances are shown while the account is disconnected.</p>}
      </section>
      <section className="rounded-xl border border-line bg-panel p-5">
        <h2 className="text-sm font-semibold">Next action</h2>
        <p className="mt-2 text-sm">{data.next_action}</p>
        <p className="mt-2 text-sm text-mute">
          Saved experiments {data.counts.experiments}. Versions {data.counts.versions}. Mandates {data.counts.mandates}.
        </p>
        <div className="mt-4 flex flex-wrap gap-3 text-sm">
          <Link className="text-gold" href="/labs">Open Terminal</Link>
          <Link className="text-gold" href="/labs/research">
            Open Labs research
          </Link>
          <Link className="text-gold" href="/onboarding">
            Onboarding
          </Link>
          <Link className="text-gold" href="/command">
            Command Paper
          </Link>
        </div>
      </section>
      {data.warnings.map((warning) => (
        <p key={warning} className="text-sm text-gold">
          {warning}
        </p>
      ))}
    </AppShell>
  );
}

function Item({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <dt className="font-mono text-xs text-mute">{label}</dt>
      <dd className="text-sm">{value}</dd>
    </div>
  );
}
