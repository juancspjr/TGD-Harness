// TGD · gateway/registry.mjs — censo instalado-vs-usado y propuestas aditivas.
// Nada entra como dependencia ciega: sin contrato + negativa + ADR no hay propuesta.
import { existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { WORKSPACE_ROOT, dbAvailable, tableExists, all, one } from './db.mjs';
import { detectHarness } from './harness.mjs';
import { parseInvocations, invocationFor } from './invocations.mjs';

const PROPOSALS = path.join(WORKSPACE_ROOT, 'estado', 'PROPUESTAS_FRONTEND');
const CLASSES = new Set(['skill', 'plugin', 'mcp', 'cli', 'herramienta', 'proyecto_git']);

function sha(t) { return createHash('sha256').update(t).digest('hex'); }
function shaFile(p) { try { return sha(readFileSync(p)); } catch { return null; } }
function slug(s) { return String(s || '').toLowerCase().replace(/[^a-z0-9._-]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 80); }

function evidencia(nivel, fuente, detalle, que_lo_probaria, sha256 = null) {
  return { nivel, fuente, detalle, que_lo_probaria, sha256 };
}

export function auditUsage(rows = []) {
  // Negativa: "usado" sin fuente de evidencia es ROJO, no un verde.
  return rows.filter((r) => r.usado === true && (!r.evidencia_uso || !r.evidencia_uso.fuente))
    .map((r) => ({ code: 'USO_SIN_EVIDENCIA', id: r.id, detalle: 'usado=true sin fuente de evidencia' }));
}

function governed(scope) {
  if (!dbAvailable(scope) || !tableExists(scope, 'capabilities')) return [];
  const caps = all(scope, 'SELECT id, nombre, estado, funcional, adr_autoriza, evidencia, gsh_prueba, ventana FROM capabilities ORDER BY id');
  const modules = tableExists(scope, 'capability_modules')
    ? all(scope, 'SELECT capability_id, ruta_archivo FROM capability_modules') : [];
  const checks = tableExists(scope, 'capability_checks')
    ? all(scope, 'SELECT capability_id, check_code FROM capability_checks') : [];
  const use = tableExists(scope, 'system_pattern_usage')
    ? all(scope, "SELECT patron_id, COUNT(*) n, MAX(ultimo_uso) last FROM system_pattern_usage GROUP BY patron_id") : [];
  const useBy = new Map(use.map((u) => [u.patron_id, u]));
  return caps.map((c) => {
    const mods = modules.filter((m) => m.capability_id === c.id).map((m) => {
      const p = path.resolve(WORKSPACE_ROOT, 'taller', m.ruta_archivo);
      const p2 = path.resolve(WORKSPACE_ROOT, m.ruta_archivo);
      const real = existsSync(p) ? p : (existsSync(p2) ? p2 : null);
      return { path: m.ruta_archivo, exists: !!real, sha256: real ? shaFile(real) : null };
    });
    const chks = checks.filter((x) => x.capability_id === c.id).map((x) => x.check_code);
    const u = useBy.get(c.id) || null;
    return {
      id: c.id, nombre: c.nombre, clase: 'capacidad gobernada',
      estado: c.estado, funcional: c.funcional, autoriza: c.adr_autoriza,
      instalado: mods.length ? mods.every((m) => m.exists) : null,
      instrumentado: true,
      usado: chks.length > 0 || Boolean(u),
      uso: chks.length ? `${chks.length} checks enlazados` : (u ? `${u.n} usos de patrón` : 'sin evidencia de uso'),
      evidencia_uso: chks.length
        ? evidencia('telemetria_gobernada', 'capability_checks', `${chks.length} check(s): ${chks.join(', ')}`, 'un check ejecutado o una fila de system_pattern_usage')
        : (u ? evidencia('telemetria_gobernada', 'system_pattern_usage', `${u.n} uso(s) · último ${u.last || 'sin fecha'}`, 'un check ejecutado o una fila de system_pattern_usage')
          : evidencia('sin_instrumentar', null, 'sin checks ni usos de patrón', 'enlazar un check o registrar un uso de patrón')),
      contrato: mods.length ? `${mods.length} módulo(s) con hash` : null,
      negativa: chks.length ? chks.join(', ') : null,
      modulos: mods, checks: chks, ventana: c.ventana,
      evidencia_sha: c.evidencia, gsh_prueba: c.gsh_prueba,
      gate: 'capability_upsert / capability_declare (por la puerta)',
    };
  });
}

function environment(scope) {
  const h = detectHarness();
  const names = [...h.skills.map((s) => s.id), ...h.mcp.map((m) => m.name)];
  parseInvocations(names); // calienta el parser una sola vez por mtime del log
  const rows = [];
  for (const s of h.skills) {
    const hit = invocationFor(s.id, names);
    rows.push({
      id: `skill:${s.id}`, nombre: s.title, clase: 'skill',
      fuente: s.path, instalado: true, instrumentado: false,
      usado: Boolean(hit), uso: hit ? 'invocación parseada' : 'no instrumentado',
      evidencia_uso: hit
        ? evidencia('invocacion_parseada', hit.file, `${hit.at} · sha ${hit.sha256.slice(0, 12)}`, 'línea JSON de invocación con timestamp y sha de la línea', hit.sha256)
        : evidencia('sin_instrumentar', null,
          'el skill existe en disco; el parser no encontró invocación estructurada',
          'una línea JSON con skill, timestamp y sha del tramo',
          s.sha256),
      contrato: `SKILL.md sha256 ${s.sha256.slice(0, 12)}…`, negativa: null,
      autoriza: null, gate: 'propuesta → preflight → amend', raw: s,
    });
  }
  for (const m of h.mcp) {
    const hit = invocationFor(m.name, names);
    rows.push({
      id: `mcp:${m.name}`, nombre: m.name, clase: 'mcp',
      fuente: m.command || m.config, instalado: m.enabled, instrumentado: false,
      usado: Boolean(hit), uso: hit ? 'invocación parseada' : 'no instrumentado',
      evidencia_uso: hit
        ? evidencia('invocacion_parseada', hit.file, `${hit.at} · sha ${hit.sha256.slice(0, 12)}`, 'línea JSON de llamada MCP con timestamp y sha', hit.sha256)
        : evidencia('sin_instrumentar', null,
          'el servidor está configurado; el parser no encontró invocación estructurada',
          'un evento JSON de llamada MCP con nombre, timestamp y sha del tramo'),
      contrato: null, negativa: null, autoriza: null,
      gate: 'propuesta → preflight → amend', raw: m,
    });
  }
  for (const a of h.adapters) {
    const ok = a.probe?.ok === true;
    rows.push({
      id: `cli:${a.id}`, nombre: a.label, clase: 'cli',
      fuente: a.command, instalado: a.installed, instrumentado: true,
      usado: ok, uso: ok ? 'probe real en esta sesión' : 'probe falló',
      evidencia_uso: evidencia(ok ? 'probado_ahora' : 'sin_evidencia', a.command || 'cli',
        ok ? `probe ejecutado · exit ${a.probe?.code ?? 0}` : `probe falló · exit ${a.probe?.code ?? '?'}`,
        'ejecutar el binario y capturar su salida/exit en esta sesión'),
      contrato: a.contract, negativa: a.negative, autoriza: a.authorize,
      gate: 'adaptador cli-anything (sin MCP)', raw: a,
    });
  }
  return rows;
}

export function registry(scope = 'parent') {
  const gov = governed(scope);
  const env = environment(scope);
  const allRows = [...gov, ...env];
  const sin = allRows.filter((r) => !r.contrato || !r.negativa);
  const negativas = auditUsage(allRows);
  return {
    ok: negativas.length === 0, scope, generated_at: new Date().toISOString(),
    resumen: {
      gobernadas: gov.length,
      gobernadas_instaladas: gov.filter((r) => r.instalado === true).length,
      gobernadas_usadas: gov.filter((r) => r.usado === true).length,
      entorno: env.length,
      entorno_instalado: env.filter((r) => r.instalado === true).length,
      instrumentados: allRows.filter((r) => r.instrumentado === true).length,
      no_instrumentados: allRows.filter((r) => r.instrumentado === false).length,
      probados_ahora: allRows.filter((r) => r.evidencia_uso?.nivel === 'probado_ahora').length,
      sin_evidencia_uso: negativas.length,
      sin_contrato: sin.length,
    },
    negativas,
    definiciones: {
      gobernadas: 'capacidades declaradas en la BD con módulo y contrato AST',
      usadas: 'capacidad con check enlazado o uso de patrón en system_pattern_usage',
      instaladas: 'archivo SKILL.md o configuración MCP presente en disco',
      probados_ahora: 'binario CLI con probe real (comando + exit) ejecutado en esta sesión',
      telemetria_gobernada: 'solo cuenta cuando hay check o patrón enlazado; explica por qué un número es verdad',
      no_instrumentado: 'sin línea de invocación estructurada (timestamp+sha); instalado NO es usado',
    },
    invocaciones: parseInvocations([...detectHarness().skills.map((s) => s.id), ...detectHarness().mcp.map((m) => m.name)])
      .map((x) => ({ nombre: x.name, at: x.at, sha256: x.sha256, actor: x.actor, fuente: x.file })),
    items: allRows,
    gate: 'toda alta es una PROPUESTA; no se instala ni se escribe en la BD desde la UI',
  };
}

export function validateProposal(p = {}) {
  const errors = [];
  const id = slug(p.id || p.nombre);
  if (!id) errors.push({ code: 'SUPPLY_CHAIN_SIN_ID', detail: 'id/nombre obligatorio' });
  if (!CLASSES.has(String(p.clase || ''))) errors.push({ code: 'SUPPLY_CHAIN_CLASE_INVALIDA', detail: `clase debe ser ${[...CLASSES].join('|')}` });
  if (!String(p.fuente || '').trim()) errors.push({ code: 'SUPPLY_CHAIN_SIN_FUENTE', detail: 'fuente obligatoria (ruta, URL o paquete)' });
  const contrato = String(p.contrato || '').trim();
  if (!contrato) {
    errors.push({ code: 'SUPPLY_CHAIN_SIN_CONTRATO', detail: 'sin contrato no hay absorción; la dependencia sería ciega' });
  } else {
    const pinned = /(\d+\.\d+\.\d+)/.test(contrato) || /[0-9a-f]{64}/i.test(contrato) || /sha256/i.test(contrato);
    if (!pinned) errors.push({ code: 'SUPPLY_CHAIN_SIN_PIN', detail: 'el contrato debe fijar versión (x.y.z) o sha256; "latest" no es contrato' });
  }
  if (!String(p.negativa || '').trim()) errors.push({ code: 'SUPPLY_CHAIN_SIN_NEGATIVA', detail: 'falta la negativa que debe disparar el check' });
  const adr = String(p.autoriza || '').trim();
  if (!adr) {
    errors.push({ code: 'SUPPLY_CHAIN_SIN_ADR', detail: 'falta la decisión accepted que autoriza la absorción' });
  } else if (dbAvailable(scopeGlobal) && tableExists(scopeGlobal, 'decisions')) {
    const d = one(scopeGlobal, 'SELECT id, estado FROM decisions WHERE id=?', [adr]);
    if (!d || d.estado !== 'accepted') errors.push({ code: 'SUPPLY_CHAIN_ADR_NO_ACEPTADA', detail: `${adr} no existe o no está accepted` });
  }
  return { ok: errors.length === 0, errors, id };
}

// El scope global se fija por la petición; evita acoplar la validación a un caller.
let scopeGlobal = 'parent';
export function setProposalScope(scope) { scopeGlobal = scope === 'child' ? 'child' : 'parent'; }

export function buildProposal(p = {}, scope = 'parent') {
  setProposalScope(scope);
  const v = validateProposal(p);
  if (!v.ok) return { ok: false, estado: 'RECHAZADA', codigo: v.errors[0].code, errors: v.errors };
  const body = {
    schema: 'TGD_FRONTEND_PROPOSAL_V1',
    estado: 'PROPUESTA',
    no_es_instalacion: true,
    escrito_en: 'estado/PROPUESTAS_FRONTEND/ (fuera del SSoT gobernado)',
    gate: 'tgd_preflight.py <spec> → tgd_amend.py <spec> --expect-hash <GSH>',
    creada: new Date().toISOString(),
    id: v.id,
    clase: p.clase,
    nombre: p.nombre || p.id,
    fuente: p.fuente,
    contrato: p.contrato,
    negativa: p.negativa,
    autoriza: p.autoriza,
    notas: p.notas || '',
    spec_draft: {
      spec_version: '1.0',
      expect_hash: '<GSH vigente>',
      motivo: `FRONTEND · propuesta aditiva de ${p.clase}: ${p.nombre || p.id} (no aplicada)`,
      operations: [
        {
          op: 'element_insert',
          elements: [{
            id: `FRONTEND-TOOL-${v.id.toUpperCase().replace(/[^A-Z0-9]+/g, '-')}`,
            formato_dominio: String(p.clase),
            regla: `Toda absorción de ${p.nombre || p.id} exige contrato (${p.contrato}) y negativa (${p.negativa}); sin ambas no entra.`,
            ref_decision: p.autoriza,
            estado: 'active',
          }],
        },
        {
          op: 'task_upsert',
          tareas: [{
            id: `TAREA-FRONTEND-${v.id.toUpperCase().replace(/[^A-Z0-9]+/g, '-')}`,
            fase: 'F22-Q-V52',
            objetivo: `Evaluar por la puerta la absorción de ${p.nombre || p.id} con contrato y negativa`,
            estado: 'pendiente',
            prioridad: 2,
            criterio_completitud: `contract_scan incluye el artefacto; ${p.negativa} dispara sobre una copia sin contrato; censo instalado-vs-usado medido`,
            evidencia: 'estado/PROPUESTAS_FRONTEND/',
          }],
        },
      ],
      impacto: { nodos: [], no_visibles: [], nodos_transitivos: [] },
    },
  };
  mkdirSync(PROPOSALS, { recursive: true });
  const name = `${new Date().toISOString().replace(/[:.]/g, '-')}-${v.id}.json`;
  const file = path.join(PROPOSALS, name);
  writeFileSync(file, JSON.stringify(body, null, 2), 'utf8');
  return {
    ok: true, estado: 'PROPUESTA', recibida: true,
    archivo: path.relative(WORKSPACE_ROOT, file).replaceAll('\\', '/'),
    sha256: shaFile(file), bytes: statSync(file).size,
    gate: body.gate,
    advertencia: 'No se instaló nada y no se escribió en la BD gobernada. La propuesta debe entrar por preflight → amend.',
  };
}

const SIN_DATO = 'sin dato declarado';
function consumoMap() {
  const p = path.join(WORKSPACE_ROOT, 'estado', 'PROPUESTAS_CONSUMO.json');
  try {
    const j = JSON.parse(readFileSync(p, 'utf8').replace(/^\uFEFF/, ''));
    return new Map((j.consumidas || j.citadas || []).map((x) =>
      [String(x.archivo || '').split('/').pop(), String(x.cita || x.estado || 'citada')]));
  } catch { return new Map(); }
}

export function proposalsList() {
  if (!existsSync(PROPOSALS)) return { ok: true, items: [] };
  const citas = consumoMap();
  const items = readdirSync(PROPOSALS).filter((f) => f.endsWith('.json')).map((f) => {
    const p = path.join(PROPOSALS, f);
    const st = statSync(p);
    let j = {};
    try { j = JSON.parse(readFileSync(p, 'utf8').replace(/^\uFEFF/, '')); } catch { j = {}; }
    const nodos = Array.isArray(j.impacto?.nodos) ? j.impacto.nodos : null;
    return {
      archivo: path.relative(WORKSPACE_ROOT, p).replaceAll('\\', '/'),
      sha256: shaFile(p), bytes: st.size, mtime: st.mtime.toISOString(),
      seccion: j.seccion || SIN_DATO,
      beneficio: j.beneficio || SIN_DATO,
      elementos_afectados: j.elementos_afectados || (nodos ? nodos.join(' · ') : SIN_DATO),
      complejidad: j.complejidad || j.nivel || SIN_DATO,
      premisas: j.premisas || SIN_DATO,
      condicion: j.condicion || SIN_DATO,
      fecha_declarada: j.creada || SIN_DATO,
      etapa: j.estado || SIN_DATO,
      cita_gobernada: citas.get(f) || 'sin cita gobernada',
      derivacion: 'solo campos declarados en el JSON; ausencia = sin dato declarado',
    };
  }).sort((a, b) => b.mtime.localeCompare(a.mtime));
  return { ok: true, items };
}
