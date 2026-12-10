// TGD · ui/glossary.mjs — glosario vivo + anotador accesible + censo.
// Los términos se envuelven en <span class="term">; el tooltip es un único
// elemento fijo. No se anota dentro de código/pre/script/estilo.
import { explainCode } from './help.mjs';

function escapeHtml(v) {
  return String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}
export const GLOSSARY = {
  GSH: { d: 'Global State Hash: huella del estado gobernado completo; si cambia, cambió el SSoT.', check: 'NEW-02', href: '#/audit' },
  preflight: { d: 'Pared previa a la puerta: valida la forma y el impacto de una spec antes de aplicarla.', check: 'PREFLIGHT', href: '#/audit' },
  expect_hash: { d: 'Hash del estado que el autor vio; si el vivo cambió, la puerta aborta con STATE_OUTDATED.', check: 'H02', href: '#/audit' },
  estela: { d: 'Línea de tiempo de cambios, rechazos e incidentes; conserva el evento, no reconstruye el grafo histórico.', check: 'H02', href: '#/flow' },
  supersede: { d: 'Reemplazo versionado de un criterio o decisión; la fila vieja se conserva, no se borra.', check: 'INTEGRIDAD-DECISION', href: '#/audit' },
  techo: { d: 'Límite declarado y firmado que no se puede cerrar con el estado actual; no es un verde.', check: 'DEUDA', href: '#/audit' },
  N6: { d: 'Nivel de dominio: descriptor + criterios ejecutados + runner + recibo externo.', check: 'N6', href: '#/audit' },
  DFD: { d: 'Diagrama de flujo de datos: qué entra, qué proceso lo transforma y qué sale.', check: 'DFD-1..5', href: '#/flow' },
  SSE: { d: 'Server-Sent Events: el gateway empuja estado al navegador sin polling pesado.', check: 'H-P1', href: '#/audit' },
  SSoT: { d: 'Single Source of Truth: la BD SQLite gobernada; todo lo demás es proyección o propuesta.', check: 'H02', href: '#/audit' },
  WAL: { d: 'Write-Ahead Log de SQLite; el gateway lo lee en read-only y no lo modifica.', check: 'H-P1', href: '#/audit' },
  MCP: { d: 'Model Context Protocol: servidor de herramientas; entra con contrato, negativa y ADR.', check: 'MCP_UNAUTHORIZED', href: '#/registry' },
  outbox: { d: 'Bandeja de propuestas fuera del SSoT; la puerta decide si se aplican.', check: 'H-P1', href: '#/intake' },
  gate: { d: 'Puerta que coteja el cambio contra la ley y la evidencia; puede abortar.', check: 'GATE-PLAN', href: '#/audit' },
  faro: { d: 'Índice compuesto de salud publicable; exige validate, batería y juez al mismo GSH.', check: 'FARO', href: '#/audit' },
  validate: { d: 'Validador forense del taller; corre cada check del gate sobre el estado vivo.', check: 'VALIDATE', href: '#/audit' },
  changeset: { d: 'Transacción append-only de la puerta; los abortos también se conservan.', check: 'H02', href: '#/flow' },
  aborto: { d: 'Changeset rechazado; se lee como spec, no se borra.', check: 'H02', href: '#/flow' },
  batería: { d: 'Suite adversarial sobre copias; mide que las negativas sigan disparando.', check: 'ADVERSARIAL-VERIFIED', href: '#/audit' },
  deuda: { d: 'Límite declarado con dueño y plazo; no se amnistía ni se esconde.', check: 'PANEL-SSOT', href: '#/audit' },
  capacidad: { d: 'Capacidad gobernada con módulos, criterios y checks; no es una carpeta.', check: 'CAP-02', href: '#/registry' },
  contrato: { d: 'Huella AST del archivo: símbolos, conexiones, límites y refs de Nivel 1.', check: 'F09', href: '#/registry' },
  check: { d: 'Cotejo ejecutable que sostiene un número; sin check no hay tarjeta.', check: 'CHECK', href: '#/audit' },
  propuesta: { d: 'Intención fuera del SSoT; solo entra por preflight → amend --expect-hash.', check: 'H-P1', href: '#/intake' },
  'read-only': { d: 'La superficie abre la BD en solo lectura y no tiene ruta de escritura.', check: 'H-P1', href: '#/audit' },
  SHA: { d: 'Hash criptográfico que identifica bytes; se recalcula, no se declara.', check: 'sha256_hex', href: '#/audit' },
  evidencia: { d: 'Artefacto con hash y fuente; la prosa no es evidencia.', check: 'OBS-2', href: '#/audit' },
  ancla: { d: 'Publicación externa encadenada que prueba el GSH fuera del perímetro.', check: 'ANCLA', href: '#/audit' },
  manifiesto: { d: 'STATE_MANIFEST firmado con HMAC; se verifica antes de leer.', check: 'NEW-02', href: '#/audit' },
  rollback: { d: 'Punto de retorno probado; no es borrar historia.', check: 'RECOVERY', href: '#/audit' },
  revert: { d: 'Reversión registrada como evento; no se confunde con un aborto.', check: 'H02', href: '#/flow' },
  intake: { d: 'Entrada de documentación: produce reglas citadas y gaps, nunca cambios directos.', check: 'H-P2', href: '#/intake' },
  harness: { d: 'IDE/agente que hospeda la sesión; se detecta por entorno, proceso y configs.', check: 'H-P4', href: '#/harness' },
  IDE: { d: 'Entorno de desarrollo integrado; el harness puede ser un agente o un IDE.', check: 'H-P4', href: '#/harness' },
  CLI: { d: 'Herramienta de línea de comandos; el adaptador la ejecuta sin MCP.', check: 'supply-chain', href: '#/harness' },
  'M0–M4': { d: 'Modelo de suficiencia del intake: propósito, datos, procesos, reglas y criterios.', check: 'H-P2', href: '#/intake' },
  'N0–N3': { d: 'Niveles de detalle: agregado, procesos, procesos→módulos, módulo→símbolo.', check: 'H-D2', href: '#/flow' },
  CWV: { d: 'Core Web Vitals: LCP, INP y CLS medidos sobre la UI real.', check: 'H-P5', href: '#/audit' },
  LCP: { d: 'Largest Contentful Paint: tiempo hasta el elemento grande más visible.', check: 'H-P5', href: '#/audit' },
  INP: { d: 'Interaction to Next Paint: latencia de la interacción.', check: 'H-P5', href: '#/audit' },
  CLS: { d: 'Cumulative Layout Shift: movimiento no intencional del layout.', check: 'H-P5', href: '#/audit' },
  fps: { d: 'Frames por segundo del canvas; si cae, el grafo degrada a 2D.', check: 'H-P6', href: '#/flow' },
  contraste: { d: 'Relación de luminancia texto/fondo; mínimo 4.5 para texto normal.', check: 'H-P5', href: '#/audit' },
  placeholder: { d: 'Contenido de relleno; el censo exige 0 en la UI.', check: 'H-P5', href: '#/audit' },
  'supply-chain': { d: 'Cadena de suministro de una herramienta; exige contrato, negativa y ADR.', check: 'SUPPLY_CHAIN', href: '#/registry' },
  glosario: { d: 'Diccionario vivo de términos técnicos con check y enlace.', check: 'H-D4', href: '#/audit' },
  'reloj del agente': { d: 'Reloj basado en artefactos nuevos; “inactivo” significa sin artefacto nuevo, no sin proceso vivo.', check: 'H-C1', href: '#/session' },
  'reloj del monitor': { d: 'Actividad de las consultas de la propia UI; no es trabajo del agente.', check: 'H-C1', href: '#/session' },
  'sesión inactiva': { d: 'Sin artefacto nuevo en 30 s; puede haber una batería o check corriendo en segundo plano.', check: 'H-C1', href: '#/session' },
  artefacto: { d: 'Changeset, negativa, hallazgo, decisión, check o propuesta con fuente y sha; es lo que cuenta como novedad.', check: 'H-E1', href: '#/session' },
  adaptador: { d: 'Qué es: la regla que dice qué proceso y qué log mirar para cada agente. Por qué importa: sin ella, cambiar de harness dejaría el reloj mudo. Si falla: se usa el adaptador genérico y se dice, nunca se finge inactividad.', check: 'H-A1', href: '#/session' },
  confianza: { d: 'Qué es: cuánto fiarse de la firma del adaptador (alta, media o baja). Por qué importa: una firma débil puede confundir un proceso dormido con trabajo. Qué hago si es baja: mirar el reloj del proceso y el banner; solo cuenta el avance de CPU.', check: 'H-A1', href: '#/session' },
  'adaptador genérico': { d: 'Qué es: el adaptador para un agente desconocido; mira procesos y logs del sistema. Por qué importa: evita el silencio cuando el harness no está en el registro. Qué hago si aparece: saber que es confianza baja y verificar con el proceso real.', check: 'H-A1', href: '#/session' },
  'deriva acumulada': { d: 'Qué es: la diferencia entre el taller vivo y un backup antiguo. Por qué importa: mezcla cambios gobernados con ruido. Qué hago: usarlo solo como auditoría bajo demanda; jamás como progreso ni como verde.', check: 'H-C5', href: '#/session' },
  'preparación': { d: 'Qué es: fase antes de adaptar un harness desconocido. Por qué importa: sin configuración real no se puede decir que funciona. Qué hago: generar la propuesta y llevarla por la puerta.', check: 'H-N3', href: '#/harness' },
  'simulado pendiente': { d: 'Qué es: una demostración con señales simuladas, aún sin probar en el harness real. Por qué importa: evita afirmar un verde que no existe. Qué hago: verificar con señales reales antes de publicar.', check: 'H-N3', href: '#/harness' },
  'NO adaptado': { d: 'Qué es: el adaptador no existe todavía en el registro. Por qué importa: decir “adaptado” sin contrato y negativa sería falso. Qué hago: abrir una propuesta y pasar la puerta.', check: 'H-A3', href: '#/registry' },
};

const ESCAPE = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const TERMS = Object.keys(GLOSSARY).sort((a, b) => b.length - a.length);
// Límites de palabra: evita que «cli» se coma «clic» o «ide» se coma «incidente».
// El sufijo plural «s» se acepta y se resuelve contra la entrada base.
const RE = new RegExp(`(?<![\\p{L}\\p{N}_-])(${TERMS.map(ESCAPE).join('|')})(s?)(?![\\p{L}\\p{N}_-])`, 'giu');
const KEY_BY_LOWER = new Map(Object.keys(GLOSSARY).map((k) => [k.toLowerCase(), k]));
function keyFor(term) {
  const lower = String(term).toLowerCase();
  if (KEY_BY_LOWER.has(lower)) return KEY_BY_LOWER.get(lower);
  if (lower.endsWith('s') && KEY_BY_LOWER.has(lower.slice(0, -1))) return KEY_BY_LOWER.get(lower.slice(0, -1));
  return null;
}
const SKIP = new Set(['SCRIPT', 'STYLE', 'CODE', 'PRE', 'TEXTAREA', 'INPUT', 'SELECT', 'OPTION', 'BUTTON', 'A']);
let bindDoc = false;
const SKIP_CLASS = new Set(['term', 'glossary-tip']);

function shouldSkip(el) {
  if (!el) return true;
  if (SKIP.has(el.tagName)) return true;
  if (el.closest?.('[data-no-glossary]')) return true;
  if (el.closest?.('svg')) return true;
  if (el.closest?.('.term, .glossary-tip')) return true;
  return false;
}

export function annotate(root = document.body) {
  // DEC-3: anotar no cierra el tooltip abierto; se cierra con clic fuera/Escape.
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  const nodes = [];
  while (walker.nextNode()) {
    const n = walker.currentNode;
    if (!n.nodeValue || !n.nodeValue.trim()) continue;
    if (shouldSkip(n.parentElement)) continue;
    if (!RE.test(n.nodeValue)) continue;
    RE.lastIndex = 0;
    nodes.push(n);
  }
  let wrapped = 0;
  for (const node of nodes) {
    const txt = node.nodeValue;
    const frag = document.createDocumentFragment();
    let last = 0; let m;
    RE.lastIndex = 0;
    while ((m = RE.exec(txt))) {
      const term = m[0];
      const key = keyFor(term);
      if (!key) continue;
      if (m.index > last) frag.appendChild(document.createTextNode(txt.slice(last, m.index)));
      const span = document.createElement('span');
      span.className = 'term';
      span.dataset.term = key;
      span.tabIndex = 0;
      const simple = explainCode(key)?.simple || key;
      span.innerHTML = `<span class="term-tech">${escapeHtml(term)}</span><span class="term-simple">${escapeHtml(simple)}</span>`;
      span.setAttribute('aria-label', `${term}: ${GLOSSARY[key].d}`);
      frag.appendChild(span);
      wrapped += 1;
      last = m.index + term.length;
    }
    if (last === 0) continue;
    if (last < txt.length) frag.appendChild(document.createTextNode(txt.slice(last)));
    node.parentNode.replaceChild(frag, node);
  }
  bind(root);
  return { wrapped };
}

function bind(root) {
  const tip = document.getElementById('glossary-tip');
  if (!tip) return;
  let current = null;
  let hideTimer = null;
  const show = (el, ev) => {
    const g = GLOSSARY[el.dataset.term];
    if (!g) return;
    if (hideTimer) { clearTimeout(hideTimer); hideTimer = null; }
    // DEC-3: mientras el tooltip está abierto se congela. El DOM puede
    // re-anotarse o el reloj actualizarse sin cambiar el contenido ni ocultarlo.
    if (!tip.hidden) return;
    current = el.dataset.term;
    tip.innerHTML = `<strong>${el.dataset.term}</strong><p>${g.d}</p><a href="${g.href}" data-glossary-link>check: ${g.check}</a>`;
    tip.hidden = false;
    const r = el.getBoundingClientRect();
    const w = Math.min(340, window.innerWidth - 20);
    tip.style.width = `${w}px`;
    const left = Math.min(Math.max(10, r.left), window.innerWidth - w - 10);
    const top = Math.min(window.innerHeight - 20, r.bottom + 8);
    tip.style.left = `${left}px`;
    tip.style.top = `${top}px`;
    tip.classList.add('on');
    if (ev?.type === 'click') ev.stopPropagation();
  };
  const hide = () => {
    if (hideTimer) clearTimeout(hideTimer);
    hideTimer = null;
    tip.classList.remove('on'); tip.hidden = true; current = null;
  };
  root.querySelectorAll('.term').forEach((el) => {
    if (el.dataset.bound) return;
    el.dataset.bound = '1';
    el.addEventListener('mouseenter', (e) => show(el, e));
    el.addEventListener('focus', (e) => show(el, e));
    el.addEventListener('click', (e) => show(el, e));
  });
  if (!bindDoc) {
    bindDoc = true;
    document.addEventListener('click', (e) => {
      if (e.target.closest('#glossary-tip')) return;
      hide();
    });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape') hide(); });
  }
}

export function census(root = document.body) {
  // H-C4: re-anota lo insertado dinámicamente antes de contar. Es idempotente:
  // los nodos ya envueltos se saltan; los nuevos se envuelven o se marcan.
  try { annotate(root); } catch { /* si el root aún no está listo, se cuenta lo visible */ }
  let total = 0; let wrapped = 0; const counts = {};
  root.querySelectorAll('.term').forEach(() => { wrapped += 1; total += 1; });
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const n = walker.currentNode;
    if (!n.nodeValue || shouldSkip(n.parentElement)) continue;
    const txt = n.nodeValue;
    let m; RE.lastIndex = 0;
    while ((m = RE.exec(txt))) {
      if (!keyFor(m[0])) continue;
      total += 1; counts[m[0]] = (counts[m[0]] || 0) + 1;
    }
  }
  return { total, wrapped, coverage: total ? wrapped / total : 1, counts };
}

export function censusText(text = '') {
  const plain = String(text).replace(/<[^>]+>/g, ' ');
  let total = 0; const counts = {};
  let m; RE.lastIndex = 0;
  while ((m = RE.exec(plain))) {
    if (!keyFor(m[0])) continue;
    total += 1; counts[m[0]] = (counts[m[0]] || 0) + 1;
  }
  const known = new Set(Object.keys(GLOSSARY).map((x) => x.toUpperCase()));
  const missing = [...new Set([...plain.matchAll(/\b[A-Z][A-Z0-9_-]{1,7}\b/g)].map((x) => x[0]))]
    .filter((x) => !known.has(x) && !['PDF', 'API', 'URL', 'JSON', 'HTML', 'CSS', 'SQL', 'HTTP', 'HTTPS', 'ADR', 'PDR', 'ID', 'UI', 'UX', 'CPU', 'GPU', 'RAM', 'OS', 'CLI', 'MCP', 'IDE', 'DFD', 'SSE', 'GSH', 'SHA', 'CWV', 'LCP', 'INP', 'CLS', 'WAL', 'SSOT', 'WCAG', 'N6', 'OK', 'NO', 'SI'].includes(x));
  return { total, counts, missing };
}

export function unknownTerms(root = document.body) {
  const known = new Set(Object.keys(GLOSSARY).map((x) => x.toUpperCase()));
  const whitelist = new Set(['PDF', 'API', 'URL', 'JSON', 'HTML', 'CSS', 'SQL', 'HTTP', 'HTTPS', 'ADR', 'PDR', 'ID', 'UI', 'UX', 'CPU', 'GPU', 'RAM', 'OS', 'CLI', 'MCP', 'IDE', 'DFD', 'SSE', 'GSH', 'SHA', 'CWV', 'LCP', 'INP', 'CLS', 'WAL', 'SSoT', 'WCAG', 'N6', 'OK', 'NO', 'SI', 'SÍ']);
  const out = new Set();
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const n = walker.currentNode;
    if (!n.nodeValue || shouldSkip(n.parentElement)) continue;
    for (const m of n.nodeValue.matchAll(/\b[A-Z][A-Z0-9_-]{1,7}\b/g)) {
      const t = m[0];
      if (!known.has(t) && !whitelist.has(t)) out.add(t);
    }
  }
  return [...out].sort();
}
