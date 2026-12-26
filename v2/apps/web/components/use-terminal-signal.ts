"use client";

import { useEffect, useRef } from "react";
import { advance, canSignal, type Watermark } from "@/lib/terminal-motion";
import { blocked, roleForEvent, stageFor } from "@/lib/roles";
import { useLabsSession } from "./labs-session";

export function useTerminalSignal() {
  const root = useRef<HTMLElement>(null);
  const mark = useRef<Watermark | null>(null);
  const { run, runKey, following, playing, cursor, reduceMotion, ledger, disconnected } = useLabsSession();
  const healthy = !disconnected && !run?.stale && !ledger?.lastEvent?.stale && !ledger?.lastObservation?.stale && !ledger?.lastObservation?.missing_book &&
    ledger?.equityStatus !== "stale" && ledger?.equityStatus !== "unavailable";

  useEffect(() => {
    const node = root.current;
    const clear = () => {
      mark.current = null;
      node?.classList.remove("qs-signal");
    };
    const settle = (event: AnimationEvent) => {
      if (event.animationName === "qs-orbit") node?.classList.remove("qs-signal");
    };
    node?.addEventListener("animationend", settle);
    const listeners = ["blur", "focus", "online", "offline", "pageshow"];
    listeners.forEach(name => window.addEventListener(name, clear));
    document.addEventListener("visibilitychange", clear);
    return () => {
      node?.removeEventListener("animationend", settle);
      listeners.forEach(name => window.removeEventListener(name, clear));
      document.removeEventListener("visibilitychange", clear);
    };
  }, []);

  useEffect(() => {
    const node = root.current;
    if (!node || !run) return;
    const scope = JSON.stringify([run.source, runKey, run.book_id, playing ? "replay" : "feed"]);
    const enabled = canSignal(healthy, following, playing, reduceMotion) &&
      !document.hidden && document.hasFocus() && navigator.onLine;
    const { mark: next, cue } = advance(mark.current, scope, run.events.filter(e => e.sequence <= cursor), enabled);
    mark.current = next;
    if (!enabled) node.classList.remove("qs-signal");
    const role = roleForEvent(cue);
    if (!cue || !role || (cue.book_id && cue.book_id !== run.book_id)) return;
    node.classList.remove("qs-signal");
    node.querySelectorAll("[data-cue]").forEach(el => el.removeAttribute("data-cue"));
    node.querySelectorAll("[data-role],[data-stage],[data-event]").forEach(el => {
      if (el.getAttribute("data-role") === role || el.getAttribute("data-stage") === stageFor(cue) ||
          el.getAttribute("data-event") === String(cue.sequence)) el.setAttribute("data-cue", "");
    });
    node.dataset.blocked = String(blocked(cue));
    void node.offsetWidth;
    node.classList.add("qs-signal");
  }, [cursor, run, runKey, following, playing, healthy, reduceMotion]);
  return root;
}
