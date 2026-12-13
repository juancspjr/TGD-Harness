// TGD · gateway/adapters.mjs — registro de adaptadores por harness (H-A1..H-A5).
// Toda firma de proceso y toda ruta de log viven en 10_Frontend/adapters.json.
// Aquí solo se leen, se expansionan y se clasifican señales: nunca se escribe
// ni se instrumenta el harness. Adaptador desconocido → genérico, confianza
// baja, jamás silencio ni "inactivo" falso.
import { existsSync, readFileSync, readdirSync, statSync } from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { WORKSPACE_ROOT, TALLER_ROOT } from './db.mjs';

const REG_PATH = path.join(TALLER_ROOT, '10_Frontend', 'adapters.json');
const HOME = os.homedir();
const cache = { at: 0, value: null };

function registry() {
  const now = Date.now();
  if (cache.value && now - cache.at < 60_000) return cache.value;
  const j = JSON.parse(readFileSync(REG_PATH, 'utf8').replace(/^\uFEFF/, ''));
  if (j.schema !== 'TGD_ADAPTERS_V1' || !Array.isArray(j.adapters) || !j.adapters.length) {
    throw Object.assign(new Error('ADAPTERS_REGISTRO_INVALIDO'), { code: 'ADAPTERS_REGISTRO_INVALIDO' });
  }
  const ids = new Set(j.adapters.map((a) => a.id));
  if (!ids.has(j.default)) throw Object.assign(new Error('ADAPTERS_DEFAULT_AUSENTE'), { code: 'ADAPTERS_DEFAULT_AUSENTE' });
  cache.value = j;
  cache.at = now;
  return j;
}

export function listAdapters() {
  return registry().adapters.map((a) => ({
    id: a.id, name: a.name, confidence: a.confidence, level: a.level,
    harness_ids: [...(a.harness_ids || [])],
    simple: a.simple, why: a.why, bad: a.bad, liveness: a.liveness,
    harness_signals: [...(a.harness_signals || [])],
    work_signals: [...(a.work_signals || [])],
    interpreters: [...(a.interpreters || [])],
    runners: [...(a.runners || [])],
    excluded_processes: [...(a.excluded_processes || [])],
    log_globs: [...(a.log_globs || [])],
  }));
}

export function adapterInfo(id) {
  const j = registry();
  const a = j.adapters.find((x) => x.id === id) || j.adapters.find((x) => x.id === j.default);
  return {
    id: a.id, name: a.name, confidence: a.confidence, level: a.level,
    simple: a.simple, why: a.why, bad: a.bad, liveness: a.liveness,
    source: '10_Frontend/adapters.json',
  };
}

export function selectAdapter(harnessId = null) {
  const j = registry();
  const hit = j.adapters.find((a) => (a.harness_ids || []).includes(harnessId));
  return adapterInfo(hit ? hit.id : j.default);
}

function hasSignal(command, signals) {
  const c = String(command || '').toLowerCase();
  return signals.some((s) => c.includes(String(s).toLowerCase()));
}

// Un proceso solo es trabajo si trae un token de tarea Y es intérprete o
// lanzador declarado. Así un navegador, el propio harness o una consola que
// menciona la palabra en su texto no se disfrazan de batería en curso.
function isWorkProcess(command, a) {
  const c = String(command || '').toLowerCase().trim();
  if (hasSignal(c, a.excluded_processes || [])) return false;
  if (!hasSignal(c, a.work_signals || [])) return false;
  // DEC-3: el intérprete se mira en el EJECUTABLE, no en cualquier palabra de
  // la línea de comandos. Un renderer con --enable-node-leakage no es trabajo.
  const exeMatch = c.match(/^"([^"]+)"|^(\S+)/);
  const exe = path.basename((exeMatch && (exeMatch[1] || exeMatch[2])) || '').toLowerCase();
  const isInterpreter = (a.interpreters || []).some((i) => exe === String(i).toLowerCase() || exe === `${String(i).toLowerCase()}.exe`);
  if (isInterpreter) return true;
  return (a.runners || []).some((r) => c.startsWith(String(r).toLowerCase()));
}

// CPU: se compara con la muestra anterior. delta === null es primera muestra;
// delta === 0 es proceso dormido/zombie y NO cuenta como trabajo.
export function classifyProcesses(adapterId, procs = [], prev = new Map(), ownPids = []) {
  const j = registry();
  const a = j.adapters.find((x) => x.id === adapterId) || j.adapters.find((x) => x.id === j.default);
  // El agente que nos ejecuta NO es trabajo: se clasifica con la regla estricta.
  const signals = a.work_signals || [];
  const own = new Set((ownPids || []).map(String));
  const nextPrev = new Map();
  const matched = [];
  for (const p of procs) {
    const pid = String(p.pid ?? p.ProcessId ?? '');
    if (!pid || own.has(pid)) continue;
    const command = String(p.command ?? p.CommandLine ?? p.name ?? p.ProcessName ?? '');
    if (!isWorkProcess(command, a)) continue;
    const cpu = Number(p.cpu ?? ((Number(p.UserModeTime || 0) + Number(p.KernelModeTime || 0)) / 10_000_000));
    const old = prev.get(pid);
    nextPrev.set(pid, { cpu });
    const delta = old ? cpu - old.cpu : null;
    matched.push({
      pid: Number(pid), name: p.name || p.ProcessName || 'proceso',
      command: command.slice(0, 180), cpu, cpu_delta: delta,
      working: delta === null ? true : delta > 0,
      first_sample: delta === null,
    });
  }
  const running = matched.filter((p) => p.working);
  const stale = matched.filter((p) => !p.working);
  return { matched, running, stale, nextPrev, signals: signals.slice() };
}

function expand(pattern, root) {
  const norm = (p) => String(p).replaceAll('\\', '/');
  if (!/[*?]/.test(pattern)) return existsSync(pattern) && statSync(pattern).isFile() ? [pattern] : [];
  const np = norm(pattern);
  const esc = (c) => /[.+^${}()|[\]\\]/.test(c) ? '\\' + c : c;
  let src = '^';
  for (let k = 0; k < np.length; k++) {
    const ch = np[k];
    if (ch === '*') {
      if (np[k + 1] === '*') { src += '.*'; k++; if (np[k + 1] === '/') k++; }
      else src += '[^/]*';
    } else if (ch === '?') src += '[^/]';
    else src += esc(ch);
  }
  src += '$';
  const re = new RegExp(src, 'i');
  const parts = np.split('/');
  const baseParts = [];
  let bi = 0;
  while (bi < parts.length && !/[*?]/.test(parts[bi])) { baseParts.push(parts[bi]); bi++; }
  const base = baseParts.join('/');
  if (!base || !existsSync(base)) return [];
  const descend = np.includes('**');
  const out = [];
  const stack = [[base, 0]];
  let dirs = 0;
  while (stack.length && out.length < 300 && dirs < 3000) {
    const [d, dep] = stack.pop();
    let entries = [];
    try { entries = readdirSync(d, { withFileTypes: true }); } catch { continue; }
    dirs++;
    for (const e of entries) {
      const p = d + '/' + e.name;
      if (e.isFile()) { if (re.test(norm(p))) out.push(p); }
      else if (e.isDirectory() && descend && e.name !== 'node_modules' && dep < 6) stack.push([p, dep + 1]);
    }
  }
  return out;
}

export function collectLogSignals(adapterId, now = Date.now()) {
  const j = registry();
  const a = j.adapters.find((x) => x.id === adapterId) || j.adapters.find((x) => x.id === j.default);
  let best = null;
  for (const raw of (a.log_globs || [])) {
    const p = raw.replace('{home}', HOME).replace('{workspace}', WORKSPACE_ROOT);
    for (const f of expand(p, path.dirname(p))) {
      try {
        const s = statSync(f);
        if (!best || s.mtimeMs > best.mtimeMs) {
          best = { path: path.relative(WORKSPACE_ROOT, f).replaceAll('\\', '/'), mtimeMs: s.mtimeMs };
        }
      } catch { /* log desaparecido mientras se miraba */ }
    }
  }
  if (!best) return null;
  return {
    path: best.path, mtime: new Date(best.mtimeMs).toISOString(),
    age_s: Math.max(0, Math.round((now - best.mtimeMs) / 1000)),
  };
}

export const ADAPTER_SOURCE = REG_PATH.replaceAll('\\', '/').replace(WORKSPACE_ROOT.replaceAll('\\', '/') + '/', '');
