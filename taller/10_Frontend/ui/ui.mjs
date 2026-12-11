// TGD · ui.mjs — helpers de presentación. Todo dato dinámico pasa por esc().
import { renderMetricExamples } from './help.mjs';
export function esc(v) {
  return String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}
export function fmtInt(n) {
  if (n === null || n === undefined || Number.isNaN(Number(n))) return '—';
  return Number(n).toLocaleString('es-ES');
}
export function fmtNum(n, d = 2) {
  if (n === null || n === undefined || Number.isNaN(Number(n))) return '—';
  return Number(n).toLocaleString('es-ES', { minimumFractionDigits: d, maximumFractionDigits: d });
}
export function shortHash(h, n = 10) {
  return h ? `${String(h).slice(0, n)}…` : '—';
}
export function zoneLabel() {
  try { return Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC'; }
  catch { return 'UTC'; }
}
export function shortDate(ts) {
  if (!ts) return '—';
  const d = new Date(String(ts));
  if (Number.isNaN(d.getTime())) return String(ts).slice(0, 16);
  try {
    return new Intl.DateTimeFormat('es-VE', {
      timeZone: zoneLabel(), year: 'numeric', month: '2-digit', day: '2-digit',
      hour: '2-digit', minute: '2-digit', hour12: false,
    }).format(d);
  } catch { return String(ts).slice(0, 16); }
}
export function ago(ts) {
  if (!ts) return '—';
  const d = new Date(String(ts).includes('T') ? ts : `${ts.replace(' ', 'T')}Z`);
  if (Number.isNaN(d.getTime())) return String(ts).slice(0, 16);
  const s = Math.max(0, Math.round((Date.now() - d.getTime()) / 1000));
  if (s < 60) return `hace ${s}s`;
  if (s < 3600) return `hace ${Math.round(s / 60)}m`;
  if (s < 86400) return `hace ${Math.round(s / 3600)}h`;
  return `hace ${Math.round(s / 86400)}d`;
}
export function badge(text, cls = '') {
  return `<span class="badge ${cls}">${esc(text)}</span>`;
}
export function checkChip(m, cls = '') {
  if (!m) return '';
  const status = m.check?.status || '';
  const label = m.check?.code || 'sin check';
  return `<span class="check-chip ${status} ${cls}" data-prov='${esc(JSON.stringify(m))}' title="${esc(m.check?.detail || '')}">${esc(label)}</span>`;
}
export function empty(msg) {
  return `<div class="empty">${esc(msg)}</div>`;
}
export function section(title, body, extra = '') {
  return `<section class="section"><div class="section-head"><h2>${esc(title)}</h2><span class="line"></span>${extra}</div>${body}</section>`;
}

export function openDrawer({ kicker = 'procedencia', title = 'Fuente', html = '' } = {}) {
  const d = document.getElementById('drawer');
  document.getElementById('drawer-kicker').textContent = kicker;
  document.getElementById('drawer-title').textContent = title;
  document.getElementById('drawer-body').innerHTML = html;
  d.hidden = false;
  const focusable = d.querySelector('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
  if (focusable) focusable.focus();
}
export function closeDrawer() {
  document.getElementById('drawer').hidden = true;
}

export function metricDrawer(m) {
  const c = m.check || {};
  const src = m.source || {};
  const html = `
    <div class="prov">
      <div class="item"><div class="k">valor</div><div class="v">${esc(m.display ?? m.value)}</div></div>
      <div class="item"><div class="k">check</div><div class="v">${esc(c.code || 'SIN CHECK')} · ${esc(c.status || '—')}</div><p>${esc(c.detail || '')}</p></div>
      <div class="item"><div class="k">fuente</div><div class="v">${esc(src.kind || '—')} · ${esc(src.ref || '')}</div></div>
      ${m.detail ? `<div class="item"><div class="k">detalle</div><p>${esc(m.detail)}</p></div>` : ''}
      ${c.artifact ? `<div class="item"><div class="k">artefacto</div><div class="v">${esc(c.artifact)}</div><div class="v">sha256 ${esc(c.sha256 || 'no calculado')}</div></div>` : ''}
      <div class="item"><div class="k">lectura</div><p>Este número se proyecta desde la BD en modo <code>readOnly</code> + <code>query_only</code>. No es una opinión de la UI: si no hay check asociado se dice SIN CHECK en vez de inventarlo.</p></div>
      <div class="item"><div class="k">qué hago si está mal</div><p>Abre el artefacto y el check. Si el check no coincide, no publiques: corrige la fuente por la puerta o declara la deuda. No normalices el valor para que pase.</p></div>
    </div>${renderMetricExamples(m)}`;
  openDrawer({ kicker: 'procedencia del número', title: m.label || m.id, html });
}

export function nodeDrawer(n, edges = []) {
  const html = `
    <div class="prov">
      <div class="item"><div class="k">id</div><div class="v">${esc(n.id)}</div></div>
      <div class="item"><div class="k">capa / tipo</div><div class="v">${esc(n.layer)} · ${esc(n.kind)}</div></div>
      <div class="item"><div class="k">detalle</div><p>${esc(n.detail || 'sin descripción en la fuente')}</p></div>
      ${n.ref ? `<div class="item"><div class="k">referencia</div><div class="v">${esc(n.ref)}</div></div>` : ''}
      <div class="item"><div class="k">aristas (${edges.length})</div><div class="v">${edges.slice(0, 20).map((e) => `${esc(e.type)} → ${esc(e.source === n.id ? e.target : e.source)}`).join('<br>') || 'sin aristas'}</div></div>
    </div>`;
  openDrawer({ kicker: 'nodo del grafo', title: n.label || n.id, html });
}

let toastTimer = null;
export function toast(msg, bad = false) {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.className = `toast on${bad ? ' bad' : ''}`;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { t.className = 'toast'; }, 3200);
}

export async function copyText(t) {
  try {
    await navigator.clipboard.writeText(t);
    toast('Copiado al portapapeles');
  } catch {
    toast('No se pudo copiar; selecciona el texto', true);
  }
}

export function colorFor(node) {
  if (node.layer === 'process') return 'var(--cyan)';
  if (node.layer === 'decision') return 'var(--violet)';
  if (node.layer === 'reference') return 'var(--muted-2)';
  switch (node.kind) {
    case 'rol': return 'var(--amber)';
    case 'humano': return 'var(--green)';
    case 'entidad_externa': return 'var(--red)';
    default: return 'var(--ink-2)';
  }
}

export function statusClass(s) {
  if (s === 'green' || s === 'VERDE' || s === 'CONFORME') return 'green';
  if (s === 'red' || s === 'ROJO') return 'red';
  if (s === 'gap') return 'amber';
  return '';
}
