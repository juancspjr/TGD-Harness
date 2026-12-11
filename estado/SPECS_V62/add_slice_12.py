from pathlib import Path
p = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\govern_slice.py')
t = p.read_text(encoding='utf-8')
ENTRY = """    '12': dict(
        decision_id='ADR-HQ-IMPACT-1PASS',
        title='IMPACT-EVIDENCE en una pasada (sets precargados, spec parseada una vez)',
        txt=('tgd_instrument_check ejecutaba ~3.000 queries puntuales (una por changeset en contexto, otra '
             'en impacto, otra en cobertura) y parseaba cada spec dos veces: medido 1,54s de su tiempo en '
             '2.278 executes. Ahora una sola precarga compartida (ids aplicados ordenados, set de sesiones, '
             'set de impact_analyses, specs parseadas una vez con centinela de ilegible) alimenta los tres '
             'checks, con firmas publicas intactas y ramas de error preservadas (ilegible: impacto salta, '
             'cobertura cuenta spec_ilegible). Sandbox: listas reales y plantadas (sin sesion, sin impacto, '
             'sin spec, spec corrupta) byte a byte identicas antes/despues; tiempo real 1,54s -> 0,29s.'),
        motivo='F22-Q-V62 algoritmo 1.2: IMPACT-EVIDENCE una pasada con preloads (1.54->0.29s, listas identicas)',
        task_id='TAREA-HQ-IMPACT-1PASS',
        objetivo='Eliminar el N+1 de IMPACT-EVIDENCE con una precarga compartida entre sus tres checks',
        criterio='Listas reales y plantadas identicas; tiempo 1.54->0.29s; validate VERDE post-amend',
        evidencia='estado/SPECS_V62/SANDBOX_12.log',
        negativa='Si una lista difiere en un solo id, se revierte: la pasada unica no puede cambiar gaps.',
        proof_log='BATERIA_V62_12.log', proof_bateria='2/2',
        extras_nodos=['ADR-014', 'ADR-016', 'ADR-019', 'ADR-033', 'ADR-035', 'ADR-037', 'ADR-042', 'ADR-053', 'ADR-068', 'ADR-069', 'ADR-074', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'ADR-HQ-BAT-SOLO-D', 'ADR-HQ-MICROTEST-FIX', 'ADR-HQ-FRESCO-DB', 'ADR-HQ-MOLDE-VIVO', 'ADR-HQ-MOLDE-CIERRE-GENESIS', 'ADR-HQ-EXTRAER-TREE', 'ADR-HQ-FAM-OVERLAP', 'ADR-HQ-WORKERS-CORES', 'ADR-HQ-PERFIL-AGNOSTICO', 'ADR-HQ-FAM-PARALELAS', 'ADR-HQ-PYCACHE-HASH', 'ADR-HQ-CHECK54-TREE', 'ADR-HQ-OBS2-DERIVE', 'ADR-HQ-EXTRAER-HASH', 'ADR-MICROTEST-CTX', 'tgd_amend.py', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK', 'tgd_doc_status.py', 'tgd_epistemic_status.py']),
"""
marker = "\n}\n\n\ndef run("
assert marker in t and "'12': dict(" not in t
t = t.replace(marker, "\n" + ENTRY + "}\n\n\ndef run(", 1)
p.write_text(t, encoding='utf-8')
print('slice 12 insertado')
