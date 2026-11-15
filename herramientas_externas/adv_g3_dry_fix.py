# -*- coding: utf-8 -*-
"""ADV · corrige el hallazgo del ensayo (debe citar #528) y re-valida."""
import hashlib, os, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "ADV_dry"
os.chdir(D); sys.path.insert(0, str(D / "01_Motor_SSoT"))
import tgd_audit as A
log = D / "04_Evidencia_Correcciones" / "BATTERY_ADV_FIX.log"
sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash", "ADV dry: ensayo general (correccion)")
A.registrar_hallazgo(sid, "TEST-ADV-CS528-B", "test",
    "Ensayo general de G3 sobre copia: bateria ADV_FIX (74/95) cubre el changeset #528",
    "el check 60 exige hallazgo tipo test que cite el changeset",
    "python -B herramientas_externas/adv_g3_dry.py", hashlib.sha256(log.read_bytes()).hexdigest(),
    "REPRODUCIDO", antes={"log": "04_Evidencia_Correcciones/BATTERY_ADV_FIX.log"})
A.cerrar_sesion(sid, "VERDE")
os.chdir(R)
r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario"],
                   cwd=str(D), capture_output=True, text=True, encoding="utf-8", errors="replace")
for i, l in enumerate((r.stdout or "").splitlines()):
    if l.startswith(("[ROJO]", "VEREDICTO", "[VERDE] ADV-")):
        print(l[:130])
