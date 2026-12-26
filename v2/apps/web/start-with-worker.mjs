import { spawn } from "node:child_process";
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

let shuttingDown = false;
let workerProcess = startWorker();

const next = spawn("npx", ["next", "start", "-p", "3001"], {
  cwd: webRoot,
  stdio: "inherit",
  env: process.env,
});

function shutdown(signal) {
  shuttingDown = true;
  workerProcess.kill(signal);
  next.kill(signal);
}

process.on("SIGTERM", () => shutdown("SIGTERM"));
process.on("SIGINT", () => shutdown("SIGINT"));

next.on("exit", (code) => {
  shuttingDown = true;
  workerProcess.kill("SIGTERM");
  process.exit(code ?? 1);
});
