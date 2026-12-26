"use client";

import { AppShell } from "./app-shell";
import { useOperating } from "@/lib/use-operating";

type JournalPayload = {
  entries: Array<{ id: string; status: string; client_order_id: string; fills: unknown[] }>;
  events: Array<{ sequence: number; kind: string; event_time: string }>;
  replay_orders: boolean;
};

export function OperatingJournalBoard({ title, path }: { title: string; path: string }) {
  const { data, error } = useOperating<JournalPayload>("journal");
  if (error) return <p className="p-6 text-loss">Journal failed to load: {error}</p>;
  if (!data) return <p className="p-6 text-mute">Loading journal…</p>;

  return (
    <AppShell current={path} title={title} mode="Journal / attributable events">
      <section className="rounded-xl border border-line bg-panel p-5">
        <p className="text-sm text-mute">Replay cannot submit or replay orders. Order replay is {String(data.replay_orders)}.</p>
        {data.entries.length === 0 ? <p className="mt-2 text-sm">No broker journal entries. Paper account is disconnected or unused.</p> : null}
        <ul className="mt-3 space-y-2 text-sm">
          {data.entries.map((entry) => (
            <li key={entry.id}>
              {entry.id} · {entry.client_order_id} · {entry.status} · fills {entry.fills.length}
            </li>
          ))}
        </ul>
      </section>
      <section className="rounded-xl border border-line bg-panel p-5">
        <h2 className="text-sm font-semibold">Event trail</h2>
        {data.events.length === 0 ? (
          <p className="mt-2 text-sm text-mute">No events in this workspace.</p>
        ) : (
          <ul className="mt-2 space-y-1 font-mono text-xs">
            {data.events.map((event) => (
              <li key={event.sequence}>
                {event.sequence} · {event.kind} · {event.event_time}
              </li>
            ))}
          </ul>
        )}
      </section>
    </AppShell>
  );
}
