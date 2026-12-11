from pathlib import Path
p = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\govern_slice.py')
t = p.read_text(encoding='utf-8')
ENTRY = """    '15': dict(
        decision_id='ADR-HQ-HASH-STREAM',
        title='Hashing canónico en streaming (mismos bytes, sin materializar el dump)',
        txt=('hash_tabla_where y state_hash materializaban la carga completa (join gigante + query '
             'LIMIT 0 extra para las columnas) en cada llamada. Ahora hashean por filas con los mismos '
             'separadores y prefijos, alimentados desde un generador _dump_partes compartido con '
             'dump_canonico (que conserva su salida de texto para compatibilidad). Sandbox: GSH y '
             'hash_tabla de 4 tablas byte a byte identicos antes/despues; defect_log (el diario grande) '
             '0,46s -> 0,38s y state_hash 0,06s -> 0,05s. Sin cambio de identidad: el GSH publicado no '
             'se mueve ni un bit.'),
        motivo='F22-Q-V62 algoritmo 1.5: hashing canonico en streaming (digests identicos, defect_log 0.46->0.38s)',
        task_id='TAREA-HQ-HASH-STREAM',
        objetivo='Hashear en streaming sin materializar dumps ni cargas canonicas completas',
        criterio='GSH y hash_tabla identicos antes/despues en las tablas medidas; validate VERDE post-amend',
        evidencia='estado/SPECS_V62/SANDBOX_15.log',
        negativa='Si un digest difiere en un bit, se revierte: la identidad del sistema no se negocia por velocidad.',
        proof_log='BATERIA_V62_15.log', proof_bateria='2/2',
        extras_nodos=['ADR-014', 'ADR-016', 'ADR-019', 'ADR-033', 'ADR-035', 'ADR-037', 'ADR-042', 'ADR-053', 'ADR-068', 'ADR-069', 'ADR-074', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'ADR-HQ-BAT-SOLO-D', 'ADR-HQ-MICROTEST-FIX', 'ADR-HQ-FRESCO-DB', 'ADR-HQ-MOLDE-VIVO', 'ADR-HQ-MOLDE-CIERRE-GENESIS', 'ADR-HQ-EXTRAER-TREE', 'ADR-HQ-FAM-OVERLAP', 'ADR-HQ-WORKERS-CORES', 'ADR-HQ-PERFIL-AGNOSTICO', 'ADR-HQ-FAM-PARALELAS', 'ADR-HQ-PYCACHE-HASH', 'ADR-HQ-CHECK54-TREE', 'ADR-HQ-OBS2-DERIVE', 'ADR-HQ-EXTRAER-HASH', 'ADR-HQ-IMPACT-1PASS', 'ADR-MICROTEST-CTX', 'tgd_amend.py', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK', 'tgd_doc_status.py', 'tgd_epistemic_status.py', 'tgd_generate_views.py']),
"""
marker = "\n}\n\n\ndef run("
assert marker in t and "'15': dict(" not in t
t = t.replace(marker, "\n" + ENTRY + "}\n\n\ndef run(", 1)
p.write_text(t, encoding='utf-8')
print('slice 15 insertado')
