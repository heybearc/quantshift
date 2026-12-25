"use client";

import Link from "next/link";
import { LabsAtom } from "./labs-atom";
import { LabsEnginePanel } from "./labs-engine-panel";
import { LabsReplayBar } from "./labs-replay-bar";
import { LabsShell } from "./labs-shell";
import { useLabsSession } from "./labs-session";
import { eventsThrough, fillsThrough, lastDecision } from "@/lib/replay";
import { formatPrice, formatSignedUsd, formatUsd } from "@/lib/ledger";
import { LABS_ROLES, latestSequenceForRole, roleForEvent, roleStatus } from "@/lib/roles";

function stageFor(kind: string | undefined): "Scan" | "Decide" | "Record" | null {
  if (kind === "observation") return "Scan";
  if (kind === "decision") return "Decide";
  if (kind === "fill") return "Record";
  if (kind === "book_opened") return "Scan";
  return null;
}

export function LabsTerminal() {
  const { bundle, run, cursor, playing, ledger, hrefFor, setCursor, reduceMotion } = useLabsSession();
  if (!bundle || !run || !ledger) return <p className="p-6 text-mute">Loading simulation…</p>;

  const visible = eventsThrough(run, cursor);
  const decision = lastDecision(run, cursor);
  const fills = fillsThrough(run, cursor);
  const activeStage = stageFor(ledger.lastEvent?.kind);
  const activeRole = roleForEvent(ledger.lastEvent);
  const motionOn =
    playing && !reduceMotion && ledger.equityStatus !== "stale" && ledger.equityStatus !== "unavailable";
  const position = ledger.positions[0];
  const curvePoints = ledger.curve.filter((point) => point.equity !== null);

  return (
    <LabsShell current="/labs">
      <div className="mt-5">
        <LabsReplayBar />
      </div>

      <section className="mt-5 grid gap-4 xl:grid-cols-[220px_minmax(0,1fr)_280px]">
        <aside className="rounded-xl border border-line bg-panel p-4">
          <h2 className="mb-3 text-sm font-semibold">Roles</h2>
          {LABS_ROLES.map((role) => {
            const sequence = latestSequenceForRole(run.events, cursor, role);
            const active = activeRole === role;
            return (
              <button
                key={role}
                type="button"
                className={`mb-1 w-full rounded-md border border-transparent px-2 py-2 text-left text-sm last:mb-0 ${
                  active ? "labs-role-active border-gold/40 text-gold" : ""
                }`}
                aria-pressed={active}
                onClick={() => {
                  if (sequence !== null) setCursor(sequence);
                }}
              >
                <p>{role}</p>
                <p className="text-xs text-mute">{roleStatus(role, ledger.lastEvent, decision?.outcome)}</p>
                <p className="font-mono text-[11px] text-mute">
                  {sequence === null ? "No recorded event" : `Latest event ${sequence}`}
                </p>
              </button>
            );
          })}
        </aside>

        <section className="space-y-4">
          <div className="rounded-xl border border-line bg-panel p-4">
            <div className="grid items-center gap-4 lg:grid-cols-[1fr_auto_1fr]">
              <p className="font-mono text-xs uppercase tracking-[0.14em] text-gold">Scan → Research → Decide → Validate → Record</p>
              <LabsAtom active={motionOn} compact pulseKey={cursor} />
              <p className="text-right font-mono text-xs text-mute">{activeStage ? `Active stage ${activeStage}` : "Idle"}</p>
            </div>
            <div className="mt-4 grid gap-3 sm:grid-cols-2 xl:grid-cols-5">
              <Metric href={hrefFor("/labs/journal")} label="Equity" value={formatUsd(ledger.equity)} testId="ledger-equity" />
              <Metric href={hrefFor("/labs/journal")} label="Net" value={formatSignedUsd(ledger.net)} tone={Number(ledger.net) < 0 ? "loss" : "gain"} testId="ledger-net" />
              <Metric href={hrefFor("/labs/journal")} label="Cash" value={formatUsd(ledger.cash)} testId="ledger-cash" />
              <Metric
                href={hrefFor("/labs/journal")}
                label="Open position"
                value={position ? `${position.quantity} × ${formatPrice(position.mark)} = ${formatUsd(position.value)}` : "Flat"}
                testId="ledger-position"
              />
              <Metric href={hrefFor("/labs/journal")} label="Fees" value={formatUsd(ledger.fees)} testId="ledger-fees" />
            </div>
            <p className="mt-3 text-sm text-mute">
              Last decision: {decision ? `${decision.action} · ${decision.outcome} · ${decision.reason}` : "none yet"}
            </p>
            {ledger.warnings.map((warning) => (
              <p key={warning} className="mt-2 text-sm text-gold">
                {warning}
              </p>
            ))}
          </div>

          <div className="rounded-xl border border-line bg-panel p-4">
            <h2 className="mb-3 text-sm font-semibold">Session trace (Equity)</h2>
            {curvePoints.length === 0 ? (
              <p className="text-sm text-mute">No marked equity at this cursor.</p>
            ) : (
              <EquityChart points={curvePoints.map((point) => Number(point.equity))} />
            )}
            <p className="mt-2 font-mono text-xs text-mute">Cursor-scoped marks only. Later events are hidden.</p>
            <LabsEnginePanel />
          </div>
        </section>

        <aside className="rounded-xl border border-line bg-panel p-4">
          <h2 className="mb-3 text-sm font-semibold">Decision feed</h2>
          <div className="space-y-3">
            {visible
              .filter((event) => event.kind === "decision" || event.kind === "fill" || event.kind === "observation" || event.kind === "order_expired")
              .map((event) => (
                <article key={event.sequence} className="border-b border-line pb-2 text-sm last:border-0">
                  <p className="font-mono text-xs text-mute">{event.clock || event.event_time || "—"} UTC</p>
                  <p className="font-medium">
                    {event.kind} {event.action || event.side || ""} · {event.outcome || event.price || event.bid || ""}
                  </p>
                  <p className="text-xs text-mute">{event.reason || event.symbol}</p>
                  {event.next_review ? <p className="text-xs text-gold">{event.next_review}</p> : null}
                </article>
              ))}
          </div>
        </aside>
      </section>

      <section className="mt-4 overflow-x-auto rounded-xl border border-line bg-panel p-4">
        <h2 className="mb-2 text-sm font-semibold">Trade log</h2>
        {fills.length === 0 ? (
          <p className="text-sm text-mute">No fills at this cursor.</p>
        ) : (
          <table className="w-full text-left font-mono text-xs">
            <thead className="text-mute">
              <tr>
                <th className="py-1">Event</th>
                <th>Side</th>
                <th>Qty</th>
                <th>Price</th>
                <th>Fee</th>
                <th>Cash</th>
              </tr>
            </thead>
            <tbody>
              {fills.map((fill) => (
                <tr key={fill.sequence} className="border-t border-line">
                  <td className="py-2">{fill.sequence}</td>
                  <td>{fill.side}</td>
                  <td>{fill.quantity}</td>
                  <td>{fill.price}</td>
                  <td>{fill.fee}</td>
                  <td>{fill.cash}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>

      <section className="mt-4 rounded-xl border border-line bg-panel p-4">
        <h2 className="mb-2 text-sm font-semibold">Evidence</h2>
        <p className="text-sm text-mute">
          Candidate {bundle.candidate.id} remains {bundle.candidate.status}. Command eligible: {String(bundle.candidate.eligibleForCommand)}.
          Ranking does not confer authority.
        </p>
        {cursor === (run.events.at(-1)?.sequence ?? 0) ? (
          <p className="mt-2 font-mono text-xs text-mute">
            Run score net {run.score.net} after the last event. Earlier cursors do not show this result.
          </p>
        ) : (
          <p className="mt-2 text-sm text-mute">Future results stay hidden until the cursor reaches them.</p>
        )}
        <p className="mt-2 text-sm">
          <Link className="text-gold" href={hrefFor("/labs/observe")}>
            Open Observation
          </Link>
        </p>
      </section>
    </LabsShell>
  );
}

function Metric({
  href,
  label,
  value,
  tone,
  testId,
}: {
  href: string;
  label: string;
  value: string;
  tone?: "gain" | "loss";
  testId: string;
}) {
  return (
    <Link href={href} className="rounded-lg border border-line px-3 py-2 hover:border-gold">
      <p className="text-xs uppercase tracking-[0.12em] text-mute">{label}</p>
      <p data-testid={testId} className={`mt-1 font-semibold tabular-nums ${tone === "loss" ? "text-loss" : tone === "gain" ? "text-gain" : ""}`}>
        {value}
      </p>
    </Link>
  );
}

function EquityChart({ points }: { points: number[] }) {
  const width = 640;
  const height = 140;
  const min = Math.min(...points);
  const max = Math.max(...points);
  const span = Math.max(max - min, 1);
  const coords = points
    .map((value, index) => {
      const x = points.length === 1 ? 0 : (index / (points.length - 1)) * width;
      const y = height - ((value - min) / span) * (height - 16) - 8;
      return `${x},${y}`;
    })
    .join(" ");
  return (
    <svg viewBox={`0 0 ${width} ${height}`} className="h-36 w-full" role="img" aria-label="Cursor-scoped equity curve">
      <polyline fill="none" stroke="#FFCE62" strokeWidth="2" points={coords} />
    </svg>
  );
}
