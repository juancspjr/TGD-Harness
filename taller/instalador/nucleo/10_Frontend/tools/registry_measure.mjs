// TGD · tools/registry_measure.mjs — censo H-P3 y negativa de supply-chain.
import { writeFileSync, mkdirSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { registry, validateProposal, setProposalScope } from '../gateway/registry.mjs';
import { fileURLToPath } from 'node:url';
const __ws = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '..');

const ROOT = process.env.TGD_WORKSPACE || __ws;
const OUT = path.join(ROOT, 'estado', 'FRONTEND_233');
const sha = (b) => createHash('sha256').update(b).digest('hex');
setProposalScope('parent');
const r = registry('parent');
const base = { id: 'probe', clase: 'mcp', nombre: 'probe', fuente: 'npm:probe@1.2.3', contrato: 'npm:probe@1.2.3', negativa: 'MCP_UNAUTHORIZED', autoriza: 'ADR-011' };
const cases = {
  sin_contrato: validateProposal({ ...base, contrato: '' }).errors.map((e) => e.code),
  sin_pin: validateProposal({ ...base, contrato: 'npm:probe@latest' }).errors.map((e) => e.code),
  sin_negativa: validateProposal({ ...base, negativa: '' }).errors.map((e) => e.code),
  sin_adr: validateProposal({ ...base, autoriza: '' }).errors.map((e) => e.code),
  valida: validateProposal(base),
};
const report = {
  schema: 'TGD_REGISTRY_MEASURE_V1',
  at: new Date().toISOString(),
  resumen: r.resumen,
  gobernadas: r.items.filter((x) => x.clase === 'capacidad gobernada').map((x) => ({ id: x.id, instalado: x.instalado, usado: x.usado, uso: x.uso, contrato: x.contrato, negativa: x.negativa })),
  entorno: r.items.filter((x) => x.clase !== 'capacidad gobernada').map((x) => ({ id: x.id, clase: x.clase, instalado: x.instalado, usado: x.usado, contrato: x.contrato, negativa: x.negativa })),
  negativas: cases,
  contrato_ast: {
    incluido_en_contract_scan: false,
    motivo: 'contract_scan del motor es Python-AST; el gateway/checker Node no produce contrato AST. Se compensa con tools/check.mjs y propuesta por puerta; capability_declare del adaptador queda DIFERIDA (deuda).',
  },
  gates: {
    sin_dependencia_ciega: cases.sin_contrato.includes('SUPPLY_CHAIN_SIN_CONTRATO') && cases.sin_negativa.includes('SUPPLY_CHAIN_SIN_NEGATIVA'),
    pin_obligatorio: cases.sin_pin.includes('SUPPLY_CHAIN_SIN_PIN'),
    adr_obligatoria: cases.sin_adr.includes('SUPPLY_CHAIN_SIN_ADR'),
    propuesta_valida: cases.valida.ok === true,
  },
  propuesta_real: {
    archivo: 'estado/PROPUESTAS_FRONTEND/2026-12-04T08-40-33-495Z-graphflow-mcp.json',
    herramienta: 'npm:@roarpeng/graphflow@3.3.0 (MCP, instalado en el host)',
    estado: 'PROPUESTA · no aplicada',
    gate: 'preflight → amend --expect-hash',
  },
  nota: 'La UI distingue instalado-vs-usado; para skills/MCP sin telemetría declara “no instrumentado”. Ninguna alta instala ni escribe la BD.',
};
mkdirSync(OUT, { recursive: true });
const file = path.join(OUT, 'REGISTRY.json');
writeFileSync(file, JSON.stringify(report, null, 2), 'utf8');
console.log(JSON.stringify({ file: path.relative(ROOT, file).replaceAll('\\', '/'), sha256: sha(readFileSync(file)), resumen: report.resumen, gates: report.gates }, null, 2));
