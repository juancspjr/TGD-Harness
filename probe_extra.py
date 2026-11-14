# -*- coding: utf-8 -*-
"""probe_extra.py — descubrimiento read-only fase 1 (workspace raiz, NO escribe en taller)."""
import sqlite3, json, os

DB = os.path.join("taller", "02_Base_Datos", "tgd_core.db")
c = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
c.row_factory = sqlite3.Row

def q(sql, args=()):
    return [dict(r) for r in c.execute(sql, args)]

for t in ("tasks", "debts", "decisions", "domain_literals", "domain_bindings"):
    cols = [r["name"] for r in q("PRAGMA table_info(%s)" % t)]
    print("COLS %s: %s" % (t, cols))

print("=== TAREAS pendiente (todas) ===")
for r in q("SELECT * FROM tasks WHERE estado='pendiente' ORDER BY id"):
    print(r)

print("=== DEUDAS por estado ===")
print(q("SELECT estado, COUNT(*) n FROM debts GROUP BY estado"))

print("=== DEUDAS abiertas (declarada/revisada), ultimas 15 ===")
for r in q("SELECT * FROM debts WHERE estado IN ('declarada','revisada') ORDER BY id DESC LIMIT 15"):
    print({k: str(v)[:80] for k, v in r.items()})

print("=== LEYES recientes (decisions ADR/PDR ultimas 15) ===")
for r in q("SELECT id, domain, estado, title, fecha FROM decisions ORDER BY id DESC LIMIT 15"):
    print({k: str(v)[:90] for k, v in r.items()})

print("=== PDR-001 existe? ===")
print([{k: str(v)[:60] for k, v in r.items()} for r in q("SELECT id, estado, title FROM decisions WHERE id LIKE 'PDR-001%'")])

print("=== DEUDAS con id LIKE 'R.%' o hallazgo LIKE '%R.%' ===")
for r in q("SELECT id, hallazgo, estado, motivo FROM debts WHERE id LIKE 'R.%' OR id LIKE 'R%' OR hallazgo LIKE '%R.%' OR hallazgo LIKE '%R1%' OR hallazgo LIKE '%R2%' OR hallazgo LIKE '%R3%' OR hallazgo LIKE '%R4%' OR hallazgo LIKE '%R5%' OR hallazgo LIKE '%R6%' OR hallazgo LIKE '%R7%'"):
    print({k: str(v)[:80] for k, v in r.items()})

print("=== TAREAS con objetivo LIKE '%R.1%'..'%R.7%' ===")
for r in q("SELECT id, estado, objetivo FROM tasks WHERE objetivo LIKE '%R.1%' OR objetivo LIKE '%R.2%' OR objetivo LIKE '%R.3%' OR objetivo LIKE '%R.4%' OR objetivo LIKE '%R.5%' OR objetivo LIKE '%R.6%' OR objetivo LIKE '%R.7%'"):
    print({k: str(v)[:100] for k, v in r.items()})

print("=== AUDIT_FINDINGS objetivos distintos (top 20) ===")
for r in q("SELECT DISTINCT objetivo FROM audit_findings ORDER BY objetivo DESC LIMIT 20"):
    print(r["objetivo"][:80])

print("=== CAPABILITIES extractor (domain_literals con CAP:) ===")
for r in q("SELECT clave, valor, estado FROM domain_literals WHERE clave LIKE 'CAP:%' ORDER BY clave"):
    print(r)

print("=== tabla domain_bindings (sample) ===")
for r in q("SELECT * FROM domain_bindings LIMIT 8"):
    print(r)
