# -*- coding: utf-8 -*-
"""H-C · ¿qué valor se enlaza en 'desde'? Se observa el cursor (sin tocar el juez)."""
import json, os, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "CAP05"
sys.path.insert(0, str(D / "01_Motor_SSoT"))
os.chdir(D)
import tgd_common as C
import tgd_capability_check as K

class Espia:
    def __init__(self, cur):
        self._c = cur
        self.log = []
    def execute(self, sql, params=()):
        if True:
            self.log.append((sql.strip()[:80], params, [type(p).__name__ for p in params]))
        return self._c.execute(sql, params)
    def __getattr__(self, n):
        return getattr(self._c, n)

conn = C.connect(readonly=True)
cur = conn.cursor()
cur.execute("BEGIN")
e = Espia(cur)
ok, det = K.check_cap_05(e)
cur.execute("COMMIT")
print("FN:", ok, det[:150])
for sql, params, tipos in e.log:
    print(" SQL:", sql, "| params:", params, "| tipos:", tipos)
# los dos COUNT literales
conn2 = C.connect(readonly=True)
c2 = conn2.cursor()
print(">525:", c2.execute("SELECT COUNT(*) FROM changeset_spec WHERE changeset_id > 525").fetchone()[0])
print(">'#525':", c2.execute("SELECT COUNT(*) FROM changeset_spec WHERE changeset_id > '#525'").fetchone()[0])
print("<='#525':", c2.execute("SELECT COUNT(*) FROM changeset_spec WHERE changeset_id <= '#525'").fetchone()[0])
print("typeof(meta):", c2.execute("SELECT typeof(value), value FROM ssot_meta WHERE key='CAPACIDADES_SIN_NEGATIVA_DESDE'").fetchone())
C.cerrar_lector(conn); C.cerrar_lector(conn2)
