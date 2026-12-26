import { NextResponse } from "next/server";
import { runOperating } from "@/lib/run-operating";

export const dynamic = "force-dynamic";
export const runtime = "nodejs";

export async function GET() {
  try {
    const payload = await runOperating("labs_recorded");
    return NextResponse.json(payload);
  } catch (error) {
    const message = error instanceof Error ? error.message : "recording unavailable";
    return NextResponse.json({ error: message, demo: false }, { status: 503 });
  }
}
