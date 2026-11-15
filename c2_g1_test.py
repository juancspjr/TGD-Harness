# -*- coding: utf-8 -*-
"""C2 · G1 test: positiva + 5 negativas armadas + limpia, con logs y sha256."""
import sqlite3, hashlib, sys, json
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
P = R / "sandbox" / "C2_probe"
OUT = R / "estado" / "C2_G1_EVIDENCIA"; OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(P / "06_Herramientas_Auditor"))
import tgd_capability_check as K

DB = P / "02_Base_Datos" / "tgd_core.db"
def rw():
    c = sqlite3.connect(str(DB)); c.create_function("tgd_tx_valid", 1, lambda x: 1)
    c.create_function("tgd_vista_ruta_valida", 1, lambda x: 1); return c
def ro():
    return sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
def gsh():
    c = ro(); v = c.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]; c.close(); return v
GSH = gsh()

def log(name, texto):
    p = OUT / f"{name}.txt"; p.write_text(texto, encoding="utf-8")
    h = hashlib.sha256(texto.encode()).hexdigest()
    print(f"--- {name} sha={h[:16]}")
    print("\n".join(texto.splitlines()[:8]))
    return h

res = {}
# positiva
c = ro(); pos = [K.check_cap_01(c.cursor()), K.check_cap_02(c.cursor()), K.check_cap_03(c.cursor()), K.check_cap_04(c.cursor())]; c.close()
pos5 = K.check_cap_05({"criteria": [{"code": "CRIT-064-1-V2", "contraejemplo_estado": "EJECUTADO"}]})
ok_pos = all(x[0] for x in pos) and pos5
res["positiva"] = {"ok": ok_pos, "checks": [{"ok": a, "detalle": b} for a, b in pos]}
log("00_positiva", json.dumps(res["positiva"], ensure_ascii=False, indent=1))

# N1 CAP-01: fantasma
c = rw(); c.execute("INSERT OR REPLACE INTO capabilities VALUES ('CAP:FANTASMA','fantasma',2,'ninguno','SIN_JUEZ','AUSENTE',NULL,?,'', 'negativa CAP-01', NULL)", (GSH,)); c.commit(); c.close()
c = ro(); r1 = K.check_cap_01(c.cursor()); c.close()
c = rw(); c.execute("DELETE FROM capabilities WHERE id='CAP:FANTASMA'"); c.commit(); c.close()
res["N1_CAP01"] = {"ok": (not r1[0]), "salida": r1[1]}
log("N1_CAP01_fantasma", json.dumps(res["N1_CAP01"], ensure_ascii=False, indent=1))

# N2 CAP-02: C04 COMPLETA sin ejecutado
c = rw(); c.execute("UPDATE capabilities SET estado='COMPLETA' WHERE id='C04'"); c.commit(); c.close()
c = ro(); r2 = K.check_cap_02(c.cursor()); c.close()
c = rw(); c.execute("UPDATE capabilities SET estado='PARCIAL' WHERE id='C04'"); c.commit(); c.close()
res["N2_CAP02"] = {"ok": (not r2[0]), "salida": r2[1]}
log("N2_CAP02_completa_sin_ejecutado", json.dumps(res["N2_CAP02"], ensure_ascii=False, indent=1))

# N3 CAP-03: GSH viejo sin ventana (C11)
c = ro(); orig = c.execute("SELECT gsh_prueba, ventana FROM capabilities WHERE id='C11'").fetchone(); c.close()
c = rw(); c.execute("UPDATE capabilities SET gsh_prueba='c5e8ed8dfe1b3f5328cc1af6e8e6e40c5d477a2e8f53b811267e462d7789d112', ventana='' WHERE id='C11'"); c.commit(); c.close()
c = ro(); r3 = K.check_cap_03(c.cursor()); c.close()
c = rw(); c.execute("UPDATE capabilities SET gsh_prueba=?, ventana=? WHERE id='C11'", orig); c.commit(); c.close()
res["N3_CAP03"] = {"ok": (not r3[0]), "salida": r3[1]}
log("N3_CAP03_evidencia_vieja", json.dumps(res["N3_CAP03"], ensure_ascii=False, indent=1))

# N4 CAP-04: huerfana no declarada
c = rw(); c.execute("INSERT OR REPLACE INTO capabilities VALUES ('CAP:HUERFANA','huerfana',4,'ninguno','SIN_JUEZ','AUSENTE',NULL,?,'', 'negativa CAP-04', NULL)", (GSH,)); c.commit(); c.close()
c = ro(); r4 = K.check_cap_04(c.cursor()); c.close()
c = rw(); c.execute("DELETE FROM capabilities WHERE id='CAP:HUERFANA'"); c.commit(); c.close()
res["N4_CAP04"] = {"ok": (not r4[0]), "salida": r4[1]}
log("N4_CAP04_huerfana", json.dumps(res["N4_CAP04"], ensure_ascii=False, indent=1))

# N5 CAP-05: criteria_insert con plantilla
try:
    K.check_cap_05({"criteria": [{"code": "CRIT-064-1-V2", "contraejemplo_estado": "PLANTILLA_NO_EJECUTADA"}]})
    r5 = (False, "no aborto")
except RuntimeError as e:
    r5 = (True, str(e))
res["N5_CAP05"] = {"ok": r5[0], "salida": r5[1]}
log("N5_CAP05_plantilla", json.dumps(res["N5_CAP05"], ensure_ascii=False, indent=1))

# limpia
c = ro(); limp = [K.check_cap_01(c.cursor()), K.check_cap_02(c.cursor()), K.check_cap_03(c.cursor()), K.check_cap_04(c.cursor())]; c.close()
limp5 = K.check_cap_05({"criteria": [{"code": "CRIT-064-1-V2", "contraejemplo_estado": "EJECUTADO"}]})
res["limpia"] = {"ok": all(x[0] for x in limp) and limp5, "checks": [{"ok": a, "detalle": b} for a, b in limp]}
log("99_limpia", json.dumps(res["limpia"], ensure_ascii=False, indent=1))

res["veredicto"] = "VERDE" if (ok_pos and all(res[k]["ok"] for k in ("N1_CAP01","N2_CAP02","N3_CAP03","N4_CAP04","N5_CAP05")) and res["limpia"]["ok"]) else "ROJO"
(R / "estado" / "C2_G1_RESULTADO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("VEREDICTO G1:", res["veredicto"])
