import json, sqlite3, hashlib
from pathlib import Path
DB = r'C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db'
c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
GSH = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()[0]
MAXID = c.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
assert MAXID + 1 == 2096, MAXID
IMPACTO = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2090_molde.json').read_text(encoding='utf-8'))['impacto']
LOG = Path(r'C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_SLICE_L.log')
LOG_SHA = hashlib.sha256(LOG.read_bytes()).hexdigest()
spec = {
    "battery_proof": {"bateria": "hijo-68/72", "gsh": GSH, "log": "BATERIA_V62_SLICE_L.log", "log_sha256": LOG_SHA},
    "expect_hash": GSH,
    "impacto": {"no_visibles": IMPACTO["no_visibles"],
                "nodos": sorted(set(IMPACTO["nodos"]) | {'ADR-HQ-EXTRAER-TREE', 'ADR-HQ-FAM-OVERLAP', 'ADR-HQ-MOLDE-VIVO', 'ADR-HQ-PERFIL-AGNOSTICO', 'ADR-HQ-WORKERS-CORES', 'REGISTRO:DEUDAS'}),
                "nodos_transitivos": IMPACTO["nodos_transitivos"]},
    "motivo": "F22-Q-V62 molde: genesis v2 (manifiesto publicado, entrega ZIP real, dataset reconciliado con secuencia, vistas finales) — hijo fresco 68/72",
    "operations": [
        {"decision_txt": ("La genesis del molde (tgd_activar_hijo, solo en el núcleo) se corrige en los puntos "
                          "medidos uno a uno instalando desde staging: (1) el manifiesto se publica de verdad "
                          "(--publicar tras regenerar vistas; sin flag solo imprimía ayuda y NEW-02 nacía roto); "
                          "(2) la entrega OBS-1 es un ZIP real en el padre del proyecto (donde OBS-1 lo busca) "
                          "con el manifiesto publicado dentro, registrado con su sha — no el sha del .db; "
                          "(3) el dataset PREFLIGHT nace reconciliado 0=0 CON reset de la secuencia "
                          "AUTOINCREMENT (borrar filas sin reset descuadra el conteo para siempre, medido en "
                          "el micro-test del hijo); (4) vistas/índice/manifiesto finales DESPUÉS de entrega y "
                          "reconciliación (TGD_07 los cuenta: generarlos antes los deja rancios, H01); "
                          "(5) ssot_meta.ADAPTER_MIGRADOS sembrado en fundación (la lista que el scan vivo "
                          "exige como fuente, F09). Instalación fresca medida: rc=0, pared cazada+aplicada, "
                          "refuerzos VERDE, micro-test 9/9, hijo 68/72 — los 4 rojos restantes son dominio "
                          "propio del proyecto (A01/A03/CAP-01/CAP-05), que no se siembran (sin plantillas): "
                          "los declara la gobernanza de cada hijo y quedan en DEUDA-MOLDE-VIVO-72 revisada."),
         "domain": "arquitectura", "estado": "accepted", "evaluador_id": "auditor-dominio@fase236",
         "fecha": "2026-12-10", "id": "ADR-HQ-MOLDE-CIERRE-GENESIS", "op": "decision_upsert",
         "proponente_id": "auditor-hq@fase62",
         "title": "Génesis v2 del molde: manifiesto, entrega ZIP, dataset reconciliado y publicación final"},
        {"edges": [{"destino": "tgd_taller_write", "origen": "ADR-HQ-MOLDE-CIERRE-GENESIS", "tipo_arista": "autoriza"}], "op": "dependency_add"},
        {"op": "debt_update", "id": "DEUDA-MOLDE-VIVO-72", "estado": "declarada",
         "nota": " [2026-12-10 · genesis v2 #2096] Resueltos en la genesis: NEW-02, NEW-03, PREFLIGHT, F09, H01, OBS-1, AGENTS-NUCLEO, HIJO-VERIFIED (hijo fresco 68/72). Restan solo dominio propio: A01 (quien testea al tester), A03 (SLA/fallback humano), CAP-01 (mapa C01-C05), CAP-05 (excepcion de techo centinela) — los declara cada hijo en su gobernanza, sin plantillas del molde."},
        {"op": "task_upsert", "tareas": [{
            "changeset_id": 2096,
            "criterio_completitud": "Instalacion fresca desde nucleo #2096: rc=0 + refuerzos VERDE + microtest 9/9 + hijo 68/72 (solo dominio); taller validate VERDE tras amend",
            "estado": "completada", "evidencia": "estado/SPECS_V62/SANDBOX_SLICE_L.log",
            "fase": "F22-Q-V62", "id": "TAREA-HQ-MOLDE-CIERRE-GENESIS",
            "objetivo": "Cerrar la genesis del molde vivo: manifiesto, entrega ZIP, dataset y publicacion final",
            "prioridad": 1}]},
    ],
    "rentabilidad": {"negativa": "Si la instalacion fresca desde este nucleo no completa fail-closed o el hijo baja de 68/72, se revierte el nucleo a #2090 y la genesis queda como proyecto de regeneracion de semilla.",
                     "unidad_util": True},
    "spec_version": "1.0",
}
out = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2096_molde2.json')
out.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print('spec molde2 escrita, GSH', GSH, 'log_sha', LOG_SHA[:12])
