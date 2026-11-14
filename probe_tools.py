# -*- coding: utf-8 -*-
# probe_tools.py — SOLO LECTURA. Inventario .py: flags (AST argparse), señales de escritura, referencias.
import os, ast, re, sys, json

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "taller")
DIRS = ["01_Motor_SSoT", "06_Herramientas_Auditor", "06_Herramientas_Auditor/kit_dominios", "07_Mecanismos_Dominio"]

def py_files():
    out = []
    for d in DIRS:
        dp = os.path.join(ROOT, d)
        if os.path.isdir(dp):
            for f in sorted(os.listdir(dp)):
                if f.endswith(".py"):
                    out.append((d, f, os.path.join(dp, f)))
    return out

def flags_of(src):
    """Extrae flags de argparse: parser.add_argument(...) — cadenas que empiezan con '-'."""
    fl = set()
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return fl, True
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "add_argument":
            for a in n.args:
                if isinstance(a, ast.Constant) and isinstance(a.value, str) and a.value.startswith("-"):
                    fl.add(a.value)
            for kw in n.keywords:
                if kw.arg in ("dest", "action", "choices", "nargs") and isinstance(kw.value, ast.Constant):
                    v = kw.value.value
                    if kw.arg == "action" and v in ("store_true", "store_false", "append", "count"):
                        fl.add(f"<action:{v}>")
                    elif kw.arg == "choices":
                        fl.add(f"<choices:{str(v)[:60]}>")
    return fl, False

WRITE_HINTS = [
    ("sqlite_rw", r'sqlite3\.connect\(', "excl", r'mode\s*=\s*[\'\"]ro'),
    ("open_w", r'open\([^)]*[\'\"][wa][b+]*[\'\"]', None, None),
    ("os_remove", r'os\.(remove|unlink|rename|replace)\(', "excl", None),
    ("shutil", r'shutil\.(copy|move|rmtree|copytree)\(', None, None),
    ("ddl_dml", r'EXECUTE\s+[\'\"](INSERT|UPDATE|DELETE|CREATE|DROP|ALTER|REPLACE)|\bexecutescript\(|\bexecute\(.*(INSERT|UPDATE|DELETE|CREATE|DROP|ALTER)', None, None),
    ("dump_write", r'\.dump\(|write_changes|checkpoint\(', None, None),
    ("pathlib_w", r'\.write_(text|bytes)\(', None, None),
]

def classify(src):
    sig = {}
    for name, pat, mode, excl in WRITE_HINTS:
        if excl:
            hits = []
            for m in re.finditer(pat, src):
                seg = src[m.start():m.start()+200]
                if not re.search(excl, seg, re.I):
                    hits.append(m.start())
            if hits:
                sig[name] = len(hits)
        else:
            n = len(re.findall(pat, src, re.I))
            if n:
                sig[name] = n
    return sig

def refs_count(name, files):
    n = 0
    stem = name[:-3]
    for p in files:
        if p == name:
            continue
        try:
            src = open(p, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        n += len(re.findall(r'\b' + re.escape(stem) + r'\b', src))
    return n

if __name__ == "__main__":
    texts = {}
    for dp, dn, fn in os.walk(ROOT):
        if "__pycache__" in dp:
            continue
        for f in fn:
            try:
                texts[os.path.join(dp, f)] = open(os.path.join(dp, f), encoding="utf-8", errors="ignore").read()
            except Exception:
                pass
    rows = []
    for d, f, p in py_files():
        src = texts.get(p, "")
        fl, synerr = flags_of(src)
        sig = classify(src)
        stem = f[:-3]
        rf = 0
        for q, txt in texts.items():
            if q == p:
                continue
            rf += txt.count(stem)
        rows.append((d + "/" + f, sorted(fl), sig, rf, synerr))
    for name, fl, sig, rf, synerr in rows:
        ro = "RO" if not sig else "RW?"
        print(f"{ro} | {name} | refs={rf} | flags={fl} | {sig} | synerr={synerr}")
