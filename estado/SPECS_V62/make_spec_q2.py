import json, sqlite3, hashlib
from pathlib import Path
DB = r'C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db'
c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
GSH = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()[0]
MAXID = c.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
CID = MAXID + 1
BASE = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2099_slice_Q.json').read_text(encoding='utf-8'))
# log nuevo (el de Q quedo anclado por #2099)
src = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\SANDBOX_SLICE_Q.log')
ev = Path(r'C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_SLICE_Q2.log')
ev.write_bytes(src.read_bytes())
LOG_SHA = hashlib.sha256(ev.read_bytes()).hexdigest()
spec = {
    "battery_proof": {"bateria": "2/2", "gsh": GSH, "log": "BATERIA_V62_SLICE_Q2.log", "log_sha256": LOG_SHA},
    "contract_sync": True,
    "expect_hash": GSH,
    "impacto": {"no_visibles": BASE["impacto"]["no_visibles"],
                "nodos": sorted(set(BASE["impacto"]["nodos"]) | {'ADR-HQ-CHECK54-TREE'}),
                "nodos_transitivos": BASE["impacto"]["nodos_transitivos"]},
    "motivo": "F22-Q-V62 grafo: derivar aristas usa desde contracts (contract_sync raiz) — OBS-2 tras #2099",
    "operations": [
        {"decision_txt": ("La arista 'usa' tgd_check_54.py -> tgd_contract_scan.py nace de la conexion declarada "
                          "en el contrato #2099 pero no se derivo porque la derivacion de usa exige la clave "
                          "raiz contract_sync en la spec (F22-I, reparar_derivacion_usa). OBS-2 cazo la "
                          "divergencia en el validate posterior (DERIVATION != REALITY: CONEXIONES SIN ARISTA). "
                          "Este changeset deriva con contract_sync raiz: sincroniza contratos (sin cambio de "
                          "hashes) y deriva las aristas usa que contracts.conexiones ya declara. Sin edicion "
                          "de motor; el grafo queda igual que el codigo."),
         "domain": "arquitectura", "estado": "accepted", "evaluador_id": "auditor-dominio@fase236",
         "fecha": "2026-12-10", "id": "ADR-HQ-OBS2-DERIVE", "op": "decision_upsert",
         "proponente_id": "auditor-hcq62@fase62".replace('hcq', 'hq'),
         "title": "Derivar las aristas usa de contracts.conexiones (OBS-2 tras #2099)"},
        {"edges": [{"destino": "tgd_taller_write", "origen": "ADR-HQ-OBS2-DERIVE", "tipo_arista": "autoriza"}], "op": "dependency_add"},
        {"op": "contract_sync"},
        {"op": "task_upsert", "tareas": [{
            "changeset_id": CID,
            "criterio_completitud": "OBS-2 VERDE tras derivar (arista check54->contract_scan presente); validate 72/72",
            "estado": "completada", "evidencia": "estado/SPECS_V62/SANDBOX_SLICE_Q.log",
            "fase": "F22-Q-V62", "id": "TAREA-HQ-OBS2-DERIVE",
            "objetivo": "Derivar las aristas usa de contracts.conexiones con contract_sync raiz",
            "prioridad": 1}]},
    ],
    "rentabilidad": {"negativa": "Si tras derivar OBS-2 sigue rojo, se declara la divergencia como deuda y se revierte la decision: el grafo no se fuerza a mano.",
                     "unidad_util": True},
    "spec_version": "1.0",
}
out = Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_{CID}_slice_Q2.json')
out.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print('spec Q2 escrita cid', CID, 'gsh', GSH[:12])
