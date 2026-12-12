// TGD · tools/needs_measure.mjs — H-D7: ≥5 necesidades con fuente gobernada.
import { writeFileSync, mkdirSync } from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
const __ws = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '..');

const ROOT = process.env.TGD_WORKSPACE || __ws;
const OUT = path.join(ROOT, 'estado', 'FRONTEND_234');
const API = 'http://127.0.0.1:7433';
const sha = (t) => createHash('sha256').update(t).digest('hex');
const get = (p) => fetch(API + p).then(async (r) => ({ status: r.status, body: await r.json() }));
const before = await get('/api/snapshot?scope=parent');
const needs = await get('/api/needs');
const items = needs.body.items || [];
const priority = Object.fromEntries(items.map((x) => [x.id, x.priority_default]));
const r = await fetch(API + '/api/needs/prioritize', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ priorities: priority }) }).then(async (x) => ({ status: x.status, body: await x.json() }));
const after = await get('/api/snapshot?scope=parent');
const report = {
  schema: 'TGD_NEEDS_MEASURE_V1', at: new Date().toISOString(),
  count: items.length,
  items: items.map((x) => ({ id: x.id, title: x.title, source: x.source, cost: x.cost, verify: x.verify, priority: x.priority_default, status: x.status })),
  all_with_source: items.every((x) => !!x.source && !!x.cost && !!x.verify),
  proposal: { status: r.status, archivo: r.body.archivo, sha256: r.body.sha256, ok: r.status === 201 && !!r.body.sha256 },
  gsh_invariante: before.body.gsh === after.body.gsh,
  ok: items.length >= 5 && items.every((x) => !!x.source) && r.status === 201 && before.body.gsh === after.body.gsh,
};
mkdirSync(OUT, { recursive: true });
const file = path.join(OUT, 'NEEDS.json');
writeFileSync(file, JSON.stringify(report, null, 2), 'utf8');
console.log(JSON.stringify({ file: path.relative(ROOT, file).replaceAll('\\', '/'), ok: report.ok, count: report.count, proposal: report.proposal, gsh_invariante: report.gsh_invariante, sha256: sha(JSON.stringify(report)) }, null, 2));
