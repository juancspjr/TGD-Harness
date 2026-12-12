// TGD · tools/hierarchy_negative.mjs — H-D2: jerarquía monótona y negativa.
import { writeFileSync, mkdirSync } from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { hierarchy } from '../gateway/hierarchy.mjs';
import { checkHierarchy } from '../ui/hierarchy.mjs';
import { fileURLToPath } from 'node:url';
const __ws = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '..');

const ROOT = process.env.TGD_WORKSPACE || __ws;
const OUT = path.join(ROOT, 'estado', 'FRONTEND_234');
const sha = (t) => createHash('sha256').update(t).digest('hex');
const h = hierarchy('parent');
const bad = h.levels.map((l) => ({ ...l, stats: { ...l.stats } }));
bad[2].stats = { ...bad[2].stats, nodes: 1, depth: 1, detail: 1 };
const neg = checkHierarchy(bad);
const bad2 = h.levels.map((l) => ({ ...l, stats: { ...l.stats } }));
bad2[3].stats = { ...bad2[3].stats, nodes: 2, depth: 2, detail: 2 };
const neg2 = checkHierarchy(bad2);
const real = checkHierarchy(h.levels);
const report = {
  schema: 'TGD_HIERARCHY_MEASURE_V1',
  at: new Date().toISOString(),
  real: { ok: real.ok, code: real.code, detail: real.detail, census: h.census },
  path: h.path,
  path_ok: Array.isArray(h.path) && h.path[0] === 'P1' && h.path[h.path.length - 1] === 'P7',
  diagram_n1: h.diagram_n1,
  diagram_full: h.diagram_full,
  negativo_n2: { ok: neg.ok, code: neg.code, detail: neg.detail },
  negativo_n3: { ok: neg2.ok, code: neg2.code, detail: neg2.detail },
  gates: {
    monotona: real.ok,
    negativa_n2_roja: !neg.ok && neg.code === 'JERARQUIA_DECRECIENTE',
    negativa_n3_roja: !neg2.ok && neg2.code === 'JERARQUIA_DECRECIENTE',
    camino_p1_p7: Array.isArray(h.path) && h.path[0] === 'P1' && h.path[h.path.length - 1] === 'P7',
    cruces_mejoran: h.diagram_full?.improved === true,
  },
};
mkdirSync(OUT, { recursive: true });
const file = path.join(OUT, 'HIERARCHY.json');
writeFileSync(file, JSON.stringify(report, null, 2), 'utf8');
console.log(JSON.stringify({ file: path.relative(ROOT, file).replaceAll('\\', '/'), sha256: sha(JSON.stringify(report)), gates: report.gates, census: h.census, path: h.path, diagram: h.diagram_full }, null, 2));
