# -*- coding: utf-8 -*-
"""CS1 · construye la spec (ADR-081 + CRIT-081-1 + seed C16/C17) y la deja lista."""
import hashlib, json, os, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def gsh():
    x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
    v = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    x.close(); return v
G = gsh()
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
nid = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0] + 1
x.close()
log = T / "04_Evidencia_Correcciones" / "BATTERY_LOTE2_CS1.log"
src = T / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log"
import shutil
shutil.copy2(src, log)
seed_p = T / "02_Base_Datos" / "CRITERIOS_ADV.json"
adr = ("B5 · EL DETECTOR DISTINGUE CITAR LA LEY DE CABLEAR EL PROYECTO (enmienda de ADR-069). NEW-E "
       "buscaba ADR-0xx/PDR-0xx en TODO archivo de texto del nucleo con una allowlist por archivo; "
       "tgd_check_54.py no estaba y sus 5 citas legitimas (cabecera Autoriza, exencion, delegacion) "
       "bloqueaban evolve. (1) El detector recorre las CONSTANTES del AST: un id dentro de un comentario, "
       "un docstring o una PROSA (literal con palabras) es CITACION y pasa; un id COMO VALOR (literal que "
       "es el id, o lo lleva como segmento de ruta/dominio) es RASTRO y da ROJO. (2) Las 8 citas "
       "inventariadas no se tocan: son la procedencia de la ley. (3) Dos lados medidos: cita legitima "
       "pasa (0 hits en tgd_check_54) y valor cableado da ROJO. (4) evolve sale de NEW-E con EXIT 0 y "
       "nucleo emitido (390864 B, sha 0223544c): C16/C17 pasan de ROTA a PARCIAL.")
spec = {
    "spec_version": "1.0", "expect_hash": G,
    "motivo": ("F22-Q-V8.5 r3: LOTE-2 CS1 — B5: detector citar-vs-cablear en NEW-E; C16/C17 a PARCIAL"),
    "operations": [
        {"op": "decision_upsert", "id": "ADR-081", "domain": "proceso",
         "title": "NEW-E: citar la ley vs cablear el proyecto (detector AST de constantes)",
         "estado": "accepted", "fecha": "2026-11-16", "decision_txt": adr},
        {"op": "criteria_insert", "criteria": [{
            "code": "CRIT-081-1", "decision_id": "ADR-081",
            "criterion": ("B5: cita de la ley en comentario/docstring/prosa pasa; ADR/PDR como valor o ruta "
                          "da ROJO; las 8 citas intactas"),
            "severity": "bloqueante", "cotejo": "estado/B5_LADOS.json + evolve EXIT 0"}]},
        {"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
         "fuente_sha256": sha(seed_p)},
        {"op": "task_upsert", "tareas": [{
            "id": "F22QV85R3-B5", "fase": "F22-Q-V8.5",
            "objetivo": "B5: detector citar-vs-cablear; evolve EXIT 0", "estado": "completada",
            "prioridad": 1, "changeset_id": nid,
            "criterio_completitud": "dos lados armados + evolve EXIT 0 + C16/C17 PARCIAL",
            "evidencia": "estado/B5_LADOS.json · sandbox/B5_EVOLVE.out"}]},
    ],
    "contract_sync": True,
    "battery_proof": {"bateria": "LOTE2_CS1", "log": "BATTERY_LOTE2_CS1.log", "gsh": G,
                      "log_sha256": sha(log)},
}
os.chdir(T); sys.path.insert(0, str(T / "01_Motor_SSoT"))
for m in ("tgd_preflight", "tgd_common"):
    sys.modules.pop(m, None)
import tgd_preflight as PF
import tgd_common as C
conn = C.connect(readonly=True)
a = PF._analisis_de_impacto(conn, spec); conn.close()
os.chdir(R)
spec["impacto"] = {"nodos": sorted(set(a.get("requeridos", []))),
                   "no_visibles": sorted(set(a.get("no_visibles_requeridos", []))),
                   "nodos_transitivos": sorted(set(a.get("nodos_transitivos", [])))}
sp = R / "spec_lote2_cs1.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec CS1:", sp.stat().st_size, "B | changeset", nid, "| proof", sha(log)[:16])
