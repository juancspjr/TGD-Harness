import json, sqlite3, hashlib
from pathlib import Path
DB = r'C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db'
c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
GSH = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()[0]
MAXID = c.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
CID = MAXID + 1
BASE = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2090_molde.json').read_text(encoding='utf-8'))['impacto']
LOG = Path(r'C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_FINAL4.log')
LOG_SHA = hashlib.sha256(LOG.read_bytes()).hexdigest()
FILES = [
    ('taller/10_Frontend/ui/views/flow.mjs', 'flow por defecto = etapas en llano; strip con artefacto vencido declarado; restore sin hardcode; rechazos traducidos y ruta recortada'),
    ('taller/10_Frontend/ui/glossary.mjs', 'glosario sin denominador congelado (70 checks rancio fuera)'),
    ('taller/10_Frontend/ui/help.mjs', 'ayuda sin denominador congelado; ejemplo bueno sin cifra fija'),
]
ops = [
    {"decision_txt": ("La vista Flujo se reorienta al usuario no-tecnico (evaluacion exhaustiva en "
                      "estado/HQ_234/FLOW_EVAL_V62.md): por defecto muestra El camino de un cambio (etapas "
                      "numeradas con el texto simple que el backend ya servia), con el DFD como vista tecnica "
                      "secundaria. El strip deja de mentir por omision: validate solo se muestra verde si el "
                      "gsh de su artefacto es el vivo del snapshot (si no, VENCIDO con ambos gsh); restore sin "
                      "hardcode 70/70 (fecha y conteo reales del drill); criterios no-verde se marca; abortos "
                      "con denominador total del snapshot. Los rechazos frecuentes se traducen en llano "
                      "(8 codigos reales de la BD) y la ruta de spec se recorta (sin rutas absolutas). "
                      "Glosario/ayuda sin denominadores congelados. Sin cambio de backend ni de datos: "
                      "solo presentacion veraz de lo que ya existe. Diagrama del camino en "
                      "estado/ARCHIFY_234/tgd-camino-v62.html (archify finalize pass)."),
     "domain": "arquitectura", "estado": "accepted", "evaluador_id": "auditor-dominio@fase236",
     "fecha": "2026-12-10", "id": "ADR-HQ-FLOW-CLARO", "op": "decision_upsert",
     "proponente_id": "auditor-hq@fase62",
     "title": "Flujo legible y veraz: etapas por defecto, strip con artefacto vencido declarado, rechazos traducidos"},
    {"edges": [{"destino": "tgd_taller_write", "origen": "ADR-HQ-FLOW-CLARO", "tipo_arista": "autoriza"}], "op": "dependency_add"},
]
for rel, motivo in FILES:
    sha = hashlib.sha256(Path(r'C:\Users\juancarlos\TGD') .joinpath(rel).read_bytes()).hexdigest() if False else hashlib.sha256((Path(r'C:\Users\juancarlos\TGD') / rel).read_bytes()).hexdigest()
    ops.append({"composicion": json.dumps({"sha256": sha, "changeset_id": CID, "motivo": motivo, "ref_decision": "ADR-HQ-FLOW-CLARO"}, ensure_ascii=False),
                "op": "store_record_upsert", "registro": f"file:{rel}", "store_id": "tgd_taller_write"})
ops.append({"op": "task_upsert", "tareas": [{
    "changeset_id": CID,
    "criterio_completitud": "E2E en navegador: etapas por defecto visibles, strip vencido->verde con artefacto vigente, rechazo traducido; node --check ok en los 3 archivos",
    "estado": "completada", "evidencia": "estado/SPECS_V62/SANDBOX_SLICE_T.log",
    "fase": "F22-Q-V62", "id": "TAREA-HQ-FLOW-CLARO",
    "objetivo": "Reorientar la vista Flujo al usuario no tecnico con numeros vivos verificables",
    "prioridad": 1}]})
spec = {
    "battery_proof": {"bateria": "97/97", "gsh": GSH, "log": "BATERIA_V62_FINAL4.log", "log_sha256": LOG_SHA},
    "expect_hash": GSH,
    "impacto": {"no_visibles": BASE["no_visibles"],
                "nodos": sorted(set(BASE["nodos"]) | {'ADR-HQ-CHECK54-TREE', 'ADR-HQ-EXTRAER-TREE', 'ADR-HQ-FAM-OVERLAP', 'ADR-HQ-FAM-PARALELAS', 'ADR-HQ-MOLDE-CIERRE-GENESIS', 'ADR-HQ-MOLDE-SYNC-V62', 'ADR-HQ-MOLDE-VIVO', 'ADR-HQ-OBS2-DERIVE', 'ADR-HQ-PERFIL-AGNOSTICO', 'ADR-HQ-PERFIL-DOMINIO', 'ADR-HQ-PYCACHE-HASH', 'ADR-HQ-WORKERS-CORES'}),
                "nodos_transitivos": BASE["nodos_transitivos"]},
    "motivo": "F22-Q-V62 frontend: vista Flujo en llano (etapas por defecto, strip veraz, rechazos traducidos) + diagrama Archify del camino",
    "operations": ops,
    "rentabilidad": {"negativa": "Si la vista muestra un numero sin fuente viva o un verde con artefacto vencido, se revierte el archivo en el acto: la claridad no compra veracidad.",
                     "unidad_util": True},
    "spec_version": "1.0",
}
out = Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_{CID}_flow.json')
out.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print('spec flow escrita cid', CID, 'gsh', GSH[:12], 'log_sha', LOG_SHA[:12])
