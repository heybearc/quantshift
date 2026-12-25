"use client";

import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from "react";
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
  ["coinbase", "Constructed TEST-USD fixture"],
  ["kraken", "Constructed Kraken fixture"],
  ["delayed", "Constructed delayed quote"],
  ["rejected", "Constructed rejected short"],
] as const;

const CURSOR_PATHS = new Set(["/labs", "/labs/journal", "/labs/replay", "/labs/observe"]);

const PENDING_LIVE_LABELS: Record<string, string> = {
  live: "Live Coinbase public feed · cash book",
  live_btc: "Live Coinbase public feed · BTC hold baseline",
  live_discover: "Live Coinbase public feed · discovery screen",
};

function pendingLiveRun(key: string): LabRun {
  return {
    book_id: key,
    cash: "10000.00",
    equity: "10000.00",
    equity_status: "marked",
    fees: "0.00",
    events: [{ kind: "book_opened", sequence: 1, clock: null }],
    positions: [],
    score: { net: "0.00", fees: "0.00", ending_cash: "10000.00", max_drawdown_pct: 0, closes: 0 },
    label: PENDING_LIVE_LABELS[key] || "Live Coinbase public feed",
    mode: "simulation",
    live_feed: true,
    symbols: ["BTC-USD"],
    paid_calls: false,
    authority_conferred: false,
    screen: key === "live_discover" ? "mid-move-after-costs" : undefined,
  };
}

function withPendingLive(data: DemoBundle): DemoBundle {
  const runs = { ...data.runs };
  for (const key of LIVE_RUNS) {
    if (!runs[key]) runs[key] = pendingLiveRun(key);
  }
  return { ...data, runs };
}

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

export function LabsSessionProvider({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const [bundle, setBundle] = useState<DemoBundle | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [runKey, setRunKeyState] = useState(searchParams.get("run") || DEFAULT_RUN);
  const [cursor, setCursorState] = useState(Number(searchParams.get("cursor") || "0"));
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [reduceMotion, setReduceMotion] = useState(false);
  const [ready, setReady] = useState(false);
  const appliedSearch = useRef<string | null>(null);

  type LivePayload = { runs?: Record<string, LabRun>; error?: string };

  const mergeLive = useCallback((data: DemoBundle, live: LivePayload) => {
    if (!live.runs) return data;
    return { ...data, runs: { ...data.runs, ...live.runs } };
  }, []);

  useEffect(() => {
    const requestedRun = searchParams.get("run") || DEFAULT_RUN;
    const requestedCursor = searchParams.get("cursor");
    const applyBundle = (data: DemoBundle, live: LivePayload) => {
      const merged = mergeLive(data, live);
      const nextRunKey = merged.runs[requestedRun] ? requestedRun : LIVE_RUNS.has(requestedRun) ? requestedRun : DEFAULT_RUN;
      if (LIVE_RUNS.has(nextRunKey) && !merged.runs[nextRunKey]) {
        throw new Error(live.error || "Coinbase public feed unavailable");
      }
      const run = merged.runs[nextRunKey] || merged.runs[DEFAULT_RUN] || merged.runs.paper;
      const resolvedKey = merged.runs[nextRunKey] ? nextRunKey : run === merged.runs.paper ? "paper" : DEFAULT_RUN;
      const max = run?.events.at(-1)?.sequence ?? 0;
      setBundle(merged);
      setRunKeyState(resolvedKey);
      setCursorState(requestedCursor === null ? max : Math.min(Math.max(Number(requestedCursor) || 0, 0), max));
      setReady(true);
    };

    const livePromise = fetch("/api/labs/live")
      .then(async (response) => {
        const payload = await response.json();
        if (!response.ok) {
          return { error: payload.error || "live feed unavailable" };
        }
        return payload as LivePayload;
      })
      .catch(() => ({ error: "live feed unavailable" }));

    fetch("/demo/bundle.json")
      .then((response) => {
        if (!response.ok) throw new Error("fixture unavailable");
        return response.json() as Promise<DemoBundle>;
      })
      .then((data) => {
        const seeded = withPendingLive(data);
        applyBundle(seeded, {});
        return livePromise.then((live) => {
          setBundle((current) => {
            const previous = current || seeded;
            const next = mergeLive(previous, live);
            if (LIVE_RUNS.has(requestedRun) && requestedCursor === null) {
              const nextMax = next.runs[requestedRun]?.events.at(-1)?.sequence ?? 0;
              setCursorState(nextMax);
            }
            return next;
          });
        });
      })
      .catch((err: Error) => setError(err.message));
  }, [mergeLive]);

  useEffect(() => {
    if (!bundle) return;
    const requestedRun = searchParams.get("run") || runKey;
    const nextRunKey = bundle.runs[requestedRun] ? requestedRun : DEFAULT_RUN;
    const run = bundle.runs[nextRunKey];
    const max = run?.events.at(-1)?.sequence ?? 0;
    const requestedCursor = searchParams.get("cursor");
    const searchKey = searchParams.toString();
    setRunKeyState(nextRunKey);
    if (appliedSearch.current !== searchKey) {
      appliedSearch.current = searchKey;
      if (requestedCursor === null) {
        if (LIVE_RUNS.has(nextRunKey)) {
          setCursorState(max);
        } else {
          setCursorState((current) => (current === 0 ? max : Math.min(current, max)));
        }
      } else {
        setCursorState(Math.min(Math.max(Number(requestedCursor) || 0, 0), max));
      }
      return;
    }
    setCursorState((current) => Math.min(current, max));
  }, [bundle, searchParams]);

  const run = bundle?.runs[runKey];
  const maxSeq = run?.events.at(-1)?.sequence ?? 0;
  const ledger = run ? ledgerAt(run, cursor) : null;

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
      setCursorState((value) => {
        if (value >= maxSeq) {
          setPlaying(false);
          return maxSeq;
        }
        const next = value + 1;
        syncUrl(runKey, next);
        return next;
      });
    }, Math.max(120, Math.round(700 / speed)));
    return () => window.clearInterval(timer);
  }, [playing, run, maxSeq, runKey, speed, syncUrl]);

  const setRunKey = (key: string) => {
    const nextRun = bundle?.runs[key];
    const max = nextRun?.events.at(-1)?.sequence ?? 0;
    setRunKeyState(key);
    setCursorState(max);
    setPlaying(false);
    syncUrl(key, max);
  };

  const setCursor = (value: number) => {
    const next = Math.min(Math.max(value, 0), maxSeq);
    setPlaying(false);
    setCursorState(next);
    syncUrl(runKey, next);
  };

  const reset = () => {
    setPlaying(false);
    setCursorState(0);
    syncUrl(runKey, 0);
  };

  useEffect(() => {
    if (!ready || !LIVE_RUNS.has(runKey)) return;
    const timer = window.setInterval(() => {
      fetch("/api/labs/live")
        .then(async (response) => {
          const payload = await response.json();
          if (!response.ok || !payload.runs) return;
          setBundle((current) => {
            if (!current) return current;
            const previousMax = current.runs[runKey]?.events.at(-1)?.sequence ?? 0;
            const next = { ...current, runs: { ...current.runs, ...payload.runs } };
            const nextMax = next.runs[runKey]?.events.at(-1)?.sequence ?? 0;
            setCursorState((cursor) => (cursor >= previousMax ? nextMax : Math.min(cursor, nextMax)));
            return next;
          });
        })
        .catch(() => undefined);
    }, 10000);
    return () => window.clearInterval(timer);
  }, [ready, runKey]);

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
        setCursorState((value) => {
          const next = Math.min(value + 1, maxSeq);
          syncUrl(runKey, next);
          return next;
        });
        setPlaying(false);
      } else if (event.key === "ArrowLeft") {
        event.preventDefault();
        setCursorState((value) => {
          const next = Math.max(value - 1, 0);
          syncUrl(runKey, next);
          return next;
        });
        setPlaying(false);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [maxSeq, runKey, syncUrl]);

  const hrefFor = (path: string) => `${path}?run=${encodeURIComponent(runKey)}&cursor=${cursor}`;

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
    [bundle, error, runKey, run, cursor, maxSeq, playing, speed, reduceMotion, ledger],
  );

  if (error) return <p className="p-6 text-loss">Labs data failed to load: {error}</p>;
  if (!ready || !bundle) return <p className="p-6 text-mute">Loading simulation…</p>;

  return <LabsSessionContext.Provider value={value}>{children}</LabsSessionContext.Provider>;
}

export function useLabsSession() {
  const value = useContext(LabsSessionContext);
  if (!value) throw new Error("Labs session is missing");
  return value;
}

export function useOptionalLabsSession() {
  return useContext(LabsSessionContext);
}
