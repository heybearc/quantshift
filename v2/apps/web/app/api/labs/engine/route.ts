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
    const { stdout } = await execFileAsync("python3", ["-m", "qs_v2.engine_perf"], {
      cwd: v2Root,
      timeout: 60000,
      env: {
        ...process.env,
        PYTHONPATH: pythonPath,
      },
    });
    const payload = JSON.parse(stdout);
    if (payload.broker) {
      return NextResponse.json({ error: "engine baseline refused a broker path" }, { status: 500 });
    }
    return NextResponse.json(payload);
  } catch (error) {
    const message = error instanceof Error ? error.message : "engine baseline unavailable";
    return NextResponse.json({ error: "engine baseline unavailable", detail: message }, { status: 503 });
  }
}
