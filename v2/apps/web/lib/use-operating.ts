"use client";

import { useEffect, useState } from "react";

export function useOperating<T>(op: string, query = "") {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [tick, setTick] = useState(0);

  useEffect(() => {
    let cancelled = false;
    const started = Date.now();
    let expiry: ReturnType<typeof setTimeout> | undefined;
    fetch(`/api/operating/${op}${query}`, { cache: "no-store" })
      .then(async (response) => {
        const payload = await response.json();
        if (!response.ok) throw new Error(payload.error || "operating read failed");
        if (!cancelled && payload?.paper?.connected) {
          const ttl = Number(payload.paper.valid_for_ms) - (Date.now() - started);
          if (!(ttl > 0 && ttl <= 30000)) throw new Error("Paper snapshot expired. Refresh to check again.");
          expiry = setTimeout(() => {
            setData(null);
            setError("Paper snapshot expired. Refresh to check again.");
          }, ttl);
        }
        return payload as T;
      })
      .then((payload) => {
        if (!cancelled) {
          setData(payload);
          setError(null);
        }
      })
      .catch((err: Error) => {
        if (!cancelled) setError(err.message);
      });
    return () => {
      cancelled = true;
      clearTimeout(expiry);
    };
  }, [op, query, tick]);

  return { data, error, reload: () => { setData(null); setTick((value) => value + 1); } };
}

export async function operatingWrite(op: string, payload: Record<string, unknown>) {
  const response = await fetch(`/api/operating/${op}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const body = await response.json();
  if (!response.ok) throw new Error(body.error || "operating write failed");
  return body;
}
