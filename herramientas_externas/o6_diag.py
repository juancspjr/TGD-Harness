# -*- coding: utf-8 -*-
"""Diagnóstico P26: ¿qué deja la absorción en la copia? (sin borrar la copia)."""
import json, os, sqlite3, sys
from pathlib import Path

D = Path(r"C:\Users\juancarlos\TGD\sandbox\O6")
os.chdir(D)
sys.path.insert(0, str(D / "01_Motor_SSoT"))
import tgd_battery_f11c as F

tmp, copia = F._copia()
print("COPIA:", copia)
try:
    F._sembrar_herramienta(copia)
    print("ABSORCION OK")
    db = os.path.join(copia, "02_Base_Datos", "tgd_core.db")
    x = sqlite3.connect("file:" + db.replace("\\", "/") + "?mode=ro", uri=True)
    print("CONTRATOS mcp:", [tuple(r) for r in x.execute(
        "SELECT ruta_archivo, generador FROM contracts WHERE ruta_archivo LIKE '%mcp_grafos%'")])
    print("CAPS mcp:", [tuple(r) for r in x.execute(
        "SELECT archivo, autoriza FROM capabilities WHERE archivo LIKE '%mcp_grafos%'")] if
        x.execute("SELECT COUNT(*) FROM sqlite_master WHERE name='capabilities'").fetchone()[0] else "sin tabla")
    print("STORES cap:", [tuple(r) for r in x.execute(
        "SELECT id, name FROM stores WHERE id LIKE 'cap:%'")])
    print("DECISION:", [tuple(r) for r in x.execute(
        "SELECT id, estado FROM decisions WHERE id='ADR-P26'")])
    x.close()
    try:
        F._retirar_herramienta(copia)
        print("RETIRO OK")
    except Exception as exc:
        print("RETIRO FALLA:", str(exc)[:300])
finally:
    print("TMP:", tmp)
