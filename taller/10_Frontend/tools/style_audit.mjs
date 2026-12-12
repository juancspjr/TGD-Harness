// TGD · tools/style_audit.mjs — rúbrica H-D8 sobre CSS/CWV reales.
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
const __ws = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '..');

const ROOT = process.env.TGD_WORKSPACE || __ws;
const OUT = path.join(ROOT, 'estado', 'FRONTEND_234');
const css = readFileSync(path.join(ROOT, 'taller', '10_Frontend', 'ui', 'styles.css'), 'utf8');
const cwv = JSON.parse(readFileSync(path.join(ROOT, 'estado', 'FRONTEND_234', 'CWV.json'), 'utf8'));
const sha = (t) => createHash('sha256').update(t).digest('hex');
const items = [];
const add = (id, label, ok, detail) => items.push({ id, label, ok, detail });

const serif = (css.match(/--serif:\s*([^;]+);/) || [])[1] || '';
const mono = (css.match(/--mono:\s*([^;]+);/) || [])[1] || '';
const sans = (css.match(/--sans:\s*([^;]+);/) || [])[1] || '';
add('tipografia', 'Display con personalidad + mono para datos + body legible', !!serif && !!mono && !!sans && new Set([serif, mono, sans]).size === 3, `serif=${serif.slice(0, 28)} · mono=${mono.slice(0, 26)} · sans=${sans.slice(0, 26)}`);

const rootBlock = (css.match(/:root\s*\{([\s\S]*?)\}/) || [])[1] || '';
const accents = [...rootBlock.matchAll(/--(amber|cyan|green|red|violet)\s*:/g)].map((m) => m[1]);
const purpleBlue = /linear-gradient\([^)]*(oklch\([^)]*300\)|#(7c3aed|8b5cf6|6366f1|3b82f6))/i.test(css);
const glass = (css.match(/backdrop-filter/gi) || []).length;
add('paleta', 'Un acento dominante (ámbar), neutros coherentes, sin violeta-azul ni glassmorphism por defecto', accents.includes('amber') && !purpleBlue && glass === 0, `acentos=${accents.join(',')} · violeta/azul=${purpleBlue} · backdrop-filter=${glass}`);

const sizes = [...css.matchAll(/font-size:\s*([0-9.]+)px/g)].map((m) => Number(m[1])).sort((a, b) => a - b);
const distinct = [...new Set(sizes)];
add('jerarquia', 'Escala tipográfica contrastada y números tabulares', distinct.length >= 8 && (distinct[distinct.length - 1] / distinct[0] >= 3), `${distinct.length} tamaños · ${distinct[0]}–${distinct[distinct.length - 1]}px · tabular=${/tabular-nums/.test(css)}`);

const r12 = (css.match(/border-radius:\s*12px/g) || []).length;
const cardRadius = (css.match(/\.card\s*\{[^}]*border-radius:\s*([^;]+);/) || [])[1] || '';
add('densidad', 'Densidad de herramienta: retícula, cards no uniformes con radius 12', r12 === 0 && /--r:\s*3px/.test(css), `radius12=${r12} · card=${cardRadius.trim()} · --r=3px`);

const hovers = (css.match(/:hover/g) || []).length;
add('microinteracciones', 'Hover con propósito que revela dato, no adorno', hovers >= 12 && /tbody tr:hover td:first-child/.test(css) && /event-list li:hover \.what/.test(css), `${hovers} reglas :hover · revelado en tabla/estela`);

add('estados', 'Estados vacíos y de error diseñados, no un “no data” gris', /\.empty::before/.test(css) && /\.errbox::before/.test(css), 'empty/errbox con etiqueta y regla ámbar/roja');

const contrast = cwv?.contrast?.min;
add('acceso', 'Contraste ≥ 4.5 y foco visible', contrast >= 4.5 && /:focus-visible/.test(css), `contraste=${contrast} · focus-visible=${/:focus-visible/.test(css)}`);

const fails = items.filter((x) => !x.ok);
const report = {
  schema: 'TGD_STYLE_AUDIT_V1', at: new Date().toISOString(),
  items, fails: fails.map((f) => f.id), ok: fails.length < 2,
  auto_rejected: fails.length >= 2,
  auto_rechazos: [
    { what: 'glassmorphism por defecto', metric: 'backdrop-filter en topbar/toolbar/legend', action: 'se elimin?; fondo opaco y reglas' },
    { what: 'DFD N2 en tira vertical', metric: '205 nodos/211 aristas en una columna, ilegible', action: 'N2 pas? a explorador proceso?m?dulo?decisi?n' },
    { what: 'DFD N1 con etiquetas truncadas/solapes', metric: '3 solapes y nombres cortados en 156px', action: 'layout vertical + etiquetas Pn | nombre + 0 solapes' },
  ],
  comparison: [
    { ref: 'Grafana', density: 'paneles densos, cabecera mínima, acento naranja/azul', ours: 'retícula editorial, ámbar dominante, serif de cabecera; sin cards uniformes' },
    { ref: 'Datadog', density: 'tablas y series compactas, cromo oscuro, foco en datos', ours: 'ledger + mono tabular, estela y DFD como instrumentos; no landing' },
  ],
  nota: 'Si fallan ≥2 ítems, la implementación se rechaza y se rehace antes de entregar. Aquí se mide el CSS real y el CWV real.',
  css_sha256: sha(css),
};
mkdirSync(OUT, { recursive: true });
const file = path.join(OUT, 'STYLE.json');
writeFileSync(file, JSON.stringify(report, null, 2), 'utf8');
console.log(JSON.stringify({ file: path.relative(ROOT, file).replaceAll('\\', '/'), ok: report.ok, auto_rejected: report.auto_rejected, fails: report.fails, items: items.map((i) => `${i.id}:${i.ok ? 'ok' : 'FALLA'}`) }, null, 2));
