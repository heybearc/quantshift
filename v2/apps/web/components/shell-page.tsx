import { LabsNav } from "./labs-nav";
import { ModeBanner } from "./mode-banner";

export function ShellPage({
  path,
  title,
  body,
}: {
  path: string;
  title: string;
  body: string;
}) {
  return (
    <main className="mx-auto max-w-6xl px-4 py-6">
      <div className="mb-6 flex flex-col gap-4 border-b border-line pb-4 md:flex-row md:items-center md:justify-between">
        <div>
          <p className="font-mono text-xs text-gold">QuantShift v2</p>
          <h1 className="text-2xl font-semibold">{title}</h1>
        </div>
        <ModeBanner />
      </div>
      <LabsNav current={path} />
      <section className="mt-6 rounded-xl border border-line bg-panel p-5">
        <p className="text-sm leading-6 text-[#d5d6db]">{body}</p>
        <p className="mt-4 font-mono text-xs text-mute">Proposed path · {path}</p>
      </section>
    </main>
  );
}
