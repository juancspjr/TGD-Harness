# -*- coding: utf-8 -*-
"""OBJ 0b · ¿por qué _solicitar da token(0) si el broker crudo emite?
Se compara, en LA MISMA copia: estado de la ADR, broker crudo y el helper del fixture."""
import json, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "B2_DET"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()
# parchear f11c en esta copia (helper en la absorcion)
F = D / "01_Motor_SSoT" / "tgd_battery_f11c.py"
s = F.read_text(encoding="utf-8")
OLD = '    _spec(copia, "_p26_absorcion.json", obj=spec)'
NEW = ('    import tgd_spec_gob as _G\n'
       '    spec = _G.construir(copia, spec["motivo"], spec["operations"], ancla=True,\n'
       '                        id_tarea="P26-SEMBRAR", contract_sync=True,\n'
       '                        prueba={"log": "BATTERY_LOTE2_CS3.log", "bateria": "P26"})\n'
       '    _spec(copia, "_p26_absorcion.json", obj=spec)')
if "P26-SEMBRAR" not in s:
    F.write_text(s.replace(OLD, NEW, 1), encoding="utf-8")
code = r'''
import json, os, sqlite3, sys
sys.path.insert(0, os.path.join("01_Motor_SSoT"))
import tgd_battery_f11c as F
copia = os.getcwd()
F._sembrar_herramienta(copia)
x = sqlite3.connect("file:02_Base_Datos/tgd_core.db?mode=ro", uri=True)
adr = x.execute("SELECT id, estado FROM decisions WHERE id='ADR-P26'").fetchall()
cap = x.execute("SELECT COUNT(*) FROM contracts WHERE ruta_archivo LIKE '%mcp_grafos%'").fetchone()[0]
x.close()
c_raw, s_raw = F._broker(copia, "solicitar", "--herramienta", F.HERRAMIENTA,
                         "--comando", "regenerar vista", "--agente", "det")
c_fix, s_fix = F._solicitar(copia, agente="det")
print(json.dumps({"adr": adr, "contrato": cap,
                  "broker_crudo": {"exit": c_raw, "estado": s_raw.get("estado"), "token": bool(s_raw.get("token"))},
                  "helper_fixture": {"exit": c_fix, "estado": s_fix.get("estado"), "token": bool(s_fix.get("token")),
                                     "code": s_fix.get("code")}}, ensure_ascii=False))
'''
(D / "_det.py").write_text(code, encoding="utf-8")
r = subprocess.run([sys.executable, "-B", "_det.py"], cwd=str(D), capture_output=True, text=True,
                   encoding="utf-8", errors="replace", timeout=1800)
print((r.stdout or "").strip()[:600])
print((r.stderr or "")[-300:])
