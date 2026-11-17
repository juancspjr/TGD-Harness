# -*- coding: utf-8 -*-
"""Evidencia O8/O9/O5: experimento contract_sync, detector 54 pre-#557 y 3 lecturas."""
import json, os, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
out = {}

# O8: P26.1 con contract_sync:True en el sandbox O6 (telemetria/broker ya corregidos)
D = R / "sandbox" / "O6"
code8 = ("import sys; sys.path.insert(0,'01_Motor_SSoT'); import tgd_battery_f11c as F; "
         "print(F._p26_1())")
r8 = subprocess.run([sys.executable, "-B", "-c", code8], cwd=str(D), capture_output=True,
                    text=True, encoding="utf-8", errors="replace", timeout=1800)
out["O8"] = {"exit": r8.returncode, "salida": (r8.stdout or "").strip()[-500:],
             "stderr": (r8.stderr or "")[-300:],
             "lectura": "sincronizar() recorre archivos_motor() (incluye mcp_grafos.py), "
                        "preserva generador='capability_declare' y solo borra contratos "
                        "cuyo archivo no esta en vivos; el retiro fallaba por el separador "
                        "de ruta en capability_retire (D5), no por contract_sync"}

# O9: check 54 sobre el codigo pre-#557 (copia)
D9 = R / "sandbox" / "O9_PRE"
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
for rel in ("01_Motor_SSoT/tgd_battery_f11c.py", "01_Motor_SSoT/tgd_telemetry.py",
            "01_Motor_SSoT/tgd_broker.py"):
    shutil.copy2(R / "custodia" / "backup_o6" / rel, D9 / rel)
code9 = ("import json,sys; sys.path.insert(0,'01_Motor_SSoT'); import tgd_common as C, "
         "tgd_check_54 as C54; c=C.connect(readonly=True); ok,det=C54.check_54(c); "
         "c.close(); print(json.dumps({'ok':ok,'detalle':det},ensure_ascii=False))")
r9 = subprocess.run([sys.executable, "-B", "-c", code9], cwd=str(D9), capture_output=True,
                    text=True, encoding="utf-8", errors="replace", timeout=1800)
out["O9"] = {"exit": r9.returncode, "salida": (r9.stdout or "").strip()[-800:],
             "stderr": (r9.stderr or "")[-300:],
             "lectura": "H9 busca '(grep|sed|chmod|tee|find)' — sha256sum no esta; "
                        "H3 solo coteja INTO/UPDATE — DELETE FROM contracts no esta"}

# O5: expresiones literales de acceso
src_amend = (T / "01_Motor_SSoT" / "tgd_amend.py").read_text(encoding="utf-8").splitlines()
def linea(n):
    return src_amend[n - 1].strip()
out["O5"] = {
    "dependency_add": {"rango": "187-190", "lectura": "d['origen'], d['destino'], d['tipo_arista']; "
                       "motivo NO se lee", "linea": linea(188) + " " + linea(189)},
    "criteria_insert": {"rango": "83-86", "lectura": "code/decision_id/criterion/severity/cotejo; "
                         "ventana NO se lee", "linea": linea(84)},
    "task_upsert": {"lectura": "t.get('criterio_completitud',''); criterio_completumul NO existe",
                    "linea": "UPDATE/INSERT de tasks usa criterio_completitud"},
}
(E / "O8_O9_O5_EVIDENCIA.json").write_text(json.dumps(out, ensure_ascii=False, indent=1),
                                          encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1)[:2500])
