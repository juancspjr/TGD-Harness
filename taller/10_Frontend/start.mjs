// TGD · start.mjs — abre UI y gateway en puertos propios, previa comprobación.
import net from 'node:net';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { startUi } from './ui/server.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const PORTS = JSON.parse(readFileSync(path.join(HERE, 'ports.json'), 'utf8'));
const argv = process.argv.slice(2);
const profileArg = argv.includes('--profile') ? argv[argv.indexOf('--profile') + 1] : null;
const PROFILE = profileArg === 'child' ? 'child' : (process.env.TGD_FRONTEND_PROFILE === 'child' ? 'child' : 'parent');
const P = PORTS.profiles[PROFILE];

export function portFree(port, host = '127.0.0.1') {
  return new Promise((resolve) => {
    const s = net.createServer();
    s.unref();
    s.once('error', (e) => resolve({ free: false, code: e.code }));
    s.listen(port, host, () => s.close(() => resolve({ free: true })));
  });
}

export async function checkPorts(profile = PROFILE) {
  const p = PORTS.profiles[profile];
  const out = [];
  for (const [k, port] of Object.entries(p)) {
    const r = await portFree(port);
    out.push({ role: k, port, ...r, avoid: PORTS.avoid.includes(port) });
  }
  return { ok: out.every((x) => x.free && !x.avoid), profile, ports: out };
}

async function main() {
  if (argv.includes('--check')) {
    const r = await checkPorts();
    console.log(JSON.stringify(r, null, 2));
    process.exit(r.ok ? 0 : 2);
  }
  if (PORTS.avoid.includes(P.ui) || PORTS.avoid.includes(P.gateway)) {
    console.error(`[TGD] ABORT: puerto en lista de habituales (${PORTS.avoid.join(',')})`);
    process.exit(2);
  }
  const check = await checkPorts();
  if (!check.ok) {
    console.error('[TGD] ABORT: puerto ocupado o prohibido. Nada se abrió.');
    console.error(JSON.stringify(check, null, 2));
    process.exit(2);
  }
  const ui = startUi(P.ui);
  let gateway = null;
  if (!argv.includes('--no-gateway')) {
    gateway = spawn(process.execPath, [path.join(HERE, 'gateway', 'server.mjs'), '--port', String(P.gateway)], {
      stdio: 'inherit', env: { ...process.env, TGD_FRONTEND_PROFILE: PROFILE },
    });
  }
  console.log('');
  console.log('  TGD · superficie local gobernada');
  console.log(`  UI        http://127.0.0.1:${P.ui}`);
  console.log(`  Gateway   http://127.0.0.1:${P.gateway}  (read-only)`);
  console.log(`  Perfil    ${PROFILE} · Node ${process.version}`);
  console.log('  Ctrl+C para cerrar.');
  console.log('');
  if (!argv.includes('--no-open')) {
    setTimeout(() => {
      const url = `http://127.0.0.1:${P.ui}/`;
      try {
        if (process.platform === 'win32') spawn('cmd.exe', ['/c', 'start', '', url], { detached: true, stdio: 'ignore', windowsHide: true }).unref();
        else if (process.platform === 'darwin') spawn('open', [url], { detached: true, stdio: 'ignore' }).unref();
        else spawn('xdg-open', [url], { detached: true, stdio: 'ignore' }).unref();
      } catch { /* sin navegador: la URL queda impresa */ }
    }, 700);
  }
  const shutdown = () => {
    try { ui.close(); } catch { /* noop */ }
    if (gateway) gateway.kill('SIGTERM');
    setTimeout(() => process.exit(0), 250);
  };
  process.on('SIGINT', shutdown);
  process.on('SIGTERM', shutdown);
  if (gateway) gateway.on('exit', (code) => { if (code && code !== 0) { console.error(`[TGD] gateway terminó con ${code}`); shutdown(); } });
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main();
}
