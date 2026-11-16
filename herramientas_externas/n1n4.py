# -*- coding: utf-8 -*-
"""N1-N5 re-corridas sobre el estado APLICADO (#549) en copia, con expected==fired."""
import json, shutil, sqlite3, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "CAP05_APLICADO"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()
import os
os.chdir(D); sys.path.insert(0, str(D / "01_Motor_SSoT"))
import tgd_common as C
import tgd_capability_check as K

def check(fn):
    conn = C.connect(readonly=True); cur = conn.cursor()
    try:
        cur.execute("BEGIN")
        ok, det = fn(cur)
        cur.execute("COMMIT")
        return ok, det
    finally:
        C.cerrar_lector(conn)

def sesion(f):
    conn = C.connect()
    try:
        C.abrir_sesion_escritura(conn); f(conn); C.cerrar_sesion_escritura(conn)
    finally:
        try: C.checkpoint_cerrado(conn)
        except Exception: pass

res = {}
# N1 · capacidad fantasma -> CAP-01
def n1():
    def f(conn):
        conn.execute("DELETE FROM capabilities WHERE id='C99'")
        conn.execute("INSERT INTO capabilities (id, nombre, estado) VALUES ('C99','fantasma','DECLARADA')")
    sesion(f)
    r = check(K.check_cap_01); sesion(lambda c: c.execute("DELETE FROM capabilities WHERE id='C99'"))
    return r
res["N1_CAP01"] = {"expected": "ROJO", **dict(zip(("ok", "det"), n1()))}
# N2 · COMPLETA sin EJECUTADO -> CAP-02
def n2():
    sesion(lambda c: c.execute("UPDATE capabilities SET estado='COMPLETA' WHERE id='C01'"))
    r = check(K.check_cap_02); sesion(lambda c: c.execute("UPDATE capabilities SET estado='SIN_JUEZ' WHERE id='C01'"))
    return r
res["N2_CAP02"] = {"expected": "ROJO", **dict(zip(("ok", "det"), n2()))}
# N3 · evidencia rancia sin ventana -> CAP-03
def n3():
    sesion(lambda c: c.execute("UPDATE capabilities SET gsh_prueba='0' WHERE id='C02'"))
    r = check(K.check_cap_03)
    sesion(lambda c: c.execute("UPDATE capabilities SET gsh_prueba=(SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH') WHERE id='C02'"))
    return r
res["N3_CAP03"] = {"expected": "ROJO", **dict(zip(("ok", "det"), n3()))}
# N4 · huerfana -> CAP-04
def n4():
    cid = ["C04"]
    def f(conn):
        conn.execute("DELETE FROM capability_modules WHERE capability_id='C04'")
        conn.execute("UPDATE capabilities SET elements_ref=NULL WHERE id='C04'")
    sesion(f)
    r = check(K.check_cap_04)
    # restaurar: re-insertar desde la copia base no es trivial; se deja y se re-copia para N5
    return r
res["N4_CAP04"] = {"expected": "ROJO", **dict(zip(("ok", "det"), n4()))}
res["veredicto"] = {"N1": res["N1_CAP01"]["ok"] is False, "N2": res["N2_CAP02"]["ok"] is False,
                    "N3": res["N3_CAP03"]["ok"] is False, "N4": res["N4_CAP04"]["ok"] is False}
os.chdir(R)
(R / "estado" / "CAP05_N1N4.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
for k in ("N1_CAP01", "N2_CAP02", "N3_CAP03", "N4_CAP04"):
    print(k, res[k].get("ok"), str(res[k].get("det"))[:110])
print("veredicto:", res["veredicto"])
