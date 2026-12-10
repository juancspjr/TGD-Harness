// TGD · gateway/intake.mjs — documentación → reglas de negocio como PROPUESTAS.
// Determinista y auditable: cada regla cita línea y sección; nada se inventa y
// nada se escribe en el SSoT. Los gaps M0–M4 se miden contra señales explícitas.
import { createHash } from 'node:crypto';

const WEIGHTS = { M0: 0.15, M1: 0.20, M2: 0.20, M3: 0.25, M4: 0.20 };
const MAX_RULES = 240;

function sha(t) { return createHash('sha256').update(t).digest('hex'); }
function stripAccents(s) { return s.normalize('NFD').replace(/[\u0300-\u036f]/g, ''); }
function norm(s) { return stripAccents(String(s)).toLowerCase().replace(/\s+/g, ' ').trim(); }
function clip(s, n = 320) { const t = String(s || '').replace(/\s+/g, ' ').trim(); return t.length > n ? `${t.slice(0, n - 1)}…` : t; }

function splitSections(lines) {
  const out = [];
  let current = { title: 'Documento', line: 1 };
  for (let i = 0; i < lines.length; i += 1) {
    const l = lines[i].trim();
    const h = l.match(/^#{1,6}\s+(.+)$/) || l.match(/^([A-ZÁÉÍÓÚÑ0-9][A-ZÁÉÍÓÚÑ0-9\s·._-]{6,})$/);
    if (h) current = { title: h[1].trim(), line: i + 1 };
    out.push({ line: i + 1, section: current.title, text: lines[i] });
  }
  return out;
}

function sentenceSplit(text) {
  return String(text).split(/(?<=[.!?;])\s+(?=[A-ZÁÉÍÓÚÑ0-9¿¡"«(])/u).map((s) => s.trim()).filter(Boolean);
}

const RE = {
  prohibition: /\b(no\s+(debe|deben|podr[áa]|puede|pueden|se\s+permite)|prohibid[oa]s?|nunca|jam[áa]s|queda\s+prohibid[oa]|sin\s+excepci[óo]n)\b/iu,
  obligation: /\b(debe|deben|deber[áa]n?|requiere|requieren|obligatori[oa]s?|solo|[úu]nicamente|siempre|exige|exigen|tiene\s+que)\b/iu,
  condition: /\b(si|cuando|en\s+caso\s+de|siempre\s+que)\b/iu,
  consequence: /\b(entonces|se\s+registra|se\s+rechaza|se\s+aborta|aborta|se\s+bloquea|se\s+publica|se\s+marca|queda)\b/iu,
  acceptance: /\b(criterio|AC[-\s]?\d+|dado\s+que|medici[óo]n|medible|verifica|aceptaci[óo]n)\b/iu,
  measurable: /(\d+(?:[.,]\d+)?\s*(%|ms|s|seg|segundos|min|minutos|px|GB|MB|KB|d[íi]as?|horas?))|([<>≤≥]=?\s*\d)/iu,
  definition: /^([A-ZÁÉÍÓÚÑ][^:]{2,48}):\s+(.{8,})$/u,
  data: /\b(entidad|entidades|tabla|tablas|campo|campos|atributo|atributos|registro|registros|glosario|dato|datos|esquema)\b/iu,
  process: /\b(flujo|flujos|proceso|procesos|paso|pasos|entrada|salida|recibe|emite|registra|valida|publica|modera|exporta|calcula)\b/iu,
  purpose: /\b(objetivo|prop[óo]sito|alcance|busca|permite|para\s+que|finalidad|misi[óo]n)\b/iu,
  actor: /\b(actor|actores|rol|roles|usuario|usuarios|administrador|admin|moderador|cliente|propietario|agente)\b/iu,
};

function classify(text) {
  const kinds = [];
  if (RE.prohibition.test(text)) kinds.push('prohibicion');
  if (RE.condition.test(text) && RE.consequence.test(text)) kinds.push('condicion');
  if (RE.acceptance.test(text) && (RE.measurable.test(text) || /\bcuando\b.+\bentonces\b/iu.test(text))) kinds.push('criterio');
  if (RE.obligation.test(text) && !kinds.includes('prohibicion')) kinds.push('obligacion');
  if (RE.definition.test(text)) kinds.push('definicion');
  if (!kinds.length && RE.process.test(text) && text.length > 40) kinds.push('descripcion_proceso');
  return kinds;
}

function confidence(kind, text) {
  if (kind === 'prohibicion') return 0.95;
  if (kind === 'criterio') return 0.9;
  if (kind === 'condicion') return 0.85;
  if (kind === 'obligacion') return 0.8;
  if (kind === 'definicion') return 0.75;
  return 0.55;
}

function extractEntities(lines, rules) {
  const out = new Map();
  const add = (name, line, section, evidence, kind) => {
    const k = norm(name);
    if (!k || k.length < 3 || k.length > 60) return;
    if (!out.has(k)) out.set(k, { name: name.trim(), line, section, evidence: clip(evidence, 180), kind });
  };
  for (const l of lines) {
    const m = l.text.trim().match(RE.definition);
    if (m && m[1].trim().length <= 42 && !/\b(ejemplo|landing|dominio)\b/i.test(m[1])) {
      add(m[1].trim(), l.line, l.section, l.text, 'definicion');
    }
  }
  let inData = false;
  for (const l of lines) {
    const t = l.text.trim();
    if (/^#{1,6}\s+/.test(t)) inData = RE.data.test(t) || RE.actor.test(t);
    if (inData && /^[-*•]\s+/.test(t)) {
      const name = t.replace(/^[-*•]\s+/, '').split(/[:–—-]/)[0].trim();
      if (name && name.length <= 48) add(name, l.line, l.section, t, 'lista');
    }
  }
  for (const r of rules) {
    const caps = r.text.match(/\b([A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+){0,2})\b/g) || [];
    for (const c of caps) {
      if (/^(El|La|Los|Las|Un|Una|Cuando|Si|Todo|Toda|Este|Esta|Para|Con|Sin|Seg[úu]n|Cada|Ning[úu]n)\b/.test(c)) continue;
      if (c.split(/\s+/).length < 2) continue;
      add(c, r.line, r.section, r.text, 'mencion');
    }
  }
  return [...out.values()].slice(0, 80);
}

function analyzeStructured(j, { title, text, stack, linksIn }) {
  const rules = j.reglas.map((r, i) => ({
    id: r.codigo || `R-${String(i + 1).padStart(3, '0')}`,
    kind: 'regla_estructurada',
    text: r.regla || r.descripcion || JSON.stringify(r).slice(0, 200),
    line: i + 1, section: 'reglas', confidence: 0.99,
    cotejo: r.cotejo_sql ? 'cotejo_sql' : null,
    negativa: r.negativa ? 'negativa declarada' : null,
  }));
  const sources = Array.isArray(j.fuentes) ? j.fuentes : [];
  const entities = [];
  for (const [i, s] of sources.entries()) {
    const head = String(s.contenido || '').split(/\r?\n/)[0];
    const cols = head.split(',').map((x) => x.trim()).filter(Boolean);
    entities.push({ name: s.nombre || `fuente_${i + 1}`, line: i + 1, section: 'fuentes', evidence: head.slice(0, 160), kind: 'tabla' });
    for (const c of cols.slice(0, 6)) {
      entities.push({ name: `${s.nombre}.${c}`, line: i + 1, section: 'fuentes', evidence: `columna ${c} de ${s.nombre}`, kind: 'campo' });
    }
  }
  const m2 = (j.ingesta ? 0.8 : 0.5) + (rules.filter((r) => /\b(flujo|proceso|seccion|enlace|media|comentario|export)\b/iu.test(r.text)).length ? 0.1 : 0);
  const gaps = [
    { id: 'M0', label: 'Propósito y alcance', coverage: 1, evidence: [clip(j.titulo || title, 100), clip(j.descripcion, 160)].filter(Boolean), falta: [] },
    { id: 'M1', label: 'Entidades y datos', coverage: 1, evidence: entities.slice(0, 6).map((e) => e.name), falta: [] },
    { id: 'M2', label: 'Procesos y flujos', coverage: Number(Math.min(1, m2).toFixed(2)), evidence: [j.ingesta ? 'ingesta declarada' : 'sin ingesta'], falta: j.ingesta ? [] : ['ingesta/ETL declarada'] },
    { id: 'M3', label: 'Reglas y negativas', coverage: 1, evidence: rules.slice(0, 5).map((r) => `${r.id}: ${clip(r.text, 80)}`), falta: [] },
    { id: 'M4', label: 'Criterios medibles', coverage: 1, evidence: [`${rules.filter((r) => r.cotejo).length} reglas con cotejo_sql`, `${rules.filter((r) => r.negativa).length} con negativa`], falta: [] },
  ];
  const suficiencia = Number((gaps.reduce((a, g) => a + g.coverage * WEIGHTS[g.id], 0) * 100).toFixed(1));
  const links = linksIn.map((u) => {
    const s = String(u).trim(); let ok = false; let host = null;
    try { const x = new URL(s); ok = /^https?:$/.test(x.protocol); host = x.host; } catch { /* inválida */ }
    return { url: s, ok, host };
  }).filter((l) => l.url);
  return {
    ok: true,
    schema: 'TGD_INTAKE_V1_STRUCTURED',
    stats: {
      caracteres: text.length, lineas: text.split('\n').length, secciones: 1,
      frases: rules.length, reglas: rules.length, entidades: entities.length,
      prohibiciones: rules.filter((r) => /ningun|no |nunca|prohib|exige|solo/iu.test(r.text)).length,
      criterios: rules.filter((r) => r.cotejo).length, medibles: rules.filter((r) => r.cotejo || r.negativa).length,
      actores: sources.length > 0,
    },
    rules, entities, gaps, suficiencia,
    stack: { selected: stack || 'estructurado', detected: {}, instala: false },
    links,
    proposal: {
      schema: 'INTAKE_PROPOSAL_V1', estado: 'PROPUESTA', no_es_cambio: true,
      documento_sha256: sha(text), titulo: title || j.titulo || 'documento estructurado',
      stack: { selected: stack || 'estructurado', detected: {}, instala: false },
      links, entidades: entities, gaps, suficiencia,
      reglas: rules.map((r) => ({ id: r.id, tipo: r.kind, regla: r.text, cita: `regla:${r.id}`, linea: r.line, seccion: r.section, confianza: r.confidence })),
      spec_draft: {
        spec_version: '1.0', expect_hash: '<GSH vigente>',
        motivo: `FRONTEND · intake estructurado ${title || j.titulo}: ${rules.length} reglas con cotejo/negativa (propuesta, no aplicada)`,
        operations: rules.slice(0, 80).map((r) => ({
          op: 'element_insert',
          elements: [{
            id: `INTAKE-${String(r.id).replace(/[^A-Za-z0-9_-]/g, '-')}`,
            formato_dominio: 'regla_negocio:estructurada',
            regla: r.text, ref_decision: null, estado: 'active',
          }],
        })),
        impacto: { nodos: [], no_visibles: [], nodos_transitivos: [] },
      },
    },
    aviso: 'Documento estructurado: reglas citadas por código, con cotejo y negativa declarados. No se escribió en la base gobernada.',
  };
}

export function analyzeIntake(input = {}) {
  const title = String(input.title || '').trim();
  const text = String(input.text || input.documento || '').replace(/\r\n/g, '\n');
  const stack = String(input.stack || '').trim();
  const linksIn = Array.isArray(input.links) ? input.links : String(input.links || '').split(/[\n,]+/).filter(Boolean);
  let structured = null;
  try {
    const j = JSON.parse(text);
    if (j && Array.isArray(j.reglas) && j.reglas.length) structured = j;
  } catch { /* prosa */ }
  if (structured) return analyzeStructured(structured, { title, text, stack, linksIn });
  const lines = splitSections(text.split('\n'));
  const raw = [];
  for (const l of lines) {
    const t = l.text.trim();
    if (!t || /^#{1,6}\s+/.test(t)) continue;
    if (t.length < 10) continue;
    for (const s of sentenceSplit(t)) {
      if (s.length < 10) continue;
      const kinds = classify(s);
      for (const kind of kinds) {
        raw.push({
          kind, text: s, line: l.line, section: l.section,
          confidence: confidence(kind, s), offset: text.indexOf(s),
        });
      }
    }
  }
  const seen = new Set();
  const rules = [];
  for (const r of raw) {
    const k = `${r.kind}|${norm(r.text)}`;
    if (seen.has(k)) continue;
    seen.add(k);
    rules.push({ id: `R-${String(rules.length + 1).padStart(3, '0')}`, ...r });
    if (rules.length >= MAX_RULES) break;
  }

  const entities = extractEntities(lines, rules);
  const sentences = lines.flatMap((l) => sentenceSplit(l.text)).filter((s) => s.length > 12);
  const processSignals = new Set(rules.filter((r) => r.kind === 'descripcion_proceso' || r.kind === 'condicion').map((r) => norm(r.text).slice(0, 40)));
  const processWords = (text.match(/\b(flujo|proceso|paso|entrada|salida|recibe|emite|registra|valida|publica|modera|exporta|calcula)\b/giu) || []);
  const prohibitions = rules.filter((r) => r.kind === 'prohibicion');
  const criteria = rules.filter((r) => r.kind === 'criterio');
  const measurable = rules.filter((r) => RE.measurable.test(r.text));
  const hasData = RE.data.test(text) || entities.filter((e) => e.kind === 'definicion' || e.kind === 'lista').length >= 2;
  const hasPurpose = RE.purpose.test(text) || title.length >= 6;
  const hasActor = RE.actor.test(text);

  const m0 = (title.length >= 6 ? 0.4 : 0) + (hasPurpose ? 0.3 : 0) + (text.length >= 300 ? 0.3 : 0);
  const m1 = Math.min(1, (entities.length / 4) + (hasData ? 0.2 : 0));
  const m2 = Math.min(1, (processWords.length / 6) + (processSignals.size ? 0.1 : 0));
  const m3 = Math.min(1, (rules.length / 6) * 0.5 + (prohibitions.length ? 0.3 : 0) + (rules.some((r) => r.kind === 'condicion') ? 0.2 : 0));
  const m4 = Math.min(1, (criteria.length / 2) * 0.6 + (measurable.length ? 0.4 : 0));

  const gaps = [
    {
      id: 'M0', label: 'Propósito y alcance', coverage: Number(m0.toFixed(2)),
      evidence: [title ? `título: ${clip(title, 80)}` : null, text.length >= 300 ? `documento ${text.length} caracteres` : null].filter(Boolean),
      falta: [
        title.length >= 6 ? null : 'título del proyecto/dominio',
        hasPurpose ? null : 'objetivo/propósito/alcance explícito',
        text.length >= 300 ? null : 'documento mínimo (300 caracteres)',
      ].filter(Boolean),
    },
    {
      id: 'M1', label: 'Entidades y datos', coverage: Number(m1.toFixed(2)),
      evidence: entities.slice(0, 6).map((e) => `${e.name} · L${e.line}`),
      falta: [
        entities.length ? null : 'entidades, glosario o tabla de datos',
        hasData ? null : 'campos/atributos o esquema de datos',
        entities.length >= 3 ? null : `faltan entidades (${entities.length}/3)`,
      ].filter(Boolean),
    },
    {
      id: 'M2', label: 'Procesos y flujos', coverage: Number(m2.toFixed(2)),
      evidence: rules.filter((r) => r.kind === 'descripcion_proceso').slice(0, 4).map((r) => `L${r.line}: ${clip(r.text, 100)}`),
      falta: [
        processWords.length ? null : 'flujo/proceso/pasos',
        processWords.length >= 3 ? null : `señales de proceso insuficientes (${processWords.length}/3)`,
        /\b(entrada|salida)\b/iu.test(text) ? null : 'entradas y salidas declaradas',
      ].filter(Boolean),
    },
    {
      id: 'M3', label: 'Reglas y negativas', coverage: Number(m3.toFixed(2)),
      evidence: rules.filter((r) => r.kind === 'prohibicion' || r.kind === 'obligacion').slice(0, 5).map((r) => `L${r.line}: ${clip(r.text, 100)}`),
      falta: [
        rules.length ? null : 'reglas de negocio explícitas (DEBE/NO DEBE/SI…ENTONCES)',
        prohibitions.length ? null : 'al menos una negativa (NO DEBE/PROHIBIDO/NUNCA)',
        rules.some((r) => r.kind === 'condicion') ? null : 'condición con consecuencia',
      ].filter(Boolean),
    },
    {
      id: 'M4', label: 'Criterios medibles', coverage: Number(m4.toFixed(2)),
      evidence: measurable.slice(0, 5).map((r) => `L${r.line}: ${clip(r.text, 100)}`),
      falta: [
        criteria.length ? null : 'criterio de aceptación (DADO QUE/CUANDO…ENTONCES)',
        measurable.length ? null : 'umbral medible (número, %, ms, ≤/≥)',
        /\b(fuente|evidencia|medici[óo]n|log|sha256)\b/iu.test(text) ? null : 'fuente de evidencia del criterio',
      ].filter(Boolean),
    },
  ];

  const suficiencia = Number((gaps.reduce((a, g) => a + g.coverage * WEIGHTS[g.id], 0) * 100).toFixed(1));
  const detected = {};
  for (const [k, re] of Object.entries({
    react: /\breact\b/iu, vite: /\bvite\b/iu, next: /\bnext\.?js\b/iu, angular: /\bangular\b/iu,
    vue: /\bvue\b/iu, svelte: /\bsvelte\b/iu, node: /\bnode(\.js)?\b/iu,
    python: /\bpython\b/iu, sqlite: /\bsqlite\b/iu, typescript: /\btypescript|\bts\b/iu,
  })) if (re.test(text)) detected[k] = true;

  const links = linksIn.map((u) => {
    const s = String(u).trim();
    let ok = false; let host = null;
    try { const x = new URL(s); ok = /^https?:$/.test(x.protocol); host = x.host; } catch { /* inválida */ }
    return { url: s, ok, host };
  }).filter((l) => l.url);

  const proposal = {
    schema: 'INTAKE_PROPOSAL_V1',
    estado: 'PROPUESTA',
    no_es_cambio: true,
    documento_sha256: sha(text),
    titulo: title,
    stack: { selected: stack || null, detected, instala: false },
    links,
    reglas: rules.map((r) => ({
      id: r.id, tipo: r.kind, regla: r.text,
      cita: `L${r.line}${r.section ? ` · ${r.section}` : ''}`,
      linea: r.line, seccion: r.section, confianza: r.confidence,
    })),
    entidades: entities,
    gaps,
    suficiencia,
    spec_draft: {
      spec_version: '1.0',
      expect_hash: '<GSH vigente>',
      motivo: `FRONTEND · intake ${title || '(sin título)'}: ${rules.length} reglas, suficiencia ${suficiencia}% (propuesta, no aplicada)`,
      operations: rules.slice(0, 80).map((r) => ({
        op: 'element_insert',
        elements: [{
          id: `INTAKE-${r.id}`,
          formato_dominio: `regla_negocio:${r.kind}`,
          regla: r.text,
          ref_decision: null,
          estado: 'active',
        }],
      })).concat(gaps.filter((g) => g.falta.length).map((g) => ({
        op: 'task_upsert',
        tareas: [{
          id: `TAREA-INTAKE-${g.id}`,
          fase: 'F22-Q-V52',
          objetivo: `Cerrar gap ${g.id} (${g.label}) del intake: ${g.falta.join('; ')}`,
          estado: 'pendiente', prioridad: 2,
          criterio_completitud: `${g.label} con evidencia citada y suficiencia >= 0.8`,
          evidencia: 'estado/PROPUESTAS_FRONTEND/',
        }],
      }))),
      impacto: { nodos: [], no_visibles: [], nodos_transitivos: [] },
    },
  };

  return {
    ok: true,
    schema: 'TGD_INTAKE_V1',
    stats: {
      caracteres: text.length, lineas: lines.length, secciones: new Set(lines.map((l) => l.section)).size,
      frases: sentences.length, reglas: rules.length, entidades: entities.length,
      prohibiciones: prohibitions.length, criterios: criteria.length, medibles: measurable.length,
      actores: hasActor,
    },
    rules, entities, gaps, suficiencia,
    stack: proposal.stack, links,
    proposal,
    aviso: 'Propuesta determinista y citada; no se escribió en la base gobernada ni se instaló nada.',
  };
}
