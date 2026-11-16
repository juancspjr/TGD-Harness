# -*- coding: utf-8 -*-
"""N3 (ventana vacia) y N5 (criterio nuevo aplicado sin negativa) sobre el estado aplicado."""
import json, os, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "CAP05_APLICADO"
os.chdir(D); sys.path.insert(0, str(D / "01_Motor_SSoT"))
import tgd_common as C
import tgd_capability_check as K
def check(fn):
    conn = C.connect(readonly=True); cur = conn.cursor()
    try:
        cur.execute("BEGIN"); ok, det = fn(cur); cur.execute("COMMIT"); return ok, det
    finally: C.cerrar_lector(conn)
def sesion(f):
    conn = C.connect()
    try:
        C.abrir_sesion_escritura(conn); f(conn); C.cerrar_sesion_escritura(conn)
    finally:
        try: C.checkpoint_cerrado(conn)
        except Exception: pass
# N3 con ventana vacia
sesion(lambda c: c.execute("UPDATE capabilities SET gsh_prueba='0', ventana='' WHERE id='C02'"))
n3 = check(K.check_cap_03)
sesion(lambda c: c.execute("UPDATE capabilities SET gsh_prueba=(SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'), ventana='54 checks; 20 con denominador' WHERE id='C02'"))
# N5 criterio nuevo en changeset aplicado sin negativa
def f(conn):
    conn.execute("DELETE FROM changeset_spec WHERE changeset_id=9101")
    conn.execute("DELETE FROM changesets WHERE id=9101")
    conn.execute("INSERT INTO changesets (id, ts, motivo, state_hash_before, state_hash_after, cambios, estado, agente_id) "
                 "VALUES (9101,'2026-11-16','N5','x','x','0','aplicado','t')")
    conn.execute("INSERT INTO changeset_spec (changeset_id, spec_sha256, spec_json, ts) VALUES (9101,'x',?,'2026-11-16')",
                 (json.dumps({"operations": [{"op": "criteria_insert", "criteria": [{"code": "CRIT-N5"}]}]}),))
sesion(f)
n5 = check(K.check_cap_05)
sesion(lambda c: (c.execute("DELETE FROM changeset_spec WHERE changeset_id=9101"), c.execute("DELETE FROM changesets WHERE id=9101")))
os.chdir(R)
res = {"N3": {"expected": "ROJO", "ok": n3[0], "det": n3[1][:130], "armada": n3[0] is False},
       "N5": {"expected": "ROJO", "ok": n5[0], "det": n5[1][:170], "armada": n5[0] is False and "CRIT-N5" in n5[1]}}
(R / "estado" / "CAP05_N3N5.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
