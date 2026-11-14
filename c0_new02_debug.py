# -*- coding: utf-8 -*-
"""C0 · diagnostico: que ancla de NEW-02 difiere en C0_probe (read-only sobre la copia)."""
import sys, os, json
from pathlib import Path

COPY = Path(r"C:\Users\juancarlos\TGD\sandbox\C0_probe")
os.chdir(COPY)
sys.path.insert(0, str(COPY / "01_Motor_SSoT"))
import tgd_checks_v2 as chk

man = json.loads((COPY/"02_Base_Datos"/"STATE_MANIFEST.json").read_text(encoding="utf-8"))
a = man["anclajes"]
def diff(nombre, firmado, calculado):
    s = set(firmado) if isinstance(firmado, dict) else set(firmado)
    c = set(calculado) if isinstance(calculado, dict) else set(calculado)
    faltan = sorted(c - s); sobran = sorted(s - c)
    distintos = sorted(k for k in (set(firmado) & set(calculado)) if firmado[k] != calculado[k]) if isinstance(firmado, dict) else []
    print(f"--- {nombre}: firmado={len(firmado)} calculado={len(calculado)} | faltan={faltan[:5]} | sobran={sobran[:5]} | distintos={distintos[:5]}")

diff("evidencia", a["evidencia"]["archivos"], chk._hash_evidencia_estable())
diff("herramientas", a["herramientas"]["archivos"], chk._hash_herramientas())
diff("pliego", a["pliego"]["archivos"], chk._hash_pliego())
diff("vistas", a["vistas"], chk._hash_vistas_archivos())
print("contratos firmados:", len(a["contratos"]))
