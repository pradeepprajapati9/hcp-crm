 
import { spawn, spawnSync } from "node:child_process";
import { existsSync, copyFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const isWin = process.platform === "win32";
const root = dirname(dirname(fileURLToPath(import.meta.url)));
const backend = join(root, "..", "backend");
const venv = join(backend, "venv");
const venvPy = isWin ? join(venv, "Scripts", "python.exe") : join(venv, "bin", "python");

function findPython() {
  for (const cmd of ["python", "python3", "py"]) {
    const r = spawnSync(cmd, ["--version"], { stdio: "ignore" });
    if (r.status === 0) return cmd;
  }
  return null;
}

function bootstrapBackend() {
  const env = join(backend, ".env");
  if (!existsSync(env) && existsSync(join(backend, ".env.example"))) {
    copyFileSync(join(backend, ".env.example"), env);
    console.log("[setup] created backend/.env (add your GROQ_API_KEY there)");
  }
  if (existsSync(venvPy)) return;

  const py = findPython();
  if (!py) {
    console.error("\n[setup] Python not found. Install Python 3.10+ and retry.\n");
    process.exit(1);
  }
  console.log("[setup] first run: creating Python venv + installing backend deps (~1 min)...");
  const mk = spawnSync(py, ["-m", "venv", "venv"], { cwd: backend, stdio: "inherit" });
  if (mk.status !== 0) process.exit(mk.status || 1);
  const pip = spawnSync(venvPy, ["-m", "pip", "install", "-q", "-r", "requirements.txt"], {
    cwd: backend,
    stdio: "inherit",
  });
  if (pip.status !== 0) process.exit(pip.status || 1);
  console.log("[setup] backend ready.\n");
}

bootstrapBackend();

const procs = [];
function run(name, cmd, args, cwd) {
  const p = spawn(cmd, args, { cwd, shell: isWin, stdio: "inherit" });
  p.on("exit", (code) => {
    console.log(`[${name}] exited (${code}). Shutting down...`);
    procs.forEach((x) => x !== p && x.kill());
    process.exit(code || 0);
  });
  procs.push(p);
}

// Backend: uvicorn on :8000
run("api", venvPy, ["-m", "uvicorn", "app.main:app", "--reload", "--port", "8099"], backend);
// Frontend: vite on :5173
const vite = join(root, "node_modules", ".bin", isWin ? "vite.cmd" : "vite");
run("web", vite, [], root);

process.on("SIGINT", () => {
  procs.forEach((p) => p.kill());
  process.exit(0);
});
