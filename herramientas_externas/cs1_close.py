# -*- coding: utf-8 -*-
"""LOTE-2 · cierre CS1 (hallazgo + publicacion + validate) y evidencia CS2."""
import hashlib, json, os, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
def run(a):
    r = subprocess.run(["python", "-B"] + a, cwd=str(T), capture_output=True, text=True,
                       timeout=2400, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")
log = T / "04_Evidencia_Correcciones" / "BATTERY_LOTE2_CS1.log"
os.chdir(T); sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_audit as A
sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash", "LOTE-2 CS1: B5")
A.registrar_hallazgo(sid, "TEST-LOTE2-CS544", "test",
    "Bateria del LOTE-2 (74/95) cubre el changeset #544: detector B5 citar-vs-cablear",
    "si B5 rompe el motor, la bateria cae bajo 74/95",
    "pruebas_activas() en taller", hashlib.sha256(log.read_bytes()).hexdigest(),
    "REPRODUCIDO", antes={"log": "04_Evidencia_Correcciones/BATTERY_LOTE2_CS1.log"})
# CS2 · evidencia de la negativa estructural (sandbox, sin changeset vivo)
pn = json.loads((R / "estado" / "PAT_NEG_LADOS.json").read_text(encoding="utf-8"))
A.registrar_hallazgo(sid, "TEST-LOTE2-PATTERN-ESTRUCTURAL", "test",
    "Negativa estructural del PATTERN condicional (dos lados) en sandbox PAT_NEG",
    "una op que lee campos fuera de la forma debe dar PATTERN_STRUCTURAL_DIVERGENCE; la conforme pasa",
    "sandbox/PAT_NEG ._comparar (rojo=no_leidos campo_fantasma; verde=sin hallazgos)",
    hashlib.sha256(json.dumps(pn, sort_keys=True).encode()).hexdigest(), "REPRODUCIDO",
    antes={"log": "estado/PAT_NEG_LADOS.json"},
    despues={"rojo": pn["lado_rojo"]["fired"], "verde": pn["lado_verde"]["armado"]})
A.cerrar_sesion(sid, "VERDE")
os.chdir(R)
print("hallazgos CS1 y CS2 registrados")
for a in (["01_Motor_SSoT/tgd_generate_views.py"], ["01_Motor_SSoT/tgd_connections_index.py"],
          ["01_Motor_SSoT/tgd_generate_estado.py"],
          ["06_Herramientas_Auditor/tgd_agents_card.py", "--generar"],
          ["06_Herramientas_Auditor/tgd_agents_card.py", "--check", "stale", "--salir"],
          ["01_Motor_SSoT/tgd_manifest.py"]):
    c, o = run(a)
    print(a[0].split("/")[-1], c, "|", o.strip().splitlines()[-1][:70] if o.strip() else "")
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
print("C16/C17:", x.execute("SELECT id, estado, substr(evidencia,1,40) FROM capabilities WHERE id IN ('C16','C17')").fetchall())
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
