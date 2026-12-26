"use client";

import Link from "next/link";
import { useOptionalLabsSession } from "./labs-session";

const PRIMARY = [
  ["/", "Overview"],
  ["/labs", "Terminal"],
  ["/labs/compare", "Compare"],
  ["/labs/research", "Research"],
  ["/journal", "Journal"],
  ["/labs/moonshot", "Moonshot"],
] as const;

const SECONDARY = [
  ["/labs/experiments", "Experiments"],
  ["/labs/portfolios/architect", "Architect"],
  ["/labs/portfolios/autonomous", "Autonomous"],
  ["/labs/replay", "Replay"],
  ["/labs/observe", "Observation"],
  ["/labs/arena", "Arena"],
  ["/labs/leaderboard", "Leaderboard"],
  ["/labs/candidates", "Candidates"],
  ["/labs/validation", "Validation"],
  ["/strategies/registry", "Registry"],
  ["/promotions", "Promotions"],
  ["/command", "Command"],
  ["/governance", "Governance"],
  ["/ops", "Operations"],
] as const;

const CURSOR_PATHS = new Set(["/labs", "/labs/journal", "/labs/replay", "/labs/observe"]);

export function LabsNav({ current }: { current: string }) {
  const session = useOptionalLabsSession();
  const hrefFor = session?.hrefFor ?? ((path: string) => path);

  const linkFor = (href: string) => (CURSOR_PATHS.has(href) ? hrefFor(href) : href);

  return (
    <div className="space-y-3">
      <nav className="flex flex-wrap gap-5 text-sm" aria-label="Labs primary">
        {PRIMARY.map(([href, label]) => (
          <Link
            key={href}
            href={linkFor(href)}
            className={current === href ? "border-b-2 border-gold pb-1 text-gold" : "pb-1 text-mute hover:text-gold"}
          >
            {label}
          </Link>
        ))}
      </nav>
      <nav className="flex flex-wrap gap-3 text-xs text-mute" aria-label="Labs more">
        {SECONDARY.map(([href, label]) => (
          <Link key={href} href={linkFor(href)} className={current === href ? "text-gold" : "hover:text-gold"}>
            {label}
          </Link>
        ))}
      </nav>
    </div>
  );
}
