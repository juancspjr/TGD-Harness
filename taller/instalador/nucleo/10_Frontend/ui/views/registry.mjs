// TGD · views/registry.mjs — censo instalado-vs-usado y propuestas aditivas.
import { api } from '../api.mjs';
import { esc, fmtInt, badge, openDrawer, toast, shortHash } from '../ui.mjs';

let last = null;

export function render(ctx) {
  const s = ctx.snapshot;
  if (!s?.ok) return `<div class="page"><div class="empty">Sin BD para ${esc(ctx.scope)}.</div></div>`;
  return `
  <div class="page">
    <div class="page-head">
      <div>
        <p class="eyebrow">registro aditivo</p>
        <h1 class="h-serif h-xl">Lo instalado no es lo usado</h1>
        <p class="lead">Capacidades gobernadas, skills, MCP y adaptadores CLI. Cada alta exige <strong>contrato + negativa + ADR accepted</strong>; la UI solo crea una propuesta, nunca una dependencia ciega.</p>
      </div>
      <span class="spacer"></span>
      <div class="row wrap"><span class="badge cyan">sin npm deps</span><span class="badge amber">propuesta ≠ instalación</span></div>
    </div>

    <div class="grid grid-4" id="reg-summary"><div class="skeleton">censando…</div></div>

    <div class="grid grid-2" style="margin-top:12px" data-testid="reg-explain">
      <div class="card flat"><p class="eyebrow">qué significa cada contador</p><div id="reg-defs" class="reg-defs"><p class="tiny dim">cargando definiciones…</p></div></div>
      <div class="card flat"><p class="eyebrow">invocaciones por agente / orquestación</p><div id="reg-invocations" data-testid="reg-invocations"><p class="tiny dim">cargando invocaciones…</p></div></div>
    </div>

    <section class="section" id="pattern-stage" data-testid="pattern-stage" style="margin-top:18px">
      <div class="section-head"><h2>Análisis de patrones y decisiones agnósticas</h2><span class="line"></span><span class="mono-s dim" id="pattern-censo">—</span></div>
      <p class="tiny dim">Etapa visible del sistema: propuesta → extracción de forma → validación/revalidación → pesos. Procedencia: tablas gobernadas; sin dominio del padre.</p>
      <div class="grid grid-4" id="pattern-steps"><div class="skeleton">leyendo etapa…</div></div>
      <div class="card flat" style="margin-top:10px"><p class="eyebrow">patrón recomendado</p><div id="pattern-rec"><p class="tiny dim">calculando recomendación desde los éxitos registrados…</p></div></div>
      <div class="card flat" style="margin-top:10px"><p class="eyebrow">patrones absorvidos en la BD · gobernanza y dominio (todos los activos)</p>
        <div class="table-wrap" role="region" aria-label="Patrones absorbidos de la BD" tabindex="0" style="margin-top:8px"><table class="pat-table"><caption>Todos los patrones registrados en system_patterns, agrupados por categoría — un patrón activo ya está absorbido; marcar uno solo crea una propuesta de análisis en tu caso</caption><thead><tr><th scope="col">sel.</th><th scope="col">patrón</th><th scope="col">tipo</th><th scope="col">estado</th><th scope="col">disparador</th><th scope="col">confianza</th><th scope="col">éxitos</th><th scope="col">usos</th></tr></thead><tbody id="pattern-rows"><tr><td colspan="8" class="dim">leyendo patrones…</td></tr></tbody></table></div>
        <div class="row" style="margin-top:8px"><button type="button" class="chip-btn" id="pattern-analyze">analizar seleccionados y adicionales</button><span class="mono-s dim" id="pattern-analyze-state"></span></div>
        <p class="tiny dim" style="margin-top:6px">Recomendado = mayor success_count registrado (los éxitos mandan, no la opinión). Analizar guarda una propuesta con sha en el outbox: no aplica nada; los patrones que apliquen irán por la puerta como siempre.</p>
      </div>
      <div class="card flat" style="margin-top:10px"><p class="eyebrow">patrones del vault de diseño · archivo curado (distinto de las formas de la BD)</p>
        <div class="table-wrap" role="region" aria-label="Patrones del vault" tabindex="0" style="margin-top:8px"><table class="pat-table"><caption>Patrones de diseño del vault, agrupados por categoría</caption><thead><tr><th scope="col">patrón</th><th scope="col">categoría</th><th scope="col">tipo</th><th scope="col">evento disparador</th></tr></thead><tbody id="pattern-vault-rows"><tr><td colspan="4" class="dim">leyendo vault…</td></tr></tbody></table></div>
      </div>
    </section>

    <div class="reg-grid" style="margin-top:18px">
      <div>
        <div class="toolbar">
          <div class="search" style="min-width:220px"><span class="dim" aria-hidden="true">⌕</span><input id="reg-search" type="search" placeholder="filtrar id, fuente o clase…" aria-label="Filtrar registro"></div>
          <select class="select" id="reg-filter" aria-label="Filtrar por clase">
            <option value="all">todo</option><option value="gobernada">gobernadas</option>
            <option value="skill">skills</option><option value="mcp">mcp</option><option value="cli">cli</option><option value="sin">sin contrato/negativa</option>
          </select>
          <span class="spacer"></span>
          <span class="mono-s dim" id="reg-count">—</span>
        </div>
        <div class="table-wrap" style="max-height:620px">
          <table class="reg-table"><thead><tr><th>id</th><th>clase</th><th>instalado</th><th>uso (evidencia)</th><th>qué lo prueba</th><th>contrato</th><th>negativa</th><th>autoriza</th></tr></thead><tbody id="reg-rows"></tbody></table>
        </div>
        <div class="card flat" style="margin-top:14px"><h3>Lectura honesta</h3>
          <p class="small muted" style="margin-top:6px"><strong>Instalado</strong> significa que el archivo, binario o configuración existe. <strong>Usado</strong> significa que hay una prueba de que se ejecutó en esta sesión. No son lo mismo: un skill puede estar instalado y nunca haberse invocado.</p>
          <table class="matrix" style="margin-top:8px"><thead><tr><th>tipo</th><th>instalado</th><th>usado = prueba</th><th>si no hay prueba</th></tr></thead><tbody>
            <tr><td>capacidad gobernada</td><td>módulo con hash</td><td>check enlazado o uso de patrón</td><td>sin evidencia de uso</td></tr>
            <tr><td>adaptador CLI</td><td>binario localizado</td><td>probe ejecutado ahora (comando + exit)</td><td>probe falló</td></tr>
            <tr><td>skill / MCP</td><td>SKILL.md o config</td><td>línea JSON de invocación con timestamp y sha</td><td>ámbar, nunca verde</td></tr>
          </tbody></table>
          <p class="tiny dim" style="margin-top:8px">El parser lee solo líneas JSON estructuradas del log de sesión; la prosa que menciona un skill no cuenta. Si no hay invocación, la etiqueta sigue siendo <code>no instrumentado</code>. Los CLI sí tienen probe real.</p>
        </div>
      </div>

      <aside class="reg-side">
        <div class="card">
          <p class="eyebrow">alta por la puerta</p>
          <h3 style="margin-top:4px">Propuesta de herramienta</h3>
          <p class="small muted" style="margin-top:6px">Se guarda en <code>estado/PROPUESTAS_FRONTEND</code>. No se instala ni se escribe la BD. La puerta decide.</p>
          <form id="reg-form" style="margin-top:12px;display:flex;flex-direction:column;gap:10px">
            <div class="field"><label for="p-id">id</label><input id="p-id" value="graphflow-mcp" autocomplete="off"></div>
            <div class="field"><label for="p-clase">clase</label><select id="p-clase"><option>skill</option><option selected>mcp</option><option>plugin</option><option>cli</option><option>herramienta</option><option>proyecto_git</option></select></div>
            <div class="field"><label for="p-fuente">fuente</label><input id="p-fuente" value="npm:@roarpeng/graphflow@3.3.0" autocomplete="off"></div>
            <div class="field"><label for="p-contrato">contrato (pin)</label><input id="p-contrato" value="npm:@roarpeng/graphflow@3.3.0" autocomplete="off"><span class="hint">versión x.y.z o sha256; “latest” se rechaza</span></div>
            <div class="field"><label for="p-negativa">negativa</label><input id="p-negativa" value="MCP_UNAUTHORIZED" autocomplete="off"><span class="hint">el check que debe disparar si falta autorización</span></div>
            <div class="field"><label for="p-adr">ADR que autoriza</label><input id="p-adr" value="ADR-011" autocomplete="off"></div>
            <div class="row"><button type="submit" class="btn primary" id="p-submit">proponer</button><button type="button" class="btn ghost" id="p-negative">probar negativa</button></div>
            <div id="p-result"></div>
          </form>
        </div>
        <div class="card flat" style="margin-top:12px"><p class="eyebrow">propuestas recientes</p><div id="p-list" class="small dim" style="margin-top:6px">—</div></div>
      </aside>
    </div>
  </div>`;
}

function yes(v) {
  if (v === true) return `<span class="signal on"></span>sí`;
  if (v === false) return `<span class="signal off"></span>no`;
  return `<span class="signal warn"></span>${esc(v || 'no instrumentado')}`;
}

function usoCell(r) {
  if (r.usado === true) return `<span class="signal on"></span>sí<div class="mono-s dim">${esc(r.uso || '')}</div>`;
  if (r.instrumentado === false) return `<span class="signal warn"></span>no instrumentado<div class="mono-s dim">instalado ≠ usado</div>`;
  return `<span class="signal off"></span>no<div class="mono-s dim">${esc(r.uso || 'sin evidencia')}</div>`;
}

function evCell(r) {
  const e = r.evidencia_uso || {};
  const cls = e.nivel === 'probado_ahora' ? 'green' : (e.nivel === 'telemetria_gobernada' ? 'cyan' : 'amber');
  const label = e.nivel || 'sin_instrumentar';
  return `<span class="badge ${cls}">${esc(label)}</span><div class="mono-s dim">${esc(e.fuente || 'sin fuente')}</div><div class="tiny dim" title="${esc(e.que_lo_probaria || '')}">${esc((e.detalle || '').slice(0, 70))}</div>`;
}

export function mount(host, ctx) {
  const rows = host.querySelector('#reg-rows');
  const count = host.querySelector('#reg-count');
  const filter = host.querySelector('#reg-filter');
  const search = host.querySelector('#reg-search');
  const summary = host.querySelector('#reg-summary');
  const defsEl = host.querySelector('#reg-defs');
  const invEl = host.querySelector('#reg-invocations');
  const patternSteps = host.querySelector('#pattern-steps');
  const patternCenso = host.querySelector('#pattern-censo');
  let data = null;

  function paint() {
    if (!data) return;
    const q = search.value.toLowerCase();
    const f = filter.value;
    const items = data.items.filter((r) => {
      if (q && !`${r.id} ${r.nombre} ${r.clase} ${r.fuente}`.toLowerCase().includes(q)) return false;
      if (f === 'all') return true;
      if (f === 'gobernada') return r.clase === 'capacidad gobernada';
      if (f === 'sin') return !r.contrato || !r.negativa;
      return r.clase === f;
    });
    count.textContent = `${items.length}/${data.items.length}`;
    rows.innerHTML = items.map((r, i) => `<tr class="rowlink" data-reg="${i}">
      <td><div class="mono" style="font-size:10.5px">${esc(r.id)}</div><div class="small dim trunc">${esc(r.nombre)}</div></td>
      <td><span class="badge ${r.clase === 'capacidad gobernada' ? 'cyan' : ''}">${esc(r.clase)}</span></td>
      <td>${yes(r.instalado)}</td><td>${usoCell(r)}</td><td>${evCell(r)}</td>
      <td>${r.contrato ? `<span class="mono-s">${esc(String(r.contrato).slice(0, 36))}</span>` : '<span class="badge red">sin contrato</span>'}</td>
      <td>${r.negativa ? `<span class="mono-s">${esc(String(r.negativa).slice(0, 32))}</span>` : '<span class="badge red">sin negativa</span>'}</td>
      <td class="mono-s">${esc(r.autoriza || '—')}</td>
    </tr>`).join('') || `<tr><td colspan="8" class="dim">sin filas para el filtro</td></tr>`;
    rows.querySelectorAll('[data-reg]').forEach((tr) => tr.addEventListener('click', () => {
      const r = items[Number(tr.dataset.reg)];
      openDrawer({
        kicker: 'registro', title: r.nombre || r.id,
        html: `<div class="prov">
          <div class="item"><div class="k">id / clase</div><div class="v">${esc(r.id)} · ${esc(r.clase)}</div></div>
          <div class="item"><div class="k">fuente</div><div class="v">${esc(r.fuente)}</div></div>
          <div class="item"><div class="k">instalado</div><div class="v">${esc(String(r.instalado))}</div></div>
          <div class="item"><div class="k">usado</div><div class="v">${esc(String(r.usado))} · ${esc(r.uso || '')}</div></div>
          <div class="item"><div class="k">evidencia de uso</div><div class="v">${esc(r.evidencia_uso?.nivel || 'sin_instrumentar')} · ${esc(r.evidencia_uso?.fuente || 'sin fuente')}<br><span class="dim">${esc(r.evidencia_uso?.detalle || '')}</span><br><span class="tiny dim">qué lo probaría: ${esc(r.evidencia_uso?.que_lo_probaria || '')}</span></div></div>
          <div class="item"><div class="k">contrato</div><p>${esc(r.contrato || 'SIN CONTRATO')}</p></div>
          <div class="item"><div class="k">negativa</div><p>${esc(r.negativa || 'SIN NEGATIVA')}</p></div>
          <div class="item"><div class="k">autoriza</div><div class="v">${esc(r.autoriza || '—')}</div></div>
          <div class="item"><div class="k">gate</div><div class="v">${esc(r.gate)}</div></div>
          ${r.modulos ? `<div class="item"><div class="k">módulos</div><div class="v">${r.modulos.map((m) => `${esc(m.path)} · ${m.exists ? 'ok' : 'AUSENTE'} · ${esc(shortHash(m.sha256, 12))}`).join('<br>')}</div></div>` : ''}
        </div>`,
      });
    }));
  }

  api.registry(ctx.scope).then((r) => {
    data = r;
    summary.innerHTML = `
      <div class="card" title="${esc(r.definiciones?.gobernadas || '')}"><div class="k">gobernadas usadas</div><div class="v">${fmtInt(r.resumen.gobernadas_usadas)}/${fmtInt(r.resumen.gobernadas)}</div><div class="sub">${fmtInt(r.resumen.gobernadas_instaladas)} instaladas · check/patrón</div><div class="foot">${badge('telemetría gobernada', 'cyan')}</div></div>
      <div class="card" title="${esc(r.definiciones?.probados_ahora || '')}"><div class="k">probados ahora</div><div class="v">${fmtInt(r.resumen.probados_ahora)}</div><div class="sub">CLI con probe real en esta sesión</div><div class="foot">${badge('exit + comando', 'green')}</div></div>
      <div class="card" title="${esc(r.definiciones?.no_instrumentado || '')}"><div class="k">sin instrumentar</div><div class="v">${fmtInt(r.resumen.no_instrumentados)}</div><div class="sub">skills/MCP: instalado ≠ usado</div><div class="foot">${badge('ámbar, no verde', 'amber')}</div></div>
      <div class="card" title="${esc(r.definiciones?.telemetria_gobernada || '')}"><div class="k">uso sin evidencia</div><div class="v">${fmtInt(r.resumen.sin_evidencia_uso)}</div><div class="sub">${fmtInt(r.resumen.sin_contrato)} sin contrato/negativa</div><div class="foot">${badge(r.resumen.sin_evidencia_uso ? 'ROJO' : '0', r.resumen.sin_evidencia_uso ? 'red' : '')}</div></div>`;
    if (defsEl) defsEl.innerHTML = Object.entries(r.definiciones || {}).map(([k, v]) => `<p class="tiny dim" title="${esc(v)}"><code>${esc(k)}</code> · ${esc(String(v).slice(0, 150))}</p>`).join('');
    if (invEl) {
      const byActor = (r.invocaciones || []).reduce((m, x) => { const a = String(x.actor || 'sin actor'); m[a] = (m[a] || 0) + 1; return m; }, {});
      invEl.innerHTML = Object.entries(byActor).length
        ? Object.entries(byActor).map(([a, n]) => `<p class="tiny dim"><strong>${esc(a)}</strong>: ${n} invocación(es) parseadas · ${esc(String((r.invocaciones || []).find((x) => x.actor === a)?.sha256 || '').slice(0, 12))}… · ${esc((r.invocaciones || []).find((x) => x.actor === a)?.at || '')}</p>`).join('')
        : '<p class="tiny dim">sin invocaciones estructuradas: ningún “usado” sin evidencia.</p>';
    }
    paint();
  }).catch((e) => { summary.innerHTML = `<div class="errbox">Registro no disponible: ${esc(e.code || e.message)}</div>`; });

  let patData = null;
  const cargarPatrones = () => {
    const lentoPat = setTimeout(() => { if (patternCenso && patternCenso.textContent === '—') patternCenso.textContent = 'tardando más de 8 s…'; }, 8000);
    api.get('/api/patterns', { scope: ctx.scope }, { timeoutMs: 60000 }).then((p) => { clearTimeout(lentoPat);
    patData = p;
    if (patternCenso) patternCenso.textContent = `${p.censo?.patrones || 0} en BD · ${p.vault?.total || 0} en vault · ${p.censo?.propuestas || 0} propuestas · ${p.censo?.exitos || 0} éxitos`;
    if (patternSteps) patternSteps.innerHTML = (p.pasos || []).map((s) => `<div class="card flat" title="${esc(s.fuente || '')}"><p class="eyebrow">${esc(s.label)}</p><strong>${fmtInt(s.count)}</strong><p class="tiny dim">fuente: ${esc(s.fuente || '')}</p></div>`).join('') || '<p class="tiny dim">sin etapa de patrones</p>';
    const pats = p.patrones || [];
    const codeDe = (d) => { try { return JSON.parse(d || '{}').code || String(d || '').slice(0, 60); } catch { return String(d || '').slice(0, 60); } };
    const recEl = host.querySelector('#pattern-rec-body') || host.querySelector('#pattern-rec');
    if (recEl) {
      const rec = pats.slice().sort((a, b) => ((b.success_count || 0) - (a.success_count || 0)) || ((b.confianza || 0) - (a.confianza || 0)))[0];
      recEl.innerHTML = rec
        ? `<strong>${esc(rec.patron_id)}</strong> · ${esc(rec.categoria)} · disparador <code>${esc(codeDe(rec.disparador))}</code><br><span class="tiny dim">recomendado por ${fmtInt(rec.success_count || 0)} éxitos registrados y confianza ${esc(rec.confianza ?? '—')}; selecciónalo abajo para analizarlo en tu caso.</span>`
        : '<p class="tiny dim">sin patrones activos para recomendar todavía</p>';
    }
    const rowsEl = host.querySelector('#pattern-rows');
    if (rowsEl) {
      const rank = (c) => (c === 'GOBERNANZA' ? 0 : 1);
      const ord = pats.slice().sort((a, b) => (rank(a.categoria) - rank(b.categoria)) || String(a.categoria || '').localeCompare(String(b.categoria || '')) || String(a.patron_id || '').localeCompare(String(b.patron_id || '')));
      let html = ''; let cat = null;
      for (const x of ord) {
        const c = x.categoria || 'sin categoría';
        if (c !== cat) { cat = c; html += `<tr><td colspan="8"><strong>${esc(c)}</strong> <span class="mono-s dim">${fmtInt((p.censo?.por_categoria || {})[c] || 0)} en BD</span></td></tr>`; }
        html += `<tr>
      <td><input type="checkbox" data-pat="${esc(x.patron_id)}" aria-label="seleccionar ${esc(x.patron_id)}"></td>
      <td class="mono">${esc(x.patron_id)}</td><td>${esc(x.tipo || '—')}</td><td><span class="badge ${x.estado === 'active' ? 'cyan' : ''}">${esc(x.estado || '—')}</span></td>
      <td class="mono-s">${esc(codeDe(x.disparador))}</td><td class="mono">${esc(x.confianza ?? '—')}</td>
      <td class="mono">${fmtInt(x.success_count || 0)}</td><td class="mono">${fmtInt(x.usos || 0)}</td></tr>`;
      }
      rowsEl.innerHTML = html || '<tr><td colspan="8" class="dim">sin patrones en este alcance</td></tr>';
    }
    const vaultRowsEl = host.querySelector('#pattern-vault-rows');
    if (vaultRowsEl) {
      const vord = (p.vault?.patrones || []).slice().sort((a, b) => String(a.categoria || '').localeCompare(String(b.categoria || '')) || String(a.id || '').localeCompare(String(b.id || '')));
      let vhtml = ''; let vcat = null;
      for (const x of vord) {
        const c = x.categoria || 'sin categoría';
        if (c !== vcat) { vcat = c; vhtml += `<tr><td colspan="4"><strong>${esc(c)}</strong> <span class="mono-s dim">${fmtInt((p.vault?.por_categoria || {})[c] || 0)} en vault</span></td></tr>`; }
        vhtml += `<tr><td class="mono">${esc(x.id)}</td><td>${esc(c)}</td><td>${esc(x.tipo || '—')}</td><td class="mono-s">${esc(x.evento || '—')}</td></tr>`;
      }
      vaultRowsEl.innerHTML = vhtml || '<tr><td colspan="4" class="dim">sin vault legible en este alcance</td></tr>';
    }
    }).catch(() => {
      clearTimeout(lentoPat);
      if (patternSteps) patternSteps.innerHTML = '<div class="errbox">etapa de patrones no disponible o tardó demasiado <button type="button" class="chip-btn" id="pattern-retry">reintentar</button></div>';
      host.querySelector('#pattern-retry')?.addEventListener('click', cargarPatrones);
    });
  };
  cargarPatrones();

  host.querySelector('#pattern-analyze')?.addEventListener('click', async () => {
    const st = host.querySelector('#pattern-analyze-state');
    const sel = [...host.querySelectorAll('#pattern-rows input[data-pat]:checked')].map((b) => b.dataset.pat);
    const sinExito = (patData?.patrones || []).filter((x) => !(x.success_count > 0)).map((x) => x.patron_id);
    if (st) st.textContent = 'guardando propuesta…';
    try {
      const r = await api.post('/api/intake/chat', {
        texto: `Análisis de patrones solicitado: seleccionados=[${sel.join(', ') || 'ninguno'}]; recomendados a analizar además (sin éxitos registrados): [${sinExito.join(', ') || 'ninguno'}]; censo: ${patData?.censo?.patrones || 0} patrones · ${patData?.censo?.propuestas || 0} propuestas. Fuente: Registro/patrones.`,
        fuente: 'registry/patrones-analisis',
      });
      if (st) st.textContent = `propuesta guardada · sha ${String(r.sha256 || '').slice(0, 12)}… · ${r.archivo || 'outbox'}`;
      toast('Propuesta de análisis creada; nada se aplicó');
      loadProposals(host);
    } catch (e) { if (st) st.textContent = e.code || e.message; }
  });

  filter.addEventListener('change', paint);
  search.addEventListener('input', paint);

  const form = host.querySelector('#reg-form');
  const res = host.querySelector('#p-result');
  const get = () => ({
    id: host.querySelector('#p-id').value,
    clase: host.querySelector('#p-clase').value,
    nombre: host.querySelector('#p-fuente').value,
    fuente: host.querySelector('#p-fuente').value,
    contrato: host.querySelector('#p-contrato').value,
    negativa: host.querySelector('#p-negativa').value,
    autoriza: host.querySelector('#p-adr').value,
  });
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    res.innerHTML = '<div class="skeleton">enviando propuesta…</div>';
    try {
      const r = await api.registryProposal(get(), ctx.scope);
      res.innerHTML = `<div class="receipt"><div class="h">propuesta creada</div><div class="p">${esc(r.archivo)}</div><div class="p">sha256: ${esc(r.sha256)}</div><div class="p">gate: ${esc(r.gate)}</div></div>`;
      toast('Propuesta creada; no se instaló nada');
      loadProposals(host);
    } catch (err) {
      const errs = err.body?.errors || [];
      res.innerHTML = `<div class="errbox"><strong>${esc(err.body?.codigo || err.code || 'RECHAZADA')}</strong><ul class="err-list">${errs.map((x) => `<li><code>${esc(x.code)}</code> ${esc(x.detail)}</li>`).join('') || `<li>${esc(err.message)}</li>`}</ul></div>`;
    }
  });
  host.querySelector('#p-negative').addEventListener('click', async () => {
    const b = get(); b.contrato = ''; b.negativa = '';
    res.innerHTML = '<div class="skeleton">probando la negativa de supply-chain…</div>';
    try {
      await api.registryProposal(b, ctx.scope);
      res.innerHTML = '<div class="errbox">La negativa NO disparó: eso sería un fallo.</div>';
    } catch (err) {
      const errs = err.body?.errors || [];
      res.innerHTML = `<div class="errbox"><strong>negativa firing: ${esc(err.body?.codigo || err.code)}</strong><ul class="err-list">${errs.map((x) => `<li><code>${esc(x.code)}</code> ${esc(x.detail)}</li>`).join('')}</ul></div>`;
      toast('Negativa de supply-chain disparó', false);
    }
  });
  loadProposals(host);
}

async function loadProposals(host) {
  const el = host.querySelector('#p-list');
  if (!el) return;
  try {
    const r = await api.proposals();
    el.innerHTML = r.items.slice(0, 6).map((p) => `<div style="padding:5px 0;border-bottom:1px solid var(--line-2)"><span class="mono" style="font-size:9.5px">${esc(p.sha256.slice(0, 12))}…</span><br><span class="dim">${esc(p.archivo)}</span></div>`).join('') || 'sin propuestas todavía';
  } catch { el.textContent = 'no disponible'; }
}
