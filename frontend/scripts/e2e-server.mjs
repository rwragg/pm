import { spawn, spawnSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const frontendRoot = path.resolve(__dirname, "..");
const backendRoot = path.resolve(frontendRoot, "..", "backend");
const outDir = path.join(frontendRoot, "out");
const dbPath = path.join(os.tmpdir(), `pm-e2e-${process.pid}.db`);

try {
  fs.unlinkSync(dbPath);
} catch {
  // fresh file is fine
}

const build = spawnSync("npm", ["run", "build"], {
  cwd: frontendRoot,
  stdio: "inherit",
  shell: true,
});
if (build.status !== 0) {
  process.exit(build.status ?? 1);
}

const localBin = path.join(process.env.USERPROFILE || process.env.HOME || "", ".local", "bin");
const child = spawn(
  process.platform === "win32" ? "uv.exe" : "uv",
  [
    "run",
    "uvicorn",
    "pm_backend.main:app",
    "--host",
    "127.0.0.1",
    "--port",
    "8000",
  ],
  {
    cwd: backendRoot,
    env: {
      ...process.env,
      FRONTEND_DIR: outDir,
      DATABASE_PATH: dbPath,
      PATH: `${localBin}${path.delimiter}${process.env.PATH || ""}`,
    },
    stdio: "inherit",
    shell: process.platform === "win32",
  }
);

const stop = () => {
  if (!child.killed) {
    child.kill();
  }
  try {
    fs.unlinkSync(dbPath);
  } catch {
    // ignore
  }
};

process.on("exit", stop);
process.on("SIGINT", () => {
  stop();
  process.exit(0);
});
process.on("SIGTERM", stop);

child.on("exit", (code) => {
  process.exit(code ?? 0);
});
