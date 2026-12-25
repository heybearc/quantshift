"use client";

import { LabsAtom } from "./labs-atom";
import { LabsReplayBar } from "./labs-replay-bar";
import { LabsShell } from "./labs-shell";
import { useLabsSession } from "./labs-session";
import { formatPrice, formatSignedUsd, formatUsd } from "@/lib/ledger";

function currentEventLabel(kind: string | undefined, event: { side?: string; quantity?: string; symbol?: string; price?: string; action?: string; outcome?: string; bid?: string | null } | null) {
  if (!event || !kind) return "No event at this cursor";
  if (kind === "fill") return `${event.side === "sell" ? "Sell" : "Buy"} filled ${event.quantity} ${event.symbol} at ${formatUsd(event.price)}`;
  if (kind === "decision") return `${event.action} · ${event.outcome}`;
  if (kind === "observation") return `Quote ${event.symbol} bid ${event.bid}`;
  if (kind === "book_opened") return "Book opened";
  return kind;
}

export function LabsObservation() {
  const { ledger, playing, cursor, reduceMotion } = useLabsSession();
  if (!ledger) return <p className="p-6 text-mute">Loading simulation…</p>;
  const position = ledger.positions[0];
  const motionOn =
    playing && !reduceMotion && ledger.equityStatus !== "stale" && ledger.equityStatus !== "unavailable";

  return (
    <LabsShell current="/labs/observe" observation>
      <section className="mt-6 grid items-center gap-8 lg:grid-cols-[minmax(0,1fr)_280px]">
        <div>
          <p className="text-xs uppercase tracking-[0.18em] text-mute">Equity</p>
          <p className="mt-2 text-6xl font-semibold tabular-nums md:text-7xl" data-testid="observe-equity">
            {formatUsd(ledger.equity)}
          </p>
          <p className="mt-4 text-xs uppercase tracking-[0.18em] text-mute">Net</p>
          <p className={`text-4xl font-semibold tabular-nums ${Number(ledger.net) < 0 ? "text-loss" : "text-gain"}`} data-testid="observe-net">
            {formatSignedUsd(ledger.net)}
          </p>
        </div>
        <div className="text-center">
          <LabsAtom active={motionOn} pulseKey={cursor} />
          <p className="mt-4 text-xs uppercase tracking-[0.18em] text-mute">Current event</p>
          <p className="mt-2 text-lg">{currentEventLabel(ledger.lastEvent?.kind, ledger.lastEvent)}</p>
        </div>
      </section>

      <section className="mt-8 grid gap-4 border-y border-line py-4 sm:grid-cols-3">
        <div>
          <p className="text-xs uppercase tracking-[0.14em] text-mute">Cash</p>
          <p className="mt-1 font-mono text-xl">{formatUsd(ledger.cash)}</p>
        </div>
        <div>
          <p className="text-xs uppercase tracking-[0.14em] text-mute">Position</p>
          <p className="mt-1 font-mono text-xl">
            {position ? `${position.quantity} × ${formatPrice(position.mark)} = ${formatUsd(position.value)}` : "Flat"}
          </p>
        </div>
        <div>
          <p className="text-xs uppercase tracking-[0.14em] text-mute">Fees</p>
          <p className="mt-1 font-mono text-xl">{formatUsd(ledger.fees)}</p>
        </div>
      </section>

      {ledger.warnings.length > 0 ? (
        <section className="mt-4 rounded-xl border border-gold/40 bg-panel p-4">
          <h2 className="text-sm font-semibold text-gold">Critical warnings</h2>
          {ledger.warnings.map((warning) => (
            <p key={warning} className="mt-2 text-sm">
              {warning}
            </p>
          ))}
        </section>
      ) : (
        <p className="mt-4 text-sm text-mute">No critical warnings at this cursor. Simulation only.</p>
      )}

      <div className="mt-4">
        <LabsReplayBar />
      </div>
    </LabsShell>
  );
}
