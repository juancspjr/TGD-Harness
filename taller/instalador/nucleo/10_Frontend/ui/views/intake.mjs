// TGD · views/intake.mjs — documentación → reglas citadas + gaps M0–M4.
import { api } from '../api.mjs';
import { esc, toast, copyText, empty, fmtInt } from '../ui.mjs';

let lastAnalysis = null;

export function render() {
  return `
  <div class="page">
    <div class="page-head">
      <div>
        <p class="eyebrow">intake · propuesta</p>
        <h1 class="h-serif h-xl">Documento → reglas</h1>
        <p class="lead">Extracción determinista y citada: cada regla conserva línea y sección. La suficiencia se mide contra M0–M4. Nada se escribe en el SSoT: se produce una propuesta que entra por <code>preflight → amend</code>.</p>
      </div>
      <span class="spacer"></span>
      <div class="row wrap"><span class="badge cyan">determinista</span><span class="badge">sin LLM</span><span class="badge amber">no escribe</span></div>
    </div>

    <div class="howto" role="note" aria-label="Cómo se usa el intake">
      <span class="howto-step"><b>1</b> sube el archivo o pega el documento</span>
      <span class="howto-arrow" aria-hidden="true">→</span>
      <span class="howto-step"><b>2</b> pulsa <strong>analizar</strong> y revisa reglas, gaps y suficiencia</span>
      <span class="howto-arrow" aria-hidden="true">→</span>
      <span class="howto-step"><b>3</b> crea la propuesta: queda fuera del SSoT y entra por <code>preflight → amend</code></span>
    </div>

    <div class="intake-grid">
      <form class="intake-form" id="intake-form">
        <div class="card">
          <div class="stack">
            <div class="row" style="justify-content:space-between"><h3>Documento inicial</h3><span class="row" style="gap:8px"><button type="button" class="link-btn" id="load-fixture">README PROMO-HUB</button><button type="button" class="link-btn" id="load-descriptor">descriptor 28 reglas</button></span></div>
            <div class="field"><label for="in-title">Proyecto / dominio</label><input id="in-title" name="title" autocomplete="off" placeholder="p. ej. PROMO-HUB" required></div>
            <div class="upload-zone" id="dropzone">
              <input type="file" id="file-input" accept=".md,.txt,.json,.jsonl,.csv,.pdf,.png,.jpg,.jpeg,.webp,.svg" hidden>
              <div class="row" style="justify-content:space-between"><strong>Archivo real</strong><button type="button" class="btn ghost" id="upload-btn">subir archivo</button></div>
              <p class="tiny dim">md/json/csv/pdf/png · escribe SOLO en <code>estado/INTAKE_234/uploads</code> · devuelve sha + recibo</p>
              <div id="upload-receipt"></div>
            </div>
            <div class="field"><label for="in-text">Documentación</label><textarea id="in-text" name="text" placeholder="Pega el README, el brief o las reglas del dominio. Cada regla debe poder citarse." required></textarea><span class="hint">mínimo 300 caracteres para M0 · se cita por línea</span></div>
            <div class="field"><label for="in-stack">Stack elegido (libre)</label><input id="in-stack" name="stack" autocomplete="off" placeholder="p. ej. Node 24 + SQLite · React + Vite"></div>
            <div class="field"><label for="in-links">Enlaces de referencia</label><input id="in-links" name="links" autocomplete="off" placeholder="https://… (uno por línea o coma)"></div>
            <div class="row"><button type="submit" class="btn primary" id="btn-analyze">analizar</button><span class="hint" id="intake-state">listo</span></div>
          </div>
        </div>
        <div class="card flat" style="margin-top:12px">
          <p class="eyebrow">regla de la casa</p>
          <p class="small muted" style="margin-top:6px">El intake <strong>no decide</strong>: propone. Una regla sin cita no se acepta; un gap sin tarea no se cierra. La propuesta se guarda fuera del gobierno y se aplica por la puerta con <code>--expect-hash</code>.</p>
        </div>
      </form>

      <div class="intake-result" id="intake-result">
        <div class="empty">Carga un documento o usa el fixture real de PROMO-HUB para ver reglas, gaps y suficiencia.</div>
      </div>
    </div>

    <aside class="intake-explorer" id="file-explorer" data-testid="file-explorer">
      <div class="explorer-head">
        <div class="row" style="justify-content:space-between">
          <p class="side-title" style="margin:0">archivos del proyecto</p>
          <button type="button" class="chip-btn" id="file-refresh">refrescar</button>
        </div>
        <p class="tiny dim" style="margin:4px 0 8px">Explorador read-only. Estado: <span class="badge cyan">gobernado</span> <span class="badge amber">propuesta</span> <span class="badge">evidencia</span> <span class="badge red">ruido</span>.</p>
        <div class="search" style="min-width:0"><span class="dim" aria-hidden="true">⌕</span><input id="file-search" type="search" placeholder="filtrar archivo o carpeta…" aria-label="Filtrar archivos"></div>
      </div>
      <div class="explorer-body">
        <div class="explorer-tree">
          <p class="side-title" style="margin:0 0 6px">árbol</p>
          <div id="file-tree" class="file-tree"></div>
        </div>
        <div class="explorer-preview">
          <p class="side-title" style="margin:0 0 6px">ficha del archivo</p>
          <div id="file-preview" class="file-preview"><span class="dim">Selecciona un archivo del árbol para ver su ficha.</span></div>
        </div>
      </div>
    </aside>
  </div>`;
}

function dial(pct) {
  const r = 44; const c = 2 * Math.PI * r;
  const v = Math.max(0, Math.min(100, pct));
  return `<svg class="dial" viewBox="0 0 108 108" role="img" aria-label="Suficiencia ${v}%">
    <circle cx="54" cy="54" r="${r}" fill="none" stroke="rgba(120,130,145,.22)" stroke-width="8"/>
    <circle cx="54" cy="54" r="${r}" fill="none" stroke="#e6b45a" stroke-width="8" stroke-linecap="round"
      stroke-dasharray="${c}" stroke-dashoffset="${c * (1 - v / 100)}" transform="rotate(-90 54 54)"/>
    <text x="54" y="59" text-anchor="middle">${v.toFixed(0)}%</text>
  </svg>`;
}

function resultHTML(a) {
  const ruleRows = a.rules.slice(0, 120).map((r) => `<li>
    <span class="rid">${esc(r.id)}</span>
    <span class="kind">${esc(r.kind)}</span>
    <span class="txt">${esc(r.text)}</span>
    <span class="cite">${esc(r.cita)} · confianza ${esc(r.confidence)}</span>
  </li>`).join('');
  const gaps = a.gaps.map((g) => `<div class="gap">
    <span class="gid">${esc(g.id)}</span>
    <span class="bar" aria-hidden="true"><i style="width:${Math.round(g.coverage * 100)}%"></i></span>
    <span class="pct">${Math.round(g.coverage * 100)}%</span>
    <span class="falta">${esc(g.label)}${g.falta.length ? ` · falta: ${esc(g.falta.join('; '))}` : ' · cubierto'}</span>
  </div>`).join('');
  return `
    <div class="card">
      <div class="suff">
        ${dial(a.suficiencia)}
        <div>
          <p class="eyebrow">suficiencia M0–M4</p>
          <h2 class="h-serif h-l" style="margin-top:4px">${esc(a.suficiencia)}%</h2>
          <p class="small muted" style="margin-top:6px">${a.stats.reglas} reglas · ${a.stats.entidades} entidades · ${a.stats.prohibiciones} negativas · ${a.stats.criterios} criterios · ${a.stats.medibles} medibles</p>
          <p class="tiny dim" style="margin-top:4px">documento sha256 <span class="mono">${esc(a.proposal.documento_sha256.slice(0, 16))}…</span> · ${esc(a.stats.caracteres)} caracteres</p>
        </div>
      </div>
      <div class="hr"></div>
      <div class="gaps">${gaps}</div>
      <div class="row" style="margin-top:14px">
        <button type="button" class="btn primary" id="btn-proposal">crear propuesta gobernada</button>
        <button type="button" class="btn ghost" id="btn-copy-spec">copiar spec</button>
        <span class="hint" id="proposal-state"></span>
      </div>
      <div id="receipt"></div>
    </div>

    <div class="grid grid-2" style="margin-top:14px">
      <div class="card flat"><div class="row" style="justify-content:space-between"><h3>Reglas citadas</h3><span class="mono-s dim">${a.rules.length}</span></div>
        <ul class="rule-list" style="margin-top:10px">${ruleRows || '<li class="dim">sin reglas detectadas</li>'}</ul>
      </div>
      <div class="card flat"><h3>Entidades y señales</h3>
        <p class="small muted" style="margin-top:6px">${a.entities.length ? a.entities.slice(0, 40).map((e) => `<span class="badge" title="${esc(e.evidence)}">${esc(e.name)} · L${esc(e.line)}</span>`).join(' ') : 'sin entidades citables'}</p>
        <div class="hr"></div>
        <p class="eyebrow">stack</p>
        <p class="small muted" style="margin-top:4px">${esc(a.stack.selected || 'libre · no declarado')}</p>
        <p class="tiny dim" style="margin-top:4px">detectado: ${Object.keys(a.stack.detected || {}).join(', ') || '—'} · no se instala nada</p>
        <div class="hr"></div>
        <p class="eyebrow">enlaces</p>
        <p class="small muted" style="margin-top:4px">${a.links.length ? a.links.map((l) => `<span class="badge ${l.ok ? 'green' : 'red'}">${esc(l.host || 'inválido')}</span>`).join(' ') : 'sin enlaces'}</p>
      </div>
    </div>`;
}

export function mount(host, ctx) {
  const form = host.querySelector('#intake-form');
  const result = host.querySelector('#intake-result');
  const stateEl = host.querySelector('#intake-state');
  const getForm = () => ({
    title: host.querySelector('#in-title').value,
    text: host.querySelector('#in-text').value,
    stack: host.querySelector('#in-stack').value,
    links: host.querySelector('#in-links').value,
  });
  const setForm = (v) => {
    host.querySelector('#in-title').value = v.title || '';
    host.querySelector('#in-text').value = v.text || '';
    host.querySelector('#in-stack').value = v.stack || '';
    host.querySelector('#in-links').value = v.links || '';
  };

  host.querySelector('#load-fixture').addEventListener('click', async () => {
    try {
      const f = await api.fixture('promo_hub');
      setForm({ title: 'PROMO-HUB', text: f.text, stack: f.stack, links: '' });
      stateEl.textContent = `fixture real · ${f.bytes} B · sha ${f.sha256.slice(0, 10)}…`;
      toast('Fixture PROMO-HUB cargado');
    } catch (e) { toast(`Fixture: ${e.code || e.message}`, true); }
  });
  host.querySelector('#load-descriptor').addEventListener('click', async () => {
    try {
      const f = await api.fixture('promo_hub_descriptor');
      setForm({ title: 'PROMO-HUB · descriptor', text: f.text, stack: f.stack, links: '' });
      stateEl.textContent = `descriptor real · ${f.bytes} B · sha ${f.sha256.slice(0, 10)}…`;
      toast('Descriptor estructurado cargado');
    } catch (e) { toast(`Descriptor: ${e.code || e.message}`, true); }
  });

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const body = getForm();
    if (!body.text.trim()) { toast('Falta la documentación', true); return; }
    stateEl.textContent = 'analizando…';
    try {
      const a = await api.intakeAnalyze(body);
      lastAnalysis = a;
      result.innerHTML = resultHTML(a);
      stateEl.textContent = 'análisis listo';
      bindResult(host, ctx, a);
    } catch (err) {
      stateEl.textContent = 'error';
      result.innerHTML = `<div class="errbox">No se pudo analizar: <code>${esc(err.code || '')}</code> ${esc(err.message)}</div>`;
    }
  });

  if (lastAnalysis) { result.innerHTML = resultHTML(lastAnalysis); bindResult(host, ctx, lastAnalysis); }

  // H-D5 · upload real: SOLO a estado/INTAKE_234/uploads + recibo.
  const fileInput = host.querySelector('#file-input');
  const uploadReceipt = host.querySelector('#upload-receipt');
  const dropzone = host.querySelector('#dropzone');
  const toB64 = async (file) => {
    const buf = new Uint8Array(await file.arrayBuffer());
    let bin = '';
    for (let i = 0; i < buf.length; i += 0x8000) bin += String.fromCharCode(...buf.subarray(i, i + 0x8000));
    return btoa(bin);
  };
  const uploadOne = async (file) => {
    if (!file) return;
    uploadReceipt.innerHTML = `<div class="skeleton">subiendo ${esc(file.name)}…</div>`;
    try {
      const r = await api.post('/api/intake/upload', {
        name: file.name, mime: file.type, size: file.size, dataBase64: await toB64(file),
      });
      uploadReceipt.innerHTML = `<div class="receipt"><div class="h">upload recibido · propuesta, no instalación</div>
        <div class="p">archivo: ${esc(r.archivo)}</div><div class="p">sha256: ${esc(r.sha256)}</div>
        <div class="p">propuesta: ${esc(r.propuesta)}</div><div class="p">bytes: ${fmtInt(r.bytes)}</div>
        <p class="small muted" style="margin-top:6px">${esc(r.gate)}</p></div>`;
      if (r.texto) {
        setForm({ title: file.name.replace(/\.[^.]+$/, ''), text: r.texto, stack: host.querySelector('#in-stack').value, links: host.querySelector('#in-links').value });
        toast('Archivo subido y cargado en el intake');
      } else toast('Archivo subido; es binario, queda como referencia');
      loadFiles();
    } catch (e) {
      uploadReceipt.innerHTML = `<div class="errbox"><code>${esc(e.code || '')}</code> ${esc(e.message)}</div>`;
      toast(`Upload rechazado: ${e.code || e.message}`, true);
    }
  };
  host.querySelector('#upload-btn').addEventListener('click', () => fileInput.click());
  fileInput.addEventListener('change', () => uploadOne(fileInput.files?.[0]));
  dropzone.addEventListener('dragover', (e) => { e.preventDefault(); dropzone.classList.add('drag'); });
  dropzone.addEventListener('dragleave', () => dropzone.classList.remove('drag'));
  dropzone.addEventListener('drop', (e) => {
    e.preventDefault(); dropzone.classList.remove('drag');
    uploadOne(e.dataTransfer?.files?.[0]);
  });

  // H-D5 · explorador read-only, panel fijo.
  let files = null;
  const treeEl = host.querySelector('#file-tree');
  const preview = host.querySelector('#file-preview');
  const search = host.querySelector('#file-search');
  const statusBadge = (s) => ({ gobernado: 'cyan', propuesta: 'amber', evidencia: '', ruido: 'red' }[s] || '');
  const renderFiles = () => {
    if (!files) return;
    const q = search.value.toLowerCase();
    const items = files.entries.filter((x) => !q || x.path.toLowerCase().includes(q)).slice(0, 500);
    treeEl.innerHTML = items.map((f) => `<button type="button" class="file-row ${f.dir ? 'is-dir' : ''}" data-file="${esc(f.path)}" ${f.dir ? 'data-dir="1"' : ''}>
      <span class="file-name" style="padding-left:${Math.min(f.depth, 4) * 10}px">${f.dir ? '▸' : '·'} ${esc(f.name)}</span>
      <span class="badge ${statusBadge(f.status)}">${esc(f.status)}</span>
    </button>`).join('') || `<div class="empty"><strong>Sin archivos</strong><span>El filtro no encuentra rutas en las raíces permitidas.</span></div>`;
    treeEl.querySelectorAll('[data-file]').forEach((b) => b.addEventListener('click', async () => {
      if (b.dataset.dir) return;
      preview.innerHTML = '<div class="skeleton">leyendo…</div>';
      try {
        const r = await api.get('/api/files/read', { path: b.dataset.file });
        if (!r.ok) { preview.innerHTML = `<div class="errbox"><code>${esc(r.code)}</code></div>`; return; }
        preview.innerHTML = `<p class="eyebrow">ficha de archivo</p><strong class="mono">${esc(r.meta.path)}</strong>
          <div class="kv"><dt>bytes</dt><dd class="mono">${fmtInt(r.meta.bytes)}</dd><dt>mtime</dt><dd class="mono">${esc(r.meta.mtime)}</dd><dt>lectura</dt><dd>${esc(r.note)}</dd></div>
          ${r.text ? `<pre class="code-block" style="max-height:180px;margin-top:8px">${esc(r.text.slice(0, 3000))}</pre><button type="button" class="btn ghost" id="file-to-intake">cargar texto en intake</button>` : ''}`;
        const toIntake = preview.querySelector('#file-to-intake');
        if (toIntake) toIntake.addEventListener('click', () => {
          setForm({ title: r.meta.path.split('/').pop(), text: r.text, stack: host.querySelector('#in-stack').value, links: '' });
          toast('Texto cargado en intake');
        });
      } catch (e) { preview.innerHTML = `<div class="errbox"><code>${esc(e.code || '')}</code> ${esc(e.message)}</div>`; }
    }));
  };
  const loadFiles = async () => {
    treeEl.innerHTML = '<div class="skeleton">leyendo carpetas…</div>';
    try { files = await api.get('/api/files'); renderFiles(); }
    catch (e) { treeEl.innerHTML = `<div class="errbox"><code>${esc(e.code || '')}</code> ${esc(e.message)}</div>`; }
  };
  host.querySelector('#file-refresh').addEventListener('click', loadFiles);
  search.addEventListener('input', renderFiles);
  loadFiles();
}

function bindResult(host, ctx, a) {
  const btn = host.querySelector('#btn-proposal');
  const copy = host.querySelector('#btn-copy-spec');
  const st = host.querySelector('#proposal-state');
  const receipt = host.querySelector('#receipt');
  if (copy) copy.addEventListener('click', () => copyText(JSON.stringify(a.proposal.spec_draft, null, 2)));
  if (!btn) return;
  btn.addEventListener('click', async () => {
    st.textContent = 'creando propuesta…';
    btn.disabled = true;
    try {
      const r = await api.intakeProposal({
        title: host.querySelector('#in-title').value,
        text: host.querySelector('#in-text').value,
        stack: host.querySelector('#in-stack').value,
        links: host.querySelector('#in-links').value,
      });
      st.textContent = 'propuesta creada';
      receipt.innerHTML = `<div class="receipt" style="margin-top:12px">
        <div class="h">recibo de propuesta · no es instalación</div>
        <div class="p">archivo: ${esc(r.receipt.archivo)}</div>
        <div class="p">sha256: ${esc(r.receipt.sha256)}</div>
        <div class="p">gate: ${esc(r.receipt.gate)}</div>
        <p class="small muted" style="margin-top:8px">${esc(r.receipt.advertencia)}</p>
      </div>`;
      toast('Propuesta creada fuera del SSoT');
    } catch (e) {
      st.textContent = 'rechazada';
      receipt.innerHTML = `<div class="errbox" style="margin-top:12px"><code>${esc(e.code || '')}</code> ${esc(e.message)}</div>`;
      toast(`Propuesta rechazada: ${e.code || e.message}`, true);
    } finally { btn.disabled = false; }
  });
}
