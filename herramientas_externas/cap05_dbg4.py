# -*- coding: utf-8 -*-
"""O1 · la MISMA funcion, invocada y replicada, con el mismo cursor: comparar."""
import json, os, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "CAP05"
sys.path.insert(0, str(D / "01_Motor_SSoT"))
os.chdir(D)
import tgd_common as C
import tgd_capability_check as K

conn = C.connect(readonly=True)
cur = conn.cursor()
cur.execute("BEGIN")
ok, det = K.check_cap_05(cur)
cur.execute("COMMIT")
print("funcion:", ok, det[:160])

# replica literal con el mismo cur
cur.execute("BEGIN")
v = cur.execute("SELECT value FROM ssot_meta WHERE key='CAPACIDADES_SIN_NEGATIVA_DESDE'").fetchone()
desde = int(str(v[0]).lstrip('#'))
aplicados = {r[0] for r in cur.execute("SELECT id FROM changesets WHERE estado='aplicado'")}
row = cur.execute("SELECT changeset_id, spec_json FROM changeset_spec WHERE changeset_id=9002").fetchone()
print("9002 en aplicados:", 9002 in aplicados, "| fila:", bool(row))
code = json.loads(row[1])["operations"][0]["criteria"][0]["code"]
est = cur.execute("SELECT contraejemplo_estado FROM criteria WHERE code=?", (code,)).fetchone()
print("code:", code, "| est:", est, "| estado:", (est[0] if est else None), "| != EJECUTADO:",
      (est[0] if est else None) != "EJECUTADO")
cur.execute("COMMIT")
C.cerrar_lector(conn)
