// TGD · views/session.mjs — observación de la sesión como proyección read-only.
import { api } from '../api.mjs';
import { esc, fmtInt, shortDate, shortHash, badge, toast, ago, zoneLabel } from '../ui.mjs';
import { metricDrawer, openDrawer } from '../ui.mjs';
import { layoutLayered } from '../diagram.mjs';

const KIND = {
  changeset: 'cambio', abort: 'abortado', negative: 'negativa', decision: 'decisión',
  check: 'check', incident: 'hallazgo', proposal: 'propuesta', session: 'sesión',
};
const KIND_CLASS = {
  changeset: 'cyan', abort: 'amber', negative: 'red', decision: 'violet',
  check: '', incident: 'red', proposal: 'amber', session: '',
};
const ALERT_KEY = 'tgd.session.alerts';
const SEV_LABEL = { info: 'info', warn: 'aviso', red: 'rojo' };

function loadAlerts() {
  try { return { negative: true, check: true, handoff: true, decision: false, ...JSON.parse(localStorage.getItem(ALERT_KEY) || '{}') }; }
  catch { return { negative: true, check: true, handoff: true, decision: false }; }
}
function saveAlerts(a) { try { localStorage.setItem(ALERT_KEY, JSON.stringify(a)); } catch { /* noop */ } }

function eventRow(e, selected) {
  return `<li class="sess-event ${selected ? 'is-on' : ''}" data-ev="${esc(e.id)}" data-testid="session-event" tabindex="0" role="button">
    <span class="sess-time mono-s dim">${esc(shortDate(e.ts))}</span>
    <span class="dot-sev ${esc(e.severity)}" aria-label="gravedad ${esc(e.severity)}"></span>
    <span class="sess-kind"><span class="badge ${KIND_CLASS[e.kind] || ''}">${esc(KIND[e.kind] || e.kind)}</span>${e.guard_expected ? '<span class="badge">guard read-only (esperado)</span>' : ''}</span>
    <span class="sess-title" title="${esc(e.title || e.id)}">${esc(e.title_simple || e.title || e.id)}</span>
    <span class="sess-mod mono-s dim" title="${esc(e.module_explain || '')}">${esc(e.module_explain || e.module || 'sin módulo declarado')}</span>
    <span class="sess-sha mono-s dim" title="${esc(e.sha_tooltip || '')}">${esc(e.sha ? shortHash(e.sha, 10) : 'sin sha')}</span>
  </li>`;
}

function diffHTML(e, snap) {
  if (!e) {
    const d = snap.diffs?.[0];
    if (!d) return `<div class="empty"><strong>No hay snapshot de archivo completo en este caso.</strong>
      <p class="small muted" style="margin-top:6px">El monitor conserva hashes, operaciones y checks; no copia archivos completos. Por eso el antes/después real no existe aquí, y no se inventa.</p>
      <p class="tiny dim" style="margin-top:6px">Qué lo produciría: un snapshot antes/después firmado por la puerta, enlazado al sha del changeset. Mientras no exista, esta explicación es la evidencia honesta.</p>
      <p class="tiny dim"><a href="#/audit">ver checks y procedencia</a> · <a href="#/registry">ver contratos</a></p></div>`;
    e = { id: `cs:${d.changeset_id}` };
  }
  if (e.kind === 'decision' && e.branch) {
    return `<div class="branch-detail"><p class="eyebrow">decisión</p><h3>${esc(e.branch.title)}</h3>
      <p class="small muted">${esc(e.branch.reason || 'sin razón registrada')}</p>
      <div class="kv"><dt>artefacto</dt><dd class="mono">${esc(e.branch.artifact || 'sin referencia')}</dd><dt>justificación</dt><dd>${e.branch.needs_reason ? '<span class="badge red">sin justificación</span>' : '<span class="badge green">razón + artefacto</span>'}</dd></div>
      <p class="eyebrow" style="margin-top:12px">opciones</p><ul class="branch-options">${(e.branch.options || []).map((o) => `<li><span class="badge ${o.kind === 'descartada' ? 'red' : 'amber'}">${esc(o.kind)}</span> ${esc(o.text)} <span class="mono-s dim">${esc(o.ref || '')}</span></li>`).join('') || '<li class="dim">sin opciones registradas</li>'}</ul></div>`;
  }
  if (e.kind === 'negative') {
    return `<div class="branch-detail"><p class="eyebrow">negativa</p><h3>${esc(e.title)}</h3><p>${esc(e.detail || '')}</p>
      <div class="kv"><dt>artefacto</dt><dd class="mono">${esc(e.artifact?.ref || '—')}</dd><dt>sha</dt><dd class="mono">${esc(e.sha || 'sin sha')}</dd><dt>módulo</dt><dd class="mono">${esc(e.module || '—')}</dd></div>
      <p class="tiny dim">Esta negativa no se oculta: es el motivo por el que el cambio no entró.</p>
      <p class="tiny dim">No hay snapshot antes/después de archivos completos: la negativa conserva el rechazo, no el contenido. Qué lo produciría: un snapshot firmado por la puerta enlazado a este evento.</p>
      <p class="tiny dim"><a href="#/audit">ver procedencia y checks</a></p></div>`;
  }
  if (e.kind === 'incident') {
    return `<div class="branch-detail"><p class="eyebrow">hallazgo</p><h3>${esc(e.title)}</h3><p>${esc(e.detail || '')}</p>
      <div class="kv"><dt>artefacto</dt><dd class="mono">${esc(e.artifact?.ref || '—')}</dd><dt>salida sha</dt><dd class="mono">${esc(e.sha || 'sin sha')}</dd></div>
      <div class="beforeafter"><div><p class="eyebrow">antes</p><div class="code-block">${esc(String(e.before || 'sin registro').slice(0, 1600))}</div></div>
      <div><p class="eyebrow">después</p><div class="code-block">${esc(String(e.after || 'sin registro').slice(0, 1600))}</div></div></div>
      <p class="tiny dim">Fragmento de estado registrado; no es un diff de archivos completos.</p></div>`;
  }
  if (e.kind === 'check') {
    return `<div class="branch-detail"><p class="eyebrow">check</p><h3>${esc(e.title)}</h3><p>${esc(e.detail || '')}</p>
      <div class="kv"><dt>artefacto</dt><dd class="mono">${esc(e.artifact?.ref || '—')}</dd><dt>sha</dt><dd class="mono">${esc(e.sha || 'sin sha')}</dd><dt>resultado</dt><dd>${esc(e.severity === 'red' ? 'ROJO' : 'sin fallo visible')}</dd></div></div>`;
  }
  const id = String(e.id || '').replace(/^cs:/, '');
  const d = (snap.diffs || []).find((x) => String(x.changeset_id) === id) || null;
  if (!d) {
    // Los eventos de sesión/propuesta no son operaciones: decir solo "no tiene
    // hash" parece un fallo. Se muestra su procedencia real y, si el evento
    // trae antes/después (hallazgo), se pintan aquí mismo.
    const tiene = e.before || e.after;
    return `<div class="empty"><strong>${tiene ? 'Antes / después del hallazgo' : 'Evento sin hashes de operación: no es un changeset'}</strong>
      <p class="tiny dim" style="margin-top:6px">id ${esc(e.id || 'sin id')} · tipo ${esc(e.kind || 'sin tipo')} · fuente ${esc(e.source || 'monitor')} · sha ${esc(e.sha || 'sin sha')}</p>
      ${tiene ? `<div class="beforeafter" style="margin-top:8px"><div><p class="eyebrow">antes</p><div class="code-block">${esc(String(e.before || 'sin registro').slice(0, 1200))}</div></div><div><p class="eyebrow">después</p><div class="code-block">${esc(String(e.after || 'sin registro').slice(0, 1200))}</div></div></div>` : '<p class="small muted" style="margin-top:6px">Las sesiones y propuestas no llevan state_hash_before/after: ese par solo existe en changesets y en hallazgos. No se inventa un diff.</p>'}
      <p class="tiny dim" style="margin-top:6px"><a href="#/audit">ver incidentes reconstruibles y procedencia</a></p></div>`;
  }
  return `<div class="branch-detail">
    <p class="eyebrow">comparador · changeset #${esc(d.changeset_id)}</p>
    <h3>${esc(d.motivo || 'sin motivo')}</h3>
    <div class="beforeafter">
      <div><p class="eyebrow">antes</p><div class="hash-block">${esc(d.before || 'sin hash antes')}</div></div>
      <div><p class="eyebrow">después</p><div class="hash-block">${esc(d.after || 'sin hash después')}</div></div>
    </div>
    <div class="kv">
      <dt>artefacto</dt><dd class="mono">changesets#${esc(d.changeset_id)}</dd>
      <dt>operaciones</dt><dd class="mono">${esc(d.ops ?? '—')}</dd>
      <dt>spec sha</dt><dd class="mono">${esc(d.spec_sha256 || 'no persistida')}</dd>
      <dt>veredicto</dt><dd>${esc(d.outcome?.veredicto_final || 'sin outcome')}</dd>
      <dt>checks actuales</dt><dd class="mono">${esc((snap.checks || []).filter((c) => c.severity === 'red').length)} rojos de ${esc((snap.checks || []).length)} · sin snapshot por changeset</dd>
      <dt>ops/usos</dt><dd class="mono">${esc(d.outcome?.n_ops ?? '—')} / ${esc(d.outcome?.n_usos ?? '—')}</dd>
    </div>
    <p class="evidence-note"><strong>sin evidencia de archivos completos</strong> · D-2: el monitor compara hashes, operaciones y checks; no captura snapshots de archivos. Las métricas de la operación son ops/usos, no un faro histórico.</p>
  </div>`;
}

export function render(ctx) {
  const s = ctx.snapshot;
  return `
  <div class="page session-page">
    <div class="page-head">
      <div>
        <p class="eyebrow">sesión · ${esc(ctx.scope)}</p>
        <h1 class="h-serif h-xl">Qué está pasando, con fuente</h1>
        <p class="lead">Proyección read-only de la sesión: cambios, negativas, checks, decisiones y diffs de hashes. No hay introspección del harness ni métricas de consumo no gobernadas (D-1 · D-3).</p>
      </div>
      <span class="spacer"></span>
      <div class="row wrap">
        ${badge(s?.counts?.changesets ? `${fmtInt(s.counts.changesets)} cambios` : 'cambios —', 'cyan')}
        ${badge('sin tokens/coste', 'amber')}
      </div>
    </div>

    <div class="session-live" id="session-live" data-testid="session-live">
      <span class="dot" id="session-live-dot"></span>
      <strong id="session-live-title">cargando sesión…</strong>
      <span class="mono-s dim" id="session-live-age">—</span>
      <span class="spacer"></span>
      <span class="mono-s dim">fuente: artefactos + SSE de actividad</span>
    </div>
    <div class="session-banner" id="session-banner" hidden data-testid="session-banner"></div>
    <div class="session-now" id="session-now" data-testid="session-now">
      <div class="now-cell"><p class="eyebrow">sesión actual</p><strong id="now-id">—</strong><span class="mono-s dim" id="now-meta">—</span></div>
      <div class="now-cell"><p class="eyebrow">actividad</p><strong id="now-state">—</strong><span class="mono-s dim" id="now-stage">—</span></div>
      <div class="now-cell now-events"><p class="eyebrow">últimos eventos</p><div id="now-events">—</div></div>
    </div>
    <div class="sess-clocks" id="sess-clocks" data-testid="sess-clocks">
      <div class="sess-clock">
        <p class="eyebrow">reloj del agente · artefactos</p>
        <strong id="clock-agent">—</strong>
        <span class="mono-s dim" id="clock-agent-src">changesets · negativas · hallazgos · decisiones · checks</span>
      </div>
      <div class="sess-clock">
        <p class="eyebrow">reloj del monitor · gateway</p>
        <strong id="clock-monitor">—</strong>
        <span class="mono-s dim" id="clock-monitor-src">el propio monitor consulta cada 2 s; NO es trabajo del agente</span>
      </div>
      <div class="sess-clock">
        <p class="eyebrow">reloj del proceso · harness</p>
        <strong id="clock-process">—</strong>
        <span class="mono-s dim" id="clock-process-src">batería/check en curso · solo lectura de procesos</span>
      </div>
    </div>
    <div class="session-work" id="session-work-banner" hidden data-testid="session-work-banner"></div>
    <details class="sess-explain" id="sess-explain" open>
      <summary>Los tres relojes, explicados en simple</summary>
      <div class="sess-explain-grid">
        <div><strong>Monitor</strong><p>Es la propia pantalla preguntando cada 2 s. Es actividad del monitor, no del agente.</p></div>
        <div><strong>Artefactos</strong><p>Son cambios, negativas, hallazgos, decisiones o checks nuevos. Si no hay artefacto nuevo, “inactivo” significa sin artefacto, no sin proceso.</p></div>
        <div><strong>Proceso</strong><p>Es una batería o un check corriendo en el sistema. Se lee de la lista de procesos y del log; no se instrumenta el harness.</p></div>
      </div>
    </details>

    <div class="session-toolbar">
      <div class="row wrap" id="session-kinds" role="group" aria-label="Filtrar por tipo">
        <button type="button" class="chip-btn is-on" data-kind="all">todo</button>
        <button type="button" class="chip-btn" data-kind="changeset">cambios</button>
        <button type="button" class="chip-btn" data-kind="negative">negativas</button>
        <button type="button" class="chip-btn" data-kind="decision">decisiones</button>
        <button type="button" class="chip-btn" data-kind="check">checks</button>
        <button type="button" class="chip-btn" data-kind="incident">hallazgos</button>
        <button type="button" class="chip-btn" data-kind="proposal">propuestas</button>
      </div>
      <select class="select" id="session-severity" aria-label="Filtrar por gravedad">
        <option value="all">toda gravedad</option><option value="red">rojo</option><option value="warn">aviso</option><option value="info">info</option>
      </select>
      <select class="select" id="session-module" aria-label="Filtrar por módulo"><option value="all">todos los módulos</option></select>
      <div class="search session-search"><span class="dim" aria-hidden="true">⌕</span><input id="session-search" type="search" placeholder="buscar código, motivo o módulo…" aria-label="Buscar eventos"></div>
      <input id="chat-request" class="input" type="text" placeholder="petición de cambio: se convierte en propuesta" aria-label="Petición de cambio para la puerta">
      <button type="button" class="chip-btn" id="chat-send">enviar a la puerta</button><span class="mono-s dim" id="chat-state"></span>
      <button type="button" class="chip-btn" id="session-refresh">refrescar</button>
      <button type="button" class="btn primary" id="session-export">exportar sesión</button>
      <label class="btn ghost" for="session-import">importar / verificar</label>
      <input type="file" id="session-import" accept=".zip,application/zip" hidden>
    </div>
    <div class="session-export-state" id="session-export-state" data-testid="session-export-state"></div>
    <div id="session-stabilizer" data-testid="session-stabilizer" hidden></div>

    <div class="session-grid">
      <div class="session-main">
        <section class="card">
          <div class="row" style="justify-content:space-between"><h2 class="h-serif h-l">Eventos</h2><span class="mono-s dim" id="session-count" data-testid="session-count">—</span></div>
          <ul class="sess-list" id="session-events" data-testid="session-events"><li class="skeleton">cargando eventos…</li></ul>
          <div class="row" style="margin-top:10px"><button type="button" class="chip-btn" id="session-more">cargar más</button><span class="hint" id="session-more-state"></span></div>
        </section>

        <section class="card flow-wide">
          <div class="row" style="justify-content:space-between;gap:10px;flex-wrap:wrap"><h2 class="h-serif h-l">Flujo de proceso · etapas (nivel 1)</h2><span class="badge cyan" id="flow-live-gate" title="El resalte solo se activa si este check está legible">modo vivo —</span><span class="spacer"></span><button type="button" class="chip-btn" id="session-flow-play">reproducir histórico</button><span class="mono-s dim" id="session-flow-now">—</span></div>
          <div class="row wrap replay-filters" role="group" aria-label="Filtros de reproducción">
            <label class="tiny dim">sesión <select class="select" id="replay-session"><option value="all">todas</option></select></label>
            <label class="tiny dim">ventana <select class="select" id="replay-window"><option value="10">10 min</option><option value="60">60 min</option><option value="1440">24 h</option></select></label>
            <label class="tiny dim">desde <input type="date" id="replay-from" class="select"></label>
            <label class="tiny dim">hasta <input type="date" id="replay-to" class="select"></label>
            <span class="mono-s dim" id="replay-count">—</span>
          </div>
          <p class="tiny dim">Siete etapas reales. Cada una muestra cuántos eventos tiene y cuándo fue el último. “En espera” significa que hace tiempo que no pasa nada; “sin datos” que nunca hubo un evento de esa etapa.</p>
          <div class="sess-flow" id="session-flow" data-testid="session-flow"></div>
          <p class="tiny dim" style="margin-top:8px">Cómo leerlo: <strong>activo</strong> = evento en los últimos 30 s · <strong>en espera</strong> = evento fechado hace tiempo · <strong>sin datos</strong> = etapa nunca usada. El punto ▲ marca dónde está el trabajo ahora.</p>
        </section>

        <section class="card flow-wide">
          <div class="row" style="justify-content:space-between"><h2 class="h-serif h-l">Mapa del flujo · nivel 2</h2><span class="spacer"></span><button type="button" class="chip-btn" id="flow-zoom-out" aria-label="reducir mapa">−</button><span class="mono-s dim" id="flow-zoom-label">100%</span><button type="button" class="chip-btn" id="flow-zoom-in" aria-label="ampliar mapa">+</button><button type="button" class="chip-btn" id="flow-zoom-fit" aria-label="ajustar mapa">fit</button><span class="tiny dim" id="map-hint">arrastra · rueda · doble clic · clic</span><span class="mono-s dim" id="session-flow-geometry">—</span></div>
          <p class="tiny dim">Aquí se expande el nivel 1: cada necesidad se conecta con la etapa donde está y con sus pasos fechados. El mapa se dibuja con el mismo estilo editorial de Diagram Design: rejilla de 4 px, líneas finas, un solo color de acento, sin sombras.</p>
          <div id="session-flow-map" data-testid="session-flow-map" class="sess-flow-map" tabindex="0" role="application" aria-label="Mapa del flujo: arrastra para mover, rueda para ampliar, doble clic para enfocar, clic para seleccionar, Escape para ajustar"><div class="skeleton">dibujando mapa…</div></div>
          <div id="flow-map-tip" class="flow-map-tip" hidden></div>
          <div class="flow-legend" data-testid="flow-legend"><span><i class="lg-live"></i>activo / reciente</span><span><i class="lg-idle"></i>en espera</span><span><i class="lg-need"></i>necesidad</span><span><i class="lg-role"></i>capa de decisión</span><span class="dim">selecciona una caja para ver su detalle</span></div>
          <div class="flow-minimap" id="flow-minimap" data-testid="flow-minimap" title="minimapa del flujo"></div>
          <p class="tiny dim" style="margin-top:6px" id="flow-map-explain">Cómo leerlo en simple: las cajas de arriba son etapas; cada tarjeta de abajo es una necesidad; la línea dice en qué etapa está. Si una etapa no tiene evento reciente, se dice; si una necesidad no tiene fecha, también se dice. Pulsa una caja o una tarjeta para ver sus pasos.</p>
          <div id="session-flow-detail" data-testid="session-flow-detail" style="margin-top:10px"></div>
          <details class="sess-audit" id="session-process-coverage" data-testid="session-process-coverage" style="margin-top:10px">
            <summary>Cobertura de procesos (niveles 1–3) · derivada de la fuente</summary>
            <p class="tiny dim" id="process-coverage-state">leyendo procesos declarados…</p>
            <div id="process-coverage-list"></div>
          </details>
          <details class="sess-audit" style="margin-top:10px">
            <summary>Comparar con el backup (auditoría bajo demanda)</summary>
            <p class="tiny dim">Fuente: el backup disponible — nombre, tamaño y sha reales se leen del archivo al comparar (abajo), nunca de un texto fijo. Es <strong>deriva acumulada</strong>, no progreso gobernado: no se mezcla con el flujo. Muestra acotada, sin snapshots.</p>
            <div class="row"><button type="button" class="chip-btn" id="session-backup-diff">comparar ahora</button><span class="mono-s dim" id="session-backup-state"></span></div>
            <div id="session-backup-result" data-testid="session-backup-result"></div>
          </details>
        </section>

        <section class="card" id="session-decisions" data-testid="session-decisions">
          <div class="row" style="justify-content:space-between"><h2 class="h-serif h-l">Decisiones y rechazos recientes</h2><span class="mono-s dim" id="decisions-count">—</span></div>
          <p class="tiny dim">Lo que la puerta rechazó y las decisiones que quedaron sin justificación. “Última sesión” es el último bloque de eventos con menos de 30 min entre uno y otro; el resto es histórico fechado.</p>
          <div id="decision-layers" class="decision-layers" data-testid="decision-layers"></div>
          <div id="session-rejections" data-testid="session-rejections"><div class="skeleton">cargando rechazos…</div></div>
        </section>

        <section class="card" id="session-command" data-testid="session-command">
          <div class="row" style="justify-content:space-between"><h2 class="h-serif h-l">Panel de mando · decisiones abiertas</h2><span class="mono-s dim" id="command-summary">—</span></div>
          <p class="tiny dim">Demostración en vivo: contadores con decaimiento por edad. Administrador: necesidades y propuestas abiertas con acción recomendada e impacto. La guía dice en simple qué sigue y por qué. Nada se instala: solo se generan propuestas.</p>
          <p class="eyebrow" style="margin-top:8px">tablero por etapa · cómo va cada etapa ahora</p>
          <div id="session-board" class="board-grid" data-testid="session-board"></div>
          <p class="eyebrow" style="margin-top:10px">ciclo de vida · de la propuesta a la verificación</p>
          <div id="session-lifecycle" class="lifecycle-grid"></div>
          <p class="eyebrow" style="margin-top:10px">acciones recomendadas · qué sigue y por qué (nada se instala sin puerta)</p>
          <div id="session-admin-list" data-testid="session-admin-list"></div>
          <p class="guide-line" id="session-guide" data-testid="session-guide"></p>
          <div class="row"><button type="button" class="chip-btn" id="session-admin-propose">generar propuesta de la siguiente decisión</button><span class="mono-s dim" id="session-admin-state"></span></div>
        </section>

        <section class="card" id="session-interpretations" data-testid="session-interpretations">
          <div class="row" style="justify-content:space-between;align-items:flex-start;gap:12px">
            <div><h2 class="h-serif h-l" id="interp-title">Interpretaciones auto-verificadas</h2><p class="tiny dim" id="interp-note">Anotaciones, no hechos: el verificador decide publicar.</p></div>
            <label class="tiny dim" for="interp-lang" id="interp-lang-label">idioma <select id="interp-lang" class="select" aria-label="Idioma de las interpretaciones"><option value="es">ES</option><option value="en">EN</option></select></label>
          </div>
          <div id="interp-summary" class="tiny dim" style="margin-top:6px">—</div>
          <div id="interp-published" data-testid="interp-published"><div class="skeleton">cargando interpretaciones…</div></div>
          <details class="sess-audit" style="margin-top:10px">
            <summary id="interp-rejected-label">Rechazadas por el verificador</summary>
            <div id="interp-rejected" data-testid="interp-rejected"></div>
          </details>
        </section>

        <section class="card">
          <h2 class="h-serif h-l">Necesidades en flujo</h2>
          <p class="tiny dim">Estado derivado de fuentes gobernadas: propuesta → en puerta → aplicada → verificada. Cada tarjeta muestra desde cuándo está ahí y su último paso fechado. Ninguna se implementa sin preflight → amend.</p>
          <div id="session-needs-board" data-testid="session-needs-board"><div class="skeleton">cargando necesidades…</div></div>
          <div class="row" style="margin-top:8px"><button type="button" class="chip-btn" id="needs-observation-save">guardar prioridad</button><span class="mono-s dim" id="needs-observation-state"></span></div>
        </section>

        <section class="card">
          <h2 class="h-serif h-l">Timeline con branches</h2>
          <p class="tiny dim">Cada branch muestra la opción elegida, la razón registrada y las opciones descartadas. Si falta razón, se marca en rojo.</p>
          <div id="session-branches" data-testid="session-branches"><div class="skeleton">cargando branches…</div></div>
        </section>

        <section class="card" id="session-diff" data-testid="session-diff">
          <h2 class="h-serif h-l">Antes / después</h2>
          <div class="empty"><strong>Antes/después explicado, nunca vacío.</strong><p class="small muted" style="margin-top:6px">Si hay snapshots, se muestra el diff real. Si no, se explica por qué falta y qué lo produciría, con enlace a la procedencia. El monitor no inventa archivos completos.</p><p class="tiny dim"><a href="#/audit">ver checks y procedencia</a></p></div>
        </section>
      </div>

      <aside class="session-side">
        <section class="card">
          <div class="row" style="justify-content:space-between"><h2 class="h-serif h-l">Métricas</h2><span><span class="badge mono-s" id="session-jev">JEV …</span> <span class="badge">sin tokens/coste</span></span></div>
          <p class="tiny mono-s" id="session-jev-line" style="margin-top:4px">JEV: consultando configuración…</p>
          <div class="sess-metrics" id="session-metrics" data-testid="session-metrics"><div class="skeleton">cargando métricas…</div></div>
          <p class="tiny dim" style="margin-top:8px">D-3: no se muestran tokens consumidos ni coste porque no hay fuente gobernada. Las métricas snapshot no fingen ser live.</p>
        </section>

        <section class="card">
          <h2 class="h-serif h-l">Alertas</h2>
          <p class="tiny dim">Banner in-page siempre visible; notificación del navegador solo si la permites.</p>
          <div class="alert-config" id="alert-config">
            <label><input type="checkbox" data-alert="negative"> negativa (PREFLIGHT / readonly)</label>
            <label><input type="checkbox" data-alert="check"> check que rompe</label>
            <label><input type="checkbox" data-alert="handoff"> handoff ausente</label>
            <label><input type="checkbox" data-alert="decision"> decisión sin justificación</label>
          </div>
          <div class="row" style="margin-top:8px"><button type="button" class="chip-btn" id="alert-permission">activar notificación</button><span class="mono-s dim" id="alert-permission-state">—</span></div>
        </section>

      </aside>
    </div>
  </div>`;
}

export function mount(host, ctx) {
  let snap = null;
  let selectedId = null;
  let kind = 'all';
  let severity = 'all';
  let module = 'all';
  let q = '';
  let pageSize = 60;
  let winLimit = 600;
  let seen = new Set();
  let fingerprint = '';
  let alerts = loadAlerts();
  let poll = null;
  let _cargando = false;
  let es = null;
  let refreshTimer = null;

  const list = host.querySelector('#session-events');
  const countEl = host.querySelector('#session-count');
  const live = host.querySelector('#session-live');
  const liveTitle = host.querySelector('#session-live-title');
  const liveAge = host.querySelector('#session-live-age');
  const liveDot = host.querySelector('#session-live-dot');
  const banner = host.querySelector('#session-banner');
  const diffEl = host.querySelector('#session-diff');
  const branchesEl = host.querySelector('#session-branches');
  const metricsEl = host.querySelector('#session-metrics');
  const needsEl = host.querySelector('#session-needs-board');
  const flowEl = host.querySelector('#session-flow');
  const flowNowEl = host.querySelector('#session-flow-now');
  const flowMapEl = host.querySelector('#session-flow-map');
  const flowDetailEl = host.querySelector('#session-flow-detail');
  const flowGeoEl = host.querySelector('#session-flow-geometry');
  const flowZoomOut = host.querySelector('#flow-zoom-out');
  const flowZoomIn = host.querySelector('#flow-zoom-in');
  const flowZoomLabel = host.querySelector('#flow-zoom-label');
  const flowZoomFit = host.querySelector('#flow-zoom-fit');
  const flowMapTip = host.querySelector('#flow-map-tip');
  const flowMinimapEl = host.querySelector('#flow-minimap');
  const procCoverageState = host.querySelector('#process-coverage-state');
  const procCoverageList = host.querySelector('#process-coverage-list');
  const flowPlay = host.querySelector('#session-flow-play');
  const flowLiveGate = host.querySelector('#flow-live-gate');
  const replaySession = host.querySelector('#replay-session');
  const replayWindow = host.querySelector('#replay-window');
  const replayFrom = host.querySelector('#replay-from');
  const replayTo = host.querySelector('#replay-to');
  const replayCount = host.querySelector('#replay-count');
  const backupBtn = host.querySelector('#session-backup-diff');
  const backupState = host.querySelector('#session-backup-state');
  const backupResult = host.querySelector('#session-backup-result');
  const interpTitle = host.querySelector('#interp-title');
  const interpNote = host.querySelector('#interp-note');
  const interpLang = host.querySelector('#interp-lang');
  const interpLangLabel = host.querySelector('#interp-lang-label');
  const interpSummary = host.querySelector('#interp-summary');
  const interpPublished = host.querySelector('#interp-published');
  const interpRejected = host.querySelector('#interp-rejected');
  const interpRejectedLabel = host.querySelector('#interp-rejected-label');
  const clockAgent = host.querySelector('#clock-agent');
  const clockMonitor = host.querySelector('#clock-monitor');
  const clockProcess = host.querySelector('#clock-process');
  const clockAgentSrc = host.querySelector('#clock-agent-src');
  const clockMonitorSrc = host.querySelector('#clock-monitor-src');
  const clockProcessSrc = host.querySelector('#clock-process-src');
  const workBanner = host.querySelector('#session-work-banner');
  const stabilizerEl = host.querySelector('#session-stabilizer');
  const nowId = host.querySelector('#now-id');
  const nowMeta = host.querySelector('#now-meta');
  const nowState = host.querySelector('#now-state');
  const nowStage = host.querySelector('#now-stage');
  const nowEvents = host.querySelector('#now-events');
  const rejectionsEl = host.querySelector('#session-rejections');
  const decisionLayersEl = host.querySelector('#decision-layers');
  const boardEl = host.querySelector('#session-board');
  const lifecycleEl = host.querySelector('#session-lifecycle');
  const adminListEl = host.querySelector('#session-admin-list');
  const guideEl = host.querySelector('#session-guide');
  const commandSummary = host.querySelector('#command-summary');
  const adminPropose = host.querySelector('#session-admin-propose');
  const adminState = host.querySelector('#session-admin-state');
  const decisionsCount = host.querySelector('#decisions-count');
  const exportState = host.querySelector('#session-export-state');
  const search = host.querySelector('#session-search');
  const chatRequest = host.querySelector('#chat-request');
  const chatSend = host.querySelector('#chat-send');
  const chatState = host.querySelector('#chat-state');
  const moduleSel = host.querySelector('#session-module');
  const severitySel = host.querySelector('#session-severity');
  const moreBtn = host.querySelector('#session-more');
  const moreState = host.querySelector('#session-more-state');

  const fmtSev = (s) => SEV_LABEL[s] || s;
  const activeAlerts = () => alerts;

  function showBanner(e, why) {
    banner.hidden = false;
    const guard = /READONLY|GUARD/i.test(`${e.title || ''} ${e.code || ''} ${e.detail || ''}`);
    const puerta = /PREFLIGHT_/i.test(`${e.title || ''} ${e.code || ''} ${e.detail || ''}`);
    banner.innerHTML = `<div><p class="eyebrow">${guard ? 'guard read-only (esperado) · no es un error de escritura' : puerta ? 'puerta · rechazo esperado al iterar una spec (queda registrado; al completarla, entra por la puerta)' : `alerta · ${esc(why)}`}</p><strong>${esc(e.title_simple || e.title || e.id)}</strong><p class="small muted">${esc(e.detail || '')} · ${esc(e.artifact?.ref || 'sin artefacto')}</p></div><div class="row">${guard ? '<button type="button" class="chip-btn" id="banner-convert">convertir en propuesta</button><span class="mono-s dim" id="banner-convert-state"></span>' : ''}<button type="button" class="chip-btn" id="banner-open">ver</button><button type="button" class="icon-btn" id="banner-close" aria-label="Cerrar alerta">cerrar</button></div>`;
    banner.querySelector('#banner-close').addEventListener('click', () => { banner.hidden = true; });
    banner.querySelector('#banner-open').addEventListener('click', () => { selectedId = e.id; renderAll(); });
    banner.querySelector('#banner-convert')?.addEventListener('click', async () => {
      const st = banner.querySelector('#banner-convert-state');
      st.textContent = 'convirtiendo…';
      try {
        const r = await api.post('/api/intake/chat', { texto: `${e.title || e.id} · ${e.detail || ''}`, fuente: 'guard-readonly/banner' });
        st.textContent = `${r.sha256.slice(0, 12)}… · propuesta creada`;
      } catch (err) { st.textContent = err.code || err.message; }
    });
    if ('Notification' in window && Notification.permission === 'granted') {
      try { new Notification('TGD · alerta de sesión', { body: `${why}: ${e.title || e.id}`, tag: e.id }); } catch { /* noop */ }
    }
  }

  function maybeAlert(e) {
    if (!e || seen.has(e.id)) return;
    if (e.kind === 'negative' && alerts.negative) showBanner(e, 'negativa');
    if (e.kind === 'check' && e.severity === 'red' && alerts.check && (Date.now() - new Date(e.ts).getTime() < 24 * 3600 * 1000)) showBanner(e, 'check rojo');
    if ((e.kind === 'check' || e.kind === 'incident') && /HANDOFF_AUSENTE|HANDOFF/i.test(`${e.title} ${e.detail}`) && alerts.handoff) showBanner(e, 'handoff');
    if (e.kind === 'decision' && e.branch?.needs_reason && alerts.decision) showBanner(e, 'decisión sin justificación');
  }

  const NEED_SIMPLE = {
    propuesta: 'detectada', en_puerta: 'priorizada → en puerta',
    aplicada: 'abordada', verificada: 'verificada',
  };

  function renderBoard(s) {
    if (!boardEl) return;
    const stages = s.flow?.stages || [];
    const now = Date.now();
    boardEl.innerHTML = stages.map((x) => {
      const age = x.last_ts ? Math.round((now - new Date(x.last_ts).getTime()) / 1000) : null;
      const fresh = age !== null && age < 30;
      return `<div class="board-cell ${fresh ? 'is-fresh' : ''}" data-board-stage="${esc(x.id)}" title="${esc(x.label)} · ${esc(x.status)}">
        <span class="eyebrow">${esc(x.label)}</span><strong>${fmtInt(x.count)}</strong>
        <span class="mono-s dim">24 h ${fmtInt(x.recent24 || 0)} · sesión ${fmtInt(x.session_count || 0)}</span>
        <span class="mono-s">${fresh ? '▲ ahora' : (age === null ? 'sin datos' : `hace ${age}s`)}</span>
      </div>`;
    }).join('');
    if (commandSummary) commandSummary.textContent = `${stages.filter((x) => x.status === 'activo' || x.status === 'reciente').length}/${stages.length} etapas con vida reciente`;
  }

  function renderLifecycle(s) {
    if (!lifecycleEl) return;
    const needs = s.flow?.needs || [];
    const open = needs.filter((n) => ['propuesta', 'en_puerta'].includes(n.board_stage));
    const addressed = needs.filter((n) => !['propuesta', 'en_puerta'].includes(n.board_stage));
    const proposals = s.proposals || [];
    lifecycleEl.innerHTML = `
      <div class="lifecycle-block"><p class="eyebrow">ciclo de la propuesta</p><ol class="flow-steps">
        <li>recibida → considerada → en puerta → aplicada/adaptada → verificada · rechazada</li>
        <li>${fmtInt(proposals.length)} propuestas con fecha y sha en el outbox</li>
      </ol></div>
      <div class="lifecycle-block"><p class="eyebrow">ciclo de la necesidad</p><ol class="flow-steps">
        <li>detectada → priorizada → en puerta → abordada → verificada</li>
        <li>${fmtInt(open.length)} abiertas · ${fmtInt(addressed.length)} abordadas (salen de la lista abierta)</li>
      </ol></div>`;
  }

  function renderAdmin(s) {
    if (!adminListEl) return;
    const needs = s.flow?.needs || [];
    const openNeeds = needs.filter((n) => ['propuesta', 'en_puerta'].includes(n.board_stage));
    const addressed = needs.filter((n) => !['propuesta', 'en_puerta'].includes(n.board_stage));
    const proposals = (s.proposals || []).slice(0, 5).map((p) => ({
      id: String(p.artifact?.ref || p.title || p.id).split('/').pop().slice(0, 40),
      title: p.title || 'propuesta en el outbox', board_stage: 'propuesta', priority: 1,
      last_ts: p.ts, steps: [{ sha256: p.sha }], kind: 'proposal',
    }));
    const open = [...openNeeds.map((n) => ({ ...n, kind: 'need' })), ...proposals];
    window.__TGD_ADMIN_NEXT__ = open.slice().sort((a, b) => (a.priority || 3) - (b.priority || 3))[0] || null;
    adminListEl.innerHTML = open.map((n) => {
      const action = n.board_stage === 'propuesta' ? 'priorizar y abrir una spec' : 'pasar preflight → amend';
      const impact = n.title.includes('reloj') ? 'el reloj deja de depender del harness'
        : n.title.includes('check') ? 'cada check muestra artefacto y sha'
          : n.title.includes('export') ? 'el paquete se puede verificar fuera'
            : 'cierra una brecha de observación declarada';
      const sha = n.steps?.length ? String(n.steps[n.steps.length - 1].sha256 || '').slice(0, 12) : 'sin sha';
      return `<article class="admin-row" data-admin-need="${esc(n.id)}">
        <div class="row" style="justify-content:space-between"><strong>${esc(n.id)} · ${esc(n.title)}</strong><span class="badge amber">${esc(NEED_SIMPLE[n.board_stage] || n.board_stage)}</span></div>
        <p class="tiny dim">Acción recomendada: <strong>${esc(action)}</strong> · impacto: ${esc(impact)} · último paso ${esc(n.last_ts ? shortDate(n.last_ts) : 'sin fecha')} · sha ${esc(sha)}…</p>
      </article>`;
    }).join('') || '<p class="tiny dim">sin decisiones abiertas; las abordadas pasan a la lista de verificadas.</p>';
    if (addressed.length) {
      adminListEl.innerHTML += `<details class="sess-audit"><summary>${addressed.length} necesidades abordadas (fuera de la lista abierta)</summary>${addressed.map((n) => `<p class="tiny dim">${esc(n.id)} · ${esc(NEED_SIMPLE[n.board_stage] || n.board_stage)} · ${esc(n.last_ts ? shortDate(n.last_ts) : 'sin fecha')}</p>`).join('')}</details>`;
    }
    if (guideEl) {
      const next = open.slice().sort((a, b) => (a.priority || 3) - (b.priority || 3))[0];
      guideEl.innerHTML = next
        ? `<strong>Qué sigue y por qué:</strong> ${esc(next.id)} — ${esc(next.title)}. Está en fase “${esc(NEED_SIMPLE[next.board_stage] || next.board_stage)}”. Conviene ${next.board_stage === 'propuesta' ? 'priorizarla y abrir una spec' : 'llevarla a la puerta'}; mientras no pase, la observación queda incompleta. La decisión la toma el Propietario; el botón solo crea una propuesta.`
        : '<strong>Qué sigue y por qué:</strong> no hay decisiones abiertas; conserva las abordadas con su evidencia y sha.';
    }
  }

  function renderSessionNow(s) {
    if (!nowId) return;
    const se = s.session || {};
    const state = s.process_state || (s.active ? 'artifacts' : 'idle');
    const label = state === 'working' ? 'sesión abierta · trabajando · proceso vivo'
      : (state === 'artifacts' ? 'sesión abierta · artefacto nuevo' : 'sesión abierta · sin artefacto nuevo en 30 s');
    nowId.textContent = se.id ? String(se.id).slice(0, 28) : 'gateway local';
    nowId.title = se.id || '';
    nowMeta.textContent = `${se.scope || s.scope || '—'} · ${se.harness || s.harness_detected || 'harness no detectado'} · ${fmtInt(se.events_total ?? s.total ?? 0)} eventos · última sesión ${se.last_session_start ? shortDate(se.last_session_start) : '—'} · gateway desde ${se.started_at ? shortDate(se.started_at) : '—'}`;
    nowState.textContent = label;
    nowState.className = state === 'working' ? 'is-active' : (state === 'artifacts' ? 'is-active' : 'is-inactive');
    const active = (s.flow?.stages || []).filter((x) => x.status === 'activo').map((x) => x.label);
    const recent = (s.flow?.stages || []).filter((x) => x.status === 'reciente').map((x) => x.label);
    nowStage.textContent = active.length
      ? `ahora: ${active.join(', ')}${recent.length ? ` · recientes: ${recent.join(', ')}` : ''}`
      : (recent.length ? `últimas 24 h: ${recent.join(', ')}` : 'sin etapa activa en la ventana');
    const evs = (s.events || []).slice(0, 5);
    nowEvents.innerHTML = evs.map((e) => `<div class="now-event"><span class="mono-s dim">${esc(shortDate(e.ts))}</span><span class="badge ${KIND_CLASS[e.kind] || ''}">${esc(KIND[e.kind] || e.kind)}</span><span class="now-event-title">${esc(e.title || e.id)}</span></div>`).join('') || '<span class="tiny dim">sin eventos visibles</span>';
  }

  function renderRejections(s) {
    if (!rejectionsEl) return;
    const start = s.session?.last_session_start ? new Date(s.session.last_session_start).getTime() : 0;
    const list = (s.recent_rejections || (s.events || []).filter((e) => e.kind === 'negative' || e.kind === 'abort' || (e.kind === 'decision' && e.branch?.needs_reason))).slice(0, 8);
    const negTotal = (s.by_kind?.negative || 0) + (s.by_kind?.abort || 0);
    const stages = new Map((s.flow?.stages || []).map((x) => [x.id, x]));
    const layers = [
      { label: 'Propietario', ids: ['propuesta'], desc: 'propone' },
      { label: 'Agente', ids: ['decision'], desc: 'decide' },
      { label: 'Puerta', ids: ['preflight', 'changeset'], desc: 'aplica o rechaza' },
      { label: 'Evidencia', ids: ['check'], desc: 'verifica' },
      { label: 'Auditoría', ids: ['incident'], desc: 'observa' },
    ].map((l) => {
      const rows = l.ids.map((id) => stages.get(id)).filter(Boolean);
      const count = rows.reduce((a, x) => a + (x.count || 0), 0);
      const sessionCount = rows.reduce((a, x) => a + (x.session_count || 0), 0);
      const recent24 = rows.reduce((a, x) => a + (x.recent24 || 0), 0);
      const status = rows.some((x) => x.status === 'activo') ? 'activo' : (rows.some((x) => x.status === 'reciente') ? 'reciente' : 'en-espera');
      return { ...l, count, sessionCount, recent24, status };
    });
    if (decisionLayersEl) {
      decisionLayersEl.innerHTML = layers.map((l) => `<div class="decision-layer is-${esc(l.status)}"><span class="eyebrow">${esc(l.label)}</span><strong>${fmtInt(l.count)}</strong><span class="mono-s dim">${esc(l.desc)} · 24 h ${fmtInt(l.recent24 || 0)} · sesión ${fmtInt(l.sessionCount)}</span></div>`).join('');
    }
    decisionsCount.textContent = `${list.length} recientes · ${fmtInt(negTotal)} rechazos en el histórico`;
    rejectionsEl.innerHTML = list.map((e) => {
      const inSession = start > 0 && new Date(e.ts).getTime() >= start;
      const t = new Date(e.ts).getTime();
      const chain = (s.events || []).filter((x) => {
        const tt = new Date(x.ts).getTime();
        return x.id !== e.id && tt >= t && tt <= t + 10 * 60_000
          && ['decision', 'changeset', 'check', 'proposal'].includes(x.kind);
      }).slice(0, 5);
      return `<article class="reject-row" data-reject="${esc(e.id)}">
        <div class="row" style="justify-content:space-between"><span class="badge red">${esc(e.kind === 'decision' ? 'decisión sin justificación' : 'rechazo')}</span><span class="mono-s dim">${esc(shortDate(e.ts))} · ${inSession ? 'última sesión' : 'histórico'}</span></div>
        <strong>${esc(e.title || e.id)}</strong>
        <p class="tiny dim">${esc((e.detail || e.artifact?.ref || 'sin detalle').slice(0, 180))}</p>
        ${(() => { const refs = [...new Set(`${e.title || ''} ${e.detail || ''}`.match(/\b(?:ADR|PDR)(?:-[A-Z0-9]+)+\b/g) || [])]; return (refs.length || e.artifact?.ref) ? `<p class="tiny dim">${e.artifact?.ref ? '<a href="#/audit?negativa=' + encodeURIComponent(e.title || '') + '">procedencia</a>' : ''}${refs.map((r) => ` · <a href="#/atlas?nodo=${esc(r)}">${esc(r)} en el Atlas</a>`).join('')}</p>` : ''; })()}
        <div class="recovery-chain"><p class="eyebrow">cadena de recuperación del agente · sin camino de escape</p>
          <ol class="flow-steps">${chain.map((x) => `<li><span class="mono-s">${esc(shortDate(x.ts))}</span> · ${esc(KIND[x.kind] || x.kind)} · ${esc(x.title || x.id)} <span class="mono-s dim">${esc(x.sha ? shortHash(x.sha, 10) : 'sin sha')}</span></li>`).join('') || '<li class="dim">sin pasos registrados en los 10 min siguientes</li>'}</ol>
        </div>
      </article>`;
    }).join('') || '<p class="tiny dim">sin rechazos recientes; el histórico sigue fechado.</p>';
    rejectionsEl.querySelectorAll('[data-reject]').forEach((el) => el.addEventListener('click', () => selectEvent(el.dataset.reject)));
    if (rejectionsEl) rejectionsEl.innerHTML += '<p class="tiny dim" style="margin-top:6px"><a href="#/audit">historial completo de negativas en Auditoría</a> (la lista se refresca sola con cada evento nuevo; nada se borra)</p>';
  }

  function updateLive(s) {
    renderSessionNow(s);
    renderRejections(s);
    renderBoard(s);
    renderLifecycle(s);
    renderAdmin(s);
    const artifact = Boolean(s.artifact_active ?? s.active);
    const proc = s.process || {};
    const working = Boolean(proc.working) || s.process_state === 'working';
    const stale = Array.isArray(proc.stale) && proc.stale.length > 0;
    live.classList.toggle('is-inactive', !artifact && !working);
    live.classList.toggle('is-working', working && !artifact);
    liveDot.className = `dot ${artifact ? 'on' : (working ? 'warn' : 'warn')}`;
    if (artifact) liveTitle.textContent = 'Sesión activa · artefacto nuevo';
    else if (working) liveTitle.textContent = 'Trabajando · proceso vivo · sin artefacto nuevo';
    else if (proc.warming) liveTitle.textContent = 'Sesión inactiva · reloj de proceso iniciando';
    else liveTitle.textContent = 'Sesión inactiva · histórico fechado';
    liveAge.textContent = s.last_event_age_s === null || s.last_event_age_s === undefined ? 'sin artefactos' : `último artefacto ${ago(s.last_event_ts)}`;
    if (!artifact && !working) live.title = s.inactive_reason || 'Sin artefactos nuevos en 30 s';

    if (clockProcess) {
      clockProcess.textContent = working
        ? `trabajando · ${proc.running?.length || 1} proceso(s) vivo(s)`
        : (proc.warming ? 'iniciando · primera muestra' : (stale ? 'stale · no cuenta como trabajando' : 'inactivo'));
      clockProcess.className = working ? 'is-active' : (stale ? 'is-inactive' : 'is-inactive');
    }
    if (clockProcessSrc) {
      const ad = proc.adapter || {};
      clockProcessSrc.textContent = `${ad.name || 'adaptador'} · confianza ${ad.confidence || 'baja'} · ${proc.reason || 'sin proceso con avance de CPU'}${proc.log ? ` · log ${proc.log.path} (${proc.log.age_s}s)` : ' · sin log reciente'}`;
    }
    if (stabilizerEl) {
      const alerts = s.stabilizers?.alerts || [];
      stabilizerEl.hidden = alerts.length === 0;
      stabilizerEl.innerHTML = alerts.length
        ? `<div><p class="eyebrow">estabilizador de arranque · ${alerts.length} alerta(s)</p><ul class="flow-steps">${alerts.map((a) => `<li><code>${esc(a.code)}</code> ${esc(a.detail || '')}</li>`).join('')}</ul><p class="tiny dim">Desaparece al crear el handoff o bajar el consumo. <a href="#/harness">ver harness</a></p></div>`
        : '';
      stabilizerEl.className = alerts.length ? 'errbox' : '';
    }
    if (workBanner) {
      workBanner.hidden = !(working && !artifact);
      workBanner.innerHTML = working && !artifact
        ? `<strong>El agente está trabajando, pero aún no produce artefactos.</strong><span>${esc(proc.adapter?.simple || 'Adaptador genérico · confianza baja')} La tarea corre en segundo plano; “inactivo” significa sin artefacto nuevo, no sin proceso. Fuente: ${esc(proc.reason || 'proceso vivo')}${proc.log ? ` · log ${esc(proc.log.path)}` : ''}.</span>`
        : '';
    }
  }

  function filtered() {
    if (!snap) return [];
    return snap.events.filter((e) => {
      if (kind !== 'all' && e.kind !== kind) return false;
      if (severity !== 'all' && e.severity !== severity) return false;
      if (module !== 'all' && e.module !== module) return false;
      if (q && !`${e.title} ${e.detail} ${e.module} ${e.id} ${e.artifact?.ref || ''}`.toLowerCase().includes(q.toLowerCase())) return false;
      return true;
    });
  }

  function renderEvents() {
    const all = filtered();
    const shown = all.slice(0, pageSize);
    const _tdb = snap.totales_db || {};
    const _totDb = Object.values(_tdb).reduce((a, n) => a + (Number(n) || 0), 0);
    countEl.textContent = `${shown.length} visibles · ${all.length} en ventana (limit ${snap.limit || '—'}) · ${fmtInt(snap.total || 0)} construidos · histórico en BD ${fmtInt(_totDb)} por tipo · filtro ${kind === 'all' ? 'todo' : kind}`;
    list.innerHTML = shown.map((e) => eventRow(e, selectedId === e.id)).join('') || '<li class="empty">Sin eventos con este filtro.</li>';
    list.querySelectorAll('[data-ev]').forEach((li) => {
      li.addEventListener('click', () => selectEvent(li.dataset.ev));
      li.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); selectEvent(li.dataset.ev); } });
    });
    const hayMasVentana = (snap.total || 0) > (snap.events?.length || 0);
    moreBtn.hidden = all.length <= pageSize && !hayMasVentana;
    moreState.textContent = all.length > pageSize ? `mostrando ${shown.length} de ${all.length}` : (hayMasVentana ? `ventana de ${snap.events.length} agotada · hay ${fmtInt(snap.total)} construidos: «cargar más» amplía la ventana` : '');
  }

  function renderBranches() {
    const open = new Set([...branchesEl.querySelectorAll('.branch[open]')].map((x) => x.dataset.branch));
    // La ventana de 600 eventos desplazaba las decisiones reales: usar el
    // catálogo completo de branches de la BD (snap.branches), no el recorte.
    const branches = (snap?.branches || snap?.events || []).filter((e) => e.kind === 'decision')
      .sort((a, b) => String(b.ts || '').localeCompare(String(a.ts || '')))
      .slice(0, 40);
    branchesEl.innerHTML = branches.map((e) => {
      const b = e.branch;
      return `<details class="branch ${b?.needs_reason ? 'is-bad' : ''}" data-branch="${esc(e.id)}" ${open.has(e.id) ? 'open' : ''}>
        <summary><span class="branch-mark">⑂</span><strong>${esc(b?.title || e.title)}</strong><span class="badge ${b?.needs_reason ? 'red' : 'green'}">${b?.needs_reason ? 'sin justificación' : 'razón + artefacto'}</span><span class="mono-s dim">${esc(shortDate(e.ts))}</span></summary>
        <p class="small muted">${esc(b?.reason || 'sin razón registrada')}</p>
        <div class="mono-s dim">artefacto: ${esc(b?.artifact || 'sin referencia')}</div>
        <ul class="branch-options">${(b?.options || []).map((o) => `<li><span class="badge ${o.kind === 'descartada' ? 'red' : 'amber'}">${esc(o.kind)}</span> ${esc(o.text)} <span class="mono-s dim">${esc(o.ref || '')}</span></li>`).join('') || '<li class="dim">sin opciones registradas</li>'}</ul>
      </details>`;
    }).join('') || `<div class="empty">Sin branches con razonamiento registrado.</div>
      <p class="tiny dim" style="margin-top:6px">Zona horaria del navegador: ${esc(zoneLabel())} · fechas convertidas desde UTC; no se inventan decisiones recientes.</p>`;
  }

  function renderMetrics() {
    if (!snap) return;
    const now = Date.now();
    metricsEl.innerHTML = snap.metrics.map((m) => {
      const stale = m.kind === 'live' && now - new Date(m.updated_at).getTime() > 5000;
      return `<button type="button" class="sess-metric" data-metric-id="${esc(m.id)}" data-testid="session-metric">
      <span class="k">${esc(m.label)}</span><span class="v">${esc(m.display)}</span>
      <span class="meta"><span class="badge ${m.status === 'red' ? 'red' : (m.status === 'warn' ? 'amber' : '')}">${esc(m.kind)}</span><span class="mono-s dim">${esc(stale ? 'stale' : (m.kind === 'live' ? 'actualizado' : 'snapshot'))}</span></span>
    </button>`;
    }).join('');
    metricsEl.querySelectorAll('[data-metric-id]').forEach((b) => b.addEventListener('click', () => {
      const m = snap.metrics.find((x) => x.id === b.dataset.metricId);
      if (m) metricDrawer({ ...m });
    }));
  }

  let clockTimer = null;
  function renderClocks() {
    if (!snap) return;
    // El elapsed se recalcula en el cliente: el snapshot llega cada 5-10 s y
    // congelarlo hacía que el "reloj real" mostrara una edad muerta.
    const tick = () => {
      const base = snap.last_event_ts;
      const age = base && !Number.isNaN(new Date(base).getTime())
        ? Math.max(0, Math.round((Date.now() - new Date(base).getTime()) / 1000))
        : snap.last_event_age_s;
      clockAgent.textContent = `${snap.active ? 'activa' : 'inactiva'} · último artefacto hace ${age === null || age === undefined ? '—' : `${age}s`} · ${zoneLabel()}`;
    };
    tick();
    if (clockTimer) clearInterval(clockTimer);
    clockTimer = setInterval(tick, 1000);
    clockAgent.className = snap.active ? 'is-active' : 'is-inactive';
    clockAgentSrc.textContent = `fuente: ${(snap.sources || []).join(' · ')}`;
    const reqs = snap.metrics.find((m) => m.id === 'requests_total')?.display || '—';
    const lat = snap.metrics.find((m) => m.id === 'latency_last_ms')?.display || '—';
    clockMonitor.textContent = `${reqs} solicitudes · latencia ${lat}`;
    clockMonitor.className = 'is-active';
    clockMonitorSrc.textContent = 'el propio monitor consulta cada 2 s; esta actividad NO es trabajo del agente';
  }

  function flowStages() {
    const k = snap?.by_kind || {};
    return [
      { id: 'propuesta', label: 'Propuesta', role: 'Propietario', count: (k.proposal || 0) },
      { id: 'preflight', label: 'Preflight', role: 'Puerta', count: (k.negative || 0) },
      { id: 'decision', label: 'Decisión', role: 'Agente', count: (k.decision || 0) },
      { id: 'changeset', label: 'Changeset', role: 'Puerta', count: (k.changeset || 0) + (k.abort || 0) },
      { id: 'check', label: 'Check', role: 'Evidencia', count: (k.check || 0) },
      { id: 'incident', label: 'Hallazgo', role: 'Auditoría', count: (k.incident || 0) },
      { id: 'monitor', label: 'Monitor', role: 'Sesión', count: (k.session || 0) },
    ];
  }

  function stageOf(e) {
    if (e.kind === 'proposal') return 'propuesta';
    if (e.kind === 'negative') return 'preflight';
    if (e.kind === 'decision') return 'decision';
    if (e.kind === 'changeset' || e.kind === 'abort') return 'changeset';
    if (e.kind === 'check') return 'check';
    if (e.kind === 'incident') return 'incident';
    return 'monitor';
  }

  function renderFlow() {
    if (!snap) return;
    const stages = snap.flow?.stages || flowStages();
    flowEl.innerHTML = stages.map((s, i) => {
      const status = s.status || 'sin-datos';
      const last = s.last_ts ? shortDate(s.last_ts) : 'nunca';
      const statusLabel = status === 'reciente' ? 'reciente · últimas 24 h' : status;
      const evs = (snap.events || []).filter((x) => stageOf(x) === s.id);
      const rojo = evs.filter((x) => x.severity === 'red').length;
      const aviso = evs.filter((x) => x.severity === 'warn' || x.severity === 'amber').length;
      const abor = evs.filter((x) => x.kind === 'abort').length;
      const subs = [
        abor ? `abortados ${fmtInt(abor)}` : '',
        rojo ? `rojos ${fmtInt(rojo)}` : '',
        aviso ? `avisos ${fmtInt(aviso)}` : '',
      ].filter(Boolean).join(' · ');
      return `<div class="sess-stage is-${esc(status)}" style="border-top:3px solid ${esc(s.color || '#9aa3b2')}" data-stage="${esc(s.id)}" data-testid="flow-stage" title="${esc(s.simple || s.role)}">
        <span class="stage-n">${i + 1}</span><strong>${esc(s.label)}</strong><span class="badge">${esc(s.role)}</span>
        <span class="stage-count mono">${fmtInt(s.count)} <span class="dim">· 24 h ${fmtInt(s.recent24 || 0)} · sesión ${fmtInt(s.session_count || 0)}${subs ? ` · ${esc(subs)} (en la carga visible)` : ''}</span></span>
        <span class="stage-state mono-s">${esc(statusLabel)} · último ${esc(last)}</span>
        ${status === 'activo' ? '<span class="stage-now" aria-label="trabajo ahora">▲ ahora</span>' : (status === 'reciente' ? '<span class="stage-now">● reciente</span>' : '')}
      </div>`;
    }).join('<span class="sess-arrow" aria-hidden="true">→</span>');
    if (replaySession && replaySession.options.length < 2) {
      replaySession.innerHTML = '<option value="all">todas las sesiones</option><option value="session">última sesión</option>';
    }
    if (flowLiveGate) {
      const g = snap.live_gate || {};
      flowLiveGate.textContent = g.ok ? `modo vivo · check ${shortHash(g.code || '', 10)}` : 'modo vivo OFF · sin check';
      flowLiveGate.className = g.ok ? 'badge green' : 'badge red';
      flowLiveGate.title = g.detail || '';
    }
    if (flowNowEl && !replayTimer) {
      const f = snap.flow;
      const active = f?.stages?.filter((s) => s.status === 'activo').map((s) => s.label) || [];
      const recent = f?.stages?.filter((s) => s.status === 'reciente').map((s) => s.label) || [];
      flowNowEl.textContent = f
        ? `${active.length ? `ahora: ${active.join(', ')}` : (recent.length ? `últimas 24 h: ${recent.join(', ')}` : 'sin etapa activa')} · ${fmtInt(f.needs.length)} necesidades · ${esc(shortDate(f.at))}`
        : 'flujo no disponible';
    }
  }

  function renderFlowMap() {
    if (!flowMapEl || !snap?.flow) return;
    const stages = snap.flow.stages || [];
    const needs = snap.flow.needs || [];
    if (!stages.length && !needs.length) { flowMapEl.innerHTML = '<div class="empty">Sin nodos para dibujar.</div>'; return; }
    const W = 1200;
    const H = Math.max(660, 190 + Math.ceil(needs.length / 2) * 78 + 110);
    const sy = 44; const sw = 150; const sh = 66; const sgap = 12; const sx = 20;
    const stagePos = new Map(stages.map((s, i) => {
      const x = sx + i * (sw + sgap);
      return [s.id, { x, y: sy, cx: x + sw / 2, bottom: sy + sh }];
    }));
    const needW = 560; const needH = 64; const nx = [20, 620]; const ny = 190; const ngap = 78;
    const needPos = new Map(needs.map((n, i) => [n.id, { x: nx[i % 2], y: ny + Math.floor(i / 2) * ngap, w: needW, h: needH }]));
    const colorDe = new Map(stages.map((s) => [s.id, s.color || '#9aa3b2']));
    const links = needs.map((n) => {
      const p = needPos.get(n.id); const st = stagePos.get(n.stage);
      if (!p || !st) return '';
      const x1 = p.x + p.w; const y1 = p.y + p.h / 2; const x2 = st.cx; const y2 = st.bottom;
      const stg = stages.find((s) => s.id === n.stage);
      const viva = stg && (stg.status === 'activo' || stg.status === 'reciente');
      return `<path d="M${x1} ${y1} C${x1 + 70} ${y1}, ${x2 - 70} ${y2 + 36}, ${x2} ${y2}" class="flow-edge is-need${viva ? ' is-live' : ''}" stroke="${esc(colorDe.get(n.stage) || '#9aa3b2')}" stroke-width="1.6" fill="none"/>`;
    }).join('');
    const stageNodes = stages.map((s) => {
      const p = stagePos.get(s.id);
      const active = s.status === 'activo' || s.status === 'reciente';
      return `<g class="flow-node is-stage ${s.status === 'activo' ? 'is-live' : ''}" data-node="${esc(s.id)}">
        <rect x="${p.x}" y="${p.y}" width="${sw}" height="${sh}" rx="4" stroke="${esc(s.color || '#9aa3b2')}" stroke-width="2" fill="${esc(s.color || '#9aa3b2')}" fill-opacity="0.15"/>
        <text x="${p.cx}" y="${p.y + 24}" text-anchor="middle">${esc(s.label)}</text>
        <text class="flow-sub" x="${p.cx}" y="${p.y + 40}" text-anchor="middle">${esc(s.role)} · ${fmtInt(s.count)}</text>
        <text class="flow-sub" x="${p.cx}" y="${p.y + 54}" text-anchor="middle">${esc(s.status)} · 24 h ${fmtInt(s.recent24 || 0)}</text>
        <title>${esc(s.label)} · ${esc(s.status)} · ${esc(s.simple || '')}</title>
      </g>`;
    }).join('');
    const needNodes = needs.map((n) => {
      const p = needPos.get(n.id);
      const active = n.status === 'en movimiento';
      return `<g class="flow-node is-need ${active ? 'is-live' : ''}" data-node="${esc(n.id)}">
        <rect x="${p.x}" y="${p.y}" width="${p.w}" height="${p.h}" rx="4"/>
        <text x="${p.x + 14}" y="${p.y + 24}" text-anchor="start">${esc(String(n.title || n.id).slice(0, 54))}</text>
        <text class="flow-sub" x="${p.x + 14}" y="${p.y + 41}" text-anchor="start">${esc(n.id)} · ${esc(n.stage_label)} · ${esc(n.status)}</text>
        <text class="flow-sub" x="${p.x + 14}" y="${p.y + 55}" text-anchor="start">último paso ${esc(n.last_ts ? shortDate(n.last_ts) : 'sin fecha')} · ${esc(n.changeset_id ? `#${n.changeset_id}` : 'sin changeset')}</text>
        <title>${esc(n.id)} · ${esc(n.title)}</title>
      </g>`;
    }).join('');
    const roles = [
      ['Propietario', stages.find((s) => s.id === 'propuesta')?.count || 0, stages.find((s) => s.id === 'propuesta')?.color],
      ['Agente', stages.find((s) => s.id === 'decision')?.count || 0, stages.find((s) => s.id === 'decision')?.color],
      ['Puerta', (stages.find((s) => s.id === 'preflight')?.count || 0) + (stages.find((s) => s.id === 'changeset')?.count || 0), stages.find((s) => s.id === 'preflight')?.color],
      ['Evidencia', stages.find((s) => s.id === 'check')?.count || 0, stages.find((s) => s.id === 'check')?.color],
      ['Auditoría', stages.find((s) => s.id === 'incident')?.count || 0, stages.find((s) => s.id === 'incident')?.color],
    ];
    const roleNodes = roles.map(([label, count, color], i) => {
      const x = 20 + i * 232; const y = H - 88;
      return `<g class="flow-node is-stage"><rect x="${x}" y="${y}" width="212" height="40" rx="4" stroke="${esc(color || '#9aa3b2')}" stroke-width="2" fill="${esc(color || '#9aa3b2')}" fill-opacity="0.15"/><text x="${x + 106}" y="${y + 18}" text-anchor="middle">${esc(label)}</text><text class="flow-sub" x="${x + 106}" y="${y + 31}" text-anchor="middle">${fmtInt(count)} eventos · capa de decisión</text></g>`;
    }).join('');
    flowMapEl.innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="flow-map-title flow-map-desc" preserveAspectRatio="xMinYMin meet">
      <title id="flow-map-title">Mapa del flujo de gobierno y sus capas de decisión</title><desc id="flow-map-desc">${stages.length} etapas coloreadas arriba, ${needs.length} necesidades en dos columnas y las capas Propietario, Agente, Puerta, Evidencia y Auditoría abajo. El color de cada flecha es el de su etapa destino.</desc>
      <text x="20" y="24" class="flow-sub">NIVEL 2 · ${stages.length} ETAPAS · ${needs.length} NECESIDADES · CAPAS DE DECISIÓN</text>
      ${links}${stageNodes}${needNodes}
      <text x="20" y="${H - 104}" class="flow-sub">CAPAS DE DECISIÓN · QUIÉN PROPONE, QUIÉN DECIDE, QUIÉN VERIFICA</text>
      ${roleNodes}
    </svg>`;
    if (flowGeoEl) flowGeoEl.textContent = `${stages.length} etapas · ${needs.length} necesidades · 2 columnas · 0 solapes`;
    applyMapTransform();
    attachMapUX();
    flowMapEl.querySelectorAll('[data-node]').forEach((g) => g.addEventListener('click', () => showFlowNode(g.dataset.node)));
    if (selectedFlowNode) flowMapEl.querySelector(`[data-node="${selectedFlowNode}"]`)?.classList.add('is-selected');
  }

  let selectedFlowNode = null;
  function showFlowNode(id) {
    if (!snap?.flow) return;
    selectedFlowNode = id;
    flowMapEl?.querySelectorAll('[data-node]').forEach((g) => g.classList.toggle('is-selected', g.dataset.node === id));
    const need = snap.flow.needs.find((n) => n.id === id);
    if (need) {
      flowDetailEl.innerHTML = `<div class="card flat"><p class="eyebrow">necesidad · ${esc(need.id)}</p><h3>${esc(need.title)}</h3>
        <p class="tiny dim">etapa ${esc(need.stage_label)} · estado ${esc(need.status)} · prioridad ${esc(need.priority || 1)}</p>
        <p class="tiny dim">fuente ${esc(need.source || 'gobernada')} · changeset ${esc(need.changeset_id ? `#${need.changeset_id}` : 'sin changeset')}</p>
        <p class="tiny dim">desde ${esc(need.since ? shortDate(need.since) : 'sin paso')} · último ${esc(need.last_ts ? shortDate(need.last_ts) : 'sin fecha')} · edad ${esc(need.last_age_s ?? '—')} s</p>
        <p class="tiny dim">${esc(need.note || 'sin nota declarada')}</p>
        <ol class="flow-steps">${(need.steps || []).map((s) => `<li><span class="mono-s">${esc(s.ts ? shortDate(s.ts) : 'sin fecha')}</span> · ${esc(s.stage)} · ${esc(s.title || s.kind)} ${s.sha256 ? `<span class="mono-s dim">${esc(shortHash(s.sha256, 8))}</span>` : ''}</li>`).join('') || '<li class="dim">sin pasos</li>'}</ol></div>`;
      return;
    }
    const stage = snap.flow.stages.find((s) => s.id === id);
    if (!stage) return;
    const evs = (snap.events || []).filter((e) => stageOf(e) === id).slice(0, 8);
    flowDetailEl.innerHTML = `<div class="card flat"><p class="eyebrow">etapa · ${esc(stage.label)}</p><h3>${esc(stage.count)} eventos · ${esc(stage.status)}</h3>
      <p class="tiny dim">último ${esc(stage.last_ts ? shortDate(stage.last_ts) : 'nunca')} · ${esc(stage.simple || '')}</p>
      <ul class="flow-steps">${evs.map((e) => `<li><span class="mono-s">${esc(shortDate(e.ts))}</span> · ${esc(e.title || e.id)} <span class="dim">${esc(e.sha ? shortHash(e.sha, 8) : 'sin sha')}</span></li>`).join('') || '<li class="dim">sin eventos visibles</li>'}</ul>
      <p class="tiny dim">Drill-down N2/N3: pulsa una necesidad del mapa para ver sus pasos fechados.</p></div>`;
  }

  function renderProcessCoverage() {
    if (!procCoverageList) return;
    api.get('/api/process-coverage', { scope: ctx.scope }).then((r) => {
      const c = r.censo || {};
      const ramas = (snap?.branches || []).length;
      if (procCoverageState) procCoverageState.textContent = `${c.mostrados || 0}/${c.declarados || 0} procesos · ${c.aristas || 0} aristas de proceso de ${c.aristas_totales || 0} · ${c.flujos || 0} flujos · ${ramas} ramas registradas en el diario · fuente: ${esc(r.fuente || '')}`;
      // El SSoT NO declara process_id en audit_reasoning: atribuir una rama
      // por mención textual sería inventar una relación. Se muestra el censo
      // real y el estado honesto por proceso.
      procCoverageList.innerHTML = `<p class="tiny dim">Censo: ${fmtInt(ramas)} ramas · sin vínculo process_id↔finding declarado en el SSoT. No se atribuyen ramas por texto: eso sería inventarlas.</p><ul class="flow-steps">${(r.procesos || []).map((p) => `<li><span class="mono-s">${esc(p.id)}</span> · ${esc(p.label)} · nivel ${esc(p.nivel || p.level || '—')} · grado ${fmtInt(p.grado)} · ramas: <span class="badge amber">sin vínculo declarado</span></li>`).join('') || '<li class="dim">sin procesos declarados</li>'}</ul>`;
    }).catch(() => {
      if (procCoverageState) procCoverageState.textContent = 'cobertura no disponible; no se dibuja un subconjunto';
    });
  }

  function renderFlowDetail() {
    if (!flowDetailEl || !snap?.flow) return;
    const needs = snap.flow.needs || [];
    flowDetailEl.innerHTML = needs.map((n) => `<article class="flow-need" data-flow-need="${esc(n.id)}">
      <div class="row" style="justify-content:space-between">
        <strong>${esc(n.title)}</strong><span class="badge ${n.status === 'en movimiento' ? 'green' : ''}">${esc(n.status)}</span>
      </div>
      <p class="tiny dim"><span class="mono-s">${esc(n.id)}</span> · etapa ${esc(n.stage_label)} · desde ${esc(n.since ? shortDate(n.since) : 'sin paso')} · ${esc(n.changeset_id ? `#${n.changeset_id}` : 'sin changeset')} · fuente ${esc(n.source)}</p>
      <ol class="flow-steps">${(n.steps || []).map((s) => `<li><span class="mono-s">${esc(s.ts ? shortDate(s.ts) : 'sin fecha')}</span> · ${esc(s.stage)} · ${esc(s.title || s.kind)} ${s.sha256 ? `<span class="mono-s dim">${esc(shortHash(s.sha256, 8))}</span>` : '<span class="dim">sin sha</span>'}</li>`).join('') || '<li class="dim">sin pasos registrados</li>'}</ol>
      <p class="tiny dim">${esc(n.note)}</p>
    </article>`).join('');
  }

  function pulseFlow(e) {
    // Solo un evento realmente reciente y con check legible puede encender el
    // flujo. Un replay histórico nunca se pinta como "en vivo" (DEC-2).
    if (snap?.live_gate?.ok === false) return;
    const age = e?.ts ? (Date.now() - new Date(e.ts).getTime()) / 1000 : null;
    if (age === null || age > 30) return;
    const stage = stageOf(e);
    const el = flowEl.querySelector(`[data-stage="${stage}"]`);
    if (!el) return;
    el.classList.remove('is-pulse');
    void el.offsetWidth;
    el.classList.add('is-pulse');
    setTimeout(() => el.classList.remove('is-pulse'), 1800);
  }

  let replayTimer = null;
  function replayHistory() {
    if (!snap) return;
    if (replayTimer) { clearInterval(replayTimer); replayTimer = null; }
    let filtered = [...snap.events].filter((e) => e.ts);
    if (replaySession?.value === 'session' && snap.session?.last_session_start) {
      filtered = filtered.filter((e) => e.ts >= snap.session.last_session_start);
    }
    const mins = Number(replayWindow?.value || 60);
    filtered = filtered.filter((e) => Date.now() - new Date(e.ts).getTime() <= mins * 60_000);
    const from = replayFrom?.value; const to = replayTo?.value;
    if (from) filtered = filtered.filter((e) => String(e.ts).slice(0, 10) >= from);
    if (to) filtered = filtered.filter((e) => String(e.ts).slice(0, 10) <= to);
    if (replayCount) replayCount.textContent = `${filtered.length} eventos en el set reproducido`;
    const events = filtered.sort((a, b) => String(a.ts).localeCompare(String(b.ts))).slice(-14);
    if (!events.length) {
      if (flowNowEl) flowNowEl.textContent = 'reproducción · filtro sin eventos · no es en vivo';
      flowEl.classList.add('is-replay');
      replayTimer = setTimeout(() => { replayTimer = null; flowEl.classList.remove('is-replay'); }, 2500);
      return;
    }
    flowEl.classList.add('is-replay');
    let i = 0;
    const tick = () => {
      if (i >= events.length) {
        clearInterval(replayTimer); replayTimer = null;
        flowNowEl.textContent = 'reproducción terminada · no es en vivo';
        flowEl.classList.remove('is-replay');
        return;
      }
      const e = events[i];
      const stage = stageOf(e);
      flowEl.querySelectorAll('[data-stage]').forEach((x) => x.classList.toggle('is-replay-now', x.dataset.stage === stage));
      flowNowEl.textContent = `reproducción · no es en vivo · ${i + 1}/${events.length} · ${shortDate(e.ts)}`;
      i += 1;
    };
    tick();
    replayTimer = setInterval(tick, 650);
  }
  const mapView = { x: 0, y: 0, scale: 1 };
  let mapDragging = false;
  let mapStart = null;
  let mapBound = false;
  const clampScale = (v) => Math.max(0.55, Math.min(3, Math.round(v * 100) / 100));
  function applyMapTransform() {
    const svg = flowMapEl?.querySelector('svg');
    if (svg) {
      svg.style.transformOrigin = '0 0';
      svg.style.transform = `translate(${mapView.x}px,${mapView.y}px) scale(${mapView.scale})`;
    }
    if (flowZoomLabel) flowZoomLabel.textContent = `${Math.round(mapView.scale * 100)}%`;
    renderMinimap();
  }
  function renderMinimap() {
    if (!flowMinimapEl || !snap?.flow) return;
    const stages = snap.flow.stages || [];
    const needs = snap.flow.needs || [];
    const sboxes = stages.map((s, i) => `<rect x="${4 + i * 34}" y="16" width="30" height="24" class="${s.status === 'activo' || s.status === 'reciente' ? 'mm-live' : ''}"/>`).join('');
    const nboxes = needs.map((n, i) => `<rect x="${4 + (i % 6) * 38}" y="52" width="34" height="14" class="mm-need"/>`).join('');
    const w = Math.min(240, 240 / mapView.scale);
    const h = Math.min(100, 100 / mapView.scale);
    const x = Math.max(0, Math.min(240 - w, (-mapView.x / mapView.scale) * 0.2));
    const y = Math.max(0, Math.min(100 - h, (-mapView.y / mapView.scale) * 0.15));
    flowMinimapEl.innerHTML = `<svg viewBox="0 0 240 100" aria-hidden="true">${sboxes}${nboxes}<rect class="mm-view" x="${x}" y="${y}" width="${w}" height="${h}"/></svg>`;
  }
  function fitMap() { mapView.x = 0; mapView.y = 0; mapView.scale = 1; applyMapTransform(); }
  function zoomMap(factor, px = 0, py = 0) {
    const old = mapView.scale; const next = clampScale(old * factor);
    mapView.x = px - (px - mapView.x) * (next / old);
    mapView.y = py - (py - mapView.y) * (next / old);
    mapView.scale = next;
    applyMapTransform();
  }
  function focusNode(g) {
    const r = flowMapEl.getBoundingClientRect();
    const b = g.getBoundingClientRect();
    mapView.x += (r.left + r.width / 2) - (b.left + b.width / 2);
    mapView.y += (r.top + r.height / 2) - (b.top + b.height / 2);
    applyMapTransform();
  }
  function showMapTip(g, ev) {
    if (!flowMapTip) return;
    flowMapTip.hidden = false;
    flowMapTip.textContent = g.querySelector('title')?.textContent || g.dataset.node || '';
    flowMapTip.style.left = `${Math.min(window.innerWidth - 280, ev.clientX + 12)}px`;
    flowMapTip.style.top = `${Math.min(window.innerHeight - 60, ev.clientY + 12)}px`;
  }
  function attachMapUX() {
    if (mapBound || !flowMapEl) return;
    mapBound = true;
    document.addEventListener('keydown', (ev) => {
      if (ev.key === 'Escape' && document.body.contains(flowMapEl)) fitMap();
    });
    flowMapEl.addEventListener('wheel', (ev) => {
      ev.preventDefault();
      const r = flowMapEl.getBoundingClientRect();
      zoomMap(ev.deltaY < 0 ? 1.12 : 0.89, ev.clientX - r.left, ev.clientY - r.top);
    }, { passive: false });
    flowMapEl.addEventListener('pointerdown', (ev) => {
      if (ev.target.closest('[data-node]')) return;
      mapDragging = true; mapStart = { x: ev.clientX, y: ev.clientY, vx: mapView.x, vy: mapView.y };
      flowMapEl.classList.add('is-grabbing');
      flowMapEl.setPointerCapture?.(ev.pointerId);
    });
    flowMapEl.addEventListener('pointermove', (ev) => {
      if (!mapDragging || !mapStart) return;
      mapView.x = mapStart.vx + (ev.clientX - mapStart.x);
      mapView.y = mapStart.vy + (ev.clientY - mapStart.y);
      applyMapTransform();
    });
    const endDrag = () => { mapDragging = false; mapStart = null; flowMapEl.classList.remove('is-grabbing'); };
    flowMapEl.addEventListener('pointerup', endDrag);
    flowMapEl.addEventListener('pointercancel', endDrag);
    flowMapEl.addEventListener('dblclick', (ev) => {
      const g = ev.target.closest('[data-node]');
      if (g) focusNode(g);
    });
    flowMapEl.addEventListener('mouseover', (ev) => {
      const g = ev.target.closest('[data-node]');
      if (g) showMapTip(g, ev);
    });
    flowMapEl.addEventListener('mousemove', (ev) => {
      const g = ev.target.closest('[data-node]');
      if (g && flowMapTip && !flowMapTip.hidden) showMapTip(g, ev);
    });
    flowMapEl.addEventListener('mouseout', (ev) => {
      if (ev.target.closest('[data-node]') && flowMapTip) flowMapTip.hidden = true;
    });
    flowMapEl.addEventListener('keydown', (ev) => {
      const step = 24;
      if (ev.key === 'ArrowLeft') mapView.x += step;
      else if (ev.key === 'ArrowRight') mapView.x -= step;
      else if (ev.key === 'ArrowUp') mapView.y += step;
      else if (ev.key === 'ArrowDown') mapView.y -= step;
      else if (ev.key === '+' || ev.key === '=') { zoomMap(1.12); ev.preventDefault(); }
      else if (ev.key === '-' || ev.key === '_') { zoomMap(0.89); ev.preventDefault(); }
      else if (ev.key === '0' || ev.key === 'Escape') fitMap();
      else return;
      applyMapTransform();
      ev.preventDefault();
    });
  }
  flowZoomOut?.addEventListener('click', () => zoomMap(0.85));
  flowZoomIn?.addEventListener('click', () => zoomMap(1.18));
  flowZoomFit?.addEventListener('click', fitMap);
  flowPlay?.addEventListener('click', replayHistory);
  [replaySession, replayWindow, replayFrom, replayTo].forEach((el) => el?.addEventListener('change', () => {
    if (replayTimer) replayHistory();
    else if (replayCount) replayCount.textContent = 'filtros listos; pulsa reproducir';
  }));

  function renderNeedsBoard() {
    const board = snap?.needs_board || [];
    const columns = [
      { id: 'propuesta', label: 'Propuesta' }, { id: 'en_puerta', label: 'En puerta' },
      { id: 'aplicada', label: 'Aplicada' }, { id: 'verificada', label: 'Verificada' },
    ];
    const progress = new Map((snap?.flow?.needs || []).map((n) => [n.id, n]));
    const VACIO = {
      propuesta: 'sin necesidades en propuesta: aparecen al priorizarlas en Auditoría',
      en_puerta: 'sin necesidades en puerta ahora',
      aplicada: 'ninguna aplicada pendiente: al aplicar su changeset pasa a verificada',
      verificada: 'sin verificadas aún',
    };
    needsEl.innerHTML = columns.map((c) => `<div class="need-col"><p class="eyebrow">${c.label} · ${board.filter((n) => n.stage === c.id).length}</p>
      ${board.filter((n) => n.stage === c.id).map((n) => {
        const p = progress.get(n.id);
        return `<article class="sess-need is-${esc(c.id)}" data-need="${esc(n.id)}">
        <span class="mono-s dim">${esc(n.id)}</span><strong>${esc(n.title)}</strong>
        <span class="mono-s dim">${n.changeset_id ? `#${esc(n.changeset_id)}` : 'sin changeset'} · ${p?.status || 'sin movimiento'}</span>
        <span class="mono-s dim">${p?.last_ts ? `último paso ${esc(shortDate(p.last_ts))}` : 'sin paso fechado'}</span>
        <span class="need-rail" aria-hidden="true">${(p?.steps || []).slice(-6).map((s) => `<i class="is-${esc(s.stage)}" title="${esc(s.stage)} · ${esc(shortDate(s.ts))}"></i>`).join('')}</span>
        <span class="mono-s dim">${esc(n.evidence || n.source || '').slice(0, 80)}</span>
        <label class="need-priority">prioridad <select data-obs-prio="${esc(n.id)}">${[1,2,3].map((p2) => `<option value="${p2}" ${p2 === (n.priority || 1) ? 'selected' : ''}>${p2}</option>`).join('')}</select></label>
      </article>`;
      }).join('') || `<span class="tiny dim">${esc(VACIO[c.id] || '—')}</span>`}
    </div>`).join('');
  }

  const I18N = {
    es: {
      title: 'Interpretaciones auto-verificadas', note: 'Anotaciones, no hechos: el verificador decide publicar.',
      lang: 'idioma', published: 'publicadas', rejected: 'rechazadas', attempts: 'intentos',
      what: 'Qué', why: 'Por qué', after: 'Qué siguió', claims: 'claims y fuente',
      verify: 're-verificar ahora', verified: 'reproducible', notVerified: 'NO reproducible',
      scores: 'fundamento', completeness: 'completitud', distinct: 'distintividad',
      before: 'antes/después explicado', noSnap: 'No hay snapshot de archivo completo para este caso. Lo que sí existe es el artefacto citado, con su sha. Un diff real requiere snapshots antes/después firmados; el monitor no los inventa.',
      wouldProduce: 'Qué lo produciría: un snapshot antes/después firmado por la puerta, enlazado a este mismo sha.',
      source: 'fuente', rejectedTitle: 'Rechazadas por el verificador (sin fundamento o insuficiente)',
      reason: 'motivo', threshold: 'umbral',
    },
    en: {
      title: 'Self-verified interpretations', note: 'Annotations, not facts: the verifier decides publication.',
      lang: 'language', published: 'published', rejected: 'rejected', attempts: 'attempts',
      what: 'What', why: 'Why', after: 'What followed', claims: 'claims and source',
      verify: 're-verify now', verified: 'reproducible', notVerified: 'NOT reproducible',
      scores: 'grounding', completeness: 'completeness', distinct: 'distinctiveness',
      before: 'before/after explained', noSnap: 'There is no full-file snapshot for this case. What exists is the cited artifact, with its sha. A real diff requires signed before/after snapshots; the monitor does not invent them.',
      wouldProduce: 'What would produce it: a before/after snapshot signed by the gate, linked to this same sha.',
      source: 'source', rejectedTitle: 'Rejected by the verifier (ungrounded or insufficient)',
      reason: 'reason', threshold: 'threshold',
    },
  };
  let lang = (() => { try { return localStorage.getItem('tgd.lang') === 'en' ? 'en' : 'es'; } catch { return 'es'; } })();
  let interpData = null;
  const tr = (k) => I18N[lang]?.[k] || I18N.es[k] || k;

  function interpCard(c) {
    const v = c.verdict || {};
    const claims = (c.claims || []).map((x) => `<li><span class="mono-s">${esc(x.id || x.pointer || 'claim')}</span> = <span class="mono-s">${esc(String(x.expected))}</span>${x.pointer ? ` <span class="dim">(${esc(x.pointer)})</span>` : ''}</li>`).join('');
    return `<article class="interp-card" data-interp-id="${esc(c.id)}">
      <div class="row" style="justify-content:space-between"><span class="badge cyan">${esc(c.family || 'anotación')}</span><span class="badge green">${esc(tr('published'))}</span></div>
      <p class="mono-s dim" style="margin-top:6px">${esc(c.id)} · ${esc(c.lang.toUpperCase())}</p>
      <p><strong>${esc(tr('what'))}:</strong> ${esc(c.what)}</p>
      <p><strong>${esc(tr('why'))}:</strong> ${esc(c.why)}</p>
      <p><strong>${esc(tr('after'))}:</strong> ${esc(c.after)}</p>
      <div class="interp-scores"><span>${esc(tr('scores'))} <b>${esc(String(v.fundamento ?? '—'))}</b></span><span>${esc(tr('completeness'))} <b>${esc(String(v.completitud ?? '—'))}</b></span><span>${esc(tr('distinct'))} <b>${esc(String(v.distintividad ?? '—'))}</b></span><span>${esc(tr('attempts'))} <b>${esc(String((c.attempts || []).length))}</b></span></div>
      <details class="sess-audit"><summary>${esc(tr('claims'))}</summary><ul class="flow-steps">${claims}</ul><p class="tiny dim">${esc(tr('source'))}: <span class="mono-s">${esc(c.source?.file || '')}</span> · sha <span class="mono-s">${esc((c.source?.sha256 || '').slice(0, 16))}…</span></p><button type="button" class="chip-btn" data-interp-verify="${esc(c.id)}">${esc(tr('verify'))}</button><span class="mono-s dim" data-interp-verify-state="${esc(c.id)}"></span></details>
      <details class="sess-audit"><summary>${esc(tr('before'))}</summary><p class="tiny dim">${esc(tr('noSnap'))}</p><p class="tiny dim">${esc(tr('wouldProduce'))}</p><p class="tiny dim"><a href="#/audit">${esc(tr('source'))}: ${esc(c.source?.file || '')}</a></p></details>
    </article>`;
  }

  async function loadInterpretations() {
    interpLang.value = lang;
    document.documentElement.lang = lang;
    interpTitle.textContent = tr('title');
    interpNote.textContent = tr('note');
    interpRejectedLabel.textContent = tr('rejectedTitle');
    interpLangLabel.childNodes[0].nodeValue = `${tr('lang')} `;
    interpPublished.innerHTML = '<div class="skeleton">…</div>';
    try {
      const r = await api.get('/api/interpretations', { lang });
      interpData = r;
      interpSummary.textContent = `${r.published.length} ${tr('published')} · ${r.rejected.length} ${tr('rejected')} · ${tr('threshold')} ${r.thresholds?.fundamento}/${r.thresholds?.completitud}/${r.thresholds?.distintividad}`;
      interpPublished.innerHTML = r.published.map(interpCard).join('') || '<div class="empty">sin interpretaciones publicadas</div>';
      interpRejected.innerHTML = r.rejected.map((c) => `<article class="interp-card is-rejected" data-interp-id="${esc(c.id)}">
        <div class="row" style="justify-content:space-between"><span class="badge red">${esc(tr('rejected'))}</span><span class="mono-s dim">${esc(c.id)}</span></div>
        <p class="tiny dim" style="margin-top:6px">${esc(tr('reason'))}: ${esc(c.verdict?.reason || '')}</p>
        <div class="interp-scores"><span>${esc(tr('scores'))} <b>${esc(String(c.verdict?.fundamento ?? '—'))}</b></span><span>${esc(tr('completeness'))} <b>${esc(String(c.verdict?.completitud ?? '—'))}</b></span><span>${esc(tr('distinct'))} <b>${esc(String(c.verdict?.distintividad ?? '—'))}</b></span><span>${esc(tr('attempts'))} <b>${esc(String((c.attempts || []).length))}</b></span></div>
      </article>`).join('') || '<p class="tiny dim">ninguna rechazada</p>';
    } catch (e) {
      interpPublished.innerHTML = `<div class="errbox"><code>${esc(e.code || 'INTERPRETACIONES_NO_DISPONIBLES')}</code> ${esc(e.message)}</div>`;
    }
  }

  function bindInterpVerifiers() {
    interpPublished.querySelectorAll('[data-interp-verify]').forEach((b) => b.addEventListener('click', async () => {
      const id = b.dataset.interpVerify;
      const st = interpPublished.querySelector(`[data-interp-verify-state="${id}"]`);
      st.textContent = '…';
      try {
        const r = await api.get('/api/interpretations/verify', { id, lang });
        st.textContent = r.reproducible ? `${tr('verified')} · ${r.recomputed.scores.fundamento}/${r.recomputed.scores.completitud}/${r.recomputed.scores.distintividad}` : `${tr('notVerified')} · ${(r.gaps || []).join(', ')}`;
      } catch (e) { st.textContent = e.code || e.message; }
    }));
  }

  interpPublished.addEventListener('click', async (ev) => {
    const b = ev.target.closest?.('[data-interp-verify]');
    if (!b) return;
    const id = b.dataset.interpVerify;
    const st = interpPublished.querySelector(`[data-interp-verify-state="${id}"]`);
    if (st) st.textContent = '…';
    try {
      const r = await api.get('/api/interpretations/verify', { id, lang });
      if (st) st.textContent = r.reproducible ? `${tr('verified')} · ${r.recomputed.scores.fundamento}/${r.recomputed.scores.completitud}/${r.recomputed.scores.distintividad}` : `${tr('notVerified')} · ${(r.gaps || []).join(', ')}`;
    } catch (e) { if (st) st.textContent = e.code || e.message; }
  });

  interpLang?.addEventListener('change', () => {
    lang = interpLang.value === 'en' ? 'en' : 'es';
    try { localStorage.setItem('tgd.lang', lang); } catch { /* noop */ }
    loadInterpretations();
  });

  function renderAll() {
    renderEvents();
    renderFlow();
    renderFlowMap();
    renderFlowDetail();
    renderProcessCoverage();
    renderBranches();
    renderMetrics();
    renderNeedsBoard();
    renderClocks();
    if (selectedId) {
      const e = snap?.events.find((x) => x.id === selectedId);
      diffEl.innerHTML = `<h2 class="h-serif h-l">Antes / después</h2>${e ? diffHTML(e, snap) : '<div class="empty">Evento no visible con el filtro actual.</div>'}`;
    }
  }

  function selectEvent(id) {
    selectedId = id;
    renderEvents();
    const e = snap?.events.find((x) => x.id === id);
    diffEl.innerHTML = `<h2 class="h-serif h-l">Antes / después</h2>${e ? diffHTML(e, snap) : '<div class="empty">Evento no visible con el filtro actual.</div>'}`;
    if (e) {
      const stage = (snap.flow?.stages || []).find((s) => s.id === stageOf(e));
      const refs = [...new Set(`${e.title || ''} ${e.detail || ''}`.match(/\b(?:ADR|PDR)(?:-[A-Z0-9]+)+\b/g) || [])];
      const _fid = e.kind === 'incident' ? String(e.id || '').replace(/^fnd:/, '') : (e.kind === 'changeset' ? `HQ-ADV-${String(e.id || '').replace(/^cs:/, '')}` : null);
      const _auditHref = _fid ? `#/audit?incidente=${encodeURIComponent(_fid)}` : e.kind === 'negative' ? `#/audit?negativa=${encodeURIComponent(e.title || '')}` : e.kind === 'check' ? '#/audit?metrica=battery' : '#/audit';
      const _nodo = String(e.artifact?.ref || '').startsWith('decisions#') ? String(e.artifact.ref).slice('decisions#'.length) : (refs[0] || '');
      const _atlasHref = _nodo ? `#/atlas?nodo=${encodeURIComponent(_nodo)}` : '#/atlas';
      openDrawer({
        kicker: `evento · ${KIND[e.kind] || e.kind}`,
        title: e.title || e.id,
        html: `<div class="prov">
          <div class="item"><div class="k">cuándo</div><div class="v">${esc(e.ts || 'sin fecha')} · ${esc(shortDate(e.ts))} en tu zona</div></div>
          <div class="item"><div class="k">etapa y rol</div><div class="v">${esc(stage?.label || stageOf(e))} · ${esc(stage?.role || '—')}</div></div>
          <div class="item"><div class="k">gravedad / módulo</div><div class="v">${esc(e.severity || '-')} · ${esc(e.module || 'sin módulo declarado')}</div></div>
          <div class="item"><div class="k">detalle</div><p>${esc(e.detail || 'sin detalle en la fuente')}</p></div>
          <div class="item"><div class="k">artefacto</div><div class="v">${esc(e.artifact?.ref || 'sin referencia')}</div><div class="v">sha256 ${esc(e.sha || 'sin sha')}</div></div>
          <div class="item"><div class="k">fuente</div><div class="v">${esc(e.source || 'monitor')}</div></div>
          ${e.before || e.after ? `<div class="item"><div class="k">antes / después registrado</div><p class="mono-s">${esc(String(e.before || 'sin registro').slice(0, 400))} → ${esc(String(e.after || 'sin registro').slice(0, 400))}</p></div>` : ''}
          ${refs.length ? `<div class="item"><div class="k">leyes citadas</div><div class="v">${refs.map((r) => `<a href="#/atlas?nodo=${esc(r)}">${esc(r)}</a>`).join(' · ')}</div></div>` : ''}
          <div class="item"><div class="k">seguir</div><p><a href="${_auditHref}">ver checks y procedencia en Auditoría</a> · <a href="${_atlasHref}">ver en el Atlas</a></p></div>
        </div>`,
      });
    }
  }

  async function load(opts = {}) {
    if (_cargando) return;
    _cargando = true;
    try { await _loadCuerpo(opts); }
    catch (e) { if (liveTitle) liveTitle.textContent = `sesión no disponible: ${e.code || e.message} · reintentando en el siguiente pulso`; }
    finally { _cargando = false; }
  }

  async function _loadCuerpo({ initial = false, ampliar = false } = {}) {
    // 600 eventos recientes bastan para la vista y el flujo; el total sigue
    // viniendo del snapshot. Pedir 8.000 bloqueaba el gateway y retrasaba las
    // alertas (H-E6) varios segundos: por eso la ventana amplia solo cuando
    // el usuario agota la de 600 con «cargar más» (winLimit), nunca de inicio.
    const s = await api.get('/api/session', { scope: ctx.scope, limit: winLimit }, { timeoutMs: 60000 });
    snap = s;
    fingerprint = s.fingerprint || fingerprint;
    if (ampliar) {
      // Todo lo amplio ya existia: se marca visto sin disparar alertas.
      seen = new Set(s.events.map((e) => e.id));
      renderAll();
      return;
    }
    if (initial) {
      seen = new Set(s.events.map((e) => e.id));
      updateLive(s);
      // Estado JEV sin secretos (gateway /api/status): proveedor/modelo y si
      // hay llave en el entorno del proceso; el valor jamas viaja a la UI.
      api.get('/api/status', { scope: ctx.scope }).then((st) => {
        const el = host.querySelector('#session-jev');
        const linea = host.querySelector('#session-jev-line');
        if (el && st.jev) el.textContent = `JEV ${st.jev.proveedor}/${st.jev.modelo} · ${st.jev.configurado ? 'configurado' : 'sin configurar'}`;
        if (linea && st.jev) linea.textContent = `JEV · proveedor ${st.jev.proveedor} · modelo ${st.jev.modelo} · ${st.jev.configurado ? 'configurado (llave solo en entorno, nunca en la UI)' : 'sin configurar: falta la variable de entorno de la llave'} · endpoint ${st.jev.endpoint}`;
      }).catch(() => {
        const el = host.querySelector('#session-jev');
        if (el) el.textContent = 'JEV sin dato';
        const linea = host.querySelector('#session-jev-line');
        if (linea) linea.textContent = 'JEV sin dato (gateway sin respuesta sobre configuración)';
      });
      const modules = [...new Set(s.events.map((e) => e.module).filter(Boolean))].sort();
      moduleSel.innerHTML = `<option value="all">todos los módulos</option>${modules.map((m) => `<option value="${esc(m)}">${esc(m)}</option>`).join('')}`;
      await maybeSelectLatest();
    } else {
      const fresh = s.events.filter((e) => !seen.has(e.id));
      for (const e of fresh) { maybeAlert(e); seen.add(e.id); }
      updateLive(s);
      // El resalte se aplica DESPUÉS de renderFlow: si se aplica antes, el
      // render sustituye el DOM y el evento nuevo nunca se ve encendido.
      renderAll();
      for (const e of fresh) pulseFlow(e);
      return;
    }
    renderAll();
  }

  async function maybeSelectLatest() {
    if (!snap?.events?.length) return;
    const first = snap.events.find((e) => e.kind === 'changeset' || e.kind === 'negative' || e.kind === 'decision') || snap.events[0];
    selectedId = first.id;
    diffEl.innerHTML = `<h2 class="h-serif h-l">Antes / después</h2>${diffHTML(first, snap)}`;
  }

  host.querySelectorAll('#session-kinds [data-kind]').forEach((b) => b.addEventListener('click', () => {
    kind = b.dataset.kind;
    host.querySelectorAll('#session-kinds [data-kind]').forEach((x) => x.classList.toggle('is-on', x === b));
    pageSize = 60; renderEvents();
  }));
  severitySel.addEventListener('change', () => { severity = severitySel.value; pageSize = 60; renderEvents(); });
  moduleSel.addEventListener('change', () => { module = moduleSel.value; pageSize = 60; renderEvents(); });
  search.addEventListener('input', () => { q = search.value; pageSize = 60; renderEvents(); });
  moreBtn.addEventListener('click', async () => {
    if (pageSize + 60 <= (snap?.events?.length || 0)) { pageSize += 60; renderEvents(); return; }
    if ((snap?.total || 0) > (snap?.events?.length || 0)) {
      moreState.textContent = 'ampliando ventana al histórico construido…';
      winLimit = 8000;
      try { await load({ ampliar: true }); pageSize += 60; renderEvents(); }
      catch (e) { moreState.textContent = e.code || e.message; }
      return;
    }
    pageSize += 60; renderEvents();
  });

  chatSend?.addEventListener('click', async () => {
    const texto = chatRequest?.value?.trim();
    if (!texto) { chatState.textContent = 'escribe una petición'; return; }
    chatState.textContent = 'convirtiendo en propuesta…';
    try {
      const r = await api.post('/api/intake/chat', { texto, fuente: 'chat/UI' });
      chatState.textContent = `${r.sha256.slice(0, 12)}… · ${r.archivo}`;
      chatRequest.value = '';
      toast('Propuesta creada; la puerta decide');
    } catch (e) { chatState.textContent = e.code || e.message; }
  });
  host.querySelector('#session-refresh').addEventListener('click', async () => { await load(); toast('Sesión actualizada'); });
  host.querySelector('#alert-config').querySelectorAll('[data-alert]').forEach((c) => {
    c.checked = Boolean(alerts[c.dataset.alert]);
    c.addEventListener('change', () => { alerts[c.dataset.alert] = c.checked; saveAlerts(alerts); toast(`Alerta ${c.dataset.alert}: ${c.checked ? 'activa' : 'apagada'}`); });
  });
  host.querySelector('#alert-permission').addEventListener('click', async () => {
    const st = host.querySelector('#alert-permission-state');
    if (!('Notification' in window)) { st.textContent = 'no soportado'; return; }
    const p = await Notification.requestPermission();
    st.textContent = p;
    toast(`Notificación: ${p}`);
  });
  host.querySelector('#needs-observation-save').addEventListener('click', async () => {
    const st = host.querySelector('#needs-observation-state');
    const priorities = {};
    host.querySelectorAll('[data-obs-prio]').forEach((s) => { priorities[s.dataset.obsPrio] = Number(s.value); });
    st.textContent = 'guardando…';
    try {
      const r = await api.post('/api/needs/observation/prioritize', { priorities });
      st.textContent = `${r.sha256.slice(0, 12)}… · ${r.archivo}`;
      toast('Prioridad de observación guardada como propuesta');
    } catch (e) { st.textContent = e.code || e.message; }
  });

  adminPropose?.addEventListener('click', async () => {
    const next = window.__TGD_ADMIN_NEXT__;
    if (!next) { adminState.textContent = 'sin decisión abierta'; return; }
    adminState.textContent = 'generando propuesta…';
    try {
      const r = next.kind === 'proposal'
        ? await api.post('/api/needs/prioritize', { priorities: { [next.id]: 1 } })
        : await api.post('/api/needs/observation/prioritize', { priorities: { [next.id]: 1 } });
      adminState.textContent = `${r.sha256.slice(0, 12)}… · ${r.archivo}`;
      toast('Propuesta creada; no se instaló nada');
    } catch (e) { adminState.textContent = e.code || e.message; }
  });

  backupBtn?.addEventListener('click', async () => {
    backupState.textContent = 'leyendo backup y calculando sha…';
    try {
      const r = await api.get('/api/session/backup-diff?limit=40');
      if (!r.ok) {
        backupState.textContent = `${r.code || 'BACKUP_NO_VERIFICADO'} · ${r.detalle || ''}`;
        backupResult.innerHTML = `<div class="errbox"><code>ROJO</code> Fuente no verificada: no se muestra ningún diff.</div>`;
        return;
      }
      backupState.textContent = `sha ${shortHash(r.fuente.sha256, 10)} · ${esc(r.alcance)}`;
      backupResult.innerHTML = `<div class="receipt"><span class="h">deriva acumulada · auditoría</span>
        <span class="p">entradas en backup: ${fmtInt(r.conteo.entradas_backup_taller)} · vivos considerados: ${fmtInt(r.conteo.archivos_vivos_considerados)}</span>
        <span class="p">idénticos: ${fmtInt(r.conteo.identicos)} · modificados: ${fmtInt(r.conteo.modificados)} · añadidos: ${fmtInt(r.conteo.anadidos_vivos)} · ausentes: ${fmtInt(r.conteo.ausentes_en_vivo)}</span>
        <span class="p">muestra: ${r.conteo.muestra}/${r.conteo.limite} · no es progreso gobernado · sin snapshots</span></div>
        ${r.filas.length ? `<ul class="flow-steps">${r.filas.map((f) => `<li><span class="mono-s">${esc(f.ruta)}</span> ${esc(shortHash(f.sha_backup, 8))} → ${esc(shortHash(f.sha_vivo, 8))}</li>`).join('')}</ul>` : ''}`;
      toast('Diff de auditoría calculado');
    } catch (e) { backupState.textContent = e.code || e.message; }
  });

  host.querySelector('#session-export').addEventListener('click', async () => {
    exportState.textContent = 'empaquetando ZIP…';
    try {
      const r = await fetch(`${api.base}/api/session/export?scope=${encodeURIComponent(ctx.scope)}`);
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const blob = await r.blob();
      const sha = r.headers.get('x-tgd-sha256') || '';
      const events = r.headers.get('x-tgd-events') || '—';
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = `tgd-session-${ctx.scope}-${Date.now()}.zip`;
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 5000);
      exportState.innerHTML = `<span class="receipt"><span class="h">export verificado</span><span class="p">sha256: ${esc(sha)}</span><span class="p">eventos: ${esc(events)} · bytes: ${fmtInt(blob.size)}</span><span class="p">ZIP con manifiesto; sin tokens/coste (D-3)</span></span>`;
      localStorage.setItem('tgd.session.lastExport', JSON.stringify({ sha, bytes: blob.size, events }));
      toast('Sesión exportada');
    } catch (e) { exportState.innerHTML = `<div class="errbox"><code>${esc(e.code || '')}</code> ${esc(e.message)}</div>`; }
  });

  host.querySelector('#session-import').addEventListener('change', async (ev) => {
    const f = ev.target.files?.[0]; if (!f) return;
    exportState.textContent = 'verificando paquete…';
    try {
      const b64 = await new Promise((resolve, reject) => {
        const r = new FileReader();
        r.onload = () => resolve(String(r.result).split(',')[1] || '');
        r.onerror = reject; r.readAsDataURL(f);
      });
      const r = await api.post('/api/session/import', { dataBase64: b64 });
      exportState.innerHTML = `<span class="receipt"><span class="h">paquete importado y verificado</span><span class="p">zip sha256: ${esc(r.zip_sha256)}</span><span class="p">eventos: ${fmtInt(r.event_count)} · orden: ${r.order_ok ? 'idéntico' : 'distinto'}</span><span class="p">sha manifiesto: ${esc(r.manifest_sha256)}</span></span>`;
      localStorage.setItem('tgd.session.lastImport', JSON.stringify(r));
      toast('Paquete verificado');
    } catch (e) { exportState.innerHTML = `<div class="errbox"><code>${esc(e.code || '')}</code> ${esc(e.message)}</div>`; }
  });

  window.__TGD_SESSION__ = () => snap;
  window.__TGD_SESSION_STATE__ = () => ({ kind, severity, module, q, selectedId, visible: filtered().length, total: snap?.events?.length || 0, active: snap?.active });

  load({ initial: true }).catch((e) => {
    list.innerHTML = `<li class="errbox"><code>${esc(e.code || '')}</code> ${esc(e.message)}</li>`;
  });
  loadInterpretations().catch((e) => {
    interpPublished.innerHTML = `<div class="errbox"><code>${esc(e.code || '')}</code> ${esc(e.message)}</div>`;
  });

  poll = setInterval(() => { load().catch(() => {}); }, 5000);
  try {
    es = new EventSource(`${api.base}/api/session/stream?scope=${encodeURIComponent(ctx.scope)}`);
    es.addEventListener('negative', (ev) => {
      try {
        const n = JSON.parse(ev.data);
        maybeAlert({
          id: `livneg:${n.id}`, kind: 'negative', severity: 'red', ts: n.at,
          title: n.code || 'READONLY_MUTACION_RECHAZADA',
          title_simple: 'Guard de solo lectura (esperado) · petición redirigida a intake',
          guard_expected: true,
          detail: n.detalle || 'mutación rechazada por el gateway',
          artifact: { type: 'gateway', ref: `rejected#${n.id} · ${n.path || ''}`, sha256: null },
        });
      } catch { /* noop */ }
    });
    es.addEventListener('session', (ev) => {
      try {
        const s = JSON.parse(ev.data);
        updateLive(s);
        if (snap && s.fingerprint && s.fingerprint !== fingerprint) {
          fingerprint = s.fingerprint;
          clearTimeout(refreshTimer);
          refreshTimer = setTimeout(() => { load().catch(() => {}); }, 100);
        }
        if (snap && s.metrics) { snap.metrics = s.metrics; renderMetrics(); }
      } catch { /* noop */ }
    });
  } catch { /* SSE no disponible; el poll sigue */ }

  window.__TGD_CLEANUP__ = () => {
    if (poll) clearInterval(poll);
    if (refreshTimer) clearTimeout(refreshTimer);
    if (es) es.close();
  };
}
