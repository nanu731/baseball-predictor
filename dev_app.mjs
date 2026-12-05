// Preview the validated public export, never the repository or private raw inputs.
import {createServer} from 'node:http';
import {readFile} from 'node:fs/promises';
import {extname} from 'node:path';
import scheduleWorker from './schedule_worker.mjs';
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
let child, server, stopping = false;
for (const signal of ['SIGINT', 'SIGTERM']) process.on(signal, () => {
  stopping = true;
  child?.kill(signal);
  server?.close();
  server?.closeAllConnections();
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
    const types = {'.html':'text/html', '.mjs':'text/javascript', '.css':'text/css', '.json':'application/json', '.svg':'image/svg+xml'};
    server = createServer(async (request, response) => {
      try {
        const url = new URL(request.url, 'http://127.0.0.1');
        if (url.pathname === '/api/schedule') {
          const result = await scheduleWorker.fetch(new Request(url, {method:request.method}));
          response.writeHead(result.status, Object.fromEntries(result.headers));
          response.end(await result.text());
          return;
        }
        const name = url.pathname === '/' ? '/index.html' : url.pathname;
        const data = await readFile(join(output, name));
        response.writeHead(200, {'Content-Type':types[extname(name)] ?? 'application/octet-stream'});
        response.end(data);
      } catch {
        response.writeHead(404);
        response.end('Page not found');
      }
    });
    server.listen(Number(port), '127.0.0.1', () => console.log('Local preview: http://127.0.0.1:' + server.address().port + '/'));
  }
} catch (error) {
  console.error(`Preview failed: ${error.message}`);
  process.exitCode = 1;
}
