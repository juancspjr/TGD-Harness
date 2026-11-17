# -*- coding: utf-8 -*-
"""O12 · cierre: hallazgo, publicacion canonica, validate x2."""
import hashlib, json, os, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
LOG = T / "04_Evidencia_Correcciones" / "BATTERY_O12.log"
sha_log = hashlib.sha256(LOG.read_bytes()).hexdigest()
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
cid = x.execute("SELECT MAX(id) FROM changesets WHERE estado='aplicado'").fetchone()[0]
x.close()
sys.path.insert(0, str(T / "01_Motor_SSoT"))
os.chdir(T)
import tgd_audit as A
sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash",
                     "O12: cobertura 54 H3 DELETE FROM + H9 sha256sum")
A.registrar_hallazgo(
    sid, f"TEST-O12-{cid}", "test",
    f"Battery O12 cubre #{cid}: el detector 54 ampliado da pre-#557=2 y vivo=0",
    "si H9 no lista sha256sum o H3 no cubre DELETE FROM, los dos defectos vuelven a ser "
    "invisibles (0 bloqueantes)",
    "pruebas_activas() en taller (91/95) + T3_POST_FIX", sha_log, "REPRODUCIDO",
    antes={"log": "04_Evidencia_Correcciones/BATTERY_O12.log"})
A.cerrar_sesion(sid, "VERDE")
print("hallazgo", f"TEST-O12-{cid}", "registrado en", sid)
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
(E / "O12_RESULTADO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1),
                                     encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
