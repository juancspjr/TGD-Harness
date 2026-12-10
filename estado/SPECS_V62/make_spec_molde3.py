import json, sqlite3, hashlib
from pathlib import Path
DB = r'C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db'
c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
GSH = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()[0]
MAXID = c.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
CID = MAXID + 1
BASE = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2096_molde2.json').read_text(encoding='utf-8'))['impacto']
LOG = Path(r'C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_SLICE_S.log')
LOG_SHA = hashlib.sha256(LOG.read_bytes()).hexdigest()
spec = {
    "battery_proof": {"bateria": "hijo-72/72", "gsh": GSH, "log": "BATERIA_V62_SLICE_S.log", "log_sha256": LOG_SHA},
    "expect_hash": GSH,
    "impacto": {"no_visibles": BASE["no_visibles"],
                "nodos": sorted(set(BASE["nodos"]) | {'ADR-HQ-PERFIL-DOMINIO', 'ADR-HQ-CHECK54-TREE', 'ADR-HQ-FAM-PARALELAS', 'ADR-HQ-MOLDE-CIERRE-GENESIS', 'ADR-HQ-OBS2-DERIVE', 'ADR-HQ-PYCACHE-HASH'}),
                "nodos_transitivos": BASE["nodos_transitivos"]},
    "motivo": "F22-Q-V62 molde: sincronizar nucleo con motor mejorado (extraer-tree, familias, workers, hash-pyc, check54-tree, perfil) — hijo fresco 72/72",
    "operations": [
        {"decision_txt": ("El nucleo de taller/instalador se sincroniza con el motor vivo tras las mejoras "
                          "gobernadas (#2091 extraer-tree, #2092/#2097 familias, #2093 workers, #2098 pycache "
                          "hash-validado en la bateria del hijo, #2099 check54-tree, #2101 checks de perfil): "
                          "los 90 modulos vivos + 4 de genesis con sus parches de #2096 intactos + frontend vivo. "
                          "Instalacion fresca medida desde staging: rc=0, refuerzos R1-R8 VERDE, micro-test 9/9 y "
                          "validate del hijo 72/72 VERDE (dominio en NO_APLICA declarado por perfil, exigible con "
                          "PERFIL_EXIGIR_DOMINIO=1 cuando el proyecto declare su dominio). DEUDA-MOLDE-VIVO-72 se "
                          "cierra: lo estructural lo resuelve la genesis v2 (#2096) y lo de dominio queda como "
                          "opt-in de perfil por proyecto, sin plantillas sembradas. Hijos existentes sin cambios."),
         "domain": "arquitectura", "estado": "accepted", "evaluador_id": "auditor-dominio@fase236",
         "fecha": "2026-12-10", "id": "ADR-HQ-MOLDE-SYNC-V62", "op": "decision_upsert",
         "proponente_id": "auditor-hq@fase62",
         "title": "Molde sincronizado con el motor mejorado V62 (hijo fresco 72/72, deuda cerrada)"},
        {"edges": [{"destino": "tgd_taller_write", "origen": "ADR-HQ-MOLDE-SYNC-V62", "tipo_arista": "autoriza"}], "op": "dependency_add"},
        {"op": "debt_update", "id": "DEUDA-MOLDE-VIVO-72", "estado": "cerrada",
         "nota": " [2026-12-10 · sync V62] Cerrada: genesis v2 (#2096) resolvio lo estructural (NEW-02/03, PREFLIGHT, F09, H01, OBS-1) y #2101 declaro el dominio NO_APLICA por perfil agnostico con opt-in PERFIL_EXIGIR_DOMINIO; hijo fresco 72/72 VERDE medido. El dominio de cada proyecto se exige cuando el declara su ventana/bindings (sin plantillas del molde)."},
        {"op": "task_upsert", "tareas": [{
            "changeset_id": CID,
            "criterio_completitud": "Instalacion fresca desde nucleo sincronizado rc=0 + hijo 72/72 VERDE + taller validate VERDE tras amend",
            "estado": "completada", "evidencia": "estado/SPECS_V62/SANDBOX_SLICE_S.log",
            "fase": "F22-Q-V62", "id": "TAREA-HQ-MOLDE-SYNC-V62",
            "objetivo": "Sincronizar el nucleo con el motor mejorado V62 y cerrar DEUDA-MOLDE-VIVO-72",
            "prioridad": 1}]},
    ],
    "rentabilidad": {"negativa": "Si una instalacion fresca desde este nucleo no nace 72/72 o toca la exigencia del taller, se revierte a #2096 y la deuda se reabre con el detalle medido.",
                     "unidad_util": True},
    "spec_version": "1.0",
}
spec['impacto']['nodos'] = [n for n in spec['impacto']['nodos'] if n != 'dad']
out = Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_{CID}_molde3.json')
out.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print('spec molde3 escrita cid', CID, 'gsh', GSH[:12])
