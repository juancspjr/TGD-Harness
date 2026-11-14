# -*- coding: utf-8 -*-
"""probe_plan_v86.py — verificacion read-only de las cifras del PLAN F22-Q-V8.6 (workspace raiz)."""
import sqlite3, os, json

DB = os.path.join("taller", "02_Base_Datos", "tgd_core.db")
c = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
c.row_factory = sqlite3.Row

def q(sql, args=()):
    return [dict(r) for r in c.execute(sql, args)]

print("=== TRIGGERS sqlite reales (sqlite_master type=trigger) ===")
rows = q("SELECT name FROM sqlite_master WHERE type='trigger' ORDER BY name")
print("total:", len(rows))
pref = {}
for r in rows:
    p = r["name"].split("_")[0]
    pref[p] = pref.get(p, 0) + 1
print("por prefijo:", pref)

print("=== system_patterns: total y con disparador no vacio ===")
print(q("SELECT COUNT(*) n FROM system_patterns"))
print(q("SELECT COUNT(*) n FROM system_patterns WHERE disparador IS NOT NULL AND disparador != ''"))

print("=== .py por directorio (walk taller, sin 08_Hijo aparte) ===")
tree = {}
total = 0
for dp, dn, fn in os.walk("taller"):
    for f in fn:
        if f.endswith(".py"):
            total += 1
            rel = os.path.relpath(os.path.join(dp, f), "taller")
            d = os.path.dirname(rel).split(os.sep)[0] if os.path.dirname(rel) else "."
            if rel.startswith("08_Hijo"):
                d = "08_Hijo/**"
            tree[d] = tree.get(d, 0) + 1
print("total .py:", total)
for k in sorted(tree):
    print(" ", k, "=", tree[k])

print("=== .py con argparse invocable (flag add_argument) vs total ===")
import ast
inv = 0
for dp, dn, fn in os.walk("taller"):
    for f in fn:
        if not f.endswith(".py"):
            continue
        p = os.path.join(dp, f)
        try:
            src = open(p, encoding="utf-8", errors="ignore").read()
            tree_ = ast.parse(src)
            for node in ast.walk(tree_):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "add_argument":
                    inv += 1
                    break
        except SyntaxError:
            pass
print("con add_argument:", inv)

print("=== PATTERN_CONFORMANCE en audit_findings (ro) ===")
for r in q("SELECT finding_id, objetivo, veredicto FROM audit_findings WHERE objetivo LIKE '%PATTERN_CONFORMANCE%' OR objetivo LIKE '%PATTERN%CONFORM%' ORDER BY finding_id DESC LIMIT 10"):
    print(r["finding_id"], "|", str(r["objetivo"])[:90], "|", r["veredicto"])

print("=== changesets #499 (extractores) motivo ===")
for r in q("SELECT id, estado, motivo FROM changesets WHERE id=499"):
    print({k: str(v)[:200] for k, v in r.items()})
