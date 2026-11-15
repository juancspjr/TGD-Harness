# -*- coding: utf-8 -*-
"""C1.6 · los 16 checks con comparación: negativa demostrada o hueco."""
import sqlite3, json, re
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
A = ["H01", "H02", "NEW-01", "NEW-03", "NEW-04", "OBS-2", "OBS-3", "CONN-DECLARED",
     "HIJO-VERIFIED", "GATE-PLAN", "CERTEZA-SIN-NULL", "HONESTY", "ANTI-HARDCODEO",
     "PATTERN", "TASKS", "NEW-06"]
d = json.loads((E / "C0_ELEMENTOS.json").read_text(encoding="utf-8"))
linea = {x["cid"]: x["detalle"] for x in d["checks_gate"]}
c = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
c.row_factory = sqlite3.Row
print("=== defect_log ROJO por check (historico) ===")
rojos = {r["fallo_id"]: (r["n"], r["mx"]) for r in c.execute(
    "SELECT fallo_id, COUNT(*) n, MAX(ts) mx FROM defect_log WHERE estado='ROJO' GROUP BY fallo_id")}
for cid in A:
    print(f"  {cid:16s} ROJO={rojos.get(cid, (0,None))}")
print("\n=== aborts de changesets con el check ===")
for cid in A:
    rows = c.execute("SELECT id, motivo FROM changesets WHERE estado='abortado' AND motivo LIKE ?", (f"%{cid}%",)).fetchall()
    if rows: print(f"  {cid}: {[(r['id'], r['motivo'][:90]) for r in rows]}")
c.close()
print("\n=== menciones en baterias (fuentes .py) ===")
for f in sorted(T.rglob("tgd_battery*.py")):
    src = f.read_text(encoding="utf-8", errors="ignore")
    for cid in A:
        for m in re.finditer(re.escape(cid), src):
            # descripcion de la linea
            line = src.count("\n", 0, m.start()) + 1
            print(f"  {cid:16s} {f.name}:{line}  {src.splitlines()[line-1][:120]}")
print("\n=== menciones en logs de bateria ===")
logs = [E / "C0_VALIDATE.log", T / "04_Evidencia_Correcciones" / "BATTERY_V86_LOTE.log",
        T / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log"]
for lg in logs:
    if not lg.is_file(): continue
    txt = lg.read_text(encoding="utf-8", errors="ignore")
    for cid in A:
        hits = [l.strip() for l in txt.splitlines() if cid in l]
        if hits:
            print(f"  {lg.name} :: {cid} -> {hits[:2]}")
