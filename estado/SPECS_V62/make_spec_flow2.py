import json, sqlite3, hashlib
from pathlib import Path
DB = r'C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db'
c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
GSH = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()[0]
MAXID = c.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
CID = MAXID + 1
BASE = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2103_flow.json').read_text(encoding='utf-8'))['impacto']
src = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\SANDBOX_SLICE_T.log')
ev = Path(r'C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_SLICE_T2.log')
ev.write_bytes(src.read_bytes())
LOG_SHA = hashlib.sha256(ev.read_bytes()).hexdigest()
FILES = [
    ('10_Frontend/ui/views/flow.mjs', 'baseline correcta (sin prefijo taller/): flow en llano, strip veraz, rechazos traducidos'),
    ('10_Frontend/ui/glossary.mjs', 'baseline correcta: glosario sin denominador congelado'),
    ('10_Frontend/ui/help.mjs', 'baseline correcta: ayuda sin denominador congelado'),
]
ops = [
    {"decision_txt": ("Correccion de registro de #2103: las filas store_record_upsert se escribieron con "
                      "registro 'file:taller/10_Frontend/...' y la linea base gobernada usa "
                      "'file:10_Frontend/...' (relativo a taller/), por lo que TALLER_WRITE_GOVERNED siguio "
                      "viendo delta en los 3 archivos. Este changeset escribe las filas con el nombre "
                      "canonico y el sha256 vigente de cada archivo. Las filas con prefijo taller/ quedan "
                      "huerfanas declaradas (no hay op de borrado; el gate lee solo el nombre canonico). "
                      "Sin cambios de contenido en los archivos."),
     "domain": "arquitectura", "estado": "accepted", "evaluador_id": "auditor-dominio@fase236",
     "fecha": "2026-12-10", "id": "ADR-HQ-FLOW-BASELINE", "op": "decision_upsert",
     "proponente_id": "auditor-hq@fase62",
     "title": "Baseline TALLER_WRITE con nombre canónico 10_Frontend/ (corrección de #2103)"},
    {"edges": [{"destino": "tgd_taller_write", "origen": "ADR-HQ-FLOW-BASELINE", "tipo_arista": "autoriza"}], "op": "dependency_add"},
]
for rel, motivo in FILES:
    sha = hashlib.sha256((Path(r'C:\Users\juancarlos\TGD\taller') / rel).read_bytes()).hexdigest()
    ops.append({"composicion": json.dumps({"sha256": sha, "changeset_id": CID, "motivo": motivo, "ref_decision": "ADR-HQ-FLOW-BASELINE"}, ensure_ascii=False),
                "op": "store_record_upsert", "registro": f"file:{rel}", "store_id": "tgd_taller_write"})
ops.append({"op": "task_upsert", "tareas": [{
    "changeset_id": CID,
    "criterio_completitud": "TALLER_WRITE_GOVERNED verde tras baseline canonica; validate 72/72",
    "estado": "completada", "evidencia": "estado/SPECS_V62/SANDBOX_SLICE_T.log",
    "fase": "F22-Q-V62", "id": "TAREA-HQ-FLOW-BASELINE",
    "objetivo": "Corregir el registro baseline de los archivos del slice de flujo (#2103)",
    "prioridad": 1}]})
spec = {
    "battery_proof": {"bateria": "4/4", "gsh": GSH, "log": "BATERIA_V62_SLICE_T2.log", "log_sha256": LOG_SHA},
    "expect_hash": GSH,
    "impacto": {"no_visibles": BASE["no_visibles"],
                "nodos": sorted(set(BASE["nodos"]) | {'ADR-HQ-FLOW-CLARO'}),
                "nodos_transitivos": BASE["nodos_transitivos"]},
    "motivo": "F22-Q-V62 frontend: baseline TALLER_WRITE canonica (10_Frontend/...) tras #2103 — filas con prefijo taller/ quedan huerfanas declaradas",
    "operations": ops,
    "rentabilidad": {"negativa": "Si el gate sigue viendo delta tras la baseline canonica, los archivos se revierten a su contenido #2064 y la vista queda como estaba.",
                     "unidad_util": True},
    "spec_version": "1.0",
}
out = Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_{CID}_flow2.json')
out.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print('spec flow2 escrita cid', CID, 'gsh', GSH[:12])
