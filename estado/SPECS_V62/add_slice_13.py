from pathlib import Path
p = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\govern_slice.py')
t = p.read_text(encoding='utf-8')
ENTRY = """    '13': dict(
        decision_id='ADR-HQ-CHECKPOINTS-PRELOAD',
        title='CHECKPOINTS: precarga única por verificar() (cobertura/artefactos/cuerpos/findings/rowids)',
        txt=('verificar() de checkpoints releía lo mismo varias veces: cobertura y artefactos por bloque '
             'con query por bloque en la cadena, cuerpos parseados en cadena y otra vez en artefactos, '
             '_canon dos veces por bloque, _existe+SELECT por artefacto, rowids por intervalo con '
             '_max_rowid repetido y conteo de abiertas por intervalo, y estado_sesiones dos veces entre '
             'verificar() y check(). Ahora _precargar_cp carga todo una vez y lo comparte (parametros '
             'opcionales _previo en las funciones publicas, firmas compatibles); _verificar_full devuelve '
             'problemas+reporte calculando estado_sesiones una sola vez. Sandbox: listas de problemas '
             'reales y plantadas (hash roto, cobertura borrada, sha roto) byte a byte identicas antes/'
             'despues; verificar() 1,92s -> 1,28s.'),
        motivo='F22-Q-V62 algoritmo 1.3+1.4: CHECKPOINTS con precarga unica por verificar (1.92->1.28s, listas identicas)',
        task_id='TAREA-HQ-CHECKPOINTS-PRELOAD',
        objetivo='Eliminar las releuras por bloque/intervalo en la verificacion de checkpoints',
        criterio='Problemas reales y plantados identicos; verificar 1.92->1.28s; validate VERDE post-amend',
        evidencia='estado/SPECS_V62/SANDBOX_13.log',
        negativa='Si una lista de problemas difiere en un codigo, se revierte: la precarga no puede cambiar veredictos.',
        proof_log='BATERIA_V62_13.log', proof_bateria='2/2',
        extras_nodos=['ADR-014', 'ADR-016', 'ADR-019', 'ADR-033', 'ADR-035', 'ADR-037', 'ADR-042', 'ADR-053', 'ADR-068', 'ADR-069', 'ADR-074', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'ADR-HQ-BAT-SOLO-D', 'ADR-HQ-MICROTEST-FIX', 'ADR-HQ-FRESCO-DB', 'ADR-HQ-MOLDE-VIVO', 'ADR-HQ-MOLDE-CIERRE-GENESIS', 'ADR-HQ-EXTRAER-TREE', 'ADR-HQ-FAM-OVERLAP', 'ADR-HQ-WORKERS-CORES', 'ADR-HQ-PERFIL-AGNOSTICO', 'ADR-HQ-FAM-PARALELAS', 'ADR-HQ-PYCACHE-HASH', 'ADR-HQ-CHECK54-TREE', 'ADR-HQ-OBS2-DERIVE', 'ADR-HQ-EXTRAER-HASH', 'ADR-HQ-IMPACT-1PASS', 'ADR-HQ-HASH-STREAM', 'ADR-MICROTEST-CTX', 'tgd_amend.py', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK', 'tgd_doc_status.py', 'tgd_epistemic_status.py', 'tgd_generate_views.py']),
"""
marker = "\n}\n\n\ndef run("
assert marker in t and "'13': dict(" not in t
t = t.replace(marker, "\n" + ENTRY + "}\n\n\ndef run(", 1)
p.write_text(t, encoding='utf-8')
print('slice 13 insertado')
