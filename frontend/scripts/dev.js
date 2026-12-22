import { spawn } from 'node:child_process';
import { existsSync } from 'node:fs';
import path from 'node:path';
import process from 'node:process';
import { setTimeout as delay } from 'node:timers/promises';
import { fileURLToPath } from 'node:url';

const frontendDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const projectDir = path.resolve(frontendDir, '..');
const backendDir = path.join(projectDir, 'backend');
const backendScript = path.join(backendDir, 'app.py');
const pythonCandidates = process.platform === 'win32'
  ? [path.join(backendDir, 'venv', 'Scripts', 'python.exe')]
  : [path.join(backendDir, 'venv', 'bin', 'python')];
const python = process.env.PYTHON
  || pythonCandidates.find((candidate) => existsSync(candidate))
  || (process.platform === 'win32' ? 'python' : 'python3');
const children = [];
let stopping = false;

function stopChildren(exitCode = 0) {
  if (stopping) return;
  stopping = true;
  process.exitCode = exitCode;
  for (const child of children) {
    if (child.exitCode === null && !child.killed) child.kill();
  }
}

async function checkBackend() {
  try {
    const response = await fetch('http://127.0.0.1:5000/', {
      signal: AbortSignal.timeout(1000),
    });
    return { reachable: true, ok: response.ok, status: response.status };
  } catch {
    return { reachable: false, ok: false };
  }
}

async function waitForBackend(backend) {
  let backendExitCode = null;
  let backendStartError = null;
  backend.once('error', (error) => {
    backendStartError = error;
  });
  backend.once('exit', (code) => {
    backendExitCode = code ?? 1;
  });

  const deadline = Date.now() + 60000;
  while (Date.now() < deadline) {
    const status = await checkBackend();
    if (status.ok) return;
    if (status.reachable) {
      throw new Error(`Backend health check failed with HTTP ${status.status}.`);
    }
    if (backendStartError) {
      throw new Error(`Could not start backend: ${backendStartError.message}`);
    }
    if (backendExitCode !== null) {
      throw new Error(`Backend exited before it became ready (code ${backendExitCode}).`);
    }
    await delay(500);
  }
  throw new Error('Backend did not become ready within 60 seconds.');
}

async function start() {
  const status = await checkBackend();
  if (status.reachable && !status.ok) {
    throw new Error(`Port 5000 is responding, but the backend health check returned HTTP ${status.status}.`);
  }

  if (!status.ok) {
    console.log(`Starting backend with ${python}...`);
    const backend = spawn(python, [backendScript], {
      cwd: backendDir,
      env: { ...process.env, PYTHONUNBUFFERED: '1' },
      stdio: 'inherit',
    });
    children.push(backend);
    await waitForBackend(backend);
    backend.once('exit', (code) => {
      if (!stopping) {
        console.error(`Backend stopped unexpectedly (code ${code ?? 1}).`);
        stopChildren(code ?? 1);
      }
    });
    console.log('Backend is ready at http://127.0.0.1:5000');
  } else {
    console.log('Using the backend already running at http://127.0.0.1:5000');
  }

  if (stopping) return;
  const vite = spawn(process.execPath, [
    path.join(frontendDir, 'node_modules', 'vite', 'bin', 'vite.js'),
  ], {
    cwd: frontendDir,
    stdio: 'inherit',
  });
  children.push(vite);
  vite.once('error', (error) => {
    console.error(`Could not start Vite: ${error.message}`);
    stopChildren(1);
  });
  vite.once('exit', (code) => {
    if (!stopping) stopChildren(code ?? 1);
  });
}

process.once('SIGINT', () => stopChildren(0));
process.once('SIGTERM', () => stopChildren(0));

start().catch((error) => {
  console.error(`Development startup failed: ${error.message}`);
  stopChildren(1);
});
