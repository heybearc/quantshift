"use client";

import { useState } from "react";
import { AppShell } from "./app-shell";
import { operatingWrite, useOperating } from "@/lib/use-operating";

type Version = {
  id: string;
  status: string;
  version_hash: string;
  author: string;
  approval: { decision: string; reviewer: string; reasons: string } | null;
};

export function OperatingGovernanceBoard({
  title,
  path,
  versionId,
}: {
  title: string;
  path: string;
  versionId?: string;
}) {
  const { data, error } = useOperating<{ versions: Version[] }>("governance");
  const [message, setMessage] = useState<string | null>(null);
  const selected = versionId ? data?.versions.find((item) => item.id === versionId) : undefined;

  async function review(decision: "approve" | "reject") {
    if (!versionId) return;
    const result = await operatingWrite("review", { version_id: versionId, decision, reasons: "Independent review" });
    setMessage(result.allowed === false ? result.reason : `Recorded ${decision}`);
  }

  if (error) return <p className="p-6 text-loss">Governance records failed to load: {error}</p>;
  if (!data) return <p className="p-6 text-mute">Loading governance records…</p>;

  return (
    <AppShell current={path} title={title} mode="Governance / independent review">
      <section className="rounded-xl border border-line bg-panel p-5">
        <p className="text-sm text-mute">A researcher cannot approve their own work. Rank does not grant a mandate.</p>
        {versionId && !selected ? <p className="mt-3 text-sm text-loss">No authorized version {versionId} in this workspace.</p> : null}
        {selected ? (
          <div className="mt-3 space-y-2 text-sm">
            <p>
              Version {selected.id} is {selected.status}. Hash {selected.version_hash}. Author {selected.author}.
            </p>
            <p className="text-mute">{selected.approval ? `${selected.approval.decision} by ${selected.approval.reviewer}: ${selected.approval.reasons}` : "No independent decision yet."}</p>
            <div className="flex gap-3">
              <button type="button" className="rounded-md border border-gold px-3 py-2 text-gold" onClick={() => void review("approve")}>
                Approve exact version
              </button>
              <button type="button" className="rounded-md border border-line px-3 py-2" onClick={() => void review("reject")}>
                Return with reasons
              </button>
            </div>
          </div>
        ) : null}
        {message ? <p className="mt-3 text-sm text-gold">{message}</p> : null}
      </section>
      <section className="rounded-xl border border-line bg-panel p-5">
        <h2 className="text-sm font-semibold">Versions</h2>
        {data.versions.length === 0 ? (
          <p className="mt-2 text-sm text-mute">No submitted evidence in this workspace.</p>
        ) : (
          <ul className="mt-2 space-y-2 text-sm">
            {data.versions.map((item) => (
              <li key={item.id}>
                <a className="text-gold" href={`/labs/candidates/${item.id}`}>
                  {item.id}
                </a>{" "}
                · {item.status}
              </li>
            ))}
          </ul>
        )}
      </section>
    </AppShell>
  );
}
