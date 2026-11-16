# -*- coding: utf-8 -*-
"""Debug FN: la spec 9002 existe? el check la ve?"""
import json, os, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "CAP05"
sys.path.insert(0, str(D / "01_Motor_SSoT"))
os.chdir(D)
import tgd_common as C
conn = C.connect()
try:
    C.abrir_sesion_escritura(conn)
    conn.execute("DELETE FROM changeset_spec WHERE changeset_id=9002")
    conn.execute("DELETE FROM changesets WHERE id=9002")
    conn.execute("INSERT INTO changesets (id, ts, motivo, state_hash_before, state_hash_after, cambios, estado, agente_id) "
                 "VALUES (9002,'2026-11-16','dbg','x','x','0','aplicado','t')")
    conn.execute("INSERT INTO changeset_spec (changeset_id, spec_sha256, spec_json, ts) VALUES (9002,'x',?,'2026-11-16')",
                 (json.dumps({"operations": [{"op": "criteria_insert", "criteria": [{"code": "CRIT-FN"}]}]}),))
    C.cerrar_sesion_escritura(conn)
finally:
    try:
        C.checkpoint_cerrado(conn)
    except Exception:
        pass
c2 = C.connect(readonly=True)
print("spec 9002:", c2.execute("SELECT changeset_id, substr(spec_json,1,60) FROM changeset_spec WHERE changeset_id=9002").fetchall())
print("estado 9002:", c2.execute("SELECT estado FROM changesets WHERE id=9002").fetchone())
c2.close()
import tgd_capability_check as K
cur = C.connect(readonly=True).cursor()
cur.execute("BEGIN")
print("check:", K.check_cap_05(cur))
cur.execute("COMMIT")
