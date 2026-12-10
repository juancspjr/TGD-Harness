// TGD · gateway/backup.mjs — diff de auditoría BAJO DEMANDA (H-C5b aceptada).
// Lectura pura: ningún snapshot, ninguna escritura, ninguna métrica de progreso.
// Lee solo el directorio central y una muestra acotada de entradas; el ZIP de
// 472 MB nunca se carga entero en memoria. Fuente nombrada + sha256 (D-2).
import { openSync, readSync, closeSync, statSync, readFileSync, existsSync, readdirSync } from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { inflateRawSync } from 'node:zlib';
import { WORKSPACE_ROOT, TALLER_ROOT } from './db.mjs';

const SOURCE_PATH = path.join(TALLER_ROOT, '10_Frontend', 'backup.source.json');
const MAX_SAMPLE = 80;
const MAX_BYTES = 256 * 1024;
let hashCache = null;

function sha(buf) { return createHash('sha256').update(buf).digest('hex'); }

function source() {
  const j = JSON.parse(readFileSync(SOURCE_PATH, 'utf8').replace(/^\uFEFF/, ''));
  if (!j.archivo || !/^[0-9a-f]{64}$/.test(j.sha256)) throw Object.assign(new Error('BACKUP_FUENTE_INVALIDA'), { code: 'BACKUP_FUENTE_INVALIDA' });
  return j;
}

function hashFile(p) {
  const st = statSync(p);
  if (hashCache && hashCache.size === st.size && hashCache.mtimeMs === st.mtimeMs && hashCache.path === p) return hashCache.sha;
  const fd = openSync(p, 'r');
  const h = createHash('sha256');
  const buf = Buffer.allocUnsafe(1024 * 1024);
  try {
    let n;
    while ((n = readSync(fd, buf, 0, buf.length, null)) > 0) h.update(buf.subarray(0, n));
  } finally { closeSync(fd); }
  const out = h.digest('hex');
  hashCache = { path: p, size: st.size, mtimeMs: st.mtimeMs, sha: out };
  return out;
}

function centralIndex(fd, size) {
  const tailLen = Math.min(size, 66_000);
  const tail = Buffer.allocUnsafe(tailLen);
  readSync(fd, tail, 0, tailLen, size - tailLen);
  let eocd = -1;
  for (let i = tail.length - 22; i >= 0; i -= 1) if (tail.readUInt32LE(i) === 0x06054b50) { eocd = i; break; }
  if (eocd < 0) throw Object.assign(new Error('ZIP_SIN_EOCD'), { code: 'ZIP_SIN_EOCD' });
  const count = tail.readUInt16LE(eocd + 10);
  const cdSize = tail.readUInt32LE(eocd + 12);
  const cdOff = tail.readUInt32LE(eocd + 16);
  const cd = Buffer.allocUnsafe(cdSize);
  readSync(fd, cd, 0, cdSize, cdOff);
  const entries = new Map();
  let p = 0;
  for (let i = 0; i < count; i += 1) {
    if (cd.readUInt32LE(p) !== 0x02014b50) break;
    const method = cd.readUInt16LE(p + 10);
    const crc = cd.readUInt32LE(p + 16);
    const compSize = cd.readUInt32LE(p + 20);
    const rawSize = cd.readUInt32LE(p + 24);
    const nameLen = cd.readUInt16LE(p + 28);
    const extraLen = cd.readUInt16LE(p + 30);
    const commentLen = cd.readUInt16LE(p + 32);
    const localOff = cd.readUInt32LE(p + 42);
    const name = cd.subarray(p + 46, p + 46 + nameLen).toString('utf8');
    if (name.startsWith('taller/') && !name.endsWith('/')) {
      entries.set(name.slice('taller/'.length), { name, method, crc, compSize, rawSize, localOff });
    }
    p += 46 + nameLen + extraLen + commentLen;
  }
  return entries;
}

function readEntry(fd, e) {
  const head = Buffer.allocUnsafe(30);
  readSync(fd, head, 0, 30, e.localOff);
  if (head.readUInt32LE(0) !== 0x04034b50) throw Object.assign(new Error('ZIP_LOCAL_INVALIDO'), { code: 'ZIP_LOCAL_INVALIDO' });
  const start = e.localOff + 30 + head.readUInt16LE(26) + head.readUInt16LE(28);
  const body = Buffer.allocUnsafe(e.compSize);
  readSync(fd, body, 0, e.compSize, start);
  return e.method === 0 ? body : (e.method === 8 ? inflateRawSync(body) : null);
}

function walk(dir, out = [], depth = 0) {
  if (depth > 5 || out.length > 4000) return out;
  let items = [];
  try { items = readdirSync(dir); } catch { return out; }
  for (const it of items) {
    const p = path.join(dir, it);
    try {
      const st = statSync(p);
      if (st.isDirectory()) walk(p, out, depth + 1);
      else if (st.isFile() && st.size <= MAX_BYTES) out.push(p);
    } catch { /* archivo desaparecido */ }
  }
  return out;
}


export function backupDiff({ limit = MAX_SAMPLE } = {}) {
  const src = source();
  const zipPath = path.join(WORKSPACE_ROOT, src.archivo);
  if (!existsSync(zipPath)) return { ok: false, code: 'BACKUP_NO_DISPONIBLE', fuente: src };
  const st = statSync(zipPath);
  if (st.size !== src.bytes) return { ok: false, code: 'BACKUP_SHA_DIVERGE', detalle: 'tamaño distinto al registrado', fuente: src };
  const sha256 = hashFile(zipPath);
  if (sha256 !== src.sha256) return { ok: false, code: 'BACKUP_SHA_DIVERGE', detalle: 'sha distinto al registrado', sha256, fuente: src };
  const fd = openSync(zipPath, 'r');
  let entries;
  try { entries = centralIndex(fd, st.size); } finally { closeSync(fd); }
  const live = walk(path.join(TALLER_ROOT, '10_Frontend')).concat(walk(path.join(TALLER_ROOT, '01_Motor_SSoT')));
  const cap = Math.max(1, Math.min(Number(limit) || MAX_SAMPLE, 200));
  const rows = [];
  let identical = 0; let modified = 0; let added = 0;
  for (const p of live) {
    const rel = path.relative(TALLER_ROOT, p).replaceAll('\\', '/');
    const e = entries.get(rel);
    if (!e) { added += 1; continue; }
    if (e.rawSize > MAX_BYTES) continue;
    const fdr = openSync(zipPath, 'r');
    let raw;
    try { raw = readEntry(fdr, e); } finally { closeSync(fdr); }
    if (!raw) continue;
    const zipSha = sha(raw);
    const liveSha = sha(readFileSync(p));
    if (zipSha === liveSha) identical += 1;
    else { modified += 1; rows.push({ ruta: rel, estado: 'modificado', sha_backup: zipSha, sha_vivo: liveSha }); }
    if (rows.length >= cap) break;
  }
  const missing = [...entries.keys()].filter((rel) => !existsSync(path.join(TALLER_ROOT, rel))).length;
  return {
    ok: true, schema: 'TGD_BACKUP_DIFF_V1', at: new Date().toISOString(),
    fuente: { archivo: src.archivo, bytes: st.size, sha256 },
    alcance: 'deriva acumulada · NO es progreso gobernado',
    conteo: {
      entradas_backup_taller: entries.size, archivos_vivos_considerados: live.length,
      identicos: identical, modificados: modified, anadidos_vivos: added, ausentes_en_vivo: missing,
      muestra: rows.length, limite: cap,
    },
    filas: rows,
    nota: 'Muestra acotada de archivos pequeños; no se comparan binarios grandes ni se Infieren cambios gobernados.',
  };
}
