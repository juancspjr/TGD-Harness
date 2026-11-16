# -*- coding: utf-8 -*-
"""CS3 · cierre: hallazgo #537, revalidar formas (hash vivo), publicar, validate x2."""
import hashlib, json, os, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
def run(a):
    r = subprocess.run(["python", "-B"] + a, cwd=str(T), capture_output=True, text=True,
                       timeout=2400, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")
log = T / "04_Evidencia_Correcciones" / "BATTERY_LOTE1_B1.log"
os.chdir(T); sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_audit as A
sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash", "LOTE-1 CS3: B1")
A.registrar_hallazgo(sid, "TEST-LOTE1-CS537", "test",
    "Bateria del LOTE-1 (74/95) cubre el changeset #537: B1 condicionalidad + ventana + seed",
    "si B1 rompe el motor o los checks previos, la bateria debe caer bajo 74/95",
    "pruebas_activas() en taller", hashlib.sha256(log.read_bytes()).hexdigest(),
    "REPRODUCIDO", antes={"log": "04_Evidencia_Correcciones/BATTERY_LOTE1_B1.log"})
A.cerrar_sesion(sid, "VERDE")
os.chdir(R)
print("finding #537 OK")
# revalidar las 3 formas (hash del modulo vivo)
c, o = run(["01_Motor_SSoT/tgd_pattern_arbiter.py", "--escanar"])
print("escanar:", c, o.strip().splitlines()[-1][:110] if o.strip() else "")
c, o = run(["01_Motor_SSoT/tgd_pattern_arbiter.py", "--revalidar"])
print("revalidar:", c, o.strip().splitlines()[-1][:110] if o.strip() else "")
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
    rojos = [r.get("code") for r in (d or {}).get("rojos", [])]
    print(f"VALIDATE{k}:", (d or {}).get("veredicto"), (d or {}).get("n_conformes"), "/", (d or {}).get("n_total"), rojos)
    if d and d.get("rojos"):
        for r in d["rojos"]:
            print("   ", r.get("code"), "|", r.get("detalle", "")[:220])
