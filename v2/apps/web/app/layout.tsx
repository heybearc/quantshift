import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "QuantShift",
  description: "Signed-in QuantShift workspace. Labs research, Governance, and gated Command Paper.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-ink font-sans text-[#F3F3F4]">{children}</body>
    </html>
  );
}
