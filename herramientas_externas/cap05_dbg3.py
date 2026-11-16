# -*- coding: utf-8 -*-
"""Debug 3: replicar el bucle y ver donde se salta."""
import json, os, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "CAP05"
sys.path.insert(0, str(D / "01_Motor_SSoT"))
os.chdir(D)
import tgd_common as C
conn = C.connect(readonly=True)
cur = conn.cursor()
v = cur.execute("SELECT value FROM ssot_meta WHERE key='CAPACIDADES_SIN_NEGATIVA_DESDE'").fetchone()
desde = int(str(v[0]).lstrip('#'))
print("desde:", desde)
aplicados = {r[0] for r in cur.execute("SELECT id FROM changesets WHERE estado='aplicado'")}
print("9002 aplicado:", 9002 in aplicados, "| total", len(aplicados))
previos = set()
for (sj,) in cur.execute("SELECT spec_json FROM changeset_spec WHERE changeset_id <= ?", (desde,)):
    try:
        sp = json.loads(sj)
    except Exception:
        continue
    for op in sp.get("operations", []):
        if isinstance(op, dict) and op.get("op") == "criteria_insert":
            for cr in op.get("criteria", []):
                if isinstance(cr, dict) and cr.get("code"):
                    previos.add(cr["code"])
print("previos:", len(previos), "| CRIT-FN en previos:", "CRIT-FN" in previos)
for cid, sj in cur.execute("SELECT changeset_id, spec_json FROM changeset_spec WHERE changeset_id > ?", (desde,)):
    if cid != 9002:
        continue
    sp = json.loads(sj)
    print("9002 ops:", sp.get("operations"))
    for op in sp.get("operations", []):
        print(" op:", op.get("op"))
        for cr in op.get("criteria", []):
            print("  code:", cr.get("code"), "| en previos:", cr.get("code") in previos,
                  "| est:", cur.execute("SELECT contraejemplo_estado FROM criteria WHERE code=?", (cr.get("code"),)).fetchone())
C.cerrar_lector(conn)
