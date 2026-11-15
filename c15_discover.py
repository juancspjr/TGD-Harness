# -*- coding: utf-8 -*-
"""C1.5 · descubrimiento para las 3 correcciones (read-only)."""
import json, sqlite3, re
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
c = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
c.row_factory = sqlite3.Row
print("=== ADR texts ===")
for aid in ("ADR-064", "ADR-065", "ADR-066", "ADR-067"):
    r = c.execute("SELECT title, decision_txt FROM decisions WHERE id=?", (aid,)).fetchone()
    print(f"--- {aid}: {r['title']}")
    print((r["decision_txt"] or "")[:900].replace("\n", " "))
    print()
print("=== C20 / C12 criterios (del mapa C1) ===")
d = json.loads((R/"estado"/"C1_CAPACIDADES.json").read_text(encoding="utf-8"))
for cap in ("C20", "C12", "C13"):
    t = next(x for x in d["top_down"] if x["id"] == cap)
    print(cap, "adrs:", t["adrs"], "| fallables:", t["n_fallables"], "| criterios:", t["criterios"])
print("=== EXTRACTOR en BD ===")
for tabla, col in (("system_patterns", "patron_id"), ("domain_bindings", "clave"), ("domain_literals", "literal"),
                   ("criteria", "code"), ("changesets", "motivo")):
    try:
        rows = [r[0] for r in c.execute(f"SELECT {col} FROM {tabla} WHERE {col} LIKE '%EXTRACTOR%' OR {col} LIKE '%extractor%'")]
        if rows: print(tabla, "->", rows[:6])
    except Exception as e:
        print(tabla, "ERR", e)
print("=== #499 ===")
r = c.execute("SELECT id, motivo FROM changesets WHERE id=499").fetchone()
print(dict(r))
print("=== jev_evaluations ===")
print(dict(c.execute("SELECT COUNT(*) n, MIN(ts) mn, MAX(ts) mx FROM jev_evaluations").fetchone()))
print("=== JEV_CALIBRACION ===")
for p in T.rglob("JEV_CALIBRACION.json"):
    print(p.relative_to(T), p.stat().st_size)
    print(p.read_text(encoding="utf-8", errors="ignore")[:600])
print("=== OBS-2 counts ===")
print("contracts:", c.execute("SELECT COUNT(*) FROM contracts").fetchone()[0])
print("aristas usa activas:", c.execute("SELECT COUNT(*) FROM dependencies WHERE tipo_arista='usa' AND COALESCE(estado,'active')='active'").fetchone()[0])
print("conexiones distintas en contracts:", c.execute("SELECT SUM(json_array_length(conexiones)) FROM contracts").fetchone()[0])
c.close()
