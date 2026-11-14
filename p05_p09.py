# -*- coding: utf-8 -*-
"""P05/P09 · criterios vacuos (demostracion fallable) + conteo de sagas (2 metodos)."""
import sqlite3, json, shutil, re
from pathlib import Path

ROOT = Path(r"C:\Users\juancarlos\TGD")
TALLER = ROOT / "taller"
DB = TALLER / "02_Base_Datos" / "tgd_core.db"
EV5 = ROOT / "evidencias" / "P05"; EV5.mkdir(parents=True, exist_ok=True)
EV9 = ROOT / "evidencias" / "P09"; EV9.mkdir(parents=True, exist_ok=True)

def con(p=DB): 
    c = sqlite3.connect(f"file:{Path(p).as_posix()}?mode=ro", uri=True); c.row_factory = sqlite3.Row; return c

# ── P05: CRIT-066-1 re-derivado (hash_codigo vacio) — VERDE actual + ROJO armado ──
c = con()
q_new = "SELECT COUNT(*) FROM contracts WHERE hash_codigo IS NULL OR TRIM(hash_codigo)=''"
verde = c.execute(q_new).fetchone()[0]
# propuestas para el resto (ejecutabilidad + valor actual)
propuestas = {
 "CRIT-064-1-V2": "SELECT CASE WHEN COUNT(DISTINCT ruta) >= 16 THEN 0 ELSE 1 END FROM views",
 "CRIT-064-2-V2": "SELECT CASE WHEN COUNT(*) >= 6 THEN 0 ELSE 1 END FROM graph_derivations",
 "CRIT-065-1-V2": "SELECT CASE WHEN COUNT(*) >= 13 THEN 0 ELSE 1 END FROM jev_evaluations",
 "CRIT-066-2-V2": "SELECT CASE WHEN COUNT(*) >= 8 THEN 0 ELSE 1 END FROM criteria WHERE decision_id='ADR-066'",
 "CRIT-067-1-V2": "SELECT CASE WHEN COUNT(*) >= 3 THEN 0 ELSE 1 END FROM deliverables",
}
vals = {}
for k, q in propuestas.items():
    try: vals[k] = c.execute(q).fetchone()[0]
    except Exception as e: vals[k] = f"ERROR {e}"
c.close()
# ROJO armado en copia: hash_codigo vacio en 1 contrato
copy = ROOT / "sandbox" / "P05"
if copy.exists(): shutil.rmtree(copy)
shutil.copytree(TALLER, copy)
cc = sqlite3.connect(str(copy/"02_Base_Datos"/"tgd_core.db"))
cc.create_function("tgd_tx_valid", 1, lambda x: 1); cc.create_function("tgd_vista_ruta_valida", 1, lambda x: 1)
cc.execute("UPDATE contracts SET hash_codigo='' WHERE ruta_archivo='../01_Motor_SSoT/tgd_audit.py'")
cc.commit(); cc.close()
c2 = con(copy/"02_Base_Datos"/"tgd_core.db")
rojo = c2.execute(q_new).fetchone()[0]; c2.close()
f0_05 = {"criterio": "CRIT-066-1 re-derivado", "cotejo_nuevo": q_new,
         "verde_actual": verde, "rojo_armado": rojo, "fallable": verde == 0 and rojo > 0,
         "propuestas_resto": {k: {"cotejo": q, "valor_actual": vals[k]} for k, q in propuestas.items()}}
(EV5/"P05_criterios.json").write_text(json.dumps(f0_05, ensure_ascii=False, indent=1), encoding="utf-8")
print("P05 CRIT-066-1 verde:", verde, "| rojo armado:", rojo, "| fallable:", verde == 0 and rojo > 0)
print("P05 propuestas:", json.dumps(vals, ensure_ascii=False))

# ── P09: sagas por 2 metodos ──
c = con()
# metodo A: view_progreso (regex sobre fase declarada en tasks? o changesets)
# reproducimos el conteo por fase tal como aparece en view_progreso: changesets con fase en motivo
def contar_por_motivo(pref):
    rows = c.execute("SELECT COUNT(*) FROM changesets WHERE motivo LIKE ?", (pref + '%',)).fetchone()[0]
    return rows
# metodo B: GATE-PLAN cuenta eslabones con tarea anclada (changesets con changeset_id en tasks completadas)
sagas = ["F22-Q-V8", "F22-Q-V8.1", "F22-Q-V8.2", "F22-Q-V8.3", "F22-Q-V8.4", "F22-Q-V8.5", "F22-Q-V9"]
res9 = {}
for s in sagas:
    a = c.execute("SELECT COUNT(*) FROM changesets WHERE motivo LIKE ?", (s + ' %',)).fetchone()[0]
    b = c.execute("SELECT COUNT(DISTINCT c.id) FROM changesets c JOIN tasks t ON t.changeset_id=c.id WHERE t.fase=?", (s,)).fetchone()[0]
    res9[s] = {"por_motivo": a, "por_tarea_anclada": b}
c.close()
(EV9/"P09_sagas.json").write_text(json.dumps({"metodo_A": "changesets.motivo LIKE '<saga> %'", "metodo_B": "tasks.fase = '<saga>' (tarea anclada)", "resultado": res9}, ensure_ascii=False, indent=1), encoding="utf-8")
print("P09 sagas:", json.dumps(res9, ensure_ascii=False))
