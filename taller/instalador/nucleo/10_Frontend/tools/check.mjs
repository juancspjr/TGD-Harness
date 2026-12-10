// TGD · tools/check.mjs — verificación reproducible del frontend.
// No es una opinión: puertos, read-only, placeholders, dependencias y negativa
// de supply-chain se miden y se guardan como artefacto en estado/FRONTEND_233/.
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { checkPorts } from '../start.mjs';
import { createServer } from '../gateway/server.mjs';
import { snapshot, evidenceInfo } from '../gateway/catalog.mjs';
import { openReadOnly, WORKSPACE_ROOT, closeAll } from '../gateway/db.mjs';
import { validateProposal, setProposalScope } from '../gateway/registry.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '..');
const OUT = path.join(WORKSPACE_ROOT, 'estado', 'FRONTEND_234');
const sha = (b) => createHash('sha256').update(b).digest('hex');
const argv = process.argv.slice(2);
const only = (name) => argv.includes(`--${name}`);

function listen(server) {
  return new Promise((resolve, reject) => {
    server.once('error', reject);
    server.listen(0, '127.0.0.1', () => resolve(server.address().port));
  });
}

async function testPorts() {
  const parent = await checkPorts('parent');
  const child = await checkPorts('child');
  const bad = [...parent.ports, ...child.ports].filter((p) => !p.free || p.avoid);
  return {
    id: 'ports', ok: bad.length === 0,
    detail: bad.length ? `ocupados/prohibidos: ${bad.map((b) => `${b.role}:${b.port}`).join(', ')}` : 'parent 7431/7433 y child 7432/7434 libres; ninguno en 3000/5173/8080/8000',
    data: { parent, child },
  };
}

async function testReadonly() {
  const before = snapshot('parent');
  if (!before.ok) return { id: 'readonly', ok: false, detail: `sin BD: ${before.error}`, data: before };
  const db = openReadOnly('parent');
  let writeThrow = false; let writeError = null;
  try { db.exec('CREATE TABLE __frontend_write_probe (x INTEGER)'); } catch (e) { writeThrow = true; writeError = String(e.message || e); }
  const server = createServer();
  const port = await listen(server);
  const base = `http://127.0.0.1:${port}`;
  const get = await fetch(`${base}/api/snapshot?scope=parent`).then((r) => r.json());
  const mutate = await fetch(`${base}/api/mutate`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: '{"x":1}' });
  const mutateBody = await mutate.json();
  server.close();
  const after = snapshot('parent');
  const ok = writeThrow && get.ok && mutate.status === 405 && mutateBody.code === 'READONLY_MUTACION_RECHAZADA'
    && after.gsh === before.gsh && get.read_only === true && get.query_only === true;
  return {
    id: 'readonly', ok,
    detail: ok ? `GSH invariante ${before.gsh.slice(0, 12)}…; POST /api/mutate → 405 READONLY_MUTACION_RECHAZADA; escritura directa → ${writeError.slice(0, 60)}` : 'falló una de las negativas de escritura',
    data: { before: before.gsh, after: after.gsh, mutate_status: mutate.status, mutate_code: mutateBody.code, write_throw: writeThrow, write_error: writeError, health: { read_only: get.read_only, query_only: get.query_only } },
  };
}

function walk(dir) {
  const out = [];
  for (const d of readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, d.name);
    if (d.isDirectory()) out.push(...walk(p));
    else out.push(p);
  }
  return out;
}

function testPlaceholders() {
  const files = walk(path.join(ROOT, 'ui')).filter((f) => /\.(mjs|html|css)$/.test(f));
  const reCode = /\b(TODO|FIXME|XXX)\b/;
  const reText = /\b(lorem ipsum|coming soon|próximamente|por implementar|texto de relleno)\b/i;
  const hits = [];
  for (const f of files) {
    const lines = readFileSync(f, 'utf8').split(/\r?\n/);
    lines.forEach((l, i) => {
      const clean = l.replace(/placeholder="[^"]*"/g, '').replace(/::placeholder.*$/g, '');
      if (reCode.test(clean) || reText.test(clean)) hits.push(`${path.relative(ROOT, f)}:${i + 1}: ${l.trim().slice(0, 120)}`);
    });
  }
  return {
    id: 'placeholders', ok: hits.length === 0,
    detail: hits.length ? `${hits.length} marcador(es) de relleno` : `0 placeholders en ${files.length} archivos de UI`,
    data: { files: files.length, hits },
  };
}

function testDependencies() {
  const pkg = JSON.parse(readFileSync(path.join(ROOT, 'package.json'), 'utf8'));
  const deps = Object.keys(pkg.dependencies || {}).length + Object.keys(pkg.devDependencies || {}).length;
  const files = walk(ROOT).filter((f) => /\.(mjs|js)$/.test(f) && !f.includes(`${path.sep}node_modules${path.sep}`));
  const external = [];
  const re = /(?:from\s+|import\s*\()\s*['"]([^'"]+)['"]/g;
  for (const f of files) {
    const txt = readFileSync(f, 'utf8');
    let m;
    while ((m = re.exec(txt))) {
      const s = m[1];
      if (s.startsWith('node:') || s.startsWith('.') || s.startsWith('/')) continue;
      external.push(`${path.relative(ROOT, f)} → ${s}`);
    }
  }
  const html = readFileSync(path.join(ROOT, 'ui', 'index.html'), 'utf8');
  const remote = /<(script|link)[^>]+(src|href)=["']https?:/i.test(html);
  const ok = deps === 0 && external.length === 0 && !remote;
  return {
    id: 'supply-chain-deps', ok,
    detail: ok ? '0 dependencias npm; 0 imports externos; 0 recursos remotos en el HTML' : `deps=${deps}, imports externos=${external.length}, remoto=${remote}`,
    data: { deps, external, remote },
  };
}

function testSupplyChain() {
  setProposalScope('parent');
  const base = { id: 'probe', clase: 'mcp', nombre: 'probe', fuente: 'npm:probe@1.2.3', contrato: 'npm:probe@1.2.3', negativa: 'MCP_UNAUTHORIZED', autoriza: 'ADR-011' };
  const cases = [
    { name: 'sin_contrato', p: { ...base, contrato: '' }, expect: 'SUPPLY_CHAIN_SIN_CONTRATO' },
    { name: 'sin_pin', p: { ...base, contrato: 'npm:probe@latest' }, expect: 'SUPPLY_CHAIN_SIN_PIN' },
    { name: 'sin_negativa', p: { ...base, negativa: '' }, expect: 'SUPPLY_CHAIN_SIN_NEGATIVA' },
    { name: 'sin_adr', p: { ...base, autoriza: '' }, expect: 'SUPPLY_CHAIN_SIN_ADR' },
    { name: 'valida', p: base, expect: null },
  ];
  const results = cases.map((c) => {
    const r = validateProposal(c.p);
    const codes = r.errors.map((e) => e.code);
    const ok = c.expect ? codes.includes(c.expect) : r.ok;
    return { name: c.name, ok, codes };
  });
  return {
    id: 'supply-chain-negative', ok: results.every((r) => r.ok),
    detail: results.map((r) => `${r.name}:${r.ok ? 'ok' : 'FALLO'}`).join(' · '),
    data: results,
  };
}

async function main() {
  const checks = [];
  if (only('ports')) checks.push(await testPorts());
  else if (only('readonly')) checks.push(await testReadonly());
  else if (only('placeholders')) checks.push(testPlaceholders());
  else if (only('deps')) checks.push(testDependencies());
  else if (only('supply-chain')) checks.push(testSupplyChain());
  else {
    checks.push(await testPorts());
    checks.push(await testReadonly());
    checks.push(testPlaceholders());
    checks.push(testDependencies());
    checks.push(testSupplyChain());
  }
  closeAll();
  const ok = checks.every((c) => c.ok);
  const report = {
    schema: 'TGD_FRONTEND_CHECK_V1',
    ok, profile: process.env.TGD_FRONTEND_PROFILE || 'parent',
    node: process.version, at: new Date().toISOString(),
    root: path.relative(WORKSPACE_ROOT, ROOT).replaceAll('\\', '/'),
    checks,
    evidencia: {
      db: evidenceInfo('taller/02_Base_Datos/tgd_core.db'),
      ports: evidenceInfo('estado/FRONTEND_233/PORTS.json'),
    },
  };
  mkdirSync(OUT, { recursive: true });
  const file = path.join(OUT, only('ports') ? 'PORTS.json' : 'CHECK.json');
  writeFileSync(file, JSON.stringify(report, null, 2), 'utf8');
  const digest = sha(readFileSync(file));
  if (argv.includes('--json') || !argv.length) console.log(JSON.stringify({ ok, file: path.relative(WORKSPACE_ROOT, file).replaceAll('\\', '/'), sha256: digest, checks: checks.map((c) => ({ id: c.id, ok: c.ok, detail: c.detail })) }, null, 2));
  else {
    for (const c of checks) console.log(`[${c.ok ? 'VERDE' : 'ROJO'}] ${c.id}: ${c.detail}`);
    console.log(`${ok ? 'VERDE' : 'ROJO'} · ${path.relative(WORKSPACE_ROOT, file)} · sha256 ${digest}`);
  }
  process.exit(ok ? 0 : 1);
}

main().catch((e) => { console.error('[check] ERROR', e); process.exit(2); });
