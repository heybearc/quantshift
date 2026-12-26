"use client";

import { useState } from "react";
import { AppShell } from "@/components/app-shell";
import { operatingWrite } from "@/lib/use-operating";

export default function OnboardingPage() {
  const [message, setMessage] = useState("Accept the virtual-funds disclosure to create an isolated workspace.");
  async function onboard() {
    const result = await operatingWrite("onboard", { name: "Isolated workspace", disclosure: true });
    setMessage(
      `Workspace ${result.workspace_id} created. Customer access enabled: ${String(result.customer_access_enabled)}. Paper account ${result.paper_account}.`,
    );
  }
  return (
    <AppShell current="/onboarding" title="Onboarding" mode="Account / gated">
      <section className="rounded-xl border border-line bg-panel p-5">
        <p className="text-sm">Paper trading uses virtual funds. Real capital stays disabled. Customer access stays gated until a later approval.</p>
        <button type="button" className="mt-4 rounded-md border border-gold px-3 py-2 text-sm text-gold" onClick={() => void onboard()}>
          Create isolated workspace
        </button>
        <p className="mt-3 text-sm text-mute">{message}</p>
      </section>
    </AppShell>
  );
}
