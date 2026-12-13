// TGD · app.mjs — shell, router, estado de alcance y latido SSE.
import { api } from './api.mjs';
import { esc, shortHash, metricDrawer, openDrawer, closeDrawer, toast, badge } from './ui.mjs';
import { renderTimeline } from './timeline.mjs';
import { annotate, census, unknownTerms } from './glossary.mjs';
import { annotateCodes, codeCensus, decorateHelp, bindHelp, initSimple, applySimple, getSimple } from './help.mjs';
import { openGuide } from './guides.mjs';
import { startOnboarding, replayOnboarding, syncOnboarding, onboardingActive, finish } from './onboarding.mjs';

const VIEWS = [
  { id: 'atlas', n: '01', name: 'Atlas', d: 'mapa vivo del grafo', dSimple: 'mapa de relaciones', mod: () => import('./views/atlas.mjs') },
  { id: 'flow', n: '02', name: 'Flujo', d: 'DFD, cadena y estela', dSimple: 'flujo y recorrido', mod: () => import('./views/flow.mjs') },
  { id: 'intake', n: '03', name: 'Intake', d: 'documento → reglas', dSimple: 'documento a reglas', mod: () => import('./views/intake.mjs') },
  { id: 'registry', n: '04', name: 'Registro', d: 'herramientas y contratos', dSimple: 'herramientas y permisos', mod: () => import('./views/registry.mjs') },
  { id: 'audit', n: '05', name: 'Auditoría', d: 'cada número con su check', dSimple: 'números con comprobación', mod: () => import('./views/audit.mjs') },
  { id: 'harness', n: '06', name: 'Harness', d: 'IDE y adaptadores CLI', dSimple: 'entorno de la sesión', mod: () => import('./views/harness.mjs') },
  { id: 'session', n: '07', name: 'Sesión', d: 'observación en vivo', dSimple: 'observación en vivo', mod: () => import('./views/session.mjs') },
{ id: 'motor', n: '08', name: 'Motor', d: 'estado, cobertura y acciones del motor', dSimple: 'motor en vivo', mod: () => import('./views/motor.mjs') },
];

const state = {
  scope: localStorage.getItem('tgd.scope') === 'child' ? 'child' : 'parent',
  view: 'atlas',
  snapshot: null,
  chain: [],
  rejects: [],
  incidents: [],
  incidentsMeta: { total: 0, ultimo: null },
  metrics: [],
  motion: !window.matchMedia('(prefers-reduced-motion: reduce)').matches,
  stream: null,
  loadSeq: 0,
  lastStatus: null,
  lastLoadAt: 0,
  uiBuild: null,
  streamOk: true,
  streamDeadAt: 0,
};

const ctx = {
  api, state,
  get scope() { return state.scope; },
  get snapshot() { return state.snapshot; },
  get chain() { return state.chain; },
  get rejects() { return state.rejects; },
  get incidents() { return state.incidents; },
  get incidentsMeta() { return state.incidentsMeta; },
  get metrics() { return state.metrics; },
  get motion() { return state.motion; },
  navigate,
  reload: () => loadScope(state.scope, true),
  setScope,
  openDrawer,
  metricDrawer,
  toast,
};

function renderNav() {
  document.getElementById('nav').innerHTML = VIEWS.map((v) => `
    <button type="button" class="nav-item ${v.id === state.view ? 'is-on' : ''}" data-view="${v.id}" ${v.id === state.view ? 'aria-current="page"' : ''}>
      <span class="n">${v.n}</span>
      <span><span class="t">${esc(v.name)}</span><span class="d">${esc(getSimple() && v.dSimple ? v.dSimple : v.d)}</span></span>
    </button>`).join('');
  document.querySelectorAll('[data-view]').forEach((b) => b.addEventListener('click', () => navigate(b.dataset.view)));
}

function navigate(view) {
  if (!VIEWS.some((v) => v.id === view)) view = 'atlas';
  if (location.hash !== `#/${view}`) { location.hash = `#/${view}`; return; }
  render();
}

function setScope(scope) {
  if (scope !== 'child' && scope !== 'parent') return;
  state.scope = scope;
  localStorage.setItem('tgd.scope', scope);
  document.querySelectorAll('[data-scope]').forEach((b) => {
    const on = b.dataset.scope === scope;
    b.classList.toggle('is-on', on); b.setAttribute('aria-pressed', String(on));
  });
  loadScope(scope, true);
}

function currentView() {
  const id = (location.hash || '#/atlas').replace(/^#\//, '').split('?')[0];
  return VIEWS.some((v) => v.id === id) ? id : 'atlas';
}

function renderChrome() {
  document.getElementById('crumb-view').textContent = VIEWS.find((v) => v.id === state.view)?.name || 'Atlas';
  const s = state.snapshot;
  const pill = document.getElementById('snapshot-pill');
  if (s?.ok) {
    pill.textContent = `${s.scope === 'child' ? 'hijo' : 'padre'} · ${s.counts.changesets} cambios · ${s.counts.entities} entidades`;
    pill.className = 'pill pill-quiet';
    document.getElementById('gsh-pill').textContent = `${getSimple() ? 'huella' : 'GSH'} ${shortHash(s.gsh, 12)}`;
  } else {
    pill.textContent = s?.error || 'sin snapshot';
    pill.className = 'pill bad';
    document.getElementById('gsh-pill').textContent = getSimple() ? 'huella —' : 'GSH —';
  }
  document.querySelectorAll('[data-scope]').forEach((b) => {
    const on = b.dataset.scope === state.scope;
    b.classList.toggle('is-on', on); b.setAttribute('aria-pressed', String(on));
  });
  document.getElementById('live-dot').className = `dot ${!state.streamOk ? 'err' : (state.lastStatus ? 'on' : '')}`;
  const _horaDatos = state.lastLoadAt ? new Date(state.lastLoadAt).toLocaleTimeString() : '—';
  const _hace = state.lastLoadAt ? `${Math.max(0, Math.round((Date.now() - state.lastLoadAt) / 1000))}s` : '—';
  document.getElementById('rail-status').textContent = state.lastStatus
    ? `${getSimple() ? 'fuente' : 'SSoT'} ${shortHash(state.lastStatus.gsh, 8)} · ${state.lastStatus.at?.slice(11, 19) || '—'} · datos ${_horaDatos}${state.streamOk ? '' : ` · SIN VIVO — hace ${_hace} (reconectando)`}`
    : (state.streamOk ? 'conectando…' : `sin vivo · reintentando hace ${_hace}`);
}

async function loadScope(scope, rerender = false) {
  const seq = ++state.loadSeq;
  try {
    const [snapshot, chain, rejects, incidents, metrics] = await Promise.all([
      api.snapshot(scope), api.chain(scope, 260), api.rejects(scope, 160), api.incidents(scope, 120), api.metrics(scope),
    ]);
    if (seq !== state.loadSeq) return;
    state.snapshot = snapshot; state.chain = chain.items || []; state.rejects = rejects.items || [];
    state.incidents = incidents.items || [];
    state.incidentsMeta = { total: incidents.total || 0, ultimo: incidents.ultimo || null };
    state.metrics = metrics.items || [];
    state.lastLoadAt = Date.now();
    renderChrome();
    renderStele();
    if (rerender) render();
    startStream();
  } catch (e) {
    if (seq !== state.loadSeq) return;
    state.snapshot = { ok: false, error: e.code || 'ERROR', detalle: e.message, scope };
    renderChrome();
    toast(`No se pudo proyectar ${scope}: ${e.code || e.message}`, true);
    if (rerender) render();
  }
}

function renderStele() {
  const el = document.getElementById('timeline');
  renderTimeline(el, { chain: state.chain, rejects: state.rejects, incidents: state.incidents }, (ev) => {
    navigate('flow');
    setTimeout(() => window.dispatchEvent(new CustomEvent('tgd:stele-select', { detail: ev })), 80);
  });
  const sub = document.getElementById('timeline-sub');
  if (sub) sub.textContent = `${state.chain.length} cambios · ${state.rejects.length} rechazos · ${state.incidentsMeta.total || state.incidents.length} incidentes en BD · ${state.scope}`;
}

async function render() {
  state.view = currentView();
  if (onboardingActive() && state.view !== 'atlas') finish();
  closeDrawer();
  const ht = document.getElementById('help-tip');
  if (ht) { ht.classList.remove('on'); ht.hidden = true; }
  renderNav();
  document.getElementById('crumb-view').textContent = VIEWS.find((v) => v.id === state.view)?.name || 'Atlas';
  const host = document.getElementById('view');
  const mod = await VIEWS.find((v) => v.id === state.view).mod();
  if (window.__TGD_CLEANUP__) { try { window.__TGD_CLEANUP__(); } catch { /* noop */ } window.__TGD_CLEANUP__ = null; }
  const html = mod.render(ctx);
  const paint = () => {
    host.innerHTML = `${getSimple() ? '<div class="simple-banner">Modo simple activo: los códigos están traducidos y la densidad baja. Abre una métrica para ver bueno / malo / sin datos.</div>' : ''}${html}`;
    host.scrollTop = 0;
    if (mod.mount) mod.mount(host, ctx);
    annotate(document.body);
    annotateCodes(host);
    decorateHelp(document.body);
    bindHelp(document.body);
    refreshHelpCensus(host);
    window.dispatchEvent(new CustomEvent('tgd:annotated', { detail: { host } }));
    bindGlossaryObserver(host);
    syncOnboarding();
    window.__TGD_VIEW__ = state.view;
    if (!_sinGuia) maybeGuide(state.view);
    _sinGuia = false;
  };
  paint();
}

function refreshHelpCensus(host) {
  window.__TGD_GLOSSARY_CENSUS__ = census(host);
  window.__TGD_GLOSSARY_MISSING__ = unknownTerms(host);
  window.__TGD_GLOSSARY_SCAN__ = () => ({ census: census(document.getElementById('view')), missing: unknownTerms(document.getElementById('view')) });
  window.__TGD_CODE_CENSUS__ = codeCensus(host);
  window.__TGD_HELP_CENSUS__ = decorateHelp(host);
  window.__TGD_CODE_SCAN__ = () => codeCensus(document.getElementById('view'));
  window.__TGD_HELP_SCAN__ = () => decorateHelp(document.getElementById('view'));
  window.__TGD_REANNOTATE__ = () => {
    const v = document.getElementById('view');
    if (!v) return;
    annotate(document.body); annotateCodes(v); decorateHelp(document.body); bindHelp(document.body);
    refreshHelpCensus(v);
  };
}

function openCurrentGuide() {
  const view = state.view;
  openGuide(view, {
    onTour: () => {
      replayOnboarding({ onFinish: () => maybeGuide(currentView()) });
    },
  });
}

function maybeGuide(view) {
  if (onboardingActive()) return;
  try { if (localStorage.getItem('tgd.onboarded') !== '1') return; if (localStorage.getItem(`tgd.guide.${view}`) === '1') return; } catch { return; }
  if (document.querySelector('.guide-overlay')) return;
  setTimeout(() => {
    if (state.view !== view || onboardingActive() || document.querySelector('.guide-overlay')) return;
    openGuide(view, { onTour: () => replayOnboarding({ onFinish: () => maybeGuide(currentView()) }) });
  }, 650);
}

let glossaryObserver = null;
let glossaryTimer = null;
let glossaryBusy = false;
function bindGlossaryObserver(host) {
  if (glossaryObserver) glossaryObserver.disconnect();
  glossaryObserver = new MutationObserver(() => {
    // DEC-3: una sola pasada, con debounce; el anotador no se re-dispara a sí
    // mismo ni compite con el tooltip abierto.
    if (glossaryBusy || document.hidden) return;
    clearTimeout(glossaryTimer);
    glossaryTimer = setTimeout(() => {
      if (glossaryBusy || document.hidden) return;
      glossaryBusy = true;
      try {
        annotate(host);
        annotateCodes(host);
        decorateHelp(document.body);
        bindHelp(document.body);
        refreshHelpCensus(host);
        window.dispatchEvent(new CustomEvent('tgd:annotated', { detail: { host } }));
      } finally {
        glossaryBusy = false;
      }
    }, 140);
  });
  glossaryObserver.observe(host, { childList: true, subtree: true });
}

function startStream() {
  if (state.stream) state.stream.close();
  const wave = document.getElementById('live-wave');
  const beat = () => {
    if (!wave || !state.motion) return;
    wave.classList.add('beat');
    setTimeout(() => wave.classList.remove('beat'), 220);
  };
  state.stream = api.stream(state.scope, (st) => {
    state.lastStatus = st;
    state.streamOk = true; state.streamDeadAt = 0;
    if (st.ui_build) {
      if (state.uiBuild && st.ui_build !== state.uiBuild) {
        state.uiBuild = st.ui_build;
        const a = document.activeElement;
        const dr = document.getElementById('drawer');
        if (!document.hidden && !(a && ['INPUT', 'SELECT', 'TEXTAREA'].includes(a.tagName)) && !(dr && !dr.hidden)) { location.reload(); return; }
      } else state.uiBuild = st.ui_build;
    }
    renderChrome();
    beat();
    if (state.snapshot?.ok && st.gsh && st.gsh !== state.snapshot.gsh) {
      if (!state._pendingReload) {
        state._pendingReload = true;
        setTimeout(() => { state._pendingReload = false; softRefresh(); }, 400);
      }
    }
  }, () => {
    state.streamOk = false;
    if (!state.streamDeadAt) state.streamDeadAt = Date.now();
    renderChrome();
  }, (a) => {
    state.streamOk = true; state.streamDeadAt = 0;
    window.__TGD_ACTIVITY__ = [...(window.__TGD_ACTIVITY__ || []).slice(-40), a];
    const el = document.getElementById('live-activity');
    if (el) el.textContent = `${a.method} ${a.path} · ${a.status}`;
    const dot = document.getElementById('live-dot');
    if (dot) dot.className = 'dot on';
    beat();
  });
}

function bindChrome() {
  document.querySelectorAll('[data-scope]').forEach((b) => b.addEventListener('click', () => setScope(b.dataset.scope)));
  document.getElementById('btn-motion').addEventListener('click', (e) => {
    state.motion = !state.motion;
    e.currentTarget.setAttribute('aria-pressed', String(!state.motion));
    e.currentTarget.textContent = state.motion ? 'calma' : 'movimiento';
    document.documentElement.style.setProperty('--motion', state.motion ? '1' : '0');
    window.dispatchEvent(new CustomEvent('tgd:motion', { detail: state.motion }));
    toast(state.motion ? 'Movimiento activo' : 'Movimiento reducido');
  });
  document.getElementById('btn-simple').addEventListener('click', () => {
    const next = !getSimple();
    applySimple(next);
    renderNav();
    render();
    toast(next ? 'Modo simple: códigos traducidos' : 'Modo técnico: códigos visibles');
  });
  document.getElementById('btn-guide').addEventListener('click', openCurrentGuide);
  document.getElementById('btn-ports').addEventListener('click', async () => {
    try {
      const h = await api.get('/api/healthy');
      const rows = Object.entries(h.ports || {}).map(([k, v]) => `<div class="item"><div class="k">${esc(k)}</div><div class="v">ui ${v.ui} · gateway ${v.gateway}</div></div>`).join('');
      openDrawer({
        kicker: 'puertos', title: 'Declarados, no habituales',
        html: `<div class="prov">${rows}
          <div class="item"><div class="k">ahora</div><div class="v">UI ${esc(location.port || '?')} · gateway ${esc(h.ports?.[h.profile]?.gateway || '?')}</div></div>
          <div class="item"><div class="k">verificación</div><p>Antes de abrir, <code>start.mjs</code> comprueba que cada puerto esté libre y que no sea 3000/5173/8080/8000. El check reproducible es <code>node tools/check.mjs --ports</code>; el resultado se guarda en <code>estado/FRONTEND_233/PORTS.json</code>.</p></div>
          <div class="item"><div class="k">bind</div><div class="v">127.0.0.1 · sin exposición de red</div></div></div>`,
      });
    } catch (e) { toast(`Puertos: ${e.code || e.message}`, true); }
  });
  document.getElementById('timeline-expand').addEventListener('click', () => navigate('flow'));
  document.addEventListener('click', (e) => {
    if (e.target.closest('[data-close-drawer]')) closeDrawer();
    const prov = e.target.closest('[data-prov]');
    if (prov) {
      try { metricDrawer(JSON.parse(prov.dataset.prov)); } catch { /* noop */ }
    }
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') { closeDrawer(); return; }
    const tag = (e.target.tagName || '').toLowerCase();
    if (['input', 'textarea', 'select'].includes(tag) || e.target.isContentEditable) return;
    if (e.key === '/' && state.view === 'atlas') {
      const s = document.querySelector('#atlas-search'); if (s) { e.preventDefault(); s.focus(); }
    }
    const i = Number(e.key);
    if (i >= 1 && i <= VIEWS.length && !e.metaKey && !e.ctrlKey && !e.altKey) navigate(VIEWS[i - 1].id);
  });
  window.addEventListener('hashchange', () => render());
  window.addEventListener('tgd:motion', () => { /* vistas pueden reaccionar */ });
}

// Refresco suave (ADR-HQ-ACTUALIZACION-AUTO): las vistas se mantienen al
// dia sin pedirlo, pero nunca a costa de lo que el usuario esta haciendo:
// con foco en un campo, con el drawer abierto o con la pestana oculta no
// se re-renderiza; en Sesion solo se refresca la chrome (ella hace polling).
let _sinGuia = false;
function softRefresh() {
  if (document.hidden) return;
  _sinGuia = true;
  setTimeout(() => { _sinGuia = false; }, 20000);
  const a = document.activeElement;
  if (a && ['INPUT', 'SELECT', 'TEXTAREA'].includes(a.tagName)) return;
  const dr = document.getElementById('drawer');
  if (dr && !dr.hidden) return;
  loadScope(state.scope, state.view !== 'session');
}

async function boot() {
  initSimple();
  bindChrome();
  state.view = currentView();
  renderNav();
  await loadScope(state.scope, false);
  render();
  setInterval(softRefresh, 30000);
  setInterval(() => { if (!state.streamOk && state.lastLoadAt) renderChrome(); }, 5000);
  setTimeout(() => {
    let onboarded = false;
    try { onboarded = localStorage.getItem('tgd.onboarded') === '1'; } catch { /* noop */ }
    if (!onboarded && currentView() === 'atlas') {
      startOnboarding({ onFinish: () => maybeGuide(currentView()) });
    }
  }, 850);
}

boot();
