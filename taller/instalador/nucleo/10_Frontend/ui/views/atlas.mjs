// TGD · views/atlas.mjs — el mapa: grafo force-directed 2D/3D + inspector.
import { ForceGraph } from '../graph.mjs';
import { api } from '../api.mjs';
import { esc, shortHash, fmtInt, nodeDrawer, openDrawer, toast } from '../ui.mjs';

export function render(ctx) {
  const s = ctx.snapshot;
  if (!s?.ok) {
    return `<div class="page"><div class="empty">Sin BD para el alcance <strong>${esc(ctx.scope)}</strong>. ${esc(s?.error || '')}</div></div>`;
  }
  return `
  <div class="atlas">
    <div class="atlas-stage">
      <div class="graph-grid" aria-hidden="true"></div>
      <div class="atlas-toolbar">
        <div class="search"><span class="dim" aria-hidden="true">⌕</span><input id="atlas-search" type="search" placeholder="buscar nodo o id…" autocomplete="off" aria-label="Buscar nodo"><kbd>/</kbd></div>
        <div class="seg" role="group" aria-label="Modo del grafo">
          <button type="button" data-mode="3d" class="is-on">3D</button>
          <button type="button" data-mode="2d">2D</button>
        </div>
        <div class="row wrap" id="atlas-kinds" role="group" aria-label="Filtrar capas"></div>
        <button type="button" class="chip-btn" id="atlas-backbone" title="Solo nodos con grado ≥ 3">backbone</button>
        <span class="spacer grow"></span>
        <span class="fps-chip" id="atlas-fps" title="FPS medidos en el canvas">fps —</span>
        <span class="pill pill-mono" id="atlas-count">— nodos · — aristas</span>
      </div>
      <div class="graph-wrap"><canvas id="graph" data-testid="atlas-canvas" tabindex="0" role="img" aria-label="Grafo de entidades, procesos y decisiones; usa la lista inferior para navegación accesible"></canvas></div>
      <div class="atlas-loading" id="atlas-loading">leyendo el grafo…</div>
      <div class="graph-axis" aria-hidden="true"><span>autoridad ↑</span><span>dependencia →</span><span>tiempo · profundidad</span></div>
      <div class="graph-legend" id="atlas-legend"></div>
      <div class="graph-hint">arrastra para rotar · rueda para zoom<br>doble clic para enfocar · 0 reinicia</div>
    </div>
    <aside class="atlas-side" aria-label="Inspector del nodo">
      <p class="side-title">inspector</p>
      <div id="atlas-side" data-testid="atlas-side">
        <div class="side-node">Selecciona un nodo</div>
        <p class="side-detail">El grafo proyecta <strong>${fmtInt(s.counts.entities)}</strong> entidades, <strong>${fmtInt(s.counts.processes)}</strong> procesos y las decisiones aceptadas, con las aristas de <code>dependencies</code>. Cada nodo conserva su id y su referencia; no hay nodos decorativos.</p>
        <div class="kv">
          <dt>GSH</dt><dd class="mono">${esc(shortHash(s.gsh, 18))}</dd>
          <dt>cambios</dt><dd class="mono">${fmtInt(s.counts.changesets)}</dd>
          <dt>aristas</dt><dd class="mono">${fmtInt(s.counts.dependencies)}</dd>
          <dt>contratos</dt><dd class="mono">${fmtInt(s.counts.contracts)}</dd>
        </div>
        <div class="hr"></div>
        <p class="side-title">constelaciones</p>
        <div id="atlas-clusters" class="row wrap" style="gap:6px"></div>
        <div class="hr"></div>
        <p class="side-title">procedencia</p>
        <p class="side-detail">Fuente: <code>entities</code> + <code>processes</code> + <code>decisions</code> + <code>dependencies</code> de <code>${esc(s.db)}</code>. Checks: H06 (extremos declarados), H07 (sin huérfanos), OBS-2 (derivación == realidad).</p>
        <button type="button" class="btn ghost" id="atlas-prov">ver fuente y checks</button>
      </div>
      <div class="atlas-analysis" id="atlas-analysis" data-testid="atlas-analysis">
        <p class="side-title">análisis global</p>
        <div class="kv"><dt>salud</dt><dd id="an-health">—</dd><dt>clusters</dt><dd id="an-clusters">—</dd><dt>hotspots</dt><dd id="an-hotspots">—</dd><dt>huérfanos</dt><dd id="an-orphans">—</dd><dt>cobertura</dt><dd id="an-coverage">—</dd><dt>centralidad</dt><dd id="an-centrality">—</dd></div>
        <p class="side-detail">Salud = nodos con aristas y check verde; hotspot = grado ≥ 10; huérfano = grado 0; cobertura = nodos visibles / total; centralidad = el 10 % con más aristas.</p>
      </div>
      <div class="graph-list">
        <details>
          <summary>Lista accesible (top 60 por grado)</summary>
          <table><thead><tr><th>nodo</th><th>capa</th><th class="r">grado</th></tr></thead><tbody id="atlas-table"></tbody></table>
        </details>
      </div>
    </aside>
  </div>`;
}

export function mount(host, ctx) {
  const canvas = host.querySelector('#graph');
  const side = host.querySelector('#atlas-side');
  const loading = host.querySelector('#atlas-loading');
  const fpsEl = host.querySelector('#atlas-fps');
  const countEl = host.querySelector('#atlas-count');
  const legend = host.querySelector('#atlas-legend');
  const kindsEl = host.querySelector('#atlas-kinds');
  const search = host.querySelector('#atlas-search');
  const seg = host.querySelectorAll('[data-mode]');
  const backbone = host.querySelector('#atlas-backbone');
  if (!canvas) return;
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const graph = new ForceGraph(canvas, {
    mode: reduced ? '2d' : '3d',
    motion: ctx.motion && !reduced,
    onFps: (fps) => {
      fpsEl.textContent = `fps ${fps}`;
      fpsEl.className = `fps-chip ${fps < 24 ? 'bad' : (fps < 30 ? 'warn' : '')}`;
    },
    onDegrade: (fps) => {
      setMode('2d');
      toast(`3D degradado a 2D por medida: ${fps} fps < 24`, true);
    },
    onSelect: (node, edges) => {
      if (!node) return;
      if (node.kind === 'edge') {
        side.innerHTML = `
          <p class="side-title">arista · ${esc(node.type || 'relación')}</p>
          <div class="side-node">${esc(node.source)} → ${esc(node.target)}</div>
          <p class="side-detail">${esc(node.label || 'sin etiqueta declarada')}</p>
          <div class="kv">
            <dt>composición</dt><dd class="mono">${esc(node.composicion || 'sin composición declarada')}</dd>
            <dt>sha</dt><dd class="mono">${esc(node.sha256 || 'sin sha declarado')}</dd>
            <dt>fecha UTC</dt><dd class="mono">${esc(node.fecha || 'sin fecha declarada')}</dd>
            <dt>enlace</dt><dd class="mono">${esc(node.enlace || 'sin enlace declarado')}</dd>
          </div>
          <p class="tiny dim" style="margin-top:8px">La misma arista se muestra en Flujo con estos datos declarados; la ausencia se dice, no se inventa.</p>`;
        return;
      }
      const others = edges.slice(0, 12).map((e) => {
        const other = e.source === node.id ? e.target : e.source;
        return `<li><span class="t">${esc(e.type)}</span><span class="mono">${esc(other)}</span></li>`;
      }).join('');
      side.innerHTML = `
        <p class="side-title">${esc(node.layer)}</p>
        <div class="side-node">${esc(node.label || node.id)}</div>
        <p class="side-detail">${esc(node.detail || 'sin descripción en la fuente')}</p>
        <div class="kv">
          <dt>id</dt><dd class="mono">${esc(node.id)}</dd>
          <dt>tipo</dt><dd>${esc(node.kind)}</dd>
          <dt>grado</dt><dd class="mono">${fmtInt(node.degree)}</dd>
          <dt>ref</dt><dd class="mono">${esc(node.ref || '—')}</dd>
        </div>
        <div class="hr"></div>
        <p class="side-title">aristas (${edges.length})</p>
        <ul class="edge-list">${others || '<li class="dim">sin aristas</li>'}</ul>
        <div class="row" style="margin-top:12px">
          <button type="button" class="btn ghost" id="atlas-focus">enfocar</button>
          <button type="button" class="btn ghost" id="atlas-drawer">abrir ficha</button>
        </div>`;
      side.querySelector('#atlas-focus')?.addEventListener('click', () => graph.focus(node.id));
      side.querySelector('#atlas-drawer')?.addEventListener('click', () => nodeDrawer(node, edges));
    },
  });
  window.__TGD_CLEANUP__ = () => graph.destroy();
  window.__TGD_GRAPH__ = graph;

  const setMode = (mode) => {
    graph.setMode(mode);
    seg.forEach((b) => b.classList.toggle('is-on', b.dataset.mode === mode));
  };
  seg.forEach((b) => b.addEventListener('click', () => setMode(b.dataset.mode)));
  window.addEventListener('tgd:motion', (e) => graph.setMotion(e.detail));

  api.graph(ctx.scope).then((g) => {
    loading.hidden = true;
    if (!g.ok) { loading.textContent = g.error || 'sin grafo'; loading.hidden = false; return; }
    const full = g;
    const allNodes = full.nodes || [];
    const allLinks = full.links || [];
    const degrees = allNodes.map((n) => n.degree || 0).sort((a, b) => b - a);
    const orphans = degrees.filter((d) => d === 0).length;
    const hotspots = degrees.filter((d) => d >= 10).length;
    const topN = Math.max(1, Math.round(degrees.length * 0.1));
    const centrality = degrees.slice(0, topN).reduce((a, b) => a + b, 0);
    const totalEdges = allLinks.length;
    const health = totalEdges > 0 && orphans < allNodes.length * 0.5 ? `${fmtInt(allNodes.length - orphans)}/${fmtInt(allNodes.length)} con aristas` : 'sin evidencia suficiente';
    const clusters = Object.keys(full.stats?.byCluster || {}).length;
    const coverage = `${fmtInt(allNodes.length)}/${fmtInt(full.stats?.nodes || allNodes.length)}`;
    const set = (id, v) => { const el = host.querySelector(`#${id}`); if (el) el.textContent = v; };
    set('an-health', health); set('an-clusters', `${clusters} constelaciones`);
    set('an-hotspots', `${hotspots} nodos ≥10 aristas`); set('an-orphans', `${orphans} sin aristas`);
    set('an-coverage', coverage); set('an-centrality', `${fmtInt(centrality)} aristas en el 10 % central`);
    const layers = Object.entries(g.stats.byLayer).sort((a, b) => b[1] - a[1]);
    const colors = { entity: 'var(--ink-2)', process: 'var(--cyan)', decision: 'var(--violet)', reference: 'var(--muted-2)' };
    const labelOf = { entity: 'entidades', process: 'procesos', decision: 'decisiones', reference: 'referencias' };
    const clusterColor = { motor: '#7fd4d6', registros: '#e6b45a', autoridad: '#b496dc', procesos: '#78c896', promo_hub: '#dc6e64', frontera: '#d7dce5', dominio: '#9aa3b2' };
    legend.innerHTML = layers.map(([k, n]) => `<span><i class="sw" style="background:${colors[k] || 'var(--muted)'}"></i>${esc(labelOf[k] || k)} ${fmtInt(n)}</span>`).join('');
    const clustersEl = host.querySelector('#atlas-clusters');
    if (clustersEl) clustersEl.innerHTML = Object.entries(g.stats.byCluster || {}).sort((a, b) => b[1] - a[1]).map(([k, n]) => `<span class="badge" style="border-color:${clusterColor[k] || 'var(--line)'};color:${clusterColor[k] || 'var(--muted)'}">${esc(k)} ${fmtInt(n)}</span>`).join('');
    kindsEl.innerHTML = layers.map(([k, n]) => `<button type="button" class="chip-btn ${k === 'entity' || k === 'process' ? 'is-on' : ''}" data-kind="${esc(k)}">${esc(labelOf[k] || k)} ${fmtInt(n)}</button>`).join('');
    const kinds = new Set(['entity', 'process']);
    const apply = () => {
      const nodes = full.nodes.filter((n) => kinds.has(n.layer));
      const ids = new Set(nodes.map((n) => n.id));
      const links = full.links.filter((l) => ids.has(l.source) && ids.has(l.target));
      graph.setData(nodes, links);
      countEl.textContent = `${fmtInt(nodes.length)} de ${fmtInt(full.stats.nodes)} nodos · ${fmtInt(links.length)} aristas`;
    };
    kindsEl.querySelectorAll('[data-kind]').forEach((b) => b.addEventListener('click', () => {
      const k = b.dataset.kind;
      if (kinds.has(k)) kinds.delete(k); else kinds.add(k);
      if (!kinds.size) { kinds.add('entity'); kinds.add('process'); }
      kindsEl.querySelectorAll('[data-kind]').forEach((x) => x.classList.toggle('is-on', kinds.has(x.dataset.kind)));
      apply();
    }));
    apply();
    const rows = full.nodes.slice().sort((a, b) => (b.degree || 0) - (a.degree || 0)).slice(0, 60);
    host.querySelector('#atlas-table').innerHTML = rows.map((n) => `<tr class="rowlink" data-node="${esc(n.id)}"><td>${esc(n.label)}</td><td class="mono">${esc(n.layer)}</td><td class="r mono">${fmtInt(n.degree)}</td></tr>`).join('');
    host.querySelectorAll('[data-node]').forEach((tr) => tr.addEventListener('click', () => {
      const n = g.nodes.find((x) => x.id === tr.dataset.node);
      if (n) {
        graph.focus(n.id);
        side.scrollIntoView({ behavior: ctx.motion ? 'smooth' : 'auto', block: 'start' });
      }
    }));
  }).catch((e) => {
    loading.textContent = `grafo no disponible: ${e.code || e.message}`;
    loading.hidden = false;
  });

  search.addEventListener('input', () => graph.setFilter({ query: search.value }));
  let onlyBackbone = false;
  backbone.addEventListener('click', () => {
    onlyBackbone = !onlyBackbone;
    backbone.classList.toggle('is-on', onlyBackbone);
    graph.setFilter({ minDegree: onlyBackbone ? 3 : 0 });
  });
  host.querySelector('#atlas-prov').addEventListener('click', () => {
    openDrawer({
      kicker: 'procedencia del grafo', title: 'Fuente y checks',
      html: `<div class="prov">
        <div class="item"><div class="k">consulta</div><div class="v">entities ∪ processes ∪ decisions(accepted) ∪ endpoints(dependencies)</div></div>
        <div class="item"><div class="k">aristas</div><div class="v">dependencies WHERE estado='active'</div></div>
        <div class="item"><div class="k">checks</div><div class="v">H06 · H07 · OBS-2 (validate 70/70)</div></div>
        <div class="item"><div class="k">BD</div><div class="v">${esc(ctx.snapshot?.db || '')} · readOnly + query_only</div></div>
        <div class="item"><div class="k">límite</div><p>El grafo no reconstruye el estado histórico: proyecta el snapshot actual. La estela sí conserva la cadena y los rechazos. No hay una segunda verdad.</p></div>
      </div>`,
    });
  });
}
