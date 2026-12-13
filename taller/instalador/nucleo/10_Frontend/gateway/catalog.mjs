// TGD · gateway/catalog.mjs — proyección read-only del SSoT.
// Cada número viaja con su check, su fuente y el sha del artefacto que lo prueba.
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync, statSync } from 'node:fs';
import path from 'node:path';
import {
  all, one, openReadOnly, dbAvailable, dbPath, tableExists, columns,
  WORKSPACE_ROOT, TALLER_ROOT, PROFILE, LAYOUT,
} from './db.mjs';

export const SCHEMA = 'TGD_FRONTEND_API_V1';

export function sha256(buf) {
  return createHash('sha256').update(buf).digest('hex');
}

export function sha256File(p) {
  return sha256(readFileSync(p));
}

function stripBom(t) {
  return t.charCodeAt(0) === 0xfeff ? t.slice(1) : t;
}

export function resolveEvidence(rel) {
  const clean = String(rel || '').replaceAll('\\', '/').replace(/^\/+/, '');
  const cands = [
    path.resolve(WORKSPACE_ROOT, clean),
    path.resolve(TALLER_ROOT, clean),
    path.resolve(WORKSPACE_ROOT, 'taller', clean),
  ];
  for (const p of cands) {
    const base = p.toLowerCase();
    if (!base.startsWith(WORKSPACE_ROOT.toLowerCase())) continue;
    if (existsSync(p) && statSync(p).isFile()) return p;
  }
  return null;
}

export function drillState(mtimeISO, nowMs = Date.now()) {
  // Frescura del drill: función pura para que el umbral de 90 días sea
  // verificable con una fecha simulada sin tocar el artefacto real.
  const t = Date.parse(mtimeISO || '');
  if (!Number.isFinite(t)) return { dias: null, vencido: false, nivel: 'gap', detalle: 'sin fecha legible del drill' };
  const dias = Math.max(0, Math.floor((nowMs - t) / 86400000));
  const vencido = dias > 90;
  return {
    dias, vencido, nivel: vencido ? 'red' : (dias > 60 ? 'gap' : 'green'),
    detalle: vencido ? `drill VENCIDO: ${dias} días > 90; repetir restauración`
      : `drill vigente: ${dias} días ≤ 90 (alerta a los 90)`,
  };
}

export function evidenceInfo(rel) {
  const p = resolveEvidence(rel);
  if (!p) return { path: String(rel), exists: false, sha256: null, bytes: 0 };
  const st = statSync(p);
  return {
    path: path.relative(WORKSPACE_ROOT, p).replaceAll('\\', '/'),
    exists: true, sha256: sha256File(p), bytes: st.size,
    mtime: st.mtime.toISOString(),
  };
}

function latestArtifact(prefix, ext = '.json') {
  const dir = path.join(WORKSPACE_ROOT, 'estado');
  if (!existsSync(dir)) return null;
  const hits = readdirSync(dir)
    .filter((f) => f.startsWith(prefix) && f.endsWith(ext))
    .map((f) => ({ f, p: path.join(dir, f), m: statSync(path.join(dir, f)).mtimeMs }))
    .sort((a, b) => b.m - a.m);
  return hits[0] || null;
}

function parseLastJsonLine(file) {
  const txt = stripBom(readFileSync(file, 'utf8'));
  const lines = txt.split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
  for (let i = lines.length - 1; i >= 0; i -= 1) {
    const l = lines[i];
    if (l.startsWith('{')) {
      try { return JSON.parse(l); } catch { /* siguiente */ }
    }
  }
  // JSON multi-línea: primer objeto equilibrado
  const start = txt.indexOf('{');
  if (start < 0) return null;
  let depth = 0; let inStr = false; let esc = false;
  for (let i = start; i < txt.length; i += 1) {
    const c = txt[i];
    if (inStr) {
      if (esc) esc = false;
      else if (c === '\\') esc = true;
      else if (c === '"') inStr = false;
      continue;
    }
    if (c === '"') inStr = true;
    else if (c === '{') depth += 1;
    else if (c === '}') {
      depth -= 1;
      if (depth === 0) {
        try { return JSON.parse(txt.slice(start, i + 1)); } catch { return null; }
      }
    }
  }
  return null;
}

export function snapshot(scope = 'parent') {
  if (!dbAvailable(scope)) {
    return {
      ok: false, schema: SCHEMA, scope, profile: PROFILE, layout: LAYOUT,
      error: 'DB_NO_DISPONIBLE', db: dbPath(scope).replaceAll('\\', '/'),
    };
  }
  const db = openReadOnly(scope);
  const meta = Object.fromEntries(
    all(scope, "SELECT key, value FROM ssot_meta WHERE key IN ('GLOBAL_STATE_HASH','SCHEMA_VERSION','SSOT_VERSION')")
      .map((r) => [r.key, r.value]),
  );
  const gsh = meta.GLOBAL_STATE_HASH || '';
  const count = (t) => (tableExists(scope, t)
    ? one(scope, `SELECT COUNT(*) n FROM "${t}"`).n : null);
  const cCols = columns(scope, 'criteria');
  const hasSup = cCols.includes('superseded_by');
  const hasEv = cCols.includes('contraejemplo_estado');
  const capCols = columns(scope, 'capabilities');
  const debtCols = columns(scope, 'debts');
  const counts = {
    entities: count('entities'),
    processes: count('processes'),
    flows: count('flows'),
    elements: count('elements'),
    decisions: count('decisions'),
    criteria: tableExists(scope, 'criteria')
      ? one(scope, `SELECT COUNT(*) n FROM criteria${hasSup ? ' WHERE superseded_by IS NULL' : ''}`).n : null,
    criteria_executed: tableExists(scope, 'criteria') && hasEv
      ? one(scope, `SELECT COUNT(*) n FROM criteria WHERE contraejemplo_estado='EJECUTADO'${hasSup ? ' AND superseded_by IS NULL' : ''}`).n : null,
    capabilities: tableExists(scope, 'capabilities') && capCols.length ? count('capabilities') : null,
    capabilities_complete: tableExists(scope, 'capabilities') && capCols.includes('estado')
      ? one(scope, "SELECT COUNT(*) n FROM capabilities WHERE estado='COMPLETA'").n : null,
    debts_open: tableExists(scope, 'debts') && debtCols.includes('estado')
      ? one(scope, "SELECT COUNT(*) n FROM debts WHERE estado!='cerrada'").n : null,
    contracts: count('contracts'),
    changesets: count('changesets'),
    changesets_applied: tableExists(scope, 'changesets')
      ? one(scope, "SELECT COUNT(*) n FROM changesets WHERE estado='aplicado'").n : null,
    changesets_aborted: tableExists(scope, 'changesets')
      ? one(scope, "SELECT COUNT(*) n FROM changesets WHERE estado='abortado'").n : null,
    preflight_rejects: count('preflight_rejects'),
    defect_log: count('defect_log'),
    dependencies: count('dependencies'),
    audit_findings: count('audit_findings'),
    checkpoints: count('checkpoint_blocks'),
  };
  let head = null;
  if (tableExists(scope, 'checkpoint_blocks') && columns(scope, 'checkpoint_blocks').includes('block_hash')) {
    head = one(scope, 'SELECT seq, block_hash, prev_hash, gsh, created_at, kind, origen_id FROM checkpoint_blocks ORDER BY seq DESC LIMIT 1');
  }
  let manifest = null;
  const mf = path.join(path.dirname(dbPath(scope)), 'STATE_MANIFEST.json');
  if (existsSync(mf)) {
    try {
      const j = JSON.parse(stripBom(readFileSync(mf, 'utf8')));
      manifest = {
        path: path.relative(WORKSPACE_ROOT, mf).replaceAll('\\', '/'),
        gsh: j?.anclajes?.global_state_hash || null,
        digest: j?.firma?.digest || null,
        sha256: sha256File(mf),
        signature_algorithm: j?.firma?.algoritmo || null,
      };
    } catch { manifest = { path: mf, error: 'MANIFEST_ILEGIBLE' }; }
  }
  const dbFile = dbPath(scope);
  const st = statSync(dbFile);
  return {
    ok: true, schema: SCHEMA, scope, profile: PROFILE, layout: LAYOUT,
    db: path.relative(WORKSPACE_ROOT, dbFile).replaceAll('\\', '/'),
    db_bytes: st.size, db_mtime: st.mtime.toISOString(),
    gsh, meta, counts,
    chain_head: head,
    manifest,
    read_only: true,
    query_only: Number(Object.values(db.prepare('PRAGMA query_only').get())[0]) === 1,
    generated_at: new Date().toISOString(),
  };
}

let _grafoCache = { clave: null, data: null };

export function graph(scope = 'parent', layers = null) {
  if (!dbAvailable(scope)) return { ok: false, nodes: [], links: [], error: 'DB_NO_DISPONIBLE' };
  // Caché por GSH (ADR-HQ-GRAFO-CACHE): el grafo deriva solo de tablas
  // gobernadas cubiertas por el hash de estado — misma GSH, mismo grafo.
  // GSH nueva recalcula siempre (nunca rancio); el hit declara desde_cache.
  let _gsh = null;
  try { _gsh = one(scope, "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'")?.value || null; } catch { _gsh = null; }
  const _clave = _gsh ? `${scope}|${_gsh}|${Array.isArray(layers) ? layers.join(',') : ''}` : null;
  if (_clave && _grafoCache.clave === _clave && _grafoCache.data) {
    return { ..._grafoCache.data, generated_at: new Date().toISOString(), desde_cache: true };
  }
  const allow = Array.isArray(layers) && layers.length ? new Set(layers) : null;
  const nodes = new Map();
  const clusterOf = (n) => {
    if (n.layer === 'process') return 'procesos';
    if (n.layer === 'decision') return 'autoridad';
    if (n.layer === 'reference') return 'frontera';
    if (String(n.id).startsWith('REGISTRO:')) return 'registros';
    if (String(n.id).startsWith('tgd_') || String(n.id).endsWith('.py')) return 'motor';
    if (/^[ED]\d/.test(String(n.id)) || n.id === 'TGD') return 'frontera';
    if (String(n.id).startsWith('p_') || String(n.id).startsWith('d_')) return 'promo_hub';
    return 'dominio';
  };
  const generic = (name) => !name || /m[óo?]dulo del motor/i.test(name);
  const nameCount = new Map();
  const add = (n) => {
    if (!n || !n.id) return;
    if (allow && !allow.has(n.layer)) return;
    const label = (n.layer === 'entity' && generic(n.name)) ? n.id : (n.name || n.id);
    if (!nodes.has(n.id)) nodes.set(n.id, { ...n, label, cluster: clusterOf(n), degree: 0 });
  };
  if (tableExists(scope, 'entities')) {
    for (const r of all(scope, 'SELECT id, kind, name, descripcion, ref_decision FROM entities')) {
      add({ id: r.id, label: r.name || r.id, layer: 'entity', kind: r.kind || 'entidad', detail: r.descripcion || '', ref: r.ref_decision || null });
    }
  }
  if (tableExists(scope, 'processes')) {
    for (const r of all(scope, 'SELECT id, parent_id, level, name, description, rol FROM processes')) {
      add({ id: r.id, label: r.name || r.id, layer: 'process', kind: `proceso·n${r.level}`, detail: r.description || '', ref: r.rol || null, parent: r.parent_id });
    }
  }
  if (tableExists(scope, 'decisions')) {
    for (const r of all(scope, "SELECT id, title, domain, estado FROM decisions WHERE estado='accepted'")) {
      add({ id: r.id, label: r.id, layer: 'decision', kind: `decisión·${r.domain}`, detail: r.title || '', ref: r.estado });
    }
  }
  const links = [];
  if (tableExists(scope, 'dependencies')) {
    for (const r of all(scope, "SELECT origen, destino, tipo_arista FROM dependencies WHERE COALESCE(estado,'active')='active'")) {
      if (allow && (!nodes.has(r.origen) || !nodes.has(r.destino))) continue;
      if (!nodes.has(r.origen)) {
        add({ id: r.origen, label: r.origen, layer: 'reference', kind: 'referencia', detail: 'extremo declarado en dependencies', ref: null });
      }
      if (!nodes.has(r.destino)) {
        add({ id: r.destino, label: r.destino, layer: 'reference', kind: 'referencia', detail: 'extremo declarado en dependencies', ref: null });
      }
      links.push({ source: r.origen, target: r.destino, type: r.tipo_arista });
      nodes.get(r.origen).degree += 1;
      nodes.get(r.destino).degree += 1;
    }
  }
  const arr = [...nodes.values()];
  const byLayer = arr.reduce((a, n) => { a[n.layer] = (a[n.layer] || 0) + 1; return a; }, {});
  const byCluster = arr.reduce((a, n) => { a[n.cluster] = (a[n.cluster] || 0) + 1; return a; }, {});
  const byType = links.reduce((a, l) => { a[l.type] = (a[l.type] || 0) + 1; return a; }, {});
  const _out = { ok: true, scope, nodes: arr, links, stats: { nodes: arr.length, links: links.length, byLayer, byCluster, byType }, generated_at: new Date().toISOString(), desde_cache: false };
  if (_clave) _grafoCache = { clave: _clave, data: _out };
  return _out;
}

export function chain(scope = 'parent', limit = 160) {
  if (!dbAvailable(scope)) return { ok: false, items: [] };
  const hasSpec = tableExists(scope, 'changeset_spec');
  const hasTasks = tableExists(scope, 'tasks');
  const sql = `SELECT c.id, c.ts, c.motivo, c.estado, c.cambios, c.agente_id,
                      c.state_hash_before, c.state_hash_after
               ${hasSpec ? ', s.spec_sha256' : ', NULL AS spec_sha256'}
               ${hasTasks ? ", (SELECT group_concat(id, ' ') FROM tasks t WHERE t.changeset_id=c.id) AS tasks" : ', NULL AS tasks'}
               FROM changesets c
               ${hasSpec ? 'LEFT JOIN changeset_spec s ON s.changeset_id=c.id' : ''}
               ORDER BY c.id DESC LIMIT ?`;
  const items = all(scope, sql, [Math.min(Math.max(limit, 1), 600)]);
  let head = null;
  if (tableExists(scope, 'checkpoint_blocks')) {
    head = one(scope, 'SELECT seq, block_hash, prev_hash, gsh, created_at FROM checkpoint_blocks ORDER BY seq DESC LIMIT 1');
  }
  return { ok: true, scope, head, items };
}

export function rejects(scope = 'parent', limit = 120) {
  if (!dbAvailable(scope) || !tableExists(scope, 'preflight_rejects')) return { ok: true, items: [] };
  return {
    ok: true,
    items: all(scope, `SELECT id, ts, agente_id, code, detalle, origen, ruta_spec,
                              spec_sha256, latencia_ms, version_motor
                       FROM preflight_rejects ORDER BY id DESC LIMIT ?`, [Math.min(limit, 400)]),
  };
}

export function negatives(scope = 'parent') {
  if (!dbAvailable(scope)) return { ok: true, items: [] };
  const items = [];
  if (tableExists(scope, 'preflight_rejects')) {
    for (const r of all(scope, `SELECT code, COUNT(*) n, MIN(ts) first_ts, MAX(ts) last_ts,
        (SELECT detalle FROM preflight_rejects x WHERE x.code=p.code ORDER BY x.id DESC LIMIT 1) sample
      FROM preflight_rejects p GROUP BY code`)) {
      items.push({ source: 'preflight_rejects', ...r });
    }
  }
  if (tableExists(scope, 'broker_events')) {
    for (const r of all(scope, `SELECT code, COUNT(*) n, MIN(ts) first_ts, MAX(ts) last_ts,
        (SELECT detalle FROM broker_events x WHERE x.code=b.code ORDER BY x.id DESC LIMIT 1) sample
      FROM broker_events b WHERE resultado='BLOQUEADO' GROUP BY code`)) {
      items.push({ source: 'broker_events', ...r });
    }
  }
  if (tableExists(scope, 'changeset_outcome')) {
    for (const r of all(scope, `SELECT o.veredicto_final AS code, COUNT(*) n, MIN(o.ts) first_ts, MAX(o.ts) last_ts,
        (SELECT c.motivo FROM changeset_outcome x JOIN changesets c ON c.id=x.changeset_id
          WHERE x.veredicto_final=o.veredicto_final ORDER BY x.id DESC LIMIT 1) sample
      FROM changeset_outcome o WHERE o.veredicto_final LIKE 'ABORT%' GROUP BY o.veredicto_final`)) {
      items.push({ source: 'changeset_outcome', ...r });
    }
  }
  items.sort((a, b) => b.n - a.n);
  return { ok: true, items };
}

export function incidents(scope = 'parent', limit = 80) {
  if (!dbAvailable(scope) || !tableExists(scope, 'audit_findings')) return { ok: true, total: 0, ultimo: null, items: [] };
  const total = one(scope, 'SELECT COUNT(*) n FROM audit_findings')?.n || 0;
  const ultimo = one(scope, 'SELECT finding_id FROM audit_findings ORDER BY rowid DESC LIMIT 1')?.finding_id || null;
  return {
    ok: true, total, ultimo,
    items: all(scope, `
      SELECT f.finding_id, f.session_id, f.fase, f.tipo, f.objetivo, f.hipotesis,
             f.comando, f.salida_hash, f.resultado, f.veredicto, f.antes, f.despues,
             s.agente_id, s.rol_emisor, s.ts_inicio, s.ts_fin,
             (SELECT COUNT(*) FROM audit_reasoning r WHERE r.finding_id=f.finding_id) n_razon
      FROM audit_findings f LEFT JOIN audit_sessions s ON s.session_id=f.session_id
      ORDER BY (f.antes IS NOT NULL) DESC, f.fase DESC, f.finding_id DESC LIMIT ?`,
    [Math.min(limit, 300)]),
  };
}

export function incident(scope = 'parent', id = '') {
  if (!dbAvailable(scope) || !tableExists(scope, 'audit_findings')) return { ok: false };
  const f = one(scope, `SELECT f.*, s.agente_id, s.rol_emisor, s.ts_inicio, s.ts_fin, s.alcance
                        FROM audit_findings f LEFT JOIN audit_sessions s ON s.session_id=f.session_id
                        WHERE f.finding_id=?`, [id]);
  if (!f) return { ok: false, error: 'NO_EXISTE' };
  const reasoning = tableExists(scope, 'audit_reasoning')
    ? all(scope, 'SELECT razon_id, paso, tipo_paso, contenido, referencia FROM audit_reasoning WHERE finding_id=? ORDER BY paso, razon_id', [id])
    : [];
  return { ok: true, finding: f, reasoning };
}

export function flowMap(scope = 'parent') {
  if (!dbAvailable(scope)) return { ok: false, flows: [], processes: [] };
  const flows = tableExists(scope, 'flows')
    ? all(scope, 'SELECT id, nivel, etiqueta, composicion, origen, destino, estado, motivo FROM flows ORDER BY nivel, id')
    : [];
  const processes = tableExists(scope, 'processes')
    ? all(scope, 'SELECT id, parent_id, level, name, description, rol FROM processes ORDER BY level, id')
    : [];
  const levels = [...new Set(flows.map((f) => f.nivel))].sort((a, b) => a - b);
  return { ok: true, scope, flows, processes, levels, generated_at: new Date().toISOString() };
}

export function metrics(scope = 'parent') {
  if (!dbAvailable(scope)) return { ok: false, items: [] };
  const s = snapshot(scope);
  const items = [];
  const add = (m) => items.push({ schema: 'METRIC_V1', ...m });

  const mf = s.manifest;
  // Artefacto del panel vigente (MAPA_AB mas reciente): los checks de conteo
  // citan este archivo con su sha real; sin artefacto, nunca un verde inventado.
  const mapaAb = latestArtifact('MAPA_AB_', '.json');
  const mapaPath = mapaAb ? path.relative(WORKSPACE_ROOT, mapaAb.p).replaceAll('\\', '/') : null;
  const mapaSha = mapaAb ? sha256File(mapaAb.p) : null;
  add({
    id: 'gsh', label: 'Global State Hash', value: s.gsh, display: `${s.gsh.slice(0, 12)}…`,
    check: {
      code: 'NEW-02 / STATE_MANIFEST',
      status: mf && mf.gsh === s.gsh ? 'green' : 'red',
      detail: mf ? `manifiesto ${mf.signature_algorithm || 'sin firma'} · gsh ${mf.gsh === s.gsh ? 'coincide' : 'DIVERGE'}` : 'sin manifiesto legible',
      artifact: mf?.path || null, sha256: mf?.sha256 || null,
    },
    source: { kind: 'sql', ref: "ssot_meta WHERE key='GLOBAL_STATE_HASH'" },
  });
  add({
    id: 'changesets', label: 'Cambios aplicados', value: s.counts.changesets_applied,
    display: `${s.counts.changesets_applied} / ${s.counts.changesets}`,
    check: { code: 'H02', status: s.counts.changesets ? 'green' : 'red', detail: `cadena append-only; ${s.counts.changesets_aborted} abortos leídos como spec`, artifact: 'taller/02_Base_Datos/STATE_MANIFEST.json', sha256: mf?.sha256 || null },
    source: { kind: 'sql', ref: 'changesets GROUP BY estado' },
  });
  if (s.counts.criteria != null) {
    add({
      id: 'criteria', label: 'Criterios ejecutados', value: s.counts.criteria_executed,
      display: `${s.counts.criteria_executed ?? '—'}/${s.counts.criteria}`,
      check: { code: 'PANEL-SSOT', status: s.counts.criteria_executed === s.counts.criteria ? 'green' : 'gap', detail: 'cada criterio con contraejemplo EJECUTADO; denominador vivo', artifact: scope === 'parent' ? mapaPath : null, sha256: scope === 'parent' ? mapaSha : null },
      source: { kind: 'sql', ref: 'criteria (superseded_by si existe)' },
    });
  }
  if (s.counts.capabilities != null) {
    add({
      id: 'capabilities', label: 'Capacidades COMPLETA', value: s.counts.capabilities_complete,
      display: `${s.counts.capabilities_complete}/${s.counts.capabilities}`,
      check: { code: 'CAP-02', status: (s.counts.capabilities > 0 && s.counts.capabilities_complete === s.counts.capabilities) ? 'green' : 'gap', detail: 'COMPLETA exige >=1 criterio EJECUTADO y N/N en su cobertura', artifact: mapaPath, sha256: mapaSha },
      source: { kind: 'sql', ref: 'capabilities GROUP BY estado' },
    });
  }
  add({
    id: 'contracts', label: 'Contratos AST', value: s.counts.contracts,
    display: String(s.counts.contracts),
    check: { code: 'F09', status: 'green', detail: 'caja negra de contratos; hash de código y refs Nivel 1', artifact: 'taller/02_Base_Datos/STATE_MANIFEST.json', sha256: mf?.sha256 || null },
    source: { kind: 'sql', ref: 'contracts' },
  });
  if (s.counts.debts_open != null) {
    add({
      id: 'debts', label: 'Deudas abiertas', value: s.counts.debts_open,
      display: `${s.counts.debts_open} abiertas`,
      check: { code: 'PANEL-SSOT', status: 'gap', detail: 'deuda declarada, no amnistiada; las del Propietario quedan diferidas', artifact: scope === 'parent' ? mapaPath : null, sha256: scope === 'parent' ? mapaSha : null },
      source: { kind: 'sql', ref: "debts WHERE estado!='cerrada'" },
    });
  }
  add({
    id: 'preflight', label: 'Rechazos de preflight', value: s.counts.preflight_rejects,
    display: `${s.counts.preflight_rejects} rechazos`,
    check: { code: 'PREFLIGHT', status: 'green', detail: 'el "no" queda registrado con spec sha y código; no se borra', artifact: evidenceInfo('taller/02_Base_Datos/STATE_MANIFEST.json').path, sha256: mf?.sha256 || null },
    source: { kind: 'sql', ref: 'preflight_rejects' },
  });

  if (scope === 'parent') {
  const val = latestArtifact('VALIDATE_FINAL_', '.json');
  // Validate vivo (ADR-HQ-FLOW-VIVO): la última sesión de auditoría cerrada
  // por regen trae veredicto + gsh_al_cierre de la BD; el artefacto JSON del
  // pasado solo vale si coincide. Sin sesión ni artefacto: sin métrica.
  let sesUlt = null;
  try { sesUlt = one(scope, 'SELECT session_id, veredicto, gsh_al_cierre FROM audit_sessions ORDER BY rowid DESC LIMIT 1'); } catch { sesUlt = null; }
  if (val || sesUlt) {
    const d = val ? parseLastJsonLine(val.p) : null;
    const okArt = d && d.veredicto === 'VERDE';
    const okSes = Boolean(sesUlt && sesUlt.gsh_al_cierre === s.gsh && /VERDE/i.test(String(sesUlt.veredicto || '')));
    add({
      id: 'validate', label: 'Validate',
      value: okSes ? 'VERDE' : (sesUlt ? String(sesUlt.veredicto || 'ROJO') : (okArt ? `${d.n_conformes}/${d.n_total}` : 'ROJO')),
      display: okSes ? 'VERDE (sesión vigente)' : (sesUlt ? `${sesUlt.veredicto || 'sin veredicto'}` : (okArt ? `${d.n_conformes}/${d.n_total} VERDE` : 'ROJO')),
      check: { code: 'VALIDATE', status: (okSes || (!sesUlt && okArt)) ? 'green' : 'red',
        detail: sesUlt ? `sesión ${sesUlt.session_id} · gsh ${String(sesUlt.gsh_al_cierre || '').slice(0, 12)}… ${sesUlt.gsh_al_cierre === s.gsh ? 'coincide con vivo' : '≠ vivo'}${val ? ` · artefacto ${path.basename(val.p)}` : ''}` : (d ? `gsh ${String(d.gsh).slice(0, 12)}… · artefacto, no vivo` : 'artefacto ilegible'),
        artifact: val ? path.relative(WORKSPACE_ROOT, val.p).replaceAll('\\', '/') : null, sha256: val ? sha256File(val.p) : null },
      source: sesUlt ? { kind: 'db', ref: 'audit_sessions (última)' } : { kind: 'file', ref: path.basename(val.p) },
    });
  }
  const faro = latestArtifact('FARO_', '.json');
  if (faro) {
    const d = parseLastJsonLine(faro.p);
    const pub = d?.publicable === true;
    add({
      id: 'faro', label: 'Faro', value: d?.compuesto ?? null,
      display: d?.compuesto != null ? `${Number(d.compuesto).toFixed(4)} ${pub ? 'publicable' : 'NO publicable'}` : 's/d',
      check: { code: 'FARO', status: pub ? 'green' : 'red', detail: `hard_gate: ${(d?.hard_gate?.motivos || []).join(', ') || 'sin motivos'}`, artifact: path.relative(WORKSPACE_ROOT, faro.p).replaceAll('\\', '/'), sha256: sha256File(faro.p) },
      source: { kind: 'file', ref: path.basename(faro.p) },
    });
  }
  // Patrones (F16) visibles con artefacto: el vault es la fuente de formas y
  // el estado sale del artefacto validate vigente (rojo solo si PATTERN rojea).
  const vaultInfo = evidenceInfo('taller/TGD_Pattern_Vault.json');
  let formasPat = null;
  if (vaultInfo.exists) {
    try {
      const v = JSON.parse(readFileSync(resolveEvidence('taller/TGD_Pattern_Vault.json'), 'utf8'));
      formasPat = Array.isArray(v.patrones) ? v.patrones.length : null;
    } catch { formasPat = null; }
  }
  const patRojos = val ? (parseLastJsonLine(val.p)?.rojos || []) : [];
  add({
    id: 'patrones', label: 'Patrones del vault', value: formasPat,
    display: formasPat !== null ? `${formasPat} patrones curados en vault` : 'sin vault',
    check: { code: 'PATTERN', status: !val ? 'gap' : (Array.isArray(patRojos) && patRojos.some((x) => (x.code || x) === 'PATTERN') ? 'red' : 'green'), detail: 'vault curado (TGD_Pattern_Vault.json): patrones de diseno declarados; distinto de las formas operacionales de la BD (metrica siguiente)', artifact: vaultInfo.exists ? vaultInfo.path : null, sha256: vaultInfo.exists ? vaultInfo.sha256 : null },
    source: { kind: 'file', ref: 'taller/TGD_Pattern_Vault.json' },
  });
  // D1 (2026-12-12): las formas operacionales viven en la BD (system_patterns
  // activas del arbitro F16) y no son el vault curado de arriba: dos numeros
  // reales con nombres distintos, para que nadie lea 30 donde hay 89 ni al reves.
  let formasDb = null;
  try { formasDb = Number(all(scope, "SELECT COUNT(*) AS n FROM system_patterns WHERE estado='active'")[0]?.n ?? 0); } catch { formasDb = null; }
  add({
    id: 'formas', label: 'Formas operacionales', value: formasDb,
    display: formasDb !== null ? `${formasDb} formas activas en BD` : 'sin dato',
    check: { code: 'PATTERN', status: formasDb === null ? 'gap' : (Array.isArray(patRojos) && patRojos.some((x) => (x.code || x) === 'PATTERN') ? 'red' : 'green'), detail: 'formas canonicas que el arbiter verifica contra el codigo (system_patterns activas); el vault curado es la metrica anterior', artifact: null, sha256: null },
    source: { kind: 'db', ref: 'system_patterns (estado=active)' },
  });
  // Batería viva (ADR-HQ-FLOW-VIVO): último FINAL*.log real de la evidencia
  // HQ (el PACKAGE_FINAL.out histórico quedó congelado en 105/105).
  let batTxt = null; let batArt = null; let batSha = null; let batRef = 'PACKAGE_FINAL.out';
  try {
    const dirB = path.join(WORKSPACE_ROOT, 'estado', 'HQ_234');
    const finals = readdirSync(dirB).filter((f) => /^BATERIA_V62_FINAL\d+\.log$/.test(f))
      .map((f) => ({ f, p: path.join(dirB, f), m: statSync(path.join(dirB, f)).mtimeMs })).sort((a, b) => b.m - a.m);
    if (finals.length) {
      batTxt = readFileSync(finals[0].p, 'utf8');
      batArt = path.relative(WORKSPACE_ROOT, finals[0].p).replaceAll('\\', '/');
      batSha = sha256File(finals[0].p);
      batRef = finals[0].f;
    }
  } catch { batTxt = null; }
  if (!batTxt) {
    const pkg = evidenceInfo('estado/PACKAGE_FINAL.out');
    if (pkg.exists) { batTxt = readFileSync(resolveEvidence('estado/PACKAGE_FINAL.out'), 'utf8'); batArt = pkg.path; batSha = pkg.sha256; }
  }
  if (batTxt) {
    const bat = batTxt.match(/BATER[IÍ]A:\s*(\d+\/\d+)\s*conformes/);
    add({
      id: 'battery', label: 'Baterías', value: bat ? bat[1] : 'declaradas',
      display: bat ? `${bat[1]} conformes` : 'sin dato',
      check: { code: 'ADVERSARIAL-VERIFIED', status: bat && bat[1].split('/')[0] === bat[1].split('/')[1] ? 'green' : 'gap', detail: 'última corrida completa registrada en evidencia; no se fuerza verde', artifact: batArt, sha256: batSha },
      source: { kind: 'file', ref: batRef },
    });
  }
  // Drill de restauración: el backup puede existir y el drill ser antiguo.
  // Se toma el HG_DRILL_*.json más nuevo (mtime = fecha registrada del drill,
  // declarada como tal) y >90 días dispara alerta; el sha del artefacto viaja.
  let drillRel = 'estado/HG_DRILL_232.json';
  try {
    const dir = path.join(WORKSPACE_ROOT, 'estado');
    const cands = readdirSync(dir).filter((f) => /^HG_DRILL_.*\.json$/.test(f))
      .map((f) => ({ f, t: statSync(path.join(dir, f)).mtimeMs }))
      .sort((a, b) => b.t - a.t);
    if (cands.length) drillRel = `estado/${cands[0].f}`;
  } catch { /* layout sin estado/: se conserva la referencia declarada */ }
  const drill = evidenceInfo(drillRel);
  if (drill.exists) {
    const d = JSON.parse(stripBom(readFileSync(resolveEvidence(drillRel), 'utf8')));
    const ok = d.drill?.conforme === true;
    const fresh = drillState(drill.mtime);
    add({
      id: 'restore', label: 'Drill de restauración', value: ok ? (fresh.vencido ? 'CONFORME · VENCIDO' : 'CONFORME') : 'NO',
      display: `${fresh.dias === null ? 'sin fecha' : `hace ${fresh.dias} día(s)`} · ${d.drill?.validate?.conformes || '?'} · hijo ${d.drill?.hijo?.veredicto || '?'} · subset ${Object.values(d.drill?.subset || {}).filter(Boolean).length}/3`,
      check: { code: 'HG_DRILL', status: !ok || fresh.vencido ? 'red' : fresh.nivel, detail: `${fresh.detalle} · backup extraído en Windows normal + MTIME + clave de gestor${fresh.vencido ? ' · VENCIDO: repetir el drill cuando se autorice (custodia diferida por orden expresa)' : ''}`, artifact: drill.path, sha256: drill.sha256 },
      source: { kind: 'file', ref: path.basename(drill.path) },
    });
  }
  }
  return { ok: true, scope, items, generated_at: new Date().toISOString() };
}

export function constitution() {
  const p = resolveEvidence('taller/AGENTS.md') || resolveEvidence('AGENTS.md');
  if (!p) return { ok: false };
  const txt = readFileSync(p, 'utf8');
  const m = txt.match(/<!-- BLOQUE_INVARIANTE_BEGIN[\s\S]*?<!-- BLOQUE_INVARIANTE_END -->/);
  return {
    ok: true,
    path: path.relative(WORKSPACE_ROOT, p).replaceAll('\\', '/'),
    sha256: sha256File(p),
    invariante_sha256: sha256(m ? m[0] : ''),
    text: m ? m[0] : txt.slice(0, 4000),
  };
}

// Huella del codigo de la UI en disco (ADR-HQ-BUILD-RELOAD): si cambia, la
// SPA recarga duro y importa los modulos nuevos sin Ctrl+F5 manual. Barata:
// stat de los archivos del shell y las vistas, sin leer contenido.
export function uiBuild() {
  try {
    const base = path.join(TALLER_ROOT, '10_Frontend', 'ui');
    const archivos = ['index.html', 'app.mjs', 'api.mjs', 'ui.mjs'];
    for (const f of readdirSync(path.join(base, 'views'))) if (f.endsWith('.mjs')) archivos.push(`views/${f}`);
    const h = createHash('sha256');
    for (const f of archivos.sort()) {
      try { const st = statSync(path.join(base, f)); h.update(`${f}|${st.size}|${Math.round(st.mtimeMs)}\n`); } catch { h.update(`${f}|ausente\n`); }
    }
    return h.digest('hex').slice(0, 16);
  } catch { return null; }
}

export function status(scope = 'parent') {
  const s = snapshot(scope);
  // JEV config gobernada (solo lectura, sin secretos): proveedor/modelo desde
  // ssot_meta (meta_set por la puerta) o defaults del codigo; la llave JAMAS
  // se sirve: solo se declara si el proceso la tiene en su entorno.
  let mj = {};
  try { mj = Object.fromEntries(all(scope, "SELECT key, value FROM ssot_meta WHERE key IN ('JEV_PROVEEDOR','JEV_MODELO','JEV_ENDPOINT')").map((r) => [r.key, r.value])); }
  catch { mj = {}; }
  return {
    ok: s.ok, scope, gsh: s.gsh, changesets: s.counts?.changesets, ui_build: uiBuild(),
    chain_seq: s.chain_head?.seq || null,
    checkpoints: s.counts?.checkpoints || null,
    jev: {
      proveedor: mj.JEV_PROVEEDOR || 'openrouter (default del codigo)',
      modelo: mj.JEV_MODELO || 'typesafe/jev-1.14 (default del codigo)',
      endpoint: mj.JEV_ENDPOINT || 'https://openrouter.ai/api/alpha/decisions (default)',
      configurado: Boolean(process.env.TGD_JEV_API_KEY || process.env.OPENROUTER_API_KEY),
      fuente_llave: process.env.TGD_JEV_API_KEY ? 'TGD_JEV_API_KEY'
        : (process.env.OPENROUTER_API_KEY ? 'OPENROUTER_API_KEY' : null),
      clave: 'solo entorno del proceso del gateway/motor; nunca servida a la UI',
    },
    at: new Date().toISOString(),
  };
}
