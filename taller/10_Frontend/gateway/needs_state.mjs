// TGD · gateway/needs_state.mjs — fuente única de estado de necesidades/propuestas.
// Abiertas = detectadas/priorizadas/estudiadas-viables SIN gobernar. Al gobernarse
// y verificarse, salen de abiertas y pasan al historial con nota "abordada", sha
// y changeset. Solo lectura: deriva de registros gobernados y del outbox.
import { readFileSync, readdirSync, existsSync, statSync } from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { WORKSPACE_ROOT, TALLER_ROOT, all, one, tableExists, dbAvailable } from './db.mjs';

const PROPOSALS = path.join(WORKSPACE_ROOT, 'estado', 'PROPUESTAS_FRONTEND');
const sha = (t) => createHash('sha256').update(t).digest('hex');
function readJson(p, fallback = null) {
  try { return JSON.parse(readFileSync(p, 'utf8').replace(/^\uFEFF/, '')); } catch { return fallback; }
}

function baseNeeds() {
  const out = [];
  for (const rel of ['needs.json', 'needs.observation.json']) {
    const j = readJson(path.join(TALLER_ROOT, '10_Frontend', rel), {});
    for (const n of (j.items || j.needs || [])) {
      out.push({ id: n.id, title: n.title || n.id, fuente: rel,
        problem: n.problem || '', source: n.source || '', cost: n.cost || '',
        verify: n.verify || '', status: n.status || '',
        prioridad: Number(n.priority_default || n.priority || 3) });
    }
  }
  return out.filter((n, i, arr) => arr.findIndex((x) => x.id === n.id) === i);
}

function proposals() {
  if (!existsSync(PROPOSALS)) return [];
  return readdirSync(PROPOSALS).filter((f) => /\.json$/i.test(f)).map((f) => {
    const p = path.join(PROPOSALS, f);
    const raw = readFileSync(p, 'utf8');
    const j = readJson(p, {});
    return { archivo: `estado/PROPUESTAS_FRONTEND/${f}`, sha256: sha(raw), ...j };
  });
}

function governed(scope = 'parent') {
  if (!dbAvailable(scope) || !tableExists(scope, 'elements')) return [];
  const elems = all(scope, "SELECT id, formato_dominio, regla, ref_decision, estado FROM elements WHERE formato_dominio='necesidad' OR id LIKE 'N-%'");
  const decisions = tableExists(scope, 'decisions')
    ? all(scope, 'SELECT id, estado, title, decision_txt FROM decisions') : [];
  const edges = tableExists(scope, 'dependencies')
    ? all(scope, "SELECT origen, destino, tipo_arista FROM dependencies WHERE tipo_arista IN ('autoriza','verifica')") : [];
  const tasks = tableExists(scope, 'tasks')
    ? all(scope, 'SELECT id, objetivo, estado, changeset_id, evidencia FROM tasks') : [];
  const changes = tableExists(scope, 'changesets')
    ? all(scope, 'SELECT id, state_hash_after FROM changesets') : [];
  const planSha = one(scope, "SELECT value FROM ssot_meta WHERE key='NEXT_SESSION_PLAN_SHA'")?.value || null;
  const evSha = (evidencia) => {
    // El sha del historial debe ser el de LA evidencia de ESA necesidad, no el
    // plan global: antes todas las filas mostraban bceb0efe… (sha del plan).
    const rel = String(evidencia || '').split('·')[0].trim();
    if (!rel) return null;
    try {
      const p = path.join(WORKSPACE_ROOT, rel);
      if (existsSync(p) && statSync(p).isFile()) return sha(readFileSync(p));
    } catch { /* sin archivo legible: se cae al hash del changeset */ }
    return null;
  };
  return elems.map((e) => {
    const dec = decisions.find((d) => d.id === e.ref_decision && d.estado === 'accepted');
    const edge = edges.find((x) => x.destino === e.id && x.origen === e.ref_decision);
    const needle = e.id.replace(/^N-/, '');
    const task = tasks.filter((t) => t.id && String(t.id).includes(needle) && t.changeset_id)
      .sort((a, b) => (b.changeset_id || 0) - (a.changeset_id || 0))[0];
    const csHash = changes.find((x) => x.id === task?.changeset_id)?.state_hash_after || null;
    const evidenceHash = evSha(task?.evidencia);
    return {
      id: e.id, title: (dec?.title || e.regla || e.id).slice(0, 140),
      decision: dec?.id || e.ref_decision || null,
      changeset: task?.changeset_id || Number(String(dec?.id || '').match(/\d+$/)?.[0]) || null,
      sha256: evidenceHash || csHash || planSha || null,
      verificado: Boolean(dec && (planSha || task?.changeset_id)),
      nota: dec && (planSha || task?.changeset_id) ? 'abordada' : 'gobernada sin verificación completa',
      edge: Boolean(edge),
      evidencia: task?.evidencia || '',
    };
  });
}

export function needsState(scope = 'parent') {
  const base = baseNeeds();
  const gov = governed(scope);
  const govIds = new Set(gov.map((g) => g.id));
  const props = proposals();
  const archived = props.filter((p) => /ARCHIVAD|NO_VIABLE|descartad|rechazad/i.test(`${p.estado || ''} ${p.veredicto || ''}`)
      || (p.estado === 'PROPUESTA' && !/^viable$/i.test(String(p.veredicto || ''))))
    .slice(0, 12)
    .map((p) => ({
      id: p.id || p.archivo.split('/').pop(), archivo: p.archivo, sha256: p.sha256,
      estado: p.estado || 'PROPUESTA', veredicto: p.veredicto || 'no declarado',
      creada: p.creada || '', titulo: p.titulo || p.objetivo || p.id || '',
      motivo: String(p.motivo || p.notas || '').slice(0, 300),
      razon: /^viable$/i.test(String(p.veredicto || ''))
        ? String(p.motivo || p.veredicto || 'archivada').slice(0, 300)
        : `sin veredicto de viabilidad gobernado (${String(p.veredicto || 'no declarado').slice(0, 90)}); no accionable`,
      observacion: 'Archivada: no cuenta como trabajo pendiente. Para reactivarla hace falta estudio de viabilidad y la puerta.',
    }));
  const abiertas = base.filter((n) => !govIds.has(n.id)).map((n) => {
    const prop = props.find((p) => p.id === n.id || String(p.needs || '').includes(n.id));
    const verdict = prop?.veredicto || (n.prioridad <= 2 ? 'priorizada · pendiente de estudio' : 'detectada · pendiente de estudio');
    const bloqueada = /no viable|rechazad|archivad/i.test(String(verdict));
    const estudio = !bloqueada && !/^viable$/i.test(String(verdict));
    // Enviar a la próxima sesión crea una PROPUESTA (no una instalación), así
    // que la falta de veredicto de viabilidad no debe deshabilitar la selección:
    // se elige, se marca como "a estudiar" y la puerta decide. Solo un
    // veredicto negativo/archivado bloquea.
    return { ...n, veredicto: verdict, estudio_pendiente: estudio,
      accionable: !bloqueada,
      propuesta: prop?.archivo || null, sha256: prop?.sha256 || null,
      nota: prop ? 'viabilidad declarada en la propuesta'
        : estudio ? 'sin veredicto de viabilidad: se envía como propuesta a estudiar (no se instala)'
          : 'veredicto no viable/archivado: bloqueada' };
  });
  const historial = gov.map((g) => ({ ...g,
    etiqueta: `abordada${g.changeset ? ` · #${g.changeset}` : ''}${g.sha256 ? ` · sha ${String(g.sha256).slice(0, 12)}…` : ''}` }));
  const detectadas = base.length;
  const priorizadas = base.filter((n) => n.prioridad <= 2).length;
  const estudiadasViables = abiertas.filter((n) => /viable/i.test(n.veredicto) && n.accionable).length;
  const gobernadasVerificadas = historial.filter((h) => h.verificado).length;
  const censo = {
    detectadas, priorizadas, estudiadas_viables: estudiadasViables,
    gobernadas_verificadas: gobernadasVerificadas,
    formula: 'abiertas = detectadas + priorizadas + estudiadas-viables − gobernadas-verificadas',
    abiertas: abiertas.length, historial: historial.length, archivadas: archived.length,
    resta: `${detectadas + priorizadas + estudiadasViables} − ${gobernadasVerificadas} = ${abiertas.length}`,
  };
  return {
    ok: true, schema: 'TGD_NEEDS_STATE_V1', scope, at: new Date().toISOString(),
    abiertas, historial, archivadas: archived, censo,
    nota: 'Fuente única: elements/decisions/dependencies/tasks/ssot_meta + outbox. La UI no inventa estados.',
  };
}
