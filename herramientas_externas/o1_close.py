# -*- coding: utf-8 -*-
"""O1 · cierre de un fixture: hallazgo, publicacion, validate x2."""
import hashlib, json, os, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
mod, proof_name, sesion = sys.argv[1], sys.argv[2], sys.argv[3]
LOG = T / "04_Evidencia_Correcciones" / proof_name
sha_log = hashlib.sha256(LOG.read_bytes()).hexdigest()
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
cid = x.execute("SELECT MAX(id) FROM changesets WHERE estado='aplicado'").fetchone()[0]
x.close()
sys.path.insert(0, str(T / "01_Motor_SSoT"))
os.chdir(T)
import tgd_audit as A
sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash",
                     f"O1: fixture {mod} reporta los rojos")
A.registrar_hallazgo(
    sid, f"TEST-O1-{mod}-{cid}", "test",
    f"Fixture {mod} cubre #{cid}: reporta el codigo de cada ROJO de su validate",
    "si el fixture sigue parseando solo el conteo, la causa D1-D5 no se puede nombrar",
    "o1_target.py (modulo)", sha_log, "REPRODUCIDO",
    antes={"log": f"04_Evidencia_Correcciones/{proof_name}"})
A.cerrar_sesion(sid, "VERDE")
print("hallazgo", f"TEST-O1-{mod}-{cid}", "registrado en", sid)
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
res = {"changeset": cid, "modulo": mod, "pasos": pasos,
       "validate1": validar(), "validate2": validar()}
(E / f"O1_{mod}_RESULTADO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1),
                                          encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
