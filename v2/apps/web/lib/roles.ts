import type { LabEvent } from "./types";

export const LABS_ROLES = [
  "Market scanner",
  "Researcher",
  "Backtester",
  "Portfolio manager",
  "Risk monitor",
  "Journal",
] as const;

export type LabsRole = (typeof LABS_ROLES)[number];

export function roleForEvent(event: LabEvent | null | undefined): LabsRole | null {
  if (!event) return null;
  if (event.kind === "observation" || event.kind === "book_opened") return "Market scanner";
  if (event.kind === "decision") return event.outcome === "rejected" ? "Risk monitor" : "Portfolio manager";
  if (event.kind === "fill" || event.kind === "order_expired") return "Journal";
  return null;
}

export function latestSequenceForRole(events: LabEvent[], cursor: number, role: LabsRole): number | null {
  const visible = events.filter((event) => event.sequence <= cursor);
  for (let index = visible.length - 1; index >= 0; index -= 1) {
    if (roleForEvent(visible[index]) === role) return visible[index].sequence;
  }
  return null;
}

export function roleStatus(role: LabsRole, event: LabEvent | null | undefined, decisionOutcome: string | undefined): string {
  if (!event) return "Idle · no event yet";
  const active = roleForEvent(event);
  if (role === "Market scanner") return event.kind === "observation" ? "Quote recorded" : "Watching recorded quotes";
  if (role === "Researcher") return "No replay data";
  if (role === "Backtester") return "No replay data";
  if (role === "Portfolio manager") return event.kind === "decision" ? `Decision ${decisionOutcome || "recorded"}` : "Waiting on next decision";
  if (role === "Risk monitor") return decisionOutcome === "rejected" ? "Rejected intent" : "Watching recorded limits";
  if (role === "Journal") return active === "Journal" ? `Event logged · ${event.kind}` : "Waiting on next record";
  return "Idle";
}

export function stageFor(event?: LabEvent | null) {
  switch (roleForEvent(event)) {
    case "Market scanner": return "Scan";
    case "Portfolio manager": return "Decide";
    case "Risk monitor": return "Validate";
    case "Journal": return "Record";
    default: return null;
  }
}

export function blocked(event?: LabEvent | null) {
  return event?.outcome === "rejected" || event?.kind === "order_expired";
}
