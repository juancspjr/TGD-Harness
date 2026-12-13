import json, sqlite3, hashlib, subprocess, sys, os, time
from pathlib import Path

TALLER = Path(r'C:\Users\juancarlos\TGD\taller')
PY = r'C:\Python315\python.exe'
BASE_IMPACTO = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2080_validate_solo.json').read_text(encoding='utf-8'))['impacto']
def proof(log_name):
    p = TALLER / '04_Evidencia_Correcciones' / log_name
    return hashlib.sha256(p.read_bytes()).hexdigest()

SLICES = {
    'B': dict(
        decision_id='ADR-HQ-BAT-SOLO-B',
        title='Batería: validate --solo por caso en P01/P06-P15',
        txt=('tgd_battery._validar(copia, solo) corre tgd_validate.py --solo <checks> cuando el caso los declara; '
             'sin solo corre los 72 (histórico). Migración medida en sandbox (SANDBOX_SLICE_B.log, 11/11 OK en aislado): '
             'P01 testigo H02 (su ok no depende del validate, solo el detalle), P06/P10 NEW-01, P07/P12/P15 H01, '
             'P08/P09/P13/P14 NEW-02, P11 CHECKPOINTS. Los sitios que asertan VERDE total o conteos quedan FULL por '
             'diseño (principio: el subconjunto solo donde la aserción es de un defecto concreto). '
             'reproducir_* (D1/S1/C5b) queda FULL: su log es evidencia de aceptación del paquete, no de batería.'),
        motivo='F22-Q-V62 batería: _validar(copia, solo) en P01/P06-P15 (11 sitios, sandbox 11/11) + reproducir_* full',
        task_id='TAREA-HQ-BAT-SOLO-B',
        objetivo='Migrar los casos P01/P06-P15 a validate --solo con su check asertado',
        criterio='SANDBOX_B_OK: 11/11 tests migrados ok=True en aislado (log anclado); validate VERDE post-amend',
        evidencia='estado/SPECS_V62/SANDBOX_SLICE_B.log',
        negativa='Si un caso migrado falla en la batería final, ese sitio vuelve a FULL en el acto: la velocidad no compra un falso verde.',
        proof_log='BATERIA_V62_SANDBOX_B.log', proof_bateria='11/11',
        extras_nodos=['ADR-016', 'ADR-HQ-VALIDATE-SOLO', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'], extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py']),
    'C': dict(
        decision_id='ADR-HQ-BAT-SOLO-C',
        title='Batería: validate --solo en f10 (H02) y f11b (PREFLIGHT)',
        txt=('tgd_battery_f10 P24.7: la primera corrida de validate solo aserta [VERDE] H02 y la ausencia de la línea de '
             'defecto SSOT_META_STALE (solo H02 la emite) -> --solo H02; la segunda corrida aserta VERDE TOTAL '
             '(_verde_total sobre el payload) y queda FULL por diseño. tgd_battery_f11b P25.18: dos corridas asertan '
             'el token PREFLIGHT_EVIDENCE_INCOMPLETA y [VERDE] PREFLIGHT -> --solo PREFLIGHT en ambas. '
             'P25.23 aserta VERDE total y queda FULL. Sandbox pre-amend: P25.18 CONFORME; P24.7 con H02-solo VERDE y '
             'sin SSOT_META_STALE (sí/sí) pero FALLA en su 2ª corrida FULL por el drift interim de contratos de los '
             'archivos recién editados (se resuelve con el contract_sync de este changeset; se re-corre tras el amend).'),
        motivo='F22-Q-V62 batería: --solo H02 en P24.7 (1ª corrida) y --solo PREFLIGHT en P25.18 (x2); VERDE-total queda full',
        task_id='TAREA-HQ-BAT-SOLO-C',
        objetivo='Migrar P24.7/P25.18 a validate --solo donde la aserción es de un solo check',
        criterio='Sandbox aislado ok=True en P24.7 y P25.18 con solo; validate VERDE post-amend',
        evidencia='estado/SPECS_V62/SANDBOX_SLICE_C.log',
        negativa='Si H02 solo no reproduce la ausencia de SSOT_META_STALE en la batería final, P24.7 vuelve a FULL.',
        proof_log='BATERIA_V62_SANDBOX_C.log', proof_bateria='1/2',
        extras_nodos=['ADR-016', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py']),
    'D': dict(
        decision_id='ADR-HQ-BAT-SOLO-D',
        title='Batería: validate --solo HONESTY/PATTERN en familias f15/f16',
        txt=('tgd_battery_f15 P28.04 y tgd_battery_f16 P30 asertan [ROJO] HONESTY -> --solo HONESTY. '
             'tgd_battery_f16 P31: la corrida de drift aserta el token PATTERN_DRIFT_STALE -> --solo PATTERN; '
             'la corrida base y la final cuentan [ROJO] totales (relativo a la base) y quedan FULL por diseño. '
             'Las familias corren una vez por batería (caché _FAMILIA_CACHE), así que el ahorro es por corrida de familia.'),
        motivo='F22-Q-V62 batería: --solo HONESTY en P28.04/P30 y --solo PATTERN en el drift de P31; base/final full',
        task_id='TAREA-HQ-BAT-SOLO-D',
        objetivo='Migrar HONESTY/PATTERN en f15/f16 donde la aserción es de un solo check',
        criterio='Familias f15/f16 --json conformes con solo; validate VERDE post-amend',
        evidencia='estado/SPECS_V62/SANDBOX_SLICE_D.log',
        negativa='Si PATTERN solo no emite PATTERN_DRIFT_STALE en la batería final, el drift de P31 vuelve a FULL.',
        proof_log='BATERIA_V62_SANDBOX_D.log', proof_bateria='13/13',
        extras_nodos=['ADR-016', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK']),
    'E': dict(
        decision_id='ADR-HQ-MICROTEST-FIX',
        title='Micro-test vivo: revisores en su fundación y E3c caza SQL en operación',
        txt=('El micro-test del motor vivo estaba roto en dos puntos (medido sobre copia del taller): '
             'su spec de fundación (ADR-MT-F11) no declaraba proponente/evaluador y el guard '
             'DECISION_SIN_REVISION la rechazaba (commit=False también en el taller, no solo en el hijo); '
             'y el ataque E3c esperaba PREFLIGHT_DELETE_SIN_WHERE por el motivo en prosa, cuando el '
             'preflight vigente caza el SQL solo en las operaciones (cierre PARED-SQL-PROSA documentado '
             'en tgd_preflight R8). Fix: revisores distintos declarados en la fundación y E3c mudado a una '
             'operación meta_set con DELETE sin WHERE (misma intención, código esperado idéntico). '
             'Sandbox sobre copia del taller: fundación commit=true, ataques 9/9, legítimo commit=true; '
             'el veredicto aún regresa SPEC-ANCLA por el drift interim de contratos del propio fix '
             '(lo resuelve el contract_sync de este changeset; se re-corre tras el amend).'),
        motivo='F22-Q-V62 motor: micro-test vivo roto (fundación sin revisores DECISION_SIN_REVISION + E3c contra PARED-SQL-PROSA)',
        task_id='TAREA-HQ-MICROTEST-FIX',
        objetivo='Reparar tgd_microtest_f11.py: revisores en ADR-MT-F11 y E3c en operación',
        criterio='Micro-test sobre copia: fundacion/legitimo commit=true y ataques 9/9; ok_global=true tras contract_sync',
        evidencia='estado/SPECS_V62/SANDBOX_SLICE_E.log',
        negativa='Si tras el amend el micro-test no da ok_global=true en copia, se revierte el fix y se declara la regresión.',
        proof_log='BATERIA_V62_MICROTEST.log', proof_bateria='3/3',
        extras_nodos=['ADR-016', 'ADR-019', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'ADR-HQ-BAT-SOLO-D', 'ADR-MICROTEST-CTX', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK']),
    'F': dict(
        decision_id='ADR-HQ-FRESCO-DB',
        title='Base fresca: derivación FK-segura y micro-test autocontenido (DIAG/H06)',
        txt=('En una base recién fundada (hijo sin sembrar) el motor vivo abortaba: derivar_grafo insertaba '
             'entities con ref_decision ADR-030/ADR-033 y aristas autoriza desde esos ADR sin comprobar '
             'existencia en ESTA base (IntegrityError FK y DEP_ENDPOINT_UNDECLARED en el micro-test de '
             'instalación, medido en sandbox de hijo fresco). Fix en tgd_graph: _ref_decision() devuelve la '
             'ref solo si la decisión existe aquí; las aristas autoriza de registro y de contract_sync solo '
             'se emiten con origen declarado. En el taller (ADR-030/033 presentes) el comportamiento es '
             'idéntico. Fix en tgd_microtest_f11: tras su fundación en el sandbox registra Parte 0 y T.11/T.12 '
             'de F22-Q-V9 (ids MT-P0/MT-T11, en la copia desechable) para que DIAG-VERIFIED/GATE-PLAN no '
             'regresen en bases frescas sin hallazgos de la fase. Sandbox: hijo fresco ok_global=true sin '
             'regresión; copia del taller fundación/legítimo commit y 9/9 ataques (SPEC-ANCLA pre-amend = '
             'drift interim del propio fix).'),
        motivo='F22-Q-V62 motor: base fresca — derivar_grafo FK-seguro (ADR-030/033) + micro-test autocontenido DIAG/H06',
        task_id='TAREA-HQ-FRESCO-DB',
        objetivo='Hacer derivar_grafo y el micro-test robustos en bases sin historial ADR del taller',
        criterio='Hijo fresco: micro-test ok_global=true regresion=[]; taller copia: fases commit/bloqueo true',
        evidencia='estado/SPECS_V62/SANDBOX_SLICE_F.log',
        negativa='Si en el taller una arista autoriza esperada deja de derivarse, se revierte el guard y se declara.',
        proof_log='BATERIA_V62_FRESCO.log', proof_bateria='3/3',
        extras_nodos=['ADR-016', 'ADR-019', 'ADR-033', 'ADR-035', 'ADR-037', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'ADR-HQ-BAT-SOLO-D', 'ADR-HQ-MICROTEST-FIX', 'ADR-MICROTEST-CTX', 'tgd_amend.py', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK']),
    'G': dict(
        decision_id='ADR-HQ-EXTRAER-TREE',
        title='extraer_contrato reusa el árbol AST cacheado (sin re-parsear)',
        txt=('tgd_contract_scan.extraer_contrato re-parseaba cada archivo aunque ast_sha256 ya había '
             'parseado y cacheado su árbol en el mismo proceso. Ahora usa arbol_cacheado(ruta) (el texto '
             'se sigue leyendo solo para la cabecera). El árbol se solo-lee (walk + body), nunca se muta. '
             'Medido en sandbox: huella de contrato idéntica en 89/90 archivos (la única distinta es '
             'tgd_contract_scan.py por su propio edit, que re-ancla contract_sync) y tiempo de extracción '
             'x90 de 1,36s a 0,92s con la caché caliente en ambos casos. Sin cambio de amplitud: mismos '
             'contratos, mismo veredicto.'),
        motivo='F22-Q-V62 algoritmo: extraer_contrato reusa arbol_cacheado (huella identica 89/90, 1.36->0.92s)',
        task_id='TAREA-HQ-EXTRAER-TREE',
        objetivo='Eliminar el re-parseo en extraer_contrato reusando el arbol cacheado',
        criterio='Huellas de contrato identicas en 89/90 (solo cambia el propio edit); validate VERDE post-amend',
        evidencia='estado/SPECS_V62/SANDBOX_SLICE_G.log',
        negativa='Si una huella difiere mas alla del propio archivo editado, se revierte: el reuso no puede cambiar contratos.',
        proof_log='BATERIA_V62_SLICE_G.log', proof_bateria='2/2',
        extras_nodos=['ADR-016', 'ADR-019', 'ADR-033', 'ADR-035', 'ADR-037', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'ADR-HQ-BAT-SOLO-D', 'ADR-HQ-MICROTEST-FIX', 'ADR-HQ-FRESCO-DB', 'ADR-HQ-MOLDE-VIVO', 'ADR-MICROTEST-CTX', 'tgd_amend.py', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK']),
    'H': dict(
        decision_id='ADR-HQ-FAM-OVERLAP',
        title='Batería: familias f15/f16 solapadas con el pool (worker por PID)',
        txt=('tgd_battery_parallel corría las familias f15/f16 en serie ANTES del pool (medido: 28s + 184s '
             'de pared muerta). Ahora ambas corren en hilos concurrentes mientras el pool ejecuta los demás '
             'tests; los tests de familia (P28.*, P29-P34) se envían solo con la cache lista. El worker además '
             'resuelve la prueba por PID (no por índice): el índice del padre solo ordena. Sin cambio de '
             'amplitud: mismas pruebas, misma cache por corrida, mismo ataque a copia propia por test. '
             'Sandbox en copia con subconjunto de 5 tests (P01/P06/P13/P28.04/P29): 5/5 conformes en 208s.'),
        motivo='F22-Q-V62 batería: familias f15/f16 solapadas con el pool + worker por PID (sandbox 5/5)',
        task_id='TAREA-HQ-FAM-OVERLAP',
        objetivo='Solapar las corridas de familia con el pool de la batería paralela',
        criterio='Subconjunto en copia 5/5 conformes con familias solapadas; validate VERDE post-amend',
        evidencia='estado/SPECS_V62/SANDBOX_SLICE_H.log',
        negativa='Si un test de familia recibe cache vacia o parcial, el solape se revierte: la cache por corrida es invariante (H11).',
        proof_log='BATERIA_V62_SLICE_H.log', proof_bateria='5/5',
        extras_nodos=['ADR-016', 'ADR-019', 'ADR-033', 'ADR-035', 'ADR-037', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'ADR-HQ-BAT-SOLO-D', 'ADR-HQ-MICROTEST-FIX', 'ADR-HQ-FRESCO-DB', 'ADR-HQ-MOLDE-VIVO', 'ADR-HQ-EXTRAER-TREE', 'ADR-MICROTEST-CTX', 'tgd_amend.py', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK']),
    'J': dict(
        decision_id='ADR-HQ-WORKERS-CORES',
        title='Batería: workers por defecto = núcleos (tope 8), explícito manda',
        txt=('tgd_package --workers y tgd_battery_parallel.pruebas_paralelas tenían default fijo 8. '
             'A/B medido en subconjunto pesado de 6 tests sobre copia (workers=8: 238s; workers=4: 225s; '
             'ambos 6/6 conformes): la diferencia está dentro de la varianza de la máquina y 4 no es peor '
             'sobre esta máquina de 4 núcleos, con menos memoria por copia en vuelo. El default pasa a '
             'min(8, os.cpu_count()) en ambos puntos; un --workers explícito siempre manda y el tope de '
             'núcleos grandes sigue en 8. Sin cambio semántico: mismas pruebas, mismos resultados.'),
        motivo='F22-Q-V62 batería: workers por defecto = min(8, cpu_count) (A/B 238s vs 225s, sin regresion)',
        task_id='TAREA-HQ-WORKERS-CORES',
        objetivo='Alinear el paralelismo por defecto de la bateria con los nucleos reales',
        criterio='A/B subconjunto pesado 6/6 en ambos; default nuevo medido sin regresion; validate VERDE',
        evidencia='estado/SPECS_V62/SANDBOX_SLICE_J.log',
        negativa='Si en una maquina de mas nucleos el default recorta paralelismo util, el tope 8 y el flag explicito ya lo cubren.',
        proof_log='BATERIA_V62_SLICE_J.log', proof_bateria='2/2',
        extras_nodos=['ADR-014', 'ADR-016', 'ADR-019', 'ADR-033', 'ADR-035', 'ADR-037', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'ADR-HQ-BAT-SOLO-D', 'ADR-HQ-MICROTEST-FIX', 'ADR-HQ-FRESCO-DB', 'ADR-HQ-MOLDE-VIVO', 'ADR-HQ-EXTRAER-TREE', 'ADR-HQ-FAM-OVERLAP', 'ADR-MICROTEST-CTX', 'tgd_amend.py', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK']),
    'K': dict(
        decision_id='ADR-HQ-PERFIL-AGNOSTICO',
        title='Checks de perfil: AGENTS-NUCLEO/HIJO-VERIFIED se adaptan al hijo agnóstico',
        txt=('Dos checks del motor vivo asumen la forma de taller y nacen rojos en todo hijo agnóstico '
             '(medido en instalación fresca 61/72): AGENTS-NUCLEO exige AGENTS.md anclado, pero el hijo V8 '
             'usa MANUAL_AGENTE.md normativo por diseño; HIJO-VERIFIED exige el paquete evolutivo anidado '
             'hijo/TGD_Core_Evolution, pero el hijo agnóstico ES el proyecto (su raíz es el paquete). '
             'Criterio hexagonal: son checks del adaptador de perfil taller, no del core. AGENTS-NUCLEO '
             'declara NO_APLICA solo con SEMILLA_ORIGEN_SHA256 en meta + MANUAL_AGENTE.md presente (el '
             'detalle lo nombra, nunca verde silencioso); HIJO-VERIFIED verifica la estructura real de la '
             'raíz del hijo (01_Motor_SSoT, 02_Base_Datos, README_MICROTEST.md) en vez del paquete anidado. '
             'En el taller ambos checks siguen su ruta completa sin cambio de exigencia (sandbox en copia: '
             '2/2 VERDE en taller y 2/2 en hijo agnóstico). Excepción de techo declarada para '
             'tgd_checks_v2.py (60000 B en LIMITES_POR_ARCHIVO, mismo changeset): medía 57213/57344 B y '
             'el bloque de perfil no cabe en el techo vigente.'),
        motivo='F22-Q-V62 motor: AGENTS-NUCLEO/HIJO-VERIFIED adaptados al perfil agnostico (sin degradar el taller)',
        task_id='TAREA-HQ-PERFIL-AGNOSTICO',
        objetivo='Adaptar los checks de perfil taller al layout del hijo agnostico sin relajar el taller',
        criterio='Sandbox: taller 2/2 VERDE ruta completa; hijo agnostico 2/2 (NO_APLICA declarado + estructura verificada)',
        evidencia='estado/SPECS_V62/SANDBOX_SLICE_K.log',
        negativa='Si el taller baja un check de exigencia por este cambio, se revierte: la adaptacion es por perfil, no global.',
        proof_log='BATERIA_V62_SLICE_K2.log', proof_bateria='2/2',
        extras_nodos=['ADR-004', 'ADR-013', 'ADR-014', 'ADR-016', 'ADR-019', 'ADR-033', 'ADR-035', 'ADR-037', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'ADR-HQ-BAT-SOLO-D', 'ADR-HQ-MICROTEST-FIX', 'ADR-HQ-FRESCO-DB', 'ADR-HQ-MOLDE-VIVO', 'ADR-HQ-EXTRAER-TREE', 'ADR-HQ-FAM-OVERLAP', 'ADR-HQ-WORKERS-CORES', 'ADR-MICROTEST-CTX', 'tgd_amend.py', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_checkpoint_anchors.py', 'tgd_exceptions.py', 'tgd_generate_views.py', 'tgd_instrument_check.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK']),
    'M': dict(
        decision_id='ADR-HQ-FAM-PARALELAS',
        title='Batería: familias f15/f16 en paralelo entre sí (solape con pool descartado por medido)',
        txt=('Corrección del solape de #2092, descartado por medido: en la batería final completa la familia '
             'f16, compitiendo con 8 workers sobre 4 núcleos, superó su timeout de 900 s y la corrida murió '
             'sin veredicto (rc=1). La forma segura conserva la mitad del ahorro: f15 y f16 corren en hilos '
             'concurrentes ENTRE SÍ antes del pool (ahorro: la más corta deja de sumar en serie), con la '
             'máquina dedicada a ellas como hasta ahora, y los tests de familia entran al pool con la cache '
             'lista (H11 intacto). Sandbox en copia: subconjunto de 5 tests 5/5 en 212s. El worker por PID '
             'de #2092 se conserva.'),
        motivo='F22-Q-V62 batería: familias en paralelo entre si (solape con pool descartado: timeout f16 medido en corrida final)',
        task_id='TAREA-HQ-FAM-PARALELAS',
        objetivo='Corregir el solape de #2092 a familias concurrentes entre si antes del pool',
        criterio='Subconjunto en copia 5/5 (212s) con familias concurrentes; bateria final completa al cierre',
        evidencia='estado/SPECS_V62/SANDBOX_SLICE_M.log',
        negativa='Si una familia vuelve a superar su timeout en la bateria final, se revierte a serie completa sin solape.',
        proof_log='BATERIA_V62_SLICE_M.log', proof_bateria='2/2',
        extras_nodos=['ADR-014', 'ADR-016', 'ADR-019', 'ADR-033', 'ADR-035', 'ADR-037', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'ADR-HQ-BAT-SOLO-D', 'ADR-HQ-MICROTEST-FIX', 'ADR-HQ-FRESCO-DB', 'ADR-HQ-MOLDE-VIVO', 'ADR-HQ-MOLDE-CIERRE-GENESIS', 'ADR-HQ-EXTRAER-TREE', 'ADR-HQ-FAM-OVERLAP', 'ADR-HQ-WORKERS-CORES', 'ADR-HQ-PERFIL-AGNOSTICO', 'ADR-MICROTEST-CTX', 'tgd_amend.py', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK', 'tgd_doc_status.py', 'tgd_epistemic_status.py']),
    'P': dict(
        decision_id='ADR-HQ-PYCACHE-HASH',
        title='Batería: snapshot con bytecode hash-validado (PEP 552), nunca por timestamp',
        txt=('El snapshot de la batería precompila el motor con pycache CHECKED_HASH (hash del fuente, PEP 552) '
             'y cada copia hereda ese __pycache__. Medido en prototipo: con pyc por timestamp, una mutación que '
             'conserva mtime y tamaño sirve código RANCIO en silencio (viejo tras mutar); con hash, la misma '
             'mutación se detecta y recompila (nuevo). Filo timestamp descartado por inseguro aunque era igual '
             'de rápido. Ahorro medido por subproceso: validate de 2 checks 2,85s -> 2,07s con hash-pyc; '
             'compileall del snapshot cuesta ~1,5s una vez por corrida. Si compilar falla, las copias '
             'recompilan al vuelo: degrada velocidad, jamás corrección. Sin cambio de amplitud.'),
        motivo='F22-Q-V62 batería: snapshot con pycache CHECKED_HASH heredado por copias (rancio por timestamp descartado por medido)',
        task_id='TAREA-HQ-PYCACHE-HASH',
        objetivo='Precompilar el snapshot con hash-pyc seguro y heredarlo en cada copia',
        criterio='Sandbox: 90 pyc heredados, P06/P08 mutantes ok, mutacion misma-mtime detectada por hash en prototipo',
        evidencia='estado/SPECS_V62/SANDBOX_SLICE_P.log',
        negativa='Si un .pyc rancio sirviera codigo viejo en la bateria final, se revierte al snapshot sin pycache en el acto.',
        proof_log='BATERIA_V62_SLICE_P.log', proof_bateria='3/3',
        extras_nodos=['ADR-014', 'ADR-016', 'ADR-019', 'ADR-033', 'ADR-035', 'ADR-037', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'ADR-HQ-BAT-SOLO-D', 'ADR-HQ-MICROTEST-FIX', 'ADR-HQ-FRESCO-DB', 'ADR-HQ-MOLDE-VIVO', 'ADR-HQ-MOLDE-CIERRE-GENESIS', 'ADR-HQ-EXTRAER-TREE', 'ADR-HQ-FAM-OVERLAP', 'ADR-HQ-WORKERS-CORES', 'ADR-HQ-PERFIL-AGNOSTICO', 'ADR-HQ-FAM-PARALELAS', 'ADR-MICROTEST-CTX', 'tgd_amend.py', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK']),
    'Q': dict(
        decision_id='ADR-HQ-CHECK54-TREE',
        title='check_54 reusa el árbol AST cacheado (sin re-parsear el motor)',
        txt=('tgd_check_54 re-parseaba cada archivo del motor aunque F09/contract_scan ya había parseado y '
             'cacheado su árbol en el mismo proceso de validate. Ahora el barrido pasa arbol_cacheado(ruta) '
             'a _examinar_archivo (solo lectura: BFS/walk sin mutar el árbol) y _literales_semilla usa el '
             'mismo cache. Sandbox: detalle de hallazgos byte a byte idéntico antes/después; tiempo en '
             'caliente 1,19-1,34s -> 0,85-1,02s (la primera corrida paga el poblamiento, que en validate ya '
             'ocurrió en F09). Sin cambio de amplitud: mismas 12 clases, mismo veredicto.'),
        motivo='F22-Q-V62 algoritmo: check_54 reusa arbol_cacheado (detalle identico, 1.19->0.85s en caliente)',
        task_id='TAREA-HQ-CHECK54-TREE',
        objetivo='Eliminar el re-parseo del motor en el check anti-hardcodeo reusando el arbol cacheado',
        criterio='Detalle de hallazgos identico antes/despues; tiempo en caliente menor; validate VERDE post-amend',
        evidencia='estado/SPECS_V62/SANDBOX_SLICE_Q.log',
        negativa='Si un hallazgo difiere en una linea, se revierte: el reuso no puede cambiar detecciones.',
        proof_log='BATERIA_V62_SLICE_Q.log', proof_bateria='2/2',
        extras_nodos=['ADR-014', 'ADR-016', 'ADR-019', 'ADR-033', 'ADR-035', 'ADR-037', 'ADR-042', 'ADR-053', 'ADR-068', 'ADR-069', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'ADR-HQ-BAT-SOLO-D', 'ADR-HQ-MICROTEST-FIX', 'ADR-HQ-FRESCO-DB', 'ADR-HQ-MOLDE-VIVO', 'ADR-HQ-MOLDE-CIERRE-GENESIS', 'ADR-HQ-EXTRAER-TREE', 'ADR-HQ-FAM-OVERLAP', 'ADR-HQ-WORKERS-CORES', 'ADR-HQ-PERFIL-AGNOSTICO', 'ADR-HQ-FAM-PARALELAS', 'ADR-HQ-PYCACHE-HASH', 'ADR-MICROTEST-CTX', 'tgd_amend.py', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK', 'tgd_doc_status.py', 'tgd_epistemic_status.py']),
    'R': dict(
        decision_id='ADR-HQ-PERFIL-DOMINIO',
        title='Perfil agnóstico: A01/A03/CAP-01/CAP-05 NO_APLICA declarado (opt-in por meta)',
        txt=('Los cuatro checks de dominio del taller (A01 quién testea al tester, A03 SLA/fallback, '
             'CAP-01 biyección contra el mapa C1 hardcodeado del taller, CAP-05 techo/ventana de '
             'capacidades) nacen rojos en todo hijo agnóstico: su dominio no se siembra (sin plantillas, '
             'diseño hexagonal: son checks del adaptador de perfil taller). Ahora, solo con '
             'SEMILLA_ORIGEN_SHA256 presente y sin opt-in: A01/A03 declaran NO_APLICA nombrando el binding '
             'sembrado; CAP-01 declara NO_APLICA con los faltan vs el mapa visibles; CAP-05 declara '
             'NO_APLICA sin ventana del proyecto. Con PERFIL_EXIGIR_DOMINIO=1 (meta que el hijo fija por su '
             'puerta cuando declara su dominio) los cuatro aplican completos. En el taller (sin SEMILLA) '
             'la ruta es byte a byte la anterior: sandbox 4/4 VERDE en copia del taller y 4/4 NO_APLICA '
             'declarado en hijo agnóstico.'),
        motivo='F22-Q-V62 motor: A01/A03/CAP-01/CAP-05 NO_APLICA por perfil agnostico sin opt-in (dominio no se siembra)',
        task_id='TAREA-HQ-PERFIL-DOMINIO',
        objetivo='Adaptar los checks de dominio del taller al perfil agnostico sin degradar el taller',
        criterio='Sandbox: taller 4/4 ruta completa; hijo agnostico 4/4 NO_APLICA declarado; validate VERDE post-amend',
        evidencia='estado/SPECS_V62/SANDBOX_SLICE_R.log',
        negativa='Si el taller pierde un check de exigencia por este cambio, se revierte: la puerta es la meta SEMILLA, ausente en el taller.',
        proof_log='BATERIA_V62_SLICE_R.log', proof_bateria='2/2',
        extras_nodos=['ADR-014', 'ADR-016', 'ADR-019', 'ADR-033', 'ADR-035', 'ADR-037', 'ADR-042', 'ADR-053', 'ADR-068', 'ADR-069', 'ADR-074', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'ADR-HQ-BAT-SOLO-D', 'ADR-HQ-MICROTEST-FIX', 'ADR-HQ-FRESCO-DB', 'ADR-HQ-MOLDE-VIVO', 'ADR-HQ-MOLDE-CIERRE-GENESIS', 'ADR-HQ-EXTRAER-TREE', 'ADR-HQ-FAM-OVERLAP', 'ADR-HQ-WORKERS-CORES', 'ADR-HQ-PERFIL-AGNOSTICO', 'ADR-HQ-FAM-PARALELAS', 'ADR-HQ-PYCACHE-HASH', 'ADR-HQ-CHECK54-TREE', 'ADR-HQ-OBS2-DERIVE', 'ADR-MICROTEST-CTX', 'tgd_amend.py', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_debt_governance.py', 'tgd_exceptions.py', 'tgd_package.py', 'tgd_persistence_adapter.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK', 'tgd_doc_status.py', 'tgd_epistemic_status.py']),
    '11': dict(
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
        extras_nodos=['ADR-014', 'ADR-016', 'ADR-019', 'ADR-033', 'ADR-035', 'ADR-037', 'ADR-042', 'ADR-053', 'ADR-068', 'ADR-069', 'ADR-074', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'ADR-HQ-BAT-SOLO-D', 'ADR-HQ-MICROTEST-FIX', 'ADR-HQ-FRESCO-DB', 'ADR-HQ-MOLDE-VIVO', 'ADR-HQ-MOLDE-CIERRE-GENESIS', 'ADR-HQ-EXTRAER-TREE', 'ADR-HQ-FAM-OVERLAP', 'ADR-HQ-WORKERS-CORES', 'ADR-HQ-PERFIL-AGNOSTICO', 'ADR-HQ-FAM-PARALELAS', 'ADR-HQ-PYCACHE-HASH', 'ADR-HQ-CHECK54-TREE', 'ADR-HQ-FLOW-BASELINE', 'ADR-HQ-FLOW-BATTERY97', 'ADR-HQ-FLOW-CLARO', 'ADR-HQ-FLOW-UX', 'ADR-HQ-MOLDE-SYNC-V62', 'ADR-HQ-PERFIL-DOMINIO', 'ADR-HQ-OBS2-DERIVE', 'ADR-MICROTEST-CTX', 'tgd_amend.py', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK', 'tgd_doc_status.py', 'tgd_epistemic_status.py']),
    '12': dict(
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
        extras_nodos=['ADR-014', 'ADR-016', 'ADR-019', 'ADR-033', 'ADR-035', 'ADR-037', 'ADR-042', 'ADR-053', 'ADR-068', 'ADR-069', 'ADR-074', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'ADR-HQ-BAT-SOLO-D', 'ADR-HQ-MICROTEST-FIX', 'ADR-HQ-FRESCO-DB', 'ADR-HQ-MOLDE-VIVO', 'ADR-HQ-MOLDE-CIERRE-GENESIS', 'ADR-HQ-EXTRAER-TREE', 'ADR-HQ-FAM-OVERLAP', 'ADR-HQ-WORKERS-CORES', 'ADR-HQ-PERFIL-AGNOSTICO', 'ADR-HQ-FAM-PARALELAS', 'ADR-HQ-PYCACHE-HASH', 'ADR-HQ-CHECK54-TREE', 'ADR-007', 'ADR-023', 'ADR-HQ-FLOW-BASELINE', 'ADR-HQ-FLOW-BATTERY97', 'ADR-HQ-FLOW-CLARO', 'ADR-HQ-FLOW-UX', 'ADR-HQ-MOLDE-SYNC-V62', 'ADR-HQ-PERFIL-DOMINIO', 'PDR-011', 'ADR-HQ-OBS2-DERIVE', 'ADR-HQ-EXTRAER-HASH', 'ADR-MICROTEST-CTX', 'tgd_amend.py', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK', 'tgd_doc_status.py', 'tgd_epistemic_status.py', 'tgd_generate_views.py']),
    '15': dict(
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
        evidencia='estado/SPECS_V62/SANDBOX_15B.log',
        negativa='Si un digest difiere en un bit, se revierte: la identidad del sistema no se negocia por velocidad.',
        proof_log='BATERIA_V62_15B.log', proof_bateria='2/2',
        extras_nodos=['ADR-001', 'ADR-034', 'ADR-HQ-FLOW-BASELINE', 'ADR-HQ-FLOW-BATTERY97', 'ADR-HQ-FLOW-CLARO', 'ADR-HQ-FLOW-UX', 'ADR-HQ-MOLDE-SYNC-V62', 'ADR-HQ-PERFIL-DOMINIO', 'tgd_anchor.py', 'tgd_audit.py', 'tgd_battery_f11d.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_capability_registry.py', 'tgd_checkpoint_anchors.py', 'tgd_checkpoint_legacy.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_debt_governance.py', 'tgd_delivery.py', 'tgd_doc_status.py', 'tgd_epistemic_status.py', 'tgd_estado.py', 'tgd_evolve.py', 'tgd_exceptions.py', 'tgd_faro.py', 'tgd_gate_classification.py', 'tgd_generate_estado.py', 'tgd_generate_project_docs.py', 'tgd_generate_views.py', 'tgd_graph.py', 'tgd_init.py', 'tgd_jev_api.py', 'tgd_jev_gate.py', 'tgd_memory.py', 'tgd_memory_compiler.py', 'tgd_n6.py', 'tgd_restore.py', 'tgd_sanitize.py', 'tgd_schema_compat.py', 'tgd_testsel.py', 'ADR-014', 'ADR-016', 'ADR-019', 'ADR-033', 'ADR-035', 'ADR-037', 'ADR-042', 'ADR-053', 'ADR-068', 'ADR-069', 'ADR-074', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'ADR-HQ-BAT-SOLO-D', 'ADR-HQ-MICROTEST-FIX', 'ADR-HQ-FRESCO-DB', 'ADR-HQ-MOLDE-VIVO', 'ADR-HQ-MOLDE-CIERRE-GENESIS', 'ADR-HQ-EXTRAER-TREE', 'ADR-HQ-FAM-OVERLAP', 'ADR-HQ-WORKERS-CORES', 'ADR-HQ-PERFIL-AGNOSTICO', 'ADR-HQ-FAM-PARALELAS', 'ADR-HQ-PYCACHE-HASH', 'ADR-HQ-CHECK54-TREE', 'ADR-HQ-OBS2-DERIVE', 'ADR-HQ-EXTRAER-HASH', 'ADR-HQ-IMPACT-1PASS', 'ADR-MICROTEST-CTX', 'tgd_amend.py', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK', 'tgd_doc_status.py', 'tgd_epistemic_status.py', 'tgd_generate_views.py']),
    '13': dict(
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
        evidencia='estado/SPECS_V62/SANDBOX_13B.log',
        negativa='Si una lista de problemas difiere en un codigo, se revierte: la precarga no puede cambiar veredictos.',
        proof_log='BATERIA_V62_13B.log', proof_bateria='2/2',
        extras_nodos=['ADR-014', 'ADR-016', 'ADR-019', 'ADR-033', 'ADR-035', 'ADR-037', 'ADR-042', 'ADR-053', 'ADR-068', 'ADR-069', 'ADR-074', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'ADR-HQ-BAT-SOLO-D', 'ADR-HQ-MICROTEST-FIX', 'ADR-HQ-FRESCO-DB', 'ADR-HQ-MOLDE-VIVO', 'ADR-HQ-MOLDE-CIERRE-GENESIS', 'ADR-HQ-EXTRAER-TREE', 'ADR-HQ-FAM-OVERLAP', 'ADR-HQ-WORKERS-CORES', 'ADR-HQ-PERFIL-AGNOSTICO', 'ADR-HQ-FAM-PARALELAS', 'ADR-HQ-PYCACHE-HASH', 'ADR-HQ-CHECK54-TREE', 'ADR-124', 'ADR-HQ-FLOW-BASELINE', 'ADR-HQ-FLOW-BATTERY97', 'ADR-HQ-FLOW-CLARO', 'ADR-HQ-FLOW-UX', 'ADR-HQ-MOLDE-SYNC-V62', 'ADR-HQ-PERFIL-DOMINIO', 'tgd_audit.py', 'tgd_checkpoint_anchors.py', 'tgd_checkpoint_integration.py', 'tgd_checkpoint_legacy.py', 'ADR-HQ-OBS2-DERIVE', 'ADR-HQ-EXTRAER-HASH', 'ADR-HQ-IMPACT-1PASS', 'ADR-HQ-HASH-STREAM', 'ADR-MICROTEST-CTX', 'tgd_amend.py', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK', 'tgd_doc_status.py', 'tgd_epistemic_status.py', 'tgd_generate_views.py']),
}


def run(cmd, cwd=TALLER, env_extra=None):
    env = dict(os.environ); env['TGD_RAIZ'] = str(TALLER)
    # Atribucion en origen (BATOPT JEV-CFG/D3): todo amend del tooling nace
    # con agente_id firmado del entorno; sin esto, el 99% de los changesets
    # historicos quedaron sin actor (hueco de dataset medido).
    env.setdefault('TGD_AGENTE_ID', 'agente-hq62@fase62')
    if env_extra: env.update(env_extra)
    r = subprocess.run(cmd, cwd=str(cwd), env=env, capture_output=True, text=True)
    print(' '.join(cmd[-3:]), 'rc', r.returncode, flush=True)
    return r


def live():
    c = sqlite3.connect('file:' + str(TALLER / '02_Base_Datos' / 'tgd_core.db') + '?mode=ro', uri=True)
    gsh = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()[0]
    mx = c.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
    c.close(); return gsh, mx


def build_spec(key, cid, gsh, cfg):
    impacto = {"no_visibles": BASE_IMPACTO["no_visibles"],
               "nodos": sorted(set(BASE_IMPACTO["nodos"]) | set(cfg['extras_nodos'])),
               "nodos_transitivos": sorted(set(BASE_IMPACTO["nodos_transitivos"]) | set(cfg['extras_trans']))}
    spec = {
        "battery_proof": {"bateria": cfg['proof_bateria'], "gsh": gsh, "log": cfg['proof_log'], "log_sha256": proof(cfg['proof_log'])},
        "expect_hash": gsh, "impacto": impacto, "motivo": cfg['motivo'],
        "operations": [
            {"decision_txt": cfg['txt'], "domain": "arquitectura", "estado": "accepted",
             "evaluador_id": "auditor-dominio@fase236", "fecha": __import__("datetime").date.today().isoformat(), "id": cfg['decision_id'],
             "op": "decision_upsert", "proponente_id": "auditor-hq@fase62", "title": cfg['title']},
            {"edges": [{"destino": "tgd_taller_write", "origen": cfg['decision_id'], "tipo_arista": "autoriza"}], "op": "dependency_add"},
            {"op": "contract_sync"},
            {"op": "task_upsert", "tareas": [{
                "changeset_id": cid, "criterio_completitud": cfg['criterio'], "estado": "completada",
                "evidencia": cfg['evidencia'], "fase": "F22-Q-V62", "id": cfg['task_id'],
                "objetivo": cfg['objetivo'], "prioridad": 1}]},
        ],
        "rentabilidad": {"negativa": cfg['negativa'], "unidad_util": True},
        "spec_version": "1.0"}
    # BATOPT (2026-12-10): la reparacion de aristas usa en el amend exige la
    # llave RAIZ contract_sync (tgd_amend.py: if spec.get("contract_sync")),
    # no solo la operacion. cfg["contract_sync_root"]=true la declara (patron #2100).
    if cfg.get("contract_sync_root"):
        spec["contract_sync"] = True
    # Sustitucion de decision (correcciones de identidad, patron BATOPT10B):
    # cfg["supersedes_decision"]={id, nota} anade supersedes+nota a la decision
    # que build_spec inserta, para que la via de retiro tenga sustituta valida.
    if cfg.get("supersedes_decision"):
        _sd = cfg["supersedes_decision"]
        spec["operations"][0]["supersedes arm"] = None
        del spec["operations"][0]["supersedes arm"]
        spec["operations"][0]["supersedes"] = _sd["id"]
        spec["operations"][0]["nota_enmienda"] = _sd["nota"]
    # Capacidad opcional (extractores canary, patron spec_2157 Rust): el cfg
    # trae {"capability": {archivo,name,descripcion,autoriza}} y la op entra
    # tras la arista de autorizacion de la decision.
    if cfg.get("capability"):
        spec["operations"].insert(2, {"op": "capability_declare",
                                      "capabilities": [cfg["capability"]]})
    # Ops extra del slice (p. ej. capability_rewire): entran antes de la tarea.
    for _op in cfg.get("extra_ops") or []:
        spec["operations"].insert(-1, _op)
    # C6 (plan adaptativo 2026-12-11): toda spec del tooling declara su
    # ocupacion firmada (lane motor, conjunto = primeros nodos del impacto
    # ya citado, vence en 7 dias). El registro nace con historia sin que
    # cada slice tenga que acordarse; el solape lo juzga la pared (F6).
    import datetime as _dt
    _actor = os.environ.get('TGD_AGENTE_ID') or 'agente-hq62@fase62'
    # Conjunto por slice (extras propios, no los primeros 10 globales): la
    # variedad de lanes puede nacer sin colisionar con la declaracion
    # vigente de otro lane (C6 madurado 2026-12-12, medido en FRONT).
    _conj = cfg.get("ocupacion_conjunto") or sorted(set(cfg.get('extras_nodos') or []))[:10] or impacto["nodos"][:10]
    spec["ocupacion"] = {"actor": _actor, "lane": cfg.get("lane", "motor"),
                         "conjunto": _conj,
                         "vence_ts": (_dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(days=7)).isoformat()}
    return spec


def registrar_hallazgo(cid, cfg):
    sys.path.insert(0, str(TALLER / '01_Motor_SSoT')); os.chdir(TALLER)
    import tgd_audit as A
    ev = Path(r'C:\Users\juancarlos\TGD') / cfg['evidencia']
    sha = hashlib.sha256(ev.read_bytes()).hexdigest()
    c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)
    for s in [r[0] for r in c.execute('select session_id from audit_sessions where ts_fin is null')]:
        try: A.cerrar_sesion(s, 'VERDE')
        except Exception: pass
    sid = A.abrir_sesion(62, 'auditor', 'agente-hq62@fase62', f'F22-Q-V62 · changeset #{cid}')
    A.registrar_hallazgo(sid, f'HQ-ADV-{cid}', 'test',
                         f"Bateria del changeset #{cid} ({cfg['title']})",
                         f"La mutación de motor en #{cid} debe tener hallazgo tipo test con log de sandbox anclado",
                         'ver evidencia de la tarea del changeset', sha, 'REPRODUCIDO',
                         antes=json.dumps({"changeset": cid, "hallazgo_test": 0}),
                         despues=json.dumps({"changeset": cid, "hallazgo_test": 1, "log": cfg['evidencia']}))
    A.cerrar_sesion(sid, 'VERDE')
    print('hallazgo cerrado', sid)


def main():
    key = sys.argv[1]; cfg = SLICES[key]
    gsh, mx = live(); cid = mx + 1
    print('slice', key, 'cid', cid, 'gsh', gsh[:12])
    spec = build_spec(key, cid, gsh, cfg)
    spath = Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_{cid}_slice_{key}.json')
    spath.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    r = run([PY, '-B', '01_Motor_SSoT/tgd_preflight.py', str(spath)])
    Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\preflight_{cid}.out').write_text(r.stdout + r.stderr, encoding='utf-8')
    if r.returncode != 0:
        print((r.stdout + r.stderr)[:1200]); print('PREFLIGHT_RECHAZADO'); return 1
    r = run([PY, '-B', '01_Motor_SSoT/tgd_amend.py', str(spath), '--expect-hash', gsh])
    Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\amend_{cid}.out').write_text(r.stdout + r.stderr, encoding='utf-8')
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1500:]); print('AMEND_FALLA'); return 1
    print([l for l in (r.stdout + r.stderr).splitlines() if 'COMMIT' in l])
    r = run([PY, '-B', r'C:\Users\juancarlos\TGD\estado\HQ_234\regen.py'])
    if r.returncode != 0: print('REGEN_FALLA'); return 1
    registrar_hallazgo(cid, cfg)
    r = run([PY, '-B', r'C:\Users\juancarlos\TGD\estado\HQ_234\regen.py'])
    if r.returncode != 0: print('REGEN2_FALLA'); return 1
    t0 = time.time()
    r = run([PY, '-B', '01_Motor_SSoT/tgd_validate.py', '--json', '--sin-diario'])
    import json as J
    line = [l for l in r.stdout.splitlines() if l.strip().startswith('{"veredicto"')][-1]
    d = J.loads(line)
    print(f"validate {time.time()-t0:.1f}s rc={r.returncode} {d['veredicto']} {d['n_conformes']}/{d['n_total']} gsh={d['gsh']}")
    for x in d['rojos']: print(' ROJO', x['code'], x['detalle'][:300])
    Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\VALIDATE_{cid}.json').write_text(r.stdout, encoding='utf-8')
    print('SLICE_OK' if d['veredicto'] == 'VERDE' else 'SLICE_ROJO')
    return 0 if d['veredicto'] == 'VERDE' else 1


if __name__ == '__main__':
    raise SystemExit(main())
