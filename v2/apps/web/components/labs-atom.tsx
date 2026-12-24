export function LabsAtom({
  active,
  compact = false,
}: {
  active: boolean;
  compact?: boolean;
}) {
  const size = compact ? "h-28 w-28" : "h-44 w-44";
  return (
    <div className={`relative mx-auto ${size}`} aria-hidden="true">
      <div className={`labs-atom ${active ? "labs-atom-active" : ""}`}>
        <span className="labs-orbit labs-orbit-a" />
        <span className="labs-orbit labs-orbit-b" />
        <span className="labs-orbit labs-orbit-c" />
        <span className="labs-nucleus" />
      </div>
    </div>
  );
}
