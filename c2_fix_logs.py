# -*- coding: utf-8 -*-
"""C2 · corrige la prueba de bateria: el log citado por #525 era un log viejo (2026-11-13)
copiado con el arbol, no una corrida del lote. Se sustituye por la corrida real del sandbox."""
import hashlib, shutil
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
E = R / "taller" / "04_Evidencia_Correcciones"
EV = R / "estado" / "C2_G3_EVIDENCIA"

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

# 1 · preservar el log viejo como evidencia del hallazgo (no se borra historia)
viejo = E / "BATTERY_C2_LOTE.log"
shutil.copy2(viejo, EV / "BATTERY_C2_LOTE_STALE.log")
print("log viejo preservado:", sha(EV / "BATTERY_C2_LOTE_STALE.log"), "| bytes", viejo.stat().st_size)

# 2 · sustituir por la corrida REAL del sandbox del lote (69/95, 0 regresiones vs baseline 69/95)
real = R / "sandbox" / "C2_lote" / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log"
shutil.copy2(real, viejo)
print("log real #525:", sha(viejo), "| bytes", viejo.stat().st_size,
      "|", viejo.read_text(encoding='utf-8', errors='ignore').splitlines()[-1])

# 3 · corrida del fix (#526)
fix = R / "sandbox" / "C2_fix_d2" / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log"
dst = E / "BATTERY_C2_FIX_D2.log"
shutil.copy2(fix, dst)
print("log fix #526:", sha(dst), "| bytes", dst.stat().st_size,
      "|", dst.read_text(encoding='utf-8', errors='ignore').splitlines()[-1])
