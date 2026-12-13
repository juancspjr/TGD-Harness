// TGD · gateway/session.mjs — proyección read-only de la sesión.
// Lee changesets, rechazos, hallazgos, decisiones, propuestas y evidencia de checks.
// No escribe el SSoT; exporta ZIP con manifiesto y sha.
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { execFile } from 'node:child_process';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { all, one, tableExists, dbAvailable, dbPath, WORKSPACE_ROOT, TALLER_ROOT, PROFILE } from './db.mjs';
import { zipFiles, unzipFiles } from './zip.mjs';

const PROPOSALS = path.join(WORKSPACE_ROOT, 'estado', 'PROPUESTAS_FRONTEND');
const EVIDENCE_DIR = path.join(WORKSPACE_ROOT, 'estado', 'FRONTEND_234');
const UX_DIR = path.join(WORKSPACE_ROOT, 'estado', 'UX_234');
const EXPORT_LIMIT = 50 * 1024 * 1024;
const DEFAULT_LIMIT = 160;
const INACTIVE_MS = 30_000;
const STARTED = Date.now();

const sha = (buf) => createHash('sha256').update(buf).digest('hex');
const nowIso = () => new Date().toISOString();

function iso(ts) {
  if (!ts) return '';
  const s = String(ts);
  if (s.includes('T')) {
    const d = new Date(s);
    return Number.isNaN(d.getTime()) ? s : d.toISOString();
  }
  const d = new Date(`${s.replace(' ', 'T')}Z`);
  return Number.isNaN(d.getTime()) ? s : d.toISOString();
}
function ageSeconds(ts) {
  if (!ts) return null;
  const d = new Date(ts);
  if (Number.isNaN(d.getTime())) return null;
  return Math.max(0, Math.round((Date.now() - d.getTime()) / 1000));
}
function parseJson(text, fallback = null) {
  try { return JSON.parse(text); } catch { return fallback; }
}
function readJson(p, fallback = null) {
  try { return parseJson(readFileSync(p, 'utf8'), fallback); } catch { return fallback; }
}
function fileInfo(p) {
  try { const st = statSync(p); return { bytes: st.size, mtime: st.mtime.toISOString(), sha256: sha(readFileSync(p)) }; }
  catch { return { bytes: 0, mtime: '', sha256: null }; }
}
function modulesFrom(text) {
  const ids = new Set();
  for (const m of String(text || '').matchAll(/\b(P[-A-Z0-9]*\d+[A-Z0-9-]*|P-[A-Z][A-Z0-9-]+)\b/g)) ids.add(m[1]);
  return [...ids].slice(0, 4).join(' · ') || 'sin módulo declarado';
}
function sevFrom(text) {
  return /ROJO|FALLO|FALLA|RECHAZ|ERROR|NO_VERIFICADO|DIVERGE/i.test(String(text || '')) ? 'red' : 'info';
}

function checkFiles() {
  const out = [];
  const push = (dir, names) => {
    for (const name of names) {
      const p = path.join(dir, name);
      if (existsSync(p)) out.push(p);
    }
  };
  push(EVIDENCE_DIR, ['CHECK.json', 'CWV.json', 'STYLE.json', 'INTERACTION.json', 'HARNESS_NEGATIVE.json', 'NEEDS.json', 'GLOSSARY.json', 'HIERARCHY.json', 'UPLOAD.json']);
  push(UX_DIR, ['UX.json']);
  return out;
}

const SIMPLE_KIND = {
  proposal: 'Propuesta recibida', negative: 'Negativa que disparó', decision: 'Decisión registrada',
  changeset: 'Cambio aplicado por la puerta', abort: 'Cambio abortado', check: 'Check ejecutado',
  incident: 'Hallazgo con evidencia', session: 'Sesión de auditoría',
};

function enrichEvents(events = []) {
  return events.map((e) => {
    const raw = String(e.title || e.id || '');
    const simple = SIMPLE_KIND[e.kind] || 'Evento gobernado';
    const titleSimple = /^[A-Z]{2,}[-_A-Z0-9]*$/.test(raw) ? `${simple} · ${raw}` : `${simple}: ${raw.slice(0, 90)}`;
    return {
      ...e,
      title_simple: titleSimple,
      module_explain: e.module ? String(e.module) : 'sin módulo declarado · la fuente no lo nombra',
      sha_tooltip: e.sha ? 'sha256 del artefacto citado; se recalcula, no se declara' : 'sin sha: la fuente no expone hash',
      guard_expected: e.kind === 'negative' && /READONLY|GUARD/i.test(raw),
    };
  });
}

function checkEvents() {
  const events = [];
  for (const p of checkFiles()) {
    const j = readJson(p);
    if (!j || typeof j !== 'object') continue;
    const fail = j.ok === false || j.auto_rejected === true || j.results?.ok === false
      || (Array.isArray(j.checks) && j.checks.some((c) => c && c.ok === false));
    const verdict = j.veredicto || j.resultado || (j.results?.ok === true ? 'OK' : '');
    const _fresca = (Date.now() - statSync(p).mtimeMs) < 48 * 3600 * 1000;
    const severity = (fail || /ROJO|NO_VERIFICADO/i.test(String(verdict))) && _fresca ? 'red' : 'info';
    const alerts = Array.isArray(j.alerts) ? j.alerts.map((a) => a.code || a).filter(Boolean).join(' · ') : '';
    const f = fileInfo(p);
    events.push({
      id: `check:${path.basename(p)}:${(f.sha256 || '').slice(0, 8)}`, kind: 'check', severity,
      ts: f.mtime || nowIso(), title: `check · ${path.basename(p)}`,
      detail: `${fail ? (_fresca ? 'check con fallo visible' : 'check con fallo visible entonces (evidencia histórica de hace más de 48 h; no es el estado actual)') : 'check legible; sin fallo'}${alerts ? ` · ${alerts}` : ''}`,
      module: 'frontend', source: 'evidencia',
      artifact: { type: 'file', ref: path.relative(WORKSPACE_ROOT, p).replaceAll('\\', '/'), sha256: f.sha256 },
      sha: f.sha256, before: null, after: null, checks: [], has_diff: false,
    });
  }
  // Corrida de batería vigente (ADR-HQ-EVENTOS-VIVOS): el último FINAL*.log
  // es el check real de hoy; sin esto el kind check era solo evidencia vieja.
  try {
    const porNombre = new Map();
    for (const dirB of [path.join(TALLER_ROOT, '04_Evidencia_Correcciones'), path.join(WORKSPACE_ROOT, 'estado', 'HQ_234')]) {
      try {
        for (const f of readdirSync(dirB).filter((x) => /^BATERIA_V62_FINAL\d+\.log$/.test(x))) {
          const p = path.join(dirB, f);
          const m = statSync(p).mtimeMs;
          if (!porNombre.has(f) || porNombre.get(f).m < m) porNombre.set(f, { f, p, m });
        }
      } catch { /* directorio ausente en este alcance */ }
    }
    const finals = [...porNombre.values()].sort((a, b) => b.m - a.m);
    if (finals.length) {
      const f0 = finals[0];
      const fi = fileInfo(f0.p);
      let res = '';
      try {
        const t = readFileSync(f0.p, 'utf8');
        const mm = [...t.matchAll(/(\d+)\/(\d+)\s*conformes/g)];
        if (mm.length) res = `${mm[mm.length - 1][1]}/${mm[mm.length - 1][2]}`;
      } catch { res = ''; }
      const partes = res.split('/');
      events.push({
        id: `check:bateria:${f0.f}:${(fi.sha256 || '').slice(0, 8)}`, kind: 'check',
        severity: res && partes[0] !== partes[1] ? 'red' : 'info',
        ts: fi.mtime || nowIso(), title: `check · batería ${f0.f}${res ? ` (${res})` : ''}`,
        detail: `última corrida completa del motor registrada en evidencia${res ? ` · ${res} conformes` : ''}`,
        module: 'batería', source: 'evidencia de batería',
        artifact: { type: 'file', ref: path.relative(WORKSPACE_ROOT, f0.p).replaceAll('\\', '/'), sha256: fi.sha256 },
        sha: fi.sha256, before: null, after: null, checks: [], has_diff: false,
      });
    }
  } catch { /* sin evidencia legible: quedan los checks previos */ }
  return events;
}

function proposalEvents(limit = 60) {
  if (!existsSync(PROPOSALS)) return [];
  const files = readdirSync(PROPOSALS)
    .filter((f) => f.endsWith('.json'))
    .map((f) => ({ f, p: path.join(PROPOSALS, f), m: statSync(path.join(PROPOSALS, f)).mtimeMs }))
    .sort((a, b) => b.m - a.m)
    .slice(0, limit);
  const out = [];
  for (const x of files) {
    const j = readJson(x.p, {});
    const f = fileInfo(x.p);
    const titulo = j.id || j.titulo || j.archivo || x.f.replace(/\.json$/, '');
    const spec = j.spec_draft || j.proposal?.spec_draft || null;
    const ops = Array.isArray(spec?.operations) ? spec.operations.length : null;
    out.push({
      id: `prop:${x.f}`, kind: 'proposal', severity: 'info',
      ts: f.mtime, title: `${j.schema || 'propuesta'} · ${titulo}`,
      detail: j.gate || 'propuesta fuera del SSoT; no instalada',
      module: modulesFrom(JSON.stringify(spec || j)), source: 'PROPUESTAS_FRONTEND',
      // Los IDs de necesidad pueden vivir en priorities/needs, no solo en el título.
      needs: [...new Set([
        ...(Array.isArray(j.priorities) ? j.priorities.map((p) => (typeof p === 'string' ? p : p?.id || p?.need || '')) : []),
        ...(Array.isArray(j.needs) ? j.needs.map((n) => (typeof n === 'string' ? n : n?.id || '')) : []),
      ].filter(Boolean))],
      artifact: { type: 'file', ref: path.relative(WORKSPACE_ROOT, x.p).replaceAll('\\', '/'), sha256: f.sha256 },
      sha: f.sha256, before: null, after: null, checks: [], has_diff: false, ops,
    });
  }
  return out;
}

function branchEvents(scope) {
  if (!tableExists(scope, 'audit_reasoning')) return [];
  const rows = all(scope, `SELECT r.finding_id, r.paso, r.tipo_paso, r.contenido, r.referencia,
      f.objetivo, s.ts_fin, s.ts_inicio
    FROM audit_reasoning r
    LEFT JOIN audit_findings f ON f.finding_id = r.finding_id
    LEFT JOIN audit_sessions s ON s.session_id = f.session_id
    WHERE r.tipo_paso IN ('considerada','elegida','descartada')
    ORDER BY r.rowid DESC LIMIT 2600`);
  const seen = new Set();
  const groups = new Map();
  for (const r of rows) {
    const key = `${r.finding_id}|${r.paso}|${r.tipo_paso}|${r.contenido}|${r.referencia || ''}`;
    if (seen.has(key)) continue;
    seen.add(key);
    if (!groups.has(r.finding_id)) groups.set(r.finding_id, []);
    groups.get(r.finding_id).push(r);
  }
  const byFinding = new Map();
  for (const rows2 of groups.values()) {
    const r = rows2[0];
    if (r) byFinding.set(r.finding_id, { finding_id: r.finding_id, objetivo: r.objetivo, ts_fin: r.ts_fin, ts_inicio: r.ts_inicio });
  }
  const events = [];
  for (const [finding_id, rs] of groups) {
    const chosen = rs.find((r) => r.tipo_paso === 'elegida') || null;
    const options = rs.filter((r) => r.tipo_paso === 'considerada' || r.tipo_paso === 'descartada');
    if (!chosen && !options.length) continue;
    const f = byFinding.get(finding_id) || {};
    const reason = chosen?.contenido || '';
    const artifact = chosen?.referencia || '';
    const needs_reason = !reason || !artifact;
    const branch = {
      id: `branch:${finding_id}`, finding_id,
      title: chosen?.contenido || options[0]?.contenido || finding_id,
      reason, artifact, needs_reason,
      chosen: chosen ? { text: chosen.contenido, ref: chosen.referencia, paso: chosen.paso } : null,
      options: options.map((o) => ({ text: o.contenido, kind: o.tipo_paso, ref: o.referencia, paso: o.paso })),
    };
    events.push({
      id: `decision:${finding_id}`, kind: 'decision',
      severity: needs_reason ? 'warn' : 'info',
      ts: iso(f.ts_fin || f.ts_inicio || ''), title: branch.title.slice(0, 180),
      detail: needs_reason ? 'decisión sin justificación completa' : 'decisión con razón y artefacto',
      module: modulesFrom(`${f.objetivo || ''} ${reason}`), source: `audit_reasoning · ${f.finding_id || finding_id}`,
      artifact: { type: 'branch', ref: artifact || `audit_reasoning#${finding_id}`, sha256: null },
      sha: null, before: null, after: null, checks: [], has_diff: false, branch,
    });
  }
  // Decisiones gobernadas recientes (ADR-HQ-EVENTOS-VIVOS): la tabla decisions
  // crece con cada slice pero no tenía eventos; sin esto el kind decision
  // quedó congelado en el histórico con razonamiento. La tabla guarda fecha
  // sin hora: el ts usa el mediodía UTC de esa fecha (declarado, no inventado).
  if (tableExists(scope, 'decisions')) {
    try {
      const decs = all(scope, 'SELECT id, title, estado, fecha, decision_txt FROM decisions ORDER BY rowid DESC LIMIT 400');
      const vistas = new Set(events.map((e) => e.branch?.artifact || ''));
      for (const d of decs) {
        if (vistas.has(d.id)) continue;
        const reason = String(d.decision_txt || '').replace(/\s+/g, ' ').slice(0, 300);
        const branch = { id: `decision-dec:${d.id}`, finding_id: null, title: d.title || d.id, reason, artifact: d.id, needs_reason: !reason, chosen: reason ? { text: reason, ref: d.id, paso: null } : null, options: [] };
        events.push({
          id: `decision-dec:${d.id}`, kind: 'decision',
          severity: !reason ? 'warn' : 'info',
          ts: iso(d.fecha ? `${d.fecha}T12:00:00Z` : ''),
          title: (d.title || d.id).slice(0, 180),
          detail: `decisión ${d.estado || ''}${reason ? ' · con texto registrado' : ' · sin texto'}`,
          module: modulesFrom(`${d.title || ''} ${reason}`), source: 'decisions (tabla gobernada)',
          artifact: { type: 'table', ref: `decisions#${d.id}`, sha256: null },
          sha: null, before: null, after: null, checks: [], has_diff: false, branch,
        });
      }
    } catch { /* sin tabla en este alcance: el histórico sigue igual */ }
  }
  return events;
}

function dbEvents(scope, limit = DEFAULT_LIMIT) {
  if (!dbAvailable(scope)) return { events: [], findings: [], diffs: [] };
  const events = [];
  const diffs = [];
  const hasSpec = tableExists(scope, 'changeset_spec');
  const hasOutcome = tableExists(scope, 'changeset_outcome');
  const cs = all(scope, `SELECT c.id, c.ts, c.motivo, c.estado, c.cambios, c.agente_id,
      c.state_hash_before, c.state_hash_after
      ${hasSpec ? ', s.spec_sha256, s.spec_json' : ', NULL AS spec_sha256, NULL AS spec_json'}
    FROM changesets c ${hasSpec ? 'LEFT JOIN changeset_spec s ON s.changeset_id=c.id' : ''}
    ORDER BY c.id DESC LIMIT ?`, [limit]);
  const outcomes = hasOutcome
    ? new Map(all(scope, 'SELECT changeset_id, veredicto_final, n_ops, n_usos FROM changeset_outcome ORDER BY id DESC').map((r) => [r.changeset_id, r]))
    : new Map();
  for (const c of cs) {
    const spec = parseJson(c.spec_json, null);
    const ops = Array.isArray(spec?.operations) ? spec.operations.length : (Array.isArray(spec?.ops) ? spec.ops.length : null);
    const out = outcomes.get(c.id);
    const severity = c.estado === 'abortado' ? 'warn' : (out && /ROJO/i.test(String(out.veredicto_final)) ? 'red' : 'info');
    const after = c.state_hash_after || '';
    const before = c.state_hash_before || '';
    const e = {
      id: `cs:${c.id}`, kind: c.estado === 'abortado' ? 'abort' : 'changeset', severity,
      ts: iso(c.ts), title: `#${c.id} · ${c.motivo || 'sin motivo'}`,
      detail: `${c.estado || '—'} · ${ops === null ? 'sin spec legible' : `${ops} operaciones`}`,
      module: modulesFrom(`${c.motivo || ''} ${c.spec_json || ''}`), source: 'changesets',
      artifact: { type: 'table', ref: `changesets#${c.id}`, sha256: after || c.spec_sha256 || null },
      sha: after || c.spec_sha256 || null, before, after, checks: out ? [out] : [],
      has_diff: Boolean(before && after), spec_sha256: c.spec_sha256 || null, ops,
    };
    events.push(e);
    if (before || after || ops !== null) {
      diffs.push({
        id: `diff:cs:${c.id}`, changeset_id: c.id, ts: e.ts, motivo: c.motivo,
        before, after, spec_sha256: c.spec_sha256 || null, ops,
        outcome: out || null, files: null, files_note: 'sin evidencia de archivos completos',
      });
    }
  }
  const rejects = tableExists(scope, 'preflight_rejects')
    ? all(scope, `SELECT id, ts, code, detalle, origen, ruta_spec, spec_sha256, latencia_ms, agente_id
        FROM preflight_rejects ORDER BY id DESC LIMIT ?`, [limit]) : [];
  for (const r of rejects) {
    events.push({
      id: `neg:${r.id}`, kind: 'negative', severity: 'red', ts: iso(r.ts),
      title: r.code, detail: r.detalle || '', module: modulesFrom(`${r.detalle || ''} ${r.ruta_spec || ''}`),
      source: 'preflight_rejects',
      artifact: { type: 'table', ref: `preflight_rejects#${r.id}`, sha256: r.spec_sha256 || null },
      sha: r.spec_sha256 || null, before: null, after: null, checks: [], has_diff: false,
      latency_ms: r.latencia_ms,
    });
  }
  const findings = tableExists(scope, 'audit_findings')
    ? all(scope, `SELECT f.finding_id, f.session_id, f.fase, f.tipo, f.objetivo, f.hipotesis,
        f.comando, f.salida_hash, f.resultado, f.veredicto, f.antes, f.despues,
        s.agente_id, s.ts_inicio, s.ts_fin, s.alcance
      FROM audit_findings f LEFT JOIN audit_sessions s ON s.session_id=f.session_id
      ORDER BY f.rowid DESC LIMIT ?`, [limit]) : [];
  const reasoningFindings = tableExists(scope, 'audit_findings') && tableExists(scope, 'audit_reasoning')
    ? all(scope, `SELECT f.finding_id, f.session_id, f.fase, f.tipo, f.objetivo, f.hipotesis,
        f.comando, f.salida_hash, f.resultado, f.veredicto, f.antes, f.despues,
        s.agente_id, s.ts_inicio, s.ts_fin, s.alcance
      FROM audit_findings f JOIN audit_reasoning r ON r.finding_id=f.finding_id
      LEFT JOIN audit_sessions s ON s.session_id=f.session_id
      GROUP BY f.finding_id ORDER BY MAX(r.razon_id) DESC LIMIT 12`) : [];
  const seenFinding = new Set(findings.map((f) => f.finding_id));
  const allFindings = [...findings, ...reasoningFindings.filter((f) => !seenFinding.has(f.finding_id))];
  const fids = allFindings.map((f) => f.finding_id);
  const reasoningRows = fids.length && tableExists(scope, 'audit_reasoning')
    ? all(scope, `SELECT razon_id, finding_id, paso, tipo_paso, contenido, referencia
        FROM audit_reasoning WHERE finding_id IN (${fids.map(() => '?').join(',')})
        ORDER BY finding_id, paso`, fids)
    : [];
  const reasoningByFinding = new Map();
  for (const r of reasoningRows) {
    if (!reasoningByFinding.has(r.finding_id)) reasoningByFinding.set(r.finding_id, []);
    let link = null;
    try {
      const ref = JSON.parse(r.referencia || '{}');
      link = ref.changeset ? `#${ref.changeset}` : (ref.task_id ? String(ref.task_id) : null);
    } catch { link = null; }
    const raw = `${r.paso}|${r.tipo_paso}|${r.contenido || ''}|${r.referencia || ''}`;
    reasoningByFinding.get(r.finding_id).push({
      paso: r.paso, tipo: r.tipo_paso, contenido: r.contenido || '',
      referencia: r.referencia || null, link,
      sha256: createHash('sha256').update(raw).digest('hex'),
    });
  }
  for (const f of allFindings) {
    const ts = iso(f.ts_fin || f.ts_inicio || '');
    events.push({
      id: `fnd:${f.finding_id}`, kind: 'incident', severity: sevFrom(`${f.veredicto} ${f.resultado}`),
      ts, title: f.objetivo || f.finding_id, detail: f.hipotesis || f.resultado || '',
      module: modulesFrom(`${f.objetivo || ''} ${f.hipotesis || ''}`), source: 'audit_findings',
      artifact: { type: 'table', ref: `audit_findings#${f.finding_id}`, sha256: f.salida_hash || null },
      sha: f.salida_hash || null, before: f.antes || null, after: f.despues || null,
      checks: [], has_diff: Boolean(f.antes || f.despues), session_id: f.session_id,
      reasoning: reasoningByFinding.get(f.finding_id) || [],
    });
  }
  const sessions = tableExists(scope, 'audit_sessions')
    ? all(scope, `SELECT session_id, fase, rol_emisor, agente_id, ts_inicio, ts_fin, alcance, veredicto, gsh_al_cierre
        FROM audit_sessions ORDER BY rowid DESC LIMIT ?`, [limit]) : [];
  for (const s of sessions) {
    events.push({
      id: `sess:${s.session_id}`, kind: 'session', severity: sevFrom(s.veredicto),
      ts: iso(s.ts_fin || s.ts_inicio || ''), title: s.alcance || s.session_id,
      detail: `${s.agente_id || '—'} · ${s.rol_emisor || '—'} · ${s.veredicto || '—'}`,
      module: s.fase ? `fase ${s.fase}` : 'sesión', source: 'audit_sessions',
      artifact: { type: 'table', ref: `audit_sessions#${s.session_id}`, sha256: s.gsh_al_cierre || null },
      sha: s.gsh_al_cierre || null, before: null, after: null, checks: [], has_diff: false,
    });
  }
  return { events: enrichEvents(events), findings, diffs };
}

function buildMetrics(scope, events, activity = [], activityTotal = activity.length) {
  const count = (table, where = '') => {
    try { return tableExists(scope, table) ? one(scope, `SELECT COUNT(*) n FROM ${table} ${where}`)?.n || 0 : 0; } catch { return 0; }
  };
  const lastEvent = events.reduce((max, e) => (e.ts && e.ts > max ? e.ts : max), '');
  const lastAge = ageSeconds(lastEvent);
  const lastActivity = activity.length ? activity[activity.length - 1] : null;
  const recent = activity.filter((a) => Date.now() - new Date(a.at).getTime() <= 60_000);
  const recent5 = activity.filter((a) => Date.now() - new Date(a.at).getTime() <= 5_000);
  const lastMs = lastActivity?.ms ?? null;
  // Procedencia por metrica (BATOPT): cada numero declara su fuente SQL o de
  // proceso y por que puede venir vacio/sin datos. Sin fuente no hay tarjeta.
  const SRC_LIVE_GW = { kind: 'live', ref: 'memoria del proceso gateway (sin BD)' };
  const metrics = [
    { id: 'latency_last_ms', label: 'latencia última operación', value: lastMs, display: lastMs === null ? 'sin datos' : `${lastMs} ms`, kind: 'live', updated_at: nowIso(), status: lastMs === null ? 'nodata' : (lastMs > 250 ? 'warn' : 'ok'), source: SRC_LIVE_GW, detail: lastMs === null ? 'sin datos: aun no hay operacion medida en esta vida del proceso gateway (la primera peticion lo puebla).' : 'latencia de la ultima operacion medida por el proxy del gateway.' },
    { id: 'requests_total', label: 'operaciones del gateway', value: activityTotal, display: String(activityTotal), kind: 'live', updated_at: nowIso(), status: 'ok', source: SRC_LIVE_GW, detail: 'contador en memoria desde el arranque del gateway (se reinicia al reiniciar).' },
    { id: 'requests_per_min', label: 'operaciones por minuto', value: recent.length, display: String(recent.length), kind: 'live', updated_at: nowIso(), status: 'ok', source: SRC_LIVE_GW, detail: 'operaciones registradas en la ventana de 60 s.' },
    { id: 'requests_last_5s', label: 'operaciones en 5 s', value: recent5.length, display: String(recent5.length), kind: 'live', updated_at: nowIso(), status: 'ok', source: SRC_LIVE_GW, detail: 'operaciones registradas en la ventana de 5 s.' },
    { id: 'uptime_s', label: 'uptime del gateway', value: Math.round(process.uptime()), display: `${Math.round(process.uptime())}s`, kind: 'live', updated_at: nowIso(), status: 'ok', source: SRC_LIVE_GW, detail: 'segundos desde el arranque del proceso gateway (process.uptime).' },
    { id: 'clock_epoch_s', label: 'reloj del gateway', value: Math.floor(Date.now() / 1000), display: new Date().toTimeString().slice(0, 8), kind: 'live', updated_at: nowIso(), status: 'ok', source: SRC_LIVE_GW, detail: 'reloj del proceso gateway; la UI lo convierte a tu zona horaria.' },
    { id: 'last_event_age_s', label: 'edad del último artefacto', value: lastAge, display: lastAge === null ? 'sin datos' : `${lastAge}s`, kind: 'live', updated_at: nowIso(), status: lastAge === null ? 'nodata' : (lastAge > 30 ? 'warn' : 'ok'), source: { kind: 'derived', ref: 'max(ts) de los eventos gobernados cargados' }, detail: 'segundos desde el ultimo evento de la BD; crece entre acciones gobernadas porque no hay eventos nuevos que inventar.' },
    { id: 'changesets_total', label: 'changesets', value: count('changesets'), display: String(count('changesets')), kind: 'snapshot', updated_at: nowIso(), status: 'ok', source: { kind: 'sql', ref: 'SELECT COUNT(*) FROM changesets' } },
    { id: 'changesets_applied', label: 'cambios aplicados', value: count('changesets', "WHERE estado='aplicado'"), display: String(count('changesets', "WHERE estado='aplicado'")), kind: 'snapshot', updated_at: nowIso(), status: 'ok', source: { kind: 'sql', ref: "SELECT COUNT(*) FROM changesets WHERE estado='aplicado'" } },
    { id: 'negatives_total', label: 'negativas firing', value: count('preflight_rejects'), display: String(count('preflight_rejects')), kind: 'snapshot', updated_at: nowIso(), status: count('preflight_rejects') > 0 ? 'warn' : 'ok', source: { kind: 'sql', ref: 'SELECT COUNT(*) FROM preflight_rejects' }, detail: 'las negativas quedan registradas; no se borran (ver Auditora).' },
    { id: 'incidents_total', label: 'hallazgos', value: count('audit_findings'), display: String(count('audit_findings')), kind: 'snapshot', updated_at: nowIso(), status: 'ok', source: { kind: 'sql', ref: 'SELECT COUNT(*) FROM audit_findings' } },
    { id: 'sessions_total', label: 'sesiones', value: count('audit_sessions'), display: String(count('audit_sessions')), kind: 'snapshot', updated_at: nowIso(), status: 'ok', source: { kind: 'sql', ref: 'SELECT COUNT(*) FROM audit_sessions' } },
    { id: 'checks_red', label: 'checks en rojo', value: events.filter((e) => e.kind === 'check' && e.severity === 'red').length, display: String(events.filter((e) => e.kind === 'check' && e.severity === 'red').length), kind: 'snapshot', updated_at: nowIso(), status: events.some((e) => e.kind === 'check' && e.severity === 'red') ? 'red' : 'ok', source: { kind: 'derived', ref: 'eventos kind=check && severity=red en la carga visible' }, detail: 'cuenta sobre los eventos cargados en esta snapshot (ventana visible), no sobre el historico completo.' },
  ];
  return metrics;
}

function observationNeeds() {
  // Una sola fuente: el catálogo vivo (needs.json) y el catálogo de observación
  // conviven; antes el tablero veía SOLO el segundo y por eso las columnas
  // Propuesta/En puerta/Aplicada quedaban vacías.
  const base = path.join(TALLER_ROOT, '10_Frontend');
  const out = new Map();
  for (const nombre of ['needs.json', 'needs.observation.json']) {
    const j = readJson(path.join(base, nombre), { items: [], needs: [] });
    for (const n of (Array.isArray(j.items) ? j.items : Array.isArray(j.needs) ? j.needs : [])) {
      if (n && n.id && !out.has(n.id)) out.set(n.id, n);
    }
  }
  return [...out.values()];
}

function needsBoard(scope, needs) {
  const tasks = tableExists(scope, 'tasks')
    ? all(scope, "SELECT id, estado, changeset_id, evidencia, objetivo FROM tasks WHERE id LIKE 'TAREA-OBS-%'")
    : [];
  const proposals = proposalEvents(120);
  return needs.map((n) => {
    const taskId = String(n.id).replace(/^N-OBS-/, 'TAREA-OBS-');
    const task = tasks.find((t) => t.id === taskId) || null;
    const proposal = proposals.find((e) => (Array.isArray(e.needs) && e.needs.includes(n.id))
      || String(e.title).includes(n.id) || String(e.detail || '').includes(n.id)) || null;
    const stage = task?.changeset_id ? (task.estado === 'completada' ? 'verificada' : 'aplicada') : (proposal ? 'en_puerta' : 'propuesta');
    return {
      id: n.id, title: n.title, stage,
      changeset_id: task?.changeset_id || null,
      priority: Math.min(3, Number(n.priority_default) || 3),
      evidence: task?.evidencia || '',
      proposal: proposal ? { archivo: proposal.artifact?.ref, sha256: proposal.sha } : null,
      source: n.source,
    };
  });
}

// H-A1: las firmas de proceso y las rutas de log NO viven aquí. Se leen del
// registro gobernado (10_Frontend/adapters.json); este archivo solo orquesta.
import { selectAdapter, classifyProcesses, collectLogSignals, adapterInfo, listAdapters } from './adapters.mjs';
import { detectHarness } from './harness.mjs';
import { cleanDeep } from './text.mjs';

const FLOW_STAGES = [
  { id: 'propuesta', label: 'Propuesta', role: 'Propietario', color: '#e6b45a', simple: 'Alguien propone una mejora' },
  { id: 'preflight', label: 'Preflight', role: 'Puerta', color: '#7fd4d6', simple: 'Antes: tgd_deps mira las dependencias; la puerta revisa antes de aceptar' },
  { id: 'decision', label: 'Decisión', role: 'Agente', color: '#b496dc', simple: 'Se decide si se hace (con JEV si está configurado)' },
  { id: 'changeset', label: 'Changeset', role: 'Puerta', color: '#78c896', simple: 'La puerta aplica el cambio en una copia verificada' },
  { id: 'check', label: 'Check', role: 'Evidencia', color: '#4fb3a9', simple: 'La batería comprueba el cambio (copias y subprocesos medidos)' },
  { id: 'incident', label: 'Hallazgo', role: 'Auditoría', color: '#dc6e64', simple: 'Se encontró un problema' },
  { id: 'monitor', label: 'Monitor', role: 'Sesión', color: '#9aa3b2', simple: 'Movimiento de la propia vista' },
];
const STAGE_KINDS = {
  propuesta: ['proposal'], preflight: ['negative'], decision: ['decision'],
  changeset: ['changeset', 'abort'], check: ['check'], incident: ['incident'], monitor: ['session'],
};

export function stageOfEvent(e) {
  if (e?.kind === 'proposal') return 'propuesta';
  if (e?.kind === 'negative') return 'preflight';
  if (e?.kind === 'decision') return 'decision';
  if (e?.kind === 'changeset' || e?.kind === 'abort') return 'changeset';
  if (e?.kind === 'check') return 'check';
  if (e?.kind === 'incident') return 'incident';
  return 'monitor';
}

function textOf(e) {
  return [e?.title, e?.detail, e?.artifact?.ref, e?.module, e?.source].filter(Boolean).join(' ');
}

// Proyección de progreso real. Nivel 1 = etapas con última actividad; nivel 2 =
// por necesidad, con pasos fechados y su artefacto/sha. Todo sale de eventos
// gobernados ya reunidos en collectSession; no se escribe nada.
function lastSessionStart(events = []) {
  const asc = events.filter((e) => e.ts).sort((a, b) => String(a.ts).localeCompare(String(b.ts)));
  if (!asc.length) return null;
  let start = asc[asc.length - 1].ts;
  for (let i = asc.length - 2; i >= 0; i -= 1) {
    const gap = (new Date(start).getTime() - new Date(asc[i].ts).getTime()) / 1000;
    if (gap > 1800) break; // 30 min sin eventos = otra sesión
    start = asc[i].ts;
  }
  return start;
}

export function flowProjection(events = [], board = [], totales = null) {
  const at = nowIso();
  const sessionStart = lastSessionStart(events);
  const stages = FLOW_STAGES.map((s, i) => {
    const own = events.filter((e) => stageOfEvent(e) === s.id);
    // Conteo principal = total historico por tipo (totales de la BD), no la
    // carga visible: sin esto, las etapas se saturaban en el limite (600).
    const totalEtapa = totales ? (STAGE_KINDS[s.id] || []).reduce((a, k) => a + (totales[k] || 0), 0) : own.length;
    const last = own.reduce((m, e) => (e.ts && e.ts > m ? e.ts : m), '');
    const age = ageSeconds(last);
    const lastEvent = own.find((e) => e.ts === last) || null;
    const day = 24 * 60 * 60;
    const recent24 = own.filter((e) => e.ts && (Date.now() - new Date(e.ts).getTime()) / 1000 <= day).length;
    const sessionCount = sessionStart ? own.filter((e) => e.ts && e.ts >= sessionStart).length : 0;
    return {
      ...s, order: i + 1, count: totalEtapa, recent24, session_count: sessionCount, last_ts: last || null, age_s: age,
      status: !own.length ? 'sin-datos'
        : (age !== null && age <= 30 ? 'activo'
          : (recent24 > 0 ? 'reciente' : 'en-espera')),
      last_artifact: lastEvent?.artifact?.ref || null,
      last_sha256: lastEvent?.artifact?.sha256 || lastEvent?.sha || null,
      event_ids: own.slice(0, 12).map((e) => e.id),
    };
  });
  const byId = new Map(stages.map((s) => [s.id, s]));
  // El tablero usa cuatro estados propios; se proyectan a la etapa del flujo
  // para que el mapa y el tablero hablen el mismo lenguaje.
  const boardToFlow = { propuesta: 'propuesta', en_puerta: 'preflight', aplicada: 'changeset', verificada: 'check' };
  const needs = board.map((n) => {
    const flowStage = boardToFlow[n.stage] || 'propuesta';
    const mentions = events.filter((e) => textOf(e).includes(n.id));
    const steps = mentions.map((e) => ({
      stage: stageOfEvent(e), ts: e.ts || null, event_id: e.id, kind: e.kind,
      artifact: e.artifact?.ref || null, sha256: e.artifact?.sha256 || e.sha || null,
      title: String(e.title || '').slice(0, 120),
    })).sort((a, b) => String(a.ts).localeCompare(String(b.ts)));
    // Una negativa que menciona el ID no es un avance: se conserva en `steps`
    // pero no se cuenta como "último paso" si existe evidencia positiva.
    const positive = steps.filter((s) => s.kind !== 'negative');
    const last = positive[positive.length - 1] || steps[steps.length - 1];
    const first = positive[0] || steps[0];
    const age = ageSeconds(last?.ts || '');
    return {
      id: n.id, title: n.title, stage: flowStage, board_stage: n.stage,
      stage_label: byId.get(flowStage)?.label || flowStage,
      priority: n.priority, changeset_id: n.changeset_id || null,
      evidence: n.evidence || '', source: n.source || 'gobernado',
      steps,
      status: !steps.length ? 'sin movimiento' : (age !== null && age <= 30 ? 'en movimiento' : 'en espera'),
      since: first?.ts || null, last_ts: last?.ts || null, last_age_s: age,
      note: !positive.length && steps.length
        ? 'sin avance gobernado: el único evento que menciona esta necesidad es una negativa (no cuenta como progreso)'
        : 'sin evidencia de archivos completos: solo hash, operación y check',
    };
  });
  const links = [];
  for (let i = 0; i < stages.length - 1; i += 1) links.push({ source: stages[i].id, target: stages[i + 1].id, kind: 'secuencia' });
  for (const n of needs) if (byId.has(n.stage)) links.push({ source: n.id, target: n.stage, kind: 'necesidad' });
  const nodes = [
    ...stages.map((s) => ({ id: s.id, label: s.label, type: 'stage', role: s.role, status: s.status, count: s.count })),
    ...needs.map((n) => ({ id: n.id, label: n.id, type: 'need', stage: n.stage, status: n.status })),
  ];
  return {
    schema: 'TGD_FLOW_V1', at, governed: true, last_session_start: sessionStart, stages, needs, links, nodes,
    note: 'Estado derivado de fuentes gobernadas: propuesta → en puerta → aplicada → verificada. Ninguna se implementa sin preflight → amend.',
  };
}

let procCache = { at: 0, value: null, prev: new Map(), adapter: null, busy: false };
let harnessCache = { at: 0, value: null };
function harnessInfo() {
  // El harness no cambia a mitad de sesión; si se cachea solo 45 s, cada
  // refresco vuelve a lanzar PowerShell síncrono y bloquea la UI.
  if (harnessCache.value && Date.now() - harnessCache.at < 10 * 60_000) return harnessCache.value;
  const h = detectHarness();
  harnessCache = { at: Date.now(), value: h };
  return h;
}
function detectedHarnessId() {
  return harnessInfo().detected?.id || null;
}

// Muestreador ASÍNCRONO: el event loop nunca se bloquea por PowerShell. La API
// lee la última muestra; si aún no hay, dice "primera muestra en curso" en vez
// de afirmar inactividad (H-A2/H-A4).
function refreshProcesses(adapterId) {
  const now = Date.now();
  if (procCache.busy || (procCache.adapter === adapterId && procCache.value && now - procCache.at < 2000)) return;
  procCache.busy = true;
  const ps = 'Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,Name,CommandLine,UserModeTime,KernelModeTime | ConvertTo-Json -Compress';
  execFile('powershell.exe', ['-NoProfile', '-NonInteractive', '-Command', ps], { timeout: 6000, encoding: 'utf8', windowsHide: true, maxBuffer: 12 * 1024 * 1024 }, (err, out) => {
    try {
      const parsed = !err && out && out.trim() ? JSON.parse(out) : [];
      const procs = Array.isArray(parsed) ? parsed : [parsed];
      const byPid = new Map(procs.map((p) => [Number(p.ProcessId), p]));
      const own = new Set([process.pid]);
      let cur = byPid.get(process.pid);
      let guard = 0;
      while (cur && cur.ParentProcessId && guard < 16) {
        own.add(Number(cur.ParentProcessId));
        cur = byPid.get(Number(cur.ParentProcessId));
        guard += 1;
      }
      for (const p of procs) if (/Get-CimInstance Win32_Process/.test(String(p.CommandLine || ''))) own.add(Number(p.ProcessId));
      const cls = classifyProcesses(adapterId, procs, procCache.prev, [...own]);
      const log = collectLogSignals(adapterId, Date.now());
      const logActive = Boolean(log && log.age_s <= 60);
      const working = cls.running.length > 0;
      procCache = {
        at: Date.now(), prev: cls.nextPrev, adapter: adapterId, busy: false,
        value: {
          ok: true, working, adapter: adapterInfo(adapterId),
          process_count: cls.matched.length, running: cls.running, stale: cls.stale,
          log, log_active: logActive,
          state: working ? 'working' : 'idle',
          reason: working
            ? 'proceso vivo con avance de CPU'
            : (cls.stale.length ? 'proceso vivo sin avance de CPU (stale); no cuenta como trabajando'
              : (logActive ? 'log reciente pero sin proceso vivo; no se afirma trabajo'
                : 'sin proceso con avance de CPU y sin log reciente')),
          note: 'Observado, no gobernado: sin sha de puerta; lee procesos y logs del sistema.',
        },
      };
    } catch {
      procCache = { ...procCache, at: Date.now(), busy: false };
    }
  });
}

function processLiveness(adapterId) {
  refreshProcesses(adapterId);
  if (procCache.value && procCache.adapter === adapterId) return procCache.value;
  return {
    ok: true, warming: true, working: false, adapter: adapterInfo(adapterId),
    process_count: 0, running: [], stale: [], log: null, log_active: false,
    state: 'idle', reason: 'primera muestra en curso; no se afirma inactividad',
    note: 'Observado, no gobernado: sin sha de puerta.',
  };
}

let _sesCache = { at: 0, clave: '', data: null };

function _huellaSesion(scope) {
  // Huella barata de cambio (ADR-HQ-RESPIRA2): BD+WAL (size@mtime) y el
  // directorio de propuestas. Sin cambios en disco la proyección es la
  // misma; con cambios, la clave cambia sola y se recalcula al instante.
  try {
    const _db = dbPath(scope);
    const _s = statSync(_db);
    let _wal = 'sinwal';
    try { const _w = statSync(`${_db}-wal`); _wal = `${_w.size}@${Math.round(_w.mtimeMs)}`; } catch { /* sin WAL */ }
    let _prop = 'sinprop';
    try { _prop = String(Math.round(statSync(PROPOSALS).mtimeMs)); } catch { /* sin outbox */ }
    return `${_s.size}@${Math.round(_s.mtimeMs)}|${_wal}|${_prop}`;
  } catch { return ''; }
}

export function collectSession(scope = 'parent', { limit = DEFAULT_LIMIT, activity = [], activityTotal = activity.length, liveNegatives = [] } = {}) {
  // Caché por huella (ADR-HQ-RESPIRA2, sustituye al TTL 2s de RESPIRA):
  // collectSession es síncrono y caro (~950ms con limit 600 medido); lo llaman
  // el poll de la UI (5s), el push SSE (10s) y los broadcasts. Repetirlo sin
  // cambios en la BD bloqueaba el bucle en cascada (todo el frontend
  // esperando). Con la huella, las llamadas repetidas reutilizan hasta 30s
  // (tope para refrescar proceso/actividad); si la BD cambia, recalcula ya.
  const _claveSes = `${scope}|${limit}|${_huellaSesion(scope)}`;
  if (_claveSes && _sesCache.clave === _claveSes && _sesCache.data && (Date.now() - _sesCache.at) < 30000) return _sesCache.data;
  const _out = _collectSessionInner(scope, { limit, activity, activityTotal, liveNegatives });
  _sesCache = { at: Date.now(), clave: _claveSes, data: _out };
  return _out;
}

function _collectSessionInner(scope = 'parent', { limit = DEFAULT_LIMIT, activity = [], activityTotal = activity.length, liveNegatives = [] } = {}) {
  const db = dbEvents(scope, Math.max(limit, 80));
  const proposals = proposalEvents(Math.max(limit, 80));
  const checks = checkEvents();
  const branches = branchEvents(scope, db.findings || []);
  const live = (liveNegatives || []).map((n) => ({
    id: `livneg:${n.id}`, kind: 'negative', severity: 'red', ts: iso(n.at),
    title: n.code || 'READONLY_MUTACION_RECHAZADA',
    detail: n.detalle || 'mutación rechazada por el gateway',
    module: n.path || 'gateway', source: 'gateway',
    artifact: { type: 'gateway', ref: `rejected#${n.id} · ${n.path || ''}`, sha256: null },
    sha: null, before: null, after: null, checks: [], has_diff: false,
    title_simple: 'Guard de solo lectura (esperado) · petición redirigida a intake',
    module_explain: 'gateway · guard esperado, no módulo de dominio',
    sha_tooltip: 'sin sha: el rechazo es una negativa de guard, no un artefacto gobernado',
    guard_expected: true,
  }));
  const events = enrichEvents([...db.events, ...branches, ...proposals, ...checks, ...live])
    .filter((e) => e && e.id)
    .sort((a, b) => String(b.ts).localeCompare(String(a.ts)) || String(b.id).localeCompare(String(a.id)));
  const allCount = events.length;
  const visible = events.slice(0, limit);
  // Representantes por tipo (ADR-HQ-EVENTOS-VIVOS): decision/check históricos
  // no deben quedar fuera de la ventana solo por fecha; el filtro por tipo
  // los necesita visibles. Se añaden los 3 más recientes de cada kind ausente.
  for (const kindRep of ['decision', 'check']) {
    let enVentana = visible.filter((e) => e.kind === kindRep).length;
    for (const rep of events.filter((e) => e.kind === kindRep)) {
      if (enVentana >= 3) break;
      if (!visible.some((e) => e.id === rep.id)) { visible.push(rep); enVentana += 1; }
    }
  }
  const lastTs = visible.reduce((max, e) => (e.ts && e.ts > max ? e.ts : max), '');
  const lastAge = ageSeconds(lastTs);
  const inactive = lastAge === null || lastAge > Math.round(INACTIVE_MS / 1000);
  const recentRejections = [...live, ...db.events
    .filter((e) => e.kind === 'negative' || e.kind === 'abort' || (e.kind === 'decision' && e.branch?.needs_reason))]
    .slice(0, 12);
  const gateCheck = checks.find((c) => c.severity !== 'red') || null;
  const liveGate = {
    ok: Boolean(gateCheck), code: gateCheck?.id || 'SIN_CHECK',
    detail: gateCheck ? `check legible: ${gateCheck.artifact?.ref || gateCheck.title}` : 'sin check legible; el modo vivo queda desactivado',
    policy: 'resalte solo con evento real <30 s; reproducción siempre etiquetada',
  };
  const metrics = buildMetrics(scope, events, activity, activityTotal);
  const harnessId = detectedHarnessId();
  const adapter = selectAdapter(harnessId);
  const process = processLiveness(adapter.id);
  const board = needsBoard(scope, observationNeeds());
  // Totales historicos por tipo desde la BD (no desde la carga visible):
  // sin esto, las etapas se saturaban en el limite de eventos cargados.
  const cuentaDb = (tabla, where = '') => {
    try { return tableExists(scope, tabla) ? (one(scope, `SELECT COUNT(*) n FROM ${tabla} ${where}`)?.n || 0) : 0; } catch { return 0; }
  };
  const totalesKind = {
    proposal: proposals.length,
    negative: cuentaDb('preflight_rejects'),
    decision: cuentaDb('decisions'),
    changeset: cuentaDb('changesets', "WHERE estado='aplicado'"),
    abort: cuentaDb('changesets', "WHERE estado='abortado'"),
    incident: cuentaDb('audit_findings'),
    session: cuentaDb('audit_sessions'),
    check: events.filter((e) => e.kind === 'check').length,
  };
  const flow = flowProjection(events, board, totalesKind);
  const artifactActive = !inactive;
  const state = process.working ? 'working' : (artifactActive ? 'artifacts' : 'idle');
  const byKind = {};
  for (const e of events) byKind[e.kind] = (byKind[e.kind] || 0) + 1;
  const fingerprint = [
    db.events.find((e) => e.kind === 'changeset' || e.kind === 'abort')?.id || '',
    db.events.find((e) => e.kind === 'negative')?.id || '',
    db.events.find((e) => e.kind === 'incident')?.id || '',
    branches.length, proposals.length, checks.length,
    (liveNegatives || []).length, activity.length,
  ].join('|');
  return cleanDeep({
    ok: true, schema: 'TGD_SESSION_V1', scope, profile: PROFILE,
    gsh: one(scope, "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'")?.value || null,
    generated_at: nowIso(), limit, total: allCount, eventos_construidos: allCount, totales_db: totalesKind, events: visible, by_kind: byKind,
    branches, diffs: db.diffs || [], checks: checks.slice(0, 40), proposals, recent_rejections: recentRejections,
    metrics, needs: observationNeeds(), needs_board: board, flow,
    harness_detected: harnessId,
    stabilizers: harnessInfo().stabilizers,
    adapters: listAdapters().map((a) => ({ id: a.id, name: a.name, confidence: a.confidence, simple: a.simple, why: a.why, bad: a.bad })),
    process, process_state: state,
    live_gate: liveGate,
    session: {
      id: globalThis.process.env.OPENCODE_SESSION_ID || globalThis.process.env.OPENCODE_SESSION || `gateway:${globalThis.process.pid}`,
      started_at: new Date(STARTED).toISOString(),
      uptime_s: Math.round((Date.now() - STARTED) / 1000),
      scope, harness: harnessId, events_total: allCount, last_event_ts: lastTs,
      active: state, active_stage: flow.stages.find((s) => s.status === 'activo')?.id || null,
      recent_stages: flow.stages.filter((s) => s.status === 'reciente').map((s) => s.id),
      last_session_start: flow.last_session_start,
      last_session_count: flow.stages.reduce((a, s) => a + (s.session_count || 0), 0),
    },
    active: artifactActive, agent_active: artifactActive, artifact_active: artifactActive,
    inactive_reason: inactive ? 'sin artefactos nuevos en los últimos 30 s; el histórico sigue fechado' : '',
    last_event_ts: lastTs, last_event_age_s: lastAge,
    fingerprint,
    sources: ['changesets', 'preflight_rejects', 'audit_findings', 'audit_reasoning', 'audit_sessions', 'PROPUESTAS_FRONTEND', 'evidencia'],
    no_tokens: 'tokens y coste no se muestran: no hay fuente gobernada (D-3)',
  });
}

export function exportSession(scope = 'parent') {
  const s = collectSession(scope, { limit: 100000, activity: [] });
  const events = s.events;
  const payload = {
    'session/events.json': JSON.stringify({ schema: 'TGD_SESSION_EVENTS_V1', events }, null, 2),
    'session/checks.json': JSON.stringify({ schema: 'TGD_SESSION_CHECKS_V1', checks: events.filter((e) => e.kind === 'check') }, null, 2),
    'session/negatives.json': JSON.stringify({ schema: 'TGD_SESSION_NEGATIVES_V1', negatives: events.filter((e) => e.kind === 'negative') }, null, 2),
    'session/decisions.json': JSON.stringify({ schema: 'TGD_SESSION_DECISIONS_V1', decisions: s.branches }, null, 2),
    'session/diffs.json': JSON.stringify({ schema: 'TGD_SESSION_DIFFS_V1', diffs: s.diffs }, null, 2),
    'session/metrics.json': JSON.stringify({ schema: 'TGD_SESSION_METRICS_V1', metrics: s.metrics }, null, 2),
    'session/needs.json': JSON.stringify({ schema: 'TGD_SESSION_NEEDS_V1', needs: s.needs, board: s.needs_board }, null, 2),
  };
  const filesManifest = {};
  for (const [name, txt] of Object.entries(payload)) {
    filesManifest[name] = { sha256: sha(Buffer.from(txt)), bytes: Buffer.byteLength(txt) };
  }
  const manifest = {
    schema: 'TGD_SESSION_EXPORT_V1',
    generated_at: nowIso(), scope, gsh: null,
    event_count: events.length,
    event_ids: events.map((e) => e.id),
    files: filesManifest,
    no_tokens: s.no_tokens,
    note: 'paquete verificable; no incluye tokens ni coste (D-3)',
  };
  payload['session/manifest.json'] = JSON.stringify(manifest, null, 2);
  const zip = zipFiles(payload);
  if (zip.length > EXPORT_LIMIT) {
    const err = new Error('EXPORT_LIMITE_50MB');
    err.code = 'EXPORT_LIMITE_50MB';
    err.bytes = zip.length;
    throw err;
  }
  const manifestSha = sha(Buffer.from(payload['session/manifest.json']));
  return { ok: true, buffer: zip, sha256: sha(zip), bytes: zip.length, manifest, manifest_sha256: manifestSha, file_count: Object.keys(payload).length };
}

export function verifyExport(dataBase64 = '') {
  const b64 = String(dataBase64 || '').replace(/^data:[^,]+,/, '');
  let buf;
  try { buf = Buffer.from(b64, 'base64'); } catch { throw Object.assign(new Error('IMPORT_BASE64_INVALIDO'), { code: 'IMPORT_BASE64_INVALIDO' }); }
  if (!buf.length) throw Object.assign(new Error('IMPORT_VACIO'), { code: 'IMPORT_VACIO' });
  if (buf.length > EXPORT_LIMIT) throw Object.assign(new Error('IMPORT_LIMITE_50MB'), { code: 'IMPORT_LIMITE_50MB' });
  const files = unzipFiles(buf);
  const manifestRaw = files['session/manifest.json'];
  if (!manifestRaw) throw Object.assign(new Error('SESSION_INCOMPLETA'), { code: 'SESSION_INCOMPLETA', detalle: 'falta session/manifest.json' });
  const manifest = parseJson(manifestRaw.toString('utf8'), null);
  if (!manifest) throw Object.assign(new Error('MANIFIESTO_INVALIDO'), { code: 'MANIFIESTO_INVALIDO' });
  for (const [name, meta] of Object.entries(manifest.files || {})) {
    const f = files[name];
    if (!f) throw Object.assign(new Error(`SESSION_INCOMPLETA:${name}`), { code: 'SESSION_INCOMPLETA', detalle: `falta ${name}` });
    const got = sha(f);
    if (got !== meta.sha256) throw Object.assign(new Error(`SHA_INVALIDO:${name}`), { code: 'SHA_INVALIDO', detalle: name });
  }
  const eventsRaw = files['session/events.json'];
  if (!eventsRaw) throw Object.assign(new Error('SESSION_INCOMPLETA'), { code: 'SESSION_INCOMPLETA', detalle: 'falta events.json' });
  const events = parseJson(eventsRaw.toString('utf8'), null)?.events || [];
  const ids = events.map((e) => e.id);
  const orderOk = ids.length === (manifest.event_ids || []).length && ids.every((id, i) => id === manifest.event_ids[i]);
  if (!orderOk) throw Object.assign(new Error('SESSION_INCOMPLETA'), { code: 'SESSION_INCOMPLETA', detalle: 'el orden o el conjunto de eventos no coincide con el manifiesto' });
  return {
    ok: true, code: 'SESSION_VERIFICADA', zip_sha256: sha(buf), bytes: buf.length,
    event_count: events.length, order_ok: true,
    manifest_sha256: sha(manifestRaw), files: Object.keys(files).sort(),
    note: 'eventos verificados en el mismo orden; sin tokens/coste (D-3)',
  };
}

export { EXPORT_LIMIT };
