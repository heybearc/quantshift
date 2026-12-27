import { createHash, timingSafeEqual } from "node:crypto";

// An upstream, authenticated session issuer owns the opaque cookie. No client
// header or URL value is ever used as an actor or workspace.
export function identityFrom(request: Request, env: NodeJS.ProcessEnv = process.env) {
  const url = new URL(request.url);
  if (request.headers.has("x-qs-workspace") || request.headers.has("x-qs-actor") ||
      url.searchParams.has("workspace") || url.searchParams.has("actor")) return null;

  const digest = env.QS_SESSION_SHA256;
  const workspace = env.QS_PAPER_WORKSPACE;
  const actor = env.QS_SESSION_ACTOR;
  const expiry = Number(env.QS_SESSION_EXPIRES_UNIX);
  if (!digest && !actor && !workspace && !env.QS_SESSION_EXPIRES_UNIX &&
      !env.QS_PAPER_ACCOUNT_ID && ["", "0", "false"].includes((env.QS_GATE_BROKER_CONNECT ?? "").trim().toLowerCase())) {
    // Preserve the existing disconnected, single-owner research installation.
    return { workspace: "ws-owner", actor: "owner" };
  }
  if (!workspace || !actor || !digest || !/^[a-f0-9]{64}$/.test(digest) ||
      !Number.isSafeInteger(expiry) || expiry * 1000 <= Date.now()) return null;
  const prefix = "__Host-qs-session=";
  const cookies = (request.headers.get("cookie") || "").split(";").map(s => s.trim()).filter(s => s.startsWith(prefix));
  if (cookies.length !== 1) return null;
  const token = cookies[0].slice(prefix.length);
  if (!/^[A-Za-z0-9_-]{43,128}$/.test(token)) return null;
  const actual = createHash("sha256").update(token).digest();
  if (!timingSafeEqual(actual, Buffer.from(digest, "hex"))) return null;
  if (request.method !== "GET" && request.headers.get("origin") !== url.origin) return null;
  return { workspace, actor };
}
