"use client";

import { useState } from "react";
import Link from "next/link";
import { AppShell } from "./app-shell";
import { operatingWrite, useOperating } from "@/lib/use-operating";

type LabsPayload = {
  hypotheses: Array<{ id: string; title: string; question: string; status: string }>;
  versions: Array<{ id: string; version_hash: string; status: string }>;
  experiments: Array<{ id: string; version_id: string; output_hash: string; held_out: boolean; authority_granted: boolean }>;
};

export function OperatingLabsBoard({
  title,
  path,
  focus,
}: {
  title: string;
  path: string;
  focus: "research" | "experiments" | "compare" | "costs" | "leaderboard" | "arena" | "moonshot" | "agents" | "settings" | "portfolios";
}) {
  const { data, error } = useOperating<LabsPayload>("labs");
  const arena = useOperating<{ research_only: boolean; paid_calls: boolean; reason: string | null }>("arena");
  const [message, setMessage] = useState<string | null>(null);

  async function saveHypothesis() {
    const saved = await operatingWrite("save_hypothesis", {
      title: "Observed opportunity",
      question: "Does the held-out comparison survive fees and spread?",
    });
    setMessage(`Saved hypothesis ${saved.id}`);
  }

  async function freezeAndRun() {
    const version = await operatingWrite("freeze_version", { strategy: "held-out-momentum" });
    const experiment = await operatingWrite("run_experiment", { version_id: version.id });
    await operatingWrite("submit_evidence", { version_id: version.id, experiment_id: experiment.id });
    setMessage(`Frozen ${version.id} hash ${version.version_hash.slice(0, 12)} and submitted evidence.`);
  }

  if (error) return <p className="p-6 text-loss">Labs records failed to load: {error}</p>;
  if (!data) return <p className="p-6 text-mute">Loading Labs records…</p>;

  return (
    <AppShell current={path} title={title} mode="Labs / research only">
      <section className="rounded-xl border border-line bg-panel p-5">
        <p className="text-sm text-mute">Labs has no broker or order path. Ranking cannot confer authority.</p>
        {focus === "arena" || focus === "moonshot" ? (
          <p className="mt-2 text-sm text-gold">
            {focus === "arena" ? "Arena stays research-only." : "Moonshot stays isolated research."} Paid calls {String(arena.data?.paid_calls ?? false)}.
            {arena.data?.reason ? ` ${arena.data.reason}.` : ""}
          </p>
        ) : null}
        {data.hypotheses.length === 0 && data.experiments.length === 0 ? (
          <p className="mt-3 text-sm">No saved runs in this workspace.</p>
        ) : null}
        <div className="mt-4 flex flex-wrap gap-3">
          <button type="button" className="rounded-md border border-gold px-3 py-2 text-sm text-gold" onClick={() => void saveHypothesis()}>
            Save hypothesis
          </button>
          <button type="button" className="rounded-md border border-line px-3 py-2 text-sm" onClick={() => void freezeAndRun()}>
            Freeze, compare, submit
          </button>
        </div>
        {message ? <p className="mt-3 text-sm text-gain">{message}</p> : null}
      </section>
      <RecordList title="Hypotheses" rows={data.hypotheses.map((item) => `${item.id} · ${item.title} · ${item.status}`)} empty="No hypotheses yet." />
      <RecordList
        title="Frozen versions"
        rows={data.versions.map((item) => `${item.id} · ${item.status} · ${item.version_hash.slice(0, 16)}`)}
        empty="No frozen versions yet."
        hrefFor={(row) => `/labs/candidates/${row.split(" · ")[0]}`}
      />
      <RecordList
        title="Experiments"
        rows={data.experiments.map(
          (item) => `${item.id} · ${item.version_id} · held-out ${String(item.held_out)} · authority ${String(item.authority_granted)}`,
        )}
        empty="No experiments yet."
      />
      {focus === "settings" ? <p className="text-sm text-mute">Research ceilings stay outside the model. Paid services remain gated.</p> : null}
      {focus === "agents" ? <p className="text-sm text-mute">Role health comes from attributable worker events, not scripted actors.</p> : null}
    </AppShell>
  );
}

function RecordList({
  title,
  rows,
  empty,
  hrefFor,
}: {
  title: string;
  rows: string[];
  empty: string;
  hrefFor?: (row: string) => string;
}) {
  return (
    <section className="rounded-xl border border-line bg-panel p-5">
      <h2 className="text-sm font-semibold">{title}</h2>
      {rows.length === 0 ? (
        <p className="mt-2 text-sm text-mute">{empty}</p>
      ) : (
        <ul className="mt-2 space-y-2 text-sm">
          {rows.map((row) => (
            <li key={row}>
              {hrefFor ? (
                <Link className="text-gold" href={hrefFor(row)}>
                  {row}
                </Link>
              ) : (
                row
              )}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
