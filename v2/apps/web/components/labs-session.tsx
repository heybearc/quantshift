"use client";

import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";

import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { ledgerAt, LedgerSnapshot } from "@/lib/ledger";
import { DemoBundle, LabRun } from "@/lib/types";

export const DEFAULT_RUN = "live";
export const LIVE_RUNS = new Set(["live", "live_btc", "live_discover"]);

export const LABS_RUNS = [
  ["live", "Coinbase live · cash"],
  ["live_btc", "Coinbase live · BTC hold"],
  ["live_discover", "Coinbase live · discovery"],
  ["paper", "Coinbase recorded · cash"],
  ["paper_btc", "Coinbase recorded · BTC hold"],
  ["paper_discover", "Coinbase recorded · discovery"],
] as const;

const CURSOR_PATHS = new Set(["/labs", "/labs/journal", "/labs/replay", "/labs/observe"]);

type LabsSessionValue = {
  bundle: DemoBundle | null;
  error: string | null;
  runKey: string;
  run: LabRun | undefined;
  cursor: number;
  maxSeq: number;
  playing: boolean;
  speed: number;
  reduceMotion: boolean;
  ledger: LedgerSnapshot | null;
  setRunKey: (key: string) => void;
  setCursor: (value: number) => void;
  setPlaying: (value: boolean | ((current: boolean) => boolean)) => void;
  setSpeed: (value: number) => void;
  setReduceMotion: (value: boolean | ((current: boolean) => boolean)) => void;
  reset: () => void;
  hrefFor: (path: string) => string;
};

const LabsSessionContext = createContext<LabsSessionValue | null>(null);

type LivePayload = { runs?: Record<string, LabRun>; error?: string; advanced?: boolean };

export function LabsSessionProvider({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const [runs, setRuns] = useState<Record<string, LabRun>>({});
  const [error, setError] = useState<string | null>(null);
  const [refreshError, setRefreshError] = useState<string | null>(null);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [reduceMotion, setReduceMotion] = useState(false);
  const [ready, setReady] = useState(false);

  const requestedRun = searchParams.get("run") || DEFAULT_RUN;
  const requestedCursor = searchParams.get("cursor");
  const runKey = runs[requestedRun] ? requestedRun : DEFAULT_RUN;
  const run = runs[runKey];
  const maxSeq = run?.events.at(-1)?.sequence ?? 0;
  const cursor =
    requestedCursor === null ? maxSeq : Math.min(Math.max(Number(requestedCursor) || 0, 0), maxSeq);

  useEffect(() => {
    let cancelled = false;
    Promise.all([
      fetch("/api/labs/live", { cache: "no-store" }).then(async (response) => ({
        ok: response.ok,
        payload: (await response.json()) as LivePayload,
      })),
      fetch("/api/labs/recorded", { cache: "no-store" }).then(async (response) => ({
        ok: response.ok,
        payload: (await response.json()) as { runs?: Record<string, LabRun>; error?: string },
      })),
    ])
      .then(([live, recorded]) => {
        if (cancelled) return;
        const nextRuns: Record<string, LabRun> = { ...(recorded.payload.runs || {}) };
        if (live.payload.runs) Object.assign(nextRuns, live.payload.runs);
        if (!live.ok && !nextRuns[DEFAULT_RUN] && LIVE_RUNS.has(requestedRun)) {
          throw new Error(live.payload.error || "Coinbase public feed unavailable");
        }
        if (!recorded.ok && !live.payload.runs) {
          throw new Error(recorded.payload.error || live.payload.error || "Labs records unavailable");
        }
        setRuns(nextRuns);
        setError(null);
        setRefreshError(live.ok ? null : live.payload.error || "live feed unavailable");
        setReady(true);
      })
      .catch((err: Error) => {
        if (!cancelled) setError(err.message);
      });
    return () => {
      cancelled = true;
    };
  }, [requestedRun]);

  useEffect(() => {
    if (!ready || !LIVE_RUNS.has(runKey)) return;
    const timer = window.setInterval(() => {
      fetch("/api/labs/live", { cache: "no-store" })
        .then(async (response) => {
          const payload = await response.json();
          if (!response.ok || !payload.runs) {
            setRefreshError(payload.error || "live refresh failed");
            return;
          }
          setRefreshError(null);
          setRuns((current) => ({ ...current, ...payload.runs }));
        })
        .catch(() => setRefreshError("live refresh failed"));
    }, 10000);
    return () => window.clearInterval(timer);
  }, [ready, runKey]);

  const syncUrl = useCallback(
    (nextRun: string, nextCursor: number) => {
      if (!CURSOR_PATHS.has(pathname)) return;
      const params = new URLSearchParams(searchParams.toString());
      params.set("run", nextRun);
      params.set("cursor", String(nextCursor));
      router.replace(`${pathname}?${params.toString()}`, { scroll: false });
    },
    [pathname, router, searchParams],
  );

  useEffect(() => {
    if (!playing || !run) return;
    const timer = window.setInterval(() => {
      if (cursor >= maxSeq) {
        setPlaying(false);
        return;
      }
      syncUrl(runKey, cursor + 1);
    }, Math.max(120, Math.round(700 / speed)));
    return () => window.clearInterval(timer);
  }, [playing, run, maxSeq, runKey, speed, syncUrl, cursor]);

  const setRunKey = useCallback(
    (key: string) => {
      const nextRun = runs[key];
      const max = nextRun?.events.at(-1)?.sequence ?? 0;
      setPlaying(false);
      syncUrl(key, max);
    },
    [runs, syncUrl],
  );

  const setCursor = useCallback(
    (value: number) => {
      const next = Math.min(Math.max(value, 0), maxSeq);
      setPlaying(false);
      syncUrl(runKey, next);
    },
    [maxSeq, runKey, syncUrl],
  );

  const reset = useCallback(() => {
    setPlaying(false);
    syncUrl(runKey, 0);
  }, [runKey, syncUrl]);

  useEffect(() => {
    const media = window.matchMedia("(prefers-reduced-motion: reduce)");
    const apply = () => setReduceMotion(media.matches);
    apply();
    media.addEventListener("change", apply);
    return () => media.removeEventListener("change", apply);
  }, []);

  useEffect(() => {
    document.documentElement.dataset.reduceMotion = reduceMotion ? "true" : "false";
  }, [reduceMotion]);

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      const target = event.target as HTMLElement | null;
      if (target && target.tagName === "INPUT" && (target as HTMLInputElement).type !== "range") return;
      if (target && ["SELECT", "TEXTAREA"].includes(target.tagName)) return;
      if (event.key === " " || event.key === "k") {
        event.preventDefault();
        setPlaying((value) => !value);
      } else if (event.key === "ArrowRight") {
        event.preventDefault();
        setCursor(cursor + 1);
      } else if (event.key === "ArrowLeft") {
        event.preventDefault();
        setCursor(cursor - 1);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [cursor, setCursor]);

  const hrefFor = useCallback(
    (path: string) => `${path}?run=${encodeURIComponent(runKey)}&cursor=${cursor}`,
    [runKey, cursor],
  );

  const bundle = useMemo<DemoBundle | null>(() => {
    if (!ready) return null;
    return { runs } as DemoBundle;
  }, [ready, runs]);

  const ledger = run ? ledgerAt(run, cursor) : null;

  const value = useMemo<LabsSessionValue>(
    () => ({
      bundle,
      error,
      runKey,
      run,
      cursor,
      maxSeq,
      playing,
      speed,
      reduceMotion,
      ledger,
      setRunKey,
      setCursor,
      setPlaying,
      setSpeed,
      setReduceMotion,
      reset,
      hrefFor,
    }),
    [bundle, error, runKey, run, cursor, maxSeq, playing, speed, reduceMotion, ledger, setRunKey, setCursor, reset, hrefFor],
  );

  if (error) return <p className="p-6 text-loss">Labs data failed to load: {error}</p>;
  if (!ready) return <p className="p-6 text-mute">Loading Labs records…</p>;
  if (!run) {
    return (
      <p className="p-6 text-mute">
        No saved Labs run is available. {refreshError ? `Last refresh failed: ${refreshError}.` : "Start the worker to publish a live snapshot."}
      </p>
    );
  }

  return (
    <LabsSessionContext.Provider value={value}>
      {refreshError ? <p className="px-6 pt-4 text-sm text-gold">Refresh failed: {refreshError}. Last known amounts stay labeled.</p> : null}
      {children}
    </LabsSessionContext.Provider>
  );
}

export function useLabsSession() {
  const value = useContext(LabsSessionContext);
  if (!value) throw new Error("Labs session is missing");
  return value;
}

export function useOptionalLabsSession() {
  return useContext(LabsSessionContext);
}
