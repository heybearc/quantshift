export function LabsAtom({
  active,
  compact = false,
  pulseKey = 0,
}: {
  active: boolean;
  compact?: boolean;
  pulseKey?: number;
}) {
  const size = compact ? "h-28 w-28" : "h-44 w-44";
  return (
    <div className={`relative mx-auto ${size}`} aria-hidden="true">
      <div key={pulseKey} className={`labs-atom ${active ? "labs-atom-pulse" : ""}`}>
        <span className="labs-orbit labs-orbit-a" />
        <span className="labs-orbit labs-orbit-b" />
        <span className="labs-orbit labs-orbit-c" />
        <span className="labs-nucleus" />
      </div>
    </div>
  );
}
