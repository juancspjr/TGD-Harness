// TGD · gateway/harness.mjs — detección de IDE/harness y adaptadores CLI.
// Evidencia: entorno del proceso, cadena de procesos, configs y marcadores del
// workspace. "Instalado" ≠ "usado": se muestran por separado y sin inventar.
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import os from 'node:os';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { WORKSPACE_ROOT, TALLER_ROOT } from './db.mjs';

const HOME = os.homedir();
let cache = null;
const TTL = 45_000;

function sha(t) { return createHash('sha256').update(t).digest('hex'); }
function safe(fn, fallback = null) { try { return fn(); } catch { return fallback; } }
function list(dir) {
  return safe(() => readdirSync(dir, { withFileTypes: true }).map((d) => ({
    name: d.name, dir: d.isDirectory(), file: d.isFile(),
  })), []);
}
function readJson(p) {
  return safe(() => JSON.parse(readFileSync(p, 'utf8').replace(/^\uFEFF/, '')), null);
}
function readJsonc(p) {
  return safe(() => {
    const t = readFileSync(p, 'utf8').replace(/^\uFEFF/, '');
    const noBlock = t.replace(/\/\*[\s\S]*?\*\//g, '');
    const noLine = noBlock.replace(/(^|[^:])\/\/.*$/gm, '$1');
    return JSON.parse(noLine);
  }, null);
}
function run(cmd, args, timeout = 5000) {
  try {
    const out = execFileSync(cmd, args, { timeout, encoding: 'utf8', windowsHide: true, stdio: ['ignore', 'pipe', 'pipe'] });
    return { ok: true, out: String(out).trim() };
  } catch (e) {
    return { ok: false, out: String(e.stdout || e.message || '').trim().slice(0, 400), code: e.status ?? null };
  }
}

const HARNESSES = [
  {
    id: 'opencode', name: 'OpenCode', kind: 'agent-harness',
    env: ['OPENCODE_SESSION_ID', 'OPENCODE', 'OPENCODE_BIN'],
    proc: /^(OpenCode|opencode)(\.exe)?$/i,
    roots: [path.join(HOME, '.config', 'opencode'), path.join(HOME, '.local', 'share', 'opencode')],
    markers: ['AGENTS.md', '.opencode'],
  },
  {
    id: 'claude-code', name: 'Claude Code', kind: 'agent-harness',
    env: ['CLAUDECODE', 'CLAUDE_CODE_ENTRYPOINT', 'CLAUDE_CODE_SSE_PORT'],
    proc: /^(claude|Claude)(\.exe)?$/i,
    roots: [path.join(HOME, '.claude'), path.join(HOME, '.config', 'claude')],
    markers: ['CLAUDE.md', '.claude'],
  },
  {
    id: 'cursor', name: 'Cursor', kind: 'ide',
    env: ['CURSOR_TRACE_ID', 'CURSOR_AGENT'],
    proc: /^(Cursor|cursor)(\.exe)?$/i,
    roots: [path.join(HOME, '.cursor'), path.join(HOME, 'AppData', 'Roaming', 'Cursor')],
    markers: ['.cursor', '.cursorrules'],
  },
  {
    id: 'vscode', name: 'VS Code', kind: 'ide',
    env: ['VSCODE_PID', 'VSCODE_IPC_HOOK', 'VSCODE_CWD'],
    proc: /^(Code|code)(\.exe)?$/i,
    roots: [path.join(HOME, '.vscode'), path.join(HOME, 'AppData', 'Roaming', 'Code')],
    markers: ['.vscode'],
  },
  {
    id: 'codex', name: 'Codex CLI', kind: 'agent-harness',
    env: ['CODEX_HOME', 'CODEX_SANDBOX', 'CODEX_THREAD_ID'],
    proc: /^(codex|Codex)(\.exe)?$/i,
    roots: [path.join(HOME, '.codex')],
    markers: ['AGENTS.md', '.codex'],
  },
  {
    id: 'gemini', name: 'Gemini CLI', kind: 'agent-harness',
    env: ['GEMINI_CLI', 'GEMINI_HOME'],
    proc: /^(gemini|Gemini)(\.exe)?$/i,
    roots: [path.join(HOME, '.gemini')],
    markers: ['.gemini', 'GEMINI.md'],
  },
  {
    id: 'windsurf', name: 'Windsurf', kind: 'ide',
    env: ['WINDSURF_SESSION'],
    proc: /^(Windsurf|windsurf)(\.exe)?$/i,
    roots: [path.join(HOME, '.windsurf'), path.join(HOME, 'AppData', 'Roaming', 'Windsurf')],
    markers: ['.windsurfrules'],
  },
  {
    id: 'dsh', name: 'DeepSeek Harness (dsh)', kind: 'agent-harness',
    env: ['DSH_SESSION', 'DSH_HOME', 'DSH_PROFILE', 'DSH_PROFILE_DIR', 'DSH_INSTALL_DIR', 'DSH_NODE_EXECUTABLE'],
    proc: /^(?:dsh|DeepSeek Harness|dsh-desktop-host)(?:\.exe)?$/i,
    roots: [path.join(HOME, '.dsh')],
    markers: ['.dsh'],
  },
];

function processChain(pid) {
  const script = [
    `$id=${Number(pid) || 0};`,
    `$n=0; while ($id -gt 0 -and $n -lt 14) {`,
    `  $p = Get-CimInstance Win32_Process -Filter "ProcessId=$id" -ErrorAction SilentlyContinue;`,
    `  if (-not $p) { break };`,
    `  [pscustomobject]@{ pid=$p.ProcessId; name=$p.Name; ppid=$p.ParentProcessId; cmd=$p.CommandLine } | ConvertTo-Json -Compress;`,
    `  $id=$p.ParentProcessId; $n++ }`,
  ].join(' ');
  const r = run('powershell.exe', ['-NoProfile', '-NonInteractive', '-Command', script], 7000);
  if (!r.ok) return [];
  return r.out.split(/\r?\n/).filter(Boolean).map((l) => safe(() => JSON.parse(l))).filter(Boolean);
}

function processList() {
  const script = `Get-Process | Where-Object { $_.ProcessName -match 'OpenCode|Code|Cursor|Windsurf|claude|codex|gemini|idea|pycharm|node|DeepSeek|dsh' } | Select-Object -First 40 ProcessName,Id | ConvertTo-Json -Compress`;
  const r = run('powershell.exe', ['-NoProfile', '-NonInteractive', '-Command', script], 6000);
  if (!r.ok) return [];
  const parsed = safe(() => JSON.parse(r.out), []);
  return Array.isArray(parsed) ? parsed : [parsed];
}

function fileInfo(p) {
  if (!existsSync(p) || !statSync(p).isFile()) return null;
  const st = statSync(p); const txt = readFileSync(p);
  return { path: p.replaceAll('\\', '/'), bytes: st.size, mtime: st.mtime.toISOString(), sha256: sha(txt) };
}

function agentsInfo() {
  const cands = [path.join(WORKSPACE_ROOT, 'AGENTS.md'), path.join(TALLER_ROOT, 'AGENTS.md'), path.join(WORKSPACE_ROOT, 'CLAUDE.md')];
  for (const p of cands) { const f = fileInfo(p); if (f) return { ...f, present: true }; }
  return { present: false, path: null, bytes: 0, sha256: null };
}

function handoffInfo() {
  const dir = path.join(WORKSPACE_ROOT, 'estado');
  const handoffs = existsSync(dir)
    ? readdirSync(dir).filter((f) => /^HANDOFF_.*\.json$/i.test(f)).map((f) => ({ f, p: path.join(dir, f), m: statSync(path.join(dir, f)).mtimeMs })).sort((a, b) => b.m - a.m)
    : [];
  const cierres = existsSync(dir)
    ? readdirSync(dir).filter((f) => /^CIERRE_.*\.md$/i.test(f)).map((f) => ({ f, p: path.join(dir, f), m: statSync(path.join(dir, f)).mtimeMs })).sort((a, b) => b.m - a.m)
    : [];
  if (handoffs.length) {
    const f = fileInfo(handoffs[0].p);
    return { ...f, present: true, vigente: true, kind: 'handoff' };
  }
  if (cierres.length) {
    const f = fileInfo(cierres[0].p);
    return { ...f, present: false, vigente: false, kind: 'cierre_anterior', note: 'hay cierre anterior, falta handoff de la fase actual' };
  }
  return { present: false, vigente: false, path: null, bytes: 0, sha256: null, kind: 'ninguno' };
}

function budgetInfo() {
  const p = path.join(TALLER_ROOT, '10_Frontend', 'harness.config.json');
  const j = readJson(p);
  if (!j) return { declared: false, path: p.replaceAll('\\', '/'), tokens: null };
  return { declared: true, path: p.replaceAll('\\', '/'), tokens: Number(j.context_budget_tokens) || null, owner: j.owner || null, note: j.note || null };
}

const CONFIG_CANDIDATES = {
  opencode: ['~/.config/opencode/opencode.json', '~/.config/opencode/opencode.jsonc'],
  'claude-code': ['~/.claude/settings.json', '~/.claude.json'],
  cursor: ['~/.cursor/mcp.json'],
  vscode: ['~/.vscode/settings.json'],
  codex: ['~/.codex/config.toml'],
  gemini: ['~/.gemini/settings.json'],
  windsurf: ['~/.windsurf/mcp.json'],
  dsh: ['~/.dsh/profiles/desktop/package.json', '~/.dsh/profiles/desktop/cordis.patch.yml'],
};

function configsFor(harnessId) {
  return (CONFIG_CANDIDATES[harnessId] || []).map((raw) => {
    const p = raw.startsWith('~') ? path.join(HOME, raw.slice(2)) : raw;
    return { path: p.replaceAll('\\', '/'), exists: existsSync(p), group: harnessId };
  });
}

function dshPlugins() {
  const profile = process.env.DSH_PROFILE || 'desktop';
  const dir = process.env.DSH_PROFILE_DIR || path.join(HOME, '.dsh', 'profiles', profile);
  const pkg = readJson(path.join(dir, 'package.json'));
  const bundles = (pkg?.dsh?.profile?.bundles || []).map(String);
  return { profile: dir.replaceAll('\\', '/'), bundles, count: bundles.length };
}

export function assessStabilizers({ agents, handoff, budget, context, configs = [], detected } = {}) {
  const alerts = [];
  if (!agents?.present) alerts.push({ code: 'AGENTS_AUSENTE', severity: 'alta', detail: 'no hay AGENTS.md en el workspace; la sesión arranca sin ley de proyecto' });
  if (!handoff?.vigente) alerts.push({ code: 'HANDOFF_AUSENTE', severity: 'alta', detail: 'no hay handoff de la fase actual; la sesión pierde el punto de retorno' });
  if (!budget?.declared) alerts.push({ code: 'PRESUPUESTO_NO_DECLARADO', severity: 'media', detail: 'no hay presupuesto de contexto declarado; el consumo no se puede juzgar' });
  else if (context?.tokens > budget.tokens) alerts.push({ code: 'PRESUPUESTO_EXCEDIDO', severity: 'alta', detail: `contexto ${context.tokens} > presupuesto ${budget.tokens} tokens` });
  const gruposOk = new Set(configs.filter((c) => c.exists).map((c) => c.group).filter(Boolean));
  for (const c of configs) {
    if (c.exists === false && c.declared !== false && !(c.group && gruposOk.has(c.group))) alerts.push({ code: 'CONFIG_DECLARADA_AUSENTE', severity: 'media', detail: `${c.path} declarada pero no existe en ${detected || 'el harness detectado'}` });
  }
  if (!detected) alerts.push({ code: 'HARNESS_NO_DETECTADO', severity: 'media', detail: 'no se pudo identificar el harness activo por entorno/proceso/config' });
  return { ok: alerts.length === 0, alerts, codes: alerts.map((a) => a.code) };
}

function mcpFromConfigs() {
  const found = [];
  const cands = [
    path.join(HOME, '.config', 'opencode', 'opencode.json'),
    path.join(HOME, '.config', 'opencode', 'opencode.jsonc'),
    path.join(HOME, '.claude.json'),
    path.join(HOME, '.claude', 'settings.json'),
    path.join(HOME, '.cursor', 'mcp.json'),
    path.join(WORKSPACE_ROOT, '.mcp.json'),
    path.join(WORKSPACE_ROOT, 'opencode.json'),
    path.join(WORKSPACE_ROOT, 'opencode.jsonc'),
  ];
  for (const p of cands) {
    if (!existsSync(p)) continue;
    const j = p.endsWith('.jsonc') ? readJsonc(p) : readJson(p);
    const m = j?.mcp || j?.mcpServers || j?.mcp_servers || null;
    if (m && typeof m === 'object') {
      for (const [name, cfg] of Object.entries(m)) {
        found.push({
          name, config: p.replaceAll('\\', '/'),
          command: cfg?.command || cfg?.url || null,
          type: cfg?.type || (cfg?.url ? 'http' : 'stdio'),
          enabled: cfg?.enabled !== false,
          contract: null, negative: null,
        });
      }
    }
  }
  const seen = new Set();
  return found.filter((x) => (seen.has(x.name) ? false : (seen.add(x.name), true)));
}

function skills() {
  const roots = [
    path.join(HOME, '.config', 'opencode', 'skills'),
    path.join(HOME, '.claude', 'skills'),
    path.join(HOME, '.agents', 'skills'),
    path.join(WORKSPACE_ROOT, '.opencode', 'skills'),
  ];
  const out = [];
  for (const root of roots) {
    if (!existsSync(root)) continue;
    for (const d of list(root)) {
      if (!d.dir) continue;
      const md = path.join(root, d.name, 'SKILL.md');
      if (existsSync(md)) {
        const txt = safe(() => readFileSync(md, 'utf8'), '');
        out.push({
          id: d.name, path: md.replaceAll('\\', '/'), sha256: sha(txt),
          title: (txt.match(/^#\s+(.+)$/m) || [])[1] || d.name,
          root: root.replaceAll('\\', '/'),
        });
      }
    }
  }
  return out;
}

function adapters() {
  const defs = [
    { id: 'node', label: 'Node.js', cmd: 'node', args: ['--version'], contract: 'binario del runtime; versión fijada por el host', negative: 'NO_EJECUTA_CODIGO_DE_RED', authorize: 'entorno' },
    { id: 'git', label: 'Git', cmd: 'git', args: ['--version'], contract: 'binario VCS; solo lectura de metadatos', negative: 'NO_WRITE_REPO', authorize: 'entorno' },
    { id: 'python', label: 'Python', cmd: 'python', args: ['--version'], contract: 'motor del SSoT; stdlib', negative: 'NO_INSTALA_PAQUETES', authorize: 'ADR-010' },
  ];
  return defs.map((d) => {
    const r = run(d.cmd, d.args, 4000);
    return {
      id: d.id, label: d.label, transport: 'cli', mcp_required: false,
      command: `${d.cmd} ${d.args.join(' ')}`,
      installed: r.ok, version: r.ok ? r.out.split(/\r?\n/)[0].slice(0, 120) : null,
      probe: { ok: r.ok, code: r.code ?? 0 },
      contract: d.contract, negative: d.negative, authorize: d.authorize,
      parse: 'stdout/text · primera línea',
    };
  });
}

export function detectHarness(force = false) {
  if (!force && cache && Date.now() - cache.at < TTL) return cache.value;
  const chain = processChain(process.pid);
  const procs = processList();
  const env = process.env;
  const mcps = mcpFromConfigs();
  const sk = skills();
  const ad = adapters();

  const envSignals = {};
  for (const [k, v] of Object.entries(env)) {
    if (/OPENCODE|CLAUDE|CURSOR|VSCODE|CODEX|GEMINI|WINDSURF|DSH|TERM_PROGRAM|SHELL|COMSPEC/i.test(k)) {
      envSignals[k] = /SESSION|PID|PORT|THREAD|TRACE/i.test(k) ? sha(String(v)).slice(0, 12) : String(v).slice(0, 120);
    }
  }

  const dshBundles = dshPlugins().bundles;
  const harnesses = HARNESSES.map((h) => {
    const envHit = h.env.filter((k) => !!env[k]);
    const procHit = procs.filter((p) => h.proc.test(String(p.ProcessName || '')));
    const chainHit = chain.filter((p) => h.proc.test(String(p.name || '')));
    const roots = h.roots.map((r) => ({ path: r.replaceAll('\\', '/'), exists: existsSync(r), entries: existsSync(r) ? list(r).length : 0 }));
    const markers = h.markers.map((m) => ({ marker: m, exists: existsSync(path.join(WORKSPACE_ROOT, m)) || existsSync(path.join(HOME, m)) }));
    const score = envHit.length * 3 + (chainHit.length ? 6 : 0) + Math.min(procHit.length, 1) + (roots.some((r) => r.exists) ? 1 : 0) + (markers.some((m) => m.exists) ? 1 : 0);
    const evidence = [
      ...envHit.map((k) => `env:${k}`),
      ...procHit.slice(0, 3).map((p) => `proc:${p.ProcessName}#${p.Id}`),
      ...chainHit.slice(0, 3).map((p) => `ppid:${p.name}#${p.pid}`),
      ...roots.filter((r) => r.exists).map((r) => `config:${r.path}`),
      ...markers.filter((m) => m.exists).map((m) => `marker:${m.marker}`),
      ...(h.id === 'dsh' && dshBundles.length ? [`bundles:${dshBundles.length}`] : []),
    ];
    return {
      id: h.id, name: h.name, kind: h.kind, score, confidence: Math.min(0.99, score / 6),
      installed: roots.some((r) => r.exists) || markers.some((m) => m.exists),
      used: envHit.length > 0 || procHit.length > 0 || chainHit.length > 0,
      env: envHit, roots, markers, evidence,
    };
  }).sort((a, b) => b.score - a.score || a.name.localeCompare(b.name));

  const detected = harnesses[0]?.score > 0 ? harnesses[0] : null;
  const agents = agentsInfo();
  const handoff = handoffInfo();
  const budget = budgetInfo();
  const contextTokens = Math.ceil(((agents.bytes || 0) + (handoff.bytes || 0)) / 4);
  const configs = detected ? configsFor(detected.id) : [];
  const stab = assessStabilizers({ agents, handoff, budget, context: { tokens: contextTokens, bytes: (agents.bytes || 0) + (handoff.bytes || 0) }, configs: configs.map((c) => ({ ...c, declared: true })), detected: detected?.id });
  const perHarness = harnesses.map((h) => {
    const token = h.id === 'opencode' ? 'opencode' : (h.id === 'claude-code' ? 'claude' : h.id);
    return {
      id: h.id, name: h.name, kind: h.kind, installed: h.installed, used: h.used,
      configs: configsFor(h.id),
      plugins: h.id === 'dsh' ? dshBundles : [],
      skills: sk.filter((s) => String(s.root).toLowerCase().includes(token)).map((s) => s.id),
      mcp: mcps.filter((m) => String(m.config).toLowerCase().includes(token)).map((m) => m.name),
      cli: ad.map((a) => ({ id: a.id, installed: a.installed, used: a.probe?.ok === true })),
      alerts: assessStabilizers({ agents, handoff, budget, context: { tokens: contextTokens }, configs: configsFor(h.id).map((c) => ({ ...c, declared: !!(h.installed || h.used) })), detected: h.id }).alerts,
    };
  });

  const value = {
    ok: true, detected, harnesses, env: envSignals,
    process_chain: chain.map((p) => ({ pid: p.pid, ppid: p.ppid, name: p.name, cmd: String(p.cmd || '').slice(0, 180) })),
    processes: procs.map((p) => ({ name: p.ProcessName, pid: p.Id })),
    mcp: mcps, skills: sk, adapters: ad,
    stabilizers: {
      agents, handoff, budget,
      context: { tokens: contextTokens, bytes: (agents.bytes || 0) + (handoff.bytes || 0) },
      alerts: stab.alerts, ok: stab.ok,
      configs: configs.map((c) => ({ ...c, declared: true })),
    },
    per_harness: perHarness,
    summary: {
      detected: detected?.name || 'no concluyente',
      confidence: detected?.confidence || 0,
      installed: harnesses.filter((h) => h.installed).map((h) => h.name),
      used: harnesses.filter((h) => h.used).map((h) => h.name),
      mcp: mcps.length, skills: sk.length, cli_adapters: ad.filter((a) => a.installed).length,
      dsh_plugins: dshBundles.length,
      alerts: stab.alerts.length,
      handoff: handoff.vigente ? 'vigente' : 'ausente',
      context_tokens: contextTokens,
      budget_tokens: budget.tokens,
    },
    at: new Date().toISOString(),
  };
  cache = { at: Date.now(), value };
  return value;
}
