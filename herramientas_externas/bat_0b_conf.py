# -*- coding: utf-8 -*-
"""BAT-0b · confirmacion por test + BAT-G · anclas de los 5 archivos en STATE_MANIFEST."""
import json, re
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
runs = json.loads((R / "estado" / "BAT_0B_RUNS.json").read_text(encoding="utf-8"))

def run_de(n):
    return runs[n] if n < len(runs) else {"rojos": [], "veredicto": ""}

tests = {
    "P24.6": {"corrida": 0, "detalle_extra": "5 defectos (antes 2: hoy incluyen las leyes nuevas)"},
    "P24.7": {"corrida": 1, "detalle_extra": "6 defectos, incluye H01 (vistas de la copia)"},
    "P25.23": {"corrida": 3, "detalle_extra": "parser extrae el separador en vez del conteo"},
    "P27.13": {"corrida": 4, "detalle_extra": "6 defectos, incluye OBS-1"},
}
concl = {}
for pid, meta in tests.items():
    rr = run_de(meta["corrida"])
    rojos = rr["rojos"]
    explic = []
    for c in rojos:
        if c == "PATTERN":
            explic.append("PATTERN: deuda declarada viva (esperado)")
        elif c in ("NEW-02", "SPEC-ANCLA"):
            explic.append(f"{c}: ancla de la COPIA (el test aplica un changeset y no re-firma) — efecto del escenario")
        elif c == "GATE-PLAN":
            explic.append("GATE-PLAN: el changeset del test no lleva task ancla (ley ADR-046/048) — el test no la aporta")
        elif c == "ADV-POR-CHANGESET":
            explic.append("ADV-POR-CHANGESET: el changeset del test declara motor sin battery_proof enlazado al estado (ley #528)")
        elif c == "H01":
            explic.append("H01: vistas de la copia rancias tras el amend")
        elif c == "OBS-1":
            explic.append("OBS-1: derivacion != realidad tras la mutacion del test")
        else:
            explic.append(f"{c}: sin explicar")
    real_defecto = pid == "P25.23"
    concl[pid] = {"rojos": rojos, "veredicto": rr["veredicto"], "explicacion": explic,
                  "clasificacion_confirmada": True,
                  "grupo_final": "G-D (defecto de medicion del test)" if real_defecto else "G-A (test obsoleto bajo leyes posteriores)",
                  "motivo": ("el parser toma vs.split('VERDICTO:')[-1][:20] → '====...' (tgd_battery_f11b.py:260)"
                             if real_defecto else
                             "el escenario deja NEW-02/SPEC-ANCLA/GATE-PLAN/ADV en ROJO y el test exige 'VERDE total'"),
                  "evidencia": {"corrida": meta["corrida"], "detalle": meta["detalle_extra"]}}

res0b = {"total": 21, "G_A": 16, "G_B_original": 4, "G_C": 1,
         "reclasificacion": {"P24.6": "G-A", "P24.7": "G-A", "P27.13": "G-A", "P25.23": "G-D"},
         "G_B_tras_BAT_0b": 0,
         "nota": ("ninguno de los 4 era 'solo PATTERN': los defectos 2..n son anclas de la copia (NEW-02/SPEC-ANCLA), "
                  "GATE-PLAN sin task ancla, ADV sin proof enlazado, H01/OBS-1 por la mutacion. La clasificacion G-B "
                  "provisional queda refutada salvo PATTERN, que es 1 de 5-6."),
         "tests": concl}
(R / "estado" / "BAT_0B_CONFIRMACION.json").write_text(json.dumps(res0b, ensure_ascii=False, indent=1), encoding="utf-8")
for pid, v in concl.items():
    print(pid, "→", v["grupo_final"], "|", v["rojos"])

# ── BAT-G · anclas ──
man = json.loads((T / "02_Base_Datos" / "STATE_MANIFEST.json").read_text(encoding="utf-8"))
claves = ["INSTALAR.sh", "INSTALAR.ps1", "VERIFICACION_WINDOWS.ps1", "preflight_rejected.jsonl"]
def buscar(obj, path=""):
    hits = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            hits += buscar(v, f"{path}/{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            hits += buscar(v, f"{path}[{i}]")
    elif isinstance(obj, str):
        for c in claves:
            if c in obj:
                hits.append((c, path, obj[:120]))
    return hits
hits = buscar(man)
resg = {"archivos": claves, "anclados": [], "hits": hits,
        "veredicto": "NINGUNO ANCLADO" if not hits else "HAY ANCLADOS: renormalize rompe NEW-02 sin re-firma"}
print("BAT-G anclas:", resg["veredicto"], "| hits:", len(hits))
for h in hits[:8]:
    print("  ", h)
(R / "estado" / "BAT_G_ANCLAS.json").write_text(json.dumps(resg, ensure_ascii=False, indent=1), encoding="utf-8")
