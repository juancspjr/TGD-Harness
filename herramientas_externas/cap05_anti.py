# -*- coding: utf-8 -*-
"""ANTI-AMNISTIA real: criterio EXISTENTE sin contraejemplo (CRIT-083-1) citado por
un changeset ABORTADO -> ROJO."""
import json, os, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "CAP05"
sys.path.insert(0, str(D / "01_Motor_SSoT"))
os.chdir(D)
import tgd_common as C
import tgd_capability_check as K

def sesion(f):
    conn = C.connect()
    try:
        C.abrir_sesion_escritura(conn)
        f(conn)
        C.cerrar_sesion_escritura(conn)
    finally:
        try:
            C.checkpoint_cerrado(conn)
        except Exception:
            pass

def check():
    conn = C.connect(readonly=True)
    cur = conn.cursor()
    try:
        cur.execute("BEGIN")
        ok, det = K.check_cap_05(cur)
        cur.execute("COMMIT")
        return ok, det
    finally:
        C.cerrar_lector(conn)

def f(conn):
    conn.execute("DELETE FROM changeset_spec WHERE changeset_id=9004")
    conn.execute("DELETE FROM changesets WHERE id=9004")
    conn.execute("INSERT INTO changesets (id, ts, motivo, state_hash_before, state_hash_after, cambios, estado, agente_id) "
                 "VALUES (9004,'2026-11-16','abortado anti','x','x','0','abortado','t')")
    conn.execute("INSERT INTO changeset_spec (changeset_id, spec_sha256, spec_json, ts) VALUES (9004,'x',?,'2026-11-16')",
                 (json.dumps({"operations": [{"op": "criteria_insert", "criteria": [{"code": "CRIT-083-1"}]}]}),))
sesion(f)
ok, det = check()
print("ANTI real:", ok, det[:180])
print("CRIT-083-1 estado:", end=" ")
c2 = C.connect(readonly=True)
print(c2.execute("SELECT contraejemplo_estado FROM criteria WHERE code='CRIT-083-1'").fetchone())
C.cerrar_lector(c2)
sesion(lambda conn: (conn.execute("DELETE FROM changeset_spec WHERE changeset_id=9004"),
                     conn.execute("DELETE FROM changesets WHERE id=9004")))
os.chdir(R)
res = {"anti_real": {"expected": "ROJO", "ok": ok, "detalle": det[:200],
                     "armada": ok is False and "ANTI-AMNISTIA" in det}}
(R / "estado" / "CAP05_ANTI.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res["anti_real"], ensure_ascii=False, indent=1))
