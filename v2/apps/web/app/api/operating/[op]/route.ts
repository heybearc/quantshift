import { NextResponse } from "next/server";
import { identityFrom } from "@/lib/operating-identity";
import { runOperating } from "@/lib/run-operating";

export const dynamic = "force-dynamic";
export const runtime = "nodejs";

const READ_OPS = new Set([
  "overview",
  "labs",
  "governance",
  "command",
  "journal",
  "ops",
  "arena",
  "export",
  "gates",
  "labs_live",
  "labs_recorded",
  "record",
]);

export async function GET(request: Request, context: { params: Promise<{ op: string }> }) {
  const { op } = await context.params;
  if (!READ_OPS.has(op)) {
    return NextResponse.json({ error: "read_only_route" }, { status: 405 });
  }
  const identity = identityFrom(request);
  if (!identity) return NextResponse.json({ error: "session_required" }, { status: 403 });
  const url = new URL(request.url);
  try {
    const payload = await runOperating(op, {
      ...identity,
      id: url.searchParams.get("id") || undefined,
      payload: {
        kind: url.searchParams.get("kind") || undefined,
        id: url.searchParams.get("id") || undefined,
      },
    });
    if (payload?.error && payload?.allowed === false) {
      return NextResponse.json(payload, { status: 403 });
    }
    return NextResponse.json({ ...payload, advanced: false, read_only: true }, { headers: { "Cache-Control": "private, no-store" } });
  } catch {
    const message = "operating read failed";
    return NextResponse.json({ error: message }, { status: 503 });
  }
}

export async function POST(request: Request, context: { params: Promise<{ op: string }> }) {
  const { op } = await context.params;
  if (READ_OPS.has(op) || op === "worker_tick") {
    return NextResponse.json({ error: "reads_do_not_mutate" }, { status: 405 });
  }
  const identity = identityFrom(request);
  if (!identity) return NextResponse.json({ error: "session_required" }, { status: 403 });
  const body = (await request.json().catch(() => ({}))) as Record<string, unknown>;
  try {
    const payload = await runOperating(op, { ...identity, payload: body });
    return NextResponse.json(payload, { status: payload?.allowed === false && payload?.error ? 403 : 200 });
  } catch {
    const message = "operating write failed";
    return NextResponse.json({ error: message }, { status: 503 });
  }
}
