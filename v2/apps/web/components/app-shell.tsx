"use client";

import Link from "next/link";
import { LabsAtom } from "./labs-atom";
import { ModeBanner } from "./mode-banner";

const PRIMARY = [
  ["/", "Overview"],
  ["/labs", "Terminal"],
  ["/labs/research", "Labs"],
  ["/governance", "Governance"],
  ["/command", "Command Paper"],
  ["/journal", "Journal"],
] as const;

export function AppShell({
  current,
  title,
  mode,
  children,
}: {
  current: string;
  title: string;
  mode: string;
  children: React.ReactNode;
}) {
  return (
    <main className="mx-auto max-w-6xl px-4 py-6">
      <div className="mb-6 flex flex-col gap-4 border-b border-line pb-4 md:flex-row md:items-center md:justify-between">
        <div className="flex items-center gap-4">
          <div className="h-28 w-28 shrink-0">
            <LabsAtom compact />
          </div>
          <div>
            <p className="font-mono text-xs text-gold">QuantShift</p>
            <h1 className="text-2xl font-semibold">{title}</h1>
          </div>
        </div>
        <ModeBanner label={mode} />
      </div>
      <nav className="mb-6 flex flex-wrap gap-5 text-sm" aria-label="Application">
        {PRIMARY.map(([href, label]) => {
          const active = href === "/labs" ? current === href : href === "/" ? current === "/" : current === href || current.startsWith(`${href}/`) || (href === "/labs/research" && current.startsWith("/labs/"));
          return (
            <Link
              key={href}
              href={href}
              aria-current={active ? "page" : undefined}
              className={active ? "border-b-2 border-gold pb-1 text-gold" : "pb-1 text-mute hover:text-gold"}
            >
              {label}
            </Link>
          );
        })}
        <Link
          href="/ops"
          aria-current={current.startsWith("/ops") ? "page" : undefined}
          className={current.startsWith("/ops") ? "border-b-2 border-gold pb-1 text-gold" : "pb-1 text-mute hover:text-gold"}
        >
          Ops
        </Link>
      </nav>
      <div className="space-y-4">{children}</div>
    </main>
  );
}
