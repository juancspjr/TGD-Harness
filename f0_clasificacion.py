# -*- coding: utf-8 -*-
"""F0-03 — clasificación POR COMPORTAMIENTO read-only vs escribe-anclado.
Corre cada flag candidato-read-only en la COPIA (sandbox/f0_probe) y compara
el árbol antes/después (sha256 de cada archivo). NO toca taller.
"""
import json, subprocess, hashlib, os
from pathlib import Path

ROOT = Path(r"C:\Users\juancarlos\TGD")
COPY = ROOT / "sandbox" / "f0_probe"
ESTADO = ROOT / "estado"

EXCLUIR = {"__pycache__", ".pyc"}  # artefactos compilados no cuentan como mutación gobernada

def snapshot():
    m = {}
    for p in sorted(COPY.rglob("*")):
        if not p.is_file(): continue
        if "__pycache__" in str(p): continue
        rel = p.relative_to(COPY).as_posix()
        m[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return m

def diff(a, b):
    mods, adds, dels = [], [], []
    for k in sorted(set(a) | set(b)):
        if k not in a: adds.append(k)
        elif k not in b: dels.append(k)
        elif a[k] != b[k]: mods.append(k)
    return mods, adds, dels

TESTS = [
    ("tgd_agents_card --check stale", ["python", "-B", "06_Herramientas_Auditor/tgd_agents_card.py", "--check", "stale"]),
    ("tgd_router_intencion <peticion> --json", ["python", "-B", "06_Herramientas_Auditor/tgd_router_intencion.py", "cuantos cambios hay", "--json"]),
    ("tgd_sugeridor_patrones --sugerir", ["python", "-B", "06_Herramientas_Auditor/tgd_sugeridor_patrones.py", "--sugerir", "--contexto", "{}"]),
    ("tgd_scanner_contexto --mostrar", ["python", "-B", "06_Herramientas_Auditor/tgd_scanner_contexto.py", "--mostrar"]),
    ("tgd_trigger_engine --estado", ["python", "-B", "06_Herramientas_Auditor/tgd_trigger_engine.py", "--estado"]),
    ("tgd_trigger_engine --cotejo-trg01", ["python", "-B", "06_Herramientas_Auditor/tgd_trigger_engine.py", "--cotejo-trg01"]),
    ("tgd_view_progreso (sin --json)", ["python", "-B", "06_Herramientas_Auditor/tgd_view_progreso.py"]),
    ("tgd_unificar_vistas --verificar", ["python", "-B", "06_Herramientas_Auditor/tgd_unificar_vistas.py", "--verificar"]),
]

resultados = []
for nombre, cmd in TESTS:
    antes = snapshot()
    r = subprocess.run(cmd, cwd=str(COPY), capture_output=True, text=True, timeout=120, encoding="utf-8", errors="replace")
    despues = snapshot()
    mods, adds, dels = diff(antes, despues)
    out = (r.stdout or "") + (r.stderr or "")
    clasif = "ESCRIBE_ANCLADO" if (mods or adds or dels) else "READ_ONLY"
    resultados.append({
        "herramienta": nombre,
        "exit_code": r.returncode,
        "clasificacion": clasif,
        "modificados": mods, "agregados": adds, "eliminados": dels,
        "salida_cola": out.strip().splitlines()[-3:] if out.strip() else [],
    })
    print(f"{clasif:15s} | exit={r.returncode} | {nombre}")
    if mods or adds or dels:
        print("    modificados:", mods)
        print("    agregados:", adds, "| eliminados:", dels)

# validate: ya medido aparte (escribe 54 filas defect_log + TX_OWNER)
resultados.append({
    "herramienta": "tgd_validate (medido en F0-01)",
    "exit_code": 1, "clasificacion": "ESCRIBE_ANCLADO",
    "modificados": ["02_Base_Datos/tgd_core.db (defect_log +54 filas, TX_OWNER)"],
    "nota": "no re-ejecutado aqui para no re-mutar la copia; veredicto ROJO 53/54 capturado en F0-01",
})

f0_03 = {"corrida": "primera", "metodo": "hash sha256 de cada archivo de sandbox/f0_probe antes/despues de cada flag (copia desechable byte-a-byte de taller). __pycache__ excluido.",
         "resultados": resultados}
(ESTADO/"F0_03_CLASIFICACION.json").write_text(json.dumps(f0_03, ensure_ascii=False, indent=1), encoding="utf-8")
print("\nF0_03 escrito.")
