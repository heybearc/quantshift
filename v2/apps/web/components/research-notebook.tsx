"use client";

import { ResearchShell } from "./research-shell";
import { useBundle } from "@/lib/use-bundle";

export function ResearchNotebook() {
  const { bundle, error } = useBundle();
  if (error) return <p className="p-6 text-loss">Fixture failed to load: {error}</p>;
  if (!bundle) return <p className="p-6 text-mute">Loading research fixture…</p>;
  const research = bundle.research;

  return (
    <ResearchShell path="/labs/research" title="Research notebook">
      <section className="rounded-xl border border-line bg-panel p-5">
        <p className="font-mono text-xs uppercase tracking-[0.14em] text-gold">Charter</p>
        <p className="mt-3 text-sm leading-6 text-[#d5d6db]">{research.charter}</p>
      </section>

      <section className="rounded-xl border border-line bg-panel p-5">
        <h2 className="text-sm font-semibold">Hypothesis {research.hypothesis.id}</h2>
        <p className="mt-2 text-sm text-mute">Parent {research.hypothesis.parent} · {research.hypothesis.state}</p>
        <p className="mt-3 text-sm">{research.hypothesis.question}</p>
        <p className="mt-2 text-sm text-loss">{research.hypothesis.result}</p>
      </section>

      <section className="grid gap-4 md:grid-cols-2">
        <article className="rounded-xl border border-line bg-panel p-5">
          <h2 className="text-sm font-semibold">Architect memory</h2>
          {research.architect.memory.map((note) => (
            <p key={note.recorded_at} className="mt-3 text-sm text-[#d5d6db]">
              {note.recorded_at} · {note.text}
            </p>
          ))}
        </article>
        <article className="rounded-xl border border-line bg-panel p-5">
          <h2 className="text-sm font-semibold">Autonomous memory</h2>
          {research.autonomous.memory.map((note) => (
            <p key={note.recorded_at} className="mt-3 text-sm text-[#d5d6db]">
              {note.recorded_at} · {note.text}
            </p>
          ))}
          <p className="mt-3 text-xs text-mute">
            Sibling read: {research.architect_read_sibling.allowed ? "allowed" : research.architect_read_sibling.reason}
          </p>
        </article>
      </section>

      <section className="rounded-xl border border-line bg-panel p-5">
        <h2 className="text-sm font-semibold">Denied research request</h2>
        <p className="mt-2 text-sm text-loss">
          Allowed: {String(research.denied.allowed)} · evidence {research.denied.sanitized}
        </p>
        <p className="mt-2 text-xs text-mute">Secrets, future data, budget increases, and rule changes stay outside the model.</p>
      </section>
    </ResearchShell>
  );
}
