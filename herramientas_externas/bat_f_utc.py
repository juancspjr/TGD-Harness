# -*- coding: utf-8 -*-
"""BAT-F · negativa del check 61: conversion naive a epoch debe dar ROJO y la limpia VERDE."""
import json, shutil, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
BASE = R / "sandbox" / "BAT_fix"

def estado(out, cid):
    ls = out.splitlines()
    for i, l in enumerate(ls):
        if l.startswith("[VERDE] " + cid) or l.startswith("[ROJO] " + cid):
            return l.split()[0].strip("[]"), (ls[i + 1].strip() if i + 1 < len(ls) else "")
    return "AUSENTE", ""

def val(D):
    r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario"],
                       cwd=str(D), capture_output=True, text=True, encoding="utf-8", errors="replace")
    return (r.stdout or "")

res = {"limpia": estado(val(BASE), "UTC-EXPLICITO")}
D = R / "sandbox" / "BAT_UTC"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(BASE, D)
p = D / "01_Motor_SSoT" / "tgd_common.py"
p.write_text(p.read_text(encoding="utf-8") + """

def _bat_utc_naive(ts):
    import datetime
    return datetime.datetime.fromisoformat(ts).timestamp()
""", encoding="utf-8")
res["naive"] = estado(val(D), "UTC-EXPLICITO")
res["veredicto"] = {"limpia_verde": res["limpia"][0] == "VERDE", "naive_rojo": res["naive"][0] == "ROJO"}
print(json.dumps(res, ensure_ascii=False, indent=1))
(R / "estado" / "BAT_F_UTC.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
