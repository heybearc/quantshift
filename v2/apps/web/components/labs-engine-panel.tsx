"use client";

import { useEffect, useState } from "react";

type EngineBaseline = {
  runs: number;
  median_ms: number;
  p95_ms: number;
  min_ms: number;
  max_ms: number;
  label: string;
  unit: string;
};

export function LabsEnginePanel() {
  const [baseline, setBaseline] = useState<EngineBaseline | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch("/api/labs/engine")
      .then(async (response) => {
        const payload = await response.json();
        if (!response.ok) throw new Error(payload.error || "engine baseline unavailable");
        setBaseline(payload as EngineBaseline);
      })
      .catch((err: Error) => setError(err.message));
  }, []);

  return (
    <div className="mt-4 rounded-lg border border-line p-3" data-testid="engine-performance">
      <h3 className="text-sm font-semibold">Engine Performance</h3>
      {error ? <p className="mt-2 text-sm text-loss">{error}</p> : null}
      {!baseline && !error ? <p className="mt-2 text-sm text-mute">Measuring 2,000-run baseline…</p> : null}
      {baseline ? (
        <dl className="mt-2 grid gap-2 font-mono text-xs sm:grid-cols-2">
          <div>
            <dt className="text-mute">Runs</dt>
            <dd data-testid="engine-runs">{baseline.runs}</dd>
          </div>
          <div>
            <dt className="text-mute">Median</dt>
            <dd data-testid="engine-median">{baseline.median_ms} ms</dd>
          </div>
          <div>
            <dt className="text-mute">p95</dt>
            <dd data-testid="engine-p95">{baseline.p95_ms} ms</dd>
          </div>
          <div>
            <dt className="text-mute">Range</dt>
            <dd>
              {baseline.min_ms}–{baseline.max_ms} ms
            </dd>
          </div>
          <p className="sm:col-span-2 text-mute">{baseline.label} · labeled container timings · simulation only</p>
        </dl>
      ) : null}
    </div>
  );
}
