// TGD · views/audit.mjs — superficie de auditoría: números con check e incidentes.
import { api } from '../api.mjs';
import { esc, fmtInt, shortHash, shortDate, badge, checkChip, metricDrawer, openDrawer, empty, toast } from '../ui.mjs';
import { census, unknownTerms, GLOSSARY } from '../glossary.mjs';
import { explainCode } from '../help.mjs';
import { codeCensus, decorateHelp } from '../help.mjs';

let state = { selected: null, detail: null, negatives: null, constitution: null, reveal: 0 };

export function render(ctx) {
  const s = ctx.snapshot;
  if (!s?.ok) return `<div class="page"><div class="empty">Sin BD para ${esc(ctx.scope)}.</div></div>`;
  const incidents = ctx.incidents.filter((i) => i.antes || i.despues || i.n_razon > 0).slice(0, 80);
  return `
  <div class="page">
    <div class="page-head">
      <div>
        <p class="eyebrow">auditoría · ${esc(ctx.scope)}</p>
        <h1 class="h-serif h-xl">Cada número con su check</h1>
        <p class="lead">La UI no opina: muestra el valor, el check que lo sostiene y el sha del artefacto. Los incidentes se reconstruyen desde <code>audit_findings</code> y su razonamiento, no desde una narrativa.</p>
      </div>
      <span class="spacer"></span>
      <div class="row wrap">${badge(`${ctx.metrics.length} métricas`, 'cyan')}${badge(`${incidents.length} reconstruibles visibles · ${fmtInt(ctx.incidentsMeta?.total || 0)} en BD`, 'violet')}<button type="button" class="chip-btn" id="jump-incidents">ir a incidentes ↓</button></div>
    </div>

    <div class="howto" role="note" aria-label="Cómo se usa la auditoría">
      <span class="howto-step"><b>1</b> clic en una métrica: abre su check y su procedencia</span>
      <span class="howto-arrow" aria-hidden="true">→</span>
      <span class="howto-step"><b>2</b> elige un incidente de la lista: el expediente se abre a la derecha</span>
      <span class="howto-arrow" aria-hidden="true">→</span>
      <span class="howto-step"><b>3</b> <strong>ver pasos 1 a 1</strong> reconstruye el razonamiento registrado</span>
    </div>

    <div class="metric-grid" id="metric-grid">
      ${ctx.metrics.map((m) => `<button type="button" class="card metric" data-metric="${esc(m.id)}" style="text-align:left">
        <div class="k">${esc(m.label)}</div>
        <div class="v ${String(m.display).length > 12 ? 'mono' : ''}">${esc(m.display ?? m.value)}</div>
        <div class="foot">${checkChip(m)}</div>
      </button>`).join('') || empty('sin métricas')}
    </div>

    <section class="section" id="incidents-section">
      <div class="section-head">
        <h2>Incidentes reconstruibles</h2><span class="line"></span>
        <span class="mono-s dim">un expediente a la vez · la lista queda a la izquierda</span>
        <button type="button" class="chip-btn" id="inc-three" title="Abre los 3 incidentes con razonamiento registrado como un recorrido: tira de casos, anterior/siguiente y expediente visible">recorrer 3 casos</button>
      </div>
      <p class="section-note" id="incidents-help">Cada caso conserva <strong>antes/después</strong>, la sesión, el comando y el hash. Elige uno; el detalle no sustituye la lista, la acompaña. <strong>Recorrer 3 casos</strong> deja los tres a la vista y permite pasar de uno a otro sin perder el expediente. Ventana honesta: se muestran ${fmtInt(incidents.length)} reconstruibles de ${fmtInt(ctx.incidentsMeta?.total || 0)} hallazgos en la BD; el último registrado es <code>${esc(ctx.incidentsMeta?.ultimo || '—')}</code> — si un cambio no aparece, aún no tiene hallazgo: el cotejo del proceso lo marca antes de seguir.</p>
      <div class="inc-tour" id="inc-tour" hidden></div>
      <div class="incident-grid">
        <div class="incident-list" id="incident-list">
          ${incidents.map((i, idx) => `<button type="button" class="incident-item ${idx === 0 ? 'is-on' : ''}" data-inc="${esc(i.finding_id)}" data-razon="${esc(i.n_razon)}">
            <div class="top"><span class="fid">${esc(i.finding_id)}</span><span class="badge ${i.tipo === 'ataque' ? 'red' : (i.tipo === 'test' ? 'cyan' : '')}">${esc(i.tipo)}</span><span class="mono-s dim">fase ${esc(i.fase)}</span></div>
            <div class="obj">${esc(i.objetivo)}</div>
            <div class="meta">${esc(shortDate(i.ts_inicio || ''))} · ${esc(i.veredicto || i.resultado || '—')} · ${esc(i.n_razon)} razonamientos</div>
          </button>`).join('') || empty('sin incidentes con evidencia')}
        </div>
        <div class="incident-detail" id="incident-detail"><div class="skeleton">selecciona un incidente…</div></div>
      </div>
    </section>

    <section class="section" id="neg-section" data-testid="neg-section">
      <div class="section-head"><h2>Negativas que disparan</h2><span class="line"></span><span class="mono-s dim">preflight · broker · abortos</span></div>
      <p class="small muted" style="margin-bottom:8px">Antes se decía “el no que dispara”. En simple: <strong>una negativa es una puerta que se cierra con razón</strong>. Si el código no dispara, el cambio entraría sin evidencia. Cada fila enlaza su <a href="#/registry">definición y contrato</a> y su <a href="#/session">evento real de rechazo</a>; selecciona una fila para ver el detalle.</p>
      <div class="table-wrap" style="max-height:360px"><table><thead><tr><th>fuente</th><th>código</th><th class="r">firing</th><th>último</th><th>muestra</th></tr></thead><tbody id="neg-rows"><tr><td colspan="5" class="skeleton">cargando negativas…</td></tr></tbody></table></div>
    </section>

    <section class="section" id="glossary-section">
      <div class="section-head"><h2>Glosario vivo</h2><span class="line"></span><span class="check-chip" id="glossary-census">censo —</span><span class="check-chip" id="code-census" data-testid="code-census">códigos —</span><span class="check-chip" id="help-census" data-testid="help-census">ayuda —</span></div>
      <div class="grid grid-2">
        <div class="card flat"><h3>Cobertura</h3><p class="small muted" style="margin-top:6px" id="glossary-summary" data-no-code data-no-glossary>Censo en curso: contando los términos técnicos renderizados y sus entradas; el número llega en un momento (esta tarjeta nunca queda en blanco sin decirlo).</p><p class="mono-s dim" id="glossary-missing" style="margin-top:8px" data-no-code data-no-glossary></p><p class="mono-s dim" id="code-missing" style="margin-top:8px" data-no-code data-no-glossary></p></div>
        <div class="card flat"><h3>Regla</h3><p class="small muted" style="margin-top:6px">Todo término técnico renderizado debe tener entrada. Si aparece uno nuevo sin glosario, se marca aquí; no se oculta. La negativa se prueba inyectando un término desconocido.</p><p class="mono-s dim" style="margin-top:8px">check: H-D4 · H-UX1 códigos traducidos · H-UX5 ayuda con qué/por qué/qué hago</p></div>
      </div>
    </section>

    <section class="section" id="glossary-full" data-testid="glossary-full">
      <div class="section-head"><h2>Glosario completo y seleccionable</h2><span class="line"></span><span class="mono-s dim" id="glossary-count">— términos</span></div>
      <p class="small muted" style="margin-bottom:8px">Busca un término y selecciónalo para ver su definición, un ejemplo y el enlace al check o artefacto que lo sostiene.</p>
      <div class="grid grid-2">
        <div>
          <div class="search"><span class="dim" aria-hidden="true">⌕</span><input id="glossary-search" type="search" placeholder="buscar término…" aria-label="Buscar en el glosario"></div>
          <div id="glossary-list" class="glossary-list" data-testid="glossary-list" style="margin-top:8px;max-height:320px;overflow:auto"></div>
        </div>
        <div class="card flat" id="glossary-detail" data-testid="glossary-detail"><p class="small muted">Selecciona un término de la lista.</p></div>
      </div>
    </section>

    <section class="section" id="reasoning-section" data-testid="reasoning-section">
      <div class="section-head"><h2>Razonamiento de cada prueba</h2><span class="line"></span><span class="mono-s dim" id="reasoning-count">—</span></div>
      <p class="small muted" style="margin-bottom:8px">Un proof sin pasos de razonamiento se explica: o la prueba no los produjo, o la fuente no los expone. “Baterías sin datos” significa que no hay una medición enlazada; no es un verde. <a href="#/session">ver eventos y checks en vivo</a> · <a href="#/audit">volver a esta vista</a>.</p>
      <div id="reasoning-list" class="reasoning-list"></div>
      <div id="proof-reasoning-list" data-testid="proof-reasoning-list" style="margin-top:10px"></div>
    </section>

    <section class="section" id="needs-section" data-testid="needs-state">
      <div class="section-head"><h2>Necesidades y decisiones · ciclo propio</h2><span class="line"></span><span class="mono-s dim" id="needs-state-censo">—</span></div>
      <p class="small muted" style="margin-bottom:10px">Una sola lista, con una sola fuente: registros gobernados (changesets, decisiones, tareas y evidencia) más el outbox. <strong>Abierta</strong> = detectada, priorizada o estudiada-viable <strong>sin gobernar</strong>. Cuando se gobierna y se verifica, sale de abiertas y pasa al historial como <strong>abordada</strong>, con sha y changeset. Así una misma necesidad no aparece dos veces.</p>
      <div class="grid grid-3" id="needs-state-grid"><div class="skeleton">leyendo estado…</div></div>
      <div class="row wrap" style="margin-top:10px"><button type="button" class="btn primary" id="needs-save">guardar prioridad como propuesta</button><button type="button" class="chip-btn" id="needs-next-session">enviar seleccionadas a la próxima sesión</button><span class="hint" id="needs-state"></span></div>
      <p class="tiny dim" style="margin-top:6px">Nota de observación: las tarjetas abiertas permiten priorizar y marcar “va a la próxima sesión”; eso crea una propuesta con sha, no instala nada. Las abordadas solo se consultan. Las archivadas explican por qué no se persiguieron; ninguna se cuenta como trabajo pendiente.</p>
    </section>

    <details class="sess-audit" id="proposals-section" data-testid="proposals-section" style="margin-top:10px">
      <summary>Tabla de propuestas · campos declarados, sin inferencia</summary>
      <p class="tiny dim" style="margin-top:6px">Cada columna sale del JSON de la propuesta o del sha recalculado. Si el campo no existe, se dice <b>sin dato declarado</b>; nunca se inventa.</p>
      <table class="prop-table" style="width:100%;font-size:12px;margin-top:8px">
        <thead><tr><th>sección</th><th>beneficio</th><th>elementos afectados</th><th>complejidad</th><th>premisas</th><th>condición</th><th>sha</th><th>fecha</th><th>etapa</th></tr></thead>
        <tbody id="proposals-rows"><tr><td colspan="9">leyendo propuestas…</td></tr></tbody>
      </table>
      <div id="proposals-pager" class="row" style="margin-top:6px"></div>
    </details>

    <section class="section" id="dataset-section" data-testid="dataset-section">
      <div class="section-head"><h2>Dataset para entrenamiento · salud y exportación</h2><span class="line"></span><span class="mono-s dim" id="dataset-state">consultando salud…</span></div>
      <p class="small muted" style="margin-bottom:8px">La data que ya produce entrenamiento (specs con su resultado, razonamiento tipado, recibos del juez, rechazos codificados, propuestas de patrones) medida antes de usarla: cada fuente declara filas y ruido; lo ruidoso se excluye de la exportación, nunca se rellena. Uso interno: las specs contienen textos del proyecto.</p>
      <div class="grid grid-2">
        <div class="card flat"><h3>Salud por fuente</h3><div id="dataset-health" class="tiny dim">cargando salud del dataset…</div></div>
        <div class="card flat"><h3>Cómo se conecta para entrenar</h3><div id="dataset-links" class="tiny dim">…</div>
          <div class="row" style="margin-top:10px"><label class="tiny dim">formato <select id="dataset-formato" aria-label="formato de exportación"><option value="jsonl">JSONL</option><option value="csv">CSV</option><option value="json">JSON</option></select></label><button type="button" class="chip-btn" id="dataset-export">exportar dataset depurado (nueva versión)</button><span class="mono-s dim" id="dataset-export-state"></span></div>
          <p class="tiny dim" style="margin-top:6px">Exportar escribe <code>estado/DATASET_vN</code> con manifiesto y sha por archivo (specs deduplicadas por sha). Cargarlo en un entrenamiento es decisión aparte, fuera de esta vista.</p></div>
      </div>
    </section>

    <section class="section">
      <div class="section-head"><h2>La ley vigente y las que se citan</h2><span class="line"></span><span class="mono-s dim" id="const-sha">—</span></div>
      <div class="constitution"><pre id="const-text">cargando bloque invariante…</pre></div>
      <div id="const-cited" class="tiny dim" style="margin-top:6px">leyes citadas en decisiones/negativas recientes: consultando…</div>
    </section>
  </div>`;
}

export function mount(host, ctx) {
  const detail = host.querySelector('#incident-detail');
  const tourEl = host.querySelector('#inc-tour');
  const selected = { id: null };
  const tour = { ids: [], index: -1, active: false, picks: [] };

  host.querySelectorAll('[data-metric]').forEach((b) => b.addEventListener('click', () => {
    const m = ctx.metrics.find((x) => x.id === b.dataset.metric);
    if (m) metricDrawer(m);
  }));

  function paintIncident(d) {
    if (!d?.ok) { detail.innerHTML = `<div class="errbox">${esc(d?.error || 'sin detalle')}</div>`; return; }
    const f = d.finding;
    const steps = d.reasoning || [];
    const before = f.antes ? (() => { try { return JSON.stringify(JSON.parse(f.antes), null, 2); } catch { return f.antes; } })() : null;
    const after = f.despues ? (() => { try { return JSON.stringify(JSON.parse(f.despues), null, 2); } catch { return f.despues; } })() : null;
    const pos = tour.ids.indexOf(f.finding_id);
    const tourNav = (tour.active && pos >= 0) ? `<div class="inc-tour-nav" data-testid="tour-nav">
      <span class="mono-s dim">recorrido · caso ${pos + 1} de ${tour.ids.length}</span>
      <div class="row">
        <button type="button" class="chip-btn" data-tour-prev ${pos <= 0 ? 'disabled' : ''}>← anterior</button>
        <button type="button" class="chip-btn" data-tour-next ${pos >= tour.ids.length - 1 ? 'disabled' : ''}>siguiente →</button>
      </div>
    </div>` : '';
    detail.innerHTML = `
      ${tourNav}
      <p class="eyebrow">${esc(f.tipo)} · fase ${esc(f.fase)}</p>
      <h2 style="margin-top:5px">${esc(f.objetivo)}</h2>
      <p class="small muted" style="margin-top:8px">${esc(f.hipotesis || '')}</p>
      <p class="incident-hint">Qué mirar: el <strong>antes</strong> y el <strong>después</strong> son el estado registrado; el <strong>razonamiento</strong> son los pasos que ya existen en <code>audit_reasoning</code>. Esta vista no inventa pasos: los ordena y los revela.</p>
      <div class="kv">
        <dt>sesión</dt><dd class="mono">${esc(f.session_id)} · ${esc(f.rol_emisor || '—')}</dd>
        <dt>comando</dt><dd class="mono wrap">${esc(f.comando)}</dd>
        <dt>salida sha</dt><dd class="mono">${esc(f.salida_hash)}</dd>
        <dt>resultado</dt><dd>${esc(f.veredicto || f.resultado)}</dd>
      </div>
      <div class="beforeafter">
        <div><p class="eyebrow">antes</p><div class="code-block">${esc(before || 'sin registro')}</div></div>
        <div><p class="eyebrow">después</p><div class="code-block">${esc(after || 'sin registro')}</div></div>
      </div>
      <div class="hr"></div>
      ${steps.length ? `<div class="row" style="justify-content:space-between"><p class="eyebrow" style="margin:0">razonamiento (${steps.length})</p><span class="mono-s dim" id="inc-progress">0/${steps.length}</span><button type="button" class="chip-btn" id="inc-reveal">ver pasos 1 a 1</button></div>
      <p class="tiny dim" style="margin:4px 0 8px">Los pasos ya están registrados; el botón solo los revela en orden para reconstruir la decisión.</p>` : `<p class="eyebrow">razonamiento (0)</p>`}
      <ol class="steps" id="inc-steps">${steps.map((r) => `<li><span class="n">${esc(r.paso)}</span><div><div class="tp">${esc(r.tipo_paso)}</div><div class="c">${esc(r.contenido)}</div>${r.referencia ? `<div class="mono-s dim">ref: ${esc(r.referencia)}</div>` : ''}</div></li>`).join('') || '<li class="dim">sin razonamiento registrado</li>'}</ol>`;
    const reveal = detail.querySelector('#inc-reveal');
    const progress = detail.querySelector('#inc-progress');
    if (reveal) reveal.addEventListener('click', () => {
      const lis = [...detail.querySelectorAll('#inc-steps li')];
      if (reveal.dataset.done === '1') {
        lis.forEach((li) => { li.style.opacity = '1'; });
        if (progress) progress.textContent = `${lis.length}/${lis.length}`;
        return;
      }
      lis.forEach((li) => { li.style.opacity = '0.15'; });
      let i = 0;
      reveal.disabled = true;
      const t = setInterval(() => {
        if (i >= lis.length) {
          clearInterval(t); reveal.textContent = 'pasos visibles'; reveal.dataset.done = '1'; reveal.disabled = false;
          if (progress) progress.textContent = `${lis.length}/${lis.length}`;
          return;
        }
        lis[i].style.opacity = '1'; lis[i].scrollIntoView({ block: 'nearest' }); i += 1;
        if (progress) progress.textContent = `${i}/${lis.length}`;
      }, 240);
    });
  }

  const renderTour = () => {
    if (!tour.active || !tour.picks.length) { tourEl.hidden = true; return; }
    tourEl.hidden = false;
    tourEl.innerHTML = `<div class="inc-tour-head">
      <p class="eyebrow">recorrido · ${tour.picks.length} casos con razonamiento</p>
      <span class="mono-s dim">${tour.index >= 0 ? `caso ${tour.index + 1} de ${tour.picks.length}` : 'elige un caso'}</span>
    </div>
    <div class="inc-tour-list">${tour.picks.map((p, i) => `<button type="button" class="inc-tour-chip ${i === tour.index ? 'is-on' : ''}" data-tour-id="${esc(p.id)}">
      <span class="mono-s dim">${i + 1}</span><span>${esc(p.title)}</span>
    </button>`).join('')}</div>
    <p class="tiny dim">Los tres quedan marcados en la lista. Dentro del expediente tienes <strong>anterior</strong> y <strong>siguiente</strong>; el detalle cambia, la lista no.</p>`;
    tourEl.querySelectorAll('[data-tour-id]').forEach((b) => b.addEventListener('click', () => select(b.dataset.tourId)));
  };

  const markTourButtons = () => {
    const picks = [...host.querySelectorAll('[data-inc]')].filter((b) => Number(b.dataset.razon) > 0).slice(0, 3);
    picks.forEach((b, i) => {
      b.classList.add('is-tour');
      if (!b.querySelector('.tour-mark')) {
        const s = document.createElement('span');
        s.className = 'badge amber tour-mark';
        s.textContent = `recorrido ${i + 1}`;
        b.querySelector('.top')?.appendChild(s);
      }
    });
  };

  const select = async (id) => {
    selected.id = id;
    host.querySelectorAll('[data-inc]').forEach((b) => b.classList.toggle('is-on', b.dataset.inc === id));
    if (tour.active) { tour.index = tour.ids.indexOf(id); renderTour(); }
    detail.innerHTML = '<div class="skeleton">leyendo expediente…</div>';
    try {
      const d = await api.incident(ctx.scope, id);
      paintIncident(d);
      const prev = detail.querySelector('[data-tour-prev]');
      const next = detail.querySelector('[data-tour-next]');
      if (prev) prev.addEventListener('click', () => select(tour.ids[tour.index - 1]));
      if (next) next.addEventListener('click', () => select(tour.ids[tour.index + 1]));
    } catch (e) { detail.innerHTML = `<div class="errbox">${esc(e.code || e.message)}</div>`; }
  };
  host.querySelectorAll('[data-inc]').forEach((b) => b.addEventListener('click', () => select(b.dataset.inc)));
  const rich = [...host.querySelectorAll('[data-inc]')].filter((b) => Number(b.dataset.razon) > 0);
  if (rich.length) select(rich[0].dataset.inc);
  else {
    const first = host.querySelector('[data-inc]');
    if (first) select(first.dataset.inc);
  }
  const _q = new URLSearchParams((location.hash.split('?')[1] || ''));
  const _incP = _q.get('incidente');
  if (_incP) { select(_incP); host.querySelector('#incidents-section')?.scrollIntoView({ block: 'start' }); }
  const _metP = _q.get('metrica');
  if (_metP) { const _m = (ctx.metrics || []).find((x) => x.id === _metP); if (_m) { metricDrawer(_m); host.querySelector('#metric-grid')?.scrollIntoView({ block: 'start' }); } }
  const _negP = _q.get('negativa');
  if (_negP) { host.querySelector('#neg-section')?.scrollIntoView({ block: 'start' }); }
  host.querySelector('#jump-incidents')?.addEventListener('click', () => {
    host.querySelector('#incidents-section')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
  host.querySelector('#inc-three')?.addEventListener('click', () => {
    const picks = rich.slice(0, 3).map((b) => ({
      id: b.dataset.inc,
      title: (b.querySelector('.obj')?.textContent || b.dataset.inc).trim().slice(0, 90),
    }));
    if (!picks.length) { toast('No hay incidentes con razonamiento registrado', true); return; }
    tour.picks = picks;
    tour.ids = picks.map((p) => p.id);
    tour.active = true;
    tour.index = 0;
    markTourButtons();
    renderTour();
    select(picks[0].id);
    toast(picks.length === 3
      ? '3 casos a la vista: usa los chips o anterior/siguiente'
      : `${picks.length} caso(s) con razonamiento; no hay más para el recorrido de 3`);
  });

  api.negatives(ctx.scope).then((r) => {
    const el = host.querySelector('#neg-rows');
    if (!el) return;
    el.innerHTML = r.items.slice(0, 24).map((n) => `<tr>
      <td class="mono-s dim">${esc(n.source || '—')}</td>
      <td class="mono">${esc(n.code)}</td><td class="r mono">${fmtInt(n.n)}</td>
      <td class="mono-s dim">${esc(shortDate(n.last_ts))}</td>
      <td class="small dim trunc" title="${esc(n.sample || '')}">${esc(n.sample || '')}</td></tr>`).join('') || `<tr><td colspan="5" class="dim">sin negativas registradas</td></tr>`;
  }).catch(() => { const el = host.querySelector('#neg-rows'); if (el) el.innerHTML = '<tr><td colspan="5" class="dim">no disponible</td></tr>'; });

  api.constitution().then((c) => {
    if (!c.ok) return;
    const sh = host.querySelector('#const-sha'); const tx = host.querySelector('#const-text');
    if (sh) sh.textContent = `sha256 ${shortHash(c.sha256, 16)}`;
    if (tx) tx.textContent = c.text;
  }).catch(() => { const tx = host.querySelector('#const-text'); if (tx) tx.textContent = 'bloque invariante no disponible'; });
  // Leyes citadas de verdad en la ventana reciente (no solo la invariante):
  // ADR/PDR que aparecen en decisiones y negativas de los ultimos eventos.
  api.get('/api/session', { scope: ctx.scope, limit: 600 }).then((s) => {
    const el = host.querySelector('#const-cited');
    if (!el) return;
    const counts = new Map();
    for (const e of s.events || []) {
      if (e.kind !== 'decision' && e.kind !== 'negative') continue;
      for (const r of `${e.title || ''} ${e.detail || ''}`.match(/\b(ADR|PDR)-\d{3,4}\b/g) || []) counts.set(r, (counts.get(r) || 0) + 1);
    }
    const top = [...counts.entries()].sort((a, b) => b[1] - a[1]).slice(0, 8);
    el.innerHTML = top.length
      ? `leyes citadas en decisiones/negativas recientes (ultimos 600 eventos): ` + top.map(([r, n]) => `<a href="#/atlas?nodo=${esc(r)}">${esc(r)}</a> (${n})`).join(' · ')
      : 'leyes citadas en eventos recientes: ninguna citada en la ventana cargada; el bloque invariante de arriba sigue siendo la ley vigente completa';
  }).catch(() => { const el = host.querySelector('#const-cited'); if (el) el.textContent = 'leyes citadas: sin dato de eventos recientes'; });

  const paintGlossary = () => {
    const c = census(host);
    const miss = unknownTerms(host);
    window.__TGD_GLOSSARY_CENSUS__ = c;
    window.__TGD_GLOSSARY_MISSING__ = miss;
    const chip = host.querySelector('#glossary-census');
    if (chip) { chip.textContent = `cobertura ${Math.round(c.coverage * 100)}% · ${c.wrapped}/${c.total}`; chip.className = `check-chip ${c.coverage >= 0.99 ? 'green' : 'red'}`; }
    const sum = host.querySelector('#glossary-summary');
    if (sum) sum.textContent = `Términos conocidos renderizados: ${c.wrapped}/${c.total}. ${miss.length ? `Nuevos sin entrada: ${miss.join(', ')}.` : 'Ningún término nuevo sin entrada.'}`;
    const m = host.querySelector('#glossary-missing');
    if (m) m.textContent = miss.length ? `marcados (${miss.length}): ${miss.slice(0, 20).join(' · ')}${miss.length > 20 ? ' …' : ''}` : 'sin términos huérfanos';
    const cc = window.__TGD_CODE_CENSUS__;
    const codeChip = host.querySelector('#code-census');
    if (cc && codeChip) {
      codeChip.textContent = `códigos ${cc.wrapped}/${cc.total}${cc.unknown?.length ? ` · sin explicar ${cc.unknown.length}` : ''}`;
      codeChip.className = `check-chip ${cc.ok ? 'green' : 'red'}`;
      const cm = host.querySelector('#code-missing');
      if (cm) cm.textContent = cc.unknown?.length ? `sin explicar (${cc.unknown.length}): ${cc.unknown.slice(0, 20).join(' · ')}` : 'todos los códigos tienen traducción';
    }
    const hc = window.__TGD_HELP_CENSUS__;
    const helpChip = host.querySelector('#help-census');
    if (hc && helpChip) {
      helpChip.textContent = `ayuda ${hc.covered}/${hc.total}${hc.incomplete ? ` · incompletos ${hc.incomplete}` : ''}`;
      helpChip.className = `check-chip ${hc.ok ? 'green' : 'red'}`;
    }
  };
  paintGlossary();
  window.addEventListener('tgd:annotated', paintGlossary);

  host.querySelector('#needs-next-session')?.addEventListener('click', async () => {
    const st = host.querySelector('#needs-state');
    const needs = [...host.querySelectorAll('[data-next-need]')].filter((x) => x.checked).map((x) => {
      const id = x.dataset.nextNeed;
      const prio = host.querySelector(`[data-prio="${id}"]`)?.value;
      const card = x.closest('[data-open-need]');
      return { id, title: card?.querySelector('strong')?.textContent || id, priority: Number(prio) || 1 };
    });
    if (!needs.length) { st.textContent = 'marca al menos una necesidad'; return; }
    st.textContent = 'generando propuesta para la próxima sesión…';
    try {
      const r = await api.post('/api/needs/next-session', { needs });
      st.innerHTML = `<span class="receipt">propuesta ${esc(r.sha256.slice(0, 12))}… · plan ${esc(r.plan)} · ${esc(needs.length)} necesidad(es) seleccionadas</span>`;
      toast('Plan de próxima sesión propuesto; no se instaló nada');
    } catch (e) { st.textContent = e.code || e.message; }
  });

  host.querySelector('#needs-save')?.addEventListener('click', async () => {
    const priorities = {};
    host.querySelectorAll('[data-prio]').forEach((s) => { priorities[s.dataset.prio] = Number(s.value); });
    const st = host.querySelector('#needs-state');
    st.textContent = 'guardando propuesta…';
    try {
      const r = await api.post('/api/needs/prioritize', { priorities });
      st.textContent = `propuesta ${r.sha256.slice(0, 12)}… · ${r.archivo}`;
    } catch (e) { st.textContent = `${e.code || e.message}`; }
  });

  // H-L8 · glosario completo y seleccionable
  const terms = Object.keys(GLOSSARY).sort((a, b) => a.localeCompare(b));
  const gList = host.querySelector('#glossary-list');
  const gDetail = host.querySelector('#glossary-detail');
  const gSearch = host.querySelector('#glossary-search');
  const gCount = host.querySelector('#glossary-count');
  if (gCount) gCount.textContent = `${terms.length} términos`;
  const paintList = (q = '') => {
    const hits = terms.filter((t) => `${t} ${GLOSSARY[t].d}`.toLowerCase().includes(q.toLowerCase()));
    if (gList) gList.innerHTML = hits.map((t) => `<button type="button" class="glossary-item" data-term-select="${esc(t)}"><span class="mono">${esc(t)}</span><span class="tiny dim">${esc(String(GLOSSARY[t].d).slice(0, 60))}…</span></button>`).join('') || '<p class="tiny dim">sin términos para este filtro</p>';
  };
  const selectTerm = (t) => {
    if (!gDetail) return;
    const g = GLOSSARY[t]; const h = explainCode(t);
    gDetail.innerHTML = `<p class="eyebrow">${esc(t)}</p><h3>${esc(t)}</h3><p class="small">${esc(g.d)}</p>
      <p class="tiny dim"><strong>Ejemplo:</strong> ${esc(h?.what || g.d)}</p>
      <p class="tiny dim"><strong>Qué hago:</strong> ${esc(h?.fix || 'Revisa la fuente enlazada antes de decidir.')}</p>
      <p class="tiny dim"><a href="${esc(g.href || '#/audit')}">ver check / artefacto: ${esc(g.check || 'sin check')}</a></p>`;
  };
  paintList();
  gSearch?.addEventListener('input', () => paintList(gSearch.value));
  gList?.addEventListener('click', (ev) => {
    const b = ev.target.closest('[data-term-select]');
    if (b) selectTerm(b.dataset.termSelect);
  });

  // H-L9 · razonamiento y baterías sin datos (endpoint ligero, sin bloquear la lista)
  const reasoningCount = host.querySelector('#reasoning-count');
  const reasoningList = host.querySelector('#reasoning-list');
  if (reasoningList) reasoningList.innerHTML = `
    <div class="card flat"><p class="eyebrow">por prueba</p><p class="small muted">El gateway cuenta los pasos de <code>audit_reasoning</code> por hallazgo y los enlaza con su sha. Si un proof no tiene pasos, se dice y se enlaza el evento real; no se inventa razonamiento.</p>
      <p class="tiny dim"><a href="#/session">ver eventos reales y checks</a> · <a href="#/registry">ver contratos y checks</a></p></div>
    <div class="card flat"><p class="eyebrow">baterías sin datos</p><p class="small muted">Una batería sin datos no es un verde: significa que no hay medición enlazada con sha. Su tratamiento es no publicar el número y dejar la etiqueta “sin datos”. <a href="#/session">ver cómo se declara en la sesión</a>.</p></div>`;
  const proofList = host.querySelector('#proof-reasoning-list');
  if (proofList) {
    // Accionable (BATOPT): la unidad no es observar, es actuar sobre lo que
    // falta: tasa sin razonamiento visible y filtro por defecto a los SIN
    // pasos (antes se filtraban en silencio fuera de la vista).
    api.get('/api/reasoning', { scope: ctx.scope }).then((snap) => {
      const allF = snap.findings || [];
      const conP = allF.filter((e) => e.pasos?.length);
      const sinP = allF.filter((e) => !e.pasos?.length);
      if (reasoningCount) reasoningCount.textContent =
        `${fmtInt(conP.length)} con pasos ? ${fmtInt(sinP.length)} sin pasos de ${fmtInt(allF.length)}`
        + (allF.length ? ` (${Math.round(sinP.length / allF.length * 100)}% sin razonamiento registrado)` : '');
      let modoR = 'sin';
      const pintarProofs = () => {
        const lista = modoR === 'sin' ? sinP : modoR === 'con' ? conP : allF;
        const arts = lista.slice(0, 12).map((p) => {
          const steps = p.pasos || [];
          return `<article class="proof-row" data-proof="${esc(p.id)}">
        <div class="row" style="justify-content:space-between"><strong>${esc(String(p.title || p.id).slice(0, 90))}</strong><span class="mono-s dim">${esc(shortHash(p.sha || '', 12))}</span></div>
        ${steps.length
          ? `<ol class="flow-steps">${steps.map((s) => {
            let ref = null;
            try { const r = JSON.parse(s.referencia || '{}'); ref = r.changeset ? `#${r.changeset}` : (r.task_id || null); } catch { ref = null; }
            return `<li><span class="mono-s">paso ${esc(s.paso)} ? ${esc(s.tipo_paso || s.tipo)}</span> ? ${esc(String(s.contenido || '').slice(0, 120))} ${ref ? `<a href="#/session">${esc(ref)}</a>` : ''} <span class="mono-s dim">${esc(shortHash(s.sha256, 10))}</span></li>`;
          }).join('')}</ol>`
          : `<p class="tiny dim"><strong>Acci?n:</strong> este hallazgo no tiene pasos de razonamiento registrados; su comando y su salida con sha est?n en el evento real de Sesi?n. <a href="#/session">ver el evento y actuar ah?</a>.</p>`}
      </article>`;
        }).join('');
        proofList.innerHTML =
          `<div class="row" style="margin-bottom:8px">`
          + `<button type="button" class="chip-btn ${modoR === 'todas' ? 'is-on' : ''}" data-modo="todas">todas (${fmtInt(allF.length)})</button>`
          + `<button type="button" class="chip-btn ${modoR === 'sin' ? 'is-on' : ''}" data-modo="sin">sin pasos (${fmtInt(sinP.length)})</button>`
          + `<button type="button" class="chip-btn ${modoR === 'con' ? 'is-on' : ''}" data-modo="con">con pasos (${fmtInt(conP.length)})</button>`
          + `<span class="mono-s dim">${fmtInt(lista.length)} en este filtro${lista.length > 12 ? ' ? se muestran las 12 primeras; el resto sigue en la BD' : ''}</span></div>`
          + (arts || '<p class="tiny dim">sin elementos en este filtro</p>');
        proofList.querySelectorAll('[data-modo]').forEach((b) => b.addEventListener('click', () => { modoR = b.dataset.modo; pintarProofs(); }));
      };
      pintarProofs();
    }).catch(() => { proofList.innerHTML = '<p class="tiny dim">razonamiento no disponible; no se inventa.</p>'; });
  }

  const stateGrid = host.querySelector('#needs-state-grid');
  const stateCenso = host.querySelector('#needs-state-censo');
  if (stateGrid) {
    api.get('/api/needs/state', { scope: ctx.scope }).then((st) => {
      if (stateCenso) stateCenso.textContent = st.censo?.resta || 'censo no disponible';
      const cell = (title, items, render) => `<div class="card flat"><p class="eyebrow">${esc(title)} <span class="mono-s dim">${items.length}</span></p>${items.map(render).join('') || '<p class="tiny dim">—</p>'}</div>`;
      stateGrid.innerHTML = cell('Abiertas · editables', st.abiertas || [], (n) => `<article class="need-card" data-open-need="${esc(n.id)}">
        <div class="row" style="justify-content:space-between"><span class="mono-s dim">${esc(n.id)}</span><span class="badge amber">${esc(n.veredicto)}</span></div>
        <strong>${esc(n.title)}</strong><p class="small muted">${esc(n.problem || 'sin problema declarado en la fuente')}</p>
        <div class="kv"><dt>fuente</dt><dd class="mono">${esc(n.source || n.fuente || 'sin fuente declarada')}</dd><dt>coste</dt><dd class="mono">${esc(n.cost || '—')}</dd><dt>verificar</dt><dd>${esc(n.verify || '—')}</dd></div>
        <label class="need-priority">prioridad <select data-prio="${esc(n.id)}">${[1,2,3,4,5,6,7,8].map((p) => `<option value="${p}" ${p === n.prioridad ? 'selected' : ''}>${p}</option>`).join('')}</select></label>
        <label class="need-next"><input type="checkbox" data-next-need="${esc(n.id)}" ${n.accionable ? '' : 'disabled title="veredicto no viable/archivado; no accionable"'}> va a la próxima sesión${n.accionable ? (n.estudio_pendiente ? ' · como propuesta a estudiar' : '') : ' · bloqueado'}</label>
        <p class="tiny dim">${esc(n.nota || '')}</p>
      </article>`)
        + cell('Historial · abordadas', st.historial || [], (n) => `<article class="need-card is-verificada" data-done-need="${esc(n.id)}">
        <div class="row" style="justify-content:space-between"><span class="mono-s dim">${esc(n.id)}</span><span class="badge green">abordada</span></div>
        <strong>${esc(n.etiqueta)}</strong><p class="tiny dim">${esc(n.title)}</p>
        <p class="tiny dim">Fuente: decisiones + tareas + evidencia. Solo consulta: ya no se puede marcar como abierta.</p>
      </article>`)
        + cell('Archivadas con razón', st.archivadas || [], (n) => `<article class="need-card is-archivada" data-archived="${esc(n.id)}">
        <div class="row" style="justify-content:space-between"><span class="mono-s dim">${esc(n.id)}</span><span class="badge">${esc(n.estado)}</span></div>
        <strong>${esc(n.titulo || n.id)}</strong><p class="tiny dim"><b>Razón:</b> ${esc(n.razon)}</p>
        <p class="tiny dim">veredicto: ${esc(n.veredicto)} · creada: ${esc(n.creada || 'sin fecha')} · sha ${esc(String(n.sha256).slice(0, 12))}…</p>
        <p class="tiny dim"><b>Observación:</b> ${esc(n.observacion || 'archivada; no cuenta como pendiente')}</p>
        <details class="sess-audit"><summary>detalle del outbox</summary><p class="mono-s dim">${esc(n.archivo)}</p><p class="tiny dim">${esc(n.motivo || 'sin motivo adicional declarado')}</p></details>
      </article>`);
    }).catch(() => { stateGrid.innerHTML = '<div class="errbox">estado no disponible</div>'; });
  }

  const propRows = host.querySelector('#proposals-rows');
  if (propRows) {
    const pager = host.querySelector('#proposals-pager');
    api.proposals().then((r) => {
      const all = r.items || [];
      const PER = 80; let pag = 0;
      const pintar = () => {
        const rows = all.slice(pag * PER, (pag + 1) * PER).map((i) => `<tr>
        <td>${esc(i.seccion)}</td><td>${esc(i.beneficio)}</td>
        <td>${esc(i.elementos_afectados)}</td><td>${esc(i.complejidad)}</td>
        <td>${esc(i.premisas)}</td><td>${esc(i.condicion)}</td>
        <td><a href="/api/proposals" title="${esc(i.archivo)} · ${esc(i.cita_gobernada)}">${esc(String(i.sha256 || '').slice(0, 12))}</a></td>
        <td>${esc(i.fecha_declarada)} · ${esc(String(i.mtime || '').slice(0, 10))}</td>
        <td>${esc(i.etapa)}</td></tr>`).join('');
        propRows.innerHTML = rows || '<tr><td colspan="9">sin propuestas declaradas</td></tr>';
        if (pager) {
          const npag = Math.max(1, Math.ceil(all.length / PER));
          pager.innerHTML = all.length
            ? `<button type="button" class="btn ghost" id="prop-prev" ${pag === 0 ? 'disabled' : ''}>anterior</button>`
              + `<span class="mono-s dim">página ${pag + 1} de ${npag} · ${all.length} propuestas</span>`
              + `<button type="button" class="btn ghost" id="prop-next" ${pag >= npag - 1 ? 'disabled' : ''}>siguiente</button>`
            : '';
          pager.querySelector('#prop-prev')?.addEventListener('click', () => { pag = Math.max(0, pag - 1); pintar(); });
          pager.querySelector('#prop-next')?.addEventListener('click', () => { pag = Math.min(npag - 1, pag + 1); pintar(); });
        }
      };
      pintar();
      const scNow = host.querySelector('#needs-state-censo');
      if (scNow && !scNow.textContent.includes('propuestas')) scNow.textContent += ` · ${fmtInt(all.length)} propuestas en el outbox`;
    }).catch(() => { propRows.innerHTML = '<tr><td colspan="9">propuestas no disponibles; no se inventan columnas</td></tr>'; });
  }

  const dsHealth = host.querySelector('#dataset-health');
  const dsLinks = host.querySelector('#dataset-links');
  const dsState = host.querySelector('#dataset-state');
  const pintarDataset = (d) => {
    const f = d.salud?.fuentes || {};
    const ruido = d.salud?.ruido || [];
    const fila = (nombre, detalle) => `<div class="row" style="justify-content:space-between"><span>${esc(nombre)}</span><span class="mono-s dim">${esc(detalle)}</span></div>`;
    if (dsHealth) dsHealth.innerHTML = [
      fila('specs (entrada gobernada)', `${fmtInt(f.changeset_spec?.filas || 0)} · únicas por sha ${fmtInt(f.changeset_spec?.unicas_sha256 || 0)} · ilegibles ${fmtInt(f.changeset_spec?.specs_ilegibles || 0)}`),
      fila('razonamiento (pasos tipados)', `${fmtInt(f.audit_reasoning?.pasos || 0)} pasos · ${fmtInt(f.audit_reasoning?.hallazgos_con_pasos || 0)} hallazgos con pasos · vacíos ${fmtInt(f.audit_reasoning?.pasos_vacios || 0)}`),
      fila('recibos JEV (etiquetas del juez)', `${fmtInt(f.jev_receipts_v2?.filas || 0)} · sin modelo ${fmtInt(f.jev_receipts_v2?.sin_modelo_servido || 0)}`),
      fila('evaluaciones JEV (legacy)', `${fmtInt(f.jev_evaluations?.filas || 0)} · contradictorias ${fmtInt(f.jev_evaluations?.score_con_banda_no_disponible || 0)}`),
      fila('rechazos de preflight (negativos)', `${fmtInt(f.preflight_rejects?.filas || 0)} · sin spec_sha ${fmtInt(f.preflight_rejects?.sin_spec_sha256 || 0)}`),
      fila('hallazgos (hipótesis→veredicto)', `${fmtInt(f.audit_findings?.filas || 0)} · sin veredicto ${fmtInt(f.audit_findings?.veredicto_vacio || 0)}`),
      fila('propuestas de patrón (preferencias)', `${fmtInt(f.pattern_proposals?.filas || 0)} · sin estado ${fmtInt(f.pattern_proposals?.sin_estado || 0)}`),
      fila('patrones en memoria', `${fmtInt(f.system_patterns?.activos || 0)} activos`),
      fila('salud-puerta (identidad y prueba)', `agente_id vacío ${fmtInt(f.changesets?.agente_id_vacio || 0)} (últimos 100: ${fmtInt(f.changesets?.agente_id_vacio_recientes100 || 0)}) · battery_proof con sha ${fmtInt(f.changeset_spec?.con_battery_proof_sha || 0)}/${fmtInt(f.changeset_spec?.filas || 0)} specs`),
      ...(d.benchmark ? [
        `<p class="tiny dim" style="margin-top:8px"><strong>Benchmark base sin entrenar</strong> (split temporal por orden de changeset; la métrica que manda es <strong>falsos verdes</strong>, no la exactitud):</p>`,
        fila('mayoría (siempre «aplicado»)', `exactitud ${Number(d.benchmark.mayoria_siempre_aplicado?.accuracy ?? 0).toFixed(4)} · falsos verdes ${fmtInt(d.benchmark.mayoria_siempre_aplicado?.falsos_verdes || 0)} (${(Number(d.benchmark.mayoria_siempre_aplicado?.tasa_falsos_verdes ?? 0) * 100).toFixed(2)}%) · test ${fmtInt(d.benchmark.mayoria_siempre_aplicado?.n_test || 0)}`),
        fila('heurística (sin battery_proof → abortado)', `exactitud ${Number(d.benchmark.heuristica_sin_battery_proof_aborta?.accuracy ?? 0).toFixed(4)} · falsos verdes ${fmtInt(d.benchmark.heuristica_sin_battery_proof_aborta?.falsos_verdes || 0)} (${(Number(d.benchmark.heuristica_sin_battery_proof_aborta?.tasa_falsos_verdes ?? 0) * 100).toFixed(2)}%) · test ${fmtInt(d.benchmark.heuristica_sin_battery_proof_aborta?.n_test || 0)}`),
      ] : [`<p class="tiny dim" style="margin-top:8px">Benchmark no disponible en esta respuesta; no se inventan números.</p>`]),
      `<p class="tiny dim" style="margin-top:6px">Ruido total: <strong>${fmtInt(d.salud?.total_ruido || 0)}</strong> fila(s)${ruido.length ? ` en ${ruido.length} clase(s): ${ruido.map((r) => `${esc(r.fuente)}/${esc(r.tipo)} (${fmtInt(r.conteo)})`).join(' · ')}` : ' · ninguna clase con ruido'} — lo ruidoso se excluye de la exportación.</p>`,
    ].join('');
    if (dsLinks) {
      const cs = f.changesets || {};
      dsLinks.innerHTML =
        `<p class="tiny dim">specs <b>${fmtInt(f.changeset_spec?.filas || 0)}</b>→<b>${fmtInt(cs.aplicados || 0)} aplicados / ${fmtInt(cs.abortados || 0)} abortados</b> (par entrada→resultado) · razonamiento <b>paso a paso</b> enlazado a su hallazgo · recibos JEV enlazados a su spec por <span class="mono">espec_sha256</span> · rechazos enlazados a su spec por sha · propuestas de patrón con estado y motivo.</p>`
        + (d.export_vigente ? `<p class="tiny dim" style="margin-top:6px">versión vigente: <strong>${esc(d.export_vigente.version)}</strong> · gsh ${esc(String(d.export_vigente.gsh || '').slice(0, 12))}…${d.export_vigente.duplicadas_excluidas != null ? ` · duplicadas excluidas ${fmtInt(d.export_vigente.duplicadas_excluidas)}` : ''}${d.export_vigente.split_temporal ? ` · split temporal train ${fmtInt(d.export_vigente.split_temporal.train || 0)} / test ${fmtInt(d.export_vigente.split_temporal.test || 0)}` : ''}${d.export_vigente.rutas_post_redaccion != null ? ` · rutas tras redactar ${fmtInt(d.export_vigente.rutas_post_redaccion)}` : ''}</p>` : '<p class="tiny dim" style="margin_top:6px">sin exportación vigente todavía: la primera se crea con el botón de abajo.</p>');
    }
    if (dsState) dsState.textContent = d.salud?.resumen || 'salud medida';
  };
  const cargarDataset = () => api.get('/api/dataset', { scope: ctx.scope }).then((d) => {
    if (d.ok) pintarDataset(d);
    else if (dsHealth) dsHealth.innerHTML = '<p class="tiny dim">salud no disponible; no se inventan conteos.</p>';
  }).catch(() => { if (dsHealth) dsHealth.innerHTML = '<p class="tiny dim">salud no disponible; no se inventan conteos.</p>'; });
  cargarDataset();
  host.querySelector('#dataset-export')?.addEventListener('click', async () => {
    const st = host.querySelector('#dataset-export-state');
    if (st) st.textContent = 'exportando…';
    try {
      const formato = host.querySelector('#dataset-formato')?.value || 'jsonl';
      const r = await api.post('/api/dataset/export', { formato });
      const tot = r.manifiesto ? Object.values(r.manifiesto.archivos || {}).reduce((a, x) => a + (x.filas || 0), 0) : 0;
      if (st) st.textContent = `${r.version} (${String(r.formato || formato)}) · ${fmtInt(tot)} filas depuradas · gsh ${String(r.manifiesto?.gsh || '').slice(0, 12)}…`;
      toast('Dataset exportado con manifiesto');
      cargarDataset();
    } catch (e) { if (st) st.textContent = e.code || e.message; }
  });
}
