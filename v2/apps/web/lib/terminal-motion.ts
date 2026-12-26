import type { LabEvent } from "./types";

export function canSignal(healthy: boolean, following: boolean, playing: boolean, reduced: boolean) {
  return healthy && (following || playing) && !reduced;
}

export type Watermark = { scope: string; sequence: number };
export function advance(previous: Watermark | null, scope: string, events: LabEvent[], enabled: boolean) {
  if (!enabled) return { mark: null, cue: undefined };
  const floor = previous?.scope === scope ? previous.sequence : undefined;
  let sequence = floor ?? -1;
  let cue: LabEvent | undefined;
  for (const event of events) {
    sequence = Math.max(sequence, event.sequence);
    if (floor === undefined || event.sequence <= floor || event.stale || event.missing_book) continue;
    // Prefer a decision or outcome over trailing quotes in the same poll.
    const priority = event.kind === "observation" ? 0 : 1;
    const prior = cue?.kind === "observation" ? 0 : 1;
    if (!cue || priority > prior || (priority === prior && event.sequence > cue.sequence)) cue = event;
  }
  return { mark: { scope, sequence }, cue };
}
