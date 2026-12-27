"use client";

import { AppShell } from "./app-shell";
import { useOperating } from "@/lib/use-operating";

type CommandPayload = {
  paper: {
    connected: boolean;
    reason: string | null;
    cash: string | null;
    last_sync?: string;
    reconciliation?: string;
    differences?: string[];
    positions: Array<{ symbol: string; quantity: string }>;
    open_orders: Array<{ client_id: string; symbol: string; side: string; status: string }>;
    environment: string;
    account_alias: string | null;
  };
  mandates: Array<{ id: string; state: string; version_id: string; expires_at: string; live_capital: string }>;
  intents: Array<{ id: string; status: string; manufactured: boolean }>;
  gates: { gates: Record<string, boolean> };
};

export function OperatingCommandBoard({ title, path }: { title: string; path: string }) {
  const { data, error, reload } = useOperating<CommandPayload>("command");
  if (error) {
    return (
      <AppShell current={path} title={title} mode="Command Paper / disconnected">
        <p className="text-loss">Command records failed to load: {error}</p>
        <button type="button" className="rounded-md border border-gold px-3 py-2 text-sm text-gold" onClick={reload}>
          Retry
        </button>
      </AppShell>
    );
  }
  if (!data) {
    return (
      <AppShell current={path} title={title} mode="Command Paper / disconnected">
        <p className="text-mute">Loading Command Paper…</p>
      </AppShell>
    );
  }

  return (
    <AppShell current={path} title={title} mode={data.paper.connected ? "Command Paper / read-only" : "Command Paper / disconnected"}>
      <section className="rounded-xl border border-line bg-panel p-5">
        <p className="text-sm text-gold">{data.paper.connected ? "Paper account connected" : "Paper account disconnected"}</p>
        <p className="mt-2 text-sm">
          Environment {data.paper.environment}. Alias {data.paper.account_alias || "none"}. Paper-order gate{" "}
          {data.gates.gates.paper_orders ? "enabled" : "disabled"}. Real capital stays off.
        </p>
        {data.paper.connected ? (
          <div className="mt-3 space-y-2 text-sm">
            <p>Cash {data.paper.cash} USD · Positions {data.paper.positions.length} · Open orders {data.paper.open_orders.length}</p>
            <p className="text-mute">Read-only snapshot · {data.paper.last_sync}</p>
            <p className={data.paper.reconciliation === "matched" ? "text-gain" : "text-gold"}>
              Reconciliation {data.paper.reconciliation} {data.paper.differences?.join(", ")}
            </p>
            {data.paper.positions.map(p => <p key={p.symbol}>{p.symbol} · {p.quantity} units</p>)}
            {data.paper.open_orders.map(o => <p key={o.client_id}>{o.symbol} · {o.side} · {o.status}</p>)}
          </div>
        ) : (
          <p className="mt-2 text-sm text-mute">Setup stays gated. No example balances or manufactured fills are shown.</p>
        )}
        <button className="mt-3 text-sm text-gold" onClick={reload}>Refresh saved snapshot</button>
      </section>
      <section className="rounded-xl border border-line bg-panel p-5">
        <h2 className="text-sm font-semibold">Mandates</h2>
        {data.mandates.length === 0 ? (
          <p className="mt-2 text-sm text-mute">No paper mandate is active.</p>
        ) : (
          <ul className="mt-2 space-y-2 text-sm">
            {data.mandates.map((item) => (
              <li key={item.id}>
                {item.id} · {item.state} · version {item.version_id} · expires {item.expires_at} · live capital {item.live_capital}
              </li>
            ))}
          </ul>
        )}
      </section>
      <section className="rounded-xl border border-line bg-panel p-5">
        <h2 className="text-sm font-semibold">Intents and holds</h2>
        {data.intents.length === 0 ? (
          <p className="mt-2 text-sm text-mute">No persisted intents. Dispatch stays denied while gates are off.</p>
        ) : (
          <ul className="mt-2 space-y-2 text-sm">
            {data.intents.map((item) => (
              <li key={item.id}>
                {item.id} · {item.status} · manufactured {String(item.manufactured)}
              </li>
            ))}
          </ul>
        )}
      </section>
    </AppShell>
  );
}
