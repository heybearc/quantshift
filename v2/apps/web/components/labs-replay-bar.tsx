"use client";

import { useLabsSession } from "./labs-session";

export function LabsReplayBar() {
  const { cursor, maxSeq, playing, setPlaying, setCursor, reset, ledger } = useLabsSession();

  return (
    <div className="flex flex-wrap items-center gap-3 rounded-xl border border-line bg-panel px-4 py-3">
      <button className="rounded-md bg-gold px-3 py-1 text-sm text-[#1c1506]" onClick={() => setPlaying((value) => !value)}>
        {playing ? "Pause" : "Replay"}
      </button>
      <button className="rounded-md border border-line px-3 py-1 text-sm" onClick={reset}>
        Reset
      </button>
      <button className="rounded-md border border-line px-2 py-1 text-sm" onClick={() => setCursor(cursor - 1)} aria-label="Previous event">
        Prev
      </button>
      <button className="rounded-md border border-line px-2 py-1 text-sm" onClick={() => setCursor(cursor + 1)} aria-label="Next event">
        Next
      </button>
      <input
        className="w-56"
        type="range"
        min={0}
        max={maxSeq}
        value={cursor}
        aria-label="Replay cursor"
        onChange={(event) => setCursor(Number(event.target.value))}
      />
      <span className="font-mono text-xs text-mute">
        event {cursor}/{maxSeq}
      </span>
      <span className="font-mono text-xs text-gold">{playing ? "Playing" : "Paused"}</span>
      <span className="ml-auto font-mono text-xs text-mute">{ledger?.clock || "—"} UTC</span>
    </div>
  );
}
