# -*- coding: utf-8 -*-
"""R1 · prompt derivado: cita las 3 fuentes del ecosistema con su sha."""
import hashlib, json, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def run(args, cwd=T):
    r = subprocess.run([sys.executable, "-B"] + args, cwd=str(cwd), capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=600)
    return (r.stdout or "") + (r.stderr or "")

mem = run(["01_Motor_SSoT/tgd_memory.py", "--pre", "../spec_borrador_batjson.json", "--confirmar-consulta"])
(E / "BAT_JSON_R1_MEMORY.json").write_text(mem.strip() or "{}", encoding="utf-8")
rou = run(["06_Herramientas_Auditor/tgd_router_intencion.py",
           "anadir salida json estable a tgd_validate sin cambiar la salida por defecto", "--json"])
(E / "BAT_JSON_R1_ROUTER.json").write_text(rou.strip() or "{}", encoding="utf-8")
agents = (T / "AGENTS.md").read_text(encoding="utf-8")
bloque = agents.split("<!-- BLOQUE_INVARIANTE_BEGIN")[0][:400]

try:
    m = json.loads(mem.splitlines()[0])
except Exception:
    m = {}
try:
    rt = json.loads(rou)
except Exception:
    rt = {}
res = {"memory": {"sha": sha(E / "BAT_JSON_R1_MEMORY.json"),
                  "estado": m.get("estado"), "n_patrones": m.get("n_patrones_activos"),
                  "top": [a.get("id") for a in (m.get("avisos") or [])],
                  "telemetria": m.get("telemetria")},
       "router": {"sha": sha(E / "BAT_JSON_R1_ROUTER.json"), "flujo": rt.get("flujo"),
                  "ops": rt.get("ops"), "checks": rt.get("checks_que_se_dispararan"),
                  "errores": [e[0] for e in (rt.get("errores_probables_y_escalon") or [])]},
       "agents": {"sha": sha(T / "AGENTS.md"), "bytes": len(agents), "bloque": bloque[:200]},
       "tasa_memoria": "21/447 eslabones (4.7%) antes; esta consulta la sube en +1"}
(E / "BAT_JSON_R1.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1)[:1200])
