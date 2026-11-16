# -*- coding: utf-8 -*-
"""O1/O2 · que sub-prueba de f15 falla, dos veces, y el WAL de origen en cada corrida."""
import json, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
sys.path.insert(0, str(R / "taller" / "01_Motor_SSoT"))
import os
os.chdir(R / "taller")
import tgd_battery_f15 as F
wal = Path(str(R / "taller" / "02_Base_Datos" / "tgd_core.db") + "-wal")
res = {}
for ronda in (1, 2):
    w0 = wal.stat().st_size if wal.exists() else 0
    res[f"ronda{ronda}"] = {"wal_antes": w0, "pruebas": {}}
    for pid, desc, fn in F.PRUEBAS_P28:
        try:
            ok, det = fn()
            res[f"ronda{ronda}"]["pruebas"][pid] = {"ok": bool(ok), "detalle": str(det)[:220]}
        except Exception as exc:
            res[f"ronda{ronda}"]["pruebas"][pid] = {"ok": False, "error": f"{type(exc).__name__}: {str(exc)[:180]}"}
    res[f"ronda{ronda}"]["wal_despues"] = wal.stat().st_size if wal.exists() else 0
os.chdir(R)
(R / "estado" / "F15_SUBPRUEBAS.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
for r in ("ronda1", "ronda2"):
    print(r, "WAL", res[r]["wal_antes"], "->", res[r]["wal_despues"])
    for pid, v in res[r]["pruebas"].items():
        print("  ", pid, v.get("ok"), (v.get("error") or v.get("detalle", ""))[:150])
