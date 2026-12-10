// TGD · timeline.mjs — estela SVG de la cadena, rechazos e incidentes.
// Escala temporal real; cada marca conserva su id y su fuente.
import { esc, shortDate } from './ui.mjs';

function tOf(ts) {
  if (!ts) return null;
  const d = new Date(String(ts).includes('T') ? ts : `${String(ts).replace(' ', 'T')}Z`);
  return Number.isNaN(d.getTime()) ? null : d.getTime();
}

export function renderTimeline(el, { chain = [], rejects = [], incidents = [] } = {}, onSelect = () => {}) {
  const changes = (chain || []).slice().sort((a, b) => a.id - b.id);
  const rs = rejects || [];
  const ins = incidents || [];
  const times = [
    ...changes.map((c) => tOf(c.ts)),
    ...rs.map((r) => tOf(r.ts)),
    ...ins.map((i) => tOf(i.ts_inicio || i.ts_fin)),
  ].filter((x) => x !== null);
  const min = times.length ? Math.min(...times) : Date.now() - 86400000;
  const max = times.length ? Math.max(...times) : Date.now();
  const span = Math.max(1, max - min);
  const W = 1000; const H = 62;
  const x = (t) => (t === null ? 0 : 12 + ((t - min) / span) * (W - 24));
  const marks = [];
  for (const c of changes) {
    const t = tOf(c.ts);
    if (t === null) continue;
    const xx = x(t);
    const abort = c.estado === 'abortado';
    marks.push(`<g class="tl-mark" data-kind="changeset" data-id="${c.id}" data-testid="stele-mark" tabindex="0" role="button" aria-label="Cambio ${c.id}: ${esc((c.motivo || '').slice(0, 80))}">
      <title>#${c.id} · ${esc(c.estado)} · ${esc(shortDate(c.ts))}</title>
      <line x1="${xx.toFixed(2)}" x2="${xx.toFixed(2)}" y1="${abort ? 34 : 30}" y2="${abort ? 50 : 46}" stroke="${abort ? '#dc6e64' : '#7fd4d6'}" stroke-width="${abort ? 1.6 : 1}" opacity="${abort ? 0.95 : 0.8}"/>
      <rect x="${(xx - 1.6).toFixed(2)}" y="${abort ? 31 : 27}" width="3.2" height="3.2" fill="${abort ? '#dc6e64' : '#7fd4d6'}"/>
    </g>`);
  }
  for (const r of rs) {
    const t = tOf(r.ts);
    if (t === null) continue;
    const xx = x(t);
    marks.push(`<g class="tl-mark" data-kind="reject" data-id="${r.id}" data-testid="stele-mark" tabindex="0" role="button" aria-label="Rechazo ${esc(r.code)}">
      <title>rechazo #${r.id} · ${esc(r.code)} · ${esc(shortDate(r.ts))}</title>
      <path d="M ${xx.toFixed(2)} 43 l 3.4 3.4 l -3.4 3.4 l -3.4 -3.4 z" fill="#e6b45a" opacity="0.92"/>
    </g>`);
  }
  for (const i of ins) {
    const t = tOf(i.ts_inicio || i.ts_fin);
    if (t === null) continue;
    const xx = x(t);
    marks.push(`<g class="tl-mark" data-kind="incident" data-id="${esc(i.finding_id)}" data-testid="stele-mark" tabindex="0" role="button" aria-label="Incidente ${esc(i.finding_id)}">
      <title>${esc(i.finding_id)} · ${esc(i.tipo)} · fase ${esc(i.fase)}</title>
      <circle cx="${xx.toFixed(2)}" cy="12" r="2.6" fill="#b496dc" opacity="0.92"/>
    </g>`);
  }
  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="group" aria-label="Estela temporal de ${changes.length} cambios, ${rs.length} rechazos y ${ins.length} incidentes">
    <line x1="0" y1="55" x2="${W}" y2="55" stroke="rgba(120,130,145,.35)" stroke-width="1"/>
    <line x1="0" y1="20" x2="${W}" y2="20" stroke="rgba(120,130,145,.12)" stroke-width="1" stroke-dasharray="2 4"/>
    ${marks.join('')}
  </svg>
  <div class="timeline-axis" style="display:flex;justify-content:space-between;font-family:var(--mono);font-size:9px;color:var(--muted-2);margin-top:-2px">
    <span>${esc(shortDate(new Date(min).toISOString()))}</span>
    <span>${changes.length} cambios · ${rs.length} rechazos · ${ins.length} incidentes</span>
    <span>${esc(shortDate(new Date(max).toISOString()))}</span>
  </div>`;
  const fire = (node) => {
    const kind = node.dataset.kind; const id = node.dataset.id;
    if (!kind) return;
    if (kind === 'changeset') onSelect({ kind, id: Number(id), data: changes.find((c) => String(c.id) === String(id)) });
    else if (kind === 'reject') onSelect({ kind, id: Number(id), data: rs.find((r) => String(r.id) === String(id)) });
    else onSelect({ kind, id, data: ins.find((i) => String(i.finding_id) === String(id)) });
  };
  el.querySelectorAll('.tl-mark').forEach((g) => {
    g.addEventListener('click', () => fire(g));
    g.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); fire(g); } });
  });
}
