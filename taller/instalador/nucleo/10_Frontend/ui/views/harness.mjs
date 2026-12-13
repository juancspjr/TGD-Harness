// TGD · views/harness.mjs — IDE/harness detectado y adaptadores CLI sin MCP.
import { api } from '../api.mjs';
import { esc, fmtInt, badge, toast } from '../ui.mjs';

export function render() {
  return `
  <div class="page">
    <div class="page-head">
      <div>
        <p class="eyebrow">harness · detección</p>
        <h1 class="h-serif h-xl">¿Quién está mirando?</h1>
        <p class="lead">Detección por evidencia: entorno del proceso, cadena de procesos, configuraciones y marcadores del workspace. Instalado y usado se muestran por separado; si no hay telemetría, se dice.</p>
      </div>
      <span class="spacer"></span>
      <button type="button" class="btn ghost" id="harness-refresh">detectar de nuevo</button>
    </div>
    <div id="harness-body"><div class="skeleton">detectando harness…</div></div>
  </div>`;
}

function dial(conf) {
  const pct = Math.round((conf || 0) * 100);
  const r = 84; const c = 2 * Math.PI * r;
  return `<svg class="harness-dial" viewBox="0 0 210 210" role="img" aria-label="Confianza ${pct}%">
    <circle cx="105" cy="105" r="${r}" fill="none" stroke="rgba(120,130,145,.2)" stroke-width="10"/>
    <circle cx="105" cy="105" r="${r}" fill="none" stroke="#e6b45a" stroke-width="10" stroke-linecap="round"
      stroke-dasharray="${c}" stroke-dashoffset="${c * (1 - (conf || 0))}" transform="rotate(-90 105 105)"/>
    <text x="105" y="100" text-anchor="middle" font-size="30" fill="#f0e9da">${pct}%</text>
    <text x="105" y="122" text-anchor="middle" font-size="9" fill="#8b93a0" letter-spacing="1.4">CONFIANZA</text>
  </svg>`;
}

function body(h) {
  const d = h.detected;
  const matrix = h.harnesses.map((x) => `<tr><td><strong>${esc(x.name)}</strong><div class="mono-s dim">${esc(x.kind)}</div></td>
    <td><span class="signal ${x.installed ? 'on' : 'off'}"></span>${x.installed ? 'sí' : 'no'}</td>
    <td><span class="signal ${x.used ? 'on' : 'warn'}"></span>${x.used ? 'sí' : 'no instrumentado'}</td>
    <td class="mono">${esc(x.score)}</td><td class="mono">${esc((x.confidence * 100).toFixed(0))}%</td>
    <td class="small dim">${esc(x.evidence.slice(0, 3).join(' · ') || 'sin señal')}</td></tr>`).join('');
  const chain = (h.process_chain || []).map((p) => `<li><span class="k">${esc(p.name)}#${esc(p.pid)}</span><span class="mono-s dim">ppid ${esc(p.ppid)}</span><div class="small dim wrap" style="grid-column:1/-1">${esc(p.cmd || '')}</div></li>`).join('');
  const mcp = (h.mcp || []).map((m) => `<tr><td class="mono">${esc(m.name)}</td><td>${esc(m.type)}</td><td class="mono-s dim trunc">${esc(m.command || '')}</td><td><span class="badge red">sin contrato</span></td><td class="small dim">no instrumentado</td></tr>`).join('');
  const skills = (h.skills || []).map((s) => `<tr><td><strong>${esc(s.title)}</strong><div class="mono-s dim">${esc(s.id)}</div></td><td class="mono-s dim trunc">${esc(s.path)}</td><td class="mono">${esc(s.sha256.slice(0, 10))}…</td></tr>`).join('');
  const adapters = (h.adapters || []).map((a) => `<div class="adapter">
    <div class="row" style="justify-content:space-between"><strong>${esc(a.label)}</strong><span class="badge ${a.installed ? 'green' : 'red'}">${a.installed ? 'probe ok' : 'ausente'}</span></div>
    <div class="v">${esc(a.version || a.command)}</div>
    <div class="mono-s dim" style="margin-top:6px">${esc(a.command)} · ${esc(a.parse)}</div>
    <div class="neg">negativa: ${esc(a.negative)}</div>
    <div class="tiny dim" style="margin-top:4px">${esc(a.contract)}</div>
    <div class="tiny dim" style="margin-top:4px">autoriza: ${esc(a.authorize)} · MCP requerido: ${a.mcp_required ? 'sí' : 'no'}</div>
  </div>`).join('');
  const alerts = h.stabilizers?.alerts || [];
  const st = h.stabilizers || {};
  const ctxPct = st.budget?.tokens ? Math.min(100, Math.round((st.context?.tokens || 0) / st.budget.tokens * 100)) : null;
  const alertHtml = alerts.length
    ? `<ul class="alert-list">${alerts.map((a) => `<li class="${esc(a.severity)}"><code>${esc(a.code)}</code><span>${esc(a.detail)}</span></li>`).join('')}</ul>`
    : `<p class="small muted">Sin alertas: AGENTS.md, handoff y presupuesto presentes.</p>`;
  const stabilizers = `
    <div class="card stabilizers" data-testid="stabilizers">
      <div class="row" style="justify-content:space-between"><div><p class="eyebrow">estabilizadores de sesión</p><h3 style="margin-top:4px">Antes de trabajar</h3></div>${alerts.length ? `<span class="badge red">${alerts.length} alerta(s)</span>` : `<span class="badge green">sin alertas</span>`}</div>
      <div class="stabilizer-grid">
        <div class="stabilizer"><p class="k">AGENTS.md</p><p class="v mono">${st.agents?.present ? esc(st.agents.path.split('/').slice(-2).join('/')) : 'AUSENTE'}</p><p class="tiny dim">${st.agents?.present ? `sha ${esc(String(st.agents.sha256).slice(0, 12))}… · ${fmtInt(st.agents.bytes)} B` : 'sin ley de proyecto'}</p></div>
        <div class="stabilizer"><p class="k">handoff vigente</p><p class="v mono">${st.handoff?.vigente ? esc(st.handoff.path.split('/').pop()) : 'AUSENTE'}</p><p class="tiny dim">${st.handoff?.vigente ? `sha ${esc(String(st.handoff.sha256).slice(0, 12))}…` : esc(st.handoff?.note || 'sin punto de retorno de la fase')}</p></div>
        <div class="stabilizer"><p class="k">presupuesto contexto</p><p class="v mono">${st.budget?.tokens ? `${fmtInt(st.context?.tokens || 0)} / ${fmtInt(st.budget.tokens)}` : 'NO DECLARADO'}</p><div class="budget-bar"><i style="width:${ctxPct ?? 0}%"></i></div><p class="tiny dim">${ctxPct !== null ? `${ctxPct}% estimado (${fmtInt(st.context?.bytes || 0)} B)` : 'sin límite declarado'}</p></div>
      </div>
      ${alertHtml}
    </div>`;

  const unknown = !d || (d.confidence || 0) < 0.6 || !(h.per_harness || []).some((x) => x.name === d?.name && (x.configs || []).some((c) => c.exists));
  const harnessName = d?.name || 'desconocido';
  const prepSlug = String(harnessName).toLowerCase().replace(/[^a-z0-9._-]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40) || 'desconocido';
  const prepCard = unknown ? `
    <div class="card" style="margin-top:14px;border-left:3px solid var(--amber)" data-testid="harness-prep" title="Qué es: fase de preparación antes de adaptar un harness. Por qué: sin configuración real no se puede afirmar que funciona. Qué hago: generar la propuesta y llevarla por la puerta.">
      <div class="row" style="justify-content:space-between"><p class="eyebrow">preparación de harness desconocido</p><span class="badge amber">preparación · simulado pendiente · NO adaptado</span></div>
      <h3 style="margin-top:6px">${esc(harnessName)} → necesidad N-ADAPT-${esc(prepSlug.toUpperCase())}</h3>
      <p class="small muted" style="margin-top:6px">No hay configuración real ni señal suficiente. No se adapta nada, no se escribe config y no se instala nada desde la UI. El handoff vigente es <span class="mono-s">${esc(String(st.handoff?.path || 'estado/HANDOFF_234.json').split('/').pop())}</span>.</p>
      <div class="row" style="margin-top:10px"><button type="button" class="chip-btn" id="harness-prepare" data-harness="${esc(harnessName)}">generar plan de adaptación</button><span class="mono-s dim" id="harness-prepare-state">sin plan todavía</span></div>
      <p class="tiny dim" style="margin-top:6px">La adaptación real entra por <code>preflight → amend</code> con contrato y negativa. Mientras tanto, la etiqueta es de preparación, no de éxito.</p>
    </div>` : '';
  return `
    ${stabilizers}
    ${prepCard}
    <div class="card" style="margin-top:14px">
      <div class="harness-hero">
        ${dial(d?.confidence || 0)}
        <div>
          <p class="eyebrow">harness activo</p>
          <div class="harness-name">${esc(d?.name || 'no concluyente')}</div>
          <p class="small muted" style="margin-top:8px">${d ? `Score ${d.score} · ${d.used ? 'en uso ahora' : 'instalado, sin señal de uso'} · ${esc(d.kind)}` : 'Ninguna señal supera el umbral; no se inventa un harness.'}</p>
          <ul class="signal-list">${(d?.evidence || []).map((e) => `<li><span class="k">evidencia</span><span class="mono wrap">${esc(e)}</span></li>`).join('') || '<li class="dim">sin evidencia</li>'}</ul>
        </div>
      </div>
    </div>

    <div class="grid grid-2" style="margin-top:14px">
      <div class="card flat"><h3>Matriz instalado-vs-usado</h3>
        <div class="table-wrap" style="margin-top:10px"><table class="matrix"><thead><tr><th>harness</th><th>instalado</th><th>usado</th><th>config</th><th>skills</th><th>mcp</th><th>cli</th></tr></thead><tbody>${(h.per_harness || []).map((x) => `<tr><td><strong>${esc(x.name)}</strong><div class="mono-s dim">${esc(x.kind)}</div></td>
          <td><span class="signal ${x.installed ? 'on' : 'off'}"></span>${x.installed ? 'sí' : 'no'}</td>
          <td><span class="signal ${x.used ? 'on' : 'warn'}"></span>${x.used ? 'sí' : 'no'}</td>
          <td class="mono">${(x.configs || []).filter((c) => c.exists).length}/${(x.configs || []).length}</td>
          <td class="mono">${(x.skills || []).length}</td><td class="mono">${(x.mcp || []).length}</td><td class="mono">${(x.cli || []).filter((a) => a.installed).length}</td></tr>`).join('')}</tbody></table></div>
        <p class="tiny dim" style="margin-top:8px">“Usado” = variable de entorno, proceso vivo o ancestro. “Instalado” = config/marcador. No se deduce uso de la mera instalación.</p>
      </div>
      <div class="card flat"><h3>Cadena de procesos</h3>
        <ul class="signal-list" style="margin-top:10px">${chain || '<li class="dim">no disponible</li>'}</ul>
        <p class="tiny dim" style="margin-top:8px">La cadena se lee con <code>Get-CimInstance</code>; si falla, la detección cae a entorno y configs (declarado, no inventado).</p>
      </div>
    </div>

    <section class="section"><div class="section-head"><h2>Adaptadores CLI · sin MCP</h2><span class="line"></span><span class="mono-s dim">probe real en esta sesión</span></div>
      <div class="adapters">${adapters || '<div class="empty">sin adaptadores</div>'}</div>
      <p class="small muted" style="margin-top:10px">El protocolo <strong>cli-anything</strong> envuelve un binario con <code>command</code>, <code>parse</code>, <code>contract</code> y <code>negative</code>; no exige un servidor MCP. El probe solo ejecuta <code>--version</code>; no instala ni descarga.</p>
    </section>

    <div class="card flat" style="margin-top:14px"><h3>Herramientas por harness</h3>
      <p class="tiny dim" style="margin-top:4px">Lo que aplica en cada harness, sin inventar: skills/MCP se asignan por la ruta de su config; CLI es el adaptador global.</p>
      <div class="harness-tools">${(h.per_harness || []).map((x) => `<details class="harness-tool" ${x.installed ? 'open' : ''}><summary><strong>${esc(x.name)}</strong><span class="mono-s dim">${x.installed ? 'instalado' : 'no instalado'} · ${x.used ? 'en uso' : 'sin uso'} · configs ${(x.configs || []).filter((c) => c.exists).length}/${(x.configs || []).length}</span></summary>
        <div class="kv"><dt>skills</dt><dd>${x.skills?.length ? x.skills.map((s) => `<span class="badge">${esc(s)}</span>`).join(' ') : '—'}</dd>
        <dt>mcp</dt><dd>${x.mcp?.length ? x.mcp.map((s) => `<span class="badge">${esc(s)}</span>`).join(' ') : '—'}</dd>
        ${x.plugins?.length ? `<dt>plugins</dt><dd>${x.plugins.map((p) => `<span class='badge green'>${esc(p)}</span>`).join(' ')}</dd>` : ''}
        <dt>cli</dt><dd>${x.cli?.filter((a) => a.installed).map((a) => `<span class="badge ${a.used ? 'green' : ''}">${esc(a.id)}</span>`).join(' ') || '—'}</dd>
        <dt>configs</dt><dd>${(x.configs || []).map((c) => `<span class="badge ${c.exists ? 'green' : 'red'}">${esc(c.path.split('/').pop())} ${c.exists ? 'ok' : 'ausente'}</span>`).join(' ') || '—'}</dd></div>
        ${x.alerts?.length ? `<ul class="err-list">${x.alerts.map((a) => `<li><code>${esc(a.code)}</code> ${esc(a.detail)}</li>`).join('')}</ul>` : '<p class="tiny dim" style="margin-top:6px">sin alertas de config</p>'}
      </details>`).join('')}</div>
    </div>

    <div class="grid grid-2" style="margin-top:20px">
      <div class="card flat"><h3>MCP declarados</h3><div class="table-wrap" style="margin-top:10px"><table><thead><tr><th>nombre</th><th>tipo</th><th>comando/url</th><th>contrato</th><th>uso</th></tr></thead><tbody>${mcp || '<tr><td colspan="5" class="dim">sin MCP en configs leídas</td></tr>'}</tbody></table></div></div>
      <div class="card flat"><h3>Skills instaladas</h3><div class="table-wrap" style="margin-top:10px"><table><thead><tr><th>skill</th><th>ruta</th><th>sha</th></tr></thead><tbody>${skills || '<tr><td colspan="3" class="dim">sin skills en las raíces conocidas</td></tr>'}</tbody></table></div></div>
    </div>

    <section class="section"><div class="section-head"><h2>Señales de entorno (redactadas)</h2><span class="line"></span></div>
      <div class="table-wrap"><table><thead><tr><th>variable</th><th>valor</th></tr></thead><tbody>${Object.entries(h.env || {}).map(([k, v]) => `<tr><td class="mono">${esc(k)}</td><td class="mono-s dim wrap">${esc(v)}</td></tr>`).join('') || '<tr><td colspan="2" class="dim">sin señales</td></tr>'}</tbody></table></div>
    </section>

    <section class="section"><div class="section-head"><h2>Modelo de decisión (JEV)</h2><span class="line"></span><span class="mono-s dim" id="jev-config-state">consultando configuración gobernada…</span></div>
      <div class="card flat">
        <p class="small muted">Proveedor y modelo vigentes (ssot_meta, por la puerta) y si hay llave presente en el entorno del proceso. <strong>La llave nunca se escribe aquí</strong>: solo se elige su variable de entorno.</p>
        <div class="kv" id="jev-current"><dt>estado</dt><dd>consultando /api/status…</dd></div>
        <div class="row wrap" style="margin-top:10px">
          <label>variable de la llave <select id="jev-envvar" class="select"><option>TGD_JEV_API_KEY</option><option>OPENROUTER_API_KEY</option></select></label>
          <label>o escribe otra <input id="jev-envvar-custom" class="mono-s" placeholder="NOMBRE_DE_VARIABLE" size="18"></label>
          <label>proveedor <select id="jev-provider" class="select"><option>openrouter</option><option>typesafe</option></select></label>
          <label>modelo de decisión <input id="jev-modelo" class="mono-s" list="jev-modelos" size="28" placeholder="typesafe/jev-1.14"></label>
          <datalist id="jev-modelos"><option value="typesafe/jev-1.14"></option><option value="z-ai-chat"></option></datalist>
        </div>
        <div class="row" style="margin-top:10px"><button type="button" class="chip-btn" id="jev-config-save">guardar como propuesta de configuración</button><span class="mono-s dim" id="jev-config-result"></span></div>
        <p class="tiny dim" style="margin-top:6px">Guardar crea una propuesta con sha en el outbox (no aplica el cambio). Aplicar la configuración exige la puerta (meta_set en un changeset, #2166); la llave viaja solo por entorno.</p>
      </div>
    </section>`;
}

export function mount(host) {
  const el = host.querySelector('#harness-body');
  const load = async (force = false) => {
    el.innerHTML = '<div class="skeleton">detectando harness…</div>';
    try {
      const h = await api.harness(force);
      el.innerHTML = body(h);
      // Configuracion JEV visible sin secretos (gateway /api/status).
      api.get('/api/status', { scope: 'padre' }).then((st) => {
        const cur = el.querySelector('#jev-current');
        const state = el.querySelector('#jev-config-state');
        const modeloIn = el.querySelector('#jev-modelo');
        const provIn = el.querySelector('#jev-provider');
        if (st.jev) {
          if (cur) cur.innerHTML = `<dt>proveedor</dt><dd>${esc(st.jev.proveedor)}</dd><dt>modelo</dt><dd class="mono">${esc(st.jev.modelo)}</dd><dt>endpoint</dt><dd class="mono">${esc(st.jev.endpoint)}</dd><dt>llave</dt><dd>${st.jev.configurado ? 'configurada (solo en entorno, nunca servida)' : 'SIN configurar: falta la variable en el entorno del proceso'}</dd>`;
          if (state) state.textContent = st.jev.configurado ? 'JEV configurado' : 'JEV sin configurar';
          if (modeloIn && !modeloIn.value) modeloIn.value = String(st.jev.modelo).replace(/ \(default.*$/, '');
          if (provIn && [...provIn.options].some((o) => o.value === st.jev.proveedor)) provIn.value = st.jev.proveedor;
          // Permanencia visible: el selector de variable se inicializa desde
          // la fuente real del proceso (status), no desde el primer option.
          const envIn = el.querySelector('#jev-envvar');
          if (envIn && st.jev.fuente_llave && [...envIn.options].some((o) => o.value === st.jev.fuente_llave)) envIn.value = st.jev.fuente_llave;
        }
      }).catch(() => {
        const state = el.querySelector('#jev-config-state');
        if (state) state.textContent = 'JEV sin dato (status no disponible)';
      });
    } catch (e) {
      el.innerHTML = `<div class="errbox">Detección no disponible: <code>${esc(e.code || '')}</code> ${esc(e.message)}</div>`;
    }
  };
  host.querySelector('#harness-refresh').addEventListener('click', () => { load(true); toast('Re-detectando…'); });
  el.addEventListener('click', async (ev) => {
    const jb = ev.target.closest('#jev-config-save');
    if (jb) {
      const envvar = (el.querySelector('#jev-envvar-custom')?.value || '').trim() || el.querySelector('#jev-envvar')?.value || '';
      const prov = el.querySelector('#jev-provider')?.value || '';
      const modelo = (el.querySelector('#jev-modelo')?.value || '').trim();
      const out = el.querySelector('#jev-config-result');
      if (!envvar || !modelo) { if (out) out.textContent = 'falta variable de entorno o modelo'; return; }
      if (out) out.textContent = 'guardando propuesta…';
      try {
        const r = await api.post('/api/intake/chat', {
          texto: `Configuración JEV propuesta: proveedor=${prov} modelo=${modelo} variable_de_llave=${envvar} (el valor de la llave solo viaja por entorno, nunca en esta propuesta)`,
          fuente: 'harness/jev-config',
        });
        if (out) out.textContent = `propuesta guardada · sha ${String(r.sha256 || '').slice(0, 12)}… · ${r.archivo || 'outbox'}`;
        toast('Propuesta de configuración JEV creada; nada se aplicó');
      } catch (e) { if (out) out.textContent = e.code || e.message; }
      return;
    }
    const b = ev.target.closest('#harness-prepare');
    if (!b) return;
    const st = el.querySelector('#harness-prepare-state');
    st.textContent = 'generando plan…';
    try {
      const r = await api.post('/api/harness/prepare', { harness: b.dataset.harness });
      st.textContent = `${r.etiqueta} · ${r.need} · sha ${r.sha256.slice(0, 12)}… · ${r.plan}`;
      toast('Plan de preparación creado; nada se adaptó');
    } catch (e) { st.textContent = e.code || e.message; }
  });
  load(false);
}
