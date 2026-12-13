// TGD · views/flow.mjs — DFD jerárquico N0..N3 + estela + fichas de interacción.
import { api } from '../api.mjs';
import { esc, fmtInt, shortDate, shortHash, badge, empty } from '../ui.mjs';
import { layoutVertical } from '../diagram.mjs';

let cleanup = null;

export function render(ctx) {
  const s = ctx.snapshot;
  if (!s?.ok) return `<div class="page"><div class="empty"><strong>Sin BD para ${esc(ctx.scope)}.</strong><span>El gateway no encontró la base del alcance; revisa el perfil o el drill del hijo.</span></div></div>`;
  const bat = ['validate', 'battery', 'restore', 'criteria'].map((id) => ctx.metrics.find((m) => m.id === id)).filter(Boolean);
  // F22-Q-V62 · veracidad del strip: el artefacto de validate solo vale si su
  // gsh es el vivo del snapshot; si es de otro estado se declara vencido.
  const snapGsh = String(s.gsh || '').slice(0, 12);
  const valM = bat.find((m) => m.id === 'validate');
  const artGsh = String(valM?.check?.detail || '').match(/gsh ([0-9a-f]+)/i)?.[1] || '';
  const valVencido = Boolean(valM && snapGsh && artGsh && !snapGsh.startsWith(artGsh));
  const shortBat = (m) => {
    if (m.id === 'validate' && valVencido) return 'vencido';
    if (m.id === 'battery') return String(m.display).match(/\d+\/\d+/)?.[0] || m.display;
    if (m.id === 'restore') return String(m.display).split('·').slice(0, 2).join('·').trim();
    return m.display;
  };
  const aborted = s.counts?.changesets_aborted ?? ctx.chain.filter((c) => c.estado === 'abortado').length;
  return `
  <div class="page">
    <div class="page-head">
      <div>
        <p class="eyebrow">el proceso · ${esc(ctx.scope)}</p>
        <h1 class="h-serif h-xl">El camino de un cambio, paso a paso</h1>
        <p class="lead">Cómo una propuesta se vuelve un hecho verificado: se prueba en una copia, la pared la rechaza si miente (y dice por qué), se sella con huella (hash) y queda en la historia firmada. Los números de arriba salen de la base viva y de sus artefactos; si un artefacto está vencido, se declara vencido.</p>
      </div>
      <span class="spacer"></span>
      <div class="row wrap">
        ${badge(`${fmtInt(s.counts.flows)} flujos`, 'cyan')}
        ${badge(`${fmtInt(s.counts.processes)} procesos`, '')}
        ${badge(`${fmtInt(s.counts.changesets)} cambios sellados`, 'cyan')}
        ${badge(`${aborted} abortos`, 'red')}
      </div>
    </div>

    <div class="battery-strip">
      ${bat.map((m) => {
        const vencido = m.id === 'validate' && valVencido;
        const sub = vencido ? `artefacto ${artGsh}… ≠ vivo ${snapGsh}…` : (m.check?.code || 'sin check');
        const bad = m.check?.status === 'red' || vencido || (m.check?.status && m.check.status !== 'green');
        const art = m.check?.artifact ? String(m.check.artifact).split(/[\\/]/).pop() : '';
        const title = m.check?.artifact ? `${m.check.artifact} · sha ${String(m.check.sha256 || '').slice(0, 12)}…` : '';
        const inner = `<div class="n">${esc(shortBat(m))}</div><div class="l">${esc(m.label)}</div><div class="s ${bad ? 'bad' : ''}">${esc(sub)}</div>${art ? `<div class="s dim">${esc(art)}</div>` : ''}`;
        const href = (m.id === 'validate' || m.id === 'criteria') ? '#/audit' : null;
        return href ? `<a class="battery" href="${href}" title="${esc(title)}">${inner}</a>` : `<div class="battery" title="${esc(title)}">${inner}</div>`;
      }).join('')}
    </div>

    <section class="section" id="battery-panel">
      <div class="section-head"><h2>Las pruebas de la batería</h2><span class="line"></span><span class="mono-s dim" id="battery-meta">cargando última corrida…</span></div>
      <p class="tiny dim" style="margin-bottom:8px">Cada prueba ataca una <strong>copia desechable</strong> y exige que la mentira dispare. «Check que ejercita» es el gate que esa prueba pone a prueba: donde dice <em>solo</em>, el validate corrió únicamente ese check (la aserción es de un defecto concreto); donde dice <em>completo</em>, corrió los 72 (la aserción es de verde total o de conteos). El resultado sale del artefacto de la última corrida, no de un número tecleado. «Copias» y «subprocs.» cuentan el mecanismo de cada prueba en esa corrida: es la telemetría que gobierna el coste de la batería.</p>
      <details id="battery-details">
        <summary class="mono-s">verlas una por una</summary>
        <div class="table-wrap" role="region" aria-label="Pruebas de la batería" tabindex="0" style="margin-top:8px"><table><caption>Pruebas de la batería — resultado, mecanismo y coste de la última corrida</caption><thead><tr><th scope="col">resultado</th><th scope="col">prueba</th><th scope="col">qué ataca</th><th scope="col">check que ejercita</th><th scope="col">copias</th><th scope="col">subprocs.</th><th scope="col">segundos</th></tr></thead><tbody id="battery-rows"><tr><td colspan="7" class="skeleton">cargando…</td></tr></tbody></table></div>
      </details>
    </section>

    <section class="section">
      <div class="section-head"><h2>El recorrido de un cambio</h2><span class="line"></span>
        <div class="seg" id="flow-view-mode" role="group" aria-label="Tipo de vista">
          <button type="button" data-flow-view="stages" class="is-on">Etapas (simple)</button>
          <button type="button" data-flow-view="dfd">Plano técnico</button>
          <button type="button" data-flow-view="payload">Datos que viajan</button>
        </div>
        <span class="check-chip" id="hierarchy-check">jerarquía —</span>
        <div class="seg" id="dfd-levels" role="group" aria-label="Nivel de detalle"></div>
      </div>
      <p class="tiny dim" style="margin-bottom:8px"><strong>Etapas</strong> = el camino simple que recorre todo cambio, con eventos reales (esto es lo que miras cada día). <strong>Plano técnico</strong> = el mapa de procesos y datos para auditar qué entra, qué se transforma y qué sale — con su tabla de Procesos declarados dentro, no duplicada abajo. <strong>Datos</strong> = qué viaja entre procesos. Empieza por Etapas.</p>
      <div id="flow-panel-dfd" hidden>
      <div class="flow-grid">
        <div class="dfd">
          <div class="row wrap" style="justify-content:space-between;margin-bottom:6px;gap:8px">
            <span class="mono-s dim" id="dfd-caption">nivel —</span>
            <span class="mono-s dim" id="dfd-stats">—</span>
            <span class="mono-s dim" id="dfd-focus">sin foco</span>
            <button type="button" class="chip-btn" id="dfd-expand" aria-pressed="false" title="Ver el diagrama a pantalla completa; Escape para cerrar">expandir</button>
            <span class="mono-s dim" id="dfd-hint">clic en una flecha o nodo para inspeccionar</span>
          </div>
          <div class="edge-detail" id="edge-detail" data-testid="edge-detail">
            <span class="dim">Selecciona una flecha o un nodo del diagrama.</span>
          </div>
          <div class="dfd-scroll"><svg id="dfd" role="img" aria-label="Diagrama jerárquico de flujo de datos"></svg></div>
          <div class="dfd-legend"><span>flechas con dirección</span><span>barycenter reduce cruces</span><span>clave: P1→P7 resaltado</span><span>checks: DFD-1..5 · H-D2/H-D3</span></div>
          <div id="n3-browser"></div>
        </div>
        <div class="stele-panel">
          <div class="row" style="justify-content:space-between;align-items:flex-start">
            <div>
              <p class="side-title" style="margin:0">recorrido de la sesión</p>
              <p class="tiny dim" style="margin:2px 0 0">eventos reales · más reciente primero</p>
            </div>
            <select class="select" id="stele-filter" aria-label="Filtrar eventos">
              <option value="all">todo</option><option value="changeset">cambios</option>
              <option value="abort">abortos</option><option value="reject">rechazos</option><option value="incident">incidentes</option>
              <option value="proposal">propuestas</option><option value="decision">decisiones</option>
              <option value="check">checks</option><option value="session">sesión</option>
            </select>
          </div>
          <div class="tour-bar">
            <div class="tour-meta">
              <span class="mono-s" id="tour-step" data-testid="tour-step">sin recorrido</span>
              <span class="badge" id="tour-kind">—</span>
            </div>
            <div class="tour-actions">
              <button type="button" class="icon-btn" id="stele-prev" aria-label="evento anterior" title="evento anterior">←</button>
              <button type="button" class="chip-btn" id="stele-play" aria-pressed="false" title="Abre los eventos en orden; vuelve a pulsar para pausar">recorrer</button>
              <button type="button" class="icon-btn" id="stele-next" aria-label="evento siguiente" title="evento siguiente">→</button>
              <select class="select" id="stele-speed" aria-label="Velocidad del recorrido" title="Velocidad">
                <option value="1">1x</option><option value="2">2x</option><option value="0.5">0.5x</option>
              </select>
            </div>
          </div>
          <p class="tour-explain" id="tour-explain">El recorrido abre los eventos en el orden de la lista (más reciente primero). En cada paso verás el detalle y, si el evento cita un proceso visible, su nodo se enciende en el DFD.</p>
          <p class="event-count mono-s dim" id="event-count">—</p>
          <ul class="event-list" id="event-list"></ul>
          <div id="event-detail" class="event-detail" data-testid="event-detail">Selecciona un evento de la estela.</div>
        </div>
      </div>
    <section class="section">
      <div class="section-head"><h2>Procesos</h2><span class="line"></span><span class="mono-s dim">${fmtInt(s.counts.processes)} declarados</span></div>
      <div class="grid grid-2">
        <div class="table-wrap"><table><thead><tr><th>id</th><th>nivel</th><th>proceso</th><th>rol</th></tr></thead><tbody id="proc-table"></tbody></table></div>
        <div class="card flat"><h3>Lectura del plano</h3><p class="small muted" style="margin-top:8px">N0 agrega por proceso raíz; N1 usa los flujos de nivel 1; N2 añade módulos contratados y sus decisiones; N3 baja a archivo y símbolo. El detalle debe crecer: si N2 o N3 tuvieran menos detalle, el check de jerarquía corta antes de renderizar.</p><div class="hr"></div><p class="mono-s dim">checks: DFD-1 ENTRADA · DFD-2 SALIDA · DFD-4 SECUENCIA · H06 · H-D2</p></div>
      </div>
    </section>
      </div>
      <div id="flow-panel-payload" hidden data-testid="flow-payload">
        <p class="small muted">Cada fila nombra el dato que viaja (payload), su origen, su transformación y su destino. Es el DFD; no son etapas de decisión. Las aristas trazadas se derivan de <code>dependencies</code> (<code>implementa</code>, <code>deriva</code>, <code>autoriza</code>) y de <code>flows</code>: son relaciones declaradas, no decoración; pulsa una para ver su payload declarado.</p>
        <div class="table-wrap"><table><thead><tr><th>nivel</th><th>flujo</th><th>payload (dato que viaja)</th><th>origen → destino</th></tr></thead><tbody id="payload-table"><tr><td colspan="4" class="skeleton">cargando payloads…</td></tr></tbody></table></div>
      </div>
      <div id="flow-panel-stages" data-testid="flow-stages-view">
        <p class="small muted">Cada cambio recorre este camino. Si la pared detecta una mentira (sin evidencia, hash viejo, impacto sin declarar), el cambio no entra: queda registrado como rechazo con su motivo, visible en la estela. Si no hay evento &lt;30 s se muestra <b>sesión inactiva · histórico fechado</b>: nunca se simula movimiento.</p>
        <div class="tour-explain" style="margin-bottom:10px"><strong>¿Qué es esto?</strong> El viaje de un cambio, de la idea al hecho sellado. <strong>¿Cómo sé que es verdad?</strong> Cada número de arriba trae su artefacto y su hash: se recalcula, no se cree. <strong>¿Y si miente?</strong> La pared lo rechaza con el motivo escrito — y ese rechazo también queda en la historia.</div>
        <div id="stages-list" class="board-grid"><div class="skeleton">cargando etapas…</div></div>
        <p class="tiny dim" style="margin-top:8px">Conteos sobre la ventana de eventos cargada (no son totales del SSoT). «Check» aquí son controles de la propia sesión — el validate de verdad es la tarjeta de arriba.</p>
      </div>
    </section>

  </div>`;
}

const KIND_FILL = {
  process: '#7fd4d6', module: '#e6b45a', decision: '#b496dc', file: '#78c896', symbol: '#d7dce5', reference: '#6f7785',
  cluster: '#6f7785', referencia: '#6f7785',
};

const KIND_LLAMADO = {
  changeset: 'cambio aplicado', abort: 'no entró', reject: 'la pared dijo no',
  incident: 'hallazgo', proposal: 'pedido', decision: 'decisión',
  check: 'control de sesión', session: 'sesión',
};

const EVENT_EXPLAIN = {
  changeset: 'Propuesta aplicada por la puerta: el hash antes/después y el spec son la evidencia de que entró.',
  abort: 'Changeset abortado: no se aplicó. Se lee como spec para corregir el siguiente intento.',
  reject: 'Negativa que disparó: el cambio no entró. El código y el artefacto dicen por qué.',
  incident: 'Hallazgo con evidencia: sesión, comando, salida y razonamiento registrado.',
};

// F22-Q-V62 · los rechazos frecuentes traducidos (conteo real en la BD):
// la pared no dice «no» a secas — dice qué faltó, en llano.
const REJECT_EXPLAIN = {
  PREFLIGHT_IMPACTO_INCOMPLETO: 'Faltó declarar a quién afecta el cambio (el grafo lo calculó y la propuesta no lo citó completo).',
  PREFLIGHT_IMPACTO_TRANSITIVO_INCOMPLETO: 'Faltó declarar a quién afecta indirectamente, en cadena.',
  PREFLIGHT_IMPACTO_EXIGIDO: 'El cambio toca algo con dependientes y la propuesta llegó sin análisis de impacto.',
  PREFLIGHT_IMPACTO_INVISIBLE: 'La propuesta cita algo que no existe en el grafo: no se inventan nodos.',
  PREFLIGHT_BATTERY_LOG_REUTILIZADO: 'La prueba de batería adjunta ya se usó en otro cambio: hace falta una corrida nueva, no la misma evidencia dos veces.',
  PREFLIGHT_BATTERY_EXIGIDA: 'Falta la prueba de batería: correrla antes de pedir entrar.',
  PREFLIGHT_RUTA_PROTEGIDA: 'Ruta protegida: por ahí no se escribe; todo entra por la puerta.',
  PREFLIGHT_NO_JSON: 'La propuesta no era un JSON válido: no se pudo ni leer.',
};

export function mount(host, ctx) {
  let hierarchy = null; let flows = null; let level = 'N1'; let events = []; let selected = null; let timer = null; let liveSession = null; let eventStream = null;
  const tour = { i: -1, playing: false, speed: 1 };
  const svg = host.querySelector('#dfd');
  const viewButtons = host.querySelectorAll('[data-flow-view]');
  const panels = {
    dfd: host.querySelector('#flow-panel-dfd'),
    payload: host.querySelector('#flow-panel-payload'),
    stages: host.querySelector('#flow-panel-stages'),
  };
  const caption = host.querySelector('#dfd-caption');
  const statsEl = host.querySelector('#dfd-stats');
  const hint = host.querySelector('#dfd-hint');
  const focusEl = host.querySelector('#dfd-focus');
  const levelsEl = host.querySelector('#dfd-levels');
  const edgeDetail = host.querySelector('#edge-detail');
  const hierChip = host.querySelector('#hierarchy-check');
  const list = host.querySelector('#event-list');
  const eventCount = host.querySelector('#event-count');
  const detail = host.querySelector('#event-detail');
  const n3 = host.querySelector('#n3-browser');
  const dfdEl = host.querySelector('.dfd');
  const expandBtn = host.querySelector('#dfd-expand');
  const playBtn = host.querySelector('#stele-play');
  const prevBtn = host.querySelector('#stele-prev');
  const nextBtn = host.querySelector('#stele-next');
  const speedEl = host.querySelector('#stele-speed');
  const stepEl = host.querySelector('#tour-step');
  const kindEl = host.querySelector('#tour-kind');
  const explainEl = host.querySelector('#tour-explain');

  const allEvents = () => {
    const a = [];
    for (const c of ctx.chain) a.push({ kind: c.estado === 'abortado' ? 'abort' : 'changeset', id: c.id, ts: c.ts, title: c.motivo, tag: c.estado, data: c });
    for (const r of ctx.rejects) a.push({ kind: 'reject', id: r.id, ts: r.ts, title: r.code, tag: 'rechazo', data: r });
    for (const i of ctx.incidents) a.push({ kind: 'incident', id: i.finding_id, ts: i.ts_inicio || i.ts_fin, title: i.objetivo, tag: i.tipo, data: i });
    // El snapshot de sesión expone las clases que ctx no trae (propuesta,
    // decisión, check, sesión). No se simula actividad: se leen eventos reales.
    for (const e of (liveSession?.events || [])) {
      if (!['proposal', 'decision', 'check', 'session'].includes(e.kind)) continue;
      a.push({ kind: e.kind, id: e.id, ts: e.ts, title: e.title || e.kind, tag: e.kind, data: e });
    }
    return a.sort((x, y) => String(y.ts).localeCompare(String(x.ts)));
  };
  events = allEvents();

  const currentFilter = () => host.querySelector('#stele-filter').value;
  const tourSeq = () => events.filter((e) => currentFilter() === 'all' || e.kind === currentFilter()).slice(0, 120);
  const evKey = (e) => `${e.kind}:${e.id}`;

  function updateTourUI(ev) {
    if (!tour.active || tour.i < 0) {
      stepEl.textContent = 'sin recorrido';
      kindEl.textContent = '—';
      kindEl.className = 'badge';
      explainEl.textContent = 'El recorrido abre los eventos en el orden de la lista (más reciente primero). En cada paso verás el detalle y, si el evento cita un proceso visible, su nodo se enciende en el DFD.';
    } else {
      const seq = tourSeq();
      stepEl.textContent = `paso ${tour.i + 1}/${seq.length}`;
      const kind = ev?.kind || seq[tour.i]?.kind || '—';
      kindEl.textContent = KIND_LLAMADO[kind] || kind;
      kindEl.className = `badge ${kind === 'reject' || kind === 'abort' ? 'red' : (kind === 'changeset' ? 'cyan' : (kind === 'incident' ? 'violet' : ''))}`;
      explainEl.textContent = EVENT_EXPLAIN[kind] || '';
    }
    playBtn.textContent = tour.playing ? 'pausar' : 'recorrer';
    playBtn.setAttribute('aria-pressed', String(tour.playing));
  }

  function applyFocus(ev) {
    svg.querySelectorAll('.is-tour').forEach((g) => g.classList.remove('is-tour'));
    n3.querySelectorAll('.is-tour').forEach((g) => g.classList.remove('is-tour'));
    const text = `${ev?.title || ''} ${JSON.stringify(ev?.data || {})}`;
    const hit = [];
    let firstLit = null;
    svg.querySelectorAll('[data-node]').forEach((g) => {
      if (text.includes(g.dataset.node)) {
        g.classList.add('is-tour'); hit.push(g.dataset.node);
        if (!firstLit) firstLit = g;
      }
    });
    if (!n3.hidden) {
      n3.querySelectorAll('[data-proc],[data-mod]').forEach((b) => {
        const id = b.dataset.proc || b.dataset.mod;
        if (id && text.includes(id)) { b.classList.add('is-tour'); hit.push(id); }
      });
    }
    if (firstLit && tour.active) {
      const sc = dfdEl.querySelector('.dfd-scroll');
      if (sc) {
        const gr = firstLit.getBoundingClientRect(); const cr = sc.getBoundingClientRect();
        if (gr.top < cr.top || gr.bottom > cr.bottom) sc.scrollTop += gr.top - cr.top - 16;
        if (gr.left < cr.left || gr.right > cr.right) sc.scrollLeft += gr.left - cr.left - 16;
      }
    }
    focusEl.textContent = hit.length ? `foco: ${[...new Set(hit)].slice(0, 4).join(' · ')}` : `sin nodo visible en ${level}`;
    window.__TGD_TOUR_FOCUS__ = [...new Set(hit)];
  }

  function stopTour() {
    if (timer) { clearInterval(timer); timer = null; }
    tour.playing = false;
    updateTourUI(selected);
  }

  function showTourAt(i, { scroll = true } = {}) {
    const seq = tourSeq();
    if (!seq.length) { stopTour(); return; }
    tour.active = true;
    tour.i = Math.max(0, Math.min(seq.length - 1, i));
    const ev = seq[tour.i];
    selectEvent(ev.kind, ev.id, { keepTour: true });
    updateTourUI(ev);
    if (scroll) {
      const li = list.querySelector(`[data-ev="${ev.kind}:${ev.id}"]`);
      if (li) li.scrollIntoView({ block: 'nearest' });
    }
  }

  function startTourTimer() {
    if (timer) clearInterval(timer);
    timer = setInterval(() => {
      const now = tourSeq();
      if (tour.i >= now.length - 1) { stopTour(); return; }
      showTourAt(tour.i + 1);
    }, 650 / tour.speed);
  }

  function playTour() {
    if (tour.playing) { stopTour(); return; }
    const seq = tourSeq();
    if (!seq.length) return;
    tour.active = true;
    if (tour.i < 0 || tour.i >= seq.length - 1) tour.i = -1;
    tour.playing = true;
    showTourAt(tour.i + 1);
    startTourTimer();
    updateTourUI(selected);
  }

  function stepTour(delta) {
    if (timer) { clearInterval(timer); timer = null; }
    tour.playing = false;
    tour.active = true;
    const seq = tourSeq();
    if (!seq.length) return;
    const base = tour.i < 0 ? (delta > 0 ? -1 : 0) : tour.i;
    showTourAt(base + delta);
  }

  function setExpanded(on) {
    dfdEl.classList.toggle('is-expanded', on);
    expandBtn.textContent = on ? 'cerrar' : 'expandir';
    expandBtn.setAttribute('aria-pressed', String(on));
    if (on) dfdEl.querySelector('.dfd-scroll')?.focus?.();
  }
  const onDfdKey = (e) => {
    if (e.key === 'Escape' && dfdEl.classList.contains('is-expanded')) { e.preventDefault(); setExpanded(false); }
    if (e.target.closest?.('.dfd') && (e.key === 'ArrowRight' || e.key === 'ArrowLeft')) {
      e.preventDefault(); stepTour(e.key === 'ArrowRight' ? 1 : -1);
    }
  };
  document.addEventListener('keydown', onDfdKey);
  expandBtn.addEventListener('click', () => setExpanded(!dfdEl.classList.contains('is-expanded')));

  function setEdgeDetail(html) {
    edgeDetail.innerHTML = html;
    edgeDetail.classList.add('is-on');
  }

  function renderEvents() {
    const filter = host.querySelector('#stele-filter').value;
    const matching = events.filter((e) => filter === 'all' || e.kind === filter);
    const shown = matching.slice(0, 120);
    if (eventCount) eventCount.textContent = `${shown.length} de ${matching.length} eventos · filtro ${filter === 'all' ? 'todo' : filter}`;
    list.innerHTML = shown.map((e) => `<li data-ev="${e.kind}:${e.id}" data-testid="event-item" class="${selected && selected.kind === e.kind && String(selected.id) === String(e.id) ? 'is-on' : ''}">
      <span class="id">${e.kind === 'changeset' || e.kind === 'abort' ? `#${e.id}` : esc(String(e.id).slice(0, 18))}</span>
      <span class="what">${esc(e.title || '')}</span>
      <span class="tag ${e.kind === 'abort' || e.kind === 'reject' ? 'dim' : ''}">${esc(KIND_LLAMADO[e.kind] || e.kind)}</span>
    </li>`).join('') || `<li class="dim">sin eventos</li>`;
    list.querySelectorAll('[data-ev]').forEach((li) => li.addEventListener('click', () => {
      const [kind, id] = li.dataset.ev.split(':');
      selectEvent(kind, id);
    }));
  }

  function selectEvent(kind, id, { keepTour = false } = {}) {
    const e = events.find((x) => x.kind === kind && String(x.id) === String(id));
    if (!e) return;
    selected = e;
    if (!keepTour) {
      if (timer) { clearInterval(timer); timer = null; tour.playing = false; }
      tour.active = true;
      const seq = tourSeq();
      const idx = seq.findIndex((x) => x.kind === kind && String(x.id) === String(id));
      tour.i = idx;
    }
    renderEvents();
    const d = e.data;
    const why = `<p class="tour-why">${esc(EVENT_EXPLAIN[kind] || 'Evento registrado en la estela.')}</p>${kind === 'reject' && REJECT_EXPLAIN[d.code] ? `<p class="tour-why"><strong>${esc(REJECT_EXPLAIN[d.code])}</strong></p>` : ''}`;
    if (kind === 'changeset' || kind === 'abort') {
      detail.innerHTML = `${why}<strong>#${esc(d.id)} · ${esc(d.estado)}</strong><p>${esc(d.motivo)}</p>
        <div class="kv"><dt>registro</dt><dd class="mono">changeset #${esc(d.id)}</dd>
        <dt>sesión</dt><dd class="mono">${esc(d.tasks || 'sin tarea enlazada')}</dd>
        <dt>comando</dt><dd class="mono">tgd_amend --expect-hash</dd>
        <dt>hash antes</dt><dd class="mono">${esc(shortHash(d.state_hash_before, 18))}</dd>
        <dt>hash después</dt><dd class="mono">${esc(shortHash(d.state_hash_after, 18))}</dd>
        <dt>spec sha</dt><dd class="mono">${esc(d.spec_sha256 || 'no persistida')}</dd></div>`;
    } else if (kind === 'reject') {
      detail.innerHTML = `${why}<strong>${esc(d.code)}</strong><p>${esc(d.detalle)}</p>
        <div class="kv"><dt>finding</dt><dd class="mono">preflight_reject #${esc(d.id)}</dd>
        <dt>sesión</dt><dd class="mono">${esc(d.agente_id && d.agente_id !== 'desconocido:x@x' ? d.agente_id : 'sin agente declarado')}</dd>
        <dt>comando</dt><dd class="mono">tgd_preflight.py</dd>
        <dt>spec sha</dt><dd class="mono">${esc(d.spec_sha256 || '—')}</dd>
        <dt>ruta</dt><dd class="mono">${esc(String(d.ruta_spec || '—').split(/[\\/]/).pop())}</dd></div>`;
    } else {
      detail.innerHTML = `${why}<strong>${esc(d.finding_id)} · ${esc(d.tipo)}</strong><p>${esc(d.objetivo)}</p>
        <div class="kv"><dt>finding</dt><dd class="mono">${esc(d.finding_id)}</dd>
        <dt>sesión</dt><dd class="mono">${esc(d.session_id || '—')}</dd>
        <dt>comando</dt><dd class="mono">${esc(d.comando || '—')}</dd>
        <dt>salida sha</dt><dd class="mono">${esc(d.salida_hash || '—')}</dd>
        <dt>resultado</dt><dd>${esc(d.resultado || '—')}</dd></div>`;
    }
    applyFocus(e);
    updateTourUI(e);
  }

  function drawLayered(lv) {
    const layout = layoutVertical(lv.nodes, lv.edges);
    const W = layout.width; const H = layout.height;
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    svg.setAttribute('width', `${W}`);
    svg.setAttribute('height', `${H}`);
    const path = new Set();
    if (hierarchy?.path) {
      for (let i = 0; i < hierarchy.path.length - 1; i += 1) path.add(`${hierarchy.path[i]}|${hierarchy.path[i + 1]}`);
    }
    const byId = new Map(layout.nodes.map((n) => [n.id, n]));
    const edges = layout.edges.map((e, i) => {
      const a = byId.get(e.source); const b = byId.get(e.target);
      if (!a || !b) return '';
      const x1 = a.x; const y1 = a.y + a.h / 2; const x2 = b.x; const y2 = b.y - b.h / 2;
      const my = (y1 + y2) / 2;
      const onPath = path.has(`${e.source}|${e.target}`);
      return `<g class="layer-edge ${onPath ? 'is-path' : ''}" data-edge="${i}" data-testid="dfd-edge" tabindex="0" role="button" aria-label="flecha ${esc(e.source)} a ${esc(e.target)}">
        <title>${esc(e.source)} → ${esc(e.target)} · ${esc(e.label || e.type || 'flujo')}</title>
        <path class="edge-hit" d="M ${x1} ${y1} C ${x1} ${my}, ${x2} ${my}, ${x2} ${y2}" fill="none" stroke="transparent" stroke-width="14" pointer-events="stroke"/>
        <path d="M ${x1} ${y1} C ${x1} ${my}, ${x2} ${my}, ${x2} ${y2}" fill="none" stroke="${onPath ? '#e6b45a' : 'rgba(127,212,214,.42)'}" stroke-width="${onPath ? 2 : 1.2}" marker-end="url(#arrow)" pointer-events="none"/>
      </g>`;
    }).join('');
    const nodes = layout.nodes.map((n) => `<g class="layer-node kind-${esc(n.kind)}" data-node="${esc(n.id)}" data-testid="dfd-node" tabindex="0" role="button" aria-label="${esc(n.label)}">
      <title>${esc(n.label)} · ${esc(n.kind)}</title>
      <rect x="${n.x - n.w / 2}" y="${n.y - n.h / 2}" width="${n.w}" height="${n.h}" rx="2" fill="rgba(18,22,29,.96)" stroke="${KIND_FILL[n.kind] || '#6f7785'}" stroke-width="${n.kind === 'process' ? 1.4 : 1}"/>
      <text x="${n.x}" y="${n.y + 3.5}" text-anchor="middle" font-family="Cascadia Mono, monospace" font-size="9" fill="#d7dce5">${esc(String(n.label).length > 24 ? `${String(n.label).slice(0, 23)}…` : n.label)}</text>
    </g>`).join('');
    svg.innerHTML = `<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#7fd4d6"/></marker></defs>
      ${edges}${nodes}`;
    svg.querySelectorAll('[data-edge]').forEach((g) => {
      const e = layout.edges[Number(g.dataset.edge)];
      const show = () => {
        setEdgeDetail(`<p class="eyebrow">flecha · ${esc(e.type || 'flujo')}</p><strong>${esc(e.source)} → ${esc(e.target)}</strong>
          <p>${esc(e.label || 'sin etiqueta')}</p><div class="kv">
          <dt>composición / payload</dt><dd class="mono">${esc(e.composicion || 'sin composición declarada')}</dd>
          <dt>sha del artefacto</dt><dd class="mono">${esc(e.sha256 || 'sin sha declarado')}</dd>
          <dt>timestamp UTC</dt><dd class="mono">${esc(e.fecha || 'sin fecha declarada')}</dd>
          <dt>enlace</dt><dd class="mono">${esc(e.enlace || 'sin enlace declarado')}</dd>
          <dt>nivel</dt><dd class="mono">${esc(lv.id)}</dd><dt>check</dt><dd class="mono">DFD-1 · DFD-4 · H-D3</dd></div>`);
      };
      g.addEventListener('click', show);
      g.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); show(); } });
    });
    svg.querySelectorAll('[data-node]').forEach((g) => {
      const n = byId.get(g.dataset.node);
      const show = () => {
        const outs = layout.edges.filter((e) => e.source === n.id).slice(0, 8);
        const ins = layout.edges.filter((e) => e.target === n.id).slice(0, 8);
        setEdgeDetail(`<p class="eyebrow">nodo · ${esc(n.kind)}</p><strong>${esc(n.label)}</strong>
          <div class="kv"><dt>id</dt><dd class="mono">${esc(n.id)}</dd><dt>capa</dt><dd class="mono">${esc(n.layer)}</dd>
          <dt>sale</dt><dd class="mono">${outs.map((e) => e.target).join(' · ') || '—'}</dd>
          <dt>entra</dt><dd class="mono">${ins.map((e) => e.source).join(' · ') || '—'}</dd>
          <dt>check</dt><dd class="mono">${lv.id} · H-D2</dd></div>`);
      };
      g.addEventListener('click', show);
      g.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); show(); } });
    });
    const lvStats = lv.stats;
    statsEl.textContent = `${fmtInt(lvStats.nodes)} nodos · ${fmtInt(lvStats.edges)} aristas · profundidad ${lvStats.depth}${lvStats.symbols ? ` · ${fmtInt(lvStats.symbols)} símbolos` : ''} · detalle ${fmtInt(lvStats.detail)}`;
    caption.textContent = `${lv.label} · ${layout.layers.length} capas · ${layout.crossings} cruces · ${layout.overlaps} solapes`;
    hint.textContent = hierarchy?.path ? `camino P1→P7: ${hierarchy.path.join(' → ')}` : 'clic en una flecha o nodo para inspeccionar';
    if (selected) applyFocus(selected);
  }

  function renderN3(lv) {
    svg.style.display = 'none';
    n3.hidden = false;
    const mods = lv.nodes.filter((n) => n.kind === 'module');
    const byId = new Map(lv.nodes.map((n) => [n.id, n]));
    const files = new Map();
    for (const e of lv.edges) if (e.type === 'archivo') files.set(e.source, e.target);
    const syms = new Map();
    for (const e of lv.edges) if (e.type === 'simbolo') {
      if (!syms.has(e.source)) syms.set(e.source, []);
      syms.get(e.source).push(byId.get(e.target)?.label || e.target);
    }
    const rows = mods.map((m) => {
      const f = files.get(m.id); const ss = syms.get(f) || [];
      return `<button type="button" class="n3-row" data-mod="${esc(m.id)}"><span class="mono">${esc(m.label)}</span><span class="dim">${esc(ss.length)} símbolos</span></button>`;
    }).join('');
    n3.innerHTML = `<div class="n3-grid"><div class="n3-list">${rows}</div><div class="n3-detail" id="n3-detail"><span class="dim">Selecciona un módulo para ver archivo y símbolos.</span></div></div>`;
    n3.querySelectorAll('[data-mod]').forEach((b) => b.addEventListener('click', () => {
      const m = mods.find((x) => x.id === b.dataset.mod);
      const f = files.get(m.id); const ss = syms.get(f) || [];
      n3.querySelector('#n3-detail').innerHTML = `<p class="eyebrow">N3 · módulo → archivo → símbolo</p><strong>${esc(m.label)}</strong>
        <div class="kv"><dt>archivo</dt><dd class="mono">${esc(f || '—')}</dd><dt>símbolos</dt><dd class="mono">${esc(ss.length)}</dd></div>
        <div class="symbol-cloud">${ss.slice(0, 80).map((s) => `<span class="badge">${esc(s)}</span>`).join('')}${ss.length > 80 ? `<span class="dim">+${ss.length - 80}…</span>` : ''}</div>`;
    }));
    statsEl.textContent = `${fmtInt(lv.stats.nodes)} nodos · ${fmtInt(lv.stats.edges)} aristas · ${fmtInt(lv.stats.symbols)} símbolos · detalle ${fmtInt(lv.stats.detail)}`;
    caption.textContent = `${lv.label} · ${mods.length} módulos · archivo + símbolo`;
    hint.textContent = 'N3 es el nivel más detallado: módulo → archivo → símbolo';
  }

  function renderN2(lv) {
    svg.style.display = 'none';
    n3.hidden = false;
    const procs = lv.nodes.filter((n) => n.kind === 'process');
    const mods = lv.nodes.filter((n) => n.kind === 'module');
    const decs = lv.nodes.filter((n) => n.kind === 'decision');
    const impl = lv.edges.filter((e) => e.type === 'implementa');
    const der = lv.edges.filter((e) => e.type === 'deriva');
    const aut = lv.edges.filter((e) => e.type === 'autoriza');
    const modBy = new Map(mods.map((m) => [m.id, m]));
    const detail = (p) => {
      const ms = impl.filter((e) => e.source === p.id).map((e) => modBy.get(e.target)).filter(Boolean);
      const kids = der.filter((e) => e.source === p.id).map((e) => lv.nodes.find((n) => n.id === e.target && n.kind === 'process')).filter(Boolean);
      const refs = new Set();
      for (const m of ms) for (const e of aut) if (e.source === m.id) refs.add(e.target);
      n3.querySelector('#n2-detail').innerHTML = `<p class="eyebrow">N2 · proceso → módulo → decisión</p><strong>${esc(p.label)}</strong>
        <div class="kv"><dt>id</dt><dd class="mono">${esc(p.id)}</dd><dt>módulos</dt><dd class="mono">${ms.length}</dd><dt>subprocesos</dt><dd class="mono">${kids.length}</dd><dt>decisiones</dt><dd class="mono">${[...refs].join(' · ') || 'sin contrato que autorice'}</dd></div>
        <div class="symbol-cloud">${ms.map((m) => `<span class="badge amber">${esc(m.label)}</span>`).join('') || '<span class="dim">sin módulos implementa declarados</span>'}</div>`;
    };
    procs.sort((a, b) => (a.id.startsWith('P-') ? 1 : 0) - (b.id.startsWith('P-') ? 1 : 0) || impl.filter((e) => e.source === b.id).length - impl.filter((e) => e.source === a.id).length || a.id.localeCompare(b.id));
    const rows = procs.map((p) => `<button type="button" class="n3-row" data-proc="${esc(p.id)}"><span class="mono">${esc(p.label)}</span><span class="dim">${impl.filter((e) => e.source === p.id).length} módulos</span></button>`).join('');
    n3.innerHTML = `<div class="n2-grid"><div class="n2-list">${rows}</div><div class="n2-detail" id="n2-detail"><span class="dim">Selecciona un proceso para ver sus módulos y decisiones.</span></div></div>`;
    n3.querySelectorAll('[data-proc]').forEach((b) => b.addEventListener('click', () => {
      const p = procs.find((x) => x.id === b.dataset.proc);
      if (p) detail(p);
    }));
    const first = n3.querySelector('[data-proc]'); if (first) first.click();
    statsEl.textContent = `${fmtInt(lv.stats.nodes)} nodos · ${fmtInt(lv.stats.edges)} aristas · ${mods.length} módulos · ${decs.length} decisiones · detalle ${fmtInt(lv.stats.detail)}`;
    caption.textContent = `${lv.label} · ${procs.length} procesos · ${mods.length} módulos · ${decs.length} decisiones`;
    hint.textContent = 'N2 : procesos → módulos → decisión (explorador read-only)';
  }

  function renderLevel(id) {
    if (!hierarchy) return;
    const lv = hierarchy.levels.find((l) => l.id === id);
    if (!lv) return;
    levelsEl.querySelectorAll('[data-lvl]').forEach((b) => b.classList.toggle('is-on', b.dataset.lvl === id));
    n3.hidden = true;
    svg.style.display = '';
    focusEl.textContent = 'sin foco';
    edgeDetail.classList.remove('is-on');
    edgeDetail.innerHTML = '<span class="dim">Selecciona una flecha o un nodo del diagrama.</span>';
    if (id === 'N3') renderN3(lv); else if (id === 'N2') renderN2(lv); else drawLayered(lv);
    if (selected && (id === 'N2' || id === 'N3')) applyFocus(selected);
    window.__TGD_LEVEL__ = id;
  }

  const onStele = (e) => {
    const { kind, id } = e.detail || {};
    if (kind === 'changeset') selectEvent('changeset', id);
    else if (kind === 'reject') selectEvent('reject', id);
    else if (kind === 'incident') selectEvent('incident', id);
  };
  window.addEventListener('tgd:stele-select', onStele);
  viewButtons.forEach((b) => b.addEventListener('click', () => {
    const view = b.dataset.flowView;
    viewButtons.forEach((x) => x.classList.toggle('is-on', x === b));
    Object.entries(panels).forEach(([k, el]) => { if (el) el.hidden = k !== view; });
  }));

  // Movimiento REAL: el stream de sesión actualiza la estela; si no llegan
  // eventos, la vista conserva su último estado fechado (nunca animación falsa).
  try {
    eventStream = new EventSource(api.base + '/api/session/stream?scope=' + encodeURIComponent(ctx.scope));
    eventStream.addEventListener('session', (ev) => {
      try { liveSession = JSON.parse(ev.data); events = allEvents(); renderEvents(); } catch { /* sin cambio */ }
    });
  } catch { eventStream = null; }
  cleanup = () => { if (timer) clearInterval(timer); if (eventStream) eventStream.close(); document.removeEventListener('keydown', onDfdKey); window.removeEventListener('tgd:stele-select', onStele); };
  const prev = window.__TGD_CLEANUP__;
  window.__TGD_CLEANUP__ = () => { cleanup?.(); prev?.(); };

  Promise.all([
    api.get('/api/hierarchy', { scope: ctx.scope }),
    api.get('/api/flows', { scope: ctx.scope }),
    api.get('/api/session', { scope: ctx.scope, limit: 120 }),
  ]).then(([h, f, ss]) => {
    hierarchy = h; flows = f; liveSession = ss; events = allEvents();
    const stagesList = host.querySelector('#stages-list');
    if (stagesList && ss?.flow?.stages) stagesList.innerHTML = ss.flow.stages.map((x, i) => `<div class="board-cell ${x.status === 'activo' ? 'is-fresh' : ''}"><span class="eyebrow">${i + 1} · ${esc(x.label)}</span><strong>${fmtInt(x.count)}</strong><span class="small muted">${esc(x.simple || '')}</span><span class="mono-s dim">${esc(x.role)} · ${esc(x.status)} · último ${esc(shortDate(x.last_ts))}</span><a href="#/session" class="mono-s dim">ver evento</a></div>`).join('');
    const payloadRows = (f.flows || f.items || []).map((x) => `<tr><td class="mono">${esc(x.nivel || x.level || '')}</td><td>${esc(x.etiqueta || x.label || x.id || '')}</td><td class="small">${esc(x.composicion || x.payload || x.descripcion || 'sin payload nombrado')}</td><td class="mono-s dim">${esc(x.origen || x.source || '—')} → ${esc(x.destino || x.target || '—')}</td></tr>`).join('');
    const payloadTable = host.querySelector('#payload-table');
    if (payloadTable) payloadTable.innerHTML = payloadRows || '<tr><td colspan="4" class="dim">sin flujos con payload declarado</td></tr>';
    window.__TGD_HIERARCHY__ = h;
    hierChip.textContent = h.ok ? `jerarquía ${h.check.code}` : `ROJO ${h.check.code}`;
    hierChip.className = `check-chip ${h.ok ? 'green' : 'red'}`;
    const NIVEL_LLAMADO = { N0: 'Mapa general', N1: 'Procesos', N2: 'Procesos y módulos', N3: 'Módulos y archivos' };
    levelsEl.innerHTML = (h.levels || []).map((l) => `<button type="button" data-lvl="${esc(l.id)}" title="${esc(l.id)} · ${esc(NIVEL_LLAMADO[l.id] || '')}">${esc(l.id)} · ${esc(NIVEL_LLAMADO[l.id] || l.id)}</button>`).join('');
    levelsEl.querySelectorAll('[data-lvl]').forEach((b) => b.addEventListener('click', () => renderLevel(b.dataset.lvl)));
    if (!h.ok) {
      caption.textContent = 'JERARQUIA_DECRECIENTE';
      statsEl.textContent = h.check?.detail || '';
      svg.innerHTML = `<text x="20" y="30" fill="#dc6e64" font-size="11">ROJO: ${esc(h.check?.detail || '')}</text>`;
      return;
    }
    renderLevel(level);
    // F22-Q-V62 · agrupados por dominio con el criterio impreso: TGD =
    // P<número> y FRONT/P-FRONTEND; el resto son dominios sembrados de
    // ejemplo (bodega, caja, p_*). Derivado del id, nada inventado.
    const _esTgd = (p) => /^P\d+$/.test(p.id) || p.id === 'P-FRONTEND' || p.id === 'FRONT';
    const _filaProc = (p) => `<tr><td class="mono">${esc(p.id)}</td><td class="mono">${esc(p.level)}</td><td>${esc(p.name)}</td><td class="small dim">${esc(p.rol || '')}</td></tr>`;
    const _lps = f.processes || [];
    const rows = (_lps.some(_esTgd) ? `<tr><td colspan="4"><strong>TGD</strong> <span class="dim">(procesos P1…, FRONT)</span></td></tr>` + _lps.filter(_esTgd).map(_filaProc).join('') : '')
      + (_lps.some((p) => !_esTgd(p)) ? `<tr><td colspan="4"><strong>Otros dominios sembrados</strong> <span class="dim">(ejemplo: bodega, caja…)</span></td></tr>` + _lps.filter((p) => !_esTgd(p)).map(_filaProc).join('') : '');
    host.querySelector('#proc-table').innerHTML = rows || `<tr><td colspan="4" class="dim">sin procesos</td></tr>`;
  }).catch((e) => {
    hierChip.textContent = 'jerarquía no disponible';
    hierChip.className = 'check-chip red';
    caption.textContent = `jerarquía no disponible: ${e.code || e.message}`;
  });

  renderEvents();
  updateTourUI(null);

  // F22-Q-V62 · las 97: artefacto JSON de la última corrida (lectura
  // read-only vía /api/files/read); sin artefacto legible se declara
  // sin-dato, jamás un número tecleado. El mapa check-por-prueba es la
  // declaración de diseño de los slices B/C/D (solo donde la aserción es
  // de un defecto concreto); el resto ejercita la puerta o el completo.
  const BAT_CHECK = {
    P01: 'H02 (solo)', P06: 'NEW-01 (solo)', P07: 'H01 (solo)', P08: 'NEW-02 (solo)',
    P09: 'NEW-02 (solo)', P10: 'NEW-01 (solo)', P11: 'CHECKPOINTS (solo)',
    P12: 'H01 (solo)', P13: 'NEW-02 (solo)', P14: 'NEW-02 (solo, ×3 casos)',
    P15: 'H01 (solo)', 'P24.7': 'H02 (solo) + completo (verde total)',
    'P25.18': 'PREFLIGHT (solo, ×2)', 'P28.04': 'HONESTY (solo, f15)',
    P30: 'HONESTY (solo, f16)', P31: 'PATTERN (solo en el drift; completo en base/fin)',
    P36: 'guardián hardlink (sin validate)', P37: 'UTC-EXPLICITO (solo)',
    P38: 'F09 (solo, ×3 corridas de caché)',
  };
  api.get('/api/files/read', { path: 'taller/04_Evidencia_Correcciones/tgd_logs_v7_5/11_pruebas_activas_v7_5.json' }).then((f) => {
    const d = JSON.parse(f.text);
    const meta = host.querySelector('#battery-meta');
    const rowsEl = host.querySelector('#battery-rows');
    if (!meta || !rowsEl || !Array.isArray(d.pruebas)) return;
    meta.textContent = `última corrida ${d.fecha || '?'} · ${d.conformes}/${d.total} conformes · workers ${d.workers ?? '—'}`;
    const grupo = (id) => id.startsWith('P28.') ? 'P28 · familia f15'
      : (['P29', 'P30', 'P31', 'P32', 'P33', 'P34'].includes(id) ? 'P29–P34 · familia f16'
        : (['P36', 'P37', 'P38'].includes(id) ? 'P36–P38 · guardianes BATOPT'
        : (/^P(0[1-9]|1[0-6]|23|24)$/.test(id) ? 'P01–P24 · casos base y aceptación' : id.split('.')[0])));
    const checkDe = (id) => BAT_CHECK[id]
      || (id.startsWith('P28.') ? 'familia f15 (validate completo en su corrida)'
        : (['P29', 'P30', 'P31', 'P32', 'P33', 'P34'].includes(id)
          ? 'familia f16 (validate completo en su corrida)'
          : (/^P2[567]\./.test(id) ? 'la puerta (preflight / amend / broker)' : 'validate completo')));
    let html = ''; let gActual = null;
    for (const p of d.pruebas) {
      const g = grupo(p.id);
      if (g !== gActual) { gActual = g; html += `<tr><td colspan="7"><strong>${esc(g)}</strong></td></tr>`; }
      html += `<tr><td>${p.conforme ? '✓ conforme' : '✗ FALLA'}</td><td class="mono">${esc(p.id)}</td><td>${esc(p.ataque || '')}</td><td class="mono-s">${esc(checkDe(p.id))}</td><td class="mono-s">${esc(p.copias ?? '—')}</td><td class="mono-s">${esc(p.subprocesos ?? '—')}</td><td class="mono-s">${esc(p.segundos)}s</td></tr>`;
    }
    rowsEl.innerHTML = html || '<tr><td colspan="7" class="dim">sin pruebas en el artefacto</td></tr>';
  }).catch(() => {
    const meta = host.querySelector('#battery-meta');
    const rowsEl = host.querySelector('#battery-rows');
    if (meta) meta.textContent = 'sin dato de corrida';
    if (rowsEl) rowsEl.innerHTML = '<tr><td colspan="7" class="dim">sin dato: la última corrida no está en evidencia legible</td></tr>';
  });

  host.querySelector('#stele-filter').addEventListener('change', () => {
    stopTour();
    tour.i = -1;
    tour.active = false;
    renderEvents();
    updateTourUI(null);
  });
  playBtn.addEventListener('click', playTour);
  prevBtn.addEventListener('click', () => stepTour(-1));
  nextBtn.addEventListener('click', () => stepTour(1));
  speedEl.addEventListener('change', () => {
    tour.speed = Number(speedEl.value) || 1;
    if (tour.playing) startTourTimer();
  });
  const first = list.querySelector('[data-ev]');
  if (first) { const [k, id] = first.dataset.ev.split(':'); selectEvent(k, id, { keepTour: true }); }
}
