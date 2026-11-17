# -*- coding: utf-8 -*-
"""PASO 2 · cierre: publicacion canonica y validate x2."""
import json, os, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"


def run(args):
    r = subprocess.run([sys.executable, "-B"] + args, cwd=str(T), capture_output=True,
                       text=True, encoding="utf-8", errors="replace", timeout=2400)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def validar():
    c, o = run(["01_Motor_SSoT/tgd_validate.py", "--json", "--sin-diario"])
    d = None
    for line in reversed(o.splitlines()):
        if line.strip().startswith("{"):
            try:
                d = json.loads(line); break
            except Exception:
                pass
    return {"exit": c, "veredicto": (d or {}).get("veredicto"),
            "n_conformes": (d or {}).get("n_conformes"),
            "n_total": (d or {}).get("n_total"),
            "rojos": [r.get("code") for r in (d or {}).get("rojos", [])]}


pasos = []
for cmd in (["01_Motor_SSoT/tgd_generate_views.py"],
            ["01_Motor_SSoT/tgd_connections_index.py"],
            ["01_Motor_SSoT/tgd_generate_estado.py"],
            ["06_Herramientas_Auditor/tgd_agents_card.py", "--generar"],
            ["06_Herramientas_Auditor/tgd_agents_card.py", "--check", "stale", "--salir"],
            ["01_Motor_SSoT/tgd_manifest.py", "--publicar"]):
    c, o = run(cmd)
    pasos.append({"cmd": " ".join(cmd), "exit": c,
                  "tail": o.strip().splitlines()[-1][:120] if o.strip() else ""})
    if c != 0:
        break
res = {"pasos": pasos, "validate1": validar(), "validate2": validar()}
(E / "DEBTS_RESULTADO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1),
                                       encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
