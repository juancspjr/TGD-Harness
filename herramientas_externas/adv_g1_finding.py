# -*- coding: utf-8 -*-
"""ADV · registra en el sandbox el hallazgo test de #528 y re-valida."""
import hashlib, os, subprocess, sys
from pathlib import Path
S = Path(r"C:\Users\juancarlos\TGD\sandbox\ADV_fix")
os.chdir(S)
sys.path.insert(0, str(S / "01_Motor_SSoT"))
import tgd_audit as A
log = S / "04_Evidencia_Correcciones" / "BATTERY_C2_FIX_D2.log"
sha = hashlib.sha256(log.read_bytes()).hexdigest()
sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash", "ADV G1 sandbox: check 60")
A.registrar_hallazgo(sid, "TEST-ADV-CS528-SANDBOX", "test",
    "Bateria del fix ADV cubre el changeset #528 (check 60) en sandbox",
    "si el check 60 rompe el motor, la bateria debe fallar",
    "python -B -c 'import tgd_battery as B; B.pruebas_activas()' (sandbox ADV_fix)",
    sha, "REPRODUCIDO", antes={"log": "04_Evidencia_Correcciones/BATTERY_C2_FIX_D2.log"},
    despues={"check": "ADV-POR-CHANGESET"})
A.cerrar_sesion(sid, "VERDE")
print("finding sandbox:", sid)
r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario"],
                   cwd=str(S), capture_output=True, text=True, encoding="utf-8", errors="replace")
for i, l in enumerate((r.stdout or "").splitlines()):
    if l.startswith("[ROJO]") or l.startswith("VEREDICTO") or "ADV-POR-CHANGESET:" in l:
        print(l[:140])
