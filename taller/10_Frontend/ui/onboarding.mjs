// TGD · ui/onboarding.mjs — tour interactivo que exige clic en cada sección.
const STEPS = [
  { view: 'atlas', title: 'Atlas', text: 'El mapa del gobierno. Haz clic en Atlas para ver nodos, aristas y evidencia.' },
  { view: 'flow', title: 'Flujo', text: 'El DFD y la estela. Haz clic en Flujo para ver los niveles N0–N3 y recorrer eventos.' },
  { view: 'intake', title: 'Intake', text: 'Documento → reglas y propuesta. Haz clic en Intake; nada se escribe en el SSoT.' },
  { view: 'registry', title: 'Registro', text: 'Herramientas y contratos. Haz clic en Registro para ver qué está gobernado y qué no.' },
  { view: 'audit', title: 'Auditoría', text: 'Cada número con su check. Haz clic en Auditoría y abre un incidente.' },
  { view: 'harness', title: 'Harness', text: 'El entorno de la sesión. Haz clic en Harness para ver handoff, presupuesto y configs.' },
  { view: 'session', title: 'Sesión', text: 'Lo que pasó, con artefacto y sha. Haz clic en Sesión para ver el stream y el comparador.' },
];

let active = false;
let index = 0;
let onFinishCb = null;

function esc(v) {
  return String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}
function root() { return document.getElementById('onboarding-root'); }
function example() {
  const pill = document.getElementById('snapshot-pill')?.textContent || 'estado vivo';
  const gsh = document.getElementById('gsh-pill')?.textContent || '';
  return `Hoy: ${pill}${gsh ? ` · ${gsh}` : ''}.`;
}
function currentNav() { return document.querySelector(`#nav [data-view="${STEPS[index].view}"]`); }

function bubbleHTML() {
  const s = STEPS[index];
  return `<p class="eyebrow">tour · ${index + 1}/${STEPS.length}</p><h3>${esc(s.title)}</h3><p>${esc(s.text)}</p><p class="tiny dim">${esc(example())}</p>
    <div class="onb-actions"><button type="button" class="chip-btn" data-onb-skip>saltar tour</button><span class="mono-s dim">clic en la sección resaltada</span></div>`;
}

function build() {
  const r = root();
  if (!r) return;
  r.innerHTML = `<div class="onb-overlay" data-testid="onboarding"><div class="onb-ring" id="onb-ring"></div><div class="onb-bubble" id="onb-bubble">${bubbleHTML()}</div></div>`;
  r.querySelector('[data-onb-skip]').addEventListener('click', finish);
  syncOnboarding();
}

export function syncOnboarding() {
  if (!active) return;
  const nav = currentNav();
  const ring = document.getElementById('onb-ring');
  const bubble = document.getElementById('onb-bubble');
  if (!nav || !ring || !bubble) return;
  const r = nav.getBoundingClientRect();
  ring.style.left = `${Math.max(2, r.left - 5)}px`;
  ring.style.top = `${Math.max(2, r.top - 5)}px`;
  ring.style.width = `${r.width + 10}px`;
  ring.style.height = `${r.height + 10}px`;
  const left = Math.min(window.innerWidth - 410, r.right + 18);
  bubble.style.left = `${Math.max(10, left)}px`;
  bubble.style.top = `${Math.min(window.innerHeight - 230, Math.max(70, r.top - 20))}px`;
  bubble.innerHTML = bubbleHTML();
  bubble.querySelector('[data-onb-skip]').addEventListener('click', finish);
}

function advance() {
  if (!active) return;
  index += 1;
  try { localStorage.setItem('tgd.onboarded.progress', String(index)); } catch { /* noop */ }
  if (index >= STEPS.length) { final(); return; }
  build();
}

function final() {
  active = false;
  window.__TGD_ONBOARDING_ACTIVE__ = false;
  const r = root();
  if (!r) return;
  const overlay = r.querySelector('.onb-overlay');
  if (!overlay) return;
  const final = document.createElement('div');
  final.className = 'onb-final';
  final.innerHTML = `<p class="eyebrow">tour completado</p><h2>¿Quieres ver esto de nuevo?</h2><p>Puedes repetirlo desde el botón «¿cómo uso esto?» o desde el tour. El progreso queda guardado en este navegador.</p><div class="row"><button type="button" class="btn primary" data-onb-yes>sí, repetir</button><button type="button" class="btn ghost" data-onb-no>no, terminar</button></div>`;
  overlay.appendChild(final);
  final.querySelector('[data-onb-yes]').addEventListener('click', () => { index = 0; final.remove(); build(); });
  final.querySelector('[data-onb-no]').addEventListener('click', finish);
}

export function finish() {
  active = false;
  try { localStorage.setItem('tgd.onboarded', '1'); localStorage.setItem('tgd.onboarded.progress', String(STEPS.length)); } catch { /* noop */ }
  const r = root(); if (r) r.replaceChildren();
  document.removeEventListener('click', onClick, true);
  window.__TGD_ONBOARDING_ACTIVE__ = false;
  onFinishCb?.();
}

function onClick(ev) {
  if (!active || index >= STEPS.length) return;
  const b = ev.target.closest?.('[data-view]');
  if (!b) return;
  if (b.dataset.view !== STEPS[index].view) {
    ev.preventDefault(); ev.stopPropagation();
    const bubble = document.getElementById('onb-bubble');
    if (bubble) { bubble.classList.add('is-nudge'); setTimeout(() => bubble.classList.remove('is-nudge'), 260); }
    return;
  }
  setTimeout(advance, 220);
}

export function startOnboarding({ force = false, onFinish } = {}) {
  if (active) return;
  if (!force) {
    try { if (localStorage.getItem('tgd.onboarded') === '1') return; } catch { /* noop */ }
  }
  active = true; index = 0; onFinishCb = onFinish || null;
  build();
  document.addEventListener('click', onClick, true);
  window.__TGD_ONBOARDING_ACTIVE__ = true;
  window.__TGD_ONBOARDING__ = { step: () => index, finish, advance };
}
export function replayOnboarding(opts = {}) { return startOnboarding({ ...opts, force: true }); }
export function onboardingActive() { return active; }
