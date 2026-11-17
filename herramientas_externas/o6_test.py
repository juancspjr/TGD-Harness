# -*- coding: utf-8 -*-
"""O6 · corre las 14 preguntas P26 en el sandbox y reporta expected/fired por pregunta."""
import json, os, sys, traceback
from pathlib import Path

D = Path(sys.argv[1]).resolve()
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
out = {"total": len(res), "conformes": sum(1 for v in res.values() if v["ok"]), "pruebas": res}
Path(r"C:\Users\juancarlos\TGD\estado\O6_P26_SANDBOX.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({"total": out["total"], "conformes": out["conformes"]}, ensure_ascii=False))
