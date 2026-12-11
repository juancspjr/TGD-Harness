import json, sqlite3, hashlib
from pathlib import Path
DB = r'C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db'
c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
GSH = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()[0]
MAXID = c.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
CID = MAXID + 1
BASE = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2104_flow2.json').read_text(encoding='utf-8'))['impacto']
LOG = Path(r'C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_FINAL5.log')
LOG_SHA = hashlib.sha256(LOG.read_bytes()).hexdigest()
REL = '10_Frontend/ui/views/flow.mjs'
SHA = hashlib.sha256((Path(r'C:\Users\juancarlos\TGD\taller') / REL).read_bytes()).hexdigest()
spec = {
    "battery_proof": {"bateria": "97/97", "gsh": GSH, "log": "BATERIA_V62_FINAL5.log", "log_sha256": LOG_SHA},
    "expect_hash": GSH,
    "impacto": {"no_visibles": BASE["no_visibles"],
                "nodos": sorted(set(BASE["nodos"]) | {'ADR-HQ-FLOW-BASELINE'}),
                "nodos_transitivos": BASE["nodos_transitivos"]},
    "motivo": "F22-Q-V62 frontend UX: Flujo entendible para no-tecnicos (intro guiada, strip clicable a evidencia, niveles y etiquetas llanas, procesos agrupados)",
    "operations": [
        {"decision_txt": ("La vista Flujo gana la capa de lectura para quien no sabe nada (propuestas U1-U6 en "
                          "estado/HQ_234/FLOW_UX_V62.md), sin tocar backend ni datos: intro guiada en 3 preguntas "
                          "en el panel de etapas; tarjetas del strip clicables a su evidencia (validate/criteria "
                          "a #/audit) con nombre de artefacto visible y sha en el titulo (el que ya servia "
                          "metrics.check); niveles DFD con nombre llano conservando el id (N1 Procesos, "
                          "N2 Procesos y modulos, N3 Modulos y archivos); tabla de Procesos agrupada TGD vs "
                          "otros dominios sembrados con el criterio impreso; etiquetas de evento en llano en la "
                          "estela y en el recorrido; badge de cambios sellados con el total vivo del snapshot. "
                          "Verificado en navegador sobre 7431 (sandbox slice U): todo numero visible deriva de "
                          "snapshot/metricas/artefactos ya servidos; nada nuevo se teclea."),
         "domain": "arquitectura", "estado": "accepted", "evaluador_id": "auditor-dominio@fase236",
         "fecha": "2026-12-10", "id": "ADR-HQ-FLOW-UX", "op": "decision_upsert",
         "proponente_id": "auditor-hq@fase62",
         "title": "Flujo entendible: intro guiada, evidencia a un clic y etiquetas llanas (solo presentación)"},
        {"edges": [{"destino": "tgd_taller_write", "origen": "ADR-HQ-FLOW-UX", "tipo_arista": "autoriza"}], "op": "dependency_add"},
        {"composicion": json.dumps({"sha256": SHA, "changeset_id": CID, "motivo": "UX llana: intro 3 preguntas, strip clicable a evidencia, niveles/etiquetas/procesos llanos y agrupados", "ref_decision": "ADR-HQ-FLOW-UX"}, ensure_ascii=False),
         "op": "store_record_upsert", "registro": f"file:{REL}", "store_id": "tgd_taller_write"},
        {"op": "task_upsert", "tareas": [{
            "changeset_id": CID,
            "criterio_completitud": "E2E navegador: intro visible, strip con links+artefacto, niveles llanos, procesos agrupados, tags llanos; node --check ok",
            "estado": "completada", "evidencia": "estado/SPECS_V62/SANDBOX_SLICE_U.log",
            "fase": "F22-Q-V62", "id": "TAREA-HQ-FLOW-UX",
            "objetivo": "Hacer la vista Flujo clara e intuitiva para usuario no tecnico sin perder veracidad",
            "prioridad": 1}]},
    ],
    "rentabilidad": {"negativa": "Si una etiqueta llana esconde un dato (denominador, gsh, estado), se revierte el archivo: la claridad no compra veracidad.",
                     "unidad_util": True},
    "spec_version": "1.0",
}
out = Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_{CID}_flow3.json')
out.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print('spec flow3 escrita cid', CID, 'gsh', GSH[:12])
