# -*- coding: utf-8 -*-
"""C1.5 · contraejemplos en sandbox: estado que viola el ADR pero pasa el cotejo V2."""
import sqlite3, shutil, subprocess, hashlib, json
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
OUT = R / "estado" / "C1_5_CONTRAEJEMPLOS"
OUT.mkdir(parents=True, exist_ok=True)
SQL = {
 "CRIT-064-1-V2": "SELECT CASE WHEN COUNT(DISTINCT ruta) >= 16 THEN 0 ELSE 1 END FROM views",
 "CRIT-064-2-V2": "SELECT CASE WHEN COUNT(*) >= 6 THEN 0 ELSE 1 END FROM graph_derivations",
 "CRIT-065-1-V2": "SELECT CASE WHEN COUNT(*) >= 13 THEN 0 ELSE 1 END FROM jev_evaluations",
 "CRIT-066-1-V2": "SELECT COUNT(*) FROM contracts WHERE hash_codigo IS NULL OR TRIM(hash_codigo)=''",
 "CRIT-067-1-V2": "SELECT CASE WHEN COUNT(*) >= 3 THEN 0 ELSE 1 END FROM deliverables",
}
def val(db, code):
    c = sqlite3.connect(f"file:{Path(db).as_posix()}?mode=ro", uri=True)
    try: return c.execute(SQL[code]).fetchone()[0]
    finally: c.close()

def fresh(name):
    d = R / "sandbox" / name
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(T, d)
    return d

def log(name, texto):
    (OUT / f"{name}.txt").write_text(texto, encoding="utf-8")
    print(f"--- {name} ---")
    print(texto[:900])

# CE1 · CRIT-065-1-V2: JEV roto + criterio VERDE
c = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
rows = c.execute("SELECT ts, estado_jev, score, modelo FROM jev_evaluations ORDER BY ts DESC LIMIT 13").fetchall()
max_ts = c.execute("SELECT MAX(ts) FROM jev_evaluations").fetchone()[0]
analog = c.execute("SELECT COUNT(*) FROM jev_evaluations WHERE estado_jev='jev_analogo_ok'").fetchone()[0]
c.close()
calib = list(T.rglob("JEV_CALIBRACION.json"))
t1 = (f"CE1 · CRIT-065-1-V2 (ADR-065: conectores JEV/broker con techo y 0 lectores de gate)\n"
      f"cotejo: {SQL['CRIT-065-1-V2']}\nvalor: {val(T/'02_Base_Datos'/'tgd_core.db', 'CRIT-065-1-V2')} (0 = PASA)\n"
      f"jev_evaluations: 13 filas, {analog} con estado_jev='jev_analogo_ok' (modo analogo, no endpoint real)\n"
      f"ultima evaluacion: {max_ts}\n"
      f"JEV_CALIBRACION.json: {'AUSENTE' if not calib else calib[0]}\n"
      f"PDR-041: jev_evaluations y broker_events = auditoria pura (0 lectores de gate)\n"
      f"tarjeta: endpoint JEV real 401/403 (declarado)\n"
      f"CONTRAEJEMPLO: JEV sin endpoint real y 0 lectores de gate; el cotejo pasa con 13 filas analogas.\n")
log("CE1_CRIT-065-1-V2", t1)

# CE2 · CRIT-064-1-V2: 16 rutas con una vista corrupta -> V2 pasa, H01 falla
d = fresh("C15_ce2")
v = d / "03_Documentacion_Vistas" / "TGD_07_SSoT_DB.md"
v.write_bytes(v.read_bytes() + b"\nCORRUPCION_CE2\n")
r = subprocess.run(["python", "-B", "01_Motor_SSoT/tgd_validate.py"], cwd=str(d),
                   capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
ls = ((r.stdout or "")+(r.stderr or "")).splitlines()
h01 = next((l.strip() for l in ls if l.startswith("[ROJO] H01")), "(H01 sin ROJO)")
h01d = ""
for i,l in enumerate(ls):
    if l.startswith("[ROJO] H01") or l.startswith("[VERDE] H01"):
        h01d = ls[i+1].strip()[:200]; break
t2 = (f"CE2 · CRIT-064-1-V2 (ADR-064: biyeccion 16=16=16)\n"
      f"cotejo: {SQL['CRIT-064-1-V2']}\nvalor en copia corrupta: {val(d/'02_Base_Datos'/'tgd_core.db', 'CRIT-064-1-V2')} (0 = PASA)\n"
      f"vista corrupta: 03_Documentacion_Vistas/TGD_07_SSoT_DB.md (+1 byte)\n"
      f"validate H01: {h01}\n  {h01d}\n"
      f"CONTRAEJEMPLO: el V2 cuenta 16 rutas en la BD y pasa; H01 (biyeccion disco) falla con la vista corrupta.\n")
log("CE2_CRIT-064-1-V2", t2)

# CE3 · CRIT-064-2-V2: 6 MMD con 1 borrado -> V2 pasa, H01/F01 falla
d = fresh("C15_ce3")
mmd = d / "03_Documentacion_Vistas" / "mermaid" / "nivel4_gobernanza.mmd"
mmd.unlink()
r = subprocess.run(["python", "-B", "01_Motor_SSoT/tgd_validate.py"], cwd=str(d),
                   capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
ls = ((r.stdout or "")+(r.stderr or "")).splitlines()
rojos = [l.strip() for l in ls if l.startswith("[ROJO]") and ("H01" in l or "F01" in l or "F02" in l)]
t3 = (f"CE3 · CRIT-064-2-V2 (ADR-064: los 6 MMD existen y se derivan por codigo)\n"
      f"cotejo: {SQL['CRIT-064-2-V2']}\nvalor en copia sin 1 MMD: {val(d/'02_Base_Datos'/'tgd_core.db', 'CRIT-064-2-V2')} (0 = PASA)\n"
      f"archivo borrado: 03_Documentacion_Vistas/mermaid/nivel4_gobernanza.mmd\n"
      f"validate ROJOs H01/F01/F02: {rojos[:3]}\n"
      f"CONTRAEJEMPLO: graph_derivations conserva 16 filas (>=6) y el V2 pasa; el MMD ya no existe en disco y H01/F01 lo delatan.\n")
log("CE3_CRIT-064-2-V2", t3)

# CE4 · CRIT-066-1-V2: hash no-AST -> V2 pasa, propiedad ast_sha256 violada
d = fresh("C15_ce4")
cc = sqlite3.connect(str(d / "02_Base_Datos" / "tgd_core.db"))
cc.create_function("tgd_tx_valid", 1, lambda x: 1)
cc.create_function("tgd_vista_ruta_valida", 1, lambda x: 1)
cc.execute("UPDATE contracts SET hash_codigo='x' WHERE ruta_archivo='../01_Motor_SSoT/tgd_audit.py'")
cc.commit(); cc.close()
import sys
sys.path.insert(0, str(d / "01_Motor_SSoT"))
import tgd_contract_scan as S
ast = S.ast_sha256(str(d / "01_Motor_SSoT" / "tgd_audit.py"))
t4 = (f"CE4 · CRIT-066-1-V2 (ADR-066: hash_codigo = ast_sha256 + proof gsh)\n"
      f"cotejo: {SQL['CRIT-066-1-V2']}\nvalor con hash 'x': {val(d/'02_Base_Datos'/'tgd_core.db', 'CRIT-066-1-V2')} (0 = PASA)\n"
      f"hash_codigo en copia: 'x' (no nulo)\nast_sha256 real de tgd_audit.py: {ast}\n"
      f"CONTRAEJEMPLO: 'x' no es ast_sha256 y el V2 pasa; la propiedad del ADR-066 no se verifica.\n")
log("CE4_CRIT-066-1-V2", t4)

# CE5 · CRIT-067-1-V2: 3 deliverables, 0 de los 5 manuales -> V2 pasa
c = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dels = [dict(zip(("id","nombre","sha256","gsh","changeset_id","ts"), r)) for r in c.execute("SELECT id, nombre, sha256, gsh, changeset_id, ts FROM deliverables")]
c.close()
manuales = {n: [str(p.relative_to(T)) for p in T.rglob("*") if n.lower() in p.name.lower()] for n in ("CARGA_IDEAS","VISION_HOLISTICA","EVASION","CUSTODIA","WINDOWS_11")}
t5 = (f"CE5 · CRIT-067-1-V2 (ADR-067: los 5 manuales viajan y prueban lo que ensenan)\n"
      f"cotejo: {SQL['CRIT-067-1-V2']}\nvalor: {val(T/'02_Base_Datos'/'tgd_core.db', 'CRIT-067-1-V2')} (0 = PASA)\n"
      f"deliverables: {len(dels)} filas ({[x['nombre'] for x in dels]})\n"
      f"manuales ADR-067 encontrados en taller: {manuales}\n"
      f"CONTRAEJEMPLO: el ADR exige 5 manuales y ninguno de los 5 existe; el V2 pasa con 3 zips historicos.\n")
log("CE5_CRIT-067-1-V2", t5)

print("\nContraejemplos escritos en", OUT)
