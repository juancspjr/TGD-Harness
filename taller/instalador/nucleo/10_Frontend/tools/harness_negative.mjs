// TGD · tools/harness_negative.mjs — H-D6: alertas de estabilizadores.
import { writeFileSync, mkdirSync } from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { assessStabilizers } from '../gateway/harness.mjs';
import { fileURLToPath } from 'node:url';
const __ws = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '..');

const ROOT = process.env.TGD_WORKSPACE || __ws;
const OUT = path.join(ROOT, 'estado', 'FRONTEND_234');
const sha = (t) => createHash('sha256').update(t).digest('hex');
const agents = { present: true, path: 'AGENTS.md', bytes: 628, sha256: 'a'.repeat(64) };
const handoff = { vigente: false, present: false, path: 'estado/CIERRE_233.md' };
const budget = { declared: true, tokens: 1000 };
const missingConfig = assessStabilizers({ agents, handoff, budget, context: { tokens: 5000 }, configs: [{ path: '~/.config/opencode/opencode.json', exists: false, declared: true, group: 'opencode' }], detected: 'opencode' });
const good = assessStabilizers({ agents, handoff: { vigente: true, present: true, path: 'estado/HANDOFF_234.json' }, budget: { declared: true, tokens: 200000 }, context: { tokens: 1794 }, configs: [{ path: 'x', exists: true, group: 'opencode' }], detected: 'opencode' });
const noBudget = assessStabilizers({ agents, handoff: { vigente: true }, budget: { declared: false }, context: { tokens: 0 }, configs: [], detected: 'opencode' });
const report = {
  schema: 'TGD_HARNESS_NEGATIVE_V1', at: new Date().toISOString(),
  missing_config: { codes: missingConfig.codes, ok: missingConfig.codes.includes('HANDOFF_AUSENTE') && missingConfig.codes.includes('PRESUPUESTO_EXCEDIDO') && missingConfig.codes.includes('CONFIG_DECLARADA_AUSENTE') },
  no_budget: { codes: noBudget.codes, ok: noBudget.codes.includes('PRESUPUESTO_NO_DECLARADO') },
  good: { codes: good.codes, ok: good.ok === true },
  ok: false,
};
report.ok = report.missing_config.ok && report.no_budget.ok && report.good.ok;
mkdirSync(OUT, { recursive: true });
const file = path.join(OUT, 'HARNESS_NEGATIVE.json');
writeFileSync(file, JSON.stringify(report, null, 2), 'utf8');
console.log(JSON.stringify({ file: path.relative(ROOT, file).replaceAll('\\', '/'), ok: report.ok, missing: report.missing_config.codes, no_budget: report.no_budget.codes, good: report.good.codes, sha256: sha(JSON.stringify(report)) }, null, 2));
