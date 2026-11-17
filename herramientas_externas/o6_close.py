# -*- coding: utf-8 -*-
"""O6 · cierre: hallazgo del #557, publicacion canonica, validate x2."""
import hashlib, json, os, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
LOG = T / "04_Evidencia_Correcciones" / "BATTERY_O6.log"
sha_log = hashlib.sha256(LOG.read_bytes()).hexdigest()
sys.path.insert(0, str(T / "01_Motor_SSoT"))
os.chdir(T)
import tgd_audit as A

sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash",
                     "O6: 13 P26 de una causa + portabilidad D5 + registros O7")
A.registrar_hallazgo(
    sid, "TEST-O6-557", "test",
    "Bateria O6 (88/95) cubre el changeset #557: impacto P26 computado, reporte "
    "pared/excepcion y portabilidad D5",
    "si el impacto se fabrica o la portabilidad no cierra, los 13 P26 vuelven al setup",
    "pruebas_activas() en taller (88/95, 7 fallas preexistentes)", sha_log, "REPRODUCIDO",
    antes={"log": "04_Evidencia_Correcciones/BATTERY_O6.log"})
A.cerrar_sesion(sid, "VERDE")
print("hallazgo TEST-O6-557 registrado en", sid)
os.chdir(R)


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
(E / "O6_RESULTADO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1),
                                    encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
