# -*- coding: utf-8 -*-
"""O10A · cierre: hallazgo del changeset, publicacion canonica, validate x2."""
import hashlib, json, os, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
LOG = T / "04_Evidencia_Correcciones" / "BATTERY_O10A.log"
sha_log = hashlib.sha256(LOG.read_bytes()).hexdigest()
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
cid = x.execute("SELECT MAX(id) FROM changesets WHERE estado='aplicado'").fetchone()[0]
x.close()
sys.path.insert(0, str(T / "01_Motor_SSoT"))
os.chdir(T)
import tgd_audit as A
sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash",
                     "O10A: P23.12/P24.8 con impacto+proof y mutacion AST")
A.registrar_hallazgo(
    sid, f"TEST-O10A-{cid}", "test",
    f"Battery O10A cubre #{cid}: P23.12 y P24.8 llegan a su asercion; P24.8 rehusa drift AST",
    "si el impacto/proof falta, los dos vuelven al setup; si la mutacion es un comentario, "
    "el manifiesto firma y la negativa no esta armada",
    "pruebas_activas() en taller (90/95)", sha_log, "REPRODUCIDO",
    antes={"log": "04_Evidencia_Correcciones/BATTERY_O10A.log"})
A.cerrar_sesion(sid, "VERDE")
print("hallazgo", f"TEST-O10A-{cid}", "registrado en", sid)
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
res = {"changeset": cid, "pasos": pasos, "validate1": validar(), "validate2": validar()}
(E / "O10A_RESULTADO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1),
                                      encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
