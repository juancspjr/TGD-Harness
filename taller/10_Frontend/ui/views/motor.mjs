// TGD · views/motor.mjs — la superficie del motor, visible como tal (D2).
// Antes de esta vista, lo que el motor hace estaba disperso con otros
// nombres (exportar en Auditoría, «para el agente» en Atlas, JEV en
// Harness) y el usuario no lo encontraba: el motor estaba activo pero
// invisible como identidad. Aquí se agrupa, etiquetado como del motor:
// estado vivo, cobertura generada, dataset y su acción de exportación.
import { api } from '../api.mjs';
import { esc, toast, fmtInt } from '../ui.mjs';

export function render() {
  return `
  <div class="page">
    <div class="page-head">
      <div>
        <p class="eyebrow">motor · puerta y evidencia</p>
        <h1 class="h-serif h-xl">Motor</h1>
        <p class="lead">Todo lo que ejecuta el motor, junto y con este nombre: estado vivo, cobertura medida, dataset de entrenamiento y la acción de exportar. Nada escribe en el SSoT desde aquí: cada acción produce artefactos en <code>estado/</code> o entra por <code>preflight → amend</code>.</p>
      </div>
      <span class="spacer"></span>
      <div class="row wrap"><span class="badge cyan">en vivo</span><span class="badge">sin secretos</span></div>
    </div>

    <section class="section" id="motor-status-section">
      <div class="section-head"><h2>Estado del motor</h2><span class="line"></span><span class="mono-s dim" id="motor-status-state">consultando…</span></div>
      <div id="motor-status"></div>
    </section>

    <section class="section" id="motor-cobertura-section">
      <div class="section-head"><h2>Cobertura (módulos y checks)</h2><span class="line"></span><span class="mono-s dim" id="motor-cobertura-state">consultando…</span></div>
      <div id="motor-cobertura"></div>
    </section>

    <section class="section" id="motor-dataset-section">
      <div class="section-head"><h2>Dataset del motor</h2><span class="line"></span><span class="mono-s dim" id="motor-dataset-state">consultando…</span></div>
      <div id="motor-dataset"></div>
      <div class="row" style="margin-top:10px">
        <label class="tiny dim">formato <select id="motor-formato" aria-label="formato de exportación del motor"><option value="jsonl">JSONL</option><option value="csv">CSV</option><option value="json">JSON</option></select></label>
        <button type="button" class="chip-btn" id="motor-export">exportar dataset depurado (nueva versión)</button>
        <span class="mono-s dim" id="motor-export-state"></span>
      </div>
    </section>

    <section class="section" id="motor-acciones-section">
      <div class="section-head"><h2>Mantenimiento por script</h2><span class="line"></span><span class="mono-s dim" id="motor-accion-state">herramientas gobernadas, sin SQL desde la UI</span></div>
      <p class="tiny dim">Botones que ejecutan los scripts del motor (whitelist del gateway): validar sin escribir el diario, cotejar el proceso completo, limpiar copias del sandbox de ≥1 día, regenerar vistas/tarjeta y generar el paquete completo de instalación. El paquete tarda ~25 min: corre en segundo plano, un solo job, con su estado aquí mismo.</p>
      <div class="row wrap" style="margin-top:8px">
        <button type="button" class="chip-btn" data-accion="validar">validar (sin diario)</button>
        <button type="button" class="chip-btn" data-accion="proceso">proceso + cotejo</button>
        <button type="button" class="chip-btn" data-accion="limpiar">limpiar copias ≥1d</button>
        <button type="button" class="chip-btn" data-accion="regen">regenerar vistas</button>
        <button type="button" class="chip-btn" data-accion="paquete">generar paquete completo</button>
        <button type="button" class="chip-btn" data-cancelar="paquete">cancelar paquete en curso</button>
        <button type="button" class="chip-btn" data-accion="hijo">probar hijo fresco (génesis, sin encender)</button>
      </div>
      <pre id="motor-accion-out" class="code-block" style="margin-top:8px;max-height:300px;overflow:auto">sin ejecutar: la salida de cada acción aparece aquí.</pre>
    </section>
  </div>`;
}

const fila = (nombre, detalle) =>
  `<div class="row" style="justify-content:space-between"><span>${esc(nombre)}</span><span class="mono-s dim">${esc(detalle)}</span></div>`;

export function mount(host) {
  const stEl = host.querySelector('#motor-status');
  const stState = host.querySelector('#motor-status-state');
  api.get('/api/status', { scope: 'padre' }).then((st) => {
    if (!st?.ok) throw new Error('sin estado');
    if (stEl) stEl.innerHTML = [
      fila('GSH vivo', `${String(st.gsh || '').slice(0, 16)}…`),
      fila('changesets', `${fmtInt(st.changesets || 0)} · cabeza de cadena ${esc(String(st.chain_seq ?? '—'))}`),
      fila('checkpoints', `${fmtInt(st.checkpoints || 0)}`),
      fila('juez externo (JEV)', st.jev ? `${st.jev.proveedor} · ${st.jev.modelo} · llave ${st.jev.configurado ? 'presente' : 'ausente'}${st.jev.fuente_llave ? ' (' + st.jev.fuente_llave + ')' : ''}` : 'sin dato'),
    ].join('');
    if (stState) stState.textContent = 'medido en vivo';
  }).catch(() => {
    if (stEl) stEl.innerHTML = '<p class="tiny dim">estado no disponible; no se inventan números.</p>';
    if (stState) state_text(stState);
  });

  const cobEl = host.querySelector('#motor-cobertura');
  const cobState = host.querySelector('#motor-cobertura-state');
  const cargarCobertura = () => {
    if (cobState) cobState.textContent = 'calculando…';
    let resuelta = false;
    const lento = setTimeout(() => { if (!resuelta && cobState && cobState.textContent === 'calculando…') cobState.textContent = 'tardando más de 8 s (cálculo real en curso)…'; }, 8000);
    api.get('/api/cobertura', { scope: 'padre' }, { timeoutMs: 60000 }).then((c) => { resuelta = true; clearTimeout(lento);
    const r = c?.resumen || {};
    if (!c?.ok || !r.modulos) throw new Error('sin cobertura');
    if (cobEl) cobEl.innerHTML = [
      fila('módulos del motor', `${fmtInt(r.modulos)} (${fmtInt(r.nominal || 0)} con caso nominal · ${fmtInt(r.clausura || 0)} por clausura · ${fmtInt(r.entrypoint || 0)} entrypoint)`),
      fila('checks del gate', `${fmtInt(r.checks || 0)} (${(r.checks_solo || []).length} con caso --solo: ${(r.checks_solo || []).join(', ') || '—'}; el resto vía validate completo)`),
      fila('criterios clasificados', `${fmtInt(r.criterios || 0)} · sin runner (advertencia): ${esc((r.criterios_sin_runner || []).join(', ') || '—')}`),
      fila('criterios por clase', Object.entries(c.criterios_por_clase || {}).map(([k, v]) => `${k} ${fmtInt(v)}`).join(' · ') || 'sin clases'),
    ].join('');
    if (cobState) cobState.textContent = c.desde_cache ? 'mapa de tgd_cobertura · caché por GSH (instantánea)' : 'mapa generado por tgd_cobertura';
    }).catch((e) => {
      resuelta = true; clearTimeout(lento);
      if (cobEl) cobEl.innerHTML = `<p class="tiny dim">${e?.code === 'TIMEOUT' ? 'cobertura tardó demasiado; reintenta (el cálculo es real y puede tardar)' : 'cobertura no disponible; no se inventan números.'} <button type="button" class="chip-btn" id="motor-cob-retry">reintentar</button></p>`;
      host.querySelector('#motor-cob-retry')?.addEventListener('click', cargarCobertura);
      if (cobState) state_text(cobState);
    });
  };
  cargarCobertura();

  const dsEl = host.querySelector('#motor-dataset');
  const dsState = host.querySelector('#motor-dataset-state');
  const pintarDataset = (d) => {
    const f = d.salud?.fuentes || {};
    const b = d.benchmark || {};
    const may = b.mayoria_siempre_aplicado || {};
    if (dsEl) dsEl.innerHTML = [
      fila('specs (entrada gobernada)', `${fmtInt(f.changeset_spec?.filas || 0)} · únicas ${fmtInt(f.changeset_spec?.unicas_sha256 || 0)}`),
      fila('salud-puerta', `agente_id vacío ${fmtInt(f.changesets?.agente_id_vacio || 0)} (últimos 100: ${fmtInt(f.changesets?.agente_id_vacio_recientes100 || 0)})`),
      fila('versión vigente', d.export_vigente ? `${d.export_vigente.version} · gsh ${String(d.export_vigente.gsh || '').slice(0, 12)}…${d.export_vigente.split_temporal ? ` · split ${fmtInt(d.export_vigente.split_temporal.train || 0)}/${fmtInt(d.export_vigente.split_temporal.test || 0)}` : ''}` : 'sin exportación todavía'),
      fila('benchmark base (sin entrenar)', `falsos verdes mayoría ${fmtInt(may.falsos_verdes || 0)} (${(Number(may.tasa_falsos_verdes ?? 0) * 100).toFixed(2)}%) · test ${fmtInt(may.n_test || 0)}`),
    ].join('');
    if (dsState) dsState.textContent = d.salud?.resumen || 'salud medida';
  };
  const cargarDataset = () => api.get('/api/dataset', { scope: 'padre' }, { timeoutMs: 120000 }).then((d) => {
    if (d.ok) pintarDataset(d);
    else if (dsEl) dsEl.innerHTML = '<p class="tiny dim">dataset no disponible; no se inventan conteos. <button type="button" class="chip-btn" id="motor-ds-retry">reintentar</button></p>';
  }).catch(() => {
    if (dsEl) dsEl.innerHTML = '<p class="tiny dim">dataset no disponible o tardó demasiado; no se inventan conteos. <button type="button" class="chip-btn" id="motor-ds-retry">reintentar</button></p>';
  }).then(() => { host.querySelector('#motor-ds-retry')?.addEventListener('click', cargarDataset); });
  cargarDataset();

  host.querySelector('#motor-export')?.addEventListener('click', async () => {
    const st = host.querySelector('#motor-export-state');
    if (st) st.textContent = 'exportando…';
    try {
      const formato = host.querySelector('#motor-formato')?.value || 'jsonl';
      const r = await api.post('/api/dataset/export', { formato });
      const tot = r.manifiesto ? Object.values(r.manifiesto.archivos || {}).reduce((a, x) => a + (x.filas || 0), 0) : 0;
      if (st) st.textContent = `${r.version} (${String(r.formato || formato)}) · ${fmtInt(tot)} filas · gsh ${String(r.manifiesto?.gsh || '').slice(0, 12)}…`;
      toast('Dataset exportado con manifiesto (acción del motor)');
      cargarDataset();
    } catch (e) { if (st) st.textContent = e.code || e.message; }
  });

  const accOut = host.querySelector('#motor-accion-out');
  const accState = host.querySelector('#motor-accion-state');
  let accPoll = null;
  api.get('/api/actions/estado').then((e) => {
    const h = e.historial_ultimo;
    if (h && accState) accState.textContent = `última acción registrada: ${h.accion} · rc=${h.rc ?? 'en curso'} · ${String(h.ts || '').replace('T', ' ').slice(0, 19)}`;
  }).catch(() => {});
  host.querySelectorAll('[data-accion]').forEach((b) => b.addEventListener('click', async () => {
    const nombre = b.dataset.accion;
    if (accState) accState.textContent = nombre === 'paquete' ? 'paquete en curso (segundo plano, ~25 min)…' : 'ejecutando…';
    try {
      const r = await api.post(`/api/actions/${nombre}`, {});
      if (nombre === 'paquete') {
        if (accState) accState.textContent = 'paquete lanzado; consultando estado cada 10 s…';
        if (accPoll) clearInterval(accPoll);
        accPoll = setInterval(async () => {
          try {
            const e = await api.get('/api/actions/estado');
            if (accOut) accOut.textContent = `paquete · ${e.paquete?.running ? `corriendo desde ${e.paquete.started_at} · ~${e.paquete.progreso_pct ?? '—'}% aprox por bitácora · ${e.paquete.elapsed_s ?? '—'}s${e.paquete.cancelled ? ' · cancelación pedida' : ''}` : `rc=${e.paquete?.rc}${e.paquete?.cancelled ? ' (cancelado)' : ''}`}\n${String(e.cola || '').slice(-4000)}`;
            if (!e.paquete?.running) { clearInterval(accPoll); accPoll = null; if (accState) accState.textContent = e.paquete?.cancelled ? 'paquete cancelado' : 'paquete terminado'; toast(e.paquete?.cancelled ? 'Paquete cancelado' : 'Paquete terminado; paquete_listo se refleja al refrescar'); }
          } catch { /* reintenta en el siguiente pulso */ }
        }, 10000);
        return;
      }
      if (accOut) accOut.textContent = `${nombre} · rc=${r.rc ?? '—'} · ${r.duracion_s ?? '—'}s\n${String(r.salida || '').slice(-4000)}`;
      if (accState) accState.textContent = r.ok ? 'terminado' : 'con error (ver salida)';
    } catch (e) { if (accState) accState.textContent = e.code || e.message; if (accOut) accOut.textContent = `${e.code || ''} ${e.message || ''}`; }
  }));
  host.querySelector('[data-cancelar="paquete"]')?.addEventListener('click', async () => {
    if (accState) accState.textContent = 'pidiendo cancelación del paquete…';
    try {
      const r = await api.post('/api/actions/paquete/cancelar', {});
      if (accState) accState.textContent = r.ok ? 'cancelación pedida; el estado se actualiza solo' : 'sin paquete en curso';
    } catch (e) { if (accState) accState.textContent = e.code || e.message; }
  });
}

function state_text(el) { if (el) el.textContent = 'sin dato'; }
