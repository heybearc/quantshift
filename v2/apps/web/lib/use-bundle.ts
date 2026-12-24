"use client";

import { useEffect, useState } from "react";
import { DemoBundle } from "./types";

export function useBundle() {
  const [bundle, setBundle] = useState<DemoBundle | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch("/demo/bundle.json")
      .then((response) => {
        if (!response.ok) throw new Error("fixture unavailable");
        return response.json();
      })
      .then((data: DemoBundle) => setBundle(data))
      .catch((err: Error) => setError(err.message));
  }, []);

  return { bundle, error };
}
