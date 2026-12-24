import { LabEvent, LabRun } from "./types";

export function eventsThrough(run: LabRun, cursor: number): LabEvent[] {
  return run.events.filter((event) => event.sequence <= cursor);
}

export function cashAt(run: LabRun, cursor: number): string {
  const seen = eventsThrough(run, cursor);
  for (let i = seen.length - 1; i >= 0; i -= 1) {
    if (seen[i].cash) return seen[i].cash as string;
  }
  return "10000.00";
}

export function lastDecision(run: LabRun, cursor: number): LabEvent | undefined {
  return [...eventsThrough(run, cursor)].reverse().find((event) => event.kind === "decision");
}

export function fillsThrough(run: LabRun, cursor: number): LabEvent[] {
  return eventsThrough(run, cursor).filter((event) => event.kind === "fill");
}
