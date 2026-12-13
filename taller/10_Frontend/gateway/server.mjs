// TGD · gateway/server.mjs — API local read-only + SSE + outbox de propuestas.
// No escribe la BD gobernada. Solo GET/HEAD; POST únicamente a intake/propuestas,
// que escriben JSON en estado/PROPUESTAS_FRONTEND (fuera del SSoT).
import http from 'node:http';
import { execFile, spawn } from 'node:child_process';
import { appendFileSync, cpSync, createWriteStream, existsSync, mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import {
  SCHEMA, snapshot, graph, chain, rejects, negatives, incidents, incident,
  metrics, constitution, status, evidenceInfo, flowMap,
} from './catalog.mjs';
import { registry, buildProposal, proposalsList } from './registry.mjs';
import { detectHarness } from './harness.mjs';
import { analyzeIntake } from './intake.mjs';
import { hierarchy } from './hierarchy.mjs';
import { tree as fileTree, readPreview, upload as uploadFile, uploads as uploadList } from './files.mjs';
import { collectSession, exportSession, verifyExport } from './session.mjs';
import { backupDiff } from './backup.mjs';
import { listForUi, revalidate } from './interpretations.mjs';
import { needsState } from './needs_state.mjs';
import { WORKSPACE_ROOT, TALLER_ROOT, dbAvailable, PROFILE, closeAll, all, one, tableExists } from './db.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const PORTS = JSON.parse(readFileSync(path.resolve(HERE, '..', 'ports.json'), 'utf8'));
const PROPOSALS = path.join(WORKSPACE_ROOT, 'estado', 'PROPUESTAS_FRONTEND');
const ALLOWED_ORIGINS = new Set(['http://127.0.0.1:7431', 'http://127.0.0.1:7432', 'http://localhost:7431', 'http://localhost:7432']);
const MAX_BODY = 12 * 1024 * 1024;
const STARTED = Date.now();
const rejectedMutations = [];

import { cleanDeep } from './text.mjs';

function sha(t) { return createHash('sha256').update(t).digest('hex'); }

// Dataset (BATOPT): la salud/exportacion viven en el motor (tgd_dataset_health.py,
// solo lectura de BD salvo la escritura del dataset en estado/). El gateway
// solo lo invoca y publica el manifiesto; ningun secreto pasa por aqui.
const PYEXE = process.env.TGD_PYTHON || (existsSync('C:\\Python315\\python.exe') ? 'C:\\Python315\\python.exe' : 'python');
function runPythonDataset(args) {
  return new Promise((resolve) => {
    execFile(PYEXE, ['-B', path.join(TALLER_ROOT, '01_Motor_SSoT', 'tgd_dataset_health.py'), ...args],
      { cwd: TALLER_ROOT, timeout: 180000, env: process.env, maxBuffer: 16 * 1024 * 1024 }, (err, stdout, stderr) => {
        if (err) resolve({ ok: false, error: String(stderr || err.message || '').slice(0, 300) });
        else {
          let data = null;
          try { data = JSON.parse(stdout); } catch { /* modo exportar: texto */ }
          resolve({ ok: true, data, stdout: String(stdout || '').slice(0, 500) });
        }
      });
  });
}
// Caché por GSH (ADR-HQ-COBERTURA-CACHE): el mapa de cobertura solo cambia
// cuando cambia el estado gobernado; misma GSH = mismo mapa, sin recalcular
// el subproceso Python. GSH distinta recalcula siempre (nunca rancio).
let coberturaCache = { gsh: null, data: null };
function runPythonCobertura(scope = 'parent') {
  let gshKey = null;
  try { gshKey = one(scope, "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'")?.value || null; } catch { gshKey = null; }
  if (gshKey && coberturaCache.gsh === gshKey && coberturaCache.data) {
    return Promise.resolve({ ok: true, data: coberturaCache.data, desde_cache: true, gsh: gshKey });
  }
  return new Promise((resolve) => {
    execFile(PYEXE, ['-B', path.join(TALLER_ROOT, '01_Motor_SSoT', 'tgd_cobertura.py'), '--json'],
      { cwd: TALLER_ROOT, timeout: 180000, env: process.env, maxBuffer: 16 * 1024 * 1024 }, (err, stdout, stderr) => {
        if (err) resolve({ ok: false, error: String(stderr || err.message || '').slice(0, 300) });
        else {
          let data = null;
          try { data = JSON.parse(stdout); } catch { data = null; }
          if (data !== null && gshKey) coberturaCache = { gsh: gshKey, data };
          resolve({ ok: data !== null, data, desde_cache: false, gsh: gshKey, error: data === null ? 'salida JSON invalida de tgd_cobertura' : null });
        }
      });
  });
}
// Acciones por script (ADR-HQ-ACCIONES-SCRIPT): whitelist cerrada de
// herramientas gobernadas del motor. Sin input del usuario en el comando,
// sin SQL: el gateway solo ejecuta el script y devuelve su salida. El
// paquete completo (tgd_package) corre como job unico en segundo plano.
const _motorPy = (n) => path.join(TALLER_ROOT, '01_Motor_SSoT', n);
const ACCIONES = {
  validar: { args: ['-B', _motorPy('tgd_validate.py'), '--json', '--sin-diario'], cwd: TALLER_ROOT, timeout: 180000 },
  proceso: { args: ['-B', _motorPy('tgd_proceso.py'), '--json'], cwd: TALLER_ROOT, timeout: 180000 },
  limpiar: { args: ['-B', _motorPy('tgd_proceso.py'), '--limpiar-copias', '--json'], cwd: TALLER_ROOT, timeout: 180000 },
  regen: { script: path.join(WORKSPACE_ROOT, 'estado', 'HQ_234', 'regen.py'), cwd: WORKSPACE_ROOT, timeout: 600000 },
};
const PAQUETE_LOG = path.join(WORKSPACE_ROOT, 'estado', 'HQ_234', 'ACCION_PAQUETE.log');
const HISTORIAL_LOG = path.join(WORKSPACE_ROOT, 'estado', 'HQ_234', 'ACCIONES_HISTORIAL.jsonl');
// Historial de acciones (ADR-HQ-ACCIONES-HISTORIAL): cada ejecucion por boton
// queda en estado/ con ts, accion, rc y duracion. Fuera del SSoT, como el outbox.
function registrarAccion(accion, rc, duracion_s) {
  try {
    mkdirSync(path.dirname(HISTORIAL_LOG), { recursive: true });
    appendFileSync(HISTORIAL_LOG, JSON.stringify({ ts: new Date().toISOString(), accion, rc: rc ?? null, duracion_s: duracion_s ?? null }) + '\n', 'utf8');
  } catch { /* el historial nunca rompe la accion */ }
}
function leerHistorial(limit = 20) {
  try {
    const lineas = readFileSync(HISTORIAL_LOG, 'utf8').split(/\r?\n/).filter(Boolean).slice(-limit);
    return lineas.map((l) => { try { return JSON.parse(l); } catch { return null; } }).filter(Boolean);
  } catch { return []; }
}
let paqueteJob = { running: false, started_at: null, finished_at: null, rc: null, pid: null, cancelled: false, ref_bytes: null };
let paqueteChild = null;
function runAccion(nombre, accion) {
  const t0 = Date.now();
  const args = accion.args || ['-B', accion.script];
  return new Promise((resolve) => {
    execFile(PYEXE, args, { cwd: accion.cwd, timeout: accion.timeout, env: process.env, maxBuffer: 16 * 1024 * 1024 }, (err, stdout, stderr) => {
      const salida = String(stdout || '') + String(stderr || '');
      resolve({ ok: !err, rc: err ? (typeof err.code === 'number' ? err.code : -1) : 0, duracion_s: Math.round((Date.now() - t0) / 1000), salida: salida.slice(-4000) });
    });
  });
}
function datasetVigente() {
  const base = path.join(WORKSPACE_ROOT, 'estado');
  let dirs = [];
  try { dirs = readdirSync(base).filter((f) => /^DATASET_v\d+$/.test(f)).sort((a, b) => parseInt(a.slice(9), 10) - parseInt(b.slice(9), 10)); } catch { return null; }
  if (!dirs.length) return null;
  const dir = dirs[dirs.length - 1];
  try {
    const m = JSON.parse(readFileSync(path.join(base, dir, 'manifiesto.json'), 'utf8'));
    return { version: dir, gsh: m.gsh, archivos: m.archivos, duplicadas_excluidas: m.specs_duplicadas_excluidas ?? null, rango_ts_specs: m.rango_ts_specs || null, split_temporal: m.split_temporal || null, rutas_post_redaccion: m.rutas_post_redaccion ?? null, rutas_redactadas: m.rutas_redactadas ?? null };
  } catch { return { version: dir }; }
}
function siguienteVersionDataset() {
  const base = path.join(WORKSPACE_ROOT, 'estado');
  let n = 0;
  try { for (const f of readdirSync(base)) { const m = /^DATASET_v(\d+)$/.exec(f); if (m) n = Math.max(n, Number(m[1])); } } catch { /* sin dir */ }
  return `DATASET_v${n + 1}`;
}
function json(res, code, obj, origin) {
  const body = JSON.stringify(cleanDeep(obj));
  const headers = {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store',
    'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'no-referrer',
    'Content-Length': Buffer.byteLength(body),
  };
  if (origin && ALLOWED_ORIGINS.has(origin)) {
    headers['Access-Control-Allow-Origin'] = origin;
    headers.Vary = 'Origin';
  }
  res.writeHead(code, headers);
  res.end(body);
}
function text(res, code, body, type = 'text/plain; charset=utf-8') {
  res.writeHead(code, { 'Content-Type': type, 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff' });
  res.end(body);
}
function readBody(req, maxBytes = MAX_BODY) {
  return new Promise((resolve, reject) => {
    let n = 0; const chunks = [];
    req.on('data', (c) => {
      n += c.length;
      if (n > maxBytes) { reject(Object.assign(new Error('BODY_DEMASIADO_GRANDE'), { code: 'BODY_DEMASIADO_GRANDE' })); req.destroy(); return; }
      chunks.push(c);
    });
    req.on('end', () => {
      try {
        const raw = Buffer.concat(chunks).toString('utf8');
        resolve(raw ? JSON.parse(raw) : {});
      } catch (e) { reject(Object.assign(new Error('JSON_INVALIDO'), { code: 'JSON_INVALIDO' })); }
    });
    req.on('error', reject);
  });
}
function scopeOf(url) {
  const s = url.searchParams.get('scope');
  return s === 'child' ? 'child' : 'parent';
}

const FIXTURES = [
  {
    id: 'promo_hub', title: 'PROMO-HUB · README de dominio', stack: 'Node 24 + SQLite (sin dependencias)',
    file: 'taller/09_PROMO_HUB/README.md',
    why: 'documento real del dominio que ya pasó por la puerta; sirve para medir reglas y gaps sin inventar texto',
  },
  {
    id: 'promo_hub_descriptor', title: 'PROMO-HUB · descriptor estructurado', stack: 'Node 24 + SQLite (sin dependencias)',
    file: 'taller/07_Mecanismos_Dominio/descriptor_promo_hub.json',
    why: '28 reglas con cotejo SQL y negativa declarada; mide el intake estructurado contra el descriptor real',
  },
];

function fixtureBody(f) {
  const p = path.join(WORKSPACE_ROOT, f.file);
  if (!existsSync(p)) return null;
  const txt = readFileSync(p, 'utf8');
  return { ...f, text: txt, sha256: sha(txt), bytes: Buffer.byteLength(txt) };
}

function saveIntakeProposal(proposal) {
  mkdirSync(PROPOSALS, { recursive: true });
  const id = `intake-${(proposal.titulo || 'documento').toLowerCase().replace(/[^a-z0-9]+/g, '-').slice(0, 48)}`;
  const name = `${new Date().toISOString().replace(/[:.]/g, '-')}-${id}.json`;
  const file = path.join(PROPOSALS, name);
  const body = { ...proposal, creada: new Date().toISOString(), gate: 'tgd_preflight.py <spec> → tgd_amend.py <spec> --expect-hash <GSH>' };
  writeFileSync(file, JSON.stringify(body, null, 2), 'utf8');
  return {
    ok: true, estado: 'PROPUESTA',
    archivo: path.relative(WORKSPACE_ROOT, file).replaceAll('\\', '/'),
    sha256: sha(readFileSync(file)), bytes: statSync(file).size,
    gate: body.gate,
    advertencia: 'No se escribió en la BD gobernada. La propuesta debe entrar por preflight → amend.',
  };
}

const SSE = new Set();
const SESSION_CLIENTS = new Set();
const ACTIVITY = [];
let ACTIVITY_TOTAL = 0;
const LIVE_NEGATIVES = [];
let LIVE_NEG_SEQ = 0;
function broadcast(event, data) {
  for (const c of SSE) {
    try { c.res.write(`event: ${event}\ndata: ${JSON.stringify(data)}\n\n`); } catch { /* cliente caído */ }
  }
}
function broadcastSession(scope = 'parent') {
  if (!SESSION_CLIENTS.size) return;
  try {
    const s = collectSession(scope, { limit: 120, activity: ACTIVITY.slice(-40), activityTotal: ACTIVITY_TOTAL, liveNegatives: LIVE_NEGATIVES.slice(-20) });
    for (const c of SESSION_CLIENTS) {
      if (c.scope !== scope) continue;
      try { c.res.write(`event: session\ndata: ${JSON.stringify(s)}\n\n`); } catch { /* cliente caído */ }
    }
  } catch { /* noop */ }
}
function noteActivity(req, res, started) {
  if (!req.url || req.url.startsWith('/api/stream')) return;
  const item = {
    at: new Date().toISOString(), method: req.method,
    path: String(req.url).split('?')[0], status: res.statusCode,
    ms: Math.max(0, Date.now() - started),
  };
  ACTIVITY.push(item);
  ACTIVITY_TOTAL += 1;
  if (ACTIVITY.length > 60) ACTIVITY.shift();
  broadcast('activity', item);
}
setInterval(() => {
  for (const c of SSE) {
    try {
      const s = status(c.scope);
      c.res.write(`event: status\ndata: ${JSON.stringify(s)}\n\n`);
    } catch { /* cliente caído */ }
  }
}, 2000).unref();

setInterval(() => {
  if (!SESSION_CLIENTS.size) return;
  const cache = new Map();
  for (const c of SESSION_CLIENTS) {
    try {
      if (!cache.has(c.scope)) cache.set(c.scope, collectSession(c.scope, { limit: 120, activity: ACTIVITY.slice(-40), activityTotal: ACTIVITY_TOTAL, liveNegatives: LIVE_NEGATIVES.slice(-20) }));
      const s = cache.get(c.scope);
      c.res.write(`event: session\ndata: ${JSON.stringify(s)}\n\n`);
    } catch { /* cliente caído */ }
  }
}, 10_000).unref(); // el aviso `negative` viaja inmediato; el snapshot completo no necesita 2 s

export function createServer() {
  return http.createServer(async (req, res) => {
    const origin = req.headers.origin || '';
    const started = Date.now();
    res.on('finish', () => noteActivity(req, res, started));
    if (req.method === 'OPTIONS') {
      res.writeHead(204, {
        'Access-Control-Allow-Origin': ALLOWED_ORIGINS.has(origin) ? origin : 'null',
        'Access-Control-Allow-Methods': 'GET, HEAD, POST, OPTIONS',
        'Access-Control-Allow-Headers': 'content-type',
        'Access-Control-Max-Age': '600',
      });
      res.end();
      return;
    }
    const url = new URL(req.url, `http://${req.headers.host || '127.0.0.1'}`);
    const p = url.pathname;
    try {
      if (req.method === 'POST') {
        if (p === '/api/dataset/export') {
          const body = await readBody(req).catch(() => ({}));
          const formato = String(body.formato || 'jsonl');
          if (!['jsonl', 'json', 'csv'].includes(formato)) {
            return json(res, 400, { ok: false, code: 'DATASET_FORMATO_INVALIDO', detalle: `formato ${formato} no soportado (usar jsonl, json o csv)` }, origin);
          }
          const version = siguienteVersionDataset();
          const dest = path.join(WORKSPACE_ROOT, 'estado', version);
          const r = await runPythonDataset(['--exportar', dest, '--formato', formato]);
          if (!r.ok) return json(res, 503, { ok: false, code: 'DATASET_EXPORT_FALLA', detalle: r.error }, origin);
          let man = null;
          try { man = JSON.parse(readFileSync(path.join(dest, 'manifiesto.json'), 'utf8')); } catch { man = null; }
          return json(res, 201, { ok: true, version, formato, manifiesto: man, detalle: r.stdout }, origin);
        }
        if (p === '/api/intake/analyze' || p === '/api/intake/proposal') {
          const body = await readBody(req);
          const analysis = analyzeIntake(body);
          if (p === '/api/intake/analyze') return json(res, 200, analysis, origin);
          if (!String(body.text || '').trim()) return json(res, 400, { ok: false, code: 'INTAKE_SIN_TEXTO' }, origin);
          const receipt = saveIntakeProposal(analysis.proposal);
          return json(res, 201, { ok: true, analysis, receipt }, origin);
        }
        if (p === '/api/registry/proposal') {
          const body = await readBody(req);
          const r = buildProposal(body, scopeOf(url));
          return json(res, r.ok ? 201 : 422, r, origin);
        }
        if (p === '/api/intake/upload') {
          const body = await readBody(req);
          const r = uploadFile(body);
          return json(res, r.ok ? 201 : 422, r, origin);
        }
        // Guardia deliberada (D3, 2026-12-12): write/delete del explorador
        // responden 405 EXPLORADOR_READONLY a proposito — el tool de negativas
        // tools/upload_negative.mjs aserta exactamente este contrato. No son
        // rutas muertas: son la pared declarada del explorador read-only.
        if (p === '/api/files/write' || p === '/api/files/delete') {
          return json(res, 405, {
            ok: false, code: 'EXPLORADOR_READONLY',
            detalle: 'el explorador es read-only; el único write permitido es /api/intake/upload a estado/INTAKE_234/uploads.',
          }, origin);
        }
        if (p === '/api/needs/prioritize' || p === '/api/needs/observation/prioritize') {
          const body = await readBody(req);
          const items = body?.priorities && typeof body.priorities === 'object' ? body.priorities : null;
          if (!items) return json(res, 422, { ok: false, code: 'PRIORIDAD_SIN_DATOS' }, origin);
          const dir = path.join(WORKSPACE_ROOT, 'estado', 'PROPUESTAS_FRONTEND');
          mkdirSync(dir, { recursive: true });
          const prefix = p.includes('observation') ? 'observation-priority' : 'needs-priority';
          const file = path.join(dir, `${prefix}-${Date.now()}.json`);
          const rec = { schema: 'TGD_NEEDS_PRIORITY_V1', estado: 'PROPUESTA', no_es_instalacion: true, creada: new Date().toISOString(), priorities: items, gate: 'el Propietario prioriza; no se implementa sin preflight → amend' };
          writeFileSync(file, JSON.stringify(rec, null, 2), 'utf8');
          return json(res, 201, { ok: true, archivo: path.relative(WORKSPACE_ROOT, file).replaceAll('\\', '/'), sha256: sha(readFileSync(file)), gate: rec.gate }, origin);
        }
        if (p === '/api/harness/prepare') {
          const body = await readBody(req);
          const raw = String(body?.harness || 'desconocido');
          const slug = raw.toLowerCase().replace(/[^a-z0-9._-]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40) || 'desconocido';
          const id = `N-ADAPT-${slug.toUpperCase()}`;
          mkdirSync(PROPOSALS, { recursive: true });
          const file = path.join(PROPOSALS, `adapt-${slug}-${Date.now()}.json`);
          const rec = {
            schema: 'TGD_ADAPTACION_PREPARACION_V1', estado: 'PROPUESTA', no_es_instalacion: true,
            etiqueta: 'preparación · simulado pendiente · NO adaptado',
            creada: new Date().toISOString(), harness: raw, need: id,
            handoff: 'estado/HANDOFF_234.json',
            motivo: 'Harness desconocido o sin configuración real: no se adapta ni se escribe config desde la UI.',
            gate: 'la adaptación entra por preflight → amend con contrato y negativa; hoy es solo preparación',
          };
          writeFileSync(file, JSON.stringify(rec, null, 2), 'utf8');
          const digest = sha(readFileSync(file));
          const rel = path.relative(WORKSPACE_ROOT, file).replaceAll('\\', '/');
          const planPath = path.join(WORKSPACE_ROOT, 'estado', `PLAN_ADAPTACION_${slug.toUpperCase()}.json`);
          writeFileSync(planPath, JSON.stringify({
            schema: 'TGD_PLAN_ADAPTACION_V1', generada: rec.creada, harness: raw, need: id,
            etiqueta: rec.etiqueta, pasos: ['detectar señales reales', 'declarar adaptador con contrato y negativa', 'preflight → amend', 'revalidar'],
            propuesta: rel, sha256: digest, gate: rec.gate,
          }, null, 2), 'utf8');
          return json(res, 201, { ok: true, archivo: rel, sha256: digest, plan: path.relative(WORKSPACE_ROOT, planPath).replaceAll('\\', '/'), etiqueta: rec.etiqueta, need: id }, origin);
        }
        if (p === '/api/needs/next-session') {
          const body = await readBody(req);
          const needs = Array.isArray(body?.needs) ? body.needs.filter((x) => x && x.id) : [];
          if (!needs.length) return json(res, 422, { ok: false, code: 'NECESIDADES_SIN_SELECCION' }, origin);
          mkdirSync(PROPOSALS, { recursive: true });
          const file = path.join(PROPOSALS, `next-session-${Date.now()}.json`);
          const rec = {
            schema: 'TGD_NEXT_SESSION_PROPOSAL_V1', estado: 'PROPUESTA', no_es_instalacion: true,
            creada: new Date().toISOString(), objetivo: 'PRÓXIMA SESIÓN', needs,
            gate: 'el Propietario prioriza; la puerta decide; nada se instala desde la UI',
          };
          writeFileSync(file, JSON.stringify(rec, null, 2), 'utf8');
          const digest = sha(readFileSync(file));
          const rel = path.relative(WORKSPACE_ROOT, file).replaceAll('\\', '/');
          const plan = path.join(WORKSPACE_ROOT, 'estado', 'PLAN_PROXIMA_SESION.json');
          writeFileSync(plan, JSON.stringify({
            schema: 'TGD_PLAN_PROXIMA_SESION_V1', generada: rec.creada,
            needs: needs.map((n) => ({ id: n.id, title: n.title || '', prioridad: n.priority || 1 })),
            propuesta: rel, sha256: digest,
            nota: 'Plan derivado de una propuesta gobernada. No es una instalación ni una enmienda.',
          }, null, 2), 'utf8');
          return json(res, 201, { ok: true, archivo: rel, sha256: digest, plan: path.relative(WORKSPACE_ROOT, plan).replaceAll('\\', '/'), gate: rec.gate }, origin);
        }
        if (p === '/api/actions/paquete/cancelar') {
          if (!paqueteJob.running || !paqueteChild) return json(res, 409, { ok: false, code: 'PAQUETE_NO_EN_CURSO', job: paqueteJob }, origin);
          paqueteJob.cancelled = true;
          registrarAccion('paquete-cancelar', 0, null);
          const matador = process.platform === 'win32' ? 'taskkill' : null;
          if (matador) execFile(matador, ['/PID', String(paqueteChild.pid), '/T', '/F'], { timeout: 30000 }, () => {});
          else paqueteChild.kill('SIGTERM');
          return json(res, 202, { ok: true, job: paqueteJob, nota: 'cancelación en curso: el job se cierra solo cuando muere el árbol de procesos' }, origin);
        }
        if (p === '/api/actions/paquete') {
          if (paqueteJob.running) return json(res, 409, { ok: false, code: 'PAQUETE_EN_CURSO', job: paqueteJob }, origin);
          mkdirSync(path.dirname(PAQUETE_LOG), { recursive: true });
          let refBytes = null;
          try { refBytes = statSync(PAQUETE_LOG).size; } catch { refBytes = null; }
          paqueteJob = { running: true, started_at: new Date().toISOString(), finished_at: null, rc: null, pid: null, cancelled: false, ref_bytes: refBytes };
          const log = createWriteStream(PAQUETE_LOG, { flags: 'w' });
          const child = spawn(PYEXE, ['-u', '-B', _motorPy('tgd_package.py')], { cwd: TALLER_ROOT, env: process.env });
          paqueteChild = child;
          paqueteJob.pid = child.pid || null;
          child.stdout.pipe(log); child.stderr.pipe(log);
          const cerrar = (code) => { paqueteJob.running = false; paqueteJob.finished_at = new Date().toISOString(); paqueteJob.rc = paqueteJob.cancelled ? -2 : code; paqueteChild = null; log.end(); registrarAccion('paquete', paqueteJob.rc, paqueteJob.started_at ? Math.round((Date.now() - new Date(paqueteJob.started_at).getTime()) / 1000) : null); };
          child.on('close', cerrar);
          child.on('error', () => cerrar(-1));
          registrarAccion('paquete', null, 0);
          return json(res, 202, { ok: true, job: paqueteJob, nota: 'paquete completo en segundo plano (~25 min, un solo job): consulta GET /api/actions/estado; cancelar en /api/actions/paquete/cancelar' }, origin);
        }
        if (p === '/api/actions/hijo') {
          const scriptH = path.join(WORKSPACE_ROOT, 'estado', 'SPECS_V62', 'instalar_molde.py');
          const instaladorSrc = path.join(TALLER_ROOT, 'instalador');
          if (!existsSync(scriptH) || !existsSync(instaladorSrc)) {
            return json(res, 501, { ok: false, code: 'ACCION_NO_DISPONIBLE', detalle: 'el asistente de hijo fresco necesita estado/SPECS_V62/instalar_molde.py (workspace padre); en un hijo instalado no existe' }, origin);
          }
          try { await readBody(req); } catch { /* cuerpo vacio tolerado */ }
          const stamp = new Date().toISOString().replace(/[-:T]/g, '').slice(0, 14);
          const nombreH = `HIJO_FRESCO_${stamp}`;
          const stagingH = path.join(WORKSPACE_ROOT, 'estado', nombreH);
          const t0 = Date.now();
          try {
            mkdirSync(stagingH, { recursive: true });
            cpSync(instaladorSrc, path.join(stagingH, 'instalador'), { recursive: true });
          } catch (e) {
            registrarAccion('hijo-fresco', -1, Math.round((Date.now() - t0) / 1000));
            return json(res, 500, { ok: false, code: 'HIJO_STAGING_FALLA', detalle: String(e?.message || e).slice(0, 300) }, origin);
          }
          const r = await new Promise((resolve) => {
            execFile(PYEXE, ['-B', scriptH, nombreH], { cwd: WORKSPACE_ROOT, timeout: 900000, env: process.env, maxBuffer: 16 * 1024 * 1024 }, (err, stdout, stderr) => {
              resolve({ ok: !err, rc: err ? (typeof err.code === 'number' ? err.code : -1) : 0, salida: (String(stdout || '') + String(stderr || '')).slice(-4000) });
            });
          });
          const duracion_s = Math.round((Date.now() - t0) / 1000);
          registrarAccion('hijo-fresco', r.rc, duracion_s);
          return json(res, r.ok ? 200 : 500, { ok: r.ok, accion: 'hijo-fresco', staging: `estado/${nombreH}`, rc: r.rc, duracion_s, salida: r.salida, nota: 'génesis probada en staging temporal; ningún servidor del hijo fue encendido' }, origin);
        }
        if (p.startsWith('/api/actions/')) {
          const nombre = p.slice('/api/actions/'.length);
          const accion = ACCIONES[nombre];
          if (!accion) return json(res, 404, { ok: false, code: 'ACCION_DESCONOCIDA', conocidas: [...Object.keys(ACCIONES), 'paquete', 'paquete/cancelar', 'hijo'] }, origin);
          if (nombre === 'regen' && !existsSync(accion.script)) {
            return json(res, 501, { ok: false, code: 'ACCION_NO_DISPONIBLE', detalle: 'regen.py no existe en este workspace (un hijo instalado no lo trae): las vistas se regeneran desde el taller padre' }, origin);
          }
          try { await readBody(req); } catch { /* cuerpo vacio tolerado: el comando es fijo */ }
          const r = await runAccion(nombre, accion);
          registrarAccion(nombre, r.rc, r.duracion_s);
          return json(res, r.ok ? 200 : 500, { ok: r.ok, accion: nombre, rc: r.rc, duracion_s: r.duracion_s, salida: r.salida }, origin);
        }
        if (p === '/api/session/import') {
          const body = await readBody(req, 70 * 1024 * 1024);
          return json(res, 200, verifyExport(body?.dataBase64 || ''), origin);
        }
        if (p === '/api/intake/chat') {
          const body = await readBody(req);
          const texto = String(body?.texto || body?.text || '').trim();
          if (!texto) return json(res, 422, { ok: false, code: 'PETICION_SIN_TEXTO' }, origin);
          const receipt = saveIntakeProposal({
            titulo: 'PETICIÓN DESDE CHAT/UI', texto, fuente: body?.fuente || 'chat/UI',
            veredicto: 'pendiente de estudio de viabilidad',
          });
          return json(res, 201, { ...receipt, ruta: '/api/needs/state', nota: 'Convertida en propuesta de intake; la puerta decide, nada se instaló.' }, origin);
        }
        // Negativa explícita: la UI no tiene ruta de escritura al SSoT.
        const neg = { id: ++LIVE_NEG_SEQ, at: new Date().toISOString(), code: 'READONLY_MUTACION_RECHAZADA', detalle: 'Guard de solo lectura (esperado): la UI no escribe el SSoT. Convierte la petición en propuesta de intake.', path: p, ip: req.socket.remoteAddress };
        rejectedMutations.push(neg);
        LIVE_NEGATIVES.push(neg);
        if (rejectedMutations.length > 50) rejectedMutations.shift();
        if (LIVE_NEGATIVES.length > 50) LIVE_NEGATIVES.shift();
        // Responder PRIMERO: la alerta no debe esperar a que se recalcule la
        // sesión para todos los clientes. El broadcast va tras el finish.
        const sc = scopeOf(url);
        // Aviso ligero inmediato, ANTES de responder: la alerta no espera al
        // snapshot completo ni a que termine el POST.
        for (const c of SESSION_CLIENTS) {
          try { c.res.write(`event: negative\ndata: ${JSON.stringify(neg)}\n\n`); } catch { /* cliente caído */ }
        }
        res.once('finish', () => setImmediate(() => broadcastSession(sc)));
        return json(res, 405, {
          ok: false, code: 'READONLY_MUTACION_RECHAZADA',
          guard: 'read-only (esperado)', esperado: true,
          detalle: 'Guard esperado: el frontend proyecta y no escribe la BD gobernada. Tu petición no se perdió: conviértela en propuesta de intake y la puerta decidirá.',
          ruta_alternativa: '/api/intake/chat',
          accion: 'convertir en propuesta',
          metodo: req.method, ruta: p,
        }, origin);
      }
      if (req.method !== 'GET' && req.method !== 'HEAD') return json(res, 405, { ok: false, code: 'METODO_NO_PERMITIDO' }, origin);

      if (p === '/api/healthy' || p === '/api/health') {
        return json(res, 200, {
          ok: true, schema: SCHEMA, profile: PROFILE, pid: process.pid,
          uptime_s: Math.round((Date.now() - STARTED) / 1000),
          read_only: true, query_only: true,
          db_parent: dbAvailable('parent'), db_child: dbAvailable('child'),
          ports: PORTS.profiles, rejected_mutations: rejectedMutations.length,
          activity: ACTIVITY.slice(-12),
          node: process.version, at: new Date().toISOString(),
        }, origin);
      }
      if (p === '/api/activity') return json(res, 200, { ok: true, items: ACTIVITY.slice(-40), at: new Date().toISOString() }, origin);
      if (p === '/api/actions/estado') {
        let cola = '';
        let bytesLog = null;
        try { const _raw = readFileSync(PAQUETE_LOG, 'utf8'); cola = _raw.split(/\r?\n/).slice(-15).join('\n'); bytesLog = Buffer.byteLength(_raw); } catch { /* sin log todavia */ }
        const _ref = paqueteJob.ref_bytes || 0;
        const progreso_pct = paqueteJob.running && _ref > 0 && bytesLog !== null ? Math.min(99, Math.round((bytesLog / _ref) * 100)) : null;
        const elapsed_s = paqueteJob.started_at ? Math.max(0, Math.round((Date.now() - new Date(paqueteJob.started_at).getTime()) / 1000)) : null;
        return json(res, 200, { ok: true, paquete: { ...paqueteJob, progreso_pct, bytes_log: bytesLog, elapsed_s, progreso_nota: 'porcentaje aproximado por tamaño de bitácora frente a la corrida previa; nunca exacto' }, cola, historial_ultimo: leerHistorial(1)[0] || null }, origin);
      }
      if (p === '/api/actions/historial') {
        const limite = Math.min(Math.max(Number(url.searchParams.get('limit') || 20), 1), 100);
        return json(res, 200, { ok: true, items: leerHistorial(limite), archivo: 'estado/HQ_234/ACCIONES_HISTORIAL.jsonl' }, origin);
      }
      if (p === '/api/snapshot') return json(res, 200, snapshot(scopeOf(url)), origin);
      if (p === '/api/status') return json(res, 200, status(scopeOf(url)), origin);
      if (p === '/api/graph') {
        const layers = (url.searchParams.get('layers') || '').split(',').map((x) => x.trim()).filter(Boolean);
        return json(res, 200, graph(scopeOf(url), layers.length ? layers : null), origin);
      }
      if (p === '/api/hierarchy') return json(res, 200, hierarchy(scopeOf(url)), origin);
      if (p === '/api/files') return json(res, 200, fileTree(Number(url.searchParams.get('limit') || 900)), origin);
      if (p === '/api/files/read') return json(res, 200, readPreview(url.searchParams.get('path') || ''), origin);
      if (p === '/api/files/uploads') return json(res, 200, uploadList(), origin);
      if (p === '/api/patterns') {
        const scope = scopeOf(url);
        if (!dbAvailable(scope) || !tableExists(scope, 'system_patterns')) {
          return json(res, 200, { ok: false, scope, pasos: [], censo: {}, detalle: 'sin registro de patrones en este alcance' }, origin);
        }
        // Universo completo (sin LIMIT): la tabla del Registro agrupa por
        // categoría gobernanza/dominio; el censo sale de COUNT reales, no
        // del tamaño de una ventana (ADR-HQ-PATRONES-TABLA).
        const tieneUsos = tableExists(scope, 'system_pattern_usage');
        const pats = all(scope, `SELECT p.id, p.tipo, p.categoria, p.disparador, p.origen, p.confianza, p.frecuencia, p.estado, p.patron_id, p.success_count, p.first_seen_cs, p.last_success_cs, p.scope, p.hash_codigo, p.requiere_revalidacion,
          ${tieneUsos ? '(SELECT COUNT(*) FROM system_pattern_usage u WHERE u.patron_id = p.patron_id) AS usos' : '0 AS usos'}
          FROM system_patterns p ORDER BY p.categoria, p.patron_id`);
        const props = tableExists(scope, 'pattern_proposals')
          ? all(scope, 'SELECT id, proposal, estado, changeset_origen, motivo_rechazo, scope FROM pattern_proposals ORDER BY id DESC LIMIT 8') : [];
        const abs = tableExists(scope, 'pattern_absorptions')
          ? all(scope, 'SELECT absorcion_id, proyecto_origen_id, changeset_absorcion, estado, patrones_heredados, patrones_aceptados, patrones_rechazados FROM pattern_absorptions ORDER BY id DESC LIMIT 5') : [];
        const nProps = tableExists(scope, 'pattern_proposals') ? (one(scope, 'SELECT COUNT(*) n FROM pattern_proposals')?.n || 0) : 0;
        const nAbs = tableExists(scope, 'pattern_absorptions') ? (one(scope, 'SELECT COUNT(*) n FROM pattern_absorptions')?.n || 0) : 0;
        const porCategoria = {};
        for (const x of pats) porCategoria[x.categoria || 'sin categoría'] = (porCategoria[x.categoria || 'sin categoría'] || 0) + 1;
        let vault = { total: 0, por_categoria: {}, patrones: [] };
        try {
          const v = JSON.parse(readFileSync(path.join(TALLER_ROOT, 'TGD_Pattern_Vault.json'), 'utf8'));
          const lista = Array.isArray(v.patrones) ? v.patrones : [];
          const vc = {};
          for (const p of lista) vc[p.categoria || 'sin categoría'] = (vc[p.categoria || 'sin categoría'] || 0) + 1;
          vault = { total: lista.length, por_categoria: vc, patrones: lista.map((p) => ({ id: p.id, categoria: p.categoria, tipo: p.tipo, evento: p.disparador?.evento || null })) };
        } catch { vault = { total: 0, por_categoria: {}, patrones: [], detalle: 'vault no legible en este alcance' }; }
        const pasos = [
          { id: 'propuesta', label: 'Propuesta de patrón', count: nProps, fuente: 'pattern_proposals (total)' },
          { id: 'extraccion', label: 'Extracción de forma / AST', count: pats.filter((x) => x.hash_codigo).length, fuente: 'system_patterns.hash_codigo' },
          { id: 'validacion', label: 'Validación y revalidación', count: pats.filter((x) => !x.requiere_revalidacion).length, fuente: 'system_patterns.requiere_revalidacion' },
          { id: 'pesos', label: 'Éxitos y pesos', count: pats.reduce((a, x) => a + (x.success_count || 0), 0), fuente: 'system_patterns.success_count' },
        ];
        return json(res, 200, {
          ok: true, schema: 'TGD_PATTERN_STAGE_V1', scope, at: new Date().toISOString(),
          pasos, censo: { patrones: pats.length, por_categoria: porCategoria, propuestas: nProps, absorciones: nAbs, exitos: pasos[3].count },
          vault,
          procedencia: 'SQLite: system_patterns + pattern_proposals + pattern_absorptions; vault TGD_Pattern_Vault.json; sin dominio copiado',
          patrones: pats, propuestas: props, absorciones: abs,
        }, origin);
      }
      if (p === '/api/dataset') {
        const r = await runPythonDataset(['--json']);
        if (!r.ok) return json(res, 503, { ok: false, code: 'DATASET_NO_DISPONIBLE', detalle: r.error }, origin);
        const b = await runPythonDataset(['--benchmark', '--json']);
        return json(res, 200, { ok: true, scope: scopeOf(url), salud: r.data, benchmark: b.ok ? b.data : null, export_vigente: datasetVigente() }, origin);
      }
      if (p === '/api/cobertura') {
        const scope = scopeOf(url);
        const c = await runPythonCobertura(scope);
        if (!c.ok) return json(res, 503, { ok: false, code: 'COBERTURA_NO_DISPONIBLE', detalle: c.error }, origin);
        const _clases = {};
        for (const _d of Object.values(c.data.criterios || {})) _clases[_d.clase] = (_clases[_d.clase] || 0) + 1;
        return json(res, 200, { ok: true, scope: scopeOf(url), desde_cache: !!c.desde_cache, resumen: c.data.resumen,
                                 criterios_por_clase: _clases,
                                 criterios_sin_runner: c.data.resumen?.criterios_sin_runner || [] }, origin);
      }
      if (p === '/api/process-coverage') {
        const scope = scopeOf(url);
        const g = graph(scope);
        const full = flowMap(scope);
        const procs = (g.nodes || []).filter((n) => n.layer === 'process');
        const ids = new Set(procs.map((n) => n.id));
        const edges = (g.links || []).filter((l) => ids.has(l.source) && ids.has(l.target));
        const declared = g.stats?.byLayer?.process || procs.length;
        return json(res, 200, {
          ok: declared > 0 && procs.length === declared && g.links.length === g.stats?.links,
          schema: 'TGD_PROCESS_COVERAGE_V1', scope,
          censo: { declarados: declared, mostrados: procs.length, aristas: edges.length, aristas_totales: g.links.length, flujos: (full.flows || []).length },
          fuente: 'graph(): nodes/links por layer=process · flows(): composición origen→destino',
          procesos: procs.map((n) => ({ id: n.id, label: n.label || n.id,
            nivel: Number(String(n.kind || '').match(/n(\d+)/)?.[1] || 0) || null,
            grado: n.degree || 0, ref: n.ref || null }))
            .sort((a, b) => b.grado - a.grado),
        }, origin);
      }
      if (p === '/api/reasoning') {
        const scope = scopeOf(url);
        const limit = Math.min(Math.max(Number(url.searchParams.get('limit') || 12), 1), 24);
        if (!dbAvailable(scope) || !tableExists(scope, 'audit_findings') || !tableExists(scope, 'audit_reasoning')) {
          return json(res, 200, { ok: false, scope, findings: [], detalle: 'sin diario de auditoría en este alcance' }, origin);
        }
        // Los hallazgos recientes suelen no tener pasos: se consultan los que
        // SÍ tienen razonamiento, ordenados por su último paso, no los últimos
        // hallazgos del diario (eso dejaba la lista vacía aunque hubiera pasos).
        const withReasoning = all(scope, 'SELECT finding_id, MAX(razon_id) AS ultimo FROM audit_reasoning GROUP BY finding_id ORDER BY ultimo DESC LIMIT ?', [limit]);
        const findings = withReasoning.map((r) => one(scope, 'SELECT finding_id, objetivo, salida_hash, resultado FROM audit_findings WHERE finding_id=?', [r.finding_id]) || { finding_id: r.finding_id });
        const withSteps = findings.map((f) => ({
          id: `fnd:${f.finding_id}`, finding_id: f.finding_id,
          title: f.objetivo || f.finding_id, sha: f.salida_hash || null,
          pasos: all(scope, 'SELECT paso, tipo_paso, contenido, referencia FROM audit_reasoning WHERE finding_id=? ORDER BY paso', [f.finding_id])
            .map((p) => ({ ...p, sha256: sha(`${p.paso}|${p.tipo_paso}|${p.contenido || ''}|${p.referencia || ''}`) })),
        }));
        return json(res, 200, {
          ok: true, schema: 'TGD_REASONING_V1', scope, at: new Date().toISOString(),
          total: withSteps.length, findings: withSteps.filter((x) => x.pasos.length).slice(0, 8),
          detalle: 'sin pasos se explica: el hallazgo conserva su comando y salida con sha; no se inventa razonamiento',
        }, origin);
      }
      if (p === '/api/needs/state') return json(res, 200, needsState(scopeOf(url)), origin);
      if (p === '/api/needs') {
        const f = path.join(TALLER_ROOT, '10_Frontend', 'needs.json');
        try { return json(res, 200, { ok: true, ...JSON.parse(readFileSync(f, 'utf8')) }, origin); }
        catch (e) { return json(res, 200, { ok: false, code: 'NEEDS_NO_DISPONIBLE', detalle: String(e.message) }, origin); }
      }
      if (p === '/api/flows') return json(res, 200, flowMap(scopeOf(url)), origin);
      if (p === '/api/chain') return json(res, 200, chain(scopeOf(url), Number(url.searchParams.get('limit') || 160)), origin);
      if (p === '/api/rejects') return json(res, 200, rejects(scopeOf(url), Number(url.searchParams.get('limit') || 120)), origin);
      if (p === '/api/negatives') return json(res, 200, negatives(scopeOf(url)), origin);
      if (p === '/api/incidents') return json(res, 200, incidents(scopeOf(url), Number(url.searchParams.get('limit') || 80)), origin);
      if (p.startsWith('/api/incident/')) {
        const id = decodeURIComponent(p.slice('/api/incident/'.length));
        const r = incident(scopeOf(url), id);
        return json(res, r.ok ? 200 : 404, r, origin);
      }
      if (p === '/api/metrics') return json(res, 200, metrics(scopeOf(url)), origin);
      if (p === '/api/constitution') return json(res, 200, constitution(), origin);
      if (p === '/api/registry') return json(res, 200, registry(scopeOf(url)), origin);
      if (p === '/api/proposals') return json(res, 200, proposalsList(), origin);
      if (p === '/api/harness') return json(res, 200, detectHarness(url.searchParams.get('force') === '1'), origin);
      if (p === '/api/session') {
        return json(res, 200, collectSession(scopeOf(url), {
          limit: Math.min(Math.max(Number(url.searchParams.get('limit') || 160), 20), 8000),
          activity: ACTIVITY.slice(-60), activityTotal: ACTIVITY_TOTAL, liveNegatives: LIVE_NEGATIVES.slice(-20),
        }), origin);
      }
      if (p === '/api/session/export') {
        const exp = exportSession(scopeOf(url));
        const headers = {
          'Content-Type': 'application/zip',
          'Content-Disposition': `attachment; filename="tgd-session-${scopeOf(url)}-${Date.now()}.zip"`,
          'Content-Length': exp.bytes,
          'Cache-Control': 'no-store',
          'X-TGD-SHA256': exp.sha256,
          'X-TGD-EVENTS': String(exp.manifest.event_count),
          'X-Content-Type-Options': 'nosniff',
        };
        if (origin && ALLOWED_ORIGINS.has(origin)) {
          headers['Access-Control-Allow-Origin'] = origin;
          headers['Access-Control-Expose-Headers'] = 'X-TGD-SHA256, X-TGD-EVENTS, Content-Disposition';
        }
        res.writeHead(200, headers);
        res.end(exp.buffer);
        return undefined;
      }
      if (p === '/api/interpretations') {
        const lang = url.searchParams.get('lang') === 'en' ? 'en' : 'es';
        return json(res, 200, listForUi(lang), origin);
      }
      if (p === '/api/interpretations/verify') {
        const id = url.searchParams.get('id') || '';
        const lang = url.searchParams.get('lang') === 'en' ? 'en' : 'es';
        return json(res, 200, revalidate(id, lang), origin);
      }
      if (p === '/api/session/backup-diff') {
        // Bajo demanda, read-only, con fuente nombrada + sha. Nunca entra en
        // /api/session ni en el flujo: es auditoría, no progreso gobernado.
        return json(res, 200, backupDiff({ limit: Number(url.searchParams.get('limit') || 80) }), origin);
      }
      if (p === '/api/needs/observation') {
        const f = path.join(TALLER_ROOT, '10_Frontend', 'needs.observation.json');
        try { return json(res, 200, { ok: true, ...JSON.parse(readFileSync(f, 'utf8')) }, origin); }
        catch (e) { return json(res, 200, { ok: false, code: 'NEEDS_OBSERVACION_NO_DISPONIBLE', detalle: String(e.message) }, origin); }
      }
      if (p === '/api/session/stream') {
        res.writeHead(200, {
          'Content-Type': 'text/event-stream; charset=utf-8',
          'Cache-Control': 'no-store',
          Connection: 'keep-alive',
          'X-Accel-Buffering': 'no',
          ...(ALLOWED_ORIGINS.has(origin) ? { 'Access-Control-Allow-Origin': origin, Vary: 'Origin' } : {}),
        });
        const sc = scopeOf(url);
        res.write(`event: hello\ndata: ${JSON.stringify({ schema: 'TGD_SESSION_V1', scope: sc, at: new Date().toISOString() })}\n\n`);
        const client = { res, scope: sc };
        SESSION_CLIENTS.add(client);
        try { res.write(`event: session\ndata: ${JSON.stringify(collectSession(sc, { limit: 120, activity: ACTIVITY.slice(-40), activityTotal: ACTIVITY_TOTAL, liveNegatives: LIVE_NEGATIVES.slice(-20) }))}\n\n`); } catch { /* noop */ }
        req.on('close', () => SESSION_CLIENTS.delete(client));
        return undefined;
      }
      if (p === '/api/evidence') {
        const rel = url.searchParams.get('path') || '';
        return json(res, 200, evidenceInfo(rel), origin);
      }
      if (p === '/api/fixtures') {
        return json(res, 200, { ok: true, items: FIXTURES.map((f) => { const b = fixtureBody(f); return b ? { id: b.id, title: b.title, stack: b.stack, why: b.why, sha256: b.sha256, bytes: b.bytes } : null; }).filter(Boolean) }, origin);
      }
      if (p.startsWith('/api/fixtures/')) {
        const id = p.slice('/api/fixtures/'.length);
        const f = FIXTURES.find((x) => x.id === id);
        const b = f ? fixtureBody(f) : null;
        return json(res, b ? 200 : 404, b || { ok: false, code: 'FIXTURE_NO_EXISTE' }, origin);
      }
      if (p === '/api/stream') {
        res.writeHead(200, {
          'Content-Type': 'text/event-stream; charset=utf-8',
          'Cache-Control': 'no-store',
          Connection: 'keep-alive',
          'X-Accel-Buffering': 'no',
          ...(ALLOWED_ORIGINS.has(origin) ? { 'Access-Control-Allow-Origin': origin, Vary: 'Origin' } : {}),
        });
        const sc = scopeOf(url);
        res.write(`event: hello\ndata: ${JSON.stringify({ schema: SCHEMA, scope: sc, at: new Date().toISOString() })}\n\n`);
        const client = { res, scope: sc };
        SSE.add(client);
        req.on('close', () => SSE.delete(client));
        return undefined;
      }
      return json(res, 404, { ok: false, code: 'RUTA_NO_EXISTE', ruta: p }, origin);
    } catch (e) {
      const code = e?.code || 'ERROR_INTERNO';
      const httpCode = code === 'DB_NO_DISPONIBLE' ? 503 : (code === 'EXPORT_LIMITE_50MB' || code === 'IMPORT_LIMITE_50MB' ? 413 : (code === 'JSON_INVALIDO' || code === 'BODY_DEMASIADO_GRANDE' ? 400 : 500));
      return json(res, httpCode, {
        ok: false, code,
        detalle: String(e?.message || e).slice(0, 500),
        ...(code === 'DB_NO_DISPONIBLE' ? { pista: 'scope sin BD; el hijo se instala con INSTALAR.ps1' } : {}),
      }, origin);
    }
  });
}

export function start(port) {
  const server = createServer();
  server.listen(port, '127.0.0.1', () => {
    // eslint-disable-next-line no-console
    console.log(`[TGD gateway] http://127.0.0.1:${port} · profile=${PROFILE} · read-only`);
  });
  const shutdown = () => { try { server.close(); } catch { /* noop */ } closeAll(); process.exit(0); };
  process.on('SIGINT', shutdown);
  process.on('SIGTERM', shutdown);
  return server;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const arg = process.argv.indexOf('--port');
  const port = arg > 0 ? Number(process.argv[arg + 1]) : PORTS.profiles[PROFILE].gateway;
  start(port);
}
