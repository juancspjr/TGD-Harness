import ast, re, json
from pathlib import Path
from collections import defaultdict

BASE = Path(r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')

def fn_name_of(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return None

def parse_checks(path):
    """cid -> fn_name desde listas CHECKS / append / extend."""
    tree = ast.parse(path.read_text(encoding='utf-8'))
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'CHECKS' for t in node.targets):
            if isinstance(node.value, ast.List):
                for el in node.value.elts:
                    if isinstance(el, ast.Tuple) and len(el.elts) == 3 and isinstance(el.elts[0], ast.Constant):
                        fn = fn_name_of(el.elts[2])
                        if fn: out[el.elts[0].value] = fn
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ('append', 'extend'):
            for a in node.args:
                if isinstance(a, ast.Tuple) and len(a.elts) == 3 and isinstance(a.elts[0], ast.Constant):
                    fn = fn_name_of(a.elts[2])
                    if fn: out[a.elts[0].value] = fn
    return out

cid_by_fn = {}
for cid, fn in parse_checks(BASE / 'tgd_validate.py').items():
    cid_by_fn.setdefault(fn, cid)
for cid, fn in parse_checks(BASE / 'tgd_diagnostic_check.py').items():
    cid_by_fn.setdefault(fn, cid)
print('checks mapeados fn->cid:', len(cid_by_fn))

# definiciones de funciones del motor: nombre -> (archivo, segmento)
fn_def = {}
for p in BASE.glob('*.py'):
    src = p.read_text(encoding='utf-8', errors='ignore')
    try:
        tree = ast.parse(src)
    except SyntaxError:
        continue
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            seg = ast.get_source_segment(src, node) or ''
            fn_def.setdefault(node.name, (p.name, seg))

TOKEN = re.compile(r'\b[A-Z][A-Z0-9_]{2,}\b')
codes_by_cid = defaultdict(set)
for fn, cid in cid_by_fn.items():
    if fn in fn_def:
        for tok in TOKEN.findall(fn_def[fn][1]):
            codes_by_cid[cid].add(tok)
code_to_cids = defaultdict(set)
for cid, toks in codes_by_cid.items():
    for t in toks:
        code_to_cids[t].add(cid)

# mapa PRUEBA id -> (modulo, fn)
idmap = {}
battery_files = sorted(BASE.glob('tgd_battery*.py'))
modsrc = {}
for p in battery_files:
    if 'parallel' in p.name: continue
    src = p.read_text(encoding='utf-8', errors='ignore')
    modsrc[p.name] = src
    tree = ast.parse(src)
    seg_by_fn = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            seg_by_fn[node.name] = ast.get_source_segment(src, node) or ''
    for m in re.finditer(r'\("(P[0-9.]+)",\s*"(?:[^"\\]|\\.)*",\s*(_p[0-9a-z_]+)\)', src):
        idmap[m.group(1)] = (p.name, m.group(2), seg_by_fn.get(m.group(2), ''))

print('tests en PRUEBAS:', len(idmap))
rows = []
for pid in sorted(idmap, key=lambda x: [int(v) if v.isdigit() else v for v in x.split('.')]):
    mod, fn, seg = idmap[pid]
    if not seg:
        rows.append((pid, mod, fn, 'SIN_SEGMENTO', '', '')); continue
    n_val = seg.count('_validar(') + len(re.findall(r'correr\([^)]*tgd_validate', seg, re.S))
    toks = set(TOKEN.findall(seg))
    cand = set()
    for t in toks:
        if t in cid_by_fn.values():
            cand.add(t)
        cand |= code_to_cids.get(t, set())
    direct = set(re.findall(r'\[(?:ROJO|VERDE)\]\s*([A-Z0-9-]+)', seg))
    cand |= direct
    flags = []
    if re.search(r'\d+\s*/\s*\d+|VEREDICTO.{0,60}(71|70|72|69|68)|n_total|len\(.*CHECKS', seg):
        flags.append('CONTEO?')
    if 'not in' in seg and ('vs' in seg or 'salida' in seg or 'out' in seg):
        flags.append('NOTIN?')
    if 'VERDE total' in seg or 'VERDE TOTAL' in seg:
        flags.append('VERDETOTAL')
    rows.append((pid, mod, fn, n_val, ','.join(sorted(cand)), ','.join(flags)))

for r in rows:
    print(' | '.join(str(x) for x in r))
Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\mapa_solo.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding='utf-8')
print('escrito mapa_solo.json')
