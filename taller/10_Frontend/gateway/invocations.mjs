// TGD · gateway/invocations.mjs — parser read-only de invocaciones de skill/MCP.
// DEC-2: "usado" solo con evidencia estructurada (timestamp + sha de la línea).
// No instrumenta el harness: solo lee el log de sesión ya existente.
import { readdirSync, readFileSync, statSync } from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { createHash } from 'node:crypto';
import { WORKSPACE_ROOT } from './db.mjs';

const HOME = os.homedir();
const LOG_DIRS = [path.join(HOME, '.local', 'share', 'opencode', 'log'), path.join(HOME, '.config', 'opencode', 'log')];
const TAIL = 4 * 1024 * 1024;
let cache = { key: '', value: [] };

function sha(t) { return createHash('sha256').update(t).digest('hex'); }

function logFiles() {
  const out = [];
  for (const dir of LOG_DIRS) {
    try {
      for (const f of readdirSync(dir)) {
        if (!/\.jsonl$|\.log$/i.test(f)) continue;
        const p = path.join(dir, f);
        const st = statSync(p);
        out.push({ p, mtimeMs: st.mtimeMs, size: st.size });
      }
    } catch { /* sin directorio de log */ }
  }
  return out.sort((a, b) => b.mtimeMs - a.mtimeMs).slice(0, 3);
}

function tailText(p) {
  const buf = readFileSync(p);
  return buf.length > TAIL ? buf.subarray(buf.length - TAIL).toString('utf8') : buf.toString('utf8');
}

function structuredNames(obj) {
  const names = [];
  for (const k of ['skill', 'skillName', 'tool', 'toolName', 'mcpTool', 'name']) {
    if (typeof obj[k] === 'string') names.push(obj[k]);
  }
  if (obj.type === 'tool_use') {
    const m = String(obj.message?.content || obj.content || '');
    for (const found of m.matchAll(/(?:use_skill|skill|tool)["':\s]+([A-Za-z0-9_.-]{3,60})/g)) names.push(found[1]);
  }
  return names;
}

export function matchInvocationLine(line, names = []) {
  const wanted = new Set(names.map((n) => String(n).replace(/^(skill|mcp):/, '')));
  let obj = null;
  try { obj = JSON.parse(line); } catch { return null; } // prosa no cuenta
  const hit = structuredNames(obj).find((n) => wanted.has(n));
  if (!hit) return null;
  return {
    name: hit,
    at: obj.timestamp || obj.ts || obj.time || new Date().toISOString(),
    sha256: sha(line),
    actor: obj.actor || obj.agent || obj.who || (obj.type === 'tool_use' ? 'agente' : 'orquestación'),
    sample: String(line).slice(0, 180),
  };
}

export function parseInvocations(names = []) {
  const files = logFiles();
  const key = files.map((f) => `${f.p}:${f.mtimeMs}:${f.size}`).join('|');
  if (cache.key === key) return cache.value;
  const wanted = new Set(names.map((n) => String(n).replace(/^(skill|mcp):/, '')));
  const found = [];
  for (const f of files) {
    const text = tailText(f.p);
    const lines = text.split(/\r?\n/);
    for (const line of lines) {
      if (!line.trim() || wanted.size === 0) continue;
      const hit = matchInvocationLine(line, [...wanted]);
      if (!hit) continue;
      found.push({
        ...hit,
        file: path.relative(WORKSPACE_ROOT, f.p).replaceAll('\\', '/'),
      });
    }
  }
  const value = found.slice(-40).reverse();
  cache = { key, value };
  return value;
}

export function invocationFor(name, names = []) {
  const all = parseInvocations(names);
  return all.find((x) => x.name === name) || null;
}
