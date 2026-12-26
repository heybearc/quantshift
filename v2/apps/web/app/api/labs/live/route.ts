import { execFile } from "node:child_process";
import path from "node:path";
import { promisify } from "node:util";
import { NextResponse } from "next/server";

const execFileAsync = promisify(execFile);

export const dynamic = "force-dynamic";
export const runtime = "nodejs";

export async function GET() {
  const webRoot = process.cwd();
  const v2Root = path.resolve(webRoot, "../..");
  const pythonPath = path.join(v2Root, "src");
  try {
    const { stdout } = await execFileAsync("python3", ["-m", "qs_v2.live_paper"], {
      cwd: v2Root,
      timeout: 30000,
      maxBuffer: 8 * 1024 * 1024,
      env: {
        ...process.env,
        PYTHONPATH: pythonPath,
      },
    });
    const payload = JSON.parse(stdout);
    if (payload.broker || payload.realCapital || payload.orders) {
      return NextResponse.json({ error: "live paper refused a broker path" }, { status: 500 });
    }
    if (payload.error) {
      return NextResponse.json({ ...payload, advanced: false, read_only: true }, { status: 503 });
    }
    return NextResponse.json({ ...payload, advanced: false, read_only: true });
  } catch (error) {
    const message = error instanceof Error ? error.message : "live feed unavailable";
    return NextResponse.json(
      {
        error: "Coinbase public feed unavailable",
        detail: message,
        live_feed: true,
        broker: false,
        realCapital: false,
      },
      { status: 503 },
    );
  }
}
