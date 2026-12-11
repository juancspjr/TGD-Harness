from pathlib import Path
p = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\govern_slice.py')
t = p.read_text(encoding='utf-8')
ENTRY = """    '11': dict(
        decision_id='ADR-HQ-EXTRAER-HASH',
        title='extraer_contrato reusa el hash AST cacheado (sin re-hashear)',
        txt=('extraer_contrato calculaba _sha_desde_arbol(tree) siempre, aunque ast_sha256 ya habia '
             'calculado y cacheado ese mismo hash en el proceso (doble hash por archivo en F09 y en cada '
             'amend con contract_sync). Ahora hash_codigo sale de ast_sha256(ruta): mismo valor por '
             'construccion (misma funcion sobre el mismo arbol), cache-hit tras el primer calculo. '
             'Sandbox: huellas de contrato identicas en 89/90 archivos (la unica distinta es '
             'tgd_contract_scan.py por su propio edit, que re-ancla contract_sync) y extraccion x90 en '
             'caliente de 1,09s a 0,26s.'),
        motivo='F22-Q-V62 algoritmo 1.1: extraer_contrato reusa ast_sha256 cacheado (huellas 89/90, 1.09->0.26s)',
        task_id='TAREA-HQ-EXTRAER-HASH',
        objetivo='Eliminar el doble hash AST por archivo en extraer_contrato reusando ast_sha256',
        criterio='Huellas identicas 89/90; extraer x90 1.09->0.26s; validate VERDE post-amend cronometrado',
        evidencia='estado/SPECS_V62/SANDBOX_11.log',
        negativa='Si una huella difiere mas alla del propio archivo editado, se revierte: el reuso no puede cambiar contratos.',
        proof_log='BATERIA_V62_11.log', proof_bateria='2/2',
        extras_nodos=['ADR-014', 'ADR-016', 'ADR-019', 'ADR-033', 'ADR-035', 'ADR-037', 'ADR-042', 'ADR-053', 'ADR-068', 'ADR-069', 'ADR-074', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'ADR-HQ-BAT-SOLO-D', 'ADR-HQ-MICROTEST-FIX', 'ADR-HQ-FRESCO-DB', 'ADR-HQ-MOLDE-VIVO', 'ADR-HQ-MOLDE-CIERRE-GENESIS', 'ADR-HQ-EXTRAER-TREE', 'ADR-HQ-FAM-OVERLAP', 'ADR-HQ-WORKERS-CORES', 'ADR-HQ-PERFIL-AGNOSTICO', 'ADR-HQ-FAM-PARALELAS', 'ADR-HQ-PYCACHE-HASH', 'ADR-HQ-CHECK54-TREE', 'ADR-HQ-OBS2-DERIVE', 'ADR-MICROTEST-CTX', 'tgd_amend.py', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK', 'tgd_doc_status.py', 'tgd_epistemic_status.py']),
"""
marker = "\n}\n\n\ndef run("
assert marker in t and "'11': dict(" not in t
t = t.replace(marker, ",\n" + ENTRY + "}\n\n\ndef run(", 1) if False else t.replace(marker, "\n" + ENTRY + "}\n\n\ndef run(", 1)
p.write_text(t, encoding='utf-8')
print('slice 11 insertado')
