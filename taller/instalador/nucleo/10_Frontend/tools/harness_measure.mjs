// TGD · tools/harness_measure.mjs — evidencia H-P4 (detección y adaptadores CLI).
import { writeFileSync, mkdirSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { detectHarness } from '../gateway/harness.mjs';
import { fileURLToPath } from 'node:url';
const __ws = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '..');

const ROOT = process.env.TGD_WORKSPACE || __ws;
const OUT = path.join(ROOT, 'estado', 'FRONTEND_233');
const sha = (b) => createHash('sha256').update(b).digest('hex');
const h = detectHarness(true);
const report = {
  schema: 'TGD_HARNESS_MEASURE_V1',
  at: new Date().toISOString(),
  detectado: h.detected,
  resumen: h.summary,
  matriz: h.harnesses.map((x) => ({ id: x.id, name: x.name, installed: x.installed, used: x.used, score: x.score, confidence: x.confidence, evidence: x.evidence })),
  procesos: h.process_chain,
  mcp: h.mcp,
  skills: h.skills,
  adaptadores: h.adapters,
  metodo: 'entorno del proceso + cadena de procesos (Get-CimInstance) + configs/marcadores; instalado≠usado; sin telemetría se declara no instrumentado.',
};
mkdirSync(OUT, { recursive: true });
const file = path.join(OUT, 'HARNESS.json');
writeFileSync(file, JSON.stringify(report, null, 2), 'utf8');
console.log(JSON.stringify({ file: path.relative(ROOT, file).replaceAll('\\', '/'), sha256: sha(readFileSync(file)), detectado: h.detected?.name, confianza: h.detected?.confidence, resumen: h.summary }, null, 2));
