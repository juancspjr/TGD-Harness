# Slice DSHDET: deteccion DSH incorporada sin degradar OpenCode + expand() acotado.
# Uso: python editar_dshdet.py <raiz_taller>   (sandbox o vivo; asserts)
import sys
from pathlib import Path
ROOT = Path(sys.argv[1])

def edit(rel, pairs):
    p = ROOT / rel
    t = p.read_text(encoding='utf-8')
    for o, n in pairs:
        assert t.count(o) == 1, (rel, o[:70], t.count(o))
        t = t.replace(o, n, 1)
    p.write_text(t, encoding='utf-8', newline='')
    print('edit ok:', rel, len(pairs))

edit('10_Frontend/gateway/harness.mjs', [
    ("env: ['DSH_SESSION', 'DSH_HOME'],",
     "env: ['DSH_SESSION', 'DSH_HOME', 'DSH_PROFILE', 'DSH_PROFILE_DIR', 'DSH_INSTALL_DIR', 'DSH_NODE_EXECUTABLE'],"),
    ("proc: /^(dsh|dsh\\.exe)$/i,",
     "proc: /^(?:dsh|DeepSeek Harness|dsh-desktop-host)(?:\\.exe)?$/i,"),
    ("id: 'dsh', name: 'dsh', kind: 'agent-harness',",
     "id: 'dsh', name: 'DeepSeek Harness (dsh)', kind: 'agent-harness',"),
    ("'OpenCode|Code|Cursor|Windsurf|claude|codex|gemini|idea|pycharm|node'",
     "'OpenCode|Code|Cursor|Windsurf|claude|codex|gemini|idea|pycharm|node|DeepSeek|dsh'"),
    ("dsh: ['~/.dsh/config.json'],",
     "dsh: ['~/.dsh/profiles/desktop/package.json', '~/.dsh/profiles/desktop/cordis.patch.yml'],"),
    ("const score = envHit.length * 3 + Math.min(procHit.length, 2) * 2 + (roots.some((r) => r.exists) ? 1 : 0) + (markers.some((m) => m.exists) ? 1 : 0);",
     "const score = envHit.length * 3 + (chainHit.length ? 6 : 0) + Math.min(procHit.length, 1) + (roots.some((r) => r.exists) ? 1 : 0) + (markers.some((m) => m.exists) ? 1 : 0);"),
    ("/OPENCODE|CLAUDE|CURSOR|VSCODE|CODEX|GEMINI|WINDSURF|TERM_PROGRAM|SHELL|COMSPEC/i",
     "/OPENCODE|CLAUDE|CURSOR|VSCODE|CODEX|GEMINI|WINDSURF|DSH|TERM_PROGRAM|SHELL|COMSPEC/i"),
])

edit('10_Frontend/adapters.json', [
    ('"name": "dsh",', '"name": "DeepSeek Harness (dsh)",'),
    ('"{home}/.dsh/**/*.log"',
     '"{home}/.dsh/*.log",\n        "{home}/.dsh/sessions/**/*.jsonl.zstd",\n        "{home}/.dsh/profiles/desktop/.plugin-manager/logs/**/*.log"'),
])

# expand(): una sola caminata acotada (profundidad 6, 3000 dirs, sin node_modules);
# el anterior reescaneaba el directorio base en cada recursion (medido: >50s en ~/.dsh).
NEW_EXPAND = '''function expand(pattern, root) {
  const norm = (p) => String(p).replaceAll('\\\\', '/');
  if (!/[*?]/.test(pattern)) return existsSync(pattern) && statSync(pattern).isFile() ? [pattern] : [];
  const np = norm(pattern);
  const esc = (c) => /[.+^${}()|[\\]\\\\]/.test(c) ? '\\\\' + c : c;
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

'''
p = ROOT / '10_Frontend/gateway/adapters.mjs'
t = p.read_text(encoding='utf-8')
a = t.index('function expand(')
b = t.index('export function collectLogSignals')
assert a >= 0 and b > a
p.write_text(t[:a] + NEW_EXPAND + t[b:], encoding='utf-8', newline='')
print('edit ok: 10_Frontend/gateway/adapters.mjs expand')
print('DSHDET edits ok')