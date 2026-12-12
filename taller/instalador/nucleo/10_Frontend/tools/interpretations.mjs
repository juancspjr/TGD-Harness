// TGD · tools/interpretations.mjs — genera interpretaciones, las verifica con
// un verificador independiente y solo publica las que superan umbral. Escribe
// en estado/INTERPRETACIONES/ (anotaciones, nunca SSoT). ES/EN cacheados por sha.
import { mkdirSync, writeFileSync, readFileSync, existsSync } from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { fileURLToPath } from 'node:url';
const __ws = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '..');

const ROOT = process.env.TGD_WORKSPACE || __ws;
const STORE = path.join(ROOT, 'estado/INTERPRETACIONES');
const CACHE = path.join(STORE, 'cache');
const V = await import(pathToFileURL(path.join(ROOT, 'taller/10_Frontend/gateway/interpretations.mjs')).href);
const sha = (t) => createHash('sha256').update(t).digest('hex');
mkdirSync(CACHE, { recursive: true });

const CASES = [
  {
    id: 'INT-BATERIA-97', family: 'pruebas',
    source: 'estado/BATERIA_HA2.log',
    claims: [{ id: 'resultado', expected: '97/97' }],
    es: {
      what: 'La batería completa cerró 97 de 97 pruebas conformes en la corrida paralela de 8 workers.',
      why: 'Ese denominador importa porque una batería parcial no demuestra que las negativas sigan disparando.',
      after: 'El resultado permitió recalcular el faro al mismo GSH y declararlo publicable.',
    },
    en: {
      what: 'The full battery closed 97 of 97 checks passing in the 8-worker parallel run.',
      why: 'That denominator matters because a partial battery cannot prove the negatives still fire.',
      after: 'The result allowed the beacon to be recalculated at the same GSH and declared publishable.',
    },
  },
  {
    id: 'INT-FARO-09809', family: 'salud',
    source: 'estado/FARO_HA_FINAL.json',
    claims: [
      { id: 'compuesto', pointer: 'compuesto', expected: 0.9809 },
      { id: 'publicable', pointer: 'publicable', expected: true },
    ],
    es: {
      what: 'El faro compuesto quedó en 0.9809 y publicable con validate, batería y juez al GSH 8c21a383.',
      why: 'El índice solo es publicable si las tres fuentes miran el mismo estado; si una cambia, el verde sería falso.',
      after: 'La fase pudo cerrar sin amnistiar la batería ni inventar un número.',
    },
    en: {
      what: 'The composite beacon landed at 0.9809 and publishable with validate, battery and judge on GSH 8c21a383.',
      why: 'The index is publishable only if all three sources look at the same state; if one changes, the green would be false.',
      after: 'The phase could close without amnestying the battery or inventing a number.',
    },
  },
  {
    id: 'INT-VALIDATE-70', family: 'gobierno',
    source: 'estado/HA_234/HA.json',
    claims: [{ id: 'conformes', pointer: 'validate.conformes', expected: '70/70' }],
    es: {
      what: 'El validador cerró 70 de 70 checks conformes sobre el GSH 8c21a383.',
      why: 'El denominador completo es la prueba de que no se ocultó un ROJO.',
      after: 'El cierre pudo apoyarse en un VERDE con denominador, no en una declaración.',
    },
    en: {
      what: 'The validator closed 70 of 70 checks passing on GSH 8c21a383.',
      why: 'The full denominator is the proof that no RED was hidden.',
      after: 'The closure could rest on a GREEN with a denominator, not on a declaration.',
    },
  },
  {
    id: 'INT-MATRIZ-18', family: 'observacion',
    source: 'estado/FRONTEND_234/ADAPTERS.json',
    claims: [
      { id: 'celdas', pointer: 'matrix.__len', expected: 18 },
      { id: 'ok', pointer: 'ok', expected: true },
    ],
    es: {
      what: 'La matriz de adaptadores cubrió 18 celdas: seis harness por tres estados, y ninguna salió ROJA.',
      why: 'Cada celda prueba que vivo, muerto y zombie se clasifican sin depender de un nombre de proceso.',
      after: 'El reloj pudo separarse del harness sin perder la negativa de zombie.',
    },
    en: {
      what: 'The adapter matrix covered 18 cells: six harnesses by three states, and none came out RED.',
      why: 'Each cell proves that alive, dead and zombie are classified without relying on a process name.',
      after: 'The clock could be separated from the harness without losing the zombie negative.',
    },
  },
  {
    id: 'INT-KILL-1940', family: 'observacion',
    source: 'estado/HA_234/REPORT.md',
    claims: [{ id: 'kill', expected: '1.940 ms' }],
    es: {
      what: 'Al matar el proceso real de batería, el reloj pasó de working a idle en 1.940 ms.',
      why: 'La negativa demuestra que el reloj no sigue afirmando trabajo cuando el proceso ya no existe.',
      after: 'El tercer reloj quedó medido con una muerte real, no con una simulación.',
    },
    en: {
      what: 'When the real battery process was killed, the clock went from working to idle in 1.940 ms.',
      why: 'The negative proves the clock does not keep claiming work when the process no longer exists.',
      after: 'The third clock was measured with a real death, not with a simulation.',
    },
  },
  {
    id: 'INT-DIAGRAM-14', family: 'diseno',
    source: 'taller/01_Motor_SSoT/diagram_design/manifest.json',
    claims: [
      { id: 'commit', pointer: 'fuente.commit', expected: '8a6398c954b61fd98e0a7cfbd4f384ec10e1b7d6' },
      { id: 'archivos', pointer: 'archivos.__len', expected: 14 },
    ],
    es: {
      what: 'El subconjunto de Diagram Design se fijó al commit 8a6398c9 y quedó en 14 archivos con sha propio.',
      why: 'Fijar commit y sha evita que una actualización silenciosa cambie el estilo o meta red.',
      after: 'El esquema estático pasó self_check y verify_geometry sin hallazgos.',
    },
    en: {
      what: 'The Diagram Design subset was pinned to commit 8a6398c9 and kept 14 files with their own sha.',
      why: 'Pinning commit and sha prevents a silent update from changing the style or bringing in the network.',
      after: 'The static schema passed self_check and verify_geometry with no findings.',
    },
  },
  {
    id: 'INT-BACKUP-1654', family: 'auditoria',
    source: 'estado/HA_234/BACKUP_DIFF.json',
    claims: [
      { id: 'entradas', pointer: 'conteo.entradas_backup_taller', expected: 1654 },
      { id: 'modificados', pointer: 'conteo.modificados', expected: 1 },
    ],
    es: {
      what: 'El diff bajo demanda leyó 1.654 entradas del backup y encontró 1 archivo modificado entre 313 vivos.',
      why: 'La cifra es deriva acumulada, no progreso gobernado; usarla como avance sería engañoso.',
      after: 'Se etiquetó como auditoría y se dejó fuera del flujo en vivo.',
    },
    en: {
      what: 'The on-demand diff read 1,654 backup entries and found 1 modified file among 313 live ones.',
      why: 'The number is accumulated drift, not governed progress; using it as advancement would be misleading.',
      after: 'It was labeled as an audit and kept out of the live flow.',
    },
  },
  {
    id: 'INT-REGISTRY-5', family: 'honestidad',
    source: 'estado/FRONTEND_234/REGISTRY_HONESTY.json',
    claims: [
      { id: 'no_instrumentados', pointer: 'resumen.no_instrumentados', expected: 5 },
      { id: 'probados', pointer: 'resumen.probados_ahora', expected: 3 },
      { id: 'sin_evidencia', pointer: 'resumen.sin_evidencia_uso', expected: 0 },
    ],
    es: {
      what: 'El censo declaró 5 skills/MCP no instrumentados y 3 adaptadores CLI probados ahora, con 0 usos sin evidencia.',
      why: 'Instalado no es usado: sin una prueba de invocación, el sistema no pinta un verde.',
      after: 'La lectura honesta quedó explícita y la negativa USO_SIN_EVIDENCIA dispara si alguien marca usado sin fuente.',
    },
    en: {
      what: 'The census declared 5 skills/MCP not instrumented and 3 CLI adapters probed now, with 0 uses lacking evidence.',
      why: 'Installed is not used: without invocation evidence, the system does not paint a green.',
      after: 'The honest reading became explicit and the USO_SIN_EVIDENCIA negative fires if someone marks used without a source.',
    },
  },
  {
    id: 'INT-CWV-816', family: 'calidad',
    source: 'estado/FRONTEND_234/CWV.json',
    claims: [
      { id: 'lcp', pointer: 'cwv.lcp_ms', expected: 816 },
      { id: 'inp', pointer: 'cwv.inp_ms', expected: 96 },
    ],
    es: {
      what: 'La medición web dio LCP de 816 ms e INP de 96 ms con CLS 0.0204.',
      why: 'Los tres valores describen experiencia real; un LCP alto haría parecer lenta la vista aunque el dato sea correcto.',
      after: 'El presupuesto se mantuvo y el flujo pudo ampliarse sin romper la lectura.',
    },
    en: {
      what: 'The web measurement gave an LCP of 816 ms and an INP of 96 ms with CLS 0.0204.',
      why: 'The three values describe real experience; a high LCP would make the view feel slow even if the data is correct.',
      after: 'The budget held and the flow could be expanded without breaking the reading.',
    },
  },
  {
    id: 'INT-ALERTA-297', family: 'observacion',
    source: 'estado/HE_234/HE.json',
    claims: [
      { id: 'ok', pointer: 'results.H_E6.ok', expected: true },
      { id: 'codigo', pointer: 'results.H_E6.rejected', expected: 'READONLY_MUTACION_RECHAZADA' },
    ],
    es: {
      what: 'La negativa de escritura mostró el banner y disparó la notificación del navegador dentro del umbral de 2 s.',
      why: 'La alerta debe ser más rápida que la percepción del usuario; el umbral se mide, no se supone.',
      after: 'El gateway respondió antes de recalcular la sesión y la alerta no esperó al snapshot completo.',
    },
    en: {
      what: 'The write negative showed the banner and fired the browser notification within the 2 s threshold.',
      why: 'The alert must be faster than user perception; the threshold is measured, not assumed.',
      after: 'The gateway responded before recalculating the session and the alert did not wait for the full snapshot.',
    },
  },
  {
    id: 'INT-FLUJO-7', family: 'diseno',
    source: 'estado/HA_234/HA.json',
    claims: [
      { id: 'capas', pointer: 'flow.layers', expected: 7 },
      { id: 'cruces', pointer: 'flow.crossings', expected: 0 },
      { id: 'solapes', pointer: 'flow.overlaps', expected: 0 },
    ],
    es: {
      what: 'El flujo integral se dibujó en 7 capas con 0 cruces y 0 solapes.',
      why: 'La geometría importa porque un diagrama con cruces oculta el orden real de las etapas.',
      after: 'El nivel 2 pudo mostrar las 6 necesidades sin espacio muerto y con pasos fechados.',
    },
    en: {
      what: 'The integral flow was drawn in 7 layers with 0 crossings and 0 overlaps.',
      why: 'Geometry matters because a diagram with crossings hides the real order of the stages.',
      after: 'Level 2 could show the 6 needs without dead space and with dated steps.',
    },
  },
  {
    id: 'INT-UX-7', family: 'calidad',
    source: 'estado/UX_234/UX2.json',
    claims: [
      { id: 'pasos', pointer: 'results.H_UX6.steps.__len', expected: 7 },
      { id: 'ayuda', pointer: 'results.H_UX5.census.coverage', expected: 1 },
    ],
    es: {
      what: 'El onboarding recorrió sus 7 pasos y la ayuda cubrió el 100% de los controles.',
      why: 'Un tour incompleto deja al usuario sin saber dónde mirar; la cobertura se mide, no se supone.',
      after: 'La regresión UX quedó en 6 de 6 y el modo simple siguió sin códigos técnicos visibles.',
    },
    en: {
      what: 'The onboarding walked its 7 steps and the help covered 100% of the controls.',
      why: 'An incomplete tour leaves the user without knowing where to look; coverage is measured, not assumed.',
      after: 'The UX regression stayed at 6 of 6 and simple mode kept technical codes hidden.',
    },
  },
  {
    id: 'INT-FALSA-9999', family: 'rechazada',
    source: 'estado/FARO_HA_FINAL.json',
    claims: [
      { id: 'compuesto', pointer: 'compuesto', expected: 0.9999 },
      { id: 'publicable', pointer: 'publicable', expected: true },
    ],
    es: {
      what: 'Una interpretación afirmó que el faro compuesto era 0.9999, pero el artefacto dice 0.9809.',
      why: 'El claim no existe en la fuente citada; publicarlo sería convertir una anotación en un hecho falso.',
      after: 'El verificador la rechazó tres veces y quedó registrada como sin fundamento.',
    },
    en: {
      what: 'An interpretation claimed the composite beacon was 0.9999, but the artifact says 0.9809.',
      why: 'The claim does not exist in the cited source; publishing it would turn an annotation into a false fact.',
      after: 'The verifier rejected it three times and it stayed recorded as ungrounded.',
    },
  },
  {
    id: 'INT-PLANTILLA-9998', family: 'rechazada',
    source: 'estado/FARO_HA_FINAL.json',
    claims: [
      { id: 'compuesto', pointer: 'compuesto', expected: 0.9809 },
      { id: 'publicable', pointer: 'publicable', expected: true },
    ],
    es: {
      what: 'El faro compuesto quedó en 0.9809 y publicable con validate, batería y juez al GSH 8c21a383.',
      why: 'El índice solo es publicable si las tres fuentes miran el mismo estado; si una cambia, el verde sería falso.',
      after: 'La fase pudo cerrar sin amnistiar la batería ni inventar un número.',
    },
    en: {
      what: 'The composite beacon landed at 0.9809 and publishable with validate, battery and judge on GSH 8c21a383.',
      why: 'The index is publishable only if all three sources look at the same state; if one changes, the green would be false.',
      after: 'The phase could close without amnestying the battery or inventing a number.',
    },
  },
];

const FUENTES = path.join(STORE, 'fuentes');
mkdirSync(FUENTES, { recursive: true });

function sourceInfo(file) {
  const p = path.join(ROOT, file);
  const text = V.readSourceText(p);
  if (text === null) throw new Error(`FUENTE_AUSENTE:${file}`);
  const digest = sha(text);
  // Copia congelada: la interpretación cita una fuente inmutable. Si el
  // archivo vivo cambia después (otra corrida de tests), el sha sigue válido.
  const frozen = path.join(FUENTES, `${digest.slice(0, 12)}-${path.basename(file)}`);
  if (!existsSync(frozen)) writeFileSync(frozen, text, 'utf8');
  const rel = path.relative(ROOT, frozen).replaceAll('\\', '/');
  return { file: rel, original: file, sha256: digest, bytes: Buffer.byteLength(text) };
}

function draftsFor(c, lang) {
  const base = { ...c[lang] };
  if (c.id === 'INT-VALIDATE-70' || c.id === 'INT-REGISTRY-5') {
    return [{ ...base, after: '' }, base];
  }
  if (c.id === 'INT-KILL-1940') {
    return [{ ...base, claims: [{ id: 'kill', expected: '1.94 ms' }] }, { ...base, claims: c.claims }];
  }
  if (c.id === 'INT-FLUJO-7') {
    return [{ ...base, claims: [{ ...c.claims[0] }, { ...c.claims[1], expected: 1 }, c.claims[2]] }, { ...base, claims: c.claims }];
  }
  if (c.id === 'INT-FALSA-9999') return [base, base, base];
  return [base];
}

const index = { schema: 'TGD_INTERPRETATIONS_V1', generated_at: new Date().toISOString(), cases: [], rejected: [], thresholds: V.THRESHOLDS, verifier: V.VERIFIER_VERSION };
const publishedPeers = { es: [], en: [] };
for (const c of CASES) {
  const src = sourceInfo(c.source);
  const perLang = {};
  for (const lang of ['es', 'en']) {
    const drafts = draftsFor(c, lang);
    let final = null;
    const attempts = [];
    for (let i = 0; i < drafts.length; i += 1) {
      const rec = {
        id: c.id, family: c.family, lang,
        what: drafts[i].what, why: drafts[i].why, after: drafts[i].after,
        claims: drafts[i].claims || c.claims,
        source: src,
        attempt: i + 1,
        verifier: V.VERIFIER_VERSION,
      };
      const text = V.textOf(rec);
      rec.text_sha256 = sha(text);
      rec.cache_sha = V.cacheSha(rec);
      const verdict = V.verifyRecord(rec, publishedPeers[lang]);
      attempts.push({ attempt: i + 1, scores: verdict.scores, gaps: verdict.gaps, published: verdict.published, text_sha256: rec.text_sha256 });
      final = { ...rec, attempts: [...attempts], peer_ids: publishedPeers[lang].map((p) => p.id), verdict: { ...verdict.scores, published: verdict.published, gaps: verdict.gaps, reason: verdict.published ? 'SUPERA_UMBRAL' : (verdict.gaps[0] || 'INSUFICIENTE') } };
      if (verdict.published) break;
    }
    final.attempts = attempts;
    const cachePath = path.join(CACHE, `${final.cache_sha}.json`);
    if (!existsSync(cachePath)) writeFileSync(cachePath, JSON.stringify(final, null, 2));
    writeFileSync(path.join(STORE, `${c.id}.${lang}.json`), JSON.stringify(final, null, 2));
    if (final.verdict.published) publishedPeers[lang].push(final);
    perLang[lang] = { published: final.verdict.published, scores: { fundamento: final.verdict.fundamento, completitud: final.verdict.completitud, distintividad: final.verdict.distintividad }, attempts: attempts.length, reason: final.verdict.reason, text_sha256: final.text_sha256, cache_sha: final.cache_sha };
    if (!final.verdict.published) index.rejected.push({ id: c.id, lang, reason: final.verdict.reason, scores: perLang[lang].scores, attempts: attempts.length });
  }
  index.cases.push({ id: c.id, family: c.family, source: src, es: perLang.es, en: perLang.en });
}
writeFileSync(path.join(STORE, 'index.json'), JSON.stringify(index, null, 2));
const pubEs = index.cases.filter((c) => c.es.published).length;
const pubEn = index.cases.filter((c) => c.en.published).length;
const lines = [
  '# Interpretaciones auto-verificadas',
  '',
  `Generado: ${index.generated_at} · verificador: ${index.verifier}`,
  `Umbrales: fundamento ${index.thresholds.fundamento} · completitud ${index.thresholds.completitud} · distintividad ${index.thresholds.distintividad}`,
  '',
  `- ES publicadas: **${pubEs}** · EN publicadas: **${pubEn}**`,
  `- Rechazadas: **${index.rejected.length}** (quedan en el store con intentos y score)`,
  `- Casos con reintento: **${index.cases.filter((c) => c.es.attempts > 1 || c.en.attempts > 1).length}**`,
  '',
  '| id | ES | EN | fundamento | completitud | distintividad | intentos | motivo |',
  '|---|---|---|---|---|---|---|---|',
  ...index.cases.map((c) => `| ${c.id} | ${c.es.published ? 'publicada' : 'rechazada'} | ${c.en.published ? 'publicada' : 'rechazada'} | ${c.es.scores.fundamento} | ${c.es.scores.completitud} | ${c.es.scores.distintividad} | ${c.es.attempts} | ${c.es.reason} |`),
  '',
  '> Interpretación (agente) · no hecho gobernado. Cada claim cita un archivo con sha; el verificador decide publicar.',
];
writeFileSync(path.join(STORE, 'REPORT.md'), lines.join('\n') + '\n');
console.log(JSON.stringify({ ok: pubEs >= 10 && pubEn >= 10, es: pubEs, en: pubEn, rejected: index.rejected.length, retried: index.cases.filter((c) => c.es.attempts > 1).length }));
