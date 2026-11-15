# -*- coding: utf-8 -*-
"""BAT-JSON · G0b: los 41 sitios exactos (lineas con VEREDICTO/_linea_veredicto/_verde_total)."""
import json
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
M = R / "taller" / "01_Motor_SSoT"
sitios = []
for p in sorted(M.glob("tgd_battery*.py")):
    for n, l in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
        if ("VEREDICTO" in l) or ("_linea_veredicto" in l) or ("_verde_total" in l):
            s = l.strip()
            if s.startswith("#"):
                tipo = "comentario"
            elif "def " in s:
                tipo = "definicion de helper"
            elif "re.compile" in s:
                tipo = "regex de asercion"
            elif "split('VERDICTO:')" in s or 'split("VERDICTO:")' in s:
                tipo = "BUG split (token sin E)"
            elif "_verde_total(" in s and ("if " in s or "ok =" in s or "and " in s):
                tipo = "ASERCION (usa regex correcta)"
            elif "startswith(\"VEREDICTO" in s or "startswith('VEREDICTO" in s:
                tipo = "lectura de linea (helper)"
            elif "_linea_veredicto(" in s:
                tipo = "diagnostico (eco del veredicto)"
            else:
                tipo = "otro"
            sitios.append({"archivo": p.name, "linea": n, "tipo": tipo, "codigo": s[:120]})
print("sitios:", len(sitios))
from collections import Counter
c = Counter(s["tipo"] for s in sitios)
for k, v in c.items():
    print(f"{v:3d}  {k}")
aserc = [s for s in sitios if s["tipo"].startswith("ASERCION") or s["tipo"].startswith("BUG") or s["tipo"].startswith("regex")]
res = {"total": len(sitios), "por_tipo": dict(c),
       "deciden_pase": len(aserc),
       "sitios_que_deciden": aserc,
       "sitios": sitios,
       "hallazgo": ("de los 41, solo %d deciden si el test pasa; el resto diagnostica. El unico BUG confirmado "
                    "es f11b:260 (token sin E) y es de diagnostico, no de asercion: el aserto usa _verde_total "
                    "(regex correcta). aun asi el diagnostico mintio y oculto la causa." % len(aserc))}
(R / "estado" / "BAT_JSON_G0.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(res["hallazgo"])
