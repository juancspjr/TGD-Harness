# -*- coding: utf-8 -*-
"""probe_f16.py — reproduce las consultas exactas del check 38 PATTERN_CONFORMANCE (ro)."""
import sqlite3, os, json

DB = os.path.join("taller", "02_Base_Datos", "tgd_core.db")
c = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
c.row_factory = sqlite3.Row

def q(sql, args=()):
    return [dict(r) for r in c.execute(sql, args)]

print("FASE_16_PATTERNS_DESDE:", q("SELECT value FROM ssot_meta WHERE key='FASE_16_PATTERNS_DESDE'"))
print("formas (query exacta del check):", q(
    "SELECT COUNT(*) n FROM system_patterns WHERE estado='active' AND pattern_type='operation' AND operation_type IS NOT NULL"))
print("patterns por estado/pattern_type:", q(
    "SELECT estado, pattern_type, COUNT(*) n FROM system_patterns GROUP BY estado, pattern_type"))
print("operation_type NULLs:", q(
    "SELECT COUNT(*) n FROM system_patterns WHERE estado='active' AND pattern_type='operation' AND operation_type IS NULL"))

umbral = 0
r = q("SELECT value FROM ssot_meta WHERE key='FASE_16_PATTERNS_DESDE'")
if r:
    umbral = int(r[0]["value"])
    print("umbral =", umbral)
    print("changesets aplicados > umbral:", q(
        "SELECT COUNT(*) n FROM changesets WHERE estado='aplicado' AND id>?", (umbral,)))
    print("specs post-umbral (join):", q(
        "SELECT COUNT(*) n FROM changesets c JOIN changeset_spec s ON s.changeset_id=c.id WHERE c.estado='aplicado' AND c.id>?", (umbral,)))

# ops totales post-umbral (misma iteracion del check, unpacking de TUPLA)
n_ops = 0
for row in c.execute(
        "SELECT c.id, s.spec_json FROM changesets c JOIN changeset_spec s "
        "ON s.changeset_id=c.id WHERE c.estado='aplicado' AND c.id>? ORDER BY c.id",
        (umbral,)):
    cs_id, spec_s = row[0], row[1]
    try:
        spec = json.loads(spec_s)
    except ValueError:
        continue
    n_ops += 1  # (spec, 'spec')
    n_ops += sum(1 for op in spec.get("operations", []) if isinstance(op, dict))
print("n_ops (spec + operations) post-umbral CON iteracion correcta:", n_ops)
# cuantos de esos otype estan en mapa (formas)? mapa esta vacio → todos se saltan
print("-> como mapa de formas esta vacio (0), el check salta TODAS las unidades: n_ops real = 0")

# reglas semanticas ejecutables
n_reglas = 0
for rules_s in q("SELECT semantic_rules FROM system_patterns WHERE estado='active' AND pattern_type='operation' AND operation_type IS NOT NULL"):
    rs = rules_s["semantic_rules"]
    if not rs:
        continue
    try:
        reglas = json.loads(rs)
    except ValueError:
        continue
    if isinstance(reglas, list):
        n_reglas += sum(1 for x in reglas if isinstance(x, dict) and "regla" in x and "cotejo" in x)
print("reglas semanticas en formas activas:", n_reglas)

# disparadores: trg_ por prefijo real
names = [r2["name"] for r2 in q("SELECT name FROM sqlite_master WHERE type='trigger'")]
print("triggers total:", len(names))
print("trg_guard_*:", sum(1 for n in names if n.startswith("trg_guard_")))
print("trg_broker_*:", sum(1 for n in names if n.startswith("trg_broker_")))
print("trg_jev_*:", sum(1 for n in names if n.startswith("trg_jev_")))
print("otros:", [n for n in names if not n.startswith(("trg_guard_", "trg_broker_", "trg_jev_"))])
