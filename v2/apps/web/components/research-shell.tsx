import { LabsNav } from "./labs-nav";
import { ModeBanner } from "./mode-banner";

export function ResearchShell({
  path,
  title,
  children,
  mode = "Research / simulation",
}: {
  path: string;
  title: string;
  children: React.ReactNode;
  mode?: string;
}) {
  return (
    <main className="mx-auto max-w-6xl px-4 py-6">
      <div className="mb-6 flex flex-col gap-4 border-b border-line pb-4 md:flex-row md:items-center md:justify-between">
        <div>
          <p className="font-mono text-xs text-gold">QuantShift v2</p>
          <h1 className="text-2xl font-semibold">{title}</h1>
        </div>
        <ModeBanner label={mode} />
      </div>
      <LabsNav current={path} />
      <div className="mt-6 space-y-4">{children}</div>
    </main>
  );
}
