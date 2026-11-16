# -*- coding: utf-8 -*-
"""DET · preflight + amend de la spec re-emitida (ADR-084/CRIT-084-1) + cierre."""
import hashlib, json, os, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
def run(a):
    r = subprocess.run(["python", "-B"] + a, cwd=str(T), capture_output=True, text=True,
                       timeout=2400, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")
spec = json.loads((R / "spec_det.json").read_text(encoding="utf-8"))
c, o = run(["01_Motor_SSoT/tgd_preflight.py", str(R / "spec_det.json")])
print("PREFLIGHT:", c, "|", o.strip().splitlines()[-1][:90] if o.strip() else "")
if c != 0:
    print(o[-800:]); raise SystemExit(1)
c, o = run(["01_Motor_SSoT/tgd_amend.py", str(R / "spec_det.json"), "--expect-hash", spec["expect_hash"]])
print("AMEND:", c, "|", o.strip().splitlines()[-1][:130] if o.strip() else "")
if c != 0:
    print(o[-800:]); raise SystemExit(1)
log = T / "04_Evidencia_Correcciones" / "BATTERY_DET.log"
os.chdir(T); sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_audit as A
sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash", "DET: aislamiento del observador")
A.registrar_hallazgo(sid, "TEST-DET-547", "test",
    "Bateria del lote DET (75/95) cubre el changeset #547: copia WAL-safe + guarda GSH",
    "si el copiador nuevo rompe la bateria, el conteo cae bajo 75/95",
    "pruebas_activas() en taller", hashlib.sha256(log.read_bytes()).hexdigest(),
    "REPRODUCIDO", antes={"log": "04_Evidencia_Correcciones/BATTERY_DET.log"})
A.cerrar_sesion(sid, "VERDE")
os.chdir(R)
print("hallazgo OK")
for a in (["01_Motor_SSoT/tgd_generate_views.py"], ["01_Motor_SSoT/tgd_connections_index.py"],
          ["01_Motor_SSoT/tgd_generate_estado.py"],
          ["06_Herramientas_Auditor/tgd_agents_card.py", "--generar"],
          ["06_Herramientas_Auditor/tgd_agents_card.py", "--check", "stale", "--salir"],
          ["01_Motor_SSoT/tgd_manifest.py"]):
    c, o = run(a)
    print(a[0].split("/")[-1], c, "|", o.strip().splitlines()[-1][:70] if o.strip() else "")
for k in (1, 2):
    c, o = run(["01_Motor_SSoT/tgd_validate.py", "--json", "--sin-diario"])
    d = None
    for line in reversed(o.splitlines()):
        if line.strip().startswith("{"):
            try:
                d = json.loads(line); break
            except Exception:
                pass
    print(f"VALIDATE{k}:", (d or {}).get("veredicto"), (d or {}).get("n_conformes"), "/", (d or {}).get("n_total"),
          [r.get("code") for r in (d or {}).get("rojos", [])])
