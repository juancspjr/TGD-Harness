// TGD · gateway/db.mjs — apertura ESTRICTAMENTE read-only de la BD gobernada.
// Sin escritura, sin migraciones, sin PRAGMA que cambie estado persistente.
// Fuente: Node 24 node:sqlite; la conexión se abre con readOnly y query_only.
import { DatabaseSync } from 'node:sqlite';
import { existsSync, statSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
export const FRONTEND_ROOT = path.resolve(HERE, '..');
export const PROFILE = process.env.TGD_FRONTEND_PROFILE === 'child' ? 'child' : 'parent';

// Dos disposiciones posibles:
//  - padre:     <workspace>/taller/10_Frontend  (BD en ../../taller/02_Base_Datos)
//  - instalado: <destino>/10_Frontend           (BD en ../02_Base_Datos)
// La distinción no se adivina por la existencia de ../02_Base_Datos (en el padre
// también existe): se reconoce el workspace padre por su AGENTS.md y taller/.
const IS_PARENT_LAYOUT = existsSync(path.resolve(FRONTEND_ROOT, '..', '..', 'taller', '02_Base_Datos', 'tgd_core.db'))
  && existsSync(path.resolve(FRONTEND_ROOT, '..', '..', 'AGENTS.md'));
export const LAYOUT = IS_PARENT_LAYOUT ? 'parent' : 'installed';
export const WORKSPACE_ROOT = IS_PARENT_LAYOUT
  ? path.resolve(FRONTEND_ROOT, '..', '..')
  : path.resolve(FRONTEND_ROOT, '..');
export const TALLER_ROOT = IS_PARENT_LAYOUT
  ? path.resolve(FRONTEND_ROOT, '..', '..', 'taller')
  : path.resolve(FRONTEND_ROOT, '..');

const MAIN_DB = path.resolve(TALLER_ROOT, '02_Base_Datos', 'tgd_core.db');

const CHILD_DB = LAYOUT === 'installed'
  ? MAIN_DB
  : path.resolve(TALLER_ROOT, '08_Hijo', '02_Base_Datos', 'tgd_core.db');

export function dbPath(scope = 'parent') {
  return scope === 'child' ? CHILD_DB : MAIN_DB;
}

export function dbAvailable(scope = 'parent') {
  const p = dbPath(scope);
  return existsSync(p) && statSync(p).isFile();
}

const cache = new Map();

export function openReadOnly(scope = 'parent') {
  const p = dbPath(scope);
  const hit = cache.get(p);
  if (hit) return hit;
  if (!dbAvailable(scope)) {
    const err = new Error(`DB_NO_DISPONIBLE:${p}`);
    err.code = 'DB_NO_DISPONIBLE';
    throw err;
  }
  const db = new DatabaseSync(p, { readOnly: true });
  db.exec('PRAGMA query_only = ON');
  const q = db.prepare('PRAGMA query_only').get();
  if (!q || Number(Object.values(q)[0]) !== 1) {
    db.close();
    throw new Error('READONLY_NO_CONFIRMADO');
  }
  cache.set(p, db);
  return db;
}

export function closeAll() {
  for (const db of cache.values()) {
    try { db.close(); } catch { /* ya cerrada */ }
  }
  cache.clear();
}

export function tableExists(scope, name) {
  const db = openReadOnly(scope);
  return !!db.prepare(
    "SELECT 1 FROM sqlite_master WHERE type IN ('table','view') AND name = ? LIMIT 1"
  ).get(name);
}

export function columns(scope, name) {
  if (!tableExists(scope, name)) return [];
  const db = openReadOnly(scope);
  return db.prepare(`PRAGMA table_info("${String(name).replaceAll('"', '""')}")`).all().map((r) => r.name);
}

export function one(scope, sql, params = []) {
  const db = openReadOnly(scope);
  return db.prepare(sql).get(...params) || null;
}

export function all(scope, sql, params = []) {
  const db = openReadOnly(scope);
  return db.prepare(sql).all(...params);
}
