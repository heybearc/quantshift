import { Suspense } from "react";
import { LabsSessionProvider } from "@/components/labs-session";

export default function LabsLayout({ children }: { children: React.ReactNode }) {
  return (
    <Suspense fallback={<p className="p-6 text-mute">Loading simulation fixture…</p>}>
      <LabsSessionProvider>{children}</LabsSessionProvider>
    </Suspense>
  );
}
