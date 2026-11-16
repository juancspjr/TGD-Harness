# -*- coding: utf-8 -*-
"""LOTE-2 CS3 · cierre: hallazgo + publicacion + validate x2 + filas C05/C16/C17."""
import hashlib, json, os, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
def run(a):
    r = subprocess.run(["python", "-B"] + a, cwd=str(T), capture_output=True, text=True,
                       timeout=2400, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")
log = T / "04_Evidencia_Correcciones" / "BATTERY_LOTE2_CS3.log"
os.chdir(T); sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_audit as A
sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash", "LOTE-2 CS3: JEV")
A.registrar_hallazgo(sid, "TEST-LOTE2-CS545", "test",
    "Bateria del LOTE-2 (74/95) cubre el changeset #545: JEV config point (clave del entorno)",
    "si el config point rompe el motor, la bateria cae bajo 74/95",
    "pruebas_activas() en taller", hashlib.sha256(log.read_bytes()).hexdigest(),
    "REPRODUCIDO", antes={"log": "04_Evidencia_Correcciones/BATTERY_LOTE2_CS3.log"})
A.cerrar_sesion(sid, "VERDE")
os.chdir(R)
print("hallazgo #545 OK")
for a in (["01_Motor_SSoT/tgd_generate_views.py"], ["01_Motor_SSoT/tgd_connections_index.py"],
          ["01_Motor_SSoT/tgd_generate_estado.py"],
          ["06_Herramientas_Auditor/tgd_agents_card.py", "--generar"],
          ["06_Herramientas_Auditor/tgd_agents_card.py", "--check", "stale", "--salir"],
          ["01_Motor_SSoT/tgd_manifest.py"]):
    c, o = run(a)
    print(a[0].split("/")[-1], c, "|", o.strip().splitlines()[-1][:70] if o.strip() else "")
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
print("filas:", x.execute("SELECT id, estado, substr(evidencia,1,46) FROM capabilities WHERE id IN ('C05','C16','C17') ORDER BY id").fetchall())
x.close()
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
