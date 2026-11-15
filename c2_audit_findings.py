# -*- coding: utf-8 -*-
"""C2-D2 · registra en el diario los hallazgos tipo 'test' de #525 y #526 (ADR-051 ii)."""
import hashlib, sys
from pathlib import Path

T = Path(r"C:\Users\juancarlos\TGD\taller")
sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_audit as A

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

E = T / "04_Evidencia_Correcciones"
log525 = E / "BATTERY_C2_LOTE.log"
log526 = E / "BATTERY_C2_FIX_D2.log"
for p in (log525, log526):
    if not p.is_file():
        raise SystemExit(f"ABORT: falta {p}")

sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash",
                     "C2 G3: cierre canonico del lote de capacidades y del fix D2 (vistas/manifest)")
print("sesion:", sid)

A.registrar_hallazgo(
    sid, "TEST-F22-Q-V8.5-CS525", "test",
    "Bateria P01-P95 sobre el estado del lote #525 (sandbox C2_lote): 69/95 conformes, 0 regresiones vs baseline 69/95",
    "si el lote C2 rompe el motor o los 54 checks previos, la bateria debe caer por debajo del baseline; 69/95 iguala el baseline y sube +1 en el lote",
    "python -B -c 'import tgd_battery as B; B.pruebas_activas()' (sandbox C2_lote, 2026-11-15 00:18)",
    sha(log525), "REPRODUCIDO",
    antes={"log": "04_Evidencia_Correcciones/BATTERY_C2_LOTE.log"},
    despues={"gsh_padre": "833f1bd323fd48489b634349e506481d5c5a015377cb527dc6e2902d0ee54b08",
             "cap": "CAP-01..05 VERDE", "bateria": "69/95 = baseline, 0 regresiones"})
print("finding 525 OK")

A.registrar_hallazgo(
    sid, "HALLAZGO-F22-Q-V8.5-PROOF-RANCIO", "hallazgo",
    "La prueba de bateria citada por #525 era un log PRE-LOTE (mtime 2026-11-13 16:05, 95/95) copiado con el arbol",
    "un battery_proof podia satisfacerse con un log ajeno al changeset: el check solo exige que exista y diga [CONFORME]",
    "cotejo de mtimes y sha256: BATTERY_C2_LOTE.log 4a188e31… bytes 25233 (13-nov) vs corrida del sandbox 6968b2c4… bytes 26124 (15-nov, 69/95)",
    sha(log525), "REPRODUCIDO",
    antes={"log": "04_Evidencia_Correcciones/BATTERY_C2_LOTE.log"},
    despues={"correccion": "se sustituye por la corrida real del sandbox; el log viejo se preserva en estado/C2_G3_EVIDENCIA/BATTERY_C2_LOTE_STALE.log",
             "deuda": "DEUDA-PROOF-FRESCURA"})
print("hallazgo proof rancio OK")


A.registrar_hallazgo(
    sid, "TEST-F22-Q-V8.5-CS526", "test",
    "Bateria C2_FIX_D2 (95/95 [CONFORME]) cubre el changeset #526: columnas explicitas de criteria en vistas/manifest",
    "el fallo D2 del cierre canonico (unpacking de 5 sobre 7 columnas) debe quedar cubierto por la bateria completa",
    "python -B 01_Motor_SSoT/tgd_battery.py (sandbox C2_fix_d2, previo al amend #526)",
    sha(log526), "REPRODUCIDO",
    antes={"log": "04_Evidencia_Correcciones/BATTERY_C2_FIX_D2.log"},
    despues={"fix": "tgd_generate_views.py: SELECT de columnas explicitas sobre criteria"})
print("finding 526 OK")

A.cerrar_sesion(sid, "VERDE")
print("sesion cerrada VERDE")
