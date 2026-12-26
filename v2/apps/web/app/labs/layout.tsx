"use client";

import { Suspense } from "react";
import { usePathname } from "next/navigation";
import { LabsSessionProvider } from "@/components/labs-session";

const SESSION_PATHS = new Set(["/labs", "/labs/journal", "/labs/replay", "/labs/observe"]);

export default function LabsLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  if (!SESSION_PATHS.has(pathname)) return children;
  return (
    <Suspense fallback={<p className="p-6 text-mute">Loading Labs records…</p>}>
      <LabsSessionProvider>{children}</LabsSessionProvider>
    </Suspense>
  );
}
