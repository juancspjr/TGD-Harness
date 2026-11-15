# -*- coding: utf-8 -*-
"""C2-D2 · deja el sandbox del fix en estado publicable (contratos + cierre) y corre la bateria."""
import subprocess, sys
from pathlib import Path

S = Path(r"C:\Users\juancarlos\TGD\sandbox\C2_fix_d2")
secuencia = [
    ["01_Motor_SSoT/tgd_contract_scan.py"],
    ["01_Motor_SSoT/tgd_generate_views.py"],
    ["01_Motor_SSoT/tgd_connections_index.py"],
    ["01_Motor_SSoT/tgd_generate_estado.py"],
    ["06_Herramientas_Auditor/tgd_agents_card.py", "--generar"],
    ["01_Motor_SSoT/tgd_manifest.py"],
]
for args in secuencia:
    r = subprocess.run([sys.executable, "-B"] + args, cwd=str(S), capture_output=True,
                       text=True, encoding="utf-8", errors="replace", timeout=1200)
    out = (r.stdout or "") + (r.stderr or "")
    print(args[0].split("/")[-1], "->", r.returncode, "|", out.strip().splitlines()[-1][:120] if out.strip() else "")
r = subprocess.run([sys.executable, "-B", "-c",
                    "import sys; sys.path.insert(0,'01_Motor_SSoT'); import tgd_battery as B; B.pruebas_activas()"],
                   cwd=str(S), capture_output=True, text=True, encoding="utf-8",
                   errors="replace", timeout=7200)
log = S / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log"
t = log.read_text(encoding="utf-8", errors="ignore").splitlines()
print("BATERIA:", t[-1] if t else "(sin log)", "| CONFORME:", sum(1 for l in t if "[CONFORME]" in l),
      "| FALLA:", sum(1 for l in t if "[FALLA]" in l))
