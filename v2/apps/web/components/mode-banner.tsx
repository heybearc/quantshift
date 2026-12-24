export function ModeBanner({ label = "Simulation" }: { label?: string }) {
  return (
    <div className="flex flex-wrap items-center gap-3 text-xs uppercase tracking-[0.14em] text-mute">
      <span className="rounded-md border border-[#524225] bg-[#282113] px-2 py-1 font-mono text-gold">{label}</span>
      <span>Sample fixture data</span>
      <span>No broker connection</span>
      <span>UTC</span>
    </div>
  );
}
