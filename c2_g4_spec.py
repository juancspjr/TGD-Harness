# -*- coding: utf-8 -*-
"""C2-G4 · spec #527: deuda de la bateria pre-publicacion + tarea ancla de la vuelta de verificacion."""
import json, os, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
GSH = "dd150b12e4ad55d6a663a98d4ccf4e3f52133ab5393dea998acd14cc972b71a3"

spec = {
    "spec_version": "1.0",
    "expect_hash": GSH,
    "motivo": ("F22-Q-V8.5 r3: C2-G4 — verificacion de la vuelta: se registra la condicion pre-existente que "
               "bloquea el empaquetado (22 specs de la bateria sin bloque impacto) tras medir 73/95 con 0 regresiones"),
    "operations": [
        {"op": "debt_insert", "debts": [{
            "id": "DEUDA-BATERIA-PREFLIGHT",
            "hallazgo": ("la bateria pre-publicacion (95 casos) da 73/95 en el estado #526: 22 casos construyen specs "
                         "sin bloque impacto y el preflight los rechaza (PREFLIGHT_IMPACTO_EXIGIDO, ADR-026/031); "
                         "tgd_package.py exige 95/95 y aborta fail-closed, asi que no se puede emitir paquete "
                         "certificado. Medido: baseline 26 fallas, #525 26, #526 22 — 0 regresiones, 4 corregidas "
                         "(P25.28, P30, P31, P32). Causa raiz historica: el 2026-11-13 16:05 se uso como prueba un "
                         "log de 95/95 previo al endurecimiento"),
            "categoria": "ley_motor",
            "motivo": ("Cierre: anadir a cada spec de la bateria el bloque impacto que el preflight exige (o un helper "
                       "que lo calcule con _analisis_de_impacto) y volver a 95/95 sobre estado publicado; entonces "
                       "tgd_package.py vuelve a poder emitir paquete. Mientras: 0 regresiones y resguardo sin "
                       "certificar (DEUDA-PROOF-FRESCURA impide ademas detectar proofs rancios)."),
            "fecha": "2026-11-15", "plazo": "antes del proximo paquete certificado",
            "estado": "declarada"},
           {"id": "DEUDA-ADVERSARIAL-COBERTURA",
            "hallazgo": ("ADVERSARIAL-VERIFIED (i) mide cobertura de drift como 'algun changeset post-319 declaro "
                         "ese modulo alguna vez', no 'el changeset que trae la mutacion lo declara'. Medido en A9: "
                         "mutar tgd_generate_views.py y borrar las specs #525/#526 SIGUE VERDE; solo dispara al "
                         "borrar las 206 specs >=319. Combinado con el sobre-declarar del preflight (todos los "
                         "modulos en cada contract_sync), (i) es inercial para cualquier caso real"),
            "categoria": "ley_motor",
            "motivo": ("Cierre: cotejar el AST del modulo al padre del changeset contra el actual y exigir que EL "
                       "changeset lo declare (o que su spec lo liste); criterio de cierre: A9 dispara borrando solo "
                       "las specs que declaran el modulo, sin tocar la historia."),
            "fecha": "2026-11-15", "plazo": "proximo changeset que toque el motor",
            "estado": "declarada"}]},
        {"op": "task_upsert", "tareas": [{
            "id": "F22QV85R3-C2-G4", "fase": "F22-Q-V8.5",
            "objetivo": ("C2-G4: validar x2, A==B, bateria A1-A10 con prueba de armado, sandbox global re-corrido "
                         "y resguardo del estado"),
            "estado": "completada", "prioridad": 1, "changeset_id": 527,
            "criterio_completitud": ("validate x2 identicos (58/59, solo PATTERN deuda declarada) + A1-A10 10/10 "
                                     "armados + bateria 73/95 sin regresiones vs 69/95 baseline"),
            "evidencia": "estado/C2_BATERIA_A1A10.json · estado/C2_FIX_EVIDENCIA/05_validate1.txt · BATTERY_C2_FIX_D2.log"}]},
    ],
}

os.chdir(T)
sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_preflight as PF
import tgd_common as C
conn = C.connect(readonly=True)
a = PF._analisis_de_impacto(conn, spec)
conn.close()
spec["impacto"] = {"nodos": sorted(set(a.get("requeridos", []))),
                   "no_visibles": sorted(set(a.get("no_visibles_requeridos", []))),
                   "nodos_transitivos": sorted(set(a.get("nodos_transitivos", [])))}
os.chdir(R)
(R / "spec_c2_g4.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec_c2_g4.json:", (R / "spec_c2_g4.json").stat().st_size, "B | impacto", len(spec["impacto"]["nodos"]),
      "+", len(spec["impacto"]["nodos_transitivos"]), "| no_visibles", spec["impacto"]["no_visibles"])
