import Link from "next/link";

const LINKS = [
  ["/labs", "Terminal"],
  ["/labs/compare", "Compare"],
  ["/labs/research", "Research"],
  ["/labs/portfolios/architect", "Architect"],
  ["/labs/portfolios/autonomous", "Autonomous"],
  ["/labs/journal", "Journal"],
  ["/labs/replay", "Replay"],
  ["/labs/moonshot", "Moonshot"],
  ["/command", "Command"],
  ["/governance", "Governance"],
];

export function LabsNav({ current }: { current: string }) {
  return (
    <nav className="flex flex-wrap gap-4 text-sm text-mute">
      {LINKS.map(([href, label]) => (
        <Link key={href} href={href} className={current === href ? "text-gold" : "hover:text-gold"}>
          {label}
        </Link>
      ))}
    </nav>
  );
}
