# -*- coding: utf-8 -*-
"""C0 · comportamiento read-only vs escribe-anclado, probado en copia desechable.
Hashea cada archivo de sandbox/C0_probe antes/despues de cada invocacion.
"""
import subprocess, shutil, hashlib, json
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
COPY = R / "sandbox" / "C0_probe"
OUT = R / "estado" / "C0_BEHAVIOR.json"

if COPY.exists(): shutil.rmtree(COPY)
shutil.copytree(T, COPY)

def snapshot():
    m = {}
    for p in COPY.rglob("*"):
        if p.is_file() and "__pycache__" not in str(p):
            m[p.relative_to(COPY).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return m

def diff(a, b):
    mods = sorted(k for k in set(a) & set(b) if a[k] != b[k])
    adds = sorted(set(b) - set(a)); dels = sorted(set(a) - set(b))
    return mods, adds, dels

TESTS = [
 ("tgd_validate", ["python", "-B", "01_Motor_SSoT/tgd_validate.py"]),
 ("tgd_agents_card --check stale", ["python", "-B", "06_Herramientas_Auditor/tgd_agents_card.py", "--check", "stale"]),
 ("tgd_router_intencion <peticion> --json", ["python", "-B", "06_Herramientas_Auditor/tgd_router_intencion.py", "cambiar el motor", "--json"]),
 ("tgd_sugeridor_patrones --sugerir", ["python", "-B", "06_Herramientas_Auditor/tgd_sugeridor_patrones.py", "--sugerir", "--contexto", "{}"]),
 ("tgd_scanner_contexto --mostrar", ["python", "-B", "06_Herramientas_Auditor/tgd_scanner_contexto.py", "--mostrar"]),
 ("tgd_trigger_engine --estado", ["python", "-B", "06_Herramientas_Auditor/tgd_trigger_engine.py", "--estado"]),
 ("tgd_trigger_engine --cotejo-trg01", ["python", "-B", "06_Herramientas_Auditor/tgd_trigger_engine.py", "--cotejo-trg01"]),
 ("tgd_view_progreso", ["python", "-B", "06_Herramientas_Auditor/tgd_view_progreso.py"]),
 ("tgd_unificar_vistas --verificar", ["python", "-B", "06_Herramientas_Auditor/tgd_unificar_vistas.py", "--verificar"]),
 ("tgd_audit --verificar", ["python", "-B", "01_Motor_SSoT/tgd_audit.py", "--verificar"]),
]

res = []
for nombre, cmd in TESTS:
    antes = snapshot()
    r = subprocess.run(cmd, cwd=str(COPY), capture_output=True, text=True,
                       timeout=300, encoding="utf-8", errors="replace")
    despues = snapshot()
    mods, adds, dels = diff(antes, despues)
    out = ((r.stdout or "") + (r.stderr or "")).strip()
    res.append({
        "invocacion": nombre, "exit": r.returncode,
        "clasificacion": "ESCRIBE_ANCLADO" if (mods or adds or dels) else "READ_ONLY",
        "modificados": mods, "agregados": adds, "eliminados": dels,
        "salida_cola": out.splitlines()[-2:] if out else [],
    })
    print(f"{res[-1]['clasificacion']:15s} exit={r.returncode} {nombre}")
    if mods or adds or dels:
        print("   mod:", mods[:6], "add:", adds[:6], "del:", dels[:6])

OUT.write_text(json.dumps({"metodo": "hash sha256 de cada archivo de sandbox/C0_probe antes/despues; __pycache__ excluido",
                           "copia": "sandbox/C0_probe", "resultados": res}, ensure_ascii=False, indent=1), encoding="utf-8")
print("C0_BEHAVIOR.json escrito")
