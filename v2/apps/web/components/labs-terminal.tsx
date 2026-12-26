"use client";

import { Radar, Microscope, History, BriefcaseBusiness, ShieldCheck, BookOpen, CircleAlert } from "lucide-react";
import { useTerminalSignal } from "./use-terminal-signal";
import Link from "next/link";
import { LabsAtom } from "./labs-atom";
import { LabsEnginePanel } from "./labs-engine-panel";
import { LabsReplayBar } from "./labs-replay-bar";
import { LabsShell } from "./labs-shell";
import { useLabsSession } from "./labs-session";
import { eventsThrough, fillsThrough, lastDecision } from "@/lib/replay";
import { formatPrice, formatSignedUsd, formatUsd } from "@/lib/ledger";
import { blocked, stageFor, LABS_ROLES, latestSequenceForRole, roleForEvent, roleStatus } from "@/lib/roles";

const icons = [Radar, Microscope, History, BriefcaseBusiness, ShieldCheck, BookOpen];

export function LabsTerminal() {
  const signal = useTerminalSignal();
  const { bundle, run, cursor, ledger, hrefFor, setCursor } = useLabsSession();
  if (!bundle || !run || !ledger) return <p className="p-6 text-mute">Loading simulation…</p>;

  const visible = eventsThrough(run, cursor);
  const decision = lastDecision(run, cursor);
  const fills = fillsThrough(run, cursor);
  const activeStage = stageFor(ledger.lastEvent);
  const activeRole = roleForEvent(ledger.lastEvent);

  const curvePoints = ledger.curve.filter((point) => point.equity !== null);

  return (
    <LabsShell current="/labs">
      <div className="qs-summary mb-3 rounded-lg border border-line bg-panel px-4 py-2">
            <div className="flex flex-wrap items-center gap-x-5 gap-y-1">
              <h1 className="text-lg font-semibold">Terminal</h1>
              <span className="font-mono text-sm text-gold">{run.book_id} · Research</span>
              <Link className="text-sm text-gold" href={hrefFor("/labs/journal")}>Positions · {ledger.positions.length} / Fills · {fills.length} ↗</Link>
            </div>
            <p className={blocked(decision) ? "text-sm text-loss" : "text-sm text-mute"}>
              Last decision: {decision ? `${[decision.action, decision.outcome, decision.reason].filter(Boolean).join(" · ")}` : "none yet"}
            </p>
            {ledger.warnings.map((warning) => (
              <p key={warning} className="mt-2 text-sm text-gold">
                {warning}
              </p>
            ))}
      </div>
      <div>
        <LabsReplayBar />
      </div>

      <section ref={signal} className="qs-console mt-4 grid gap-4">
        <aside className="rounded-xl border border-line bg-panel p-4">
          <h2 className="mb-3 text-sm font-semibold">Roles</h2>
          {LABS_ROLES.map((role, i) => {
            const Icon = icons[i];
            const sequence = latestSequenceForRole(run.events, cursor, role);
            const active = activeRole === role;
            return (
              <button
                key={role}
                data-role={role}
                disabled={sequence === null}
                type="button"
                className={`mb-1 w-full rounded-md border border-transparent px-2 py-2 text-left text-sm last:mb-0 ${
                  active ? "labs-role-active border-gold/40 text-gold" : ""
                }`}
                aria-pressed={active}
                onClick={() => {
                  if (sequence !== null) setCursor(sequence);
                }}
              >
                <span className="flex items-center gap-2 font-medium"><Icon size={16}/>{role}</span>
                <p className="text-xs text-mute">{roleStatus(role, visible.find(e => e.sequence === sequence) ?? ledger.lastEvent, decision?.outcome)}</p>
                <p className="font-mono text-[11px] text-mute">
                  {sequence === null ? "No recorded event" : `Latest event ${sequence}`}
                </p>
              </button>
            );
          })}
        </aside>

        <section className="qs-center space-y-4">
          <div className="qs-hero rounded-xl border border-line bg-panel p-4">
            <div className="qs-path">
              <LabsAtom />
              <ol aria-label="Decision path">
                {["Scan","Research","Decide","Validate","Record"].map(stage => (
                  <li key={stage} data-stage={stage} aria-current={activeStage === stage ? "step" : undefined}>{stage}</li>
                ))}
              </ol>
            </div>
            <div className="qs-metrics mt-4 grid gap-2">
              <Metric href={hrefFor("/labs/journal")} label="Equity" value={formatUsd(ledger.equity)} testId="ledger-equity" />
              <Metric href={hrefFor("/labs/journal")} label="Net" value={formatSignedUsd(ledger.net)} tone={Number(ledger.net) < 0 ? "loss" : "gain"} testId="ledger-net" />
              <Metric href={hrefFor("/labs/journal")} label="Cash" value={formatUsd(ledger.cash)} testId="ledger-cash" />
              <Metric
                href={hrefFor("/labs/journal")}
                label="Open position"
                value={ledger.positions.map(position => `${position.symbol} · ${position.quantity} × ${formatPrice(position.mark)} = ${formatUsd(position.value)}`).join(" / ") || "Flat"}
                testId="ledger-position"
              />
              <Metric href={hrefFor("/labs/journal")} label="Fees" value={formatUsd(ledger.fees)} testId="ledger-fees" />
            </div>
          </div>

          <div className="rounded-xl border border-line bg-panel p-4">
            <h2 className="mb-3 text-sm font-semibold">Session trace (Equity)</h2>
            {curvePoints.length === 0 ? (
              <p className="text-sm text-mute">No marked equity at this cursor.</p>
            ) : (
              <EquityChart points={curvePoints.map((point) => Number(point.equity))} />
            )}
            <p className="mt-2 font-mono text-xs text-mute">Cursor-scoped marks only. Later events are hidden.</p>

          </div>
        </section>

        <aside className="rounded-xl border border-line bg-panel p-4">
          <h2 className="mb-3 text-sm font-semibold">Decision feed</h2>
          <div className="qs-feed">
            {!visible.length && <p className="text-sm text-mute">No events at this cursor.</p>}
            {visible.slice().reverse().map(event => (
              <article key={event.sequence} data-event={event.sequence} data-block={blocked(event)}>
                <button type="button" className="w-full py-3 text-left text-sm" onClick={() => setCursor(event.sequence)}>
                  <span className="block font-mono text-xs text-mute">#{event.sequence} · {event.clock || event.event_time || event.receipt_time || "—"} UTC</span>
                  <span className="block font-medium">
                    {blocked(event) && <CircleAlert className="mr-1 inline" size={15} />}
                    {event.kind === "fill" ? "Research fill" : event.kind.replaceAll("_"," ")} {event.action || event.side} {event.outcome}
                  </span>
                  <span className="block text-xs">{[event.symbol, event.quantity, event.price || event.bid].filter(Boolean).join(" · ")}</span>
                  <span className="block text-xs text-mute">{event.reason || event.decision_id}</span>
                  {event.next_review && <span className="block text-xs text-gold">{event.next_review}</span>}
                </button>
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

      <LabsEnginePanel />
      <section className="mt-4 rounded-xl border border-line bg-panel p-4">
        <h2 className="mb-2 text-sm font-semibold">Evidence</h2>
        <p className="text-sm text-mute">
          No sample candidate is shown on this operating path. Ranking does not confer authority.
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
  const span = max - min || 1;
  const coords = points
    .map((value, index) => {
      const x = points.length === 1 ? 0 : (index / (points.length - 1)) * width;
      const y = max === min ? height / 2 : height - ((value - min) / span) * (height - 16) - 8;
      return `${x},${y}`;
    })
    .join(" ");
  return (
    <figure>
    <figcaption className="mb-2 flex flex-wrap justify-between font-mono text-xs text-mute">
      <span>Low {formatUsd(String(min))}</span><span>High {formatUsd(String(max))}</span>
    </figcaption>
    <svg viewBox={`0 0 ${width} ${height}`} className="w-full overflow-visible" role="img" aria-label="Cursor-scoped equity curve">
      <defs>
        <linearGradient id="equity-fill" x2="0" y2="1">
          <stop stopColor="#ffce62" stopOpacity=".24"/><stop offset="1" stopColor="#ffce62" stopOpacity="0"/>
        </linearGradient>
      </defs>
      {[8,70,132].map(y => <path key={y} d={`M0 ${y}H640`} stroke="#373737" strokeDasharray="4 6"/>)}
      {points.length > 1 && <polygon fill="url(#equity-fill)" points={`0,140 ${coords} 640,140`}/>}
      <circle cx={points.length === 1 ? 0 : width} cy={coords.split(" ").at(-1)?.split(",")[1]} r="4" fill="#ffe093"/>
      <polyline fill="none" stroke="#FFCE62" strokeWidth="2" points={coords} />
    </svg>
    </figure>
  );
}
