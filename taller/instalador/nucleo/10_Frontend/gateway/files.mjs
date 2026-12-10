// TGD · gateway/files.mjs — upload SOLO a estado/INTAKE_234 + explorador read-only.
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { WORKSPACE_ROOT, TALLER_ROOT } from './db.mjs';

export const INTAKE_ROOT = path.join(WORKSPACE_ROOT, 'estado', 'INTAKE_234');
export const UPLOAD_ROOT = path.join(INTAKE_ROOT, 'uploads');
export const PROPOSAL_ROOT = path.join(WORKSPACE_ROOT, 'estado', 'PROPUESTAS_FRONTEND');
const MAX_UPLOAD = 8 * 1024 * 1024;
const TEXT_EXT = /\.(md|txt|json|jsonl|csv|tsv|log|yml|yaml|html|css|js|mjs|ts|py|sql)$/i;
const ALLOWED_EXT = /\.(md|txt|json|jsonl|csv|tsv|log|yml|yaml|html|css|js|mjs|ts|py|sql|pdf|png|jpg|jpeg|webp|svg)$/i;

function sha(buf) { return createHash('sha256').update(buf).digest('hex'); }
function rel(p) { return path.relative(WORKSPACE_ROOT, p).replaceAll('\\', '/'); }

export function classify(p) {
  const s = rel(p);
  if (/(^|\/)(\.graphflow|node_modules|__pycache__)(\/|$)/.test(s) || /(^|\/)--help$/.test(s) || /^spec_[^/]+\.json$/.test(path.basename(s))) return { status: 'ruido', reason: 'caché/plantilla/spec de raíz sin referencia' };
  if (s.startsWith('taller/10_Frontend')) return { status: 'gobernado', reason: 'frontend absorbido (entidades/reglas/tareas)' };
  if (s.startsWith('taller/')) return { status: 'gobernado', reason: 'perímetro del taller' };
  if (s.startsWith('estado/PROPUESTAS_FRONTEND') || s.startsWith('estado/INTAKE_234')) return { status: 'propuesta', reason: 'outbox de intake; no es SSoT' };
  if (s.startsWith('estado/FRONTEND_233') || s.startsWith('estado/FRONTEND_234') || s.includes('/04_Evidencia')) return { status: 'evidencia', reason: 'medición/evidencia, no estado' };
  return { status: 'proyecto', reason: 'workspace libre' };
}

export function tree(limit = 900) {
  const roots = [
    { p: path.join(TALLER_ROOT, '10_Frontend'), d: 0 },
    { p: path.join(TALLER_ROOT, '07_Mecanismos_Dominio'), d: 0 },
    { p: path.join(TALLER_ROOT, '09_PROMO_HUB'), d: 0 },
    { p: path.join(WORKSPACE_ROOT, 'estado', 'PROPUESTAS_FRONTEND'), d: 0 },
    { p: INTAKE_ROOT, d: 0 },
    { p: path.join(WORKSPACE_ROOT, 'promo_hub'), d: 0 },
  ];
  const out = [];
  const walk = (p, depth, base) => {
    if (out.length >= limit) return;
    if (!existsSync(p)) return;
    let st;
    try { st = statSync(p); } catch { return; }
    const c = classify(p);
    out.push({ path: rel(p), name: path.basename(p), dir: st.isDirectory(), depth, bytes: st.isDirectory() ? null : st.size, mtime: st.mtime.toISOString(), status: c.status, reason: c.reason });
    if (!st.isDirectory() || depth >= 3) return;
    let ents = [];
    try { ents = readdirSync(p, { withFileTypes: true }); } catch { return; }
    for (const e of ents.sort((a, b) => Number(b.isDirectory()) - Number(a.isDirectory()) || a.name.localeCompare(b.name))) {
      if (e.name === '__pycache__' || e.name === 'node_modules' || e.name === '.git') continue;
      walk(path.join(p, e.name), depth + 1, base);
    }
  };
  for (const r of roots) walk(r.p, r.d, r.p);
  return { ok: true, root: rel(TALLER_ROOT), entries: out, count: out.length, truncated: out.length >= limit, generated_at: new Date().toISOString() };
}

export function readPreview(relPath) {
  const clean = String(relPath || '').replaceAll('\\', '/').replace(/^\/+/, '');
  if (!clean || clean.includes('..')) return { ok: false, code: 'EXPLORADOR_RUTA_INVALIDA' };
  const cands = [path.resolve(TALLER_ROOT, clean), path.resolve(WORKSPACE_ROOT, clean)];
  for (const p of cands) {
    if (!p.startsWith(TALLER_ROOT) && !p.startsWith(WORKSPACE_ROOT)) continue;
    if (!existsSync(p) || !statSync(p).isFile()) continue;
    if (/(^|\/)(\.graphflow|node_modules|__pycache__)(\/|$)/.test(rel(p))) return { ok: false, code: 'EXPLORADOR_RUIDO' };
    const st = statSync(p);
    if (st.size > 512 * 1024) return { ok: true, meta: { path: rel(p), bytes: st.size, mtime: st.mtime.toISOString() }, binary: true, text: null, note: 'archivo grande: solo metadatos' };
    const buf = readFileSync(p);
    const text = TEXT_EXT.test(p) ? buf.toString('utf8') : null;
    return { ok: true, meta: { path: rel(p), bytes: st.size, mtime: st.mtime.toISOString() }, binary: text === null, text, note: text === null ? 'binario: solo metadatos' : 'lectura read-only' };
  }
  return { ok: false, code: 'EXPLORADOR_NO_EXISTE' };
}

export function upload({ name, mime, dataBase64, size } = {}) {
  const raw = String(name || '').trim();
  if (!raw || raw.includes('/') || raw.includes('\\') || raw.includes('..')) return { ok: false, code: 'UPLOAD_RUTA_INVALIDA', detalle: 'el nombre debe ser un basename sin path traversal' };
  if (!ALLOWED_EXT.test(raw)) return { ok: false, code: 'UPLOAD_EXTENSION_NO_PERMITIDA', detalle: 'md/txt/json/csv/pdf/png/jpg/webp/svg' };
  if (!dataBase64 || typeof dataBase64 !== 'string') return { ok: false, code: 'UPLOAD_SIN_CONTENIDO' };
  let buf;
  try { buf = Buffer.from(dataBase64, 'base64'); } catch { return { ok: false, code: 'UPLOAD_BASE64_INVALIDO' }; }
  if (!buf.length) return { ok: false, code: 'UPLOAD_VACIO' };
  if (buf.length > MAX_UPLOAD || Number(size || 0) > MAX_UPLOAD) return { ok: false, code: 'UPLOAD_DEMASIADO_GRANDE', detalle: `máximo ${MAX_UPLOAD} B` };
  const hash = sha(buf);
  const safe = raw.replace(/[^A-Za-z0-9._-]+/g, '_').slice(0, 90);
  mkdirSync(UPLOAD_ROOT, { recursive: true });
  const dest = path.join(UPLOAD_ROOT, `${hash.slice(0, 16)}-${safe}`);
  if (!dest.startsWith(UPLOAD_ROOT + path.sep)) return { ok: false, code: 'UPLOAD_FUERA_DE_INTAKE' };
  writeFileSync(dest, buf);
  mkdirSync(PROPOSAL_ROOT, { recursive: true });
  const prop = path.join(PROPOSAL_ROOT, `upload-${hash.slice(0, 16)}-${Date.now()}.json`);
  const receipt = {
    schema: 'TGD_INTAKE_UPLOAD_V1', estado: 'PROPUESTA', no_es_instalacion: true,
    archivo: rel(dest), sha256: hash, bytes: buf.length, mime: String(mime || ''),
    original: raw, gate: 'la UI no instala: la propuesta entra por preflight → amend',
    creada: new Date().toISOString(),
  };
  writeFileSync(prop, JSON.stringify(receipt, null, 2), 'utf8');
  return { ok: true, ...receipt, propuesta: rel(prop), texto: TEXT_EXT.test(raw) ? buf.toString('utf8') : null };
}

export function uploads() {
  if (!existsSync(UPLOAD_ROOT)) return { ok: true, items: [] };
  return {
    ok: true,
    items: readdirSync(UPLOAD_ROOT).map((f) => {
      const p = path.join(UPLOAD_ROOT, f); const st = statSync(p);
      return { archivo: rel(p), name: f, bytes: st.size, mtime: st.mtime.toISOString(), sha256: sha(readFileSync(p)) };
    }).sort((a, b) => b.mtime.localeCompare(a.mtime)),
  };
}
