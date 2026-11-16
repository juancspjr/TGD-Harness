# -*- coding: utf-8 -*-
"""Reconciliacion PRUEBA-FRESCA: que tests difieren entre el vivo (74/95) y la copia del lote (70/95)."""
import re
from pathlib import Path

def fallas(p):
    t = Path(p).read_text(encoding="utf-8", errors="ignore")
    return set(re.findall(r"^\[FALLA\] (P\d+(?:\.\d+)?)", t, re.M)), t

vivo, tv = fallas(r"C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATTERY_INSTR.log")
copia, tc = fallas(r"C:\Users\juancarlos\TGD\sandbox\B1_FINAL\04_Evidencia_Correcciones\tgd_logs_v7_5\11_pruebas_activas_v7_5.log")
print("vivo:", len(vivo), "| copia:", len(copia))
print("nuevas en la copia:", sorted(copia - vivo))
print("corregidas en la copia:", sorted(vivo - copia))
import json
json.dump({"vivo": sorted(vivo), "copia": sorted(copia), "nuevas": sorted(copia - vivo),
           "corregidas": sorted(vivo - copia)},
          open(r"C:\Users\juancarlos\TGD\estado\B1F_BATTERY_DIFF.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
