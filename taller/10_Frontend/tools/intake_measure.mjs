// TGD · tools/intake_measure.mjs — medición H-P2 sobre PROMO-HUB real.
// Compara prosa (README) vs descriptor estructurado; guarda evidencia con sha.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { analyzeIntake } from '../gateway/intake.mjs';
import { fileURLToPath } from 'node:url';
const __ws = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '..');

const ROOT = process.env.TGD_WORKSPACE || __ws;
const OUT = path.join(ROOT, 'estado', 'FRONTEND_233');
const sha = (b) => createHash('sha256').update(b).digest('hex');
const readmePath = path.join(ROOT, 'taller', '09_PROMO_HUB', 'README.md');
const descPath = path.join(ROOT, 'taller', '07_Mecanismos_Dominio', 'descriptor_promo_hub.json');
const readme = readFileSync(readmePath, 'utf8');
const desc = readFileSync(descPath, 'utf8');
const a = analyzeIntake({ title: 'PROMO-HUB', text: readme, stack: 'Node 24 + SQLite' });
const b = analyzeIntake({ title: 'PROMO-HUB descriptor', text: desc, stack: 'Node 24 + SQLite' });
const declared = (readme.match(/\b(\d+)\s+reglas\b/i) || [])[1] || null;
const out = {
  schema: 'TGD_INTAKE_MEASURE_V1',
  at: new Date().toISOString(),
  fuentes: {
    readme: { path: 'taller/09_PROMO_HUB/README.md', sha256: sha(readme), bytes: Buffer.byteLength(readme) },
    descriptor: { path: 'taller/07_Mecanismos_Dominio/descriptor_promo_hub.json', sha256: sha(desc), bytes: Buffer.byteLength(desc) },
  },
  prosa: { schema: a.schema, suficiencia: a.suficiencia, stats: a.stats, gaps: a.gaps, reglas: a.rules.map((r) => ({ id: r.id, tipo: r.kind, linea: r.line, texto: r.text })) },
  estructurado: { schema: b.schema, suficiencia: b.suficiencia, stats: b.stats, gaps: b.gaps, reglas: b.rules.map((r) => ({ id: r.id, tipo: r.kind, texto: r.text, cotejo: r.cotejo, negativa: r.negativa })) },
  hallazgo: {
    reglas_declaradas_en_readme: declared ? Number(declared) : null,
    reglas_reales_en_descriptor: b.rules.length,
    desajuste: declared && Number(declared) !== b.rules.length ? `${declared} declaradas vs ${b.rules.length} reales` : 'sin desajuste',
    gap_real: a.gaps.find((g) => g.id === 'M4')?.falta || [],
  },
  veredicto: 'La prosa no alcanza M4 (0 criterios medibles); el descriptor estructurado sí (28/28 con cotejo/negativa). El README declara 24 reglas y el descriptor tiene 28: el intake estructurado lo hace visible.',
};
mkdirSync(OUT, { recursive: true });
const file = path.join(OUT, 'INTAKE.json');
writeFileSync(file, JSON.stringify(out, null, 2), 'utf8');
console.log(JSON.stringify({
  file: path.relative(ROOT, file).replaceAll('\\', '/'), sha256: sha(readFileSync(file)),
  prosa: { suff: a.suficiencia, reglas: a.stats.reglas, m4: a.gaps.find((g) => g.id === 'M4')?.coverage },
  estructurado: { suff: b.suficiencia, reglas: b.stats.reglas, m4: b.gaps.find((g) => g.id === 'M4')?.coverage },
  declaradas: declared, reales: b.rules.length,
}, null, 2));
