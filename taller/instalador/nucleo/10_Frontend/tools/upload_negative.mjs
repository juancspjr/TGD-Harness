// TGD · tools/upload_negative.mjs — H-D5: límites de upload/explorador + GSH.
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
const post = (p, body) => fetch(API + p, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) }).then(async (r) => ({ status: r.status, body: await r.json() }));

const before = await get('/api/snapshot?scope=parent');
const traversal = await post('/api/intake/upload', { name: '../evil.md', mime: 'text/markdown', size: 10, dataBase64: Buffer.from('# x').toString('base64') });
const valid = await post('/api/intake/upload', { name: 'negativa-234.md', mime: 'text/markdown', size: 24, dataBase64: Buffer.from('# prueba H-D5 negativa\n').toString('base64') });
const explorer = await get('/api/files');
const readTraversal = await get('/api/files/read?path=../../AGENTS.md');
const write = await post('/api/files/write', { path: 'taller/AGENTS.md', content: 'x' });
const after = await get('/api/snapshot?scope=parent');
const report = {
  schema: 'TGD_UPLOAD_NEGATIVE_V1', at: new Date().toISOString(),
  gsh_before: before.body.gsh, gsh_after: after.body.gsh, gsh_invariante: before.body.gsh === after.body.gsh,
  traversal: { status: traversal.status, code: traversal.body.code, ok: traversal.status === 422 && traversal.body.code === 'UPLOAD_RUTA_INVALIDA' },
  write: { status: write.status, code: write.body.code, ok: write.status === 405 && write.body.code === 'EXPLORADOR_READONLY' },
  read_traversal: { status: readTraversal.status, code: readTraversal.body.code, ok: readTraversal.body.code === 'EXPLORADOR_RUTA_INVALIDA' },
  valid: { status: valid.status, archivo: valid.body.archivo, sha256: valid.body.sha256, propuesta: valid.body.propuesta, ok: valid.status === 201 && String(valid.body.archivo).startsWith('estado/INTAKE_234/uploads/') && /^[0-9a-f]{64}$/.test(String(valid.body.sha256)) },
  explorer: { entries: explorer.body.entries?.length || 0, has_gobernado: (explorer.body.entries || []).some((e) => e.status === 'gobernado'), has_propuesta: (explorer.body.entries || []).some((e) => e.status === 'propuesta') },
  ok: before.body.gsh === after.body.gsh && traversal.body.code === 'UPLOAD_RUTA_INVALIDA' && write.status === 405 && readTraversal.body.code === 'EXPLORADOR_RUTA_INVALIDA' && valid.status === 201,
};
mkdirSync(OUT, { recursive: true });
const file = path.join(OUT, 'UPLOAD.json');
writeFileSync(file, JSON.stringify(report, null, 2), 'utf8');
console.log(JSON.stringify({ file: path.relative(ROOT, file).replaceAll('\\', '/'), ok: report.ok, gsh_invariante: report.gsh_invariante, traversal: report.traversal.code, write: report.write.code, read_traversal: report.read_traversal.code, valid: report.valid.archivo, sha256: sha(JSON.stringify(report)) }, null, 2));
