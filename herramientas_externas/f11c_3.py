# -*- coding: utf-8 -*-
"""f11c · TERCER INTENTO (vivo): 14 preguntas P26 con expected/fired por pregunta."""
import json, os, sys
from pathlib import Path

D = Path(r"C:\Users\juancarlos\TGD\taller")
os.chdir(D)
sys.path.insert(0, str(D / "01_Motor_SSoT"))
import tgd_battery_f11c as F

res = {}
for pid, desc, fn in F.PRUEBAS_P26:
    try:
        ok, det = fn()
        res[pid] = {"ok": bool(ok), "detalle": str(det)[:500]}
    except Exception as exc:
        res[pid] = {"ok": False, "excepcion": f"{type(exc).__name__}: {str(exc)[:400]}"}
    print(pid, res[pid]["ok"], (res[pid].get("detalle") or res[pid].get("excepcion", ""))[:160])
out = {"intento": 3, "total": len(res), "conformes": sum(1 for v in res.values() if v["ok"]),
       "pruebas": res}
Path(r"C:\Users\juancarlos\TGD\estado\F11C_3.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({"total": out["total"], "conformes": out["conformes"]}, ensure_ascii=False))
