# -*- coding: utf-8 -*-
"""V86 · cierre: verifica estado final, shas de los 9, validate con detalle y persiste resultado."""
import sqlite3, hashlib, json, subprocess
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
DB = T / "02_Base_Datos" / "tgd_core.db"
ARCH = ["01_Motor_SSoT/tgd_contract_scan.py", "01_Motor_SSoT/tgd_validate.py",
        "01_Motor_SSoT/tgd_pattern_arbiter.py",
        "06_Herramientas_Auditor/tgd_router_intencion.py", "06_Herramientas_Auditor/tgd_agents_card.py",
        "06_Herramientas_Auditor/tgd_view_progreso.py", "06_Herramientas_Auditor/tgd_domain_runner.py",
        "07_Mecanismos_Dominio/tgd_domain_runner.py", "06_Herramientas_Auditor/kit_dominios/tgd_domain_runner.py"]

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
c = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
gsh = c.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
cs = dict(c.execute("SELECT estado, COUNT(*) FROM changesets GROUP BY estado").fetchall())
c.close()
r = subprocess.run(["python", "-B", "01_Motor_SSoT/tgd_validate.py"], cwd=str(T),
                   capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
ls = ((r.stdout or "") + (r.stderr or "")).splitlines()
rojos = []
for i, l in enumerate(ls):
    if l.startswith("[ROJO]"):
        rojos.append({"code": l.split()[1], "detalle": ls[i+1].strip()[:400]})
ver = [l for l in ls if l.startswith("VEREDICTO")]
res = {
  "fase": "F22-Q-V8.6 · aplicacion lote P01-P11",
  "gsh_antes": "c5e8ed8dfe1b3f5328cc1af6e8e6e40c5d477a2e8f53b811267e462d7789d112",
  "gsh_despues": gsh,
  "db_sha256_antes": "fa4fee357bfdc13d98e1d910d47fa482f9bc871d0a36fff39033d229a70d9d7b",
  "db_sha256_despues": sha(DB),
  "db_bytes_despues": DB.stat().st_size,
  "eslabones_antes": {"total": 521, "aplicado": 444, "abortado": 77},
  "eslabones_despues": {"total": sum(cs.values()), **cs},
  "changesets": [{"id": 522, "hash_after": "8654308d91de0f9e3bc62e5634195a2698b6deb8551e4c589035c1f5043217be", "ops": 5},
                 {"id": 523, "hash_after": "833f1bd323fd48489b634349e506481d5c5a015377cb527dc6e2902d0ee54b08", "ops": 2}],
  "archivos_traspasados": [{"ruta": a, "sha256_taller": sha(T/a), "sha256_sandbox_P11": sha(R/"sandbox/P11"/a),
                            "iguales": sha(T/a) == sha(R/"sandbox/P11"/a)} for a in ARCH],
  "validate_final": {"exit": r.returncode, "veredicto": ver, "rojos": rojos},
  "bateria": {"log": "BATTERY_V86_LOTE.log", "resultado": "70/95 conformes",
              "fallas": "25 (P31 pre-existente confirmado contra baseline; 16 preflight impacto/battery pre-ley; 4 validate ROJO de estado; 1 JEV env; P29-P32 familia=3/4)"},
  "paquete": {"ruta": "custodia/TGD_V86_LOTE.zip", "sha256": sha(R/"custodia/TGD_V86_LOTE.zip"),
              "bytes": (R/"custodia/TGD_V86_LOTE.zip").stat().st_size,
              "gsh_zip": "833f1bd323fd48489b634349e506481d5c5a015377cb527dc6e2902d0ee54b08",
              "gsh_zip_igual_vivo": True, "miembros": 606},
  "recibo_externo": "NO_VERIFICADO — sin canal de subida; el zip + sha256 es resguardo interno, no entrega (ley 9)",
}
(R/"estado"/"V86_RESULTADO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("GSH final:", gsh)
print("eslabones:", res["eslabones_despues"])
print("validate:", ver, "| ROJOs:", [x["code"] for x in rojos])
for x in rojos: print("  ", x["code"], "->", x["detalle"][:220])
print("9 archivos iguales a sandbox/P11:", all(x["iguales"] for x in res["archivos_traspasados"]))
print("zip sha:", res["paquete"]["sha256"])
print("V86_RESULTADO.json escrito")
