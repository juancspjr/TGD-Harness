// TGD · ui/help.mjs — traducción de códigos, ayuda FAQ, modo simple y ejemplos.
// La traducción es por diccionario + patrones; un código sin entrada se marca,
// no se inventa una explicación.

const EXACT = {
  'GSH': { simple: 'huella del estado', what: 'Global State Hash: la huella del SSoT completo.', why: 'Si cambia, cambió el estado gobernado; no es una opinión.', fix: 'Compara con el manifiesto; si diverge, no publiques y revisa el último changeset.' },
  'SSoT': { simple: 'fuente única de verdad', what: 'La BD SQLite gobernada y su manifiesto.', why: 'Todo lo demás es proyección o propuesta; sin SSoT no hay verdad única.', fix: 'No escribas directamente; entra por preflight → amend --expect-hash.' },
  'DFD': { simple: 'diagrama de flujo', what: 'Diagrama de flujo de datos: qué entra, qué proceso lo transforma y qué sale.', why: 'Muestra el recorrido real, no una lista de carpetas.', fix: 'Si una flecha no existe en flows, corrígela por la puerta; no la dibujes a mano.' },
  'SSE': { simple: 'eventos en vivo del gateway', what: 'Server-Sent Events: el gateway empuja actividad al navegador.', why: 'Permite ver cambios sin recargar.', fix: 'Si no llega, revisa /api/healthy y el puerto 7433.' },
  'MCP': { simple: 'servidor de herramientas', what: 'Model Context Protocol: una herramienta externa conectada al agente.', why: 'Puede ampliar capacidades, pero también la superficie de riesgo.', fix: 'Exige contrato, negativa y ADR; si falta una, no entra.' },
  'CLI': { simple: 'herramienta de terminal', what: 'Programa que se ejecuta desde la línea de comandos.', why: 'El adaptador puede invocarlo sin MCP.', fix: 'Declara el binario y su negativa; no lo instales desde la UI.' },
  'IDE': { simple: 'entorno de desarrollo', what: 'Editor o entorno que hospeda la sesión.', why: 'El harness se detecta por entorno, proceso y configuración.', fix: 'Si no se detecta, revisa AGENTS.md y las configs del harness.' },
  'SHA': { simple: 'huella de bytes', what: 'Hash criptográfico que identifica un artefacto.', why: 'Permite verificar que lo que ves es lo que se midió.', fix: 'Recalcula el hash; si no coincide, el artefacto cambió.' },
  'CWV': { simple: 'métricas web', what: 'Core Web Vitals: LCP, INP y CLS de la UI real.', why: 'Miden experiencia, no estética.', fix: 'Si empeoran, revisa la captura y el cambio de CSS más reciente.' },
  'LCP': { simple: 'tiempo del contenido grande', what: 'Largest Contentful Paint: cuándo aparece el bloque grande.', why: 'Un LCP alto hace que la app parezca lenta.', fix: 'Reduce el trabajo inicial; mide otra vez con la misma captura.' },
  'INP': { simple: 'latencia de interacción', what: 'Interaction to Next Paint: cuánto tarda la UI en responder.', why: 'Mide la sensación al hacer clic.', fix: 'Si sube, busca tareas largas en el handler.' },
  'CLS': { simple: 'salto de layout', what: 'Cumulative Layout Shift: movimiento inesperado de elementos.', why: 'Un salto hace que el usuario pulse donde no debe.', fix: 'Reserva espacio para imágenes y datos que cargan tarde.' },
  'N0–N3': { simple: 'niveles de detalle', what: 'Agregado, procesos, procesos→módulos y módulo→símbolo.', why: 'La jerarquía debe crecer; si no, el check corta.', fix: 'Si un nivel decrece, revisa JERARQUIA_DECRECIENTE antes de publicar.' },
  'M0–M4': { simple: 'suficiencia del intake', what: 'Propósito, datos, procesos, reglas y criterios medibles.', why: 'Un documento sin estos niveles no es una spec suficiente.', fix: 'Completa el gap que marca el intake; no lo ocultes.' },
  'NEW-02': { simple: 'check del manifiesto', what: 'Verifica que el manifiesto firmado coincide con el GSH vivo.', why: 'Sin esta comprobación el estado puede estar desactualizado.', fix: 'Si falla, no publiques; revisa el último changeset y el ancla.' },
  'H02': { simple: 'check de cadena', what: 'Verifica la cadena de changesets y sus hashes.', why: 'Una cadena rota invalida la historia.', fix: 'Revisa el changeset que rompió la cadena; no la repares a mano.' },
  'F09': { simple: 'check de contratos AST', what: 'Comprueba los contratos de símbolos y conexiones del motor.', why: 'Un contrato roto puede romper llamadas reales.', fix: 'Revisa el contrato afectado y vuelve a correr el check.' },
  'CAP-02': { simple: 'cobertura de capacidades', what: 'Mide capacidades declaradas frente a las que tienen módulos y checks.', why: 'Una capacidad sin módulo es una promesa vacía.', fix: 'Declara el módulo o retira la capacidad.' },
  'VALIDATE': { simple: 'validador del taller', what: 'Corre cada check del gate sobre el estado vivo.', why: 'Es la foto forense del SSoT.', fix: 'Si no está todo en verde al mismo GSH, no publiques.' },
  'FARO': { simple: 'índice de salud', what: 'Compuesto de validate, batería y juez al mismo GSH.', why: 'Resume si el estado es publicable.', fix: 'Si no es publicable, mira el motivo y no lo normalices.' },
  'PANEL-SSOT': { simple: 'panel de deudas', what: 'Deudas abiertas con dueño y plazo.', why: 'Una deuda oculta no se puede gobernar.', fix: 'Asigna dueño y plazo; no la borres.' },
  'ADVERSARIAL-VERIFIED': { simple: 'batería verificada', what: 'La batería adversarial pasó sobre copias.', why: 'Prueba que las negativas siguen disparando.', fix: 'Si falla, revisa la negativa concreta y su artefacto.' },
  'HG_DRILL': { simple: 'drill de restauración', what: 'Prueba que el backup se restaura y queda verde.', why: 'Un backup sin drill es una esperanza, no una recuperación.', fix: 'Si el drill es viejo, prográmalo; si falla, no publiques.' },
  'STATE_MANIFEST': { simple: 'manifiesto firmado', what: 'Archivo con el GSH y su firma HMAC.', why: 'Se verifica antes de leer el estado.', fix: 'Si la firma no verifica, no leas ni publiques.' },
  'PREFLIGHT': { simple: 'pared previa a la puerta', what: 'Valida forma, impacto y expect_hash antes de aplicar.', why: 'Evita que una spec rota llegue al SSoT.', fix: 'Lee el código de rechazo y corrige la spec; no fuerces la puerta.' },
  'READONLY': { simple: 'solo lectura', what: 'La superficie abre la BD sin ruta de escritura.', why: 'El monitor no puede cambiar el estado que observa.', fix: 'Si necesitas cambiar algo, usa una propuesta y la puerta.' },
  'MCP_UNAUTHORIZED': { simple: 'MCP sin autorización', what: 'Una herramienta MCP intentó entrar sin contrato/negativa/ADR.', why: 'Es una negativa de supply-chain.', fix: 'Añade contrato, negativa y ADR; después vuelve a probar.' },
  'HANDOFF_AUSENTE': { simple: 'falta el handoff', what: 'No hay archivo de handoff de la fase actual.', why: 'La sesión pierde el punto de retorno.', fix: 'Crea estado/HANDOFF_<fase>.json o restaura el vigente.' },
  'PRESUPUESTO_EXCEDIDO': { simple: 'presupuesto de contexto excedido', what: 'El contexto declarado supera el presupuesto.', why: 'La sesión puede degradarse o cortar información.', fix: 'Reduce el contexto o abre una fase nueva; no lo ocultes.' },
  'CONFIG_DECLARADA_AUSENTE': { simple: 'config declarada pero ausente', what: 'Una config del harness se declara pero no existe en disco.', why: 'La detección puede ser optimista.', fix: 'Crea la config o retira la declaración.' },
  'PRESUPUESTO_NO_DECLARADO': { simple: 'sin presupuesto declarado', what: 'No hay presupuesto de contexto en harness.config.json.', why: 'Sin presupuesto, el consumo no se puede juzgar.', fix: 'Declara context_budget_tokens en harness.config.json.' },
  'JERARQUIA_DECRECIENTE': { simple: 'jerarquía que no crece', what: 'N2 o N3 tienen menos detalle que el nivel anterior.', why: 'El DFD estaría mintiendo sobre el detalle disponible.', fix: 'Revisa la construcción de niveles; no renderices hasta que sea monótona.' },
  'JERARQUIA_MONOTONA': { simple: 'jerarquía que crece', what: 'N0 < N1 < N2 < N3 en nodos, profundidad y detalle.', why: 'El diagrama puede mostrar el detalle real.', fix: 'Si deja de cumplirse, el check corta antes de renderizar.' },
  'READONLY_MUTACION_RECHAZADA': { simple: 'mutación rechazada', what: 'La UI intentó escribir en el SSoT y fue rechazada.', why: 'La superficie es read-only por diseño.', fix: 'Convierte la intención en propuesta; no busques otra ruta de escritura.' },
  'UPLOAD_RUTA_INVALIDA': { simple: 'upload fuera de intake', what: 'El archivo intentó escribirse fuera de estado/INTAKE_234/uploads.', why: 'La única escritura permitida es el intake.', fix: 'Sube el archivo al intake; no lo muevas a mano.' },
  'EXPLORADOR_READONLY': { simple: 'explorador de solo lectura', what: 'El explorador no permite escribir ni borrar.', why: 'Protege el SSoT y la evidencia.', fix: 'Usa intake para archivos nuevos; no insistas en escribir.' },
  'EXPLORADOR_RUTA_INVALIDA': { simple: 'ruta fuera del explorador', what: 'La ruta pedida no está entre las raíces permitidas.', why: 'Evita lecturas arbitrarias del disco.', fix: 'Selecciona una ruta del árbol; no escribas una ruta externa.' },
  'SESSION_INCOMPLETA': { simple: 'sesión incompleta', what: 'El paquete no contiene todos los eventos del manifiesto.', why: 'Un export incompleto no sirve para auditar.', fix: 'Vuelve a exportar; no aceptes el paquete como completo.' },
  'SESSION_VERIFICADA': { simple: 'sesión verificada', what: 'El paquete coincide con el manifiesto y su orden.', why: 'Se puede auditar fuera de la instancia.', fix: 'Si el orden difiere, no lo importes; revisa el manifiesto.' },
  'preparación': { simple: 'preparando', what: 'Fase antes de adaptar un harness desconocido.', why: 'Sin configuración real no se puede afirmar que funciona.', fix: 'Genera la propuesta y pásala por la puerta.' },
  'simulado pendiente': { simple: 'simulado, falta probar', what: 'Demostración con señales simuladas.', why: 'Evita pintar un verde que no existe.', fix: 'Verifica con señales reales antes de publicar.' },
  'NO adaptado': { simple: 'sin adaptar', what: 'El adaptador aún no está en el registro.', why: 'Decir “adaptado” sin contrato y negativa sería falso.', fix: 'Abre una propuesta y entra por preflight → amend.' },
  'EXPORT_LIMITE_50MB': { simple: 'export demasiado grande', what: 'El ZIP supera el límite de 50 MB.', why: 'Protege el disco y la memoria.', fix: 'Reduce el rango de sesión o exporta por fases; no subas el límite sin decisión.' },
};

const PATTERNS = [
  [/^H-A(\d{1,2})$/, (m) => ({ simple: `hipótesis de adaptadores ${m[1]}`, what: `Hipótesis H-A${m[1]} del reloj de proceso y sus adaptadores.`, why: 'Fija cómo se detecta trabajo sin depender de un harness concreto.', fix: 'Si no hay matriz o negativa, no la marques VERDE.' })],
  [/^H-I(\d{1,2})$/, (m) => ({ simple: `hipótesis de interpretación ${m[1]}`, what: `Hipótesis H-I${m[1]} de interpretaciones auto-verificadas e idioma.`, why: 'Fija el verificador, el score y la publicación condicionada.', fix: 'Si una interpretación no tiene veredicto reproducible, no se publica.' })],
  [/^H-E(\d{1,2})$/, (m) => ({ simple: `hipótesis de evaluación ${m[1]}`, what: `Hipótesis H-E${m[1]} del módulo de observación.`, why: 'Fija qué se mide y qué negativa debe disparar.', fix: 'Si no hay medición, no la marques EJECUTADA.' })],
  [/^H-D(\d{1,2})$/, (m) => ({ simple: `hipótesis de diseño ${m[1]}`, what: `Hipótesis H-D${m[1]} del frente de diseño.`, why: 'Fija el criterio y su negativa.', fix: 'Revisa la evidencia y el check antes de publicar.' })],
  [/^H-P(\d{1,2})$/, (m) => ({ simple: `hipótesis de producto ${m[1]}`, what: `Hipótesis H-P${m[1]} del frente de producto.`, why: 'Fija el alcance y su medición.', fix: 'Si no hay fuente, no la declares hecha.' })],
  [/^N([0-6])$/, (m) => ({ simple: `nivel ${m[1]}`, what: `Nivel N${m[1]} de la jerarquía.`, why: 'El detalle debe crecer al bajar de nivel.', fix: 'Si el nivel decrece, revisa JERARQUIA_DECRECIENTE.' })],
  [/^M([0-4])$/, (m) => ({ simple: `nivel ${m[1]}`, what: `Nivel M${m[1]} de suficiencia del intake.`, why: 'Un documento sin este nivel queda incompleto.', fix: 'Completa el gap que marca el intake.' })],
  [/^N-OBS-([A-Z]+)$/, (m) => ({ simple: `necesidad de observación: ${human(m[1])}`, what: `Necesidad N-OBS-${m[1]} para completar la observación.`, why: 'Sin ella, la auditoría queda incompleta.', fix: 'El Propietario prioriza; no se implementa sin puerta.' })],
  [/^N-([A-Z0-9-]+)$/, (m) => ({ simple: `necesidad ${human(m[1]).toLowerCase()}`, what: `Necesidad descubierta ${m[0]}.`, why: 'Declara una falta de la superficie; no es una implementación.', fix: 'El Propietario prioriza; no se implementa sin puerta.' })],
  [/^H(\d{2})$/, (m) => ({ simple: `control ${m[1]}`, what: `Código de control H${m[1]}.`, why: 'Acredita un check del taller.', fix: 'Abre la ficha del check y revisa su artefacto y sha.' })],
  [/^F(\d{2})$/, (m) => ({ simple: `control ${m[1]}`, what: `Código de control F${m[1]}.`, why: 'Acredita un check del motor o de la fase.', fix: 'Abre la ficha del check y revisa su artefacto y sha.' })],
  [/^PREFLIGHT_(.+)$/, (m) => ({ simple: `preflight: ${human(m[1]).toLowerCase()}`, what: `Negativa del preflight: ${human(m[1]).toLowerCase()}.`, why: 'La spec no entró; el SSoT no se tocó.', fix: 'Lee el detalle del rechazo y corrige la spec.' })],
  [/^HANDOFF_(.+)$/, (m) => ({ simple: `handoff: ${human(m[1]).toLowerCase()}`, what: `Estado del handoff: ${human(m[1]).toLowerCase()}.`, why: 'Indica si la sesión tiene punto de retorno.', fix: 'Restaura o crea el handoff de la fase actual.' })],
  [/^JERARQUIA_(.+)$/, (m) => ({ simple: `jerarquía: ${human(m[1]).toLowerCase()}`, what: `Resultado del check de jerarquía: ${human(m[1]).toLowerCase()}.`, why: 'El DFD no debe mostrar menos detalle al bajar de nivel.', fix: 'Revisa la construcción de N0–N3 antes de renderizar.' })],
  [/^UPLOAD_(.+)$/, (m) => ({ simple: `upload: ${human(m[1]).toLowerCase()}`, what: `Resultado del upload: ${human(m[1]).toLowerCase()}.`, why: 'El intake solo puede escribir en su carpeta.', fix: 'Usa estado/INTAKE_234/uploads; no muevas archivos a mano.' })],
  [/^EXPLORADOR_(.+)$/, (m) => ({ simple: `explorador: ${human(m[1]).toLowerCase()}`, what: `Resultado del explorador: ${human(m[1]).toLowerCase()}.`, why: 'El explorador es read-only.', fix: 'Selecciona una ruta permitida; no escribas desde aquí.' })],
  [/^READONLY_(.+)$/, (m) => ({ simple: `solo lectura: ${human(m[1]).toLowerCase()}`, what: `Negativa de escritura: ${human(m[1]).toLowerCase()}.`, why: 'La superficie no escribe el SSoT.', fix: 'Convierte la intención en propuesta y usa la puerta.' })],
  [/^SESSION_(.+)$/, (m) => ({ simple: `sesión: ${human(m[1]).toLowerCase()}`, what: `Resultado de la sesión: ${human(m[1]).toLowerCase()}.`, why: 'Determina si el paquete sirve para auditar.', fix: 'Revisa el manifiesto y vuelve a exportar si falta un evento.' })],
  [/^EXPORT_(.+)$/, (m) => ({ simple: `export: ${human(m[1]).toLowerCase()}`, what: `Resultado del export: ${human(m[1]).toLowerCase()}.`, why: 'El paquete debe ser verificable y acotado.', fix: 'Reduce el rango o corrige el paquete; no ignores el límite.' })],
  [/^D-(\d{1,2})$/, (m) => ({ simple: `decisi?n ${m[1]}`, what: `Decisi?n ${m[0]} del Propietario.`, why: 'Fija una regla de dise?o que no se reabre sin evidencia.', fix: 'Revisa el acta y no la contradigas sin una decisi?n nueva.' })],
  [/^P(\d{1,3})$/, (m) => ({ simple: `proceso ${m[1]}`, what: `Proceso P${m[1]} del dominio.`, why: 'Es un nodo del flujo y de la jerarqu?a.', fix: 'Abre su ficha en Flujo y revisa sus aristas y check.' })],
  [/^TGD_([A-Z0-9_]+)$/, (m) => ({ simple: `TGD: ${human(m[1]).toLowerCase()}`, what: `Tipo de artefacto TGD_${m[1]}.`, why: 'Identifica el contrato del paquete o la API.', fix: 'Revisa el esquema y la versión antes de consumirlo.' })],
  [/^[A-Z]{2,}-\d{1,3}$/, (m) => ({ simple: `control ${m[0].split('-').pop()}`, what: `Código de control ${m[0]}.`, why: 'Acredita un check o una pieza del estado.', fix: 'Abre su ficha y revisa el artefacto y el sha.' })],
  [/^[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+$/, (m) => ({ simple: human(m[0]).toLowerCase(), what: `Código interno ${m[0]}.`, why: 'Identifica un evento, check o artefacto del sistema.', fix: 'Si el detalle no basta, revisa la fuente gobernada que lo produce.' })],
];

export function human(text) {
  return String(text || '').replaceAll('_', ' ').replaceAll('-', ' ').replace(/\s+/g, ' ').trim();
}

export function explainCode(code) {
  const c = String(code || '');
  if (EXACT[c]) return EXACT[c];
  for (const [re, fn] of PATTERNS) {
    const m = c.match(re);
    if (m) return fn(m);
  }
  return null;
}

const SKIP = new Set(['SCRIPT', 'STYLE', 'CODE', 'PRE', 'TEXTAREA', 'INPUT', 'SELECT', 'OPTION', 'BUTTON', 'A']);
const CODE_RE = /(?<![\p{L}\p{N}_-])(H-[A-Z]\d{1,2}|N-[A-Z0-9][A-Z0-9-]{2,}|[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+|[A-Z]{2,}-\d{1,3}|D-\d{1,2}|P\d{1,3}|DFD-\d|M[0-4](?:–M[0-4])?|N[0-6]|H\d{2}|F\d{2})(?![\p{L}\p{N}_-])/gu;

function skipEl(el) {
  if (!el) return true;
  if (SKIP.has(el.tagName)) return true;
  if (el.closest?.('[data-no-code]')) return true;
  if (el.closest?.('svg, .term, .code-ref, .glossary-tip, .help-tip')) return true;
  return false;
}

export function annotateCodes(root = document.body) {
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  const nodes = [];
  while (walker.nextNode()) {
    const n = walker.currentNode;
    if (!n.nodeValue || !n.nodeValue.trim() || skipEl(n.parentElement)) continue;
    CODE_RE.lastIndex = 0;
    if (CODE_RE.test(n.nodeValue)) nodes.push(n);
  }
  let wrapped = 0;
  for (const node of nodes) {
    const txt = node.nodeValue;
    const frag = document.createDocumentFragment();
    let last = 0; let m;
    CODE_RE.lastIndex = 0;
    while ((m = CODE_RE.exec(txt))) {
      const code = m[0];
      if (m.index > last) frag.appendChild(document.createTextNode(txt.slice(last, m.index)));
      const h = explainCode(code);
      const span = document.createElement('span');
      span.className = `code-ref${h ? '' : ' is-unexplained'}`;
      span.dataset.code = code;
      span.tabIndex = 0;
      span.setAttribute('aria-label', h ? `${code}: ${h.simple}. ${h.what}` : `${code}: código sin explicar; añade una entrada al diccionario.`);
      span.innerHTML = `<span class="code-tech">${escapeHtml(code)}</span><span class="code-simple">${escapeHtml(h ? h.simple : 'código sin explicar')}</span>`;
      frag.appendChild(span);
      wrapped += 1;
      last = m.index + code.length;
    }
    if (last === 0) continue;
    if (last < txt.length) frag.appendChild(document.createTextNode(txt.slice(last)));
    node.parentNode.replaceChild(frag, node);
  }
  bindCodeTips(root);
  return { wrapped };
}

export function escapeHtml(v) {
  return String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function tipEl() { return document.getElementById('help-tip'); }

function showTip(el, help, code) {
  const tip = tipEl();
  if (!tip || !help) return;
  const metricTitle = el.classList?.contains('metric') ? el.querySelector('.k')?.textContent : '';
  const title = String(code || metricTitle || el.dataset.helpTitle || el.textContent || 'ayuda').replace(/\s+/g, ' ').trim().slice(0, 90);
  tip.innerHTML = `<strong>${escapeHtml(title)}</strong><dl><dt>¿Qué es?</dt><dd>${escapeHtml(help.what)}</dd><dt>¿Por qué importa?</dt><dd>${escapeHtml(help.why)}</dd>${help.example ? `<dt>Bueno / malo / sin datos</dt><dd>${escapeHtml(help.example)}</dd>` : ''}<dt>¿Qué hago si está mal?</dt><dd>${escapeHtml(help.fix)}</dd></dl>`;
  tip.hidden = false;
  const r = el.getBoundingClientRect();
  const w = Math.min(360, window.innerWidth - 20);
  tip.style.width = `${w}px`;
  tip.style.left = `${Math.min(Math.max(10, r.left), window.innerWidth - w - 10)}px`;
  tip.style.top = `${Math.min(window.innerHeight - 20, r.bottom + 8)}px`;
  tip.classList.add('on');
}
function hideTip() { const t = tipEl(); if (t) { t.classList.remove('on'); t.hidden = true; } }

function bindCodeTips(root) {
  root.querySelectorAll('.code-ref').forEach((el) => {
    if (el.dataset.bound) return;
    el.dataset.bound = '1';
    const help = explainCode(el.dataset.code) || { what: 'Código sin entrada en el diccionario.', why: 'Sin traducción, el lector no sabe qué mirar.', fix: 'Añade una entrada a ui/help.mjs; Auditoría lo marcará hasta entonces.' };
    el.addEventListener('mouseenter', () => showTip(el, help, el.dataset.code));
    el.addEventListener('focus', () => showTip(el, help, el.dataset.code));
    el.addEventListener('mouseleave', hideTip);
    el.addEventListener('blur', hideTip);
  });
}

export function codeCensus(root = document.body) {
  let wrapped = 0; let raw = 0;
  root.querySelectorAll('.code-ref').forEach(() => { wrapped += 1; });
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const n = walker.currentNode;
    if (!n.nodeValue || skipEl(n.parentElement)) continue;
    CODE_RE.lastIndex = 0;
    let m;
    while ((m = CODE_RE.exec(n.nodeValue))) raw += 1;
  }
  const total = wrapped + raw;
  const unknown = [...new Set([...root.querySelectorAll('.code-ref.is-unexplained')].map((e) => e.dataset.code))];
  return { total, wrapped, raw, coverage: total ? wrapped / total : 1, unknown, ok: raw === 0 && unknown.length === 0 };
}

export function decorateHelp(root = document.body) {
  const critical = [...root.querySelectorAll('button, .metric, [data-critical]')];
  let covered = 0; let incomplete = 0;
  for (const el of critical) {
    if (el.classList.contains('code-ref')) continue;
    let h = null;
    try { h = el.dataset.help ? JSON.parse(el.dataset.help) : null; } catch { h = null; }
    if (!h) {
      const label = (el.getAttribute('aria-label') || el.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 90) || 'acción';
      if (el.classList.contains('metric')) {
        const k = el.querySelector('.k')?.textContent?.trim() || label;
        const check = el.querySelector('.check-chip')?.innerText?.trim() || 'sin check';
        const ex = METRIC_EXAMPLES[el.dataset.metric];
        h = {
          what: `Métrica «${k}».`,
          why: `La sostiene el check ${check}; sin check el número no es verdad.`,
          fix: 'Haz clic para ver la procedencia; si el check falla, corrige la fuente o declara la deuda. No normalices el valor.',
          ...(ex ? { example: ex.map((x) => `${x.label}: ${x.value}`).join(' · ') } : {}),
        };
      } else {
        h = {
          what: `Acción «${label}».`,
          why: 'Cambia lo que ves o ejecuta una comprobación local.',
          fix: 'Si el resultado no es el esperado, revisa el detalle y vuelve a intentarlo; no escribas el SSoT.',
        };
      }
      el.dataset.help = JSON.stringify(h);
    }
    if (h.what && h.why && h.fix) covered += 1; else { incomplete += 1; el.classList.add('help-incomplete'); }
  }
  const codes = [...root.querySelectorAll('.code-ref')];
  for (const c of codes) if (explainCode(c.dataset.code)) covered += 1; else incomplete += 1;
  const total = critical.length + codes.length;
  return { total, covered, incomplete, coverage: total ? covered / total : 1, ok: incomplete === 0 };
}

export function bindHelp(root = document.body) {
  root.querySelectorAll('[data-help]').forEach((el) => {
    if (el.dataset.helpBound) return;
    el.dataset.helpBound = '1';
    let h = null;
    try { h = JSON.parse(el.dataset.help); } catch { h = null; }
    if (!h) return;
    el.addEventListener('mouseenter', () => showTip(el, h));
    el.addEventListener('focus', () => showTip(el, h));
    el.addEventListener('mouseleave', hideTip);
    el.addEventListener('blur', hideTip);
  });
}

export const METRIC_EXAMPLES = {
  gsh: [
    { tone: 'green', label: 'Bueno', value: '1ff541c6…', detail: 'manifiesto firmado coincide; el estado es el que se midió.' },
    { tone: 'red', label: 'Malo', value: 'DIVERGE', detail: 'el manifiesto no coincide; STATE_OUTDATED. No publiques.' },
    { tone: 'gray', label: 'Sin datos', value: 'sin manifiesto', detail: 'no se puede juzgar; falta el artefacto.' },
  ],
  validate: [
    { tone: 'green', label: 'Bueno', value: 'todo VERDE', detail: 'todos los checks conformes al mismo GSH (denominador vivo en la tarjeta).' },
    { tone: 'red', label: 'Malo', value: 'ROJO', detail: 'un check falla; p. ej. JERARQUIA_DECRECIENTE.' },
    { tone: 'gray', label: 'Sin datos', value: 'sin corrida', detail: 'no hay evidencia reciente; no es un verde.' },
  ],
  faro: [
    { tone: 'green', label: 'Bueno', value: '0.9809 publicable', detail: 'validate, batería y juez al mismo GSH.' },
    { tone: 'red', label: 'Malo', value: 'no publicable', detail: 'algún componente no está al mismo GSH.' },
    { tone: 'gray', label: 'Sin datos', value: 'sin batería', detail: 'no se puede componer el índice.' },
  ],
  negatives_total: [
    { tone: 'green', label: 'Bueno', value: '0 en la sesión', detail: 'ninguna negativa nueva durante la observación.' },
    { tone: 'red', label: 'Malo', value: 'PREFLIGHT_…', detail: 'una spec no entró; lee el código y corrige.' },
    { tone: 'gray', label: 'Sin datos', value: 'sin rechazos', detail: 'no hay fuente o no se ha ejecutado preflight.' },
  ],
  rejects: [
    { tone: 'green', label: 'Bueno', value: '0 nuevas', detail: 'ninguna spec rechazada durante el ciclo observado.' },
    { tone: 'red', label: 'Malo', value: '210 acumuladas', detail: 'hay rechazos; cada uno tiene código y spec sha.' },
    { tone: 'gray', label: 'Sin datos', value: 'sin filas', detail: 'la tabla está vacía; no se interpreta como verde.' },
  ],
  preflight: [
    { tone: 'green', label: 'Bueno', value: '0 nuevas', detail: 'ninguna spec rechazada durante el ciclo observado.' },
    { tone: 'red', label: 'Malo', value: '210 acumuladas', detail: 'hay rechazos; cada uno tiene código y spec sha.' },
    { tone: 'gray', label: 'Sin datos', value: 'sin filas', detail: 'la tabla está vacía; no se interpreta como verde.' },
  ],
  battery: [
    { tone: 'green', label: 'Bueno', value: '100/100', detail: 'la batería adversarial pasó completa.' },
    { tone: 'red', label: 'Malo', value: '99/100', detail: 'una negativa dejó de disparar; revisa el caso.' },
    { tone: 'gray', label: 'Sin datos', value: 'sin corrida', detail: 'no hay resultado reciente; no es verde.' },
  ],
  checks_red: [
    { tone: 'green', label: 'Bueno', value: '0 rojos', detail: 'la evidencia no muestra fallos.' },
    { tone: 'red', label: 'Malo', value: '1 rojo', detail: 'un check falló; el banner debe aparecer en <2 s.' },
    { tone: 'gray', label: 'Sin datos', value: 'sin check', detail: 'no hay evidencia; no se finge verde.' },
  ],
};

export function renderMetricExamples(m) {
  const ex = METRIC_EXAMPLES[m?.id];
  if (!ex) return '';
  return `<h3>Bueno, malo y sin datos</h3><div class="metric-examples" data-testid="metric-examples">${ex.map((x) => `<div class="metric-example ${x.tone}"><div class="k">${escapeHtml(x.label)}</div><div class="v">${escapeHtml(x.value)}</div><div class="d">${escapeHtml(x.detail)}</div></div>`).join('')}</div>`;
}

export function getSimple() {
  try { return localStorage.getItem('tgd.simple') === '1'; } catch { return false; }
}
export function applySimple(on) {
  document.body.classList.toggle('simple', Boolean(on));
  try { localStorage.setItem('tgd.simple', on ? '1' : '0'); } catch { /* noop */ }
  const b = document.getElementById('btn-simple');
  if (b) { b.setAttribute('aria-pressed', String(Boolean(on))); b.textContent = on ? 'modo técnico' : 'modo simple'; }
  window.dispatchEvent(new CustomEvent('tgd:simple', { detail: Boolean(on) }));
}
export function initSimple() {
  applySimple(getSimple());
}
