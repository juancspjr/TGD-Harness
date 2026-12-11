import json, sqlite3, hashlib
from pathlib import Path
DB = r'C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db'
c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
GSH = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()[0]
MAXID = c.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
CID = MAXID + 1
BASE = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2105_flow3.json').read_text(encoding='utf-8'))['impacto']
LOG = Path(r'C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_FINAL6.log')
LOG_SHA = hashlib.sha256(LOG.read_bytes()).hexdigest()
REL = '10_Frontend/ui/views/flow.mjs'
SHA = hashlib.sha256((Path(r'C:\Users\juancarlos\TGD\taller') / REL).read_bytes()).hexdigest()
spec = {
    "battery_proof": {"bateria": "97/97", "gsh": GSH, "log": "BATERIA_V62_FINAL6.log", "log_sha256": LOG_SHA},
    "expect_hash": GSH,
    "impacto": {"no_visibles": BASE["no_visibles"],
                "nodos": sorted(set(BASE["nodos"]) | {'ADR-HQ-FLOW-UX'}),
                "nodos_transitivos": BASE["nodos_transitivos"]},
    "motivo": "F22-Q-V62 frontend: panel Las 97 en Flujo (artefacto de la ultima corrida, check por prueba, sin-dato declarado)",
    "operations": [
        {"decision_txt": ("La vista Flujo gana el panel Las 97 pruebas de la bateria: lista las 97 pruebas de la "
                          "ultima corrida registrada (resultado, que ataca, check que ejercita y segundos), "
                          "leida del artefacto JSON 11_pruebas_activas_v7_5.json via /api/files/read (read-only, "
                          "sin tocar el gateway). El mapa prueba->check es la declaracion de diseno de los slices "
                          "B/C/D (solo donde la asercion es puntual; completo donde es verde-total/conteos; la "
                          "puerta para las familias de preflight/amend/broker) y va comentado como tal en el "
                          "codigo. Sin artefacto legible el panel declara sin-dato: ningun numero se teclea en "
                          "la vista. Verificado en navegador sobre 7431 (97 filas + grupos, muestras P06/P31/"
                          "P25.18 con su check)."),
         "domain": "arquitectura", "estado": "accepted", "evaluador_id": "auditor-dominio@fase236",
         "fecha": "2026-12-10", "id": "ADR-HQ-FLOW-BATTERY97", "op": "decision_upsert",
         "proponente_id": "auditor-hq@fase62",
         "title": "Las 97 visibles en Flujo: cada prueba con su check, desde el artefacto de la corrida"},
        {"edges": [{"destino": "tgd_taller_write", "origen": "ADR-HQ-FLOW-BATTERY97", "tipo_arista": "autoriza"}], "op": "dependency_add"},
        {"composicion": json.dumps({"sha256": SHA, "changeset_id": CID, "motivo": "panel Las 97 desde artefacto de corrida (/api/files/read) con check por prueba; sin-dato declarado si no hay artefacto", "ref_decision": "ADR-HQ-FLOW-BATTERY97"}, ensure_ascii=False),
         "op": "store_record_upsert", "registro": f"file:{REL}", "store_id": "tgd_taller_write"},
        {"op": "task_upsert", "tareas": [{
            "changeset_id": CID,
            "criterio_completitud": "E2E navegador: panel con 97 pruebas + grupos, meta de ultima corrida, muestras con check correcto; node --check ok",
            "estado": "completada", "evidencia": "estado/SPECS_V62/SANDBOX_SLICE_V.log",
            "fase": "F22-Q-V62", "id": "TAREA-HQ-FLOW-BATTERY97",
            "objetivo": "Mostrar las 97 pruebas de la bateria en Flujo con su check, desde el artefacto vivo",
            "prioridad": 1}]},
    ],
    "rentabilidad": {"negativa": "Si el panel muestra una prueba o un check que el artefacto no respalda, se revierte el panel: la visibilidad no compra veracidad.",
                     "unidad_util": True},
    "spec_version": "1.0",
}
out = Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_{CID}_battery97.json')
out.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print('spec battery97 escrita cid', CID, 'gsh', GSH[:12])
