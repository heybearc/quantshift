import { execFile } from "node:child_process";
import path from "node:path";
import { promisify } from "node:util";

const execFileAsync = promisify(execFile);

export async function runOperating(
  op: string,
  options: {
    workspace?: string;
    actor?: string;
    id?: string;
    payload?: Record<string, unknown>;
  } = {},
) {
  const webRoot = process.cwd();
  const v2Root = path.resolve(webRoot, "../..");
  const pythonPath = path.join(v2Root, "src");
  const args = [
    "-m",
    "qs_v2.operating",
    "--op",
    op,
    "--workspace",
    options.workspace || "ws-owner",
    "--actor",
    options.actor || "owner",
    "--json",
    JSON.stringify(options.payload || {}),
  ];
  if (options.id) {
    args.push("--id", options.id);
  }
  try {
    const { stdout } = await execFileAsync("python3", args, {
      cwd: v2Root,
      timeout: 30000,
      maxBuffer: 8 * 1024 * 1024,
      env: {
        ...process.env,
        PYTHONPATH: pythonPath,
      },
    });
    return JSON.parse(stdout);
  } catch (error) {
    const stdout = typeof error === "object" && error && "stdout" in error ? String((error as { stdout?: string }).stdout || "") : "";
    if (stdout.trim()) {
      return JSON.parse(stdout);
    }
    throw error;
  }
}

export function identityFrom(request: Request) {
  const url = new URL(request.url);
  return {
    workspace: request.headers.get("x-qs-workspace") || url.searchParams.get("workspace") || "ws-owner",
    actor: request.headers.get("x-qs-actor") || url.searchParams.get("actor") || "owner",
  };
}
