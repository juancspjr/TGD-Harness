// TGD · ui/guides.mjs — guías por vista con capturas reales (antes/después).
const ASSET = '/assets/guides/';
const GUIDES = {
  atlas: {
    title: 'Atlas', intro: 'El mapa del gobierno: nodos, aristas y evidencia.',
    steps: [
      { title: '1 · Mira el mapa', body: 'Cada nodo es una entidad, proceso, decisión o referencia. El color indica la capa; el tamaño, su grado. No es una decoración: cada arista viene de la BD.', before: 'atlas-before.png', after: 'atlas-after.png' },
      { title: '2 · Abre un nodo', body: 'Haz clic en un nodo. El inspector de la derecha muestra su tipo, sus aristas y la evidencia. Si no hay detalle en la fuente, lo dice.', before: 'atlas-before.png', after: 'atlas-after.png' },
      { title: '3 · Comprueba la fuente', body: 'El pie del inspector trae el check y el sha. Un nodo sin check no se presenta como verdad.', before: 'atlas-after.png', after: 'atlas-after.png' },
    ],
  },
  flow: {
    title: 'Flujo', intro: 'El plano (DFD) y la película (estela) de la sesión.',
    steps: [
      { title: '1 · Elige el nivel', body: 'N0 agrega clústeres; N1 muestra procesos raíz; N2 baja a módulos y decisiones; N3 llega a archivo y símbolo. La jerarquía debe crecer.', before: 'flow-before.png', after: 'flow-after.png' },
      { title: '2 · Recorre la sesión', body: 'Pulsa «recorrer» para abrir los eventos en orden. Verás el paso, el tipo y la explicación; si el evento cita un proceso, su nodo se enciende.', before: 'flow-before.png', after: 'flow-after.png' },
      { title: '3 · Inspecciona una flecha', body: 'Haz clic en una flecha o nodo. La ficha muestra origen, destino, nivel y check. El botón «expandir» abre el DFD completo; Escape cierra.', before: 'flow-after.png', after: 'flow-after.png' },
    ],
  },
  intake: {
    title: 'Intake', intro: 'Documento → reglas citadas, gaps y propuesta. Nunca escribe el SSoT.',
    steps: [
      { title: '1 · Carga el documento', body: 'Sube un archivo real o pega el README. El upload solo escribe en estado/INTAKE_234/uploads y devuelve sha + recibo.', before: 'intake-before.png', after: 'intake-after.png' },
      { title: '2 · Analiza', body: 'Pulsa «analizar». Verás suficiencia M0–M4, reglas con cita, entidades y gaps. Un gap no se cierra solo: se declara.', before: 'intake-before.png', after: 'intake-after.png' },
      { title: '3 · Crea la propuesta', body: '«crear propuesta gobernada» deja un JSON fuera del SSoT. La puerta es preflight → amend --expect-hash; la UI no instala.', before: 'intake-after.png', after: 'intake-after.png' },
    ],
  },
  registry: {
    title: 'Registro', intro: 'Herramientas, contratos y lo que aún no tiene contrato.',
    steps: [
      { title: '1 · Lee el censo', body: 'Cada fila declara si está gobernada, si tiene contrato AST y si su señal está viva. Las que no tienen contrato se muestran aparte.', before: 'registry-before.png', after: 'registry-after.png' },
      { title: '2 · Abre una ficha', body: 'El detalle muestra fuente, contrato, negativa y ADR. Si falta una pieza, la propuesta no debe entrar.', before: 'registry-before.png', after: 'registry-after.png' },
      { title: '3 · Propón sin instalar', body: 'Una propuesta se guarda fuera del SSoT con sha y gate. No se instala desde la UI; la puerta decide.', before: 'registry-after.png', after: 'registry-after.png' },
    ],
  },
  audit: {
    title: 'Auditoría', intro: 'Cada número con su check y su procedencia.',
    steps: [
      { title: '1 · Elige una métrica', body: 'Cada tarjeta abre su check, la fuente, el artefacto y el sha. Si el check no existe, el número no se presenta como verdad.', before: 'audit-before.png', after: 'audit-after.png' },
      { title: '2 · Abre un incidente', body: 'La lista de la izquierda conserva la lista; el expediente de la derecha muestra antes/después, sesión, comando y sha.', before: 'audit-before.png', after: 'audit-after.png' },
      { title: '3 · Reconstruye 3 casos', body: '«recorrer 3 casos» deja los tres a la vista y añade anterior/siguiente. «ver pasos 1 a 1» revela el razonamiento registrado, no lo inventa.', before: 'audit-after.png', after: 'audit-after.png' },
    ],
  },
  harness: {
    title: 'Harness', intro: 'El entorno donde corre la sesión: handoff, presupuesto y configs.',
    steps: [
      { title: '1 · Mira el semáforo', body: 'El harness detectado se muestra con su confianza. Si falta AGENTS.md, handoff o presupuesto, aparece una alerta alta.', before: 'harness-before.png', after: 'harness-after.png' },
      { title: '2 · Revisa el handoff', body: 'El handoff es el punto de retorno. Si no existe, la vista lo dice; al crearlo, la alerta desaparece.', before: 'harness-before.png', after: 'harness-after.png' },
      { title: '3 · No confundas instalado con usado', body: 'La matriz separa adaptadores instalados, usados y configurados. La UI no instala nada; solo lee el entorno.', before: 'harness-after.png', after: 'harness-after.png' },
    ],
  },
  session: {
    title: 'Sesión', intro: 'Lo que pasó, con artefacto y sha; no lo que el agente “dice” que hace.',
    steps: [
      { title: '1 · Mira si está activa', body: 'Si no hay artefactos nuevos en 30 s, la vista dice «sesión inactiva» y fecha el histórico. No muestra el último ciclo como si fuera ahora.', before: 'session-before.png', after: 'session-after.png' },
      { title: '2 · Filtra y busca', body: 'Filtra por tipo, gravedad o módulo; busca PREFLIGHT. El contador dice cuántos ves de cuántos hay: un filtro que no reduce se marca.', before: 'session-before.png', after: 'session-after.png' },
      { title: '3 · Abre el antes/después', body: 'Selecciona un cambio, una negativa o una decisión. Verás hashes, operaciones y checks; si no hay archivos, se declara «sin evidencia de archivos completos».', before: 'session-after.png', after: 'session-after.png' },
      { title: '4 · Exporta o alerta', body: 'Exporta un ZIP ≤50 MB con manifiesto y sha; impórtalo para verificar el orden. Activa banner in-page y, si quieres, notificación del navegador.', before: 'session-after.png', after: 'session-after.png' },
    ],
  },
};

export function getGuide(view) { return GUIDES[view] || GUIDES.atlas; }

export function openGuide(view, { onClose, onTour } = {}) {
  const g = getGuide(view);
  const root = document.getElementById('guide-root');
  if (!root) return null;
  let i = 0;
  const overlay = document.createElement('div');
  overlay.className = 'guide-overlay';
  overlay.dataset.testid = 'guide-overlay';
  overlay.innerHTML = `<section class="guide-panel" role="dialog" aria-modal="true" aria-labelledby="guide-title">
    <div class="guide-head"><div><p class="eyebrow">guía · ${escape(g.title)}</p><h2 id="guide-title">¿Cómo uso esto?</h2><p class="small muted">${escape(g.intro)}</p></div><button type="button" class="icon-btn" data-guide-close aria-label="Cerrar guía">cerrar</button></div>
    <div class="guide-steps"></div><div class="guide-body" id="guide-body"></div>
    <div class="guide-foot"><button type="button" class="chip-btn" data-guide-prev>← anterior</button><button type="button" class="chip-btn" data-guide-next>siguiente →</button><span class="spacer"></span><button type="button" class="link-btn" data-guide-tour>repetir tour</button><button type="button" class="btn primary" data-guide-ok>entendido</button></div>
  </section>`;
  root.replaceChildren(overlay);
  const stepsEl = overlay.querySelector('.guide-steps');
  const bodyEl = overlay.querySelector('#guide-body');
  const render = () => {
    stepsEl.innerHTML = g.steps.map((s, n) => `<button type="button" class="${n === i ? 'is-on' : ''}" data-guide-step="${n}">${n + 1}</button>`).join('');
    stepsEl.querySelectorAll('[data-guide-step]').forEach((b) => b.addEventListener('click', () => { i = Number(b.dataset.guideStep); render(); }));
    const s = g.steps[i];
    bodyEl.innerHTML = `<div><h3>${escape(s.title)}</h3><p>${escape(s.body)}</p></div>
      <div class="guide-media">
        <figure><img src="${ASSET}${escape(s.before)}" alt="Ejemplo real antes" loading="lazy"><figcaption>antes · captura real</figcaption></figure>
        <figure><img src="${ASSET}${escape(s.after)}" alt="Ejemplo real después" loading="lazy"><figcaption>después · captura real</figcaption></figure>
      </div>`;
    overlay.querySelector('[data-guide-prev]').disabled = i === 0;
    overlay.querySelector('[data-guide-next]').disabled = i === g.steps.length - 1;
  };
  const close = () => {
    try { localStorage.setItem(`tgd.guide.${view}`, '1'); } catch { /* noop */ }
    root.replaceChildren();
    onClose?.();
  };
  overlay.querySelector('[data-guide-close]').addEventListener('click', close);
  overlay.querySelector('[data-guide-ok]').addEventListener('click', close);
  overlay.querySelector('[data-guide-prev]').addEventListener('click', () => { if (i > 0) { i -= 1; render(); } });
  overlay.querySelector('[data-guide-next]').addEventListener('click', () => { if (i < g.steps.length - 1) { i += 1; render(); } });
  overlay.querySelector('[data-guide-tour]').addEventListener('click', () => { close(); onTour?.(); });
  overlay.addEventListener('click', (e) => { if (e.target === overlay) close(); });
  render();
  window.__TGD_GUIDE__ = { view, step: () => i, close };
  return { close };
}

function escape(v) {
  return String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}
