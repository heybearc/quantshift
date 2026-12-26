"use client";

import { AppShell } from "./app-shell";
import { useOperating } from "@/lib/use-operating";

type OpsPayload = {
  paper: { connected: boolean; reason: string | null };
  lease: { owner: string; fence: number; heartbeat_at: string; color: string } | null;
  recovery: string;
  gates: { gates: Record<string, boolean> };
  events: Array<{ sequence: number; kind: string; processing_time: string }>;
};

export function OperatingOpsBoard({ title, path }: { title: string; path: string }) {
  const { data, error } = useOperating<OpsPayload>("ops");
  if (error) return <p className="p-6 text-loss">Operations telemetry failed to load: {error}</p>;
  if (!data) return <p className="p-6 text-mute">Loading operations…</p>;

  return (
    <AppShell current={path} title={title} mode="Ops / read-only">
      <section className="rounded-xl border border-line bg-panel p-5">
        <p className="text-sm">Broker connectivity: {data.paper.connected ? "paper connected" : data.paper.reason}</p>
        <p className="mt-2 text-sm">
          Worker {data.lease ? `${data.lease.owner} fence ${data.lease.fence} at ${data.lease.heartbeat_at}` : "no lease"}.
        </p>
        <p className="mt-2 text-sm text-mute">{data.recovery}</p>
        <p className="mt-2 text-sm text-mute">Unattended pilot gate {data.gates.gates.unattended_pilot ? "enabled" : "disabled"}.</p>
      </section>
      <section className="rounded-xl border border-line bg-panel p-5">
        <h2 className="text-sm font-semibold">Recent events</h2>
        {data.events.length === 0 ? (
          <p className="mt-2 text-sm text-mute">No operating events yet.</p>
        ) : (
          <ul className="mt-2 space-y-1 font-mono text-xs">
            {data.events.map((event) => (
              <li key={event.sequence}>
                {event.sequence} · {event.kind} · {event.processing_time}
              </li>
            ))}
          </ul>
        )}
      </section>
    </AppShell>
  );
}
