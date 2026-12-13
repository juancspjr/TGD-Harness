# Slice PLUGINS: escanear bundles del perfil DSH en la deteccion y reflejarlos en la vista.
# Uso: python editar_plugins.py <raiz_taller>  (sandbox o vivo; asserts por anclas)
import sys
from pathlib import Path
ROOT = Path(sys.argv[1])

def edit(rel, pairs):
    p = ROOT / rel
    t = p.read_text(encoding='utf-8', newline='')
    for o, n in pairs:
        assert t.count(o) == 1, (rel, o[:70], t.count(o))
        t = t.replace(o, n, 1)
    p.write_text(t, encoding='utf-8', newline='')
    print('edit ok:', rel, len(pairs))

FN = '''function dshPlugins() {
  const profile = process.env.DSH_PROFILE || 'desktop';
  const dir = process.env.DSH_PROFILE_DIR || path.join(HOME, '.dsh', 'profiles', profile);
  const pkg = readJson(path.join(dir, 'package.json'));
  const bundles = (pkg?.dsh?.profile?.bundles || []).map(String);
  return { profile: dir.replaceAll('\\\\', '/'), bundles, count: bundles.length };
}

'''
edit('10_Frontend/gateway/harness.mjs', [
    ("export function assessStabilizers({", FN + "export function assessStabilizers({"),
    ("  const harnesses = HARNESSES.map((h) => {",
     "  const dshBundles = dshPlugins().bundles;\n  const harnesses = HARNESSES.map((h) => {"),
    ("      ...markers.filter((m) => m.exists).map((m) => `marker:${m.marker}`),\n    ];",
     "      ...markers.filter((m) => m.exists).map((m) => `marker:${m.marker}`),\n      ...(h.id === 'dsh' && dshBundles.length ? [`bundles:${dshBundles.length}`] : []),\n    ];"),
    ("      skills: sk.filter((s) => String(s.root).toLowerCase().includes(token)).map((s) => s.id),",
     "      plugins: h.id === 'dsh' ? dshBundles : [],\n      skills: sk.filter((s) => String(s.root).toLowerCase().includes(token)).map((s) => s.id),"),
    ("      mcp: mcps.length, skills: sk.length, cli_adapters: ad.filter((a) => a.installed).length,",
     "      mcp: mcps.length, skills: sk.length, cli_adapters: ad.filter((a) => a.installed).length,\n      dsh_plugins: dshBundles.length,"),
])

p = ROOT / '10_Frontend/ui/views/harness.mjs'
lines = p.read_text(encoding='utf-8', newline='').splitlines(keepends=True)
idx = [i for i, l in enumerate(lines) if 'dt>mcp</dt>' in l]
assert len(idx) == 1, idx
ins = '        ${x.plugins?.length ? `<dt>plugins</dt><dd>${x.plugins.map((p) => `<span class=\'badge green\'>${esc(p)}</span>`).join(\' \')}</dd>` : \'\'}' + chr(10)
lines.insert(idx[0] + 1, ins)
p.write_text(''.join(lines), encoding='utf-8', newline='')
print('edit ok: ui/views/harness.mjs plugins row')
print('PLUGINS edits ok')