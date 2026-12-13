// TGD · api.mjs — cliente del gateway. Sin credenciales, sin escritura del SSoT.
const API = location.port === '7432' ? 'http://127.0.0.1:7434' : 'http://127.0.0.1:7433';

function qs(params = {}) {
  const u = new URLSearchParams();
  for (const [k, v] of Object.entries(params)) if (v !== undefined && v !== null && v !== '') u.set(k, v);
  const s = u.toString();
  return s ? `?${s}` : '';
}

async function req(path, opts = {}) {
  const { timeoutMs, ...rest } = opts;
  const init = {
    headers: { Accept: 'application/json', ...(rest.body ? { 'Content-Type': 'application/json' } : {}) },
    ...rest,
  };
  let timer = null;
  if (timeoutMs) {
    const ctrl = new AbortController();
    init.signal = ctrl.signal;
    timer = setTimeout(() => ctrl.abort(), timeoutMs);
  }
  try {
    const r = await fetch(`${API}${path}`, init);
    const ct = r.headers.get('content-type') || '';
    const body = ct.includes('json') ? await r.json() : await r.text();
    if (!r.ok) {
      const e = new Error(body?.detalle || body?.code || `HTTP ${r.status}`);
      e.code = body?.code || `HTTP_${r.status}`;
      e.status = r.status;
      e.body = body;
      throw e;
    }
    return body;
  } catch (e) {
    if (e?.name === 'AbortError') {
      const te = new Error(`TIMEOUT tras ${timeoutMs} ms`);
      te.code = 'TIMEOUT';
      throw te;
    }
    throw e;
  } finally {
    if (timer) clearTimeout(timer);
  }
}

export const api = {
  base: API,
  get: (path, params, opts) => req(`${path}${qs(params)}`, { timeoutMs: 25000, ...opts }),
  post: (path, body) => req(path, { method: 'POST', body: JSON.stringify(body) }),
  snapshot: (scope) => req(`/api/snapshot${qs({ scope })}`),
  graph: (scope, layers, opts) => req(`/api/graph${qs({ scope, layers: Array.isArray(layers) ? layers.join(',') : '' })}`, opts),
  chain: (scope, limit = 220) => req(`/api/chain${qs({ scope, limit })}`),
  rejects: (scope, limit = 140) => req(`/api/rejects${qs({ scope, limit })}`),
  negatives: (scope) => req(`/api/negatives${qs({ scope })}`),
  incidents: (scope, limit = 90) => req(`/api/incidents${qs({ scope, limit })}`),
  incident: (scope, id) => req(`/api/incident/${encodeURIComponent(id)}${qs({ scope })}`),
  metrics: (scope) => req(`/api/metrics${qs({ scope })}`),
  constitution: () => req('/api/constitution'),
  registry: (scope) => req(`/api/registry${qs({ scope })}`),
  proposals: () => req('/api/proposals'),
  harness: (force = false) => req(`/api/harness${qs({ force: force ? 1 : '' })}`),
  fixtures: () => req('/api/fixtures'),
  fixture: (id) => req(`/api/fixtures/${encodeURIComponent(id)}`),
  intakeAnalyze: (body) => req('/api/intake/analyze', { method: 'POST', body: JSON.stringify(body) }),
  intakeProposal: (body) => req('/api/intake/proposal', { method: 'POST', body: JSON.stringify(body) }),
  registryProposal: (body, scope) => req(`/api/registry/proposal${qs({ scope })}`, { method: 'POST', body: JSON.stringify(body) }),
  evidence: (path) => req(`/api/evidence${qs({ path })}`),
  stream(scope, onStatus, onError, onActivity) {
    const es = new EventSource(`${API}/api/stream${qs({ scope })}`);
    es.addEventListener('status', (e) => { try { onStatus(JSON.parse(e.data)); } catch { /* ignore */ } });
    es.addEventListener('activity', (e) => { try { if (onActivity) onActivity(JSON.parse(e.data)); } catch { /* ignore */ } });
    es.addEventListener('error', () => { if (onError) onError(); });
    return es;
  },
};
