# -*- coding: utf-8 -*-
"""C1.6 · busqueda dirigida de negativas por check en baterias/logs."""
import re
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
PAT = ["CRIT-069", "check 54", "P24.2", "P24.3", "C5b", "NEW-03", "HIJO", "GATE-PLAN",
       "CERTEZA", "NEW-04", "ANTI-HARDCODEO", "OBS-2", "OBS-3", "CONN-DECLARED", "TASKS", "H02"]
files = sorted(T.rglob("tgd_battery*.py")) + [
    T/"04_Evidencia_Correcciones"/"tgd_logs_v7_5"/"11_pruebas_activas_v7_5.log",
    T/"04_Evidencia_Correcciones"/"tgd_logs_v7_5"/"03_ataques_cerrados_C5b_PROTOCOLO.log",
    T/"04_Evidencia_Correcciones"/"BATTERY_V86_LOTE.log",
]
for f in files:
    if not f.is_file(): continue
    txt = f.read_text(encoding="utf-8", errors="ignore")
    lines = txt.splitlines()
    for pat in PAT:
        hits = [(i+1, l.strip()) for i, l in enumerate(lines) if pat.lower() in l.lower()]
        if hits:
            print(f"### {f.relative_to(T)} :: {pat} ({len(hits)})")
            for i, l in hits[:3]:
                print(f"   {i}: {l[:180]}")
