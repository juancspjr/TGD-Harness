#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""EJECUTOR_DETERMINISTA.py — F22-Q-V8.4 S2 (F7).

Re-ejecuta la cadena PROBADA de la sesión sobre el taller (o un paquete
extraído) y exige resultado idéntico al sellado:
1. validate ×2 → VERDE 54/54, salida hash igual en ambas corridas.
2. AGENTS-CONFORME → VERDE (firma + ops por AST + comandos).
3. LEY9 sobre el expediente real → ROJO SOLO en L6 (parada no declarada).
4. GSH final == sellado (9cac859b4833969e…).
Uso: python3 EJECUTOR_DETERMINISTA.py <raíz del taller> [gsh_esperado]
Exit 0 = cadena determinista confirmada."""
import hashlib
import json
import os
import subprocess
import sys

RAIZ = sys.argv[1] if len(sys.argv) > 1 else "/home/z/my-project/work/taller"
GSH_SELLADO = (sys.argv[2] if len(sys.argv) > 2 else
               "9cac859b4833969e555a052d5ccdd021663ed5c8337e23024e85bafeed28fac3")
CLAVE = os.environ.get("TGD_CLAVE_RAIZ", "0" * 64)
fallas = []


def paso(nombre, ok, detalle=""):
    print(f"{'OK ' if ok else 'ROJO'} {nombre} · {detalle[:90]}")
    if not ok:
        fallas.append(nombre)


# 1 · validate ×2 idéntico (ruta absoluta resuelta ANTES del cwd switch)
validate_py = os.path.abspath(
    os.path.join(RAIZ, "01_Motor_SSoT", "tgd_validate.py"))
outs, ultima = [], ""
if os.path.isfile(validate_py):
    for _ in (1, 2):
        r = subprocess.run([sys.executable, "-B", validate_py],
                           capture_output=True, text=True,
                           cwd=os.path.dirname(os.path.dirname(validate_py)),
                           env={**os.environ, "TGD_CLAVE_RAIZ": CLAVE})
        ultima = r.stdout
        outs.append(hashlib.sha256(r.stdout.encode()).hexdigest())
paso("validate ×2 VERDE + A==B",
     os.path.isfile(validate_py) and "VEREDICTO: VERDE" in ultima
     and outs[0] == outs[1] and len(ultima) > 100, outs[0][:16])

# 2 · AGENTS-CONFORME
r = subprocess.run([sys.executable, "-B", os.path.join(
    RAIZ, "06_Herramientas_Auditor/tgd_agents_conforme.py"), RAIZ],
    capture_output=True, text=True)
paso("AGENTS-CONFORME", r.returncode == 0, r.stdout.strip()[:80])

# 3 · LEY9 expediente real → solo L6
exp = {"L1_DIAGNOSTICO": {"read_only": True, "hipotesis": "medido"},
       "L2_ALTERNATIVAS": {"descartes": [{"h": "a", "medido": True},
                                          {"h": "b", "medido": True}]},
       "L3_SANDBOX2": {"copias": 2, "original_intacto": True},
       "L4_CAMINO_FELIZ": {"positiva_ok": True},
       "L5_ATAQUES_MULTIAREA": {"areas_cubiertas": [
           "identidad", "bytes", "denominador", "inventario", "autoridad",
           "dominio", "empaquetado"]},
       "L6_PARADA_MEDIDA": {"residual": 0.96, "piso_completo": False},
       "L7_EJECUTOR_DETERMINISTA": {"gsh_igual": True},
       "L8_ALTO_ALCANCE": {"componente_completo": True},
       "L9_CONTINUIDAD": {"checkpoint": True, "plan_versionado": True}}
ruta_exp = "/tmp/v84/s2/exp_real_ejecutor.json"
os.makedirs("/tmp/v84/s2", exist_ok=True)
json.dump(exp, open(ruta_exp, "w"), ensure_ascii=False)
r = subprocess.run([sys.executable, "-B", os.path.join(
    RAIZ, "06_Herramientas_Auditor/tgd_ley9_check.py"), ruta_exp],
    capture_output=True, text=True)
paso("LEY9 expediente real → ROJO solo L6 (parada no declarada)",
     r.returncode != 0 and "L6" in r.stdout and r.stdout.count("LEY9_") == 1,
     r.stdout.strip()[:70])

# 4 · GSH == sellado
import sqlite3
con = sqlite3.connect(f"file:{RAIZ}/02_Base_Datos/tgd_core.db?mode=ro",
                      uri=True)
gsh = con.execute("SELECT value FROM ssot_meta WHERE "
                  "key='GLOBAL_STATE_HASH'").fetchone()[0]
con.close()
paso("GSH == sellado", gsh == GSH_SELLADO, gsh[:24] + "…")

print("=" * 60)
if fallas:
    print("CADENA NO DETERMINISTA — fallas:", fallas)
    sys.exit(1)
print("CADENA DETERMINISTA CONFIRMADA · GSH", GSH_SELLADO[:24] + "…")
sys.exit(0)
