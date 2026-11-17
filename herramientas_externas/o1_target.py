# -*- coding: utf-8 -*-
"""O1 · proof dirigido: corre los tests de UN modulo de la familia y emite
[CONFORME]/[FALLA] con el detalle (que ahora nombra los rojos)."""
import os, sys
from pathlib import Path

T = Path(r"C:\Users\juancarlos\TGD\taller")
os.chdir(T)
sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_battery as B

mod = sys.argv[1]
n = 0
for pid, desc, fn in B.PRUEBAS:
    if getattr(fn, "__module__", "") != mod:
        continue
    n += 1
    try:
        ok, det = fn()
    except Exception as exc:
        ok, det = False, f"error de la prueba ({type(exc).__name__}: {exc})"
    print(f"[{'CONFORME' if ok else 'FALLA'}] {pid} · {desc}")
    print(f"          {str(det)[:500]}")
print(f"MODULO {mod}: {n} prueba(s)")
