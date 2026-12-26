"use client";

import { useLabsSession } from "./labs-session";

export function LabsReplayBar() {
  const { run, following, follow, disconnected, cursor, maxSeq, playing, speed, reduceMotion, togglePlayback, setCursor, setSpeed, setReduceMotion, reset, ledger } =
    useLabsSession();

  return (
    <div className="flex flex-wrap items-center gap-3 rounded-xl border border-line bg-panel px-4 py-3">
      {run?.live_feed && <button className="rounded-md border border-gold/40 px-2 py-1 text-sm text-gold"
        onClick={() => following ? setCursor(cursor) : follow()}>{following ? "Pin event" : "Follow feed"}</button>}
      <button className="rounded-md bg-gold px-3 py-1 text-sm text-[#1c1506]" onClick={togglePlayback}>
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
        className="w-56 max-w-full accent-gold"
        type="range"
        min={0}
        max={maxSeq}
        value={cursor}
        aria-label="Replay cursor"
        onChange={(event) => setCursor(Number(event.target.value))}
      />
      <label className="font-mono text-xs text-mute">
        Speed
        <select
          className="ml-2 rounded-md border border-line bg-panel px-2 py-1 text-sm text-[#F3F3F4]"
          aria-label="Playback speed"
          value={String(speed)}
          onChange={(event) => setSpeed(Number(event.target.value))}
        >
          <option value="0.5">0.5×</option>
          <option value="1">1×</option>
          <option value="2">2×</option>
        </select>
      </label>
      <button
        className="rounded-md border border-line px-2 py-1 text-sm"
        onClick={() => setReduceMotion((value) => !value)}
        aria-pressed={reduceMotion}
      >
        {reduceMotion ? "Enable motion" : "Reduce motion"}
      </button>
      <span className="font-mono text-xs text-mute" data-testid="replay-event">
        event {cursor}/{maxSeq}
      </span>
      <span className="font-mono text-xs text-gold">{disconnected ? "Disconnected" : playing ? "Playing · replay" : following ? "Following" : "Paused"}</span>
      <span className="ml-auto font-mono text-xs text-mute">{ledger?.clock || "—"} UTC</span>
    </div>
  );
}
