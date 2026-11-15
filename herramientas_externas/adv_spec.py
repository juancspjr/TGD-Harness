# -*- coding: utf-8 -*-
"""ADV · construye spec_adv.json para un taller dado (sandbox o vivo)."""
import json, os, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
GSH = "02dcbc4f867a236098e3714ffa077c948ff959650107fe711610cb98dce3e37e"
LOG = sys.argv[2] if len(sys.argv) > 2 else "BATTERY_C2_FIX_D2.log"
RAIZ = Path(sys.argv[1]) if len(sys.argv) > 1 else R / "sandbox" / "ADV_fix"

adr = (
 "ADV-POR-CHANGESET (enmienda de ADR-051; cierra DEUDA-ADVERSARIAL-COBERTURA). El check 51 "
 "acreditaba la bateria por EXISTENCIA: (i) cubria cualquier drift con que ALGUN changeset "
 "aplicado post-319 hubiera declarado el modulo alguna vez (medido: hacen falta 206 borrados "
 "para encenderlo), y (ii)/(iii) exigian proof por changeset pero sin enlace al ESTADO "
 "(0/69 proofs con gsh). Regla nueva, check 60 ADITIVO (los 54+5 previos intactos): (1) DRIFT "
 "VIVO: si el AST de un modulo contratado difiere de su ancla, solo lo cubre un changeset "
 "aplicado post-ventana que lo declare, NO haya re-anclado contratos y traiga battery_proof "
 "enlazado al estado; si el ultimo declarante re-anclo, el archivo se muto despues del gate y "
 "es ROJO. (2) PRUEBA ENLAZADA: todo changeset aplicado >= ADV_UMBRAL que declara modulos "
 "contratados exige battery_proof {gsh == state_hash_before o changeset_id == cid}, log con "
 "[CONFORME] y hallazgo tipo test. (3) VENTANA: ADV_UMBRAL = el changeset que instala la ley; "
 "la historia queda exenta declarada (29 changesets pre-ley, 0/29 enlazados: exigirlo "
 "retroactivo seria ROJO de 29/29). (4) INTEGRIDAD: el check no lee llaves ni escribe; solo "
 "coteja contratos, specs, changesets y el diario."
)

spec = {
    "spec_version": "1.0",
    "expect_hash": GSH,
    "motivo": ("F22-Q-V8.5 r3: ADV — check 60 ADV-POR-CHANGESET (prueba de bateria enlazada al estado "
               "del changeset, ventana declarada) + criterio CRIT-075-1 + cierre de DEUDA-ADVERSARIAL-COBERTURA"),
    "operations": [
        {"op": "decision_upsert", "id": "ADR-075", "domain": "proceso",
         "title": "ADV-POR-CHANGESET: la bateria se enlaza al estado del changeset (enmienda ADR-051)",
         "estado": "accepted", "fecha": "2026-11-15", "decision_txt": adr},
        {"op": "criteria_insert", "criteria": [{
            "code": "CRIT-075-1", "decision_id": "ADR-075",
            "criterion": ("ADV-POR-CHANGESET: todo changeset post-ventana que declara modulos contratados "
                          "trae battery_proof enlazado al estado (gsh==state_hash_before) y todo drift vivo "
                          "exige declaracion post-ventana sin re-anclar; contraejemplo N1 ejecutado"),
            "severity": "bloqueante",
            "cotejo": ("check 60 (tgd_diagnostic_check) — N1: mutar 1 byte de un modulo contratado sin changeset "
                       "deja el check ROJO nombrando la ultima declaracion; N2/N4 VERDE; N3 ROJO. Ver estado/ADV_G1*.json")}]},
        {"op": "meta_set", "key": "ADV_UMBRAL", "value": "#528"},
        {"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
         "fuente_sha256": None},
        {"op": "task_upsert", "tareas": [{
            "id": "F22QV85R3-ADV", "fase": "F22-Q-V8.5",
            "objetivo": ("ADV: cerrar DEUDA-ADVERSARIAL-COBERTURA con el check 60 y su negativa ejecutada "
                         "(G0→G6)"),
            "estado": "completada", "prioridad": 1, "changeset_id": 528,
            "criterio_completitud": ("check 60 VERDE post-ventana + N1 ROJO / N2,N4 VERDE / N3 ROJO + "
                                     "54+5 previos intactos + validate x2 A==B"),
            "evidencia": "estado/ADV_G1_NEGATIVAS.json · estado/ADV_G4_POST.json · BATTERY_ADV_FIX.log"}]},
        {"op": "debt_update", "id": "DEUDA-ADVERSARIAL-COBERTURA", "estado": "cerrada",
         "nota": (" — CERRADA 2026-11-15 por ADR-075/check 60: la prueba se enlaza al estado "
                  "(gsh==state_hash_before) y el drift solo lo cubre una declaracion post-ventana sin re-anclar. "
                  "N1-N4 ejecutadas: N1 ROJO nombrando #528, N2/N4 VERDE, N3 ROJO")},
    ],
    "contract_sync": True,
    "battery_proof": {"bateria": "ADV_FIX", "log": LOG, "gsh": GSH},
}
# sha real del archivo de datos
import hashlib
raw = (RAIZ / "02_Base_Datos" / "CRITERIOS_ADV.json").read_bytes()
spec["operations"][3]["fuente_sha256"] = hashlib.sha256(raw).hexdigest()

os.chdir(RAIZ)
sys.path.insert(0, str(RAIZ / "01_Motor_SSoT"))
import tgd_preflight as PF
import tgd_common as C
conn = C.connect(readonly=True)
a = PF._analisis_de_impacto(conn, spec)
conn.close()
spec["impacto"] = {"nodos": sorted(set(a.get("requeridos", []))),
                   "no_visibles": sorted(set(a.get("no_visibles_requeridos", []))),
                   "nodos_transitivos": sorted(set(a.get("nodos_transitivos", [])))}
os.chdir(R)
out = RAIZ.parent / ("spec_adv.json" if RAIZ.name == "ADV_fix" else "spec_adv_live.json")
out.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print(out, out.stat().st_size, "B | impacto", len(spec["impacto"]["nodos"]), "+", len(spec["impacto"]["nodos_transitivos"]),
      "| no_visibles", len(spec["impacto"]["no_visibles"]), "| log", LOG)
