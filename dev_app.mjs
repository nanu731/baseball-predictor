// Preview the validated public export, never the repository or private raw inputs.
import {spawn} from 'node:child_process';
import {existsSync, mkdtempSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';

const root = fileURLToPath(new URL('.', import.meta.url));
const python = process.env.MLB_PYTHON ?? (existsSync(join(root, '.venv/bin/python')) ? join(root, '.venv/bin/python') : 'python3');
const port = process.argv[2] ?? '8787';
if (!/^\d+$/.test(port) || Number(port) > 65535 || process.argv.length > 3) {
  console.error('Usage: node dev_app.mjs [port 0–65535]');
  process.exit(1);
}
const output = mkdtempSync(join(tmpdir(), 'mlb-preview-'));
process.on('exit', () => rmSync(output, {recursive: true, force: true}));
let child, stopping = false;
for (const signal of ['SIGINT', 'SIGTERM']) process.on(signal, () => {
  stopping = true;
  child?.kill(signal);
});
function run(args) {
  return new Promise((resolve, reject) => {
    child = spawn(python, args, {cwd: root, stdio: 'inherit'});
    child.on('error', reject);
    child.on('close', (code) => code === 0 || stopping ? resolve() : reject(new Error(`Python exited with status ${code}`)));
  });
}
try {
  await run(['build_static.py', '--output', output]);
  if (!stopping) {
    console.log('Local static preview; rebuild after edits. Ctrl+C stops and removes the temporary export.');
    await run(['-u', '-m', 'http.server', port, '--bind', '127.0.0.1', '--directory', output]);
  }
} catch (error) {
  console.error(`Preview failed: ${error.message}`);
  process.exitCode = 1;
}
