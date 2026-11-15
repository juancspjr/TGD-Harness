# -*- coding: utf-8 -*-
"""BAT-F · post-aplicacion: limpia VERDE y naive ROJO sobre copia del taller vivo."""
import json, os, shutil, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "BAT_UTC_POST"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)

def estado(out, cid):
    ls = out.splitlines()
    for i, l in enumerate(ls):
        if l.startswith("[VERDE] " + cid) or l.startswith("[ROJO] " + cid):
            return l.split()[0].strip("[]"), (ls[i + 1].strip() if i + 1 < len(ls) else "")
    return "AUSENTE", ""

def val(p):
    r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario"],
                       cwd=str(p), capture_output=True, text=True, encoding="utf-8", errors="replace")
    return (r.stdout or "")

res = {"limpia": estado(val(D), "UTC-EXPLICITO")}
p = D / "01_Motor_SSoT" / "tgd_common.py"
p.write_text(p.read_text(encoding="utf-8") + "\n\ndef _x(ts):\n    import datetime\n    return datetime.datetime.fromisoformat(ts).timestamp()\n", encoding="utf-8")
res["naive"] = estado(val(D), "UTC-EXPLICITO")
res["veredicto"] = {"limpia_verde": res["limpia"][0] == "VERDE", "naive_rojo": res["naive"][0] == "ROJO"}
print(json.dumps(res, ensure_ascii=False, indent=1))
(R / "estado" / "BAT_F_UTC_POST.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
