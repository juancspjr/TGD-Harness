# -*- coding: utf-8 -*-
"""T1/T2/T4/T5 evidencia: invocaciones de validate, ADR-089 literal, campos O5."""
import json, sqlite3
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
out = {}

# T1: invocaciones literales de tgd_validate en los 4 fixtures
t1 = {}
for rel in ("01_Motor_SSoT/tgd_battery_f8.py", "01_Motor_SSoT/tgd_battery_f10.py",
            "01_Motor_SSoT/tgd_battery_f11b.py", "01_Motor_SSoT/tgd_battery_f11d.py"):
    lineas = (T / rel).read_text(encoding="utf-8").splitlines()
    hits = []
    for i, l in enumerate(lineas, 1):
        if "tgd_validate.py" in l:
            ctx = " ".join(x.strip() for x in lineas[i - 1:i + 1])
            hits.append({"linea": i, "texto": ctx[:220],
                         "pasa_json": "--json" in ctx})
    t1[rel.split("/")[-1]] = hits
out["T1"] = {"invocaciones": t1,
             "json_disponible_en_validador": "--json" in (T / "01_Motor_SSoT" / "tgd_json_out.py")
             .read_text(encoding="utf-8"),
             "json_flag": "tgd_json_out.py:16 ACTIVO = \"--json\" in sys.argv",
             "dictamen": "ningun fixture pasa --json; los 4 parsean texto. "
                         "Obtener rojos[] exige CAMBIO DE FIXTURE, no es read-only."}

# T2: hipotesis de causa compartida (sin rojos no se confirma)
out["T2"] = {"estado": "NO_VERIFICADO",
             "impedimento": "los fixtures no emiten --json; los rojos no estan en el log "
                            "(solo 'N defectos'). T1 declara cambio de fixture.",
             "precedente": "f10/f9/f11c cerraron con el constructor (impacto+proof) y el "
                           "ciclo completo; hipotesis a refutar con el payload",
             "no_medido": ["causa por pregunta", "causa unica para las 4", "clase D1-D5"]}

# T4: ADR-089 literal — ¿contiene la afirmación falsa?
x = sqlite3.connect("file:" + (T / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
adr = x.execute("SELECT decision_txt FROM decisions WHERE id='ADR-089'").fetchone()[0]
x.close()
out["T4"] = {"adr": "ADR-089", "len": len(adr),
             "contract_sync_ocurrencias": adr.count("contract_sync"),
             "literal_tail": adr[-500:],
             "contiene_la_frase": adr.count("contract_sync") > 0,
             "dictamen": "ADR-089 NO contiene 'contract_sync' ni la afirmacion falsa. "
                         "No hay enmienda: la frase 'contract_sync borraba el contrato' "
                         "vive en el REPORTE no gobernado y V1 la refuta.",
             "precision": "los amend #558/#559 de V1_O8_DIRECTO.json son del SANDBOX O8_V1; "
                          "en el vivo #558 fue rollback abortado y #559 fue O10A"}

# T5: campos O5
out["T5"] = {
    "edges.motivo (25)": {"codigo": "op_dependency_add lee origen/destino/tipo_arista; no motivo",
                          "opciones": "quitar de specs nuevas (campo inutil) o extender el INSERT "
                                      "para guardarlo (decision semantica)"},
    "criteria.ventana (6)": {"codigo": "op_criteria_insert no lee ventana; criteria no tiene columna",
                             "opciones": "quitar de specs (no hay columna) o agregar columna (no justificado)"},
    "criterio_completumul (1)": {"codigo": "op_task_upsert lee criterio_completitud",
                                 "opciones": "corregir typo en la spec"},
    "reservado": "ventana por forma y autoria de formas; no se aplica"}
(E / "T1_T2_T4_T5.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1)[:3500])
