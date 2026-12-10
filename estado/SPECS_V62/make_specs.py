import json, sqlite3
from pathlib import Path

DB = r'C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db'
c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
BASE_IMPACTO = json.loads(c.execute("SELECT spec_json FROM changeset_spec WHERE changeset_id=2079").fetchone()[0])['impacto']
GSH = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()[0]
MAXID = c.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
print('GSH vivo', GSH, 'max_id', MAXID)

import hashlib
LOG = Path(r'C:\Users\juancarlos\TGD\estado\BATERIA_HQ_ALGO2.log')
LOG_SHA = hashlib.sha256(LOG.read_bytes()).hexdigest()
EQUIV = Path(r'C:\Users\juancarlos\TGD\estado\PROTO_BATERIA\EQUIV_SOLO_REAL.log')
EQUIV_SHA = hashlib.sha256(EQUIV.read_bytes()).hexdigest()
print('bat_log_sha', LOG_SHA[:12], 'equiv_sha', EQUIV_SHA[:12])


def spec2080():
    cid = MAXID + 1
    assert cid == 2080, cid
    return {
        "battery_proof": {"bateria": "97/97", "gsh": GSH, "log": "BATERIA_HQ_ALGO2.log", "log_sha256": LOG_SHA},
        "expect_hash": GSH,
        "impacto": {"no_visibles": BASE_IMPACTO["no_visibles"],
                    "nodos": sorted(set(BASE_IMPACTO["nodos"]) | {'ADR-003', 'ADR-006', 'ADR-010', 'ADR-012', 'ADR-015', 'ADR-017', 'ADR-024', 'ADR-027', 'ADR-058', 'ADR-HQ-ADV-LOADONCE', 'tgd_amend_ops.py', 'tgd_apply_change.py', 'tgd_battery.py', 'tgd_checks_v2.py', 'tgd_connections_check.py', 'tgd_diagnostic_check.py', 'tgd_dict_check.py', 'tgd_instrument_write.py', 'tgd_manifest.py', 'tgd_obs.py', 'tgd_panel_check.py', 'tgd_pattern_arbiter.py', 'tgd_tasks_check.py', 'tgd_telemetry.py', 'tgd_validate.py', 'tgd_contract_scan.py'}),
                    "nodos_transitivos": sorted(set(BASE_IMPACTO["nodos_transitivos"]) | {'tgd_capability_registry.py'})},
        "motivo": "F22-Q-V62 batería: tgd_validate --solo <checks> (subconjunto declarado, default los 72 intacto) + excepción de techo 60000 declarada para tgd_validate.py",
        "operations": [
            {"decision_txt": ("tgd_validate.py acepta --solo ID[,ID...] (o --solo=ID): corre exactamente los checks pedidos, "
                              "con el mismo código y el mismo detalle por check; el denominador del veredicto es lo corrido "
                              "(sin flag: 72, comportamiento histórico). Id desconocido = exit 2 explícito, sin veredicto. "
                              "Medido en copia desechable (estado/PROTO_BATERIA/EQUIV_SOLO_REAL.log): detalle idéntico "
                              "full-vs-solo en NEW-02, H02, NEW-01, H01, F09 y ANTI-HARDCODEO; full 20,35 s vs solo NEW-02 "
                              "6,97 s y ANTI-HARDCODEO 2,66 s en la misma copia. Excepción de techo: tgd_validate.py medía "
                              "57307/57344 B — el flag no cabe en el techo vigente; se declara limite_tamano 60000 en "
                              "LIMITES_POR_ARCHIVO en este mismo changeset (precedente ADR-CHECKPOINTS-BISECT). La batería "
                              "adversarial consume el flag por caso en los slices siguientes; el uso humano sin flag no cambia."),
             "domain": "arquitectura", "estado": "accepted", "evaluador_id": "auditor-dominio@fase236",
             "fecha": "2026-12-10", "id": "ADR-HQ-VALIDATE-SOLO", "op": "decision_upsert",
             "proponente_id": "auditor-hq@fase62",
             "title": "validate --solo: subconjunto declarado de checks para la batería, default intacto"},
            {"edges": [{"destino": "tgd_taller_write", "origen": "ADR-HQ-VALIDATE-SOLO", "tipo_arista": "autoriza"}], "op": "dependency_add"},
            {"op": "contract_sync"},
            {"op": "task_upsert", "tareas": [{
                "changeset_id": cid,
                "criterio_completitud": "EQUIV_OK en copia desechable: detalle full==solo en 6 checks; id desconocido exit 2; validate VERDE tras contract_sync",
                "estado": "completada", "evidencia": "estado/PROTO_BATERIA/EQUIV_SOLO_REAL.log",
                "fase": "F22-Q-V62", "id": "TAREA-HQ-VALIDATE-SOLO",
                "objetivo": "validate --solo declarado para acelerar la batería sin cambiar el default de 72 checks",
                "prioridad": 1}]},
        ],
        "rentabilidad": {"negativa": "Si el detalle de un check difiere entre full y solo, se revierte el flag: el subconjunto no puede cambiar veredictos.",
                         "unidad_util": True},
        "spec_version": "1.0",
    }


if __name__ == "__main__":
    out = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2080_validate_solo.json')
    out.write_text(json.dumps(spec2080(), ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print('spec escrita', out)
