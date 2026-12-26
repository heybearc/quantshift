import { spawn } from "node:child_process";
import http from "node:http";
import path from "node:path";
import { fileURLToPath } from "node:url";

const webRoot = path.dirname(fileURLToPath(import.meta.url));
const v2Root = path.resolve(webRoot, "../..");
const pythonPath = path.join(v2Root, "src");

function startWorker() {
  const worker = spawn("python3", ["-m", "qs_v2.operating.worker_main"], {
    cwd: v2Root,
    env: { ...process.env, PYTHONPATH: pythonPath },
    stdio: "inherit",
  });
  worker.on("exit", (code, signal) => {
    if (shuttingDown) return;
    console.error(`operating worker exited code=${code} signal=${signal}; restarting`);
    setTimeout(() => {
      workerProcess = startWorker();
    }, 1000);
  });
  return worker;
}

function waitForNext(timeoutMs = 30000) {
  const started = Date.now();
  return new Promise((resolve, reject) => {
    const attempt = () => {
      const req = http.get("http://127.0.0.1:3001/api/version", (res) => {
        res.resume();
        if (res.statusCode && res.statusCode < 500) {
          resolve();
          return;
        }
        retry();
      });
      req.on("error", retry);
    };
    const retry = () => {
      if (Date.now() - started > timeoutMs) {
        reject(new Error("next did not become healthy"));
        return;
      }
      setTimeout(attempt, 250);
    };
    attempt();
  });
}

let shuttingDown = false;
let workerProcess = null;

const next = spawn("npx", ["next", "start", "-p", "3001"], {
  cwd: webRoot,
  stdio: "inherit",
  env: process.env,
});

function shutdown(signal) {
  shuttingDown = true;
  if (workerProcess) workerProcess.kill(signal);
  next.kill(signal);
}

process.on("SIGTERM", () => shutdown("SIGTERM"));
process.on("SIGINT", () => shutdown("SIGINT"));

next.on("exit", (code) => {
  shuttingDown = true;
  if (workerProcess) workerProcess.kill("SIGTERM");
  process.exit(code ?? 1);
});

waitForNext()
  .then(() => {
    workerProcess = startWorker();
  })
  .catch((error) => {
    console.error(error);
    shutdown("SIGTERM");
    process.exit(1);
  });
