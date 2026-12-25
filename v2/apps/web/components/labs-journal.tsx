"use client";

import { LabsReplayBar } from "./labs-replay-bar";
import { LabsShell } from "./labs-shell";
import { useLabsSession } from "./labs-session";
import { formatPrice, formatSignedUsd, formatUsd, reconcileLabel } from "@/lib/ledger";

export function LabsJournal() {
  const { ledger } = useLabsSession();
  if (!ledger) return <p className="p-6 text-mute">Loading simulation…</p>;
  const position = ledger.positions[0];

  return (
    <LabsShell current="/labs/journal">
      <section className="mt-5 rounded-xl border border-line bg-panel px-4 py-6 text-center">
        <p className="font-mono text-3xl font-semibold tabular-nums md:text-4xl" data-testid="journal-equation">
          {formatUsd(ledger.cash)} + {formatUsd(ledger.holdings)} = {formatUsd(ledger.equity)}
        </p>
        <p className="mt-2 text-xs uppercase tracking-[0.16em] text-mute">Cash + position value = equity</p>
        <p className="mt-4 font-mono text-sm">
          Fees {formatUsd(ledger.fees)} · Net P&L <span className={Number(ledger.net) < 0 ? "text-loss" : "text-gain"}>{formatSignedUsd(ledger.net)}</span>
        </p>
        <p className="mt-2 text-sm text-mute">
          Realized {formatSignedUsd(ledger.realized)} · Unrealized {formatSignedUsd(ledger.unrealized)} · {reconcileLabel(ledger)}
        </p>
      </section>

      <section className="mt-4 grid gap-4 lg:grid-cols-[minmax(0,1fr)_280px]">
        <div className="overflow-x-auto rounded-xl border border-line bg-panel p-4">
          <h1 className="mb-3 text-sm font-semibold">Journal / Ledger</h1>
          <table className="w-full text-left font-mono text-xs">
            <thead className="text-mute">
              <tr>
                <th className="py-1">Event</th>
                <th>Time (UTC)</th>
                <th>Action</th>
                <th>Cash change</th>
                <th>Balance</th>
              </tr>
            </thead>
            <tbody>
              {ledger.rows.map((row) => (
                <tr key={row.sequence} className="border-t border-line">
                  <td className="py-2">{String(row.sequence).padStart(2, "0")}</td>
                  <td>{row.clock}</td>
                  <td>{row.action}</td>
                  <td>{formatSignedUsd(row.cashChange)}</td>
                  <td>{formatUsd(row.cash)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <aside className="rounded-xl border border-line bg-panel p-4">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="text-sm font-semibold">Position {position ? `— ${position.symbol}` : ""}</h2>
            <span className="rounded-md border border-line px-2 py-1 text-xs text-gain">{reconcileLabel(ledger)}</span>
          </div>
          {position ? (
            <dl className="space-y-2 text-sm">
              <Row label="Quantity" value={position.quantity} />
              <Row label="Fill price" value={formatPrice(position.entry)} />
              <Row label="Mark" value={formatPrice(position.mark)} />
              <Row label="Position value" value={formatUsd(position.value)} />
              <Row label="Fees (total)" value={formatUsd(ledger.fees)} />
              <Row label="Mark status" value={position.markStatus} />
            </dl>
          ) : (
            <p className="text-sm text-mute">No open position at this cursor.</p>
          )}
        </aside>
      </section>

      <div className="mt-4">
        <LabsReplayBar />
      </div>
    </LabsShell>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex justify-between gap-3 border-b border-line py-1">
      <dt className="text-mute">{label}</dt>
      <dd className="font-mono">{value}</dd>
    </div>
  );
}
