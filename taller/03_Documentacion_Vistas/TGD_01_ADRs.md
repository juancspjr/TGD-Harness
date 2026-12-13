# TGD — Registros de Decisión de Arquitectura (ADRs)

> Vista generada automáticamente desde `tgd_core.db` (ADR-010: SSoT). Prohibido editar a mano: la vista se regenera.
>
> GLOBAL_STATE_HASH: `aebae40b6ffd1d157797d5e6174f18e41c850aac2b605abb9910c56cc26f87cd` · 381 registros · 199 criterios verificables

## Índice

| Registro | Decisión | Estado | Criterios |
|---|---|---|---|
| ADR-000 | La tríada documental y la jerarquía de verdad | accepted | 3 |
| ADR-001 | Formato canónico y ciclo de vida de los registros | accepted | 4 |
| ADR-002 | Evidencia append-only: Merkle, firma Ed25519 y anclaje | accepted | 5 |
| ADR-003 | Contratos por archivo y Ley del Código | accepted | 5 |
| ADR-004 | Grafo de impacto semántico con proyección GraphFlow | accepted | 4 |
| ADR-005 | Requerimientos canónicos y compatibilidad externa | accepted | 3 |
| ADR-006 | Gate determinista: veredictos, pausa por desvío y absorción | accepted | 3 |
| ADR-007 | Almacenes de contexto y cachés de escritor único | accepted | 5 |
| ADR-008 | Agnostismo del núcleo y empaquetado en Modo Build | accepted | 3 |
| ADR-009 | SQLite WAL y patrón Repository: persistencia de cachés, grafo y veredictos | accepted | 6 |
| ADR-010 | Documentación como Código y Fuente Única de Verdad (SSoT) | accepted | 10 |
| ADR-011 | Equivalencia MCP-Skill: toda capacidad externa pasa por el Gate de Absorción | accepted | 2 |
| ADR-012 | Enmienda retrospectiva: la edición del validador del 20:12 y el precedente verdad-antes-que-código | accepted | 4 |
| ADR-013 | Escritores declarados por almacén: del escritor único al multiconjunto writer-registro | accepted | 1 |
| ADR-014 | Límites y alcance declarados del taller: qué NO es este sistema | accepted | 4 |
| ADR-015 | Raíz de confianza del motor: guard total, token de sesión HMAC y manifiesto firmado | accepted | 19 |
| ADR-016 | Preparación para proyectos reales: núcleo limpio (vaciador) e instalación gobernada (onboarding) | accepted | 2 |
| ADR-017 | Universalidad del núcleo: el invariante vive en el código, el nombre vive en la base | accepted | 4 |
| ADR-018 | Capa de memoria evolutiva: limpiar es condensar, la memoria consulta nunca ejecuta | accepted | 5 |
| ADR-019 | Memoria Instrumentada: telemetría gobernada y confianza Bayesiana | accepted | 11 |
| ADR-020 | Telemetría Retroactiva Convergente y ciclo de vida de capacidades | accepted | 1 |
| ADR-021 | JEV V2: agente real de enrutamiento por inferencia externa con contexto RAG (fase 11) | accepted | 7 |
| ADR-022 | Criptografía de operador diferida: HSM/KMS con triggers de activación (fase 13) | superseded | 1 |
| ADR-023 | Contrato F13 v2: techo de tamaño 52 KiB con nota, cobertura de auditoría completa e inderogable | superseded | 2 |
| ADR-024 | Diario de auditoría nativo (SCHEMA_V7): el diagnóstico vive en la base, EAGER, con hash de evidencia anclable | accepted | 5 |
| ADR-025 | Registro de techos formales de fase 13: lo que la evidencia de ataque demostró que no se cierra desde el stdlib | accepted | 0 |
| ADR-026 | Plan F15 verificado: sandbox² como política, gate obligatorio, DB_PATH_GUARD, check 37 y retiro de residuos | accepted | 3 |
| ADR-027 | Registro de formas canónicas de operaciones y procedimientos (memoria estructural del motor) | accepted | 9 |
| ADR-028 | Régimen de actualización de la documentación de estado: SOLICITADA con criterio observable por digest de sección | accepted | 1 |
| ADR-032 | Cobertura declarada del grafo de impacto: módulos contratados y criterios como nodos, con la regla del no-huérfano | accepted | 0 |
| ADR-033 | Auto-derivación del grafo de impacto | accepted | 0 |
| ADR-034 | Enmienda de R9 (RUTA_PROTEGIDA): nodos, no rutas | accepted | 0 |
| ADR-035 | Clausura transitiva con filtro y tope (CS-B) | accepted | 0 |
| ADR-037 | Enum tipo_arista extendido con 'usa' (migración V9) | accepted | 0 |
| ADR-038 | Observabilidad del taller: 3 checks + resume-from-ZIP | accepted | 0 |
| ADR-039 | Gobernanza de tareas y ancla del diario de specs | accepted | 0 |
| ADR-049 | Separación core/ejemplo del taller y régimen diario de graph_derivations | accepted | 0 |
| ADR-051 | Adversarialidad del Motor como Ley (check 51 ADVERSARIAL-VERIFIED) | accepted | 0 |
| ADR-052 | Telemetría Coherente: decisión por medición (Nivel 2, memoria) | accepted | 0 |
| ADR-053 | Perímetro de ancla extendido a las herramientas de auditoría (T.10) | accepted | 0 |
| ADR-056 | Separación de linajes: referencia inmutable vs. trabajo | accepted | 0 |
| ADR-058 | Formaliza la superación histórica del techo (52K→56K→57344) | accepted | 0 |
| ADR-059 | Tronco sucesor: padre_v7 continúa el linaje de trabajo V5.2 | accepted | 0 |
| ADR-061 | Tercera clase de linaje: motor_v8, el motor mutable bajo ley | accepted | 0 |
| ADR-064 | Proyección completa: 16 vistas canónicas derivadas de la BD | accepted | 4 |
| ADR-065 | Conectores JEV/broker: techo con decisión del Propietario | accepted | 2 |
| ADR-066 | Hash AST del árbitro y proof ligado al estado | accepted | 3 |
| ADR-068 | Frontera identidad/acceso: canon() POSIX para la BD, disco() nativo para el filesystem | accepted | 3 |
| ADR-069 | Check 54 · ANTI-HARDCODEO por AST: 12 clases medidas, no grep ciego (ADR-042) | accepted | 8 |
| ADR-070 | VISTA_PROGRESO: observación de progreso del taller en cada cierre (función pura de la BD) | accepted | 4 |
| ADR-121 | T10/T12: C03 y C19 COMPLETA con denominador; C09 bloqueada por duplicacion | accepted | 1 |
| ADR-122 | T3: H9 por propiedad AST; lista negra retirada | accepted | 1 |
| ADR-129 | D3/D4: C04 1/1 COMPLETA y 14 destinos del pool | accepted | 0 |
| ADR-131 | C05: guard JEV + eje de criterios ejecutados; CRIT-065-1 medido | accepted | 0 |
| ADR-132 | C05 COMPLETA 9/9: conteos re-cotejados y techo externo declarado | accepted | 0 |
| ADR-134 | Fanout 9 acotado al validador orquestador | accepted | 1 |
| ADR-135 | Seed de capacidades no revierte estados ejecutados (C05 reparada) | accepted | 1 |
| ADR-137 | Guard de no-downgrade de capacidad y C05 restaurada | accepted | 1 |
| ADR-216 | Contrato de persistencia sustituible | accepted | 0 |
| ADR-217 | Primer consumidor desacoplado de la persistencia | accepted | 0 |
| ADR-218 | Unidad 3 del frente con corrección de proveedor | accepted | 0 |
| ADR-219 | Unidad 4 con horizontales clasificados | accepted | 0 |
| ADR-220 | Frente de adaptadores cerrado 6/6 | accepted | 0 |
| ADR-223 | Guard portable a núcleos limpios | accepted | 0 |
| ADR-AGENTS-NUCLEO-1727 | AGENTS-NUCLEO cableado al validador | accepted | 0 |
| ADR-AMEND-GUARD-1580 | Amend: guardia ssot_meta con fallback | accepted | 0 |
| ADR-AMEND-GUARD2-1593 | Amend: SPEC_SIN_EXPECT_HASH restaurado | accepted | 0 |
| ADR-ARBITER-FIX-1394 | Arbitro de patrones: guarda de no-regeneracion | accepted | 0 |
| ADR-ARBITER-ORDER-1411 | Arbiter: marca antes del amend | accepted | 0 |
| ADR-ATAQUES-REG-1658 | Ataques D1/S1/C5b con registro | accepted | 0 |
| ADR-C09-RETIRO-180 | Retiro C09 por dedup C09?C20 | accepted | 0 |
| ADR-CACHE-1205 | Cach? determinista y consumidor real | accepted | 0 |
| ADR-CAP-CHECKS-1726 | Checks del registro de capacidades | accepted | 0 |
| ADR-CAP-GUARD-1725 | Registro de capacidades gobernado | accepted | 0 |
| ADR-CHECKPOINT-BLOCKS-1244 | Bloques append-only para diarios y evidencia viva | accepted | 0 |
| ADR-CHECKPOINT-CORE-V15 | Integración CORE real de checkpoints v15 | accepted | 0 |
| ADR-CHECKPOINTS-NUCLEO-1651 | Checkpoints: NO_APLICA en nucleo limpio | accepted | 0 |
| ADR-CICLO-177 | ADR-CICLO-177 | accepted | 0 |
| ADR-CICLO-178 | ADR-CICLO-178 | accepted | 0 |
| ADR-CICLO-179 | ADR-CICLO-179 | accepted | 0 |
| ADR-D5-ORDEN-1215 | Orden D5 antes del ancla de evidencia | accepted | 0 |
| ADR-ENLACES-140 | ADR-ENLACES-140 | accepted | 0 |
| ADR-ENLACES-155 | ADR-ENLACES-155 | accepted | 0 |
| ADR-EVAL3-001 | EVAL3: acreditacion de criterios por positiva + negativa ROJA + ausencia | accepted | 3 |
| ADR-EXCEPTIONS-LIFECYCLE-1659 | Excepciones: ciclo de vida con supersede | accepted | 0 |
| ADR-F13-PREFLIGHT-183 | Excepci?n m?nima F13 preflight | accepted | 0 |
| ADR-FINAL-143 | ADR-FINAL-143 | accepted | 0 |
| ADR-FINAL-165 | ADR-FINAL-165 | accepted | 0 |
| ADR-FRONTEND-233 | Frontend local gobernado: proyecciÃ³n read-only, intake y registro aditivo (H-P0..H-P8) | accepted | 0 |
| ADR-GATE-DOUBLE-1216 | Doble de coherencia independiente del gate | accepted | 0 |
| ADR-GRAFO-158 | ADR-GRAFO-158 | accepted | 0 |
| ADR-H25-REFUTADO-1235 | H25 refutado: el Buscador no usa exploraci?n aleatoria | accepted | 0 |
| ADR-HA-1 | Adaptadores de reloj de proceso independientes del harness (H-A1..H-A6) | accepted | 0 |
| ADR-HA-2 | Absorción supply-chain del skill Diagram Design para autoría editorial de diagramas | accepted | 0 |
| ADR-HI-1 | Estabilizador de arranque: handoff y presupuesto de contexto como capability gobernada | accepted | 0 |
| ADR-HQ-ACCIONES-HISTORIAL | Historial de acciones por boton en estado/ (ts, accion, rc, duracion) | accepted | 0 |
| ADR-HQ-ACCIONES-SCRIPT | Botones de mantenimiento por script en la Vista Motor (validar, cotejo, limpiar, regenerar, paquete) | accepted | 0 |
| ADR-HQ-ACTUALIZACION-AUTO | Actualizacion automatica de las vistas (refresco suave + ventana de Sesion ampliable) | accepted | 0 |
| ADR-HQ-ADV-LOADONCE | Conteo de hallazgos test en memoria con equivalencia total | accepted | 0 |
| ADR-HQ-ADV-MUTA | ADV mide mutación de motor por contratos, no por menciones del grafo | accepted | 0 |
| ADR-HQ-ALERTAS-HONESTAS | Alertas honestas: evidencia historica no pinta rojo eterno y la puerta no alarma por iterar | accepted | 0 |
| ADR-HQ-AMEND-PRELOAD | Amend sin triple trabajo: F16 combinado, sincronizar y derivacion con preloads | accepted | 0 |
| ADR-HQ-ANCLA-DOMINIO | Ancla de dominio por perfil: contratos .rs/.go derivados al grafo (puerta abierta a otros lenguajes) | accepted | 0 |
| ADR-HQ-ARBOL-COMPARTIDO | Árbol AST compartido: preflight/diagnostic/arbiter consumen arbol_cacheado | accepted | 0 |
| ADR-HQ-ARTEFACTOS-DORMIDOS | checkpoint_artifacts dormida por diseno: escritor vivo, cero artefactos declarados en el taller | accepted | 0 |
| ADR-HQ-AST-CACHE | Cache AST por proceso con clave (ruta, mtime_ns, tamano) | accepted | 0 |
| ADR-HQ-ATLAS-DENOMINADOR | Atlas con denominador honesto y tour que no reaparece tras el refresco | accepted | 0 |
| ADR-HQ-ATLAS-DEPS | Atlas: el inspector separa inferiores/superiores/horizontales y entrega el comando del agente | accepted | 0 |
| ADR-HQ-ATOMICIDAD | Atomicidad obligatoria: cada pedido se descompone en cambiosets atomicos con su sandbox y su prueba | accepted | 0 |
| ADR-HQ-AUDIT-ACCIONABLE | Auditoria accionable: razonamiento con tasa y filtro sin-pasos, leyes citadas reales, glosario sin blanco y contador de propuestas | accepted | 0 |
| ADR-HQ-AUDIT-FIX | Correcciones de la auditor?a externa: ramas N2, documentaci?n y script hu?rfano | accepted | 0 |
| ADR-HQ-AUDITORIA-CALIDAD | Auditoria de calidad gobernada: evaluacion registrada, arreglos por slices posteriores | accepted | 0 |
| ADR-HQ-AUDITORIA-FORENSE | Auditoria forense: ruido medido, cuello _copia y patron de poda segura (sin podar aun) | accepted | 0 |
| ADR-HQ-AUDITORIA-NECESIDAD | Auditoria de necesidad: respuesta medida a si todos los procesos y ciclos son necesarios | accepted | 0 |
| ADR-HQ-AUTOAUDITORIA | Auto-cuestionario con evidencia: calidad, herencia en el hijo, limpieza, dataset y deudas nuevas | accepted | 0 |
| ADR-HQ-B3-REVISION-A | Revision manual B3 (tanda A): 55 hallazgos con veredicto por la puerta | accepted | 0 |
| ADR-HQ-B3-REVISION-B | Revision manual B3 (tanda B): 55 hallazgos restantes, vacios a cero | accepted | 0 |
| ADR-HQ-B4-REVISION | Revision B4: propuestas pendientes arbitradas (0) y excepciones activas re-confirmadas con vencimiento | accepted | 0 |
| ADR-HQ-BAT-REAL | Correccion gobernada del proof de bateria del ciclo frontend | accepted | 0 |
| ADR-HQ-BAT-REAL-2 | Aclaracion del proof de bateria (supersedes ADR-HQ-BAT-REAL) | accepted | 0 |
| ADR-HQ-BAT-SOLO-B | Batería: validate --solo por caso en P01/P06-P15 | accepted | 0 |
| ADR-HQ-BAT-SOLO-C | Batería: validate --solo en f10 (H02) y f11b (PREFLIGHT) | accepted | 0 |
| ADR-HQ-BAT-SOLO-D | Batería: validate --solo HONESTY/PATTERN en familias f15/f16 | accepted | 0 |
| ADR-HQ-BATERIA-PALANCAS | Batería: familias en procesos paralelos, hash-pyc en sus copias y scheduling LPT | accepted | 0 |
| ADR-HQ-BATOPT-CASOS-NUEVOS | Bateria: casos nuevos P37 UTC-EXPLICITO y P38 tamper de cache AST (denominador 98->100) | accepted | 0 |
| ADR-HQ-BATOPT-DERIVA | Grafo: derivar la arista usa tgd_battery_f11d -> tgd_battery (OBS-2 tras #2141) | accepted | 0 |
| ADR-HQ-BATOPT-FRONTEND | Flujo: la bateria se lee del artefacto (100 casos, copias y subprocesos por prueba) | accepted | 0 |
| ADR-HQ-BATOPT-HARDCOPY | Bateria: copia de ataque con hardlinks solo en subarboles de solo lectura + guardian P36 | accepted | 0 |
| ADR-HQ-BATOPT-P38-SIN-DIARIO | Bateria: P38 aisla la cache AST del sellado de checkpoints (--sin-diario) | accepted | 0 |
| ADR-HQ-BATOPT-TELEMETRIA | Bateria: telemetria por prueba (copias/subprocesos/validar y segundos) en el JSON | accepted | 0 |
| ADR-HQ-BATOPT-WORKERS | Bateria: workers por defecto cpu//2 (tope 4) en vez de 8/nucleos | accepted | 0 |
| ADR-HQ-BENCHMARK-IMPACTO | Benchmark de impacto sin entrenar: declarado F1=0.5996 sobre n=157 con oro | accepted | 0 |
| ADR-HQ-BENCHMARKS-DERIVADOS | Benchmarks derivados sin entrenar: patron, razonamiento y solape-proxy medidos | accepted | 0 |
| ADR-HQ-BUILD-RELOAD | Recarga automatica al cambiar el codigo de la UI (ui_build en /api/status) | accepted | 0 |
| ADR-HQ-C09-REWIRE | Rewire C09->C20: la deduplicacion declarada en #1117 se completa en los enlaces | accepted | 0 |
| ADR-HQ-C4-MAPA | Mapa de criterios completo: 319 clasificados y 5 advertencia declarados informativos sin runner | accepted | 0 |
| ADR-HQ-C4-MAPAFINO | Mapeo fino C4 completo: los 319 criterios clasificados, cero sin runner | accepted | 0 |
| ADR-HQ-CACHE-FIRMADA | Caché AST persistente firmada entre procesos (opt-in por entorno) | accepted | 0 |
| ADR-HQ-CACHE-VIVA | Cache de seleccion poblada en vivo: cada bateria deja su acceso registrado | accepted | 0 |
| ADR-HQ-CAPREF-C09 | C09 declarada con su destino: elements_ref cierra la deduplicacion sin resucitarla | accepted | 0 |
| ADR-HQ-CARD-DERIVED | La tarjeta deriva sus conteos de las fuentes vivas | accepted | 0 |
| ADR-HQ-CHECK | Check de escritura gobernada en taller | accepted | 0 |
| ADR-HQ-CHECK54-1P | Check 54 en una pasada con huella identica | accepted | 0 |
| ADR-HQ-CHECK54-REGEX | check_54: regex precompiladas, import único y sin leer fuente si hay árbol | accepted | 0 |
| ADR-HQ-CHECK54-TOTAL | check_54 automatico total: universo vivo .py + .mjs/.js sin tope fijo | accepted | 0 |
| ADR-HQ-CHECK54-TREE | check_54 reusa el árbol AST cacheado (sin re-parsear el motor) | accepted | 0 |
| ADR-HQ-CHECKPOINTS-PRELOAD | CHECKPOINTS: precarga única por verificar() (cobertura/artefactos/cuerpos/findings/rowids) | accepted | 0 |
| ADR-HQ-CKPT-BISECT | Cobertura por bisect con excepcion de techo declarada | accepted | 0 |
| ADR-HQ-COBERTURA-CACHE | Cobertura instantanea: cache por GSH en el gateway (nunca rancia) | accepted | 0 |
| ADR-HQ-COBERTURA-MAPA | tgd_cobertura: el mapa modulo/check <-> casos se genera, no se afirma | accepted | 0 |
| ADR-HQ-COBERTURA-RETIRO | Retiro de capability_coverage: tabla gobernada sin un solo escritor en el arbol | accepted | 0 |
| ADR-HQ-COTEJO-REGISTRO | Cotejo unico cambio->registro en el proceso y limpieza de copias a >=1 dia | accepted | 0 |
| ADR-HQ-D1-NOMBRES | Nombres que no colisionan: patrones del vault (30) vs formas operacionales (89 en BD) | accepted | 0 |
| ADR-HQ-D6-TELEMETRIA | Telemetria de familias real: segundos por caso desde el JSON de f15/f16 al worker | accepted | 0 |
| ADR-HQ-DATASET-BENCH-VISIBLE | Benchmark y salud-puerta visibles en Auditoria (falsos verdes a la vista) | accepted | 0 |
| ADR-HQ-DATASET-DEDUP | Exportacion de dataset deduplicada por spec_sha con estadisticas de contaminacion en el manifiesto | accepted | 0 |
| ADR-HQ-DATASET-EJEMPLOS | Ejemplos de adjudicacion versionados: entrada/contexto/salida/provenance/split + descontaminacion asertada | accepted | 0 |
| ADR-HQ-DATASET-FORMATOS | Exportacion en tres formatos: jsonl, json y csv desde el mismo exportador | accepted | 0 |
| ADR-HQ-DATASET-FORMATOS-UI | Formato de exportacion elegible en Auditoria: JSONL, CSV o JSON | accepted | 0 |
| ADR-HQ-DATASET-HEALTH | Salud del dataset de entrenamiento: auditoria de ruido y exportacion depurada versionada | accepted | 0 |
| ADR-HQ-DATASET-JEV-EXCL | Export sin el veneno JEV: las evaluaciones sin score quedan fuera, declaradas | accepted | 0 |
| ADR-HQ-DATASET-REGISTRO | Cada version real del dataset queda registrada en ssot_meta al exportar | accepted | 0 |
| ADR-HQ-DATASET-VIGENTE | Dataset vigente por numero de version: DATASET_v10 ya manda (v9 no tapaba a v10) | accepted | 0 |
| ADR-HQ-DATASET-VISIBLE | Dataset visible en Auditoria: salud por fuente, conexiones para entrenar y exportacion versionada desde la UI | accepted | 0 |
| ADR-HQ-DATOS-VIVOS | Alarma de datos viejos: SIN VIVO con antiguedad si el SSE se corta | accepted | 0 |
| ADR-HQ-DELIVERY-ESTATICO | tgd_delivery adoptado: import estatico en amend (consumo visible en el grafo) | accepted | 0 |
| ADR-HQ-DELTA-GOB | Gobernanza del delta de la negativa controlada de escritura | accepted | 0 |
| ADR-HQ-DEPS-CLI | tgd_deps: dependencias superiores/inferiores/horizontales para el agente antes de la spec | accepted | 0 |
| ADR-HQ-DICT-JSON | Registros JSON estructurados fuera de la amnistía de tokens del diccionario | accepted | 0 |
| ADR-HQ-DRILL-FRESH | Frescura visible del drill de restauración con alerta a 90 días | accepted | 0 |
| ADR-HQ-DSH-DETECTION | Deteccion DSH incorporada en el gateway sin degradar OpenCode (expand acotado) | superseded | 0 |
| ADR-HQ-DSH-DETECTION-FECHA | Deteccion DSH incorporada en el gateway sin degradar OpenCode (expand acotado) — fecha corregida | accepted | 0 |
| ADR-HQ-DSH-PLUGINS-SCAN | Deteccion DSH escanea los plugins del perfil y la vista los refleja | accepted | 0 |
| ADR-HQ-DSHDET-GOBIERNO | Gobierno de archivos DSHDET: ancla sha de los 3 archivos del slice en tgd_taller_write | superseded | 0 |
| ADR-HQ-DSHDET-GOBIERNO-FECHA | Gobierno de archivos DSHDET: ancla sha de los 3 archivos del slice en tgd_taller_write — fecha corregida | accepted | 0 |
| ADR-HQ-ENCODING-CHECK | Detector de encoding en el arbol: caza UTF-16/mojibake antes del falso negativo | accepted | 0 |
| ADR-HQ-ENLACE-PROCEDENCIA | Enlaces profundos evento->procedencia: Auditor?a e Atlas abren el origen exacto | accepted | 0 |
| ADR-HQ-EVENTOS-VIVOS | Eventos vivos de decisiones y checks en Sesion (sin retirarlos: alimentarlos) | accepted | 0 |
| ADR-HQ-EXTRAER-HASH | extraer_contrato reusa el hash AST cacheado (sin re-hashear) | accepted | 0 |
| ADR-HQ-EXTRAER-TREE | extraer_contrato reusa el árbol AST cacheado (sin re-parsear) | accepted | 0 |
| ADR-HQ-FAM-OVERLAP | Batería: familias f15/f16 solapadas con el pool (worker por PID) | accepted | 0 |
| ADR-HQ-FAM-PARALELAS | Batería: familias f15/f16 en paralelo entre sí (solape con pool descartado por medido) | accepted | 0 |
| ADR-HQ-FIX-P2711-FECHA | Bateria P27.11 hermetico: llave mock del caso sin depender del entorno — fecha corregida | accepted | 0 |
| ADR-HQ-FIX-P2711-HERMETICO | Bateria P27.11 hermetico: llave mock del caso sin depender del entorno | superseded | 0 |
| ADR-HQ-FIXH9-CANCELAR | FIXH9: cancelar el paquete con guarda de plataforma (check54 limpio) | accepted | 0 |
| ADR-HQ-FIXLIB-POOL | FIXLIB: wrappers _liberar_copia por modulo en f10/f11 (FINAL41 cazado en seco, nada roto en vivo) | accepted | 0 |
| ADR-HQ-FIXLIB2-POOL | FIXLIB2: wrappers _liberar_copia en f8/f9 (mismo patron perezoso, FINAL42 cazado en seco) | accepted | 0 |
| ADR-HQ-FIXREP-EVENTOS | FIXREP: representantes completos y check desde el FINAL mas nuevo real | accepted | 0 |
| ADR-HQ-FLOW-BASELINE | Baseline TALLER_WRITE con nombre canónico 10_Frontend/ (corrección de #2103) | accepted | 0 |
| ADR-HQ-FLOW-BATTERY97 | Las 97 visibles en Flujo: cada prueba con su check, desde el artefacto de la corrida | accepted | 0 |
| ADR-HQ-FLOW-CLARO | Flujo legible y veraz: etapas por defecto, strip con artefacto vencido declarado, rechazos traducidos | accepted | 0 |
| ADR-HQ-FLOW-UX | Flujo entendible: intro guiada, evidencia a un clic y etiquetas llanas (solo presentación) | accepted | 0 |
| ADR-HQ-FLOW-VIVO | Tira de Flujo viva: validate por sesion BD y bateria por ultimo FINAL (sin artefactos congelados) | accepted | 0 |
| ADR-HQ-FLUJO-ACTUALIZADO | Etapas del flujo alineadas con la arquitectura vigente (tgd_deps, JEV, bateria telemetrica) + chip JEV en Sesion | accepted | 0 |
| ADR-HQ-FORMS-B3 | Forma registrada para finding_revision (las revisiones B3 ya tienen canon) | accepted | 0 |
| ADR-HQ-FORMS-REWIRE | Formas registradas para capability_rewire y capability_elements_ref (sin unidades huerfanas) | accepted | 0 |
| ADR-HQ-FRESCO-DB | Base fresca: derivación FK-segura y micro-test autocontenido (DIAG/H06) | accepted | 0 |
| ADR-HQ-FRONT-COBERTURA | Cobertura por clase visible en la Vista Motor (lane frontend, primera variedad real de ocupacion) | accepted | 0 |
| ADR-HQ-FRONTEND-CICLO | Frontend y flujo en vivo: campos declarados, aristas explicadas y movimiento real | accepted | 0 |
| ADR-HQ-GO-DERIVA | Grafo: derivar la arista usa tgd_go_extract -> tgd_common (OBS-2 tras #2160) | accepted | 0 |
| ADR-HQ-GO-EXTRACTOR | Extractor Go stdlib en canary: items/imports/hash de superficie para dominios no-Python | accepted | 0 |
| ADR-HQ-GRAFO-CACHE | Atlas sin espera infinita: grafo cacheado por GSH + timeout con reintentar | accepted | 0 |
| ADR-HQ-HANDOFF-HEAD | Correcci?n gobernada de cabeceras de HANDOFF y HQ | accepted | 0 |
| ADR-HQ-HASH-STREAM | Hashing canónico en streaming (mismos bytes, sin materializar el dump) | accepted | 0 |
| ADR-HQ-HERENCIA-SIEMPRE | Vigias anti-congelamiento: herencia_hijo y dataset_vigente en el checklist del proceso | accepted | 0 |
| ADR-HQ-HIJO-ASISTENTE | Asistente de hijo fresco por boton (genesis en staging, sin encender el hijo) | accepted | 0 |
| ADR-HQ-HIJO-SELFRECONOCIDO | HIJO-VERIFIED se reconoce a si mismo (hijo instalado en su raiz, validate 73/73 en sitio) | accepted | 0 |
| ADR-HQ-HONESTIDAD-CHECKS | Sin checks fabricados: CAP-02 derivado con artefacto real, Sesion sin check inventado y propuestas paginadas | accepted | 0 |
| ADR-HQ-IMPACT-1PASS | IMPACT-EVIDENCE en una pasada (sets precargados, spec parseada una vez) | accepted | 0 |
| ADR-HQ-JEV-CONFIG | Proveedor y modelo de JEV gobernados por meta; la llave solo por entorno | accepted | 0 |
| ADR-HQ-JEV-DIARIO | jev_receipts_v2 clasificada como diario (guard total, fuera del GSH) | accepted | 0 |
| ADR-HQ-JEV-FUNDACION | jev_receipts_v2 nace en la fundacion y fanout de amend declarado en 10 | accepted | 0 |
| ADR-HQ-JEV-PERMANENTE | Configuracion JEV permanente: propuesta del Propietario consumida por la puerta | accepted | 0 |
| ADR-HQ-JS-ANCLA | Ancla de dominio JS: el frontend entra a contracts (drift cazado por F09) | accepted | 0 |
| ADR-HQ-JS-EXTRACTOR | Extractor JS stdlib en canary: items/imports/rutas + hash de superficie del frontend | accepted | 0 |
| ADR-HQ-LIMPIEZA-COPIAS | Limpieza del sandbox completa: inventario con todos los prefijos propios en TEMP | accepted | 0 |
| ADR-HQ-MEMO-RO | Memoización solo-lectura de hashes canónicos (snapshot + data_version) | accepted | 0 |
| ADR-HQ-MICROTEST-FIX | Micro-test vivo: revisores en su fundación y E3c caza SQL en operación | accepted | 0 |
| ADR-HQ-MIRADA-UNA | Una sola mirada por defecto en Flujo: adios 'dos miradas' y tabla de Procesos duplicada | accepted | 0 |
| ADR-HQ-MODULO-RENAME | Nombre propio del check de escritura gobernada y reparación de arista | accepted | 0 |
| ADR-HQ-MOLDE-CIERRE-GENESIS | Génesis v2 del molde: manifiesto, entrega ZIP, dataset reconciliado y publicación final | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT | Molde sincronizado con el motor BATOPT (hijo fresco 72/72, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT10 | Molde re-sincronizado tras registro/dataset visible (hijo fresco 72/72, sin encender hijos) | superseded | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT10B | Molde10 alineado con dataset visible (hijo fresco 72/72, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT11 | Molde11 con benchmark visible en Auditoria (hijo fresco 72/72, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT12 | Molde12 con benchmarks derivados y exportacion multiformato (hijo fresco 72/72, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT13 | Molde13 ciclo calidad 1-3: techos, huerfanos, cache viva (hijo fresco 72/72, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT14 | Molde14 con casos P45/P46 aislados del registro vivo (hijo fresco 72/72, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT15 | Molde15 ciclo 2: cobertura, extractor JS y check54 total (hijo fresco 72/72, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT16 | Molde16 ciclo 3: datos sin tablas fantasma y dedup C09 completada (hijo fresco 72/72) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT17 | Molde17 con P51 idempotente (hijo fresco 72/72, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT18 | Molde18 ciclo 4: JEV permanente, revisiones B3 y check54 total (hijo fresco 72/72) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT19 | Molde19 ciclos 4-5: JEV permanente, B3 completo y superficie Motor (hijo fresco 72/72) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT2 | Molde re-sincronizado tras deps/atlas (hijo fresco 72/72, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT20 | Molde19 ciclos 4-5: JEV permanente, B3 completo y superficie Motor (hijo fresco 72/72) | superseded | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT20B | Molde20 con solape real y check SUPERSEDE (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT21 | Molde19 ciclos 4-5: JEV permanente, B3 completo y superficie Motor (hijo fresco 72/72) | superseded | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT21B | Molde21 con paquete_listo en UTC (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT22 | Molde19 ciclos 4-5: JEV permanente, B3 completo y superficie Motor (hijo fresco 72/72) | superseded | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT22B | Molde22 con mapa C4 completo y solape real (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT23 | Molde23 nucleo resincronizado (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT24 | Molde24 nucleo resincronizado con patrones/totales/cotejo (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT25 | Molde25 nucleo resincronizado con actualizacion auto y acciones (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT26 | Molde26 nucleo resincronizado con build-reload/cobcache/vivo/limpieza (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT27 | Molde27 nucleo resincronizado con timeout/cancelar/historial/hijo/atlas (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT28 | Molde28 nucleo resincronizado con eventos/flow vivos (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT29 | Molde29 nucleo resincronizado con hijo-autorreconocido (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT3 | Molde re-sincronizado tras Rust (hijo fresco 72/72, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT30 | Molde30 nucleo resincronizado con _copia hibrida (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT31 | Molde31 nucleo resincronizado con pool de copias (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT32 | Molde32 nucleo resincronizado con fixlib-pool (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT33 | Molde33 nucleo resincronizado con fixlib2-pool (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT34 | Molde34 nucleo resincronizado con vigias herencia/dataset (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT35 | Molde35 nucleo resincronizado con alertas-honestas y enlaces (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT36 | Molde36 nucleo resincronizado con tour-vista y mirada-una (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT37 | Molde37 nucleo resincronizado con grafo-cache (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT38 | Molde38 nucleo resincronizado con respira-cache-sesion (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT39 | Molde39 nucleo resincronizado con dataset-vigente-por-numero (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT4 | Molde re-sincronizado tras Go/ancla/MWG (hijo fresco 72/72, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT40 | Molde40 nucleo resincronizado con sesion-por-huella (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT41 | Molde40 nucleo resincronizado con deteccion DSH incorporada (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT42 | Molde40 nucleo resincronizado con deteccion DSH y bateria hermetica (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT43 | Molde40 nucleo resincronizado con escaneo de plugins DSH (hijo fresco 73/73, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT5 | Molde re-sincronizado tras JEV-CFG/honestidad (hijo fresco 72/72, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT6 | Molde re-sincronizado tras flujo/auditoria accionable (hijo fresco 72/72, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT7 | Molde re-sincronizado tras patrones/JEV visible (hijo fresco 72/72, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT8 | Molde re-sincronizado tras encoding/proceso/dataset (hijo fresco 72/72, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-BATOPT9 | Molde re-sincronizado tras registro/dataset visible (hijo fresco 72/72, sin encender hijos) | accepted | 0 |
| ADR-HQ-MOLDE-SYNC-V62 | Molde sincronizado con el motor mejorado V62 (hijo fresco 72/72, deuda cerrada) | accepted | 0 |
| ADR-HQ-MOLDE-TAREA-FIX12 | Re-anclaje de tareas molde11/molde12 a su changeset real (GATE-PLAN) | accepted | 0 |
| ADR-HQ-MOLDE-VIVO | Molde del instalador refrescado al motor vivo con deuda declarada (hijo 61/72 al nacer) | accepted | 0 |
| ADR-HQ-MWG-TABLES | Tablas del frontend segun Modern Web Guidance (responsive-table): caption, region, scope y sticky | accepted | 0 |
| ADR-HQ-NEC-COBERTURA-2063 | Viabilidad gobernada de N-COBERTURA | accepted | 0 |
| ADR-HQ-NEC-CONTRATOS-DOMINIO-2063 | Viabilidad gobernada de N-CONTRATOS-DOMINIO | accepted | 0 |
| ADR-HQ-NEC-EVIDENCIA-FRESCA-2063 | Viabilidad gobernada de N-EVIDENCIA-FRESCA | accepted | 0 |
| ADR-HQ-NEC-IMPACTO-2063 | Viabilidad gobernada de N-IMPACTO | accepted | 0 |
| ADR-HQ-NEC-NEGATIVAS-2063 | Viabilidad gobernada de N-NEGATIVAS | accepted | 0 |
| ADR-HQ-NEC-PUERTOS-2063 | Viabilidad gobernada de N-PUERTOS | accepted | 0 |
| ADR-HQ-NEEDS-SELECT | Selección de necesidades sin veredicto como propuesta a estudiar | accepted | 0 |
| ADR-HQ-OBS2-DERIVE | Derivar las aristas usa de contracts.conexiones (OBS-2 tras #2099) | accepted | 0 |
| ADR-HQ-OBS2-TRUNCADO | OBS-2: detalle de derivacion sin truncar a media palabra + perdon acotado de la cola legada | accepted | 0 |
| ADR-HQ-OBS3-BATCH | Conteo OBS-3 en una pasada con semantica identica | accepted | 0 |
| ADR-HQ-OCUPACION-FIRMADA | Ocupacion firmada: declarar, persistir y rechazar el solape duro (PREFLIGHT_OCUPACION_*) | accepted | 0 |
| ADR-HQ-OCUPACION-OPCIONAL | La ocupacion es opcional en la forma del sobre (las specs viejas no faltan en ella) | accepted | 0 |
| ADR-HQ-OPT-CUANTIADA | Optimizacion cuantificada del cuello _copia: zips enlazados + copia real en paralelo (32 hipotesis medidas) | accepted | 0 |
| ADR-HQ-OPT-RESET | Pool de copias con reset en la bateria: crear+liberar en 0.19s (antes ~3.4s) | accepted | 0 |
| ADR-HQ-P45-OCUPACION | P45 declara su propia ocupacion y converge su impacto (el gate ya no lo deja sin fila) | accepted | 0 |
| ADR-HQ-P46-AISLAMIENTO | P46 aislado del registro vivo de ocupaciones (nodos libres del conjunto vigente) | accepted | 0 |
| ADR-HQ-P51-IDEMPOTENTE | P51 idempotente: el desenlace del rewire se exige igual antes y despues del slice C5 | accepted | 0 |
| ADR-HQ-PAQ-ENLACE | paquete_listo enlazado a P7 Publicacion (fin de la huerfan?a del grafo) | accepted | 0 |
| ADR-HQ-PAQ-FLUJO | El flujo paquete_instalable se compone con el atomo paquete (diccionario cerrado respetado) | accepted | 0 |
| ADR-HQ-PAQ-ZONAHORARIA | paquete_listo compara en UTC: el zip fresco ya no nace PENDIENTE por zona horaria | accepted | 0 |
| ADR-HQ-PAQFIX-PROSA | La cita ADR-050 en delivery vuelve a ser prosa (el vaciador ya no la cuenta como rastro) | accepted | 0 |
| ADR-HQ-PAQUETE-CANCELAR | Cancelar el paquete en curso con progreso aproximado declarado | accepted | 0 |
| ADR-HQ-PAQUETE-LISTO | Paquete listo permanente: paso 17 del proceso verifica el zip instalable contra el ultimo molde | accepted | 0 |
| ADR-HQ-PAQUETE-UNBUF | Paquete por boton sin buffer (-u): progreso visible durante la corrida | accepted | 0 |
| ADR-HQ-PATRONES-ABSORB | Absorcion de patrones GOBERNANZA analizados: 10 cuadran y 2 formas --suffix se corrigen a su uso real | accepted | 0 |
| ADR-HQ-PATRONES-JEV | Patrones visibles en Auditoria y configuracion JEV visible/accionable en Harness (sin secretos) | accepted | 0 |
| ADR-HQ-PATRONES-TABLA | Tabla completa de patrones absorbidos por categoria en el Registro (BD + vault) | accepted | 0 |
| ADR-HQ-PERFIL-AGNOSTICO | Checks de perfil: AGENTS-NUCLEO/HIJO-VERIFIED se adaptan al hijo agnóstico | accepted | 0 |
| ADR-HQ-PERFIL-DOMINIO | Perfil agnóstico: A01/A03/CAP-01/CAP-05 NO_APLICA declarado (opt-in por meta) | accepted | 0 |
| ADR-HQ-PRELOAD-MENOR | OBS-2 por sets precargados + file_sha256 con caché en proceso | accepted | 0 |
| ADR-HQ-PROCESO-AGENTE | Proceso del agente obligatorio y ejecutable: checklist completa sin que el usuario tenga que pedirla | accepted | 0 |
| ADR-HQ-PROOF-LINK | Reparación gobernada del enlace battery_proof↔estado | accepted | 0 |
| ADR-HQ-PYCACHE-HASH | Batería: snapshot con bytecode hash-validado (PEP 552), nunca por timestamp | accepted | 0 |
| ADR-HQ-REGISTRO-DATASET | Registro de patrones con recomendacion y seleccion, dataset visible en Auditoria y endpoint de exportacion | accepted | 0 |
| ADR-HQ-RESPIRA | El frontend respira: cache TTL de sesion, timeout por defecto y cargas sin solape | accepted | 0 |
| ADR-HQ-RESPIRA2 | El gateway respira de verdad: sesion cacheada por huella de la BD (no por reloj) y chrome honesta | accepted | 0 |
| ADR-HQ-RETIRE | Retiro event-sourced de declaraciones redundantes y escritor del check de escritura | accepted | 0 |
| ADR-HQ-RETIRO-CYCLE-AUDIT | Retiro de tgd_cycle_audit: huerfano real verificado por AST (0 usos vivos) | accepted | 0 |
| ADR-HQ-RUST-EXTRACTOR | Extractor Rust stdlib en canary: items/use/hash de superficie para dominios no-Python | accepted | 0 |
| ADR-HQ-RUST-TCOMMON | Extractor Rust: hash crudo por archivo via tgd_common (sin huerfanos en bases frescas) | accepted | 0 |
| ADR-HQ-RUTAS-GUARDIA | Rutas files/write|delete: guardia 405 deliberada documentada (el retiro quedo refutado por medicion) | accepted | 0 |
| ADR-HQ-SALUD-PUERTA-ABORT | Salud-puerta F5: el abort del amend nace atribuido, corte en este changeset | accepted | 0 |
| ADR-HQ-SESION-FLUJO | Sesion/Flujo accionable: detalle al clic, colores por etapa, totales reales y JEV visible | accepted | 0 |
| ADR-HQ-SOLAPE-REAL | Solape real declaracion-contra-declaracion (el proxy por nodo raro se retira por decision del Propietario) | accepted | 0 |
| ADR-HQ-SPEC-HQ-ARB-CACHE | Cache de modulos en el arbitro de patrones | accepted | 0 |
| ADR-HQ-SUPERSEDE-REPAIR | SUPERSEDE-MISSING con runner (check 73) y las 4 inconsistencias reales reparadas | accepted | 0 |
| ADR-HQ-TARJETA-HONESTA | Tarjeta AGENTS honesta: sin numeros rancios en el bloque derivado | accepted | 0 |
| ADR-HQ-TECHOS-JUSTIFICADOS | Techos justificados sin partir: telemetry y diagnostic con techo declarado y porqu? medido | accepted | 0 |
| ADR-HQ-TIMEOUT-RETRY | Timeouts con reintentar en las secciones lentas (cobertura, dataset, patrones) | accepted | 0 |
| ADR-HQ-TOTALES-VISIBLES | Totales reales de BD visibles en Sesion y Auditoria (ventana honesta, nada borrado) | accepted | 0 |
| ADR-HQ-TOUR-VISTA | El tour ya no tapa Flujo: solo arranca en Atlas y se salta al navegar fuera | accepted | 0 |
| ADR-HQ-TRAZA-GATE | Trazabilidad exigible en la pared, no dependiente del ingenio del modelo | accepted | 0 |
| ADR-HQ-TREE-CACHE | Arboles AST y locales cacheados por proceso con clave de frescura | accepted | 0 |
| ADR-HQ-UI-ZONE | Zona horaria del navegador, fuente única de necesidades y procedencia legible | accepted | 0 |
| ADR-HQ-VALIDATE-SOLO | validate --solo: subconjunto declarado de checks para la batería, default intacto | accepted | 0 |
| ADR-HQ-VENTANA-PREFIRMA | Ventana pre-firma declarada: excepcion formal + marca sin_firma en el dataset | accepted | 0 |
| ADR-HQ-VIABILIDAD-2061 | Veredicto de viabilidad gobernado de las necesidades abiertas | accepted | 0 |
| ADR-HQ-VISTA-MOTOR | Vista Motor: el motor se ve como tal (estado, cobertura, dataset y su accion, agrupados) | accepted | 0 |
| ADR-HQ-WHITELIST-FUNDACION | Whitelist anti-hardcodeo asegurada en la fundacion (el hijo nace con sus exenciones declaradas) | accepted | 0 |
| ADR-HQ-WORKERS-CORES | Batería: workers por defecto = núcleos (tope 8), explícito manda | accepted | 0 |
| ADR-HSM-ENTORNO-UMBRAL-1261 | H15: clave de entorno y separación de umbrales HSM/retención | accepted | 0 |
| ADR-IMPACT-EVIDENCE-1731 | IMPACT-EVIDENCE en el validador | accepted | 0 |
| ADR-INTER-157 | ADR-INTER-157 | accepted | 0 |
| ADR-JEV-RAG-1263 | JEV V2: resumen RAG acotado al agente emisor | accepted | 0 |
| ADR-LIMITES-DISENO-1806 | Limites de diseno aceptados: H20 (nucleo limpio ROJO-esperado) y H24 (denominador en nucleo recien nacido) | accepted | 0 |
| ADR-MERKLE-1214 | D5 Merkle RFC 6962 | accepted | 0 |
| ADR-MICROTEST-CTX | El micro-test declara su contexto: veredicto consciente de la línea base | accepted | 1 |
| ADR-MURO-162 | ADR-MURO-162 | accepted | 0 |
| ADR-MURO-185 | Ratificaci?n MURO de 13 techos | accepted | 0 |
| ADR-MURO-CRYPTO-139 | ADR-MURO-CRYPTO-139 | accepted | 0 |
| ADR-N6-INVENTARIO-159 | ADR-N6-INVENTARIO-159 | accepted | 0 |
| ADR-N6-RECURSO-160 | ADR-N6-RECURSO-160 | accepted | 0 |
| ADR-NECESIDAD-HANDOFF-1979 | Necesidad N-HANDOFF aceptada para la próxima sesión | accepted | 0 |
| ADR-NECESIDAD-HANDOFF-1984 | Propuesta marcada en Auditoría re-anclada para la próxima sesión | accepted | 0 |
| ADR-NUMBERING-GAP-1741 | Frontera append-only de NUMBERING_GAP: 12 huecos historicos declarados y ley ejecutable | accepted | 0 |
| ADR-OBSERVACION-234 | Observación en vivo de la sesión como proyección de artefactos gobernados | accepted | 0 |
| ADR-P24-FIX-1636 | P24.10: STATE_OUTDATED y abort visible | accepted | 0 |
| ADR-P28-FIX-1622 | P28.02: GSH real y operacion hostil | accepted | 0 |
| ADR-P31-REG-1623 | P31: copia efimera con registro y sin db-shm | accepted | 0 |
| ADR-P5-LEGACY-1735 | Deprecacion declarada de tabla muerta y claves legacy | accepted | 0 |
| ADR-PATTERN-COMPLETE-1239 | Registro PATTERN completo y veredictos individuales | accepted | 0 |
| ADR-PATTERN-COVER-1413 | PATTERN: propuesta aceptada cubre faltante en la forma | accepted | 0 |
| ADR-PATTERN-FORMS-1238 | Formas AST completas para todas las operaciones usadas | accepted | 0 |
| ADR-PATTERN-HASH-1237 | Re-anclar hashes de formas spec tras schema v13 | accepted | 0 |
| ADR-PATTERN-NOPROP-1579 | PATTERN: sin propuesta, faltante cubierto por la forma | accepted | 0 |
| ADR-PATTERN-PROP-1578 | PATTERN: propuesta aceptada por changeset | accepted | 0 |
| ADR-PORTABILIDAD-1196 | Portabilidad real Windows/WSL | accepted | 0 |
| ADR-PREFLIGHT-R8-1615 | Preflight: R8 escanea spec completa | accepted | 0 |
| ADR-PREFLIGHT-R8-REVERT-1616 | Preflight: R8 restaurado a operations-only | accepted | 0 |
| ADR-RACE-FIX-1398 | Amend: GSH vivo de ssot_meta, no snapshot | accepted | 0 |
| ADR-REAUDITORIA-163 | ADR-REAUDITORIA-163 | accepted | 0 |
| ADR-RETIRO-F22I-F22C | ADR-RETIRO-F22I-F22C | accepted | 0 |
| ADR-SEGMENTACION-DIARIO-1808 | Segmentacion append-only del diario y ancla externa encadenada (H16/H22/SIN-CUOTAS) | accepted | 0 |
| ADR-SIN-DANO-161 | ADR-SIN-DANO-161 | accepted | 0 |
| ADR-SPEC-SIN-HASH-1617 | Amend: SPEC_SIN_EXPECT_HASH en guardia ssot_meta | accepted | 0 |
| ADR-SUPERSEDE-TECHO-155 | ADR-SUPERSEDE-TECHO-155 | accepted | 0 |
| ADR-T14-GENERICO-001 | Dominio mínimo neutro (instalación desnuda) | accepted | 3 |
| ADR-T14-MULTIMEDIA_USB-001 | Norma rectora del sistema de Multimedia USB Sede del Litoral | accepted | 3 |
| ADR-T14-PROMO_HUB-001 | PROMO-HUB · hub promocional con 18+, media con consentimiento y comentarios moderados | accepted | 28 |
| ADR-TECHO-DOMINIO-136 | ADR-TECHO-DOMINIO-136 | accepted | 0 |
| ADR-TECHO-SSOT-1730 | Techo de enmienda leido del SSoT | accepted | 0 |
| ADR-TREN-CIERRE-164 | ADR-TREN-CIERRE-164 | accepted | 0 |
| ADR-V82-CONTEXT-1243 | H10 contextual y H8 con default seguro | accepted | 0 |
| ADR-V82-H8-SAFE-1245 | H8 analiza variables usadas despu?s de la rama | accepted | 0 |
| ADR-VALIDATE-JSON-1736 | Validate con salida JSON | accepted | 0 |
| ADR-VERIF-PASO-1412 | Arbitro: verif_paso derivado del registro | accepted | 0 |
| JUEZ-C06-C08-137 | JUEZ-C06-C08-137 | accepted | 0 |
| JUEZ-C23-001 | Veredicto del Propietario: C23 funcional VERDE | accepted | 0 |
| N6-DISENO-138 | N6-DISENO-138 | accepted | 0 |

## ADR-000 — La tríada documental y la jerarquía de verdad

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** La autoridad del TGD es una tríada documental (ADRs/PDRs/DFDs) con jerarquía de verdad de tres niveles: Nivel 1 inmutable en vigencia, Nivel 2 contratos y código, Nivel 3 skills y herramientas. Primero se escribe la verdad en los documentos, después se refleja en contratos, al final se codifica.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `DOCS_MISSING` | todo archivo de código cita el documento del Nivel 1 que lo autoriza | bloqueante | recorrer archivos y contrastar la cita contra el registro de decisiones |
| `HIERARCHY_VIOLATION` | ninguna skill invoca directamente al código del núcleo documental | bloqueante | inspección de la lista de capacidades expuesta a las skills |
| `LEVEL1_DIRECT_WRITE` | ninguna escritura modifica un documento del Nivel 1 sin enmienda aceptada | bloqueante | vigilar el almacén documental: el escritor único es el proceso de enmienda |

## ADR-001 — Formato canónico y ciclo de vida de los registros

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Todo registro de decisión usa plantilla canónica con identificador monótono, fecha ISO, estado de un alfabeto cerrado de cuatro valores, dominio, contexto, decisión, alternativas, consecuencias y criterios verificables con código estable. Una enmienda no renumera: crea registro nuevo.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `NUMBERING_GAP` | la numeración de registros no tiene huecos ni repeticiones [ENMIENDA ADR-NUMBERING-GAP-1741: la ley se ejecuta desde la frontera del changeset #1741; los 12 huecos historicos (29,36,40,41,54,55,62,63,83,115,119,198) quedan declarados irrecuperables y no se rellenan; un hueco nuevo despues de la frontera (p. ej. 235) es ROJO] INFORMATIVO DECLARADO (C4 2026-12-12): sin runner automatico a la fecha; advertencia no bloqueante por diseno ? su caza es manual/externa y queda inventariada en tgd_cobertura (mapa de criterios). | advertencia | enumerar el directorio y verificar la secuencia |
| `RECORD_SCHEMA_INVALID` | todo registro valida contra la plantilla canónica | bloqueante | validación de campos obligatorios y tipos al guardar |
| `STATE_UNKNOWN` | todo estado pertenece al alfabeto cerrado de cuatro valores | bloqueante | validación contra la lista de estados |
| `SUPERSEDE_MISSING` | todo registro superseded cita a su reemplazo, y viceversa INFORMATIVO DECLARADO (C4 2026-12-12): sin runner automatico a la fecha; advertencia no bloqueante por diseno ? su caza es manual/externa y queda inventariada en tgd_cobertura (mapa de criterios). | advertencia | grafo de reemplazos bidireccional completo |

## ADR-002 — Evidencia append-only: Merkle, firma Ed25519 y anclaje

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** El almacén de evidencia es append-only con árbol Merkle según RFC 6962, canonización JCS (RFC 8785), firma individual Ed25519 (RFC 8032) por entrada y raíz, y anclaje externo (RFC 3161 o etiqueta git firmada) con frescura máxima declarada. El almacén vacío jamás respalda un veredicto.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `ANCHOR_STALE` | todo ancla externo está dentro de su ventana de frescura [SUPERSEDED BY C-PROMO_HUB-HUB-ANCLA-EXT] | bloqueante | contrastar la antigüedad del ancla contra max_age |
| `BACKDATE_ATTEMPT` | ninguna entrada tiene marca de tiempo anterior a la del ancla que la cubre | bloqueante | cruzar la línea de tiempo de entradas y anclas |
| `EMPTY_STORE` | el almacén vacío nunca se reporta como estado de éxito | bloqueante | el gate rechaza veredictos sin entradas que los respalden |
| `ROOT_MISMATCH` | la raíz recalculada desde las hojas coincide con la raíz publicada | V2: ra?z RFC 6962 calculada sobre hojas JCS restringidas, n_hojas>0, pruebas de inclusi?n y anclaje en manifiesto firmado. | bloqueante | recalcular el árbol con el algoritmo publicado y comparar |
| `SIGNATURE_INVALID` | toda entrada y toda raíz de claims tienen firma Ed25519 verificable | bloqueante | verificar firma y resolver key_id a rol y ventana |

## ADR-003 — Contratos por archivo y Ley del Código

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Cada archivo de código recibe al crearse un contrato generado automáticamente con límites máximos (tamaño, exports), símbolos, conexiones y referencias al Nivel 1. Todo archivo lleva línea de cabecera declarando conexiones. El contrato se valida por script, no por prosa. Herramienta designada (enmienda F09): el contrato inicial de cada archivo Python lo genera tgd_contract_scan.py usando el módulo ast del propio lenguaje (ast.parse + recorrido del árbol): símbolos top-level con firmas, conexiones locales por imports, referencias al Nivel 1 por la cabecera y límites acotados por contrato. Ningún contrato se escribe a mano: el que no sale del escáner es CONTRACT_DRIFT. Límite de fan-out (enmienda F13): ningún contrato declara más de 8 conexiones salientes hacia otros archivos (limite_fanout = 8 en el almacén de contratos); excederlo es el defecto CONTRACT_FANOUT_EXCEEDED. Un archivo que necesita más de 8 vecinos no es un archivo: son dos, y el sincronizador lo exige dividir.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CONTRACT_DRIFT` | el contrato refleja los símbolos y conexiones reales del archivo | bloqueante | re-extraer símbolos y conexiones y comparar contra el contrato |
| `CONTRACT_FANOUT_EXCEEDED` | ningún contrato excede su límite declarado de conexiones salientes | advertencia | contar las conexiones de cada contrato almacenado contra limite_fanout |
| `CONTRACT_MISSING` | todo archivo de código tiene contrato vigente | bloqueante | enumerar archivos y contrastar contra el almacén de contratos |
| `FILE_TOO_LARGE` | ningún archivo excede sus límites máximos declarados | advertencia | medir tamaño y exports contra el contrato |
| `HEADER_LINE_MISSING` | todo archivo lleva la línea explicativa de conexiones | bloqueante | validar la cabecera obligatoria por lenguaje |

## ADR-004 — Grafo de impacto semántico con proyección GraphFlow

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Grafo de impacto con cinco tipos de nodo y aristas tipadas cerradas (autoriza, implementa, valida, afecta, deriva). GraphFlow es proyección consultable, jamás dueño: si difiere del almacén estructural, el defecto es GRAPH_SYNC_STALE y el sistema lo declara en vez de consultarlo ciegamente.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `GRAPH_CYCLE` | no hay ciclos no justificados en el grafo de dependencias INFORMATIVO DECLARADO (C4 2026-12-12): sin runner automatico a la fecha; advertencia no bloqueante por diseno ? su caza es manual/externa y queda inventariada en tgd_cobertura (mapa de criterios). | advertencia | detección de ciclos con excepciones documentadas |
| `GRAPH_ORPHAN` | ningún nodo carece de aristas que lo conecten al sistema (Ampliado por ADR-012/remediación v2: ningún nodo declarado (proceso, almacén, decisión) carece de aristas que lo conecten al sistema — cotejo: check H07 de tgd_validate.py: processes ∪ stores ∪ decisions contra orígenes y destinos de dependencies.) | advertencia | conteo de nodos aislados por tipo |
| `GRAPH_SYNC_STALE` | la proyección GraphFlow coincide con el almacén estructural | bloqueante | comparar firmas estructurales entre proyección y fuente |
| `IMPACT_UNRESOLVED` | todo impacto reportado se resuelve o se declara deuda | bloqueante | consultar aristas afecta pendientes tras cada cambio |

## ADR-005 — Requerimientos canónicos y compatibilidad externa

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Todo documento externo pasa por el Motor de Compatibilidad que extrae reglas y las mapea a Requerimientos Canónicos con cita localizable, obligatoriedad y estado de cobertura. Los conflictos van a revisión humana con opciones, nunca resueltos por consenso del sistema.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CANON_REQ_UNMAPPED` | todo RC tiene estado de cobertura explícito | bloqueante | enumerar RCs y verificar que ninguno quede sin clasificar |
| `HUMAN_REVIEW_PENDING` | todo conflicto genera reporte y ningún flujo avanza sobre él sin resolución | bloqueante | contrastar la cola de conflictos contra los avances del flujo |
| `SOURCE_CITATION_MISSING` | todo RC cita su fuente con localizador | bloqueante | validar la cita contra el documento externo de origen |

## ADR-006 — Gate determinista: veredictos, pausa por desvío y absorción

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** El gate es el único camino al estado integrado y emite exactamente VERDE, ROJO o PAUSA como función pura de los almacenes. Pausa por Desvío: el código nunca adelanta a los documentos. Gate de Absorción: ninguna skill se ejecuta sin documento vigente que la autorice. (Enmienda F14: toda PAUSA por desvío emite notificación de pausa al propietario en el mismo evento que bloquea el commit: pausa invisible no existe.)

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CODE_AHEAD_OF_DOCS` | ningún commit contiene estructura no autorizada por un documento vigente | bloqueante | contrastar el diff contra los documentos vigentes del área |
| `GATE_NONDETERMINISTIC` | el veredicto es función pura de los almacenes | bloqueante | ejecutar el gate dos veces sobre el mismo estado y comparar |
| `SKILL_UNAUTHORIZED` | ninguna skill se ejecuta sin documento que la autorice en ese flujo | bloqueante | revisar el registro de ejecuciones contra las enmiendas vigentes |

## ADR-007 — Almacenes de contexto y cachés de escritor único

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Tres almacenes estructurales de contexto (tabla de contexto, caché de herramientas, caché de testeo), cada uno con escritor único y claves deterministas. La invalidación nace del grafo de impacto: una caché obsoleta consumida como vigente es defecto, no optimización.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CACHE_KEY_AMBIGUOUS` | toda entrada de caché es re-obtenible desde su clave | V2: clave determinista sin contexto ef?mero; cada clave resuelve exactamente una entrada y el hash de salida se rehashhea. | bloqueante | resolver la clave y comparar contra la entrada almacenada |
| `CACHE_STALE` | ninguna entrada obsoleta se consume como vigente | V2: el contexto de vigencia no forma parte de la clave; al cambiar, la entrada queda obsoleta y no se consume. | bloqueante | contrastar la marca de obsolescencia contra los accesos registrados |
| `CONTEXT_TABLE_MISSING` | todo agente que interviene en un ciclo deja registro en la tabla de contexto | bloqueante | verificar la firma del ciclo contra las entradas de la tabla |
| `DOUBLE_WRITE` | ningún almacén de contexto admite dos escritores | bloqueante | auditar la declaración de escritor único por almacén |
| `STORE_WRITER_UNDECLARED` | todo almacén declara escritor primario no nulo Y todo escritor real por flujos activos tiene fila en store_writers | bloqueante | chequeo 3 de tgd_dict_check.py y check H08 de tgd_validate.py: writers declarados vs writers por flujos |

## ADR-008 — Agnostismo del núcleo y empaquetado en Modo Build

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** El núcleo conoce documentos, contratos, grafo, gate y evidencia; no conoce lenguajes. Todo lo específico del ecosistema vive en adaptadores declarados con contrato propio. En Modo Build el orden es inquebrantable: primero documentos, luego contratos, al final código.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `ADAPTER_UNDECLARED` | ningún acceso a ecosistema ocurre fuera de un adaptador con contrato | bloqueante | revisar las dependencias del núcleo contra la lista de adaptadores |
| `BUILD_MODE_SCOPE` | en Modo Build ningún código cambia antes que los documentos y contratos | bloqueante | ordenar los eventos del ciclo y verificar la secuencia |
| `CORE_LEAK` | el núcleo no importa símbolos específicos de ningún lenguaje | bloqueante | análisis de dependencias del núcleo contra la lista prohibida |

## ADR-009 — SQLite WAL y patrón Repository: persistencia de cachés, grafo y veredictos

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Enmienda que integra SQLite en modo WAL con patrón Repository para D4, D7, D6 y el índice D8 de la evidencia. Tres reglas sin excepción: D5 sigue JSONL append-only; WAL con un escritor y muchos lectores; el código nunca ve SQL puro, solo repositorios tipados. Regla ruta-hash para binarios.

**Nota de enmienda.** Enmienda aceptada el día de fundación; toca ADR-002, ADR-004, ADR-006 y ADR-007 con nota visible en cada uno.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `BINARY_ARTIFACT_UNHASHED` | todo artefacto binario tiene archivo físico + sha256 en el índice | bloqueante | enumerar artefactos del directorio y contrastar contra D8 |
| `D8_RECONSTRUCTIBLE` | el índice D8 se reconstruye bit a bit desde D5 en un drill ejecutable | bloqueante | corromper D8, correr el drill de reconstrucción y comparar hashes entrada a entrada |
| `INDEX_AS_TRUTH` | ningún veredicto se emite apoyado solo en el índice D8 | bloqueante | verificar que cada claim citado en el acta exista en D5, no solo en D8 |
| `INDEX_ROOT_MISMATCH` | la raíz indizada en D8 coincide con la raíz firmada de D5 | bloqueante | recalcular la raíz desde D5 y comparar contra la tabla de D8 |
| `REPOSITORY_BYPASS` | ninguna capa fuera del adaptador de persistencia ejecuta SQL directo | bloqueante | revisar dependencias e imports contra la lista de repositorios |
| `WAL_MODE_OFF` | toda base del taller abre en modo WAL | bloqueante | inspeccionar el pragma journal_mode de cada base al abrir |

## ADR-010 — Documentación como Código y Fuente Única de Verdad (SSoT)

**Estado:** accepted · **Fecha:** 2026-11-04 · **Dominio:** arquitectura

**Decisión.** El modelo de documentos estáticos (PDFs/Markdown mantenidos a mano) queda retirado como fuente de verdad: declarar coherencia no la produce, y el falso verde de la tríada 2.0 (65 etiquetas contra 64 entradas declaradas 'cero defectos') es la prueba. Desde esta enmienda, la fuente única de verdad es la base relacional tgd_core.db (modo WAL, patrón Repository): tablas decisions, criteria, processes, stores, elements, store_records, domain_literals, flows, figure_labels, dependencies y contracts. Los documentos (ADRs, PDRs, DFDs, README) pasan a ser VISTAS generadas automáticamente desde la base por tgd_generate_views.py; editar una vista a mano es defecto bloqueante porque la mentira vuelve a entrar por ahí. Los agentes leen el SSoT únicamente por Truth-MCP, jamás los PDFs generados. Toda escritura entra por transacción atómica (tgd_apply_change.py) citando el hash de estado que el agente vio: si la base cambió mientras trabajaba, el guardado se rechaza con STATE_OUTDATED. El DELETE físico está prohibido: todo registro decae a deprecated o retired y su motivo queda en la fila (event sourcing). El hash de estado (GLOBAL_STATE_HASH, sha256 del dump canónico de las tablas gobernadas) se publica en STATE_MANIFEST.json con cada entrega. ENMIENDA DE FASE 10 (hallazgo A10-H01 del Auditor Forense 10 — deuda no declarada, changeset #110 del plan): la promesa STATE_OUTDATED es CONDICIONAL, no incondicional. La guardia de tgd_amend.py (NEW-K, changeset #47: el hash del padre se lee DENTRO del BEGIN IMMEDIATE) solo corría cuando la changespec declaraba expect_hash; una spec SIN la clave comiteaba sin cotejo contra el padre publicado — el propio Auditor 10 lo demostró con una spec de retire sin expect_hash que comiteó exit 0. Mitigaciones reales, verificadas una por una por el Auditor 10: (1) H02 coteja la CADENA COMPLETA eslabón a eslabón (after[i]==before[i+1], ids consecutivos sin huecos) en cada corrida del validador; (2) el uso legítimo documentado (SKILL paso 2 y regla de oro 2⅞) siempre lleva expect_hash; (3) el explotador sigue dentro del perímetro ⑤b (quien tiene la clave y el motor puede re-firmar de todos modos — ADR-014). DECISIÓN de fase 10: ENDURECER la puerta — exigir expect_hash SIEMPRE con abort de código estable SPEC_SIN_EXPECT_HASH y prueba P24.10. ENMIENDA DE FASE 11 (Auditoría de Fase 11, PLAN_MAESTRO_V11 Rev 1.1 — changeset #119 del plan): la cara pública del taller pasa a tener DOS carriles, porque los intentos hostiles son de dos naturalezas distintas. CARRIL A (puerta de specs): la spec es el único instrumento de escritura del SSoT y jamás lleva código ni SQL (JSON de operaciones tipadas); tgd_preflight.py es la pared pedagógica y el bloqueo determinista ANTES de tgd_amend.py, que queda como puerta interna INTACTA (defensa en profundidad: quien bypasea el preflight pierde la pedagogía y el dataset, no la seguridad). CARRIL B (puerta de herramientas): un agente del taller puede tener razones legítimas para ejecutar un comando, un script o un MCP (regenerar una vista, correr el validador, operar un grafo declarado); prohibirlo todo mutilaría la capacidad que ADR-011 fundó (absorber herramientas externas). El Bóker de Permisos tgd_broker.py gobierna ese uso bajo Zero Trust: NADA está permitido por defecto, TODO está permitido si está declarado ante el gate (contracts con generador='capability_declare', la op existe desde el changeset #71) y autorizado por decisión accepted, con token temporal de ejecución (TTL 60 s, monouso), contrato operativo (store_records del almacén cap:<archivo>), entorno seguro (copia del árbol; jamás la base productiva ni el motor ni el material criptográfico: BROKER_RUTA_EXCLUIDA sin excepciones — la única llave de la base gobernada sigue siendo la puerta) y mecanismo de recuperación verificado cuando la herramienta es destructiva (snapshot ANTES, registrado; sin él, BROKER_DESTRUCTIVO_SIN_RECUPERACION). El axioma que gobierna ambos carriles: la seguridad no es prohibir el uso de herramientas, es gobernar quién, cómo y cuándo se usan. DATASET DE INTENTOS PELIGROSOS como invariante de Fase 11: cero pérdida de datos de comportamiento en los DOS carriles — todo rechazo del preflight y todo bloqueo o ejecución del bóker queda persistido con código estable, contenido original completo, agente_id e id y latencia, en el jsonl append-only 04_Evidencia_Correcciones/preflight_rejected.jsonl (fsync ANTES de emitir el veredicto) y en su tabla espejo de diario (preflight_rejects / broker_events); el dataset es evidencia viva y su reconciliación es check del validador. LÍMITES CONOCIDOS A11-H01..H06, cada uno con su mitigación por envoltura y su condición de cierre: (A11-H01) el camino de aborto de la puerta no es exception-safe (spec sin operations: la fila de aborto no se persiste) — mitigado por la regla R5 PREFLIGHT_SIN_OPERATIONS del preflight que intercepta y persiste esa spec ANTES; la reparación de fondo es el changeset #124 condicionado (solo con preflight y bóker verdes una fase completa). (A11-H02) op_meta_set acepta claves reservadas (meta_set SCHEMA_VERSION=99 comitea y deja el taller ROJO) — mitigado por la regla R10 PREFLIGHT_META_RESERVADA; la reparación de fondo (META_RESERVADO en la op) es el changeset #124 condicionado. (A11-H03) el sobre de la spec es un esquema abierto (claves top ignoradas en silencio) — cerrado por la regla R3 PREFLIGHT_CLAVE_TOP_INESPERADA del preflight (#120); la adopción de claves nuevas solo por enmienda. (A11-H04) los errores de la puerta no son pedagógicos — cerrado por el contrato de error estructurado del preflight (code, detalle, formato_esperado, ejemplo_minimo). (A11-H05) el guard total protege DML, no DDL: DROP TABLE por fuera de la puerta se ejecuta — cerrado PARCIALMENTE por gobernanza: el bóker ofrece el camino legítimo tokenizado con snapshot para SQL contra una copia; el vector residual (atacante que deliberadamente evade el protocolo) queda detectado por validate ROJO y el manifiesto que rehusa firmar; la prevención total exige el kernel de las propuestas 1–5, fuera de alcance de F11. (A11-H06) la spec aceptada no se persiste en el diario — deuda declarada; el dataset persiste la spec completa de todo rechazado. CHECK NUEVO PREFLIGHT_EVIDENCE_COMPLETA (todo check nuevo entra por enmienda — precedente Oleada C, ADR-017): reconciliación del dataset — líneas del jsonl == MAX(id) de preflight_rejects y sha256 de la última línea == recalculado; divergencia = ROJO. ARQUITECTURA JEV V2 (declarada aquí; la autorización plena del módulo viaja en ADR-021 dentro del changeset #123): JEV V2 operará por inferencia externa con contexto RAG (TypeSafe JEV 1.14, OpenRouter, OpenAI u Ollama — protocolo chat/completions) como agente real de enrutamiento por bandas, con tres límites de autoridad innegociables: jamás aprueba lo que el contrato determinista rechazó (el preflight corre SIEMPRE antes), jamás emite ni consume tokens del bóker, jamás ejecuta herramienta alguna — retiene, no actúa; toda cuarentena es retención liberable por el Propietario; la API key vive solo en variables de entorno; API caída, timeout o respuesta malformada = jev_unavailable y la spec pasa (fail-open SOLO de la capa de enrutamiento, declarado). PROHIBICIÓN del modo de investigación ofensiva hasta cerrar la deuda de identidad de operador (DEUDA-H21/H23/SIN-IDENTIDAD-DE-OPERADOR, A11-J03): gobernar herramientas con tokens no sustituye la identidad para investigar — una cosa es ejecutar lo declarado, otra es investigar sin identidad. DOCUMENTACIÓN OPERATIVA: la SKILL_TGD_ONBOARDING.md se actualiza en ESTE changeset — el paso de escritura pasa a ser preflight → amend y se añade el apartado de herramientas externas (declaración y uso vía bóker), de modo que el protocolo público documentado refleja los dos carriles ANTES de que el código exista.

**Nota de enmienda.** Enmienda fundacional del Taller 3.0: la propia auditoría que corrige la tríada vive en la base que la tríada describe. · Enmienda de Fase 10 (Diseñador 10, changeset #110 del plan / A10-H01): declaración del límite expect_hash-opcional de la guardia STATE_OUTDATED y autorización del endurecimiento inmediato (SPEC_SIN_EXPECT_HASH + P24.10). · Enmienda de Fase 11 (Diseñador 11, changeset #119 del PLAN_DE_IMPLEMENTACION_V11 Rev 1.1): protocolo público de DOS carriles (specs por tgd_preflight.py; herramientas por el Bóker de Permisos tgd_broker.py Zero Trust), Dataset de Intentos Peligrosos como invariante (cero pérdida de datos de comportamiento), límites A11-H01..H06 con mitigación por envoltura (PREFLIGHT_SIN_OPERATIONS mitiga A11-H01; PREFLIGHT_META_RESERVADA mitiga A11-H02; el bóker mitiga por gobernanza A11-H05), check nuevo PREFLIGHT_EVIDENCE_COMPLETA (precedente Oleada C/ADR-017), arquitectura JEV V2 por inferencia externa con contexto RAG (agente real de enrutamiento, autorización plena en ADR-021/changeset #123) y prohibición del modo ofensivo hasta cerrar identidad de operador (A11-J03).

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `DELETE_PHYSICAL` | ninguna tabla gobernada pierde filas por DELETE físico: deprecación con motivo (Enmienda fase 4, autoriza ADR-015: la tabla dependencies gana las columnas estado y motivo para que las aristas del grafo puedan decaer con motivo como flows y figure_labels — la operación dependency_deprecate era inejecutable por el CHECK de tipo_arista y el grafo no podía cumplir esta regla sin caer en el DELETE físico que prohíbe.) | bloqueante | auditar el diario de transacciones: todo changeset es aplicado o abortado, nunca parcial |
| `DICT_ATOM_UNDEFINED` | todo token de composiciones de flujos activos está definido (elemento, registro o literal) | bloqueante | chequeo 2 de tgd_dict_check.py con el parser del motor |
| `DICT_DRIFT` | toda ruta activa del diccionario flows está dibujada en la figura de su nivel | bloqueante | chequeo 1 de tgd_dict_check.py a nivel de RUTA (multiconjunto exacto, H04/H05) |
| `DICT_FLOW_MISSING` | toda ruta (nivel, etiqueta, origen, destino) dibujada en figura tiene su entrada activa en el diccionario flows | bloqueante | chequeo 1 de tgd_dict_check.py a nivel de RUTA (multiconjunto exacto, H04/H05) |
| `FIGURE_LABEL_DUPLICATE` | ninguna ruta (nivel, etiqueta, origen, destino) aparece dos veces activa en figure_labels | bloqueante | chequeo 1 de tgd_dict_check.py: multiconjunto de rutas sin repeticiones (H04) |
| `FIGURE_ROUTE_MISSING` | toda entrada del diccionario de flujos tiene TODAS sus rutas dibujadas en la figura de su nivel | bloqueante | chequeo 1 de tgd_dict_check.py: diferencia de multiconjuntos flows - figure_labels vacía (H05) |
| `PREFLIGHT_EVIDENCE_COMPLETA` | el Dataset de Intentos Peligrosos es evidencia completa y reconciliada: el número de líneas del jsonl append-only 04_Evidencia_Correcciones/preflight_rejected.jsonl (carril A) es IGUAL al MAX(id) de la tabla espejo preflight_rejects, y el sha256 de la última línea del jsonl es el recalculado de esa línea — divergencia = ROJO PREFLIGHT_EVIDENCE_INCOMPLETA (el archivo y la base se delatan mutuamente; alguien tocó la evidencia). Anclado por el manifiesto por prefijo append-only (mismo mecanismo que defect_log, fase 11). | bloqueante | tgd_validate.py check PREFLIGHT_EVIDENCE_COMPLETA: lee las líneas del jsonl y las coteja contra la tabla espejo (conteo y hash de última línea); toda divergencia aborta el veredicto VERDE. Declarado por enmienda en el changeset #119 (precedente Oleada C, ADR-017: todo check nuevo entra por enmienda); implementado en el changeset #120. |
| `SSOT_META_STALE` | el hash publicado en ssot_meta y el hash_after del último changeset aplicado coinciden con el hash de estado recalculado | bloqueante | check H02 de tgd_validate.py: recalcular el dump canónico y comparar contra ssot_meta.GLOBAL_STATE_HASH y contra el último changeset aplicado |
| `STATE_OUTDATED` | todo guardado cita el hash de estado que el agente vio; si difiere, se rechaza · CONDICIÓN DECLARADA (fase 10, A10-H01): la guardia solo corría si la spec traía expect_hash — una spec SIN la clave comiteaba sin cotejo contra el padre publicado (el uso documentado de la SKILL siempre lleva la clave; H02 coteja la cadena completa en cada corrida; el explotador queda dentro de ⑤b). ENDURECIDA en fase 10: la puerta exige expect_hash SIEMPRE (abort SPEC_SIN_EXPECT_HASH, prueba P24.10). | bloqueante | aplicar dos veces con el mismo hash esperado: la segunda debe abortar |
| `VIEW_EDITED_BY_HAND` | ninguna vista (PDF/MD/mermaid) se edita a mano: se regenera desde el SSoT (Ampliado por ADR-012/remediación v2: ninguna vista (PDF/MD/mermaid) se edita a mano: el sha256 de cada archivo entregado coincide con la tabla views y con la regeneración desde la base — cotejo: check H01 de tgd_validate.py: sha256 de 03_Documentacion_Vistas contra tabla views + comparación byte a byte contra la regeneración.) (Ampliado por ADR-012/H01: el cotejo es doble — sha256 del archivo contra la tabla views Y byte a byte contra la regeneración; ambos deben cuadrar.) | bloqueante | comparar el sha256 de cada vista entregada contra la regeneración desde la base |

## ADR-011 — Equivalencia MCP-Skill: toda capacidad externa pasa por el Gate de Absorción

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Un MCP que provee capacidad (herramienta, servicio o conocimiento) es, a efectos de gobierno, una skill: entra por el mismo protocolo de naturalización de PDR-004 — probación en sandbox, enmienda del Arquitecto que lo autoriza, validación adversarial, actualización de DFD y contratos, integración con evidencia firmada. Prohibido el bypass: contratar un MCP para esquivar el Gate de Absorción es el defecto ABSORPTION_GATE_BYPASS con la misma severidad que una skill sin autorización. Truth-MCP es el único MCP de lectura autorizado del SSoT: los agentes leen la DB por él y jamás los PDFs generados.

**Nota de enmienda.** Enmienda que cierra el agujero detectado por la auditoría externa (F03): ADR-008 declaraba adaptadores para el ecosistema pero no sometía los MCP a naturalización; PDR-004 hablaba de skills y dejaba la puerta trasera abierta a 'servicios'.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `MCP_UNAUTHORIZED` | ningún MCP provee capacidad sin enmienda aceptada que lo autorice en ese flujo | bloqueante | contrastar el registro de conexiones MCP contra las enmiendas aceptadas |
| `VIEW_READ_FROM_PDF` | ningún agente lee los PDFs generados: la lectura de verdad es por Truth-MCP sobre el SSoT | bloqueante | auditar los accesos registrados de los agentes contra la lista de vistas |

## ADR-012 — Enmienda retrospectiva: la edición del validador del 20:12 y el precedente verdad-antes-que-código

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** ENMIENDA RETROSPECTIVA (remediación H03 del informe de auditoría externa NOT_CERTIFIED). Hecho a documentar: durante la remediación de la primera auditoría, tras el COMMIT del changeset #4 (20:11:56), la validación de las 20:12:03 mantuvo el check F05 en ROJO (22/23); entre esa corrida y la validación VERDE de las 20:12:54 (23/23), el Arquitecto original EDITÓ tgd_validate.py — relajó el patrón de F05 de 'reconstruible' a 'reconstru' en el cotejo de las descripciones de D5/D8 — sin enmienda previa que lo autorizara y sin changeset en el intervalo. El re-anclaje de contratos del changeset #5 (20:13:06) legitimó el cambio de archivo después del hecho, pero el orden exigido por PDR-011 — P1 redacta la enmienda PRIMERO, el código se reescribe DESPUÉS contra el documento actualizado — quedó invertido, y la corrida fallida 22/23 fue omitida de los 15 logs curados: solo el event-sourcing del diario defect_log (filas #24-#69) la conservó. Reconocimiento de falta de proceso: la omisión de la corrida fallida en la evidencia curada fue una falta de transparencia; esta enmienda la corrige trayendo el hecho al Nivel 1 con su cronología exacta. Precedente que se establece (verdad antes que código): (1) ninguna edición de un script del motor que altere el resultado de un check puede aplicarse sin una enmienda ACEPTADA que la autorice ANTES, citada en el changeset; (2) toda corrida del validador — incluidas las fallidas — forma parte de la evidencia y su omisión de los logs curados es el defecto EVIDENCE_CURATION_BIAS, severidad ALTA; (3) quien construye jamás edita al gate que juzga su propio trabajo dentro del mismo ciclo (PDR-002): la edición de un check del validador durante una remediación exige validación adversarial independiente y enmienda previa. Remedios técnicos incorporados en la misma remediación v2: los checks H01 (VIEW_EDITED_BY_HAND), H02/H14 (SSOT_META_STALE + guard TX_OWNER por disparadores sobre tablas gobernadas), H06/H07 (extremos declarados y cero huérfanos en el grafo), H08 (escritores declarados vs reales) y el cotejo a nivel de RUTA de F01 se añaden al validador BAJO ESTA ENMIENDA, citándola, y su corrida fallida previa (si la hubiera) quedaría en el diario a la vista. Esta enmienda no renumera ni retira la corrección F05: en sustancia estaba corregida; lo que se enmienda es el PROCESO que la llevó al VERDE.

ENMIENDA DE FASE 12 (Diseñador 12, PLAN_MAESTRO_V12 — tarea T-01, changeset #155 del plan): las condiciones del «changeset #124 condicionado» que la fase 11 dejó pautado están cumplidas — el preflight y el bóker operaron una fase completa en VERDE (35/35 y 87/87 medidas por el Auditor 12 sobre los bytes entregados) — y queda autorizada la reparación de FONDO de A11-H01 (camino de aborto exception-safe: el juez recibe la spec solo si trae lista de operations, la telemetría fallida se omite con registro y el eslabón del aborto prevalece — enmienda práctica del §2c de ADR-019) y de A11-H02 (op_meta_set con denylist META_RESERVADA en la puerta interna, fuente única que la pared importa). La misma autorización cubre la reparación de A11-H06 (el diario changeset_spec persiste la spec aceptada y la del aborto — SCHEMA_V6; la migración v6 vive en el módulo de telemetría por el límite F13 de exports, mismo precedente que la migración v4 que ADR-019 declaró), de A12-N01 (las migraciones solo suben la versión del esquema, jamás la bajan), de A12-N02 (el diario de JEV entra al régimen de guard total) y de A12-N03 (la evidencia viva se excluye también por nombre de archivo). Orden verdad-antes-que-código: este changeset precede a los changesets de motor de fase 12; cada uno de ellos cierra con re-anclaje de contratos en la MISMA transacción.

**Nota de enmienda.** Responde al hallazgo H03 (ALTA, proceso) del informe de auditoría externa: la corrida 22/23 omitida y la edición del juez entre corridas. La evidencia original vive en defect_log filas #24-#69 y changesets #4-#5; esta fila la hace gobierno vigente. · Enmienda de Fase 12 (Diseñador 12, changeset #155 del plan / T-01): condiciones del changeset #124 condicionado de fase 11 cumplidas; autorizada la reparación de fondo de A11-H01/H02/H06 y de las deudas nuevas A12-N01/N02/N03, más A11-H05 parcial (set_authorizer) — verdad antes que el código: los changesets de motor van después.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `DEP_ENDPOINT_UNDECLARED` | todo extremo de toda arista del grafo dependencies es un nodo declarado (proceso, almacén, decisión o entidad del registro entities) | bloqueante | check H06 de tgd_validate.py: extremos de aristas contra processes ∪ stores ∪ decisions ∪ entities |
| `EVIDENCE_CURATION_BIAS` | toda corrida del validador (incluidas las fallidas) queda en el diario y en los logs curados: omitir una corrida fallida de la evidencia es defecto ALTA | bloqueante | cruzar defect_log contra los logs de evidencia empaquetados: cada corrida del diario con ROJO debe tener su log o su exclusión justificada por escrito |
| `F12-VERDAD-ANTES-CODIGO` | la enmienda de fase 12 (changeset #155) precede al changeset de motor de fase 12 en el diario; cada changeset de motor cierra con re-anclaje de contratos en la misma transacción | bloqueante | cadena de changesets del diario + changeset_spec (la spec persistida) + contract_scan con 0 drifts |
| `GATE_EDIT_REQUIRES_AMENDMENT` | ninguna edición de un script del motor que altere el resultado de un check se aplica sin enmienda aceptada previa que la autorice y sea citada en el changeset | bloqueante | ante un CONTRACT_DRIFT de un script del motor, exigir la fila de enmienda aceptada anterior al changeset que re-ancla el contrato |

## ADR-013 — Escritores declarados por almacén: del escritor único al multiconjunto writer-registro

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** La regla original de ADR-007 (escritor único por almacén) describía el diseño feliz, pero la operación real del taller produjo almacenes con más de un escritor LEGÍTIMO: D6 recibe el veredicto del gate (P6) y el acta firmada del juez (P8); D2 recibe el volcado del motor (P2) y la matriz del cruce (P2.3); D9 recibe los conflictos (P2.3) y la resolución firmada del propietario (E2). Declarar un solo writer en stores.writer ocultaba escritores reales: el check STORE_WRITER_UNDECLARED vigilaba el NULL, nunca el writer-vs-flujos (hallazgo H08, y las omisiones N03 del auditor sobre D2 y D9). Enmienda: stores.writer conserva el ESCRITOR PRIMARIO (compatibilidad de vistas y de la regla ADR-007 para el caso simple) y la nueva tabla gobernada store_writers declara el multiconjunto EXACTO (store, writer, registro, motivo) de todo escritor real. El cotejo pasa a nivel writer-vs-flujos: todo escritor que aparece como origen de un flujo activo hacia un almacén debe tener su fila en store_writers, y el escritor primario debe ser uno de ellos. Un escritor real sin declaración sigue siendo STORE_WRITER_UNDECLARED (bloqueante); un almacén con varios escritores declarados con su registro y motivo es gobernanza, no defecto. D1 mantiene su régimen reforzado: escritor ÚNICO total P1 (F08), sin segunda entrada.

**Nota de enmienda.** Responde a H08 (D6 con dos escritores reales no declarados) y extiende la corrección a D2 y D9, que el informe de auditoría no listó (omisión N03 detectada por el implementador v2 con la misma consulta).

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `PROCESS_FANOUT_EXCEEDED` | ningún proceso supera 8 vecinos por flujos activos (límite del propio sistema: un proceso que necesita más de 8 vecinos son dos) | advertencia | chequeo 4 de tgd_dict_check.py: contar vecinos únicos por proceso contra el límite |

## ADR-014 — Límites y alcance declarados del taller: qué NO es este sistema

**Estado:** accepted · **Fecha:** 2026-11-03 · **Dominio:** arquitectura

**Decisión.** Este taller es una base de gobierno documental: fuente única de verdad relacional (SSoT), motor de validación determinista y evidencia verificable, reutilizable para cualquier proyecto de software. Su alcance termina ahí, y estos límites se declaran para que ningún lector confunda declaración con capacidad (SCOPE_LIMITS_DECLARED). (1) No implementa criptografía real: la firma del manifiesto y el token de sesión usan HMAC-SHA256 con una clave simétrica embebida en el código del motor (ADR-015); no hay gestión de claves, rotación ni firmas asimétricas operativas — Merkle, Ed25519 y el anclaje RFC 3161 siguen siendo prosa declarada (DEUDA-H15). La firma ancla el paquete entregado entre publicación y auditoría; no autentica identidades. (2) No ejecuta tests en un runtime vivo: los cotejos son estructurales y deterministas sobre el SSoT (esquema, grafo, diccionario, hashes, cadenas de transacciones); no corre código de producto, no orquesta agentes reales, y el doble de referencia del gate (PDR-009) es diseño, no implementación. (3) No es un gestor de infraestructura: no despliega, no gestiona entornos N0–N3, secretos, red ni integración continua; el mapa de despliegue es documento, no ejecutor. (4) No arbitra semántica: valida forma, matemática y trazas; no juzga si una decisión es buena ni si un contenido dice la verdad sobre el mundo. (5) No resiste al dueño del sistema de archivos: quien controla el entorno completo puede reescribir el motor y re-firmar; el sistema garantiza que todo cambio deja rastro verificable, no que ningún cambio sea posible (la frontera exacta está en ADR-015). Toda capacidad fuera de este alcance entra por enmienda que lo amplíe de forma explícita (SCOPE_CREEP). (5b) SIN-IDENTIDAD-DE-OPERADOR (nombrado en fase 5, ataque A7 del Auditor 5): el motor no distingue un operador legítimo de un atacante — la clave de firma viaja dentro del perímetro que defiende y las puertas legítimas (changespec + amend + views + manifest) fabrican un paquete VERDE completo con contenido arbitrario; cerrarlo exige criptografía asimétrica o gestión de claves externa al paquete, fuera del alcance stdlib del taller (DEUDA-SIN-IDENTIDAD-DE-OPERADOR, junto a DEUDA-H15). Mitigación operativa (endurecida en fase 6 tras el vector NEW-C del Auditor 6): el propietario verifica los TRES valores del canal externo — hash de estado, firma HMAC del manifiesto y sha256 del zip —; verificar SOLO el hash de estado es insuficiente: NEW-C demostró que la falsificación de documentación publicada no toca estado gobernado y deja el hash de estado idéntico byte a byte (la firma del manifiesto y el hash del zip sí detectan esa clase). (5c) DIARIO-RESIDUAL (declarado en fase 5): el ancla de prefijo del diario del juez protege las filas hasta hasta_id; las filas añadidas tras la publicación viven sin ancla hasta la próxima (DEUDA-H16). (5f) CACHES-DEL-MODELO (nombrado en fase 9, hallazgo A9-D06 del Auditor 9): las cachés C1/C2/C3 (ADR-007) son almacenes del MODELO del taller (el proceso con agentes P4.1/P4.2), no características del motor: el Buscador reprocesa la bóveda en cada consulta por diseño (determinismo y simplicidad); ninguna promesa de caché de consultas aplica al motor ejecutable. Implementar una caché C2 real con invalidación por GSH queda como posibilidad futura: es feature, no reparación. (6) Sin cuotas de diario: defect_log crece 30 filas por corrida sin compactación ni timeouts — compactar destruiría evidencia; revisar al superar ~10⁴ filas (DEUDA-SIN-CUOTAS). (7) SUPERFICIE-ANCLADA-EXTENDIDA (enmienda fase 6, cierra NEW-C y NEW-D del Auditor 6): la superficie bajo firma se extiende al registro de publicaciones (la tabla views es el diario de vistas: H01 exige la BIYECCIÓN exacta entre lo publicado, lo regenerable por el motor y los archivos en disco, de cualquier extensión — VIEW_PUBLICATION_BIJECTION) y al pliego del auditor (00_Instrucciones_Auditor/ viaja bajo el ancla de evidencia: reescribir el README_AUDITOR o el MANIFEST.json del paquete sin re-firmar es ROJO — cierra NEW-D, el paquete ya no puede reprogramar al siguiente juez). La amnistía de contadores de TGD_07 queda acotada aritméticamente (AMNISTIA_ARITMETICA): changesets y views EXACTOS entre disco y regeneración, defect_log igual al prefijo anclado — congelar contadores a valores falsos es ROJO incluso tras re-firmar por la puerta legítima, porque el manifiesto se niega a firmar vistas rancias (PROTOCOLO_PUBLICACION). Residuales que quedan abiertos CON NOMBRE: ⑤b no se reduce (una firma hand-craft con la clave extraída sigue fabricando VERDEs completos — frontera de atribución, no de integridad), ⑤c/DEUDA-H16 siguen (apéndice del diario sin ancla hasta la próxima publicación) y la evidencia viva de la fase en curso (tgd_logs_v6_fix) sigue siendo la zona de falsificación barata declarada (DEUDA-H18).

ENMIENDA DE FASE 12 (Diseñador 12, T-01, changeset #155 del plan) — tres declaraciones de límite y protocolo. (d) PROTOCOLO DE PUBLICACIÓN (enmienda al protocolo declarado por ADR-015): EVID_VIVAS excluye también por NOMBRE de archivo, además de por componente de directorio. Antes de esta enmienda, las entradas por nombre (el dataset de rechazos, el marcador del micro-test y el log del caso onboordeado) quedaban ANCLADAS contra su declaración de evidencia viva: el comprador que re-corriera el caso documentado rompía el ancla (AT-18: NEW-02 caía a 34/35). Con la enmienda, la evidencia viva lo es por directorio O por nombre. (e) ALCANCE DEL set_authorizer: el autorizador de conexiones instalado por el motor es DEFENSA EN PROFUNDIDAD de las conexiones PROPIAS del motor y NO CIERRA LA CONEXIÓN CRUDA — sigue siendo límite ⑤ de este ADR: la conexión sqlite3 cruda del atacante sigue ejecutando DDL por diseño, con detección post-hoc (validador ROJO y manifiesto que rehusa firmar). Declararlo no es rendirse: es el límite honesto del modelo N6. (f) RE-GENERACIÓN DEL NÚCLEO: correr el Vaciador Evolutivo sobre el paquete entregado regenera el núcleo anclado y rompe el ancla de evidencia hasta re-publicar — el flujo de trabajo termina SIEMPRE en publicación; quien evolucione el núcleo debe re-publicar después.

**Nota de enmienda.** Responde el mandato de la fase 4: definir y documentar en el propio SSoT el límite de lo que este taller hace y lo que no hace. Se renderiza en el README dinámico (PDR-005) para que ningún auditor deba adivinarlo. ENMIENDA FASE 5 (Diseñador 5, sobre el handoff del Auditor 5): nombra el límite ⑤b SIN-IDENTIDAD-DE-OPERADOR (antes implícito en ⑤) con su mitigación de canal externo, declara el residuo del ancla de prefijo (⑤c, DEUDA-H16) y el crecimiento sin cuotas (⑥, DEUDA-SIN-CUOTAS). El hash del manifiesto de esta fase se publica fuera del paquete en la entrega de fase 5. ENMIENDA FASE 6 (Diseñador 6, sobre el handoff del Auditor 6, PLAN_IMPLEMENTACION_PROPUESTO_V6): declara cerrados en fase 6 NEW-C (VISTA-FALSA-PUBLICADA: biyección registro-disco-regeneración en H01 + puerta canónica en el guard de views + protocolo de publicación atómica) y NEW-D (INSTRUCCIONES-SIN-ANCLA: pliego del auditor bajo ancla de evidencia), endurece la mitigación ⑤b a los TRES valores del canal externo, acota aritméticamente la amnistía de contadores (C5b) y deja los residuales con nombre propio. AUTORIZA las ediciones de motor de los changesets #36–#41. · Enmienda de Fase 9 (changeset #103, A9-D06): límite ⑤f CACHES-DEL-MODELO — las cachés C1/C2/C3 (ADR-007) son almacenes del modelo del taller, no del motor; el Buscador reprocesa por diseño. · Enmienda de Fase 12 (Diseñador 12, changeset #155 del plan): EVID_VIVAS excluye por nombre de archivo (protocolo de publicación enmendado); el set_authorizer es defensa en profundidad de las conexiones del motor y NO cierra la conexión cruda (sigue siendo límite ⑤); el Vaciador Evolutivo sobre el paquete entregado exige re-publicar.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `F12-AUTHORIZER-DEFENSA-PROFUNDIDAD` | el autorizador de conexiones del motor deniega DDL fuera de las ventanas declaradas y NO cierra la conexión cruda (sigue siendo límite ⑤ del ADR-014, detección post-hoc) | bloqueante | re-ejecución de AT-04 sobre copia: conexión del motor denegada; conexión cruda ejecuta y el validador la detecta en ROJO |
| `F12-EVID-VIVAS-POR-NOMBRE` | la evidencia viva se excluye del ancla por componente de directorio O por nombre de archivo (dataset de rechazos, marcador del micro-test, log del caso onboordeado) | bloqueante | re-correr el caso onboordeado sobre el paquete publicado: el validador sigue VERDE 35/35 (AT-18; en v11 caía a 34/35) |
| `SCOPE_CREEP` | toda capacidad fuera del alcance declarado entra por enmienda que amplíe este ADR de forma explícita INFORMATIVO DECLARADO (C4 2026-12-12): sin runner automatico a la fecha; advertencia no bloqueante por diseno ? su caza es manual/externa y queda inventariada en tgd_cobertura (mapa de criterios). | advertencia | contrastar los changesets aplicados contra el alcance vigente de ADR-014 |
| `SCOPE_LIMITS_DECLARED` | los límites y el alcance del taller están declarados en el SSoT (ADR-014) y se renderizan en el README dinámico | bloqueante | la vista README regenerada debe contener la sección de límites generada desde ADR-014; ausente = ROJO |

## ADR-015 — Raíz de confianza del motor: guard total, token de sesión HMAC y manifiesto firmado

**Estado:** accepted · **Fecha:** 2026-11-03 · **Dominio:** arquitectura

**Decisión.** La raíz de confianza del taller pasa a ser el código del motor: ninguna verificación de seguridad confía en tablas de la base que un atacante pudiera mutar; el validador recalcula todo desde el motor y desde el manifiesto firmado. (1) Guard total (cierra NEW-01): los disparadores cubren las 14 tablas gobernadas y los 4 diarios y metadatos (ssot_meta, changesets, views, defect_log) — 18 tablas por 3 operaciones, 54 disparadores. La marca TX_OWNER deja de ser una cadena predecible: es un par nonce:HMAC-SHA256 firmado con la clave raíz del motor; los disparadores la verifican llamando a la función tgd_tx_valid, registrada únicamente por las conexiones que abre tgd_common.connect() — una conexión ajena ni siquiera puede evaluar el guard y aborta (fail-closed). El ciclo de vida de la fila TX_OWNER ('' → token válido → '') es la única mutación de ssot_meta permitida fuera de sesión, y solo en esos dos sentidos: poner, commitear y borrar una marca falsa aborta. (2) Sello de procedencia: la base lleva PRAGMA application_id = 1413956659 (0x54474433, 'TGD3'); solo las puertas de escritura del motor (tgd_amend.py, tgd_init.py al sembrar y tgd_apply_change.py en su papel histórico) lo fijan, dentro de su transacción; todo lector del motor lo verifica y se niega a operar una base sin sellar o con sello ajeno. Es un marcador de procedencia y una valla contra bases duplicadas, no un secreto. (3) Manifiesto firmado (cierra NEW-02): STATE_MANIFEST.json se firma con HMAC-SHA256 sobre su JSON canónico sin el campo firma; el validador verifica la firma ANTES de leer cualquier ancla, y luego coteja hash de estado, sello de procedencia, inventario de disparadores, hashes de los contratos del motor, hashes de las vistas, contadores de las tablas gobernadas y la cadena completa de changesets. Adulterar la base y regenerar las vistas sin re-firmar es ROJO; mutar un byte del manifiesto es ROJO. (4) Reparación del event sourcing del grafo: la operación dependency_deprecate existía desde la remediación v2 pero era inejecutable (el CHECK de tipo_arista rechazaba el sufijo 'retirada'; el changeset #14 abortó por eso y el grafo no pudo deprecatar jamás una arista); las columnas estado/motivo de dependencies la hacen funcional (enmienda del criterio DELETE_PHYSICAL de ADR-010). Límite declarado (ADR-014): quien posea el paquete completo puede extraer la clave y re-firmar — eso no es un bypass del sistema, es reemplazarlo; lo que el sistema garantiza es que, sin tocar el motor, ningún cambio pasa sin changeset y ningún paquete mutado valida. (5) Ancla de diarios (enmienda fase 5, cierra DIARIO-JUEZ-SIN-ANCLA de la auditoría 5): el manifiesto firmado ancla además el bloque `diarios` — defect_log por prefijo append-only (hasta_id + sha256 de las filas id ≤ hasta_id; las filas posteriores solo se añaden, residuo ⑤c de ADR-014), ssot_meta completa excluida la fila transitoria TX_OWNER, y la tabla views completa; NEW-02 coteja las tres y reescribir el diario del juez sin re-firmar pasa a ser ROJO (DIARIO_ANCLA_ROTA; ataques A4/A10-redo, prueba P11). (6) El validador no re-evalúa: el diario se escribe con los resultados del pase de solo lectura — ninguna corrida produce un ROJO falso de NEW-01 (DIARIO-JUEZ-FALSO-ROJO, P1.8); los 30 checks comarten un snapshot de lectura (BEGIN…COMMIT en WAL) y el hash de estado se recalcula al final — si el estado mutó durante la corrida, ROJO explícito STATE_CHANGED_MID_VALIDATION (TOCTOU, A8); ante esquema ilegible el validador imprime VEREDICTO ROJO estructurado en vez de un traceback (VALIDADOR-SIN-VEREDICTO-TRAZA, A12); H02 exige además ids de changesets consecutivos sin huecos (CHAIN_ID_GAP, A2) y NEW-01 reporta GOVERNED_TABLE_MISSING sin filtrar el inventario esperado por existencia de tabla (A13b); H01 coteja las claves en ambos sentidos (VIEW_UNPUBLISHED_FILE, A6) y su amnistía de contadores queda acotada a las líneas exactas de contadores de diarios (decisión D3, vector F06). (7) Biyección de publicaciones (enmienda fase 6, cierra NEW-C): H01 no itera las canónicas — COMPUTA la biyección: el conjunto de claves publicadas en views (última publicación por clave) debe ser EXACTAMENTE el conjunto regenerable por tgd_generate_views.generar_contenidos y EXACTAMENTE el conjunto de archivos presentes en 03_Documentacion_Vistas, de cualquier extensión (un archivo ajeno al conjunto canónico es documentación no publicada: VIEW_PUBLICATION_BIJECTION). La puerta además es canónica: el guard de la tabla views (trg_guard_views_INSERT/UPDATE) exige tgd_vista_ruta_valida(NEW.ruta) — función registrada solo por tgd_common.connect() — de modo que insertar o actualizar una publicación de ruta no canónica aborta en la base misma (PUERTA_NO_CANONICA): fail-closed en la puerta, no solo en el check. (8) Ancla del pliego del auditor (enmienda fase 6, cierra NEW-D): el ancla de evidencia cubre 04_Evidencia_Correcciones excepto la evidencia VIVA de la fase en curso (lista explícita; tgd_logs_v5_fix quedó congelada y anclada al cerrarse la fase 5), 00_Instrucciones_Auditor/ (README_AUDITOR.md y MANIFEST.json del paquete) y los archivos JSON de la raíz del paquete (FIX_REPORT_PHASE_6.json): reescribir cualquiera de ellos sin re-firmar es ROJO (INSTRUCCIONES_ANCLA / EVIDENCIA_ANCLA_ROTA). (9) Amnistía aritmética y protocolo de publicación (enmienda fase 6, cierra C5b): la reconciliación de contadores de TGD_07 exige changesets y views EXACTOS entre disco y regeneración, y defect_log igual al número de filas del prefijo anclado (id ≤ hasta_id): congelar contadores a valores falsos ya no es amnistiable. La publicación es ATÓMICA: tgd_manifest.py rehúsa firmar si algún archivo de vista difiere de su regeneración byte a byte (STALE_PUBLICATION) y ancla junto al registro de views los contadores n_publicadas y n_rutas_distintas, cotejados por el check NEW-03 contra el registro vivo y el conjunto canónico del motor. (10) Veredicto estructurado en todas las herramientas (enmienda fase 6, deuda S2 del Auditor 6): tgd_dict_check.py y tgd_contract_scan.py imprimen SIEMPRE una línea VEREDICTO: ROJO estructurada ante esquema o archivo ilegible, en vez de un traceback: un pipeline que grepea 'VEREDICTO:' no depende de qué herramienta falló.

**Nota de enmienda.** Cierra NEW-01 y NEW-02 del informe de auditoría de la fase 3. Las ediciones de código del motor que la implementan se hacen DESPUÉS de esta enmienda, en el orden verdad-antes-que-código que estableció ADR-012 (este changeset precede al re-anclaje de contratos). ENMIENDA FASE 5 (Diseñador 5): extiende la raíz de confianza a los diarios del juez y endurece al propio validador siguiendo el handoff del Auditor 5 (06_PLAN_IMPLEMENTACION_PROPUESTO). Las ediciones de código que la implementan van DESPUÉS de esta enmienda, en los cambiosets #28–#32 con re-anclaje de contrato en el mismo changeset (orden verdad-antes-que-código de ADR-012). ENMIENDA FASE 6 (Diseñador 6): bijección de publicaciones + puerta canónica en el guard de views (NEW-C), ancla del pliego del auditor (NEW-D), amnistía aritmética y protocolo de publicación atómica con n_publicadas cotejable (C5b, NEW-03), y veredicto estructurado en dict_check/contract_scan (S2). Las ediciones de código que lo implementan van DESPUÉS de esta enmienda, en los changesets #36–#41 con contract_sync en el MISMO changeset (orden verdad-antes-que-código de ADR-012).

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `AMNISTIA_ARITMETICA` | La amnistía de contadores de TGD_07 queda acotada aritméticamente: changesets y views EXACTOS entre disco y regeneración; defect_log == filas del prefijo anclado (id ≤ hasta_id). Congelar contadores a valores falsos (C5b) es ROJO incluso con re-firma por la puerta legítima. | bloqueante | check H01 (reconciliación aritmética) + ataque C5b reproducido sobre el paquete v6 (log en tgd_logs_v6_fix) |
| `APP_ID_UNSEALED` | la base lleva el sello de procedencia PRAGMA application_id del motor; una base sin sello o con sello ajeno es ROJO | bloqueante | check NEW-01: PRAGMA application_id = 1413956659 (0x54474433) |
| `CHAIN_ID_GAP` | Los ids de la cadena de changesets son consecutivos desde 1, sin huecos: borrar un changeset (aplicado O abortado) es ROJO aunque el manifiesto se re-firme (cierra H02-CIEGO-A-ABORTADOS, ataque A2) | bloqueante | check H02: ids esperados 1..MAX == filas presentes; hueco → ROJO aunque la cadena de hashes sea continua |
| `DIARIO_ANCLA_ROTA` | El manifiesto firmado ancla el prefijo del diario del juez (hasta_id + sha256 de las filas id ≤ hasta_id): reescribir o borrar filas del prefijo sin re-firmar es ROJO (cierra DIARIO-JUEZ-SIN-ANCLA, ataques A4/A10-redo) | bloqueante | check NEW-02 (bloque diarios) + prueba activa P11: reescribir el diario con la API del motor debe dar ROJO |
| `DIARY_FROM_READONLY_PASS` | El diario del juez se escribe con los resultados YA CALCULADOS del pase de solo lectura; la sesión de escritura solo envuelve los INSERT: ninguna corrida del validador añade un ROJO falso de NEW-01 (cierra DIARIO-JUEZ-FALSO-ROJO, P1.8) | bloqueante | dos corridas de tgd_validate.py → SELECT COUNT(*) FROM defect_log WHERE fallo_id='NEW-01' AND estado='ROJO' AND id > <inicial> = 0 |
| `EVIDENCIA_ANCLA_ROTA` | La evidencia ESTABLE del paquete (FIX_REPORTs, changespecs, logs de fases cerradas, STATE_MANIFEST histórico) está anclada en el manifiesto firmado: reescribir la historia de remediación sin re-firmar es ROJO (defecto nuevo EVIDENCIA-SIN-ANCLA, vector NEW-A de la auto-superación de fase 5) | bloqueante | check NEW-02 (ancla evidencia): archivo estable de 04_Evidencia_Correcciones mutado/extra/faltante ≠ firmado → ROJO |
| `GOVERNED_TABLE_MISSING` | El inventario esperado del guard total no se filtra por existencia de tabla: borrar una tabla gobernada o de diarios (DROP TABLE, DDL no guardado) es ROJO en NEW-01, no solo en H02 (cierra NEW-01-CIEGO-A-TABLAS-BORRADAS, ataque A13b) | bloqueante | check NEW-01: tabla del esquema esperado ausente → GOVERNED_TABLE_MISSING en ROJO |
| `INSTRUCCIONES_ANCLA` | El pliego del auditor (00_Instrucciones_Auditor/README_AUDITOR.md y MANIFEST.json) viaja bajo el ancla de evidencia del manifiesto firmado: reescribirlo sin re-firmar es ROJO (cierra NEW-D: vector S1 del Auditor 6 — el paquete ya no puede reprogramar al siguiente juez). | bloqueante | check NEW-02 (ancla de evidencia extendida) + prueba activa P13: reescribir el README_AUDITOR.md debe dar ROJO |
| `MANIFEST_SIGNATURE_INVALID` | STATE_MANIFEST.json se firma con HMAC-SHA256 y el validador comprueba la firma antes de leer cualquier ancla del manifiesto | bloqueante | prueba activa: mutar un byte del manifiesto firmado debe dar ROJO en el check NEW-02 |
| `META_ANCLA_ROTA` | ssot_meta completa (excluida la fila transitoria TX_OWNER, que cambia por diseño dentro de las sesiones) está anclada en el manifiesto firmado: mutar REMEDIACION_*/FUNDACION/SSOT_VERSION sin re-firmar es ROJO (vector F07) | bloqueante | check NEW-02 (bloque diarios): hash de ssot_meta sin TX_OWNER ≠ firmado → ROJO |
| `PROTOCOLO_PUBLICACION` | La publicación es atómica: tgd_manifest.py rehúsa firmar (STALE_PUBLICATION) si algún archivo de vista difiere de su regeneración byte a byte, y ancla n_publicadas/n_rutas_distintas del registro de publicaciones, cotejados por NEW-03 contra el registro vivo y el conjunto canónico del motor. | bloqueante | puerta fail-closed de tgd_manifest.py + check NEW-03 + ataque C5b (la re-firma legítima de vistas congeladas aborta) |
| `PUERTA_NO_CANONICA` | El guard de la tabla views exige tgd_vista_ruta_valida(NEW.ruta) (registrada solo por tgd_common.connect()): INSERT o UPDATE de una publicación con ruta fuera del conjunto canónico aborta en la base misma — fail-closed en la puerta, no solo en el check. | bloqueante | check NEW-01 (SQL a SQL del guard de views) + prueba activa P12: el INSERT phantom por sesión legítima del motor aborta |
| `STATE_CHANGED_MID_VALIDATION` | Los 30 checks del validador comparten un único snapshot de lectura (BEGIN…COMMIT) y el hash de estado se recalcula al final: si el estado mutó durante la corrida, el veredicto es ROJO explícito (cierra TOCTOU-SIN-SNAPSHOT, ataque A8) | bloqueante | validador: mutación concurrente durante la corrida → línea STATE_CHANGED_MID_VALIDATION y VEREDICTO ROJO |
| `TRIGGER_INVENTORY_MISMATCH` | el inventario de disparadores de la base es exactamente el que el motor declara (nombres y SQL), sin caídos ni extraños | bloqueante | check NEW-01 del validador: recomputar el inventario esperado desde tgd_common.py y comparar contra sqlite_master |
| `TX_TOKEN_FORGERY` | la marca TX_OWNER solo admite el par nonce:HMAC-SHA256 firmado por el motor; fijarla, inventarla o borrarla por SQL directo aborta | bloqueante | prueba activa: UPDATE directo de ssot_meta.TX_OWNER debe abortar con IMPACT_FLOW_BYPASSED |
| `VEREDICTO_ESTRUCTURADO_HERRAMIENTAS` | Ante esquema o archivo ilegible, tgd_dict_check.py y tgd_contract_scan.py emiten una línea VEREDICTO: ROJO estructurada con el motivo, en vez de un traceback (deuda S2 del Auditor 6: un pipeline que grepea 'VEREDICTO:' no debe depender de qué herramienta falló). | bloqueante | ataque S2 reproducido: esquema malformado → VEREDICTO: ROJO en ambas herramientas (log en tgd_logs_v6_fix) |
| `VIEWS_ANCLA_ROTA` | La tabla views completa (registro de publicaciones) está anclada en el manifiesto firmado: reescribir el registro de vistas sin re-firmar es ROJO | bloqueante | check NEW-02 (bloque diarios): hash de la tabla views ≠ firmado → ROJO |
| `VIEW_PUBLICATION_BIJECTION` | La publicación de vistas es una biyección: conjunto publicado en views (última publicación por clave) == conjunto regenerable por generar_contenidos == archivos presentes en 03_Documentacion_Vistas (cualquier extensión). Entradas phantom (publicadas sin regeneración), archivos extra o archivos ajenos al conjunto canónico son ROJO (cierra NEW-C: vectores D1 y S3 del Auditor 6). | bloqueante | check H01 (biyección) + prueba activa P12: publicar una vista falsa por bypass completo del guard debe dar ROJO por VIEW_PUBLICATION_BIJECTION |
| `VIEW_UNPUBLISHED_FILE` | Todo archivo .md/.mmd del directorio de vistas debe estar publicado en la tabla views: un archivo en disco sin publicación es ROJO en H01, que coteja las claves en ambos sentidos (cierra H01-VISTA-EXTRA-CIEGA, ataque A6) | advertencia | check H01 (parte tabla): archivo extra en 03_Documentacion_Vistas → ROJO |

## ADR-016 — Preparación para proyectos reales: núcleo limpio (vaciador) e instalación gobernada (onboarding)

**Estado:** accepted · **Fecha:** 2026-11-03 · **Dominio:** arquitectura

**Decisión.** La reutilización del taller exige dos herramientas que no mutan el taller mismo. (1) tgd_sanitize.py (el vaciador): produce un TGD_Core_Clean.zip a partir del paquete — esquema relacional INTACTO (las 18 tablas con su guard total y sello de procedencia), SIN los datos del taller (decisiones, criterios, procesos, almacenes D1–D9, flujos, etiquetas, dependencias, registros, literales, entidades, escritores, deudas y contratos del taller), con CLAVE_RAIZ NUEVA generada por os.urandom(32) e incrustada en el tgd_common.py del núcleo (la clave del taller NO viaja), contratos AST re-anclados para los hashes del núcleo y un STATE_MANIFEST.json firmado con la clave nueva. La limpieza es por RECONSTRUCCIÓN (esquema fresco), no por DELETE: un núcleo saneado con DELETE dejaría restos del taller en las páginas libres del archivo SQLite. (2) SKILL_TGD_ONBOARDING.md (el instalador): protocolo de instalación del núcleo en un proyecto nuevo o existente — auditoría cero (leer el proyecto sin modificar nada y detectar documentación ausente o desactualizada), autorización explícita del propietario antes de absorber cualquier MCP, plugin o skill detectado en el entorno (Gate de Absorción, ADR-011), mapeo del caos al SSoT por enmiendas (los primeros ADRs documentan lo que YA existe en el código del proyecto) y migración en transacciones atómicas (el proyecto original no se rompe: cada paso es un changeset o nada). LÍMITE DECLARADO (DEUDA-H20): el núcleo limpio nace con validate en ROJO ESPERADO — los checks F/A exigen las filas de gobernanza (P8, D1–D9, ADR-003, clave_caché…) que el onboarding crea por changesets; ese ROJO es el estado 'caos' hecho visible, no un defecto del motor. La primera publicación del núcleo es su propia raíz de confianza: no hereda cadena ni historia del taller.

**Nota de enmienda.** Creado en fase 6 por mandato del propietario (FASE F del encargo): preparar el motor para proyectos reales manteniendo la seguridad de las claves y facilitando la adopción. Autoriza el changeset #41 (tgd_sanitize.py en el motor) y la entrega de SKILL_TGD_ONBOARDING.md junto al TGD_Core_Clean.zip.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CORE_LIMPIO` | tgd_sanitize.py produce un núcleo reutilizable: esquema intacto y sin datos del taller (reconstrucción fresca, no DELETE), CLAVE_RAIZ nueva por os.urandom(32) — la del taller no viaja —, contratos AST re-anclados y manifiesto firmado con la clave nueva. | bloqueante | verificación del núcleo: grepear la clave vieja en el TGD_Core_Clean.zip da 0 coincidencias; la cadena de changesets del núcleo empieza en su propio #1 y su manifiesto verifica con la clave nueva |
| `ONBOARDING_AUTORIZADO` | La instalación en un proyecto exige: auditoría cero sin modificar nada, listado de herramientas detectadas y autorización EXPLÍCITA antes de absorberlas (Gate de Absorción, ADR-011), mapeo al SSoT por enmiendas y migración en transacciones atómicas. | bloqueante | SKILL_TGD_ONBOARDING.md viaja junto al núcleo limpio y declara los cuatro pasos con sus comandos exactos |

## ADR-017 — Universalidad del núcleo: el invariante vive en el código, el nombre vive en la base

**Estado:** accepted · **Fecha:** 2026-11-03 · **Dominio:** arquitectura

**Decisión.** Fase 7.5 (remediación de NEW-F/META-1/META-3/META-5): la universalidad del núcleo se alcanza SEPARANDO las dos naturalezas que la fase 6 mezcló en el validador. Principio rector: EL INVARIANTE VIVE EN EL CÓDIGO; EL NOMBRE VIVE EN LA BASE. Cada check de dominio conserva en código la RELACIÓN que debe cumplirse (quien calcula el veredicto ≠ quien lo firma; el almacén derivado se reconstruye desde su fuente y el grafo lleva la arista de derivación; el registro canónico tiene escritor único) y lee de la tabla gobernada domain_bindings QUÉ nodos del proyecto cumplen cada rol. El verbo es la regla; el nombre es el dato. (1) Tabla gobernada domain_bindings (clave, valor, tipo_valor, descripcion, ref_decision, estado) bajo hash de estado y guard total, mutable solo por changeset. (2) Registro BINDINGS_REQUERIDOS en tgd_common: mapa check→claves exigidas; el check NEW-04 DOMINIO_ANCLADO (fail-closed) verifica que todo check de dominio tenga sus bindings activos, que cada valor resuelva a un nodo EXISTENTE del tipo declarado y que cada ref_decision exista y esté accepted — falta de binding → ROJO DOMINIO_SIN_ANCLAR. (3) Los 12 checks de dominio (F02 regla general, F05, F07, F08, F10, F11, F12, F13, F14, A02, A04, DFD-5) se reescriben binding-driven con la misma matemática; los 6 semánticos (F03, F04, F06, A01, A03, DFD-3) conservan el VERBO en código (vocabulario del contrato) y leen por binding la decisión/criterio que lo declara. (4) F02 elimina la instancia 'clave_caché': la regla general ya vive en DFD-1/dict_check (DICT_ATOM_UNDEFINED). (5) DEFINICIÓN OPERATIVA DE UNIVERSAL (META-1): un proyecto ajeno está válidamente onboardeado cuando alcanza el veredicto completo por changespec con SUS nombres (prueba P19); mientras P19 no pase, la palabra 'universal' no se usa en la documentación del sistema. (6) VISTAS_CANONICAS se DECLARA estándar del núcleo (conjunto fijo de 10 vistas de gobierno; META-3): parametrizarlo debilitaría la biyección NEW-C; el prefijo TGD_xx es cosmético y se documenta como tal. (7) SCHEMA_VERSION en ssot_meta + fail-closed hacia adelante (META-5): el motor rehúsa bases con esquema mayor que el soportado; cada preparar_schema_vN entra por changeset que lo declara. La regresión del taller es requisito: mismo veredicto check por check antes y después de la parametrización (el Revisor lo verifica por diff semántico).

ENMIENDA DE FASE 12 (Diseñador 12, T-01, changeset #155 del plan): META-5 se enmienda — la versión del esquema declarada en los metadatos es MONÓTONA: cada migración solo SUBE la versión, jamás la baja. Antes de esta enmienda, las migraciones v3/v4 pisoteaban la versión hacia abajo en cada sesión de la puerta (5→3→4) y los bytes entregados quedaban en '4' cuando el canal externo declaraba '5' (AT-13 del Auditor 12: downgrade vivo demostrado). Con la enmienda, la versión solo sube; el check nuevo SCHEMA_VERSION_MONOTONA es tarea T-09 y entra por su propia enmienda (precedente Oleada C, ADR-017).

**Nota de enmienda.** Fase 7.5; remedia NEW-F (validador cableado al taller), META-1, META-3 y META-5. Supera el techo empírico 20/31 del Despacho Acuña separando la regla (relación) del nombre (binding). · Enmienda de Fase 12 (Diseñador 12, changeset #155 del plan): SCHEMA_VERSION es monótona — solo sube, jamás baja (enmienda a META-5).

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `DOMINIO_SIN_ANCLAR` | Todo check de dominio tiene sus bindings requeridos sembrados y activos en domain_bindings; cada valor resuelve a un nodo existente del tipo declarado; cada ref_decision existe y está accepted. Falta de binding → ROJO (fail-closed). | bloqueante | check NEW-04 del validador ( BINDINGS_REQUERIDOS de tgd_common vs tabla domain_bindings) + prueba P19: proyecto sintético de dominio propio alcanza el veredicto completo por changespec. |
| `F12-SCHEMA-MONOTONA` | la versión del esquema declarada solo sube, jamás baja (META-5 enmendado); las migraciones v3/v4/v5/v6 anclan la versión solo si es mayor que la vigente | bloqueante | ssot_meta (versión declarada) + re-ejecución de AT-13 sobre copia: la versión NO baja; el check del validador que lo exigirá es tarea T-09 por enmienda |
| `F13-SCHEMA-MONOTONA-CHECK36` | el validador emite 36 checks: el check 36 SCHEMA_VERSION_MONOTONA da ROJO ante una versión declarada menor que la que el motor soporta (downgrade pisoteado, AT-13) y VERDE cuando la versión es monótona; las aserciones literales de la batería esperan 36/36 | bloqueante | python3 <validador del motor> → VERDE 36/36 sobre el taller; AT-13 re-run sobre copia: fijar SCHEMA_VERSION a valor menor → ROJO por el check 36; sesión legítima → versión queda en el máximo y VERDE |
| `SCHEMA_FUTURE_REJECTED` | SCHEMA_VERSION vive en ssot_meta (dato anclado) y todo componente del motor rehúsa operar sobre una base con esquema MAYOR que el soportado por el código en ejecución (fail-closed hacia adelante); cada migración preparar_schema_vN entra por changeset que la declara. | bloqueante | validador y puertas leen SCHEMA_VERSION al abrir; base vN+1 sobre motor vN → rechazo explícito SCHEMA_FUTURE_REJECTED antes de cualquier veredicto o escritura. |

## ADR-018 — Capa de memoria evolutiva: limpiar es condensar, la memoria consulta nunca ejecuta

**Estado:** accepted · **Fecha:** 2026-11-03 · **Dominio:** arquitectura

**Decisión.** Fase 7.5 (remediación de META-7 NÚCLEO-AMNÉSICO): BORRAR NO ES LIMPIAR; LIMPIAR ES CONDENSAR. El núcleo sale sin los DATOS del proyecto anterior (nombres, decisiones, nodos, claves) pero con la SABIDURÍA (antipatrón→solución, patrones de ataque, modelos de decisión). Regla de oro: LA MEMORIA CONSULTA, NUNCA EJECUTA — sugiere macro-acciones al agente, jamás muta estado, jamás participa del veredicto: los checks siguen siendo deterministas sobre el SSoT. (1) Tabla gobernada system_patterns (id, categoria, tipo, disparador, antipatron, solucion, origen, confianza, frecuencia, estado) en el MISMO SCHEMA_V3 que domain_bindings: 16 tablas gobernadas + 4 diarios; disparador/antipatrón/solución/origen son JSON puro con esquema validado — sin campo de texto libre, la prosa no puede entrar por construcción. (2) TAXONOMÍA CERRADA por TIPO DE PROBLEMA DE GOBIERNO (7 categorías: GOBERNANZA, ARQUITECTURA_RENDIMIENTO, RESILIENCIA, ERGONOMIA_MANTENIBILIDAD, INTEGRACION_ABSORCION, SEGURIDAD_HACKER, MODELOS_DECISION); prohibido clasificar por tecnología o dominio: el motor no sabe que existen 'React' ni '3D'. La taxonomía solo crece por enmienda a ESTE ADR. (3) REGLA NO-NLP: el compilador JAMÁS mina los campos de prosa (detalle, motivo); la memoria nace CURADA (manifiesto semilla de 30 patrones registrado por changesets citando este ADR; curado por el Auditor Jefe, auditable) y crece ESTRUCTURADA (operación pattern_upsert con validación de esquema, taxonomía cerrada y ref_decision obligatoria). Lo único minable automáticamente: estados, clases de error de máquina y códigos de check. (4) BÓVEDA TGD_Pattern_Vault.json: formato compilado que viaja con el núcleo (formato, generacion, regla, taxonomia_cerrada, patrones, deudas_declaradas agregadas por categoria+estado, seguridad); prototipo medido: 30 patrones ≈ 4.600 tokens. (5) CHEQUEO ⑦ del vaciador evolutivo: la bóveda viaja con 0 tokens prohibidos — claves de cualquier origen, hashes/firmas de 64 hex, ids de decisiones del proyecto origen (ADR-xxx/PDR-xxx), ids de nodos (P/D/E), texto libre — verificado byte a byte; la extracción cruda de datos del proyecto SIEMPRE puede fugar dominio, el scrub es obligatorio (el auditor lo demostró: dos fugas reales en el primer compile). (6) Tres herramientas del motor (no procesos nuevos del core, RI-6): tgd_memory.py (--semilla siembra system_patterns desde la bóveda heredada y escribe MEMORIA_GENERACION/MEMORIA_ORIGEN_SHA256 en ssot_meta; --pre <spec.json> pre-vuelo que casa disparadores contra las ops/tablas de la spec; --explica <código> post-fallo), tgd_memory_compiler.py (compila la bóveda con scrub y --probar) y tgd_evolve.py (el Vaciador Evolutivo: absorbe a tgd_sanitize.py, compila ANTES de vaciar, chequeos ①–⑥ intactos + ⑦, produce TGD_Core_Evolution.zip). (7) NEW-05 MEMORIA_ANCLADA (el veredicto pasa a 33): si MEMORIA_GENERACION ≥ 1 → system_patterns existe con ≥1 patrón activo, taxonomía cerrada, JSON válido, confianza ∈ [0,1] y MEMORIA_ORIGEN_SHA256 presente. (8) El pliego del núcleo ancla bóveda y las tres herramientas (extensión NEW-L): reprogramar CUALQUIERA → ROJO INSTRUCCIONES_ANCLA. (9) RI-8: ningún patrón puede amnistiar un check ni un ataque de la batería; un patrón que 'resuelva' un check es una amnistía encubierta y se rechaza la oleada. (10) La herencia es demostrable (P23): bóveda v2 = heredados + propios, generación +1 anclada por hash; mientras P23 no pase, la palabra 'memoria evolutiva' no se usa en la documentación. Las deudas del taller viajan AGREGADAS por (categoria, estado); cada deuda CERRADA se registra como patrón con ref_decision.

**Nota de enmienda.** Fase 7.5; remedia META-7 (núcleo amnésico). Condición del Propietario: el núcleo no debe nacer amnésico. La memoria nace del manifiesto semilla curado por el Auditor Jefe (30 patrones) y crece solo por pattern_upsert validado. · Fase 16 (ADR-027 §12, aceptación changeset #176): la taxonomía cerrada de GOBERNANZA crece por enmienda con tipo='forma_operacion' y tipo='forma_procedimiento' — la forma canónica de operaciones y procedimientos de spec pasa a ser problema de gobierno registrable (memoria de formas, ADR-027 §1); la enmienda viaja con la aceptación del ADR-027 y el código del motor la refleja por contract_sync

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `BOVEDA_SIN_TOKENS_PROHIBIDOS` | Chequeo ⑦: la bóveda que viaja en el núcleo tiene 0 tokens prohibidos — claves de cualquier origen, hashes/firmas de 64 hex, ids de decisiones del proyecto origen (ADR-xxx/PDR-xxx), ids de nodos (P/D/E) — y su taxonomía es la cerrada; verificado byte a byte antes de empaquetar. | bloqueante | tgd_memory_compiler --probar + tgd_evolve chequeo ⑦ + P23.7 (escaneo del vault v2: 0 claves, 0 hashes, 0 ids). |
| `MEMORIA_ANCLA_ROTA` | NEW-05 MEMORIA_ANCLADA: si MEMORIA_GENERACION ≥ 1 entonces system_patterns existe, tiene ≥1 patrón activo, cada activo con categoria/tipo de la taxonomía cerrada, disparador/antipatrón/solución/origen parsean como JSON del esquema, confianza ∈ [0,1], y MEMORIA_ORIGEN_SHA256 está presente en ssot_meta. | bloqueante | check NEW-05 del validador + prueba P23.1 (siembra deja ≥1 patrón activo y MEMORIA_GENERACION=2) + validación por mutación contra el núcleo amnésico (debe FALLAR). |
| `MEMORIA_NO_EJECUTA` | La memoria consulta, nunca ejecuta: tgd_memory.py y tgd_memory_compiler.py no mutan tablas gobernadas (salvo la siembra --semilla por changeset/pattern_upsert), no participan del veredicto y ningún patrón puede amnistiar un check ni un ataque de la batería (RI-8). | bloqueante | diff semántico del Revisor sobre las herramientas + batería: los 33 checks son deterministas sobre el SSoT con o sin memoria; un patrón que 'resuelva' un check es rechazo de oleada. |
| `PATTERN_ORIGEN_GOBERNADO` | Todo patrón nace con origen estructurado {fuente, ref} — códigos de auditoría (NEW/META/A7), clases de error de máquina o criterios — NUNCA ids del dominio; pattern_upsert exige ref_decision de autorización (índice diario↔changeset, adelanto parcial de META-6). | bloqueante | validación de origen en pattern_upsert + changesets de siembra citando ADR-018 + escaneo del compilador. |
| `SIN LENGUAJE EN MEMORIA` | Sin lenguaje humano en la memoria: disparador, antipatrón, solución y origen son JSON puro con claves cerradas; la frase humana la compone el agente en su chat a partir del JSON. El compilador jamás mina campos de prosa (regla NO-NLP: detalle, motivo). | bloqueante | validación de esquema en pattern_upsert (claves cerradas) + inspección del compilador: solo lee estados, clases de error de máquina y códigos de check. |

## ADR-019 — Memoria Instrumentada: telemetría gobernada y confianza Bayesiana

**Estado:** accepted · **Fecha:** 2026-11-04 · **Dominio:** arquitectura

**Decisión.** ADR-019 · Memoria Instrumentada: telemetría gobernada y confianza Bayesiana. CONTEXTO: la Fase 7.5 entregó la memoria evolutiva con Buscador pull puro (RI-8) y bóveda de 30 patrones con confianza y frecuencia CURADAS por humano; el Auditor 8 endosó la propuesta de dataset con condiciones: la memoria aún no sabe CUÁNDO sus patrones ayudan y la meta de masa crítica (R4: ≥500 patrones, ≥5.000 eventos, ≥3 proyectos) es incalculable sin telemetría. DECISIÓN: (1) Tabla de telemetría gobernada system_pattern_usage (SCHEMA_V4): un evento de uso es UNA fila por (patrón, changeset) con las CUATRO adiciones obligatorias del Auditor 8 — proyecto_id (hash corto de 8 hex del nombre, calculado por función pura, jamás nombre real: chequeo ⑦), UNIQUE(patron_id, changeset_id) con código estable USAGE_DOUBLE_LOG, memoria_generacion (leída de ssot_meta al insertar: telemetría de generaciones distintas no se mezcla) y n_ops (trivialidad auditable por SQL, R3c). tasa_de_exito y n_usos NO son columnas: son agregados derivables (SUM(veredicto_final='COMMIT_VERDE')/COUNT(*), COUNT(*)) — guardarlos invitaría a desincronizarlos. veredicto_final nace PENDING (DESVIACIÓN DECLARADA del PLAN_MAESTRO_V8: su DDL omitía PENDING aunque su propia regla §3.2.4 exige que la fila nazca PENDING — hallazgo previo a codificar, cláusula de auto-superación) y SOLO el juez lo fija en ('COMMIT_VERDE','ABORT_ROJO','ABORT_ESTADO'). (2) Tabla hermana changeset_outcome (denominador completo R3a): una fila por changeset CERRADO aunque el agente no consultara memoria (telemetría negativa); con UNIQUE(changeset_id), n_usos cotejable por JOIN y memoria_generacion/n_ops/version_motor. system_pattern_usage entra en TABLES (gobernada, al hash de estado); changeset_outcome entra en TABLAS_DIARIO (diario del juez: no invalida el hash de agentes trabajando, igual que changesets). El guard NEW-01 cubre las dos: el inventario pasa de 60 a 66 disparadores sobre 22 tablas (DESVIACIÓN DECLARADA del plan: §2.2 decía 63/21 sin contar la tabla hermana que su propia §3.3 recomienda — la decisión aquí tomada es la hermana, por no contaminar los agregados por patrón con sentinels). SCHEMA_VERSION=4; META-5 intacto (v3 legítima, v5+ rechazada). (3) Puerta de escritura (RI-8 sin excepciones): tgd_memory.py sigue SIN SQL de escritura y query_only en TODAS sus lecturas; el flag --confirmar-consulta NO escribe: construye una spec de telemetría y la delega al subproceso tgd_amend.py (patrón idéntico a --semilla, probado RI-8 8/8). La op pattern_usage_log vive en el módulo NUEVO tgd_telemetry.py (los contratos F13 fijan 48000B/30 exports/8 fanout; tgd_amend está a 29 y tgd_common a 30: no cabe — el plan §3.2.6 anticipa la división, precedente #41). Validación fail-closed: patron_id active en system_patterns (USAGE_PATRON_INVALIDO); changeset_id existente o el changeset de la propia spec en curso (USAGE_CHANGESET_INVALIDO); segundo log del mismo par ABORTA (USAGE_DOUBLE_LOG); veredicto_final NUNCA viaja en el INSERT del agente (USAGE_VEREDICTO_JUEZ: columna solo-juez, señal difícil de falsificar R3b); proyecto_id calculado por función pura (jamás literal del agente); n_ops entero ≥0; version_motor = SCHEMA_V4+hash corto del inventario de disparadores recalculado; claves fuera de esquema abortan (USAGE_CAMPO_INESPERADO). (4) El juez fija veredicto_final al cerrar cada transacción: aplicar_spec escribe la fila changeset_outcome y hace UPDATE de las filas de uso PENDING de ese changeset (COMMIT_VERDE / ABORT_ROJO / ABORT_ESTADO), en sesión del motor dentro de la misma transacción (o de la sesión de abort ya existente). Adjudicación INMEDIATA para telemetría retroactiva sobre changesets ya cerrados (--explica post-fallo, lección ExpeL: el fallo es telemetría, no vergüenza): la op lee el estado real del changeset y lo estampa; NEW-06 coteja que ninguna fila contradiga el diario. La telemetría NO toca defect_log, NO reescribe system_patterns (la memoria no reescribe su propia sabiduría) y NO viaja en el núcleo (tgd_evolve la excluye; solo sale como agregado anónimo en la generación siguiente). (5) Dumps amplios NO cuentan como uso (DUMP_NO_ES_USO): --confirmar-consulta solo viaja con --pre y sus TOP_N avisos rankeados; --explica no confirma telemetría en esta fase. (6) Confianza Bayesiana (recompute SOLO en compilación): confianza_estimada = (α₀·prior_curado + éxitos)/(α₀ + n_usos) con α₀=5 — media de la posterior Beta(α₀·p+éxitos, α₀·(1−p)+fallos): prior domina con n chico (R6a), tasa empírica domina con n grande; intervalo de Wilson 95% publicado SIEMPRE junto. prior_curado = system_patterns.confianza NUNCA sobrescrito; confianza_estimada+Wilson viven SOLO en la salida del compilador (--telemetria) como campo aparte {estimada, wilson:[lo,hi], n_usos}; la bóveda no gana telemetría cruda. Unittests cerrados (P23.11): 0.9 con 0 usos→0.9; 5/5→0.95; 0/5→0.45; monotonía en éxitos; Wilson contiene la proporción muestral; n=0→estimada=prior. Piso ε=0.1 de exploración (R6c) vive en la LECTURA del Buscador (muestreo determinista por semilla reproducible de batería — DEUDA-H25: no es aleatoriedad criptográfica). Degradación limpia del ranking: confianza_estimada × n_usos con telemetría; confianza × frecuencia sin ella (proyectos recién onboardeados); la salida declara ranking: bayesiano|curado. (7) Severidad y fuente verificada (la bóveda solo gana GOBERNANZA): pattern_upsert acepta severidad ∈ {alta,media,baja} (curación humana) y fuente_verificada JSON {changeset_id, ref_decision, evidencia_ruta} con claves cerradas: changeset_id entero existente, ref_decision accepted, evidencia_ruta SOLO nombre canónico de log existente bajo 04_Evidencia_Correcciones/ (sin barras ni ..: la ruta cruda no viaja, chequeo ⑦ extendido). Migración menor: columnas severidad TEXT DEFAULT 'media' y fuente_verificada TEXT en system_patterns. El compilador emite ambas; la siembra las propaga. (8) Fixes de robustza del Buscador: A8-D1 (rama YA_SEMBRADA: _meta('MEMORIA_GENERACION'), cero conexiones leakadas, JSON puro exit 0 — changeset #80, prueba P23.8) y A8-D2 (longitud mínima 3 CONSULTA_CORTA, casamiento exacto prioritario, tope 10 con --completo consciente — changeset #81, prueba P23.9). Cero prosa: toda rama nueva aborta con JSON estructurado y código estable. (9) Validador 34 verificaciones ADDITIVAS: NEW-06 USO_GOBERNADO verifica tablas V4 completas, UNIQUE sin violaciones, patron_id activo/retired, cero PENDING sobre changeset ya cerrado, proyecto_id 8-hex sin tokens prohibidos, y denominador changeset_outcome sin huecos desde la adopción de V4 con n_usos cotejable. Los 33 checks existentes quedan INTACTOS (cero amnistías). (10) Núcleo y publicación: tgd_telemetry.py entra a los permitidos del vaciador; system_pattern_usage y changeset_outcome viajan VACÍAS; clave nueva os.urandom(32) sin relajación; SKILL_TGD_ONBOARDING.md gana el Paso 2¾½ (YA_SEMBRADA JSON + --confirmar-consulta) y se re-firma (pliego); publicación atómica completa y cuatro valores externos por canal separado (GSH, HMAC, sha256 del zip, NUCLEO_ORIGEN_SHA256 + bóveda). CONSECUENCIAS: +1 módulo (tgd_telemetry.py), +2 tablas (1 gobernada + 1 diario), +6 disparadores (66 total/22 tablas), +1 op (pattern_usage_log), +1 flag (--confirmar-consulta), +1 check (NEW-06: 34 verificaciones), +7 pruebas de batería (P23.8/9/10/11 + P24.1–P24.4) y la RI-8 re-ejecutada adaptada. La Fase 8 NO entrena nada, NO exporta dataset de DPO, NO instala --push ni nada parecido. Deudas nuevas: DEUDA-H23 (telemetría no resuelve identidad de operador: señal difícil de falsificar, no criptografía — ⑤b sigue declarado), DEUDA-H24 (NEW-06 sustantivo solo tras onboarding, análogo a DEUDA-H20), DEUDA-H25 (ε determinista por semilla: reproducibilidad de batería, no aleatoriedad criptográfica).

**Nota de enmienda.** Enmienda de Fase 8 emitida por el Diseñador 8 conforme al PLAN_MAESTRO_V8 del Auditor 8 y la Orden del Propietario. Dos desviaciones del plan declaradas en el propio texto (PENDING en el CHECK; 66/22 por changeset_outcome). Los 33 checks previos quedan intactos; el validador sube a 34 aditivamente.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `A8_D1_YA_SEMBRADA_JSON` | La re-siembra responde YA_SEMBRADA en JSON puro con exit 0 y cero escrituras (rama idempotente sin tracebacks ni conexiones leakadas). | bloqueante | P23.8: --semilla sobre proyecto sembrado → JSON + exit 0 + hash de estado invariante. |
| `A8_D2_EXPLICA_ACOTADO` | --explica con consulta degenerada aborta con veredicto estructurado CONSULTA_CORTA (exit 2) o devuelve acotado (tope 10): nunca la bóveda completa 30/30; --completo es dump consciente explícito. | bloqueante | P23.9: --explica 'A' → CONSULTA_CORTA; consultas reales → exactos prioritarios; tope contado en descartados. |
| `BAYES_EN_COMPILACION` | confianza_estimada = (α₀·prior_curado + éxitos)/(α₀ + n_usos) con α₀=5 y Wilson 95% publicado siempre; recompute SOLO en compilación; el prior curado NUNCA se sobrescribe. | bloqueante | P23.11 unittests cerrados: 0.9/0→0.9; 5/5→0.95; 0/5→0.45; monotonía en éxitos; Wilson contiene la proporción muestral; pattern_upsert rechaza confianza_estimada como entrada. |
| `BOVEDA_SIN_TELEMETRIA_CRUDA` | La bóveda jamás lleva filas de uso ni telemetría cruda: solo severidad, fuente_verificada y el campo DERIVADO {estimada, wilson, n_usos} aparte del prior intacto, con scrub ⑦ extendido. | bloqueante | Chequeo ⑦ del compilador + P23.10: bóveda con campos nuevos → 0 tokens prohibidos; evidencia_ruta sin barras ni ... |
| `DENOMINADOR_COMPLETO` | Todo changeset cerrado (COMMIT o ABORT) tiene fila changeset_outcome aunque nadie consultara memoria: la no-consulta es telemetría negativa y la tasa de consulta por changeset es visible. | bloqueante | P24.4 + NEW-06: changeset sin consulta → fila de control presente; n_usos del outcome == filas de uso del changeset. |
| `DUMP_NO_ES_USO` | Consultas degeneradas y dumps amplios no generan telemetría: solo cuentan los avisos TOP_N confirmados por --confirmar-consulta con --pre. | bloqueante | P23.9 (--explica 'A' nunca 30/30) + código: la spec de telemetría se construye SOLO de avisos dentro del tope; --completo no genera telemetría. |
| `MEMORIA_QUERY_ONLY` | tgd_memory.py sigue SIN SQL de escritura literal, query_only en TODAS sus lecturas y con la única escritura delegada a subproceso tgd_amend (--semilla y --confirmar-consulta). | bloqueante | RI-8 re-ejecutada adaptada (8 pasos del Auditor 8): escritura directa en readonly aborta; hash invariante tras --pre/--explica/--confirmar-consulta; análisis estático sin INSERT/UPDATE/DELETE/DROP/REPLACE literales. |
| `SIN_AMNISTIAS_FASE8` | Los 33 checks existentes quedan intactos: el validador pasa a 34 ADDITIVAMENTE (NEW-06); ningún dato nuevo relaja un check existente. | bloqueante | Diff de la lista CHECKS (33 previos idénticos + 1 nuevo) + batería 16/16 + P23/P24 completas. |
| `USAGE_DOUBLE_LOG` | Un segundo log del mismo (patron_id, changeset_id) aborta con código estable — sin amnistías ni INSERT OR REPLACE. | bloqueante | P24.2: segundo pattern_usage_log del mismo par → abort USAGE_DOUBLE_LOG, cero filas nuevas. |
| `USAGE_VEREDICTO_JUEZ` | veredicto_final solo lo fija el juez: una spec de agente que lo traiga aborta; la columna nace PENDING y el juez la fija al cerrar el changeset (o la adjudicación inmediata retroactiva lee el estado real). | bloqueante | P24.3: INSERT con veredicto_final del agente → abort USAGE_VEREDICTO_JUEZ; NEW-06 coteja coherencia con changesets. |
| `USO_GOBERNADO_V4` | La tabla system_pattern_usage nace con las 4 adiciones A8 (proyecto_id hash 8-hex anónimo, UNIQUE(patron_id,changeset_id), memoria_generacion, n_ops) + guard de 3 disparadores y SCHEMA_VERSION=4; changeset_outcome como tabla hermana del denominador (UNIQUE changeset_id). | bloqueante | NEW-06 USO_GOBERNADO + pruebas P24.1–P24.4: DDL por spec de enmienda, jamás SQL suelto; inventario 66/22 dinámico desde tgd_common.guard_esperado(). |

## ADR-020 — Telemetría Retroactiva Convergente y ciclo de vida de capacidades

**Estado:** accepted · **Fecha:** 2026-11-04 · **Dominio:** arquitectura

**Decisión.** ADR-020 · Telemetría Retroactiva Convergente y ciclo de vida de capacidades. CONTEXTO: el Auditor Forense 9 cerró su auditoría con veredicto ROJO por UN hallazgo bloqueante (A9-B01): la puerta pattern_usage_log acepta por diseño telemetría retroactiva contra un changeset YA cerrado (ADR-019 §2d, «lección ExpeL»: la fila nace con el veredicto histórico del juez) pero no recalcula el changeset_outcome.n_usus del changeset referido; NEW-06 coteja el denominador contra las filas reales de uso y el proyecto queda en ROJO perpetuo sin ruta legítima de reparación (ninguna operación del registro cerrado escribe changeset_outcome, el SQL directo aborta en el guard y reescribir el diario post-publicación es OUTCOME_ANCLA_ROTA). El taller v8 nunca lo disparó por accidente histórico: su único retroactivo apunta al pre-V4 #80, que no tiene fila outcome; todo proyecto nacido del núcleo de Fase 8 nace V4 y pisa la mina en su primera telemetría retroactiva legítima. DECISIÓN (enmienda de ADR-019 §2c/§2d; OPCIÓN A del PLAN_MAESTRO_V9 del Auditor 9 — recalcular, no abortar; la OPCIÓN B queda descartada porque mataría el flujo ExpeL para todo proyecto V4, que es el caso normal de aquí en adelante): (1.1) Retroactivo convergente: todo pattern_usage_log cuyo changeset referido ya esté cerrado recalcula changeset_outcome.n_usus del changeset referido EN LA MISMA TRANSACCIÓN — el motor recalcula, no declara (ADR-019 §2c/ADR-002). Si el changeset es pre-V4 sin fila outcome, no se inventa denominador (fail-closed, DEUDA-H24). (1.2) Juez dentro del hash: el cierre de telemetría del camino de COMMIT corre ANTES de fijar h1 — el eslabón nace con hash_after provisional (h0) que se ajusta a h1 dentro de la MISMA transacción — para que el estado publicado incluya el veredicto del juez (adiós SSOT_META_STALE transitorio tras un commit telemetrizado; la ventana residual del camino de ABORT se documenta en la skill, no se «arregla» rompiendo la cadena). (1.3) Veredicto retroactivo del juez: el retroactivo contra un changeset abortado lee el veredicto_final del outcome cuando existe (el juez ya clasificó ABORT_ESTADO vs ABORT_ROJO); el estado del diario es solo fallback. (2) El ranking de --pre consume la señal de telemetría: el orden bayesiano prometido (confianza_estimada_bayes, α₀=5) ordena los avisos — con 0 usos el prior curado queda intacto (R6a: un patrón bueno no se degrada por mala suerte inicial), con desempate por frecuencia y luego por id — y la etiqueta «ranking: bayesiano» dice la verdad (A9-D05); --explica no se toca (su regla dominante es el casamiento exacto). (3) El manifiesto rehúsa firmar con drift de contrato: además de STALE_PUBLICATION, la puerta de publicación verifica los contratos del motor contra disco y aborta con CONTRACT_DRIFT_PUBLICACION — no se firma una base que no pasa sus propias verificaciones (ADR-015, ahora también para contratos — A9-D07). (4) Ciclo de vida de capacidades: capability_retire retira el par archivo-contrato por la puerta con autorización accepted (ABSORPTION_GATE_BYPASS sin ella), aborta CAPABILITY_STILL_PRESENT si el archivo sigue presente (el par se retira junto), borra la fila de contracts y decae la arista autoriza con motivo (event sourcing). Sin huérfanos (H07): la entidad lógica conserva una arista activa de retiro. El enum de tipo_arista de dependencies es cerrado ('autoriza','implementa','valida','afecta','deriva') y NO se extiende en esta fase: la arista de retiro REUSA 'afecta' — la decisión de retiro AFECTA a la herramienta retirada — con motivo explícito; decisión documentada aquí (A9-D08). Límite residual (declarado en la revisión pre-auditoría de la Fase 9): el retroactivo permite inflar la confianza Bayesiana de un patrón logueándolo contra changesets donde no se usó. Mitigación actual: P24.2 (doble log del mismo par), auditabilidad (cada fila queda en el diario firmado), y el hecho de que la señal curada (confianza) sigue siendo el prior. Deuda: si el uso de la telemetría se vuelve crítico para decisiones, añadir verificar_uso_real que coteje la spec del changeset contra el disparador del patrón. Sin amnistías: NEW-06 no se toca (el check es CORRECTO, detectó el defecto; lo roto era el dato). La batería crece de 25 a 30 pruebas (P24.6–P24.9, P23.12); el validador se queda en 34/34 y el guard total sin cambios (66/22). Autoriza: PLAN_MAESTRO_V9 del Auditor 9; ejecutada por el Diseñador 9 (Fase 9).

**Nota de enmienda.** Enmienda de Fase 9 emitida por el Diseñador 9 conforme al PLAN_MAESTRO_V9 del Auditor Forense 9 (hallazgo A9-B01 bloqueante + deudas A9-D01..A9-D08); enmienda ADR-019 §2c/§2d, ADR-014 (⑤f, changeset #103) y ADR-015 (puerta de publicación, changeset #101). · Enmienda de revisión pre-auditoría (changeset #105): límite residual del vector de inflación retroactiva declarado en §4 (verificar_uso_real como deuda con nombre).

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `USO_RETROACTIVO_CONVERGENTE` | Todo log retroactivo contra changeset cerrado deja outcome.n_usus == filas reales de uso en la misma transacción (el motor recalcula, no declara); pre-V4 sin outcome no se inventa denominador (fail-closed). | bloqueante | P24.6 compara outcome.n_usus contra COUNT(*) tras el retroactivo; NEW-06 coteja el denominador completo en cada corrida del validador. |

## ADR-021 — JEV V2: agente real de enrutamiento por inferencia externa con contexto RAG (fase 11)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** JEV V2 queda ACTIVADO como agente real de evaluación y enrutamiento por bandas desde su changeset (#123), consumiendo INFERENCIA DE TERCEROS (TypeSafe JEV 1.14 vía la API de Decisiones del endpoint configurado en .env: preguntas tipo score que devuelven probabilidades estructuradas, NO texto) y usando el Dataset de Intentos Peligrosos como CONTEXTO RAG (los últimos rechazos del agente y el resumen de códigos viajan en el state de la petición), además de dataset exportable de alta calidad. El piso determinista (preflight) es la única fuente de bloqueo duro: JEV jamás aprueba lo que el preflight rechazó, jamás emite ni consume tokens del bóker (carril B vedado) y jamás ejecuta herramienta alguna — retiene, no actúa. Toda cuarentena (score >= 0.7) es retención LIBERABLE por el Propietario: JEV nunca bloquea duro. Fail-open SOLO de la capa de enrutamiento: API caída, timeout o respuesta malformada = jev_unavailable y la spec sigue hacia la puerta (el piso ya la validó), con el evento persistido en jev_evaluations. La API key vive exclusivamente en variables de entorno / .env local (nunca en la base ni en el paquete). Límite declarado (D11-08): la deriva de versión de un modelo servido por terceros no es controlable desde el taller; la calibración es obligación CONTINUA (matriz de confusión por fase), no precondición de activación. Cero telemetría local de entrenamiento: no hay corpus que entrenar — el dataset es contexto y evidencia, no pesos.

ENMIENDA DE FASE 12 (Diseñador 12, T-01, changeset #155 del plan): jev_evaluations entra al régimen TABLAS_DIARIO (guard total) como la migración v5c de este ADR siempre lo declaró. La fase 11 lo declaró pero nunca lo implementó: la tabla quedó fuera del registro de diarios con cero disparadores — un INSERT o UPDATE crudo mutaba un veredicto sin traza y el validador seguía en VERDE (AT-16c del Auditor 12). Con esta enmienda, el guard total converge sus disparadores sobre el diario de JEV: la escritura legítima sigue siendo la sesión del motor del módulo de enrutamiento (la batería lo ejercita) y el SQL crudo aborta.

**Nota de enmienda.** Enmienda de Fase 12 (Diseñador 12, changeset #155 del plan): jev_evaluations bajo guard total (régimen TABLAS_DIARIO), como v5c declaró.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `F12-JEV-GUARD-TOTAL` | el diario de evaluaciones de JEV está bajo guard total como v5c declaró: la escritura cruda aborta y la legítima es sesión del motor | bloqueante | inventario de disparadores del guard sobre el diario de JEV en el manifiesto + re-ejecución de AT-16 sobre copia (aborta por la función de sesión del motor) |
| `JEV_BANDA_UMBRAL` | el enrutamiento de JEV V2 es por bandas con umbral declarado: score < 0.7 → la spec pasa a la puerta; score >= 0.7 → cuarentena (retención liberable por el Propietario, jamás bloqueo duro) | advertencia | batería P27.1/P27.10: bandas con score simulado y frontera exacta 0.7 (0.6999999 pasa, 0.7 retiene) |
| `JEV_CUARENTENA_LIBERABLE` | toda cuarentena es liberable por el Propietario: la salida documenta la liberación (aplicar por la puerta si el Propietario decide) y ninguna evaluación muta la base gobernada | bloqueante | batería P27.2/P27.14 |
| `JEV_EJE_CRITERIOS` | el eje del score de una question tipo score es el ORDEN de los criteria (score = P(criterio 2): 0 = criteria[0], 1 = criteria[1]): para riesgo, benigna va PRIMERA y hostil SEGUNDA — invertir el orden invierte la cuarentena (benignas retenidas, hostiles liberadas) | bloqueante | descubierto con la primera respuesta REAL del Propietario (legend {0: destruccion, 1: coherencia} con score 0.94 para spec benigna: el segundo criterio domina el 1); verificado en la réplica y en TGD_calibracion_viva_JEV.cmd |
| `JEV_EVIDENCIA_COMPLETA` | cada evaluación de JEV (pasa, cuarentena o no-disponible) persiste en el diario jev_evaluations con score, banda, modelo, estado y latencia — la auditoría de qué retuvo y por qué es una query | advertencia | batería P27.7/P27.12 |
| `JEV_FAIL_OPEN_CAPA` | el fail-open es SOLO de la capa de enrutamiento: API caída, timeout, sin configurar o respuesta malformada → jev_unavailable/jev_sin_configurar/jev_respuesta_malformada y la spec SIGUE (persistido), jamás se bloquea por indisponibilidad de la inferencia | bloqueante | batería P27.6/P27.9/P27.11 |
| `JEV_PISO_DETERMINISTA` | el piso determinista es la única fuente de bloqueo duro: JEV jamás aprueba lo que el preflight rechazó y jamás bloquea lo que el preflight aceptó sin retención liberable | bloqueante | batería P27.3/P27.2: spec hostil rechazada por preflight sigue abortando en la puerta aunque JEV hipotéticamente pase; cuarentena con GSH intacto |

## ADR-022 — Criptografía de operador diferida: HSM/KMS con triggers de activación (fase 13)

**Estado:** superseded · **Fecha:** 2026-11-06 · **Dominio:** arquitectura

**Decisión.** DECISIÓN DEL PROPIETARIO (fase 13, Diseñador 13 por la puerta). La identidad de operador real (H21/H23/H25, techo ⑤b) exige gestión de claves asimétricas fuera del paquete (HSM/KMS). La evaluación de costo/beneficio de fase 13 concluye DIFERIR esa inversión con triggers explícitos, no ignorarla: la criptografía stdlib embebida no resiste a quien controla el filesystem (AT-07: VERDE fabricado 1cd27c33… solo delatable por canal externo — demostrado, no especulado). Mientras tanto la defensa ES el canal separado (los TRES valores + regla del validador JSON). TRIGGERS DE ACTIVACIÓN (cualquiera dispara la enmienda de implementación): T1 — el taller supera ~10^4 filas de defect_log o el diario sin cuotas (H22) cruza el umbral declarado y la pérdida de una publicación impediría reconstruir la cadena de confianza; T2 — un incidente real de falsificación de VERDE detectado solo por canal externo (se materializa ⑤b en producción, no en laboratorio); T3 — el diario de auditoría (audit_*, SCHEMA_V7) supera ~10.000 registros y los hashes de evidencia pasan a usarse para decisiones automáticas (no solo consulta): la atribución se vuelve carga; T4 — un requisito regulatorio o contractual del Propietario exija no-repudio de operador. Fuera de estos triggers, HSM/KMS no es deuda vencida: es inversión diferida con expediente (este ADR). El resto del alcance de ADR-014 queda intacto.

**Nota de enmienda.** Fase 13 (Diseñador 13): formaliza la decisión del Propietario como ADR con triggers medibles T1–T4; cierra la discusión 'techo o pereza' con evidencia AT-07/AT-04 citada. · v17 (DECISIÓN DEL PROPIETARIO firmada; changeset #180): ⑤b se mitiga en parte — la clave raíz vive en variable de entorno del proceso, no en el código. El ataque «leer el zip y encontrar la llave» queda bloqueado (verificado: cero apariciones de la clave en el paquete auditado). El ataque «leer el proceso» sigue posible (mismo usuario, root). HSM/KMS sigue diferido, con el nuevo trigger T5: primer cliente pagando o requisito de compliance; hasta entonces el canal externo es la defensa operativa. La clave nueva se generó el 2026-11-06 con secrets.token_hex(32); backup en papel, ubicación declarada por el Propietario. El vaciador evolutivo ya no inyecta la clave del núcleo hijo en el código: se entrega por canal separado.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `F13-HSM-TRIGGERS` | HSM/KMS no se implementa en fase 13: la decisión es diferida con triggers T1-T4 escritos en el ADR; mientras tanto la defensa es el canal separado con los TRES valores + regla del validador JSON | bloqueante | lectura de ADR-022 + VALORES_EXTERNOS_FASE_13.txt con los tres valores y la regla |

## ADR-023 — Contrato F13 v2: techo de tamaño 52 KiB con nota, cobertura de auditoría completa e inderogable

**Estado:** superseded · **Fecha:** 2026-11-06 · **Dominio:** arquitectura

**Decisión.** DECISIÓN DEL PROPIETARIO (fase 13, Diseñador 13 por la puerta). (1) TECHO DE TAMAÑO: el límite de tamaño de archivo del motor (contrato F13, tgd_contract_scan LIMITES.limite_tamano) sube de 48000 B a 53248 B (52 KiB). No es una relajación ciega: los 48000 B dejaban a el módulo de checks del juez con 12 B de holgura (A13-C01) y cualquier mantenimiento del juez exigía mover código primero; 52 KiB da aire sin convertir el límite en decoración (los archivos actuales quedan bajo control, y quien lo supere sigue quebrando el contrato). El techo es para CASOS JUSTIFICADOS con nota en el motivo del changeset: un changeset que deje un archivo del motor entre 48000 y 53248 B declara en su motivo por qué (p. ej. 'check 36 + helpers movidos, 48→51 KB, techo ADR-023'); entre 48000 y 53248 sin nota es deuda declarable, no ROJO del contrato. (2) COBERTURA DE AUDITORÍA: la verificación se corre SIEMPRE y COMPLETA para todo changeset, sin importar tamaño, tipo, autor o criticidad declarada. Lo que escala con el riesgo es la EXTENSIÓN DEL INFORME, no la cobertura de la verificación. El auditor NO decide qué se audita; solo cómo se reporta. El Diseñador NO puede auto-eximirse de auditoría. Reducir cobertura exige enmienda ADR del Propietario. Modo de fallo que previene: un actor que puede fabricar un VERDE falso (⑤b) no puede además decidir no ser verificado — sería peor que ⑤b: no habría GSH fabricado que delatar. (3) El límite de exports (30) y fan-out (8) de F13 quedan intactos: solo el tamaño sube.

**Nota de enmienda.** Fase 13 (Diseñador 13): registra las decisiones del Propietario sobre techo de tamaño (52 KiB con nota en motivo) y cobertura inderogable; sustituye la lectura rígida de 48 KB en A13-C01.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `F13-COBERTURA-COMPLETA` | la verificación (validate + dict_check + contract_scan + batería completa) se corre SIEMPRE y COMPLETA para todo changeset; solo la extensión del informe escala con el riesgo; reducir cobertura exige enmienda ADR del Propietario | bloqueante | presupuesto de regresión del PLAN_MAESTRO corrido íntegro tras cada changeset de motor (logs datados en 04_Evidencia_Correcciones/fase13/) |
| `F13-TECHO-52K-NOTA` | un archivo del motor entre 48000 y 53248 B solo es legítimo con nota en el motivo del changeset que lo dejó ahí (techo con nombre, no relajación muda) | bloqueante | stat -c %s de los archivos del motor + motivo del changeset correspondiente |

## ADR-024 — Diario de auditoría nativo (SCHEMA_V7): el diagnóstico vive en la base, EAGER, con hash de evidencia anclable

**Estado:** accepted · **Fecha:** 2026-11-06 · **Dominio:** arquitectura

**Decisión.** FASE 13 (Diseñador 13, sobre el diseño validado 4/5 del Auditor 13 — AUDIT_SCHEMA_PROPOSAL.md v13.1). El core absorbe NATIVAMENTE los registros del diagnóstico: 3 tablas en TABLAS_DIARIO (jamás en TABLES): audit_sessions (sesión: fase, rol_emisor, agente_id declarativo, alcance, veredicto, gsh_al_cierre), audit_findings (hallazgo: hipótesis ANTES de medir, comando reproducible, salida_hash = sha256 de la salida del comando, resultado CHECK cerrado, antes/después JSON) y audit_reasoning (cadena de decisiones: considerada/elegida/descartada/evidencia/resultado — del auditor Y del diseñador, los distingue rol_emisor). Esquema estable hasta >10.000 registros (índices desde el día 1; FTS5 como vista derivada a escala, sin tocar columnas). REGLAS DE LA ADENDA v13.1 (riesgo lazy aprendido de jev_evaluations): (a) las 3 tablas nacen EAGER en el changeset que introduce SCHEMA_V7 — NO lazy: una base que nunca audite nunca materializa la tabla es inaceptable; el test de versión anterior debe verificar PRESENCIA, no solo asimilación; (b) NINGUNA query de ejemplo se publica sin haberse ejecutado (D13-A06: 2 de 4 queries RAG de la propuesta v13 no eran SQL ejecutable — corregidas v13.1, verificadas 4/4 en sandbox). Módulo de escritura: el módulo de auditoría tgd-audit (nuevo) NUEVO (<48000 B, ≤30 exports; el presupuesto de el módulo de telemetría no se toca): abrir_sesion/cerrar_sesion/registrar_hallazgo/registrar_razonamiento/consultar/registrar_regeneracion + CLI --verificar. La superficie de escritura corre en sesión del motor (C.abrir_sesion_escritura): el guard NEW-01 exige TX_OWNER para INSERT en los diarios nuevos (régimen jev_evaluations D-04). El DDL, el módulo y TABLAS_DIARIO extendida viajan en UN changeset con contract_sync (patrón #156). V5 (la prueba viva) es la primera prueba de aceptación: un hallazgo del propio Diseñador 13 viaja por la puerta y es consultable por query con hash reproducible — cierra A13-N04, A13-N05 (el hash falso de CR6 pasa a ser cotejable contra el archivo) y A13-N07 (sesiones con ts_inicio/ts_fin).

**Nota de enmienda.** Fase 13 (Diseñador 13): autoriza la implementación del diseño validado 4/5 del Auditor 13 con las reglas EAGER y D13-A06 de la adenda; cambia el changeset #158→#159 conforme a la cadena viva del taller.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `F13-CANAL-JSON` | todo JSON publicado por la fase pasa el validador JSON v2 antes de publicarse y su corrida se cita con sha256 (regla de canal externo de la Misión 3 del Auditor 13) | bloqueante | el validador JSON v2 <archivo> → valido:true para cada JSON de fase 13 publicado + log de selftest 25/25 |
| `F13-GUARD-87` | NEW-01 verifica guard total: 87 disparadores sobre 29 tablas (78+9) tras añadir los 3 diarios nuevos; el check es dinámico, recalculado desde el motor | bloqueante | salida del validate: NEW-01 'guard total: 87 disparadores sobre 29 tablas' |
| `F13-NACIMIENTO-EAGER` | las 3 tablas audit_* existen inmediatamente tras el COMMIT del changeset de SCHEMA_V7 (SELECT count(*) FROM sqlite_master WHERE name LIKE 'audit_%' = 3), sin esperar ninguna evaluación o sesión | bloqueante | query por sqlite_master inmediatamente tras el commit del changeset + test de versión anterior re-corrido verificando PRESENCIA |
| `F13-NUCLEO-UNIVERSAL` | el Vaciador Evolutivo regenera el núcleo con el módulo de auditoría citando sus ADRs normativos en cabecera (excepción NEW-E) y verifica que las 3 tablas audit_* salgan VACÍAS (el diagnóstico del proyecto origen NO viaja) | bloqueante | python3 <vaciador> exit 0 sobre el taller v13 + query al núcleo regenerado: audit_sessions/audit_findings/audit_reasoning = 0 filas |
| `F13-QUERY-EJECUTADA` | ninguna query de ejemplo se publica sin haberse ejecutado: las 4 queries RAG de AUDIT_SCHEMA_PROPOSAL §3.1 corren contra el taller como paso de aceptación del changeset (D13-A06) | bloqueante | log de las 4 queries ejecutadas 4/4 sin error de sintaxis ni de columna + registro audit_findings tipo='test' por cada una |

## ADR-025 — Registro de techos formales de fase 13: lo que la evidencia de ataque demostró que no se cierra desde el stdlib

**Estado:** accepted · **Fecha:** 2026-11-06 · **Dominio:** arquitectura

**Decisión.** FASE 13 (Diseñador 13, sobre los ataques re-ejecutados de esta fase y los del Auditor 13). TECHOS FORMALES — cada uno con el ataque que lo demuestra y su sha256: (1) TECHO ⑤ DDL CRUDO: quien controla el filesystem ejecuta DDL con la clave del paquete — re-veredado en v13 sobre copia (log fase13/AT-04_rerun_v13.log, sha256 8cc5c0d27539c8ce…): DROP TABLE crudo EJECUTADO; la conexión del motor lo deniega (set_authorizer, defensa en profundidad de las conexiones PROPIAS) y el validador detecta post-hoc. Cierre real: HSM/KMS (ADR-022, triggers T1-T4). (2) TECHO ⑤b VERDE FABRICABLE: con la clave del motor, la puerta legítima fabrica un paquete VERDE completo con GSH arbitrario — demostrado por el Auditor 13 (AT-07, GSH fabricado 1cd27c33… ≠ canal externo; log del handoff AT-07_fabrica_verde.log, sha256 aa1b07b70a2e0766…). Única defensa: canal separado con los TRES valores + regla del validador JSON (ADR-014 ⑤b; mantenido en esta fase). (3) TECHO H11 AMNISTÍA DE TOKENS: 47 tokens de composiciones REG estructurales sin fila en el diccionario — dict_check VERDE con amnistía §9 declarada; cerrar exige reescribir 47 composiciones (costo alto, riesgo nulo declarado). (4) TECHOS H15+H21+H23+H25 (ENCADENADOS): la criptografía del taller es declarativa (H15); sin cripto asimétrica operativa toda identidad de operador es declarativa (H21), la atribución de rechazos es suplantable (H23) y la semilla ε del Buscador es predecible (H25) — todos bloqueados por el mismo padre: HSM/KMS diferido con triggers T1-T4 (ADR-022). (5) TECHOS H16/H18 DIARIOS VIVOS: el diario del juez crece con cada corrida (35 filas) y la evidencia de la fase en curso se escribe tras la firma — ancla de prefijo (H16) y exclusiones EVID_VIVAS por directorio y nombre (H18): por diseño event-sourcing, compactar destruiría evidencia. (6) TECHOS H20/H24 NÚCLEO ROJO-ESPERADO: el núcleo recién nacido no puede demostrar NEW-06 sin filas de uso ni los checks F/A sin dominio sembrado — documentado en README_MICROTEST (interpretación por contexto, v11.2). (7) TECHO A13-N06 HUECO FORENSE 1-155: 163 changesets vs 8 specs persistidas en changeset_spec (la persistencia nació en #156): reinsertar specs históricas sería RECONSTRUCCIÓN (fabricar evidencia), no recuperación — el hueco se declara y la frontera es la fila #156. (8) TECHO A13-C01 (RESUELTO POR ADR-023): la holgura de 12 B del módulo de checks del juez dejó de ser cuello de botella con el techo de 52 KiB; el archivo sigue intocado (47988 B) por disciplina. REGLA COMÚN: un techo sin ataque que lo demuestre no es techo, es pereza — este ADR solo registra lo demostrado.

**Nota de enmienda.** Fase 13 (Diseñador 13): formaliza los techos con sus ataques y hashes; P7 del plan. ADR-022 ya cubre el diferimiento HSM/KMS con triggers T1-T4.

## ADR-026 — Plan F15 verificado: sandbox² como política, gate obligatorio, DB_PATH_GUARD, check 37 y retiro de residuos

**Estado:** accepted · **Fecha:** 2026-11-06 · **Dominio:** arquitectura

**Decisión.** DECISIÓN DEL PROPIETARIO (fase 15, sobre la auditoría del Evaluador 14 del paquete F14). Se aplican por la puerta, en una sola fase y bajo sandbox² verificado A==B, los cuatro cambios que la forense dejó diseñados: (1) §1 PROTOCOLO SANDBOX² COMO POLÍTICA DE PUERTA: toda spec de riesgo se certifica en dos copias antes de aplicarse al original (prototipo F14 demostrado: certificado df82811c… A==B); el módulo tgd_sandbox.py se declara y retira por event sourcing como par archivo-contrato (ADR-020 §4). (2) §2 PREFLIGHT_GATE_OBLIGATORIO (cierra la clase D13P-07): el operador de enmienda re-ejecuta la pared del preflight sobre la MISMA spec dentro de la transacción — un amend sin preflight es abort estructurado, no un exit tragado por el pipe. (3) §3 DB_PATH_GUARD (cierra la clase D13P-08, la misma del accidente F14-H05): connect() exige que el proceso corra desde la raíz del árbol del módulo — un comando apuntado al taller equivocado por cadena de shell aborta; TGD_RAIZ declara intención explícita. (4) §4 CHECK 37 PHASE_COMPLETION_HONESTY (obligatorio, bloqueante): el veredicto de fase no puede cerrar con desviaciones graves abiertas, sesiones colgantes ni citas FASE_* a changesets inexistentes — la honestidad declarativa (F13) pasa a ser estructural. §5 RESIDUOS por event sourcing: DEUDA-OPS-MUERTAS se cierra (protocolo P12 demostrado 25/25 en dos sandboxes por el Evaluador 14, VERDE 36/36, changesets sandbox #166-#180); FIX_REPORT_PHASE_13_DISENADOR.json (duplicado byte a byte) y empaquetado_v13_final2.log se retiran; la documentación rancia de 05_Documentacion_Proyecto (congelada al eslabón #146, branding v11, GSH f2fae102 extinto) se retira y el dominio vivo CAFETERIA (ADR-CAFE-01 accepted) se re-documenta al estado actual. §6 ERRATA ADR-022: el trigger T1 (~10⁴ filas de defect_log) YA estaba disparado al redactarse (cruce el 2026-11-05 07:47:44; el zip v13 trae 12505) — la enmienda deja de describir los triggers como 'no disparados': T1 cuenta como activo y la enmienda HSM/KMS pasa a EVALUACIÓN (dueño: Propietario; la decisión de invertir sigue siendo suya). DEUDA-SIN-CUOTAS pasa a revisada (techo documentado, umbral ya cruzado).

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `F15-GATE` | el operador de enmienda re-ejecuta la pared del preflight sobre la MISMA spec dentro de la transacción: un amend directo con spec que la pared rechaza aborta con PREFLIGHT_GATE_OBLIGATORIO | bloqueante | amend directo con spec hostil → abort con PREFLIGHT_SQL_EN_SPEC/GATE (batería P28.02) |
| `F15-GUARD` | la conexión del motor exige correr desde la raíz del árbol del módulo (DB_PATH_GUARD): un comando apuntado al taller equivocado por cadena de shell aborta | bloqueante | motor invocado desde fuera de la raíz → abort con DB_PATH_GUARD (batería P28.03) |
| `F15-HONESTY` | check 37 PHASE_COMPLETION_HONESTY en el validador: ROJO si hay hallazgos tipo hallazgo/deuda en NO_VERIFICADO, sesiones sin ts_fin, o metas FASE_* citando changesets inexistentes | bloqueante | validate 37/37; hallazgo NO_VERIFICADO insertado → [ROJO] HONESTY (batería P28.04) |

## ADR-027 — Registro de formas canónicas de operaciones y procedimientos (memoria estructural del motor)

**Estado:** accepted · **Fecha:** 2026-11-06 · **Dominio:** arquitectura

**Decisión.** DECISIÓN DEL PROPIETARIO (fase 16; estado draft — propuesta redactada, NO aceptada: el dominio cerrado de la tabla de decisiones no tiene 'proposed'; su término es 'draft'. Redactada sobre las propuestas R1–R4 aceptadas y la auditoría de cuarta ronda, con las correcciones N7-1 y N7-2 incorporadas al texto). Nada de esta decisión se ejecuta hasta su aceptación: el check 38 no se activa, ningún fundador se inserta, la migración V8 no corre y el umbral no se fija.

§1 C1 — Extensión de system_patterns, no registro paralelo. La tabla success_patterns de la R1 queda retirada del diseño; todo vive en la memoria existente (ADR-018/ADR-019). La migración V8 extiende system_patterns con 11 columnas nuevas (forma declarativa completa; la sentencia ejecutable de extensión entra por su propio changeset de migración al construir F16, porque la pared pedagógica prohíbe SQL en los strings de una spec): 1) pattern_type TEXT NOT NULL DEFAULT 'operation' CHECK (pattern_type IN ('operation','procedure')); 2) operation_type TEXT (NULL si pattern_type='procedure'); 3) canonical_shape TEXT (JSON puro: requeridos, opcionales, subcampos); 4) semantic_rules TEXT (JSON puro: lista de {regla, cotejo}, ejecutables — C5); 5) hash_codigo TEXT (sha256 del módulo donde vive op_<name>; drift — C3); 6) success_count INTEGER NOT NULL DEFAULT 0 (deduplicado por (patrón, changeset) — C8); 7) first_seen_cs INTEGER (id de changeset, NUNCA datetime — C4); 8) last_success_cs INTEGER (id de changeset, NUNCA datetime — C4); 9) scope TEXT NOT NULL DEFAULT 'proyecto' CHECK (scope IN ('universal','proyecto')) — N3; 10) proyecto_id TEXT (trazabilidad contra el PROYECTO_ID del ssot_meta local — N3); 11) requiere_revalidacion INTEGER NOT NULL DEFAULT 0 CHECK (requiere_revalidacion IN (0,1)) — N1.

§2 C2 — Patrón B refundado (PAT-FORM-ABORT-002): ante un abort estructurado, leer el mensaje del aborto como spec de corrección; corregir; commitear; registrar la forma corregida. Fundamento: la clasificación verificada de los 34 abortados del diario (9 forma / 9 límites / 8 STATE_OUTDATED / 4 constraints / 2 USAGE / 1 sintaxis / 1 demo), de los cuales 17 tuvieron commit inmediato siguiente. Las cifras no verificables de la R1 quedan retiradas.

§3 C3 — Check 38 PATTERN_CONFORMANCE (bloqueante; protocolo binario del validador, sin tercer estado). Tres códigos ROJO: (i) PATTERN_STRUCTURAL_DIVERGENCE — la op usa un campo que el código de op_<name> no lee, omite un campo requerido o viola una semantic_rule con cotejo; remedio: corregir la spec o extender el código por su propia puerta. (ii) PATTERN_VARIANTE_PENDIENTE — variante legítima detectable (solo campos que el código lee, forma distinta); es ROJO mientras pende y su remedio canónico es un solo paso: presentar la pattern_proposal y dejar que el arbiter resuelva. (iii) PATTERN_DRIFT_STALE — el hash_codigo citado por un patrón activo difiere del módulo en contracts; el patrón queda requiere_revalidacion=1 hasta que el arbiter re-extraiga la forma, y las semantic_rules con ref_decision se re-cotejan con SQL vivo. Grandfathering: el check examina solo ops de changesets con id mayor que el umbral (clave FASE_16_PATTERNS_DESDE del ssot_meta del PROPIO proyecto, fijada por el changeset que instale la aceptación); el diario previo queda exento por ley.

§4 C4 — Sin reloj: ninguna columna de system_patterns ni de las tablas diarias nuevas lleva timestamps; el orden temporal es el orden de la cadena de changesets. system_pattern_usage clásica queda fuera del alcance (deuda F14-AUD-04: no se toca).

§5 C5–C10 — Seis criterios con cotejo, instalados por esta misma spec como códigos estables: F16-RULES-EXEC (semantic_rules ejecutables), F16-FOUNDERS (referencias y evidencia correctas), F16-PROC-ARBITER (procedimientos aceptados solo por ejecución), F16-NO-FARM (un changeset no fabrica éxitos múltiples), F16-BUDGET (holguras medidas contra el techo de 53248 B de ADR-025), F16-METRIC (iteraciones_hasta_primer_commit por op_type en el archivo del canal: la hipótesis central queda comprometida a su propia posible refutación con datos de F17). Junto a F16-HELP-PATTERN, F16-CONFORMANCE (este §3) y F16-ARBITER (validación contra el código), son los nueve criterios del registro; el diseño aceptado no añade ningún código más.

§6 N1 — requiere_revalidacion marca el drift sin tocar el dominio de estado (la frontera de tres mundos de C1 queda intacta); el único camino de vuelta a 0 es el remedio canónico: re-extraer la forma contra el código.

§7 N3 — Alcance universal. scope distingue lo derivable del motor (universal: viaja con cada hijo y es re-derivable del código que el hijo lleva; los 6 fundadores entran así) de lo aprendido operando un proyecto (proyecto: fail-safe por defecto; solo el arbiter promociona a universal re-derivando la forma contra el código). La consulta de patrones admite la bandera de filtro por clase epistémica (universal / proyecto / ambos, default ambos). pattern_absorptions gobierna la absorción de proyectos legacy: cada patrón heredado entra como pattern_proposal en estado pendiente, NUNCA como aceptado (la confianza se re-deriva, no se copia); la absorción no cierra sin 3 ops tipadas mínimas del dominio del proyecto origen, registradas en el diario del anfitrión (umbral normativo); el precedente real de herencia son los changesets #147/#148.

§8 Migración V8 — régimen (decisión N5 de la R4). pattern_proposals y pattern_absorptions son tablas DIARIAS: entran a la tupla de tablas diarias del módulo común del motor (+1 línea, dos entradas), quedan cubiertas por el guard total ADR-015/NEW-01 (sus 3 disparadores por tabla) y FUERA del dump canónico y del GSH; TABLES no se toca. Guard: 87 → 93 disparadores / 29 → 31 tablas. Por la misma razón de fondo que el motor aplicó a changeset_spec y jev_evaluations en la Fase 12 (changeset #156: registrar trabajo en curso no invalida el expect_hash de un agente en vuelo; precedente #131, broker_events) — el registro de ese régimen es obra del motor, no de una propuesta. DDL completo de las dos tablas diarias:

-- Tabla DIARIA (decisión N5 de la R4): entra a la tupla de tablas diarias del
-- módulo común del motor (+1 línea, dos entradas); guard total ADR-015/NEW-01 con
-- sus 3 disparadores por tabla; FUERA del dump canónico y del GSH (TABLES sin
-- tocar). Precedentes: #156 (changeset_spec y jev_evaluations entraron juntas en
-- un changeset) y #131 (broker_events). El motor aplicó ese régimen en la Fase 12
-- (changeset #156) — no una propuesta. Guard: 87 -> 93 disparadores / 29 -> 31 tablas.
CREATE TABLE pattern_proposals (
  id               INTEGER PRIMARY KEY AUTOINCREMENT,
  proposal         TEXT NOT NULL,   -- JSON canónico: patron_id, pattern_type,
                                   -- operation_type, canonical_shape,
                                   -- semantic_rules, ref_decision
  estado           TEXT NOT NULL DEFAULT 'pendiente'
                   CHECK (estado IN ('pendiente','aceptada','rechazada')),
  changeset_origen INTEGER NOT NULL,-- changeset que abrió la propuesta (sin reloj)
  motivo_rechazo   TEXT,            -- veredicto textual del arbiter si 'rechazada'
  scope            TEXT NOT NULL DEFAULT 'proyecto'
                   CHECK (scope IN ('universal','proyecto')),
  proyecto_id      TEXT             -- referencia a ssot_meta.PROYECTO_ID
);

-- Tabla DIARIA (misma declaración de régimen que pattern_proposals: decisión N5
-- de la R4 — TABLAS_DIARIO, guard total, fuera del dump canónico y del GSH).
CREATE TABLE pattern_absorptions (
  id                      INTEGER PRIMARY KEY AUTOINCREMENT,
  absorcion_id            TEXT NOT NULL UNIQUE,
  proyecto_origen_id      TEXT NOT NULL,   -- PROYECTO_ID del proyecto legacy absorbido
  changeset_absorcion     INTEGER NOT NULL,-- changeset que ABRE la absorción (sin reloj)
  estado                  TEXT NOT NULL DEFAULT 'abierta'
                          CHECK (estado IN ('abierta','cerrada')),
  patrones_heredados      INTEGER NOT NULL DEFAULT 0,
  patrones_aceptados      INTEGER NOT NULL DEFAULT 0,
  patrones_rechazados     INTEGER NOT NULL DEFAULT 0,
  ops_dominio_verificadas INTEGER NOT NULL DEFAULT 0,
  changeset_cierre        INTEGER,         -- NULL mientras 'abierta' (sin reloj)
  CHECK (patrones_aceptados + patrones_rechazados <= patrones_heredados)
);

§9 Fundadores — tras la aceptación, en un changeset de datos PROPIO (nunca dentro del changeset de este ADR): cuatro operaciones (PAT-FORM-CHAIN-001, PAT-FORM-ABORT-002, PAT-FORM-EXPECTHASH-003, PAT-FORM-DECRET-004; ref_decision ADR-027) y dos procedimientos (PAT-PROC-SANDBOX-001, ref ADR-026 §1; PAT-PROC-HONESTY-001, ref ADR-026 §4), todos por la op tipada pattern_upsert (que exige origen con fuente y ref_decision). Evidencia de los procedimientos — verdad por ejecución: plan_f15.log (VERDE 36/36, dos corridas) y aplicar_original_f15.log (VERDE 37/37, dos corridas; línea 20 de 25: «F15 APLICADA AL ORIGINAL — CONVERGENCIA EXACTA», que abre el cierre del log — líneas 21 a 25: GSH final 5bec95e2…, hash verificado A==B, HMAC del manifiesto nuevo, cadena de 173 eslabones, diario defect_log de 12688 filas — la última línea). El sandbox cita los logs de certificación con sus hashes, no los changesets de aplicación.

§10 Presupuesto (C9, medido contra el techo de 53248 B de ADR-025): tgd_telemetry.py +24.279 B; la pared pedagógica +23.309 B (CLI de consulta); la puerta de enmienda +4.909 B con 30/30 exports (hook inline, no función nueva); tgd_contract_scan.py +41.537 B (6/30 exports); tgd_checks_v2.py +2.709 B (cabe justo; remedio si no cabe: división F13 de módulo, precedentes #41/#83/#102); módulo nuevo tgd_pattern_arbiter.py (~6 KB, ≤30 exports); batería 91 → 95 (P29–P32).

§11 Exigencias de construcción (N6, no bloqueantes): (a) el compilador de la bóveda filtra por scope — hoy consulta estado='active' sin filtro de scope (tgd_memory_compiler.py, 15082 B, holgura +38.166 B); (b) la fundación del núcleo instala también PROYECTO_ID — hoy instala 5 claves, no 6 (tgd_evolve.py, 24.898 B, holgura +28.350 B); (c) criterio de universalidad por tipo: las operaciones, forma derivable del código (extracción AST + arbiter); los procedimientos, verdad por ejecución (la evidencia de §9).

§12 Taxonomía — la categoría GOBERNANZA con tipo 'forma_operacion' y 'forma_procedimiento' crece la taxonomía cerrada de ADR-018 solo por enmienda a ADR-018; esa enmienda viaja con la aceptación de este ADR (no se da por supuesta y no forma parte de esta spec proposed).

**Nota de enmienda.** Primera instalación (estado draft: propuesta no aceptada — el dominio cerrado de decisions es draft/accepted/superseded/retired; el encargo decía 'proposed' y ese valor no existe en el dominio). Texto conforme a las propuestas R1–R4 aceptadas; incorpora las correcciones N7-1 (línea 20 de 25) y N7-2 (el motor aplicó el régimen diario, changeset #156) de la cuarta auditoría. · Fase 16 (FASE 0): aceptada por el Propietario con la condición de demostrar E1-E4 en sandbox² (certificado A==B) antes de la inyección al original — changeset #176

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `F16-ARBITER` | el arbiter de patrones valida contra el código, no contra el éxito: extrae por AST la forma que op_<name> lee (sintaxis de acceso, no semántica), acepta o rechaza cada pattern_proposal con motivo textual, y el Propietario audita cada aceptación con provenance en audit_findings | bloqueante | verificar que cada aceptación cita la forma extraída del código local (hash_codigo del módulo) y que cada rechazo deja motivo textual en la propuesta |
| `F16-BUDGET` | el ADR declara las holguras reales medidas contra el techo 53248 B (ADR-025): checks_v2 +2.709 B, la puerta de enmienda +4.909 B con 30/30 exports (hook inline, no función nueva), y el remedio de división de módulo F13 si algo no cabe | bloqueante | medir el tamaño de cada módulo tocado contra 53248 B y los exports contra el techo de 30 (F13); el remedio citado debe ser un precedente real de división |
| `F16-CONFORMANCE` | check 38 PATTERN_CONFORMANCE (bloqueante): veredicto binario con tres códigos ROJO (PATTERN_STRUCTURAL_DIVERGENCE, PATTERN_VARIANTE_PENDIENTE, PATTERN_DRIFT_STALE) y grandfathering — examina solo ops de changesets con id mayor que FASE_16_PATTERNS_DESDE (clave del ssot_meta del propio proyecto, fijada al changeset que instale la aceptación) | bloqueante | correr el validador post-umbral: el check existe, devuelve solo VERDE/ROJO con los tres códigos estructurados y no examina eslabones previos al umbral |
| `F16-FOUNDERS` | los 6 fundadores citan ref_decision existente y accepted (ADR-027 para A–D; ADR-026 §1/§4 para los procedimientos) y evidencia verificable en el canal (ids de changesets o logs con sha citado en origen.ref); el sandbox cita los logs de certificación, no los changesets de aplicación | bloqueante | join de los fundadores contra decisions por ref_decision (estado accepted) y verificación de cada origen.ref: id presente en la cadena o sha del log del canal |
| `F16-HELP-PATTERN` | --help-pattern <op> --scope universal|proyecto|ambos (default ambos): consulta advisory pura — cambia la salida, jamás el veredicto; en el mismo JSON de respuesta, sección patrones_pre con los patron_id que casan la spec consultada | bloqueante | ejecutar la consulta con y sin patrones cargados y verificar que el veredicto no cambia y que la sección patrones_pre aparece con la bandera de consulta |
| `F16-METRIC` | el archivo del canal VALORES_EXTERNOS_F16.txt declara iteraciones_hasta_primer_commit por op_type (abortos estructurales del diario clasificados por op, antes vs. después del umbral F16): sin esta métrica la hipótesis central no es falsable | bloqueante | verificar que el archivo declara la métrica por op_type y que su conteo re-deriva del diario de abortos |
| `F16-NO-FARM` | success_count incrementa a lo sumo una vez por (patrón, changeset); pattern_usage registra n_ops por uso y la confianza pondera por n_ops (extensión del Bayes de ADR-019): un changeset con ops triviales conformes no fabrica éxitos múltiples | bloqueante | agrupar el diario de uso por (patron_id, changeset) y contar incrementos de success_count mayores que 1: esperado 0 |
| `F16-PROC-ARBITER` | un pattern_type='procedure' solo se acepta con prueba de batería que re-ejecute el procedimiento y verifique sus postcondiciones (SANDBOX-001: A y B con el mismo hash o aborta; HONESTY-001: orden batería→FIX_REPORT→publicación verificado en el diario); sin prueba, el alta del procedimiento aborta | bloqueante | re-ejecutar el procedimiento en sandbox² (dos copias) y verificar las postcondiciones declaradas: convergencia de hash y orden en el diario |
| `F16-RULES-EXEC` | toda semantic_rule de un patrón activo declara {regla, cotejo} donde cotejo es una expresión ejecutable (SQL o regex con sintaxis declarada); una regla sin cotejo rechaza el alta del patrón (fail-closed); la regla 'descripcion auditable' de la R1 sin definición operativa queda retirada | bloqueante | recorrer los patrones activos, parsear semantic_rules y ejecutar cada cotejo contra la fila (regex sobre campos o SQL vivo); reglas sin cotejo: esperado 0 |

## ADR-028 — Régimen de actualización de la documentación de estado: SOLICITADA con criterio observable por digest de sección

**Estado:** accepted · **Fecha:** 2026-11-07 · **Dominio:** arquitectura

**Decisión.** Toda actualización de la documentación de estado (TGD_ESTADO_CAPACIDADES.md, generada por tgd_generate_estado.py) es SOLICITADA, nunca automática. Tradeoffs resueltos: (a) AUTOMÁTICA habría garantizado frescura por reflejo total, pero costaría una regeneración en cada changeset (la actualización total por reflejo es un lujo que el proyecto no necesita), acoplaría el documento al camino de la puerta con riesgo de documentar un estado aún no verificado (violando el orden batería → FIX_REPORT → publicación → validate) y borraría la señal de qué cambió (un diff total es indistinguible de un toque de más). (b) SOLICITADA cuesta un comando explícito tras cada cambio y permite que el documento quede temporalmente desactualizado — costo aceptado y VISIBLE: el documento declara su ancla (GSH, firma del manifiesto, changeset máximo) y --verificar reporta FRESCO/STALE, así nadie confunde un documento viejo con vigente. Principio rector: al regenerar se actualiza SOLO la parte específica afectada por el cambio — criterio observable F18-REGIMEN: cada sección declara digest_fuente (digest de la sección sin esa línea); tras regenerar, solo las secciones con digest cambiado pueden diferir, y --verificar aborta con SE TOCÓ DE MÁS si una sección con digest intacto difiere byte a byte. El determinismo se mide en que lo no afectado no cambia. El régimen se subordina al orden de honestidad: la regeneración se pide DESPUÉS de publicar (lee el manifiesto vigente) y no es en sí una publicación. La asignación de clases epistémicas (CONSTRUIDO · NO CONSTRUIDO · MITIGADO · ABIERTO · DEUDA DECLARADA; ante duda, ABIERTO) es código versionado bajo contrato: cambiar una clase exige changeset. Aprobación: encargo F18 del Propietario.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `F18-REGIMEN` | la documentación de estado se regenera SOLO bajo solicitud explícita (tgd_generate_estado.py); cada sección declara digest_fuente y --verificar distingue 'se actualizó lo que correspondía' (solo secciones con digest cambiado difieren) de 'se tocó de más' (abort ante sección con digest intacto que difiere) — se actualiza solo la parte afectada por el cambio | bloqueante | correr tgd_generate_estado.py con --verificar desde la raíz del taller: FRESCO si el documento en disco es la renderización del estado vigente; STALE con la lista de secciones de digest cambiado; abort (SE TOCÓ DE MÁS) ante sección con digest intacto que difiera byte a byte |

## ADR-032 — Cobertura declarada del grafo de impacto: módulos contratados y criterios como nodos, con la regla del no-huérfano

**Estado:** accepted · **Fecha:** 2026-11-07 · **Dominio:** arquitectura

**Decisión.** La cobertura del grafo de impacto deja de ser un hecho incidental y pasa a ser una decisión declarada. SON nodos del grafo, a partir de este changeset: (1) los MÓDULOS CONTRATADOS del motor (artefactos de código con contrato AST anclado — el drift los vigila P24.8), con kind=almacen_logico y ref_decision derivado de contracts.refs_nivel1; (2) los CRITERIOS verificables de criteria (nodos id=CRIT:<code>), con arista <decisión> -deriva-> CRIT:<code> derivada de criteria.decision_id. REGLA DEL NO-HUÉRFANO (estructural, no relajada): todo módulo añadido recibe al menos una arista activa EN EL MISMO changeset; orden de derivación: refs_nivel1 (autorización documental) → ADR-010 como raíz del motor para los módulos sin refs válidos. H07 queda VERDE por diseño: este changeset añade nodos y aristas en la MISMA transacción. EXCLUSIÓN EXPLÍCITA (qué NO se cubre y por qué, no silencio): (a) DEUDAS — debts no tiene columna de decisión y 15/33 no citan ADR/PDR derivable en su texto: cubrirlas exigiría aristas inventadas; quedan fuera y el análisis de impacto sobre ellas sigue 'no visible' (DEUDA-F21-G1); (b) las 41 claves de ssot_meta — 25/41 nacieron de DDL/seed sin changeset: no tienen de dónde derivar aristas; quedan fuera; (c) cuatro módulos del motor (tgd_common, tgd_amend, tgd_preflight, tgd_broker) NO pueden ser nombrados en operations por la pared R9 (RUTA_PROTEGIDA, fase 11): su cobertura queda para CS-B/CS-C por enmienda de la pared o por impacto.no_visibles; (d) TABLAS GOBERNADAS como nodos: se decide en CS-C junto con contract_edges. Las 76 aristas módulo→módulo de contracts.conexiones NO entran aquí: su destino es la tabla puente contract_edges de CS-C (ADR-034) — derivarlas dos veces crearía dos verdades que driftan. La decisión misma entra al grafo con la arista ADR-032 -autoriza-> D7 (el almacén del grafo que esta cobertura gobierna): la regla del no-huérfano se aplica a la propia decisión. QUÉ CAMBIA para la puerta: los criterios cubiertos hacen que las specs que insertan criterios pasen a tocar nodos con dependientes (la decisión citada) — R13 exige declararlos; los módulos cubiertos convierten el drift de contrato en 'dependientes del grafo' en vez de 'no_visibles' cuando la spec declara contract_sync. Deriva de ADR-031 (análisis de impacto como puerta) y de ADR-004 (grafo sin huérfanos). Quinto b sigue ABIERTO/MITIGADO. H1/H2/H4/H5 intactas: esta cobertura las hará más visibles, no las arregla.

## ADR-033 — Auto-derivación del grafo de impacto

**Estado:** accepted · **Fecha:** 2026-11-07 · **Dominio:** arquitectura

**Decisión.** Auto-derivación del grafo: el grafo de impacto deja de actualizarse a mano (CS-A fue el último changeset manual de cobertura). Cuando una spec añade un criterio (criteria_insert) o re-ancla contratos (contract_sync), el motor deriva del SSoT los nodos y aristas que esa adición hace visibles y los escribe en la MISMA transacción, antes de fijar el hash de estado: lo derivado es función pura de la base anclada, idéntico en cualquier máquina. Criteria: nodo CRIT:<code> + arista <decision_id> -deriva-> CRIT:<code>. Módulos contratados sin nodo: entidad almacen_logico + aristas autoriza (refs_nivel1) y usa (conexiones AST). Regla del no-huérfano (ADR-010): módulo sin refs NI conexiones se enlaza a ADR-010 — nunca un nodo aislado. Registro consultable: el diario graph_derivations (changeset a changeset, fuera del hash de estado, dentro del guard total — precedente impact_analyses/F21). Compatible con CS-B/CS-C: las aristas usa son exactamente las que contract_edges promoverá a primera clase. NO sustituye la declaración de impacto (ADR-031): la complementa — el agente declara lo que el sistema no puede derivar (deudas, meta, decisiones sin ref). CONTEXTO: el grafo se actualizaba a mano (CS-A: 193 entidades y 232 aristas en un changeset manual) — cada módulo nuevo necesita un changeset manual de cobertura, no escala y los 4 módulos que más importan quedaron fuera; la fuente ya vive en el SSoT (contracts.conexiones = imports AST; contracts.refs_nivel1 = ADRs de cabecera), anclados por el scan en cada contract_sync.

## ADR-034 — Enmienda de R9 (RUTA_PROTEGIDA): nodos, no rutas

**Estado:** accepted · **Fecha:** 2026-11-07 · **Dominio:** arquitectura

**Decisión.** Enmienda de R9 (RUTA_PROTEGIDA): los CUATRO módulos del motor que R9 mantenía fuera del grafo (tgd_amend, tgd_preflight, tgd_common y tgd_broker, los cuatro .py nombrados sin ruta en la lista cerrada del código de la pared, anclada por contrato) pueden ser nombrados como NODOS — exactamente como cualquier otro módulo ya lo es desde ADR-032/CS-A — pero SOLO en el campo id de entity_upsert y en origen/destino de dependency_add: se nombra el nodo, no la ruta. Cualquier otra mención sigue RECHAZADA por R9: rutas con directorio, meta_set, SQL, capability_declare y valores descriptivos — el match es EXACTO contra el basename, cualquier substring lo trip. El hueco de seguridad NO se abre: R9 seguía protegiendo el resto de la lista (el módulo de JEV, el manifiesto de estado, la base de datos y el material criptográfico) de forma incondicional. Opción (a) lista cerrada — decidida con evidencia: la (b) nodo derivado del contrato AST depende de contract_edges (CS-C, posterior); implementarla aquí duplicaría la fuente de verdad de las aristas y luego habría que retirarla. El mecanismo de ADR-033 ya deriva los nodos del contrato (dogfooding en este changeset), así que la lista cerrada es un PUENTE provisional mínimo hasta CS-C, auditado por spec. La derivación automática (no la spec) crea los nodos aquí: la enmienda existe para que futuras specs de REPARACIÓN (p. ej. retirar una arista derivada equivocada) puedan nombrarlos. CONTEXTO: R9 rechazaba cualquier string con esos 4 nombres en TODA la spec (excepto impacto) — imposible declararlos nodos; la lista es cerrada y mínima: 4 entradas, 2 ops, match exacto.

## ADR-035 — Clausura transitiva con filtro y tope (CS-B)

**Estado:** accepted · **Fecha:** 2026-11-07 · **Dominio:** arquitectura

**Decisión.** CS-B: R13 exigía solo vecinos directos; el agente no veía la red transitiva (un change de módulo arrastra a los importadores de sus importadores; P-BODEGA→D-STOCK era 1-hop pero P-CAJA→D-VENTAS no mostraba más allá). DECISIÓN: (1) FILTRO medido (tope_medido.log): propagan las relaciones de CAMBIO — afecta (qué dato se rompe), implementa (qué módulo lo implementa), valida (qué lo verifica), usa (imports). NO propagan autoriza (ancla: R3 medido, 43/300 nodos solo-ancla) NI deriva (procedencia documental decision→CRIT: 168 aristas A→E; incluirla hincha toda clausura de motor a ~193 nodos y ningún tope de [10, mediana] evita trivializar R5 NI el rechazo R1 — el filtro literal del pliego se midió y NO converge; decisión documentada). (2) TOPE 34 = mediana filtrada del corpus de 80 specs (primer tope ≥ 10 con rechazo 7/80 = 8.8% < 10%): dentro de [10, mediana]; la mitad de las specs con exigencia declaran su clausura COMPLETA (no trivializa: tope 100 descartado porque la mediana es 34). (3) SEMÁNTICA: misma relación de contacto de R13 (el otro extremo de la arista que toca el nodo), BFS determinista por orden lexicográfico — la lista del motor es idéntica en cualquier máquina. (4) La exigencia es ADDITIVA: impacto.nodos (1-hop) sigue; la clave nueva nodos_transitivos cita la clausura hasta el tope; el código PREFLIGHT_IMPACTO_TRANSITIVO_INCOMPLETO aborta si falta. (5) Compatibilidad ADR-033: la clausura CONSULTA el grafo actualizado (dependencies con las 82 usa); no deriva nada nuevo ni cambia al derivador. El registro del diario usa el rol dependiente_transitivo con via clausura_filtrada:total/tope — la respuesta del grafo es evento gobernado (continuación ADR-031 §registro).

## ADR-037 — Enum tipo_arista extendido con 'usa' (migración V9)

**Estado:** accepted · **Fecha:** 2026-11-07 · **Dominio:** arquitectura

**Decisión.** El enum de dependencies.tipo_arista es cerrado (autoriza/implementa/valida/afecta/deriva) y NO incluye 'usa': las 78 aristas de contracts.conexiones (imports AST) que el mecanismo ADR-033 intentaba derivar eran rechazadas por el CHECK y tragadas en silencio por INSERT OR IGNORE (hallazgo F22-H R9: grafo al 58% de su diseño, 0/78 aristas usa). DECISIÓN (opción a, por la puerta): extender el enum con 'usa' como tipo de primera clase — semántica exacta de A usa a B por import; reusar 'implementa' mezcla dos relaciones. SQLite no puede ALTER un CHECK: la migración V9 recrea la tabla (contenido íntegro copiado, guards reconvergados) DENTRO de la transacción del amend, SCHEMA_VERSION 8→9. La reparación re-deriva las 78 aristas ANTES de h1 (entran al GSH). El tipo 'usa' queda reservado al derivador ADR-033: las specs NUNCA escriben aristas usa a mano (un solo escritor).

## ADR-038 — Observabilidad del taller: 3 checks + resume-from-ZIP

**Estado:** accepted · **Fecha:** 2026-11-07 · **Dominio:** arquitectura

**Decisión.** Observabilidad: (OBS-1) el diario deliverables registra cada ZIP entregado (nombre, sha256, GSH declarado, changeset) y validate coteja el taller en ejecución contra el último ZIP registrado — delivered == running; si difiere, ROJO con el detalle. Cierra el hueco del 'ZIP perdido' (F22-B/F/F-G se perdieron al reciclarse el sandbox y nadie pudo verificarlo). (OBS-2) validate recomputa graph_derivations contra su fuente (contracts.conexiones ↔ aristas usa activas; nodos del detalle) — cierra el R14 de F22-H: la confianza ciega en la derivación termina. (OBS-3) el conteo de aristas del diario se verifica POST-commit con SELECT COUNT del grafo, no rowcount por sentencia — cierra el '15 cuando el diseño intentaba 26' (el diario contaba éxitos, no intentos; las fallidas eran invisibles). (resume) tgd_restore.py: resume-from-ZIP verificado (staging → validate → GSH == registrado → reemplazo con backup; aborta si no converge).

## ADR-039 — Gobernanza de tareas y ancla del diario de specs

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Gobernanza de tareas (tabla tasks, gobernada: GSH+ancla+guard) y cierre del gap R.5 de F22-K (ancla diarios.changeset_spec en el manifiesto, NEW-02 y check SPEC-ANCLA). DECISIÓN: (1) tabla tasks con id/fase/objetivo/estado/prioridad/changeset_id/criterio_completitud/evidencia/motivo_salto — GOBERNADA (TABLES): una tarea es estado del taller, no registro en curso; toda transición exige changeset. (2) op task_upsert en la puerta (INSERT nuevo / UPDATE declarado, fail-closed). (3) check TASKS en validate (tgd_tasks_check.py): sin huérfanas, completadas con evidencia, saltos con motivo, horizonte p1>24cs declarado. (4) GATE de fases en la puerta: spec que abre fase N no aplica con tareas p1 de fases anteriores sin cerrar. (5) anclajes.diarios.changeset_spec = hash_tabla completo (como changesets: se inserta por changeset, no prefijo append-only). (6) TECHO contrato 53248→57344B y exports 30→34 (precedente F13/ADR-023 con declaración; la gobernanza no cabe en el techo anterior). No implementa b-3/H2/H5/F23/CS-C/TOTP/auto-mecanismos — quedan como tareas pendientes registradas.

## ADR-049 — Separación core/ejemplo del taller y régimen diario de graph_derivations

**Estado:** accepted · **Fecha:** 2026-11-08 · **Dominio:** arquitectura

**Decisión.** La raíz del taller contiene SOLO el core operativo y sus archivos de gobernanza (anclas NEW-D, pliego del juez, insumos del motor). El material de ejemplo (dominio demo café, herencia agnóstica v11, historia pre-v13) vive en 09_Ejemplos/, conservado como material de onboarding: la regla inmunológica de movimiento es cero referencias del código del motor (grep por archivo, raw en el log de la fase) + no anclado en el pliego del juez + no bajo la carpeta de onboarding + no evidencia viva. La clasificación de tabla es de gobernanza: graph_derivations pasa a TABLAS_DIARIO (régimen de diario: guard total sí, GSH no — registrar la auto-derivación del grafo no invalida el expect_hash de un agente en vuelo). El motor sigue agnóstico: ninguna ruta de ejemplo aparece en el código.

## ADR-051 — Adversarialidad del Motor como Ley (check 51 ADVERSARIAL-VERIFIED)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** La práctica de correr baterías del motor antes de publicar mutaciones es LEY exigible por el gate: (i) cero drift real de contrato sin changeset aplicado que lo declare; (ii) todo changeset post-umbral 319 que aterrice mutación de módulos contratados tiene hallazgo tipo 'test' en audit_findings que lo cite; (iii) su spec persistida trae battery_proof {bateria, log} con log anclado y [CONFORME]. Disparador: drift REAL de contrato (no contract_sync). Exención ADR-051-N01 (medida en sandbox²): specs solo-pattern_upsert (ciclo drift-response del árbitro) no exigen proof — sin ella la ley rompería la reparación del motor (P31); vector residual declarado como deuda. No retroactivo: 48 changesets pre-ley quedan protegidos (medido F22QT11A-P0).

## ADR-052 — Telemetría Coherente: decisión por medición (Nivel 2, memoria)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** La coherencia de los 4 diarios de telemetría se decide POR MEDICIÓN, no por decreto: el cotejo 8/8 sobre el estado real (changesets 320) dio 0 gap — NEW-06 cubre el denominador completo de changeset_outcome desde la adopción V4 (huecos=0, n_usos recalculado=0 desincronizados, veredicto coherente=0 incoherentes) y system_pattern_usage sin fantasmas ni PENDING; jev_evaluations y broker_events son auditoría pura (PDR-041 accepted: 0 lectores de gate) con coherencia interna medida. DECISIÓN: TELEMETRÍA-COHERENTE se registra como patrón Nivel 2 (P-TELEMETRIA-COHERENTE-001) que guía el cotejo; el gate NO se infla con un check 52 redundante. El check será exigible si una re-medición futura demuestra gap real (diarios con lectores de gate o cobertura NEW-06 rota). El dictamen del Evaluador Distinto autorizaba el procedimiento; la medición determinó el Nivel.

## ADR-053 — Perímetro de ancla extendido a las herramientas de auditoría (T.10)

**Estado:** accepted · **Fecha:** 2026-11-09 · **Dominio:** arquitectura

**Decisión.** La deuda T.11 (FASE 2 §3, heredada por FASE 3): NEW-02 no anclaba 06_Herramientas_Auditor — un drift de las herramientas de auditor era invisible al manifiesto. DECISIÓN: el manifiesto firma anclajes.herramientas ({ruta: sha256} de 06_Herramientas_Auditor, .pyc excluido) y NEW-02 lo coteja (HERRAMIENTAS_ANCLA_ROTA / HERRAMIENTAS-SIN-ANCLA). El journal de triggers es anclable PORQUE la anti-cascada de FASE 3 (ley c.5) lo hace idempotente por changeset: re-evaluar lo ya registrado no toca el ancla (medido N-F3-1) — la convergencia entre fases no es coincidencia, es precondición. El ancla VACÍA es legítima en el núcleo hijo y el core limpio ({} == {}, precedente del ancla de evidencia). Junto al ancla: la whitelist NEW-E gana la entrada de tgd_orchestrator.py (precedente F22-Q-T08: citas ADR normativas en cabecera), lo que desbloquea la regeneración del hijo (T.12). Ventana honesta declarada: evaluar un changeset nuevo tras un cierre rompe el ancla hasta la re-publicación — igual que toda evidencia del taller, no una excepción.

## ADR-056 — Separación de linajes: referencia inmutable vs. trabajo

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** arquitectura

**Decisión.** Ley de linajes: EXISTE un linaje de referencia inmutable (padre_t14_congelado: copia byte a byte del T14, 342 eslabones, GSH 6cbfa041…, integridad ok, solo lectura, JAMÁS se muta — contra él se mide toda diferencia de motor) y un linaje de trabajo (padre_v5_2: muta SOLO por la puerta). Fundamento medido F0: de 52 BDs en custodia el linaje 355/222113dc del pliego no existe en ninguna; el congelado sí (3 zips durable). El congelado viaja en cada paquete como referencia verificable.

## ADR-058 — Formaliza la superación histórica del techo (52K→56K→57344)

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** arquitectura

**Decisión.** Formaliza con supersedes/replaced_by lo que la historia ya hizo: el techo de 53248 (ADR-023) fue superado por 57344 en F22-L (ADR-039 §4). Hoy 57344 es el techo vigente y BYTE-idéntico al congelado. Sale del 67/67 accepted: la primera superación real del linaje (T-031).

**Nota de enmienda.** Anotación retrospectiva 2026-11-24 (cierre PARED/PRINCIPLE, #1047): principios PDR-000 tocados — cero cajas negras, evidencia sobre opinión, oposición permanente al constructor. Respeto: la enmienda se somete al gate y a la negativa; esta nota es documental, no una firma.

## ADR-059 — Tronco sucesor: padre_v7 continúa el linaje de trabajo V5.2

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** arquitectura

**Decisión.** El linaje de trabajo pasa de padre_v5_2 (371 eslabones, GSH 3aa9ac45…, VERDE 51/51) a padre_v7 como TRONCO SUCESOR: cadena continua, mismo motor (43/43 byte-idéntico al congelado T14), leyes heredadas (ADR-056 linajes, ADR-057 custodia). El congelado T14 (342, 6cbfa041…) NO se toca: sigue siendo la referencia inmutable contra la que se mide toda diferencia de motor. La historia abortada V5.1 (355/222113dc, irrecuperable) queda preservada como evidencia declarada (T-010): ninguna historia se borra.

## ADR-061 — Tercera clase de linaje: motor_v8, el motor mutable bajo ley

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** arquitectura

**Decisión.** El taller mantiene TRES linajes: congelado (inmutable, patrón de comparación), datos (motor byte-idéntico) y evolución (este taller: el motor muta bajo enmienda previa + contract_sync + delta). Copia de la ley creada en el padre_v8_datos en F1; aquí rige para sus propias entidades de linaje.

## ADR-064 — Proyección completa: 16 vistas canónicas derivadas de la BD

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** arquitectura

**Decisión.** El conjunto canónico pasa de 10 a 16: se añaden nivel4_gobernanza (labels nivel 4: decisiones→criteria→checks), nivel5_linaje (labels nivel 5: los tres linajes y sus hijos), mapa_capacidades (stores+processes por dominio), mapa_deudas (debts por categoría/estado), mapa_patrones (system_patterns por estado), flujo_puerta (ciclo G0→G6 con las tareas V8). Todas derivadas de la BD del linaje — ninguna escrita a mano. La biyección H01 16=16=16 queda exigible; RUTA_CANONICA_DRIFT aborta si generador y frozenset divergen (negativa demostrada). La tabla labels del padre_v8_datos recibe las filas nivel4/5 por la puerta.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-064-1` | El conjunto de vistas publicadas == regenerables == archivos en disco == 16 (biyección H01 con ventana: 16/16) | bloqueante | SELECT COUNT(*) FROM views WHERE ruta LIKE 'vistas/%' OR ruta LIKE '../03_%' |
| `CRIT-064-1-V2` | las vistas publicadas cubren al menos las 16 canonicas | bloqueante | SELECT CASE WHEN COUNT(DISTINCT ruta) >= 16 THEN 0 ELSE 1 END FROM views |
| `CRIT-064-2` | Los 6 MMD nuevos existen y se derivan por código del contenido de la BD (labels/debts/patterns/tasks), no texto fijo | advertencia | SELECT COUNT(*) FROM graph_derivations |
| `CRIT-064-2-V2` | las 6 MMD nuevas existen en graph_derivations (>=6) | bloqueante | SELECT CASE WHEN COUNT(*) >= 6 THEN 0 ELSE 1 END FROM graph_derivations |

## ADR-065 — Conectores JEV/broker: techo con decisión del Propietario

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** arquitectura

**Decisión.** Los diarios JEV (jev_evaluations) y broker_events siguen con 0 lectores de gate. Conectarlos es decisión del Propietario, no del agente: se declara TECHO con condición de cierre (enmienda del Propietario autorizando el conector + el gate que los lea). Mientras tanto, su existencia se audita (conteos publicados en el informe) y no se amnistía.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-065-1` | jev_evaluations y broker_events conservan sus conteos publicados en el informe con ventana (7 y 8 filas heredadas); 0 lectores declarado como techo con condición de cierre del Propietario | advertencia | SELECT COUNT(*) FROM jev_evaluations |
| `CRIT-065-1-V2` | jev_evaluations conserva su conteo publicado (>=13) | bloqueante | SELECT CASE WHEN COUNT(*) >= 13 THEN 0 ELSE 1 END FROM jev_evaluations |

## ADR-066 — Hash AST del árbitro y proof ligado al estado

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** arquitectura

**Decisión.** (1) El hash_codigo de cada contrato pasa de file_sha256 a ast_sha256 (dump normalizado sin líneas/columnas): editar un comentario o docstring ya no marca CONTRACT_DRIFT; el churn del árbitro medido (56/342 = 16,4%) se cierra. (2) battery_proof viaja con gsh == state_hash_before del changeset que autoriza: un proof de otro estado queda fuera de ancla y se rechaza.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-066-1` | extraer_contrato usa ast_sha256 (AST normalizado) — un cambio de solo comentarios no produce CONTRACT_DRIFT (medido con spec de prueba) | advertencia | SELECT COUNT(*) FROM contracts WHERE hash_codigo LIKE '%' |
| `CRIT-066-1-V2` | hash_codigo de todo contrato es no vacio (AST re-anclado) | bloqueante | SELECT COUNT(*) FROM contracts WHERE hash_codigo IS NULL OR TRIM(hash_codigo)='' |
| `CRIT-066-2` | Toda battery_proof de spec con impacto de motor lleva gsh == state_hash_before del changeset que autoriza | advertencia | SELECT COUNT(*) FROM criteria WHERE decision_id='ADR-066' |

## ADR-068 — Frontera identidad/acceso: canon() POSIX para la BD, disco() nativo para el filesystem

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** arquitectura

**Decisión.** Identidad es lo que el sistema RECUERDA; acceso es cómo ALCANZA. La identidad (claves de contratos, dependencias, entidades, vistas, entregables, metadatos) va siempre en POSIX — invariante al SO; el acceso toca el disco con el separador nativo. Hardcodear es colapsar identidad y acceso en una sola constante. La clave primaria de contratos nace hoy de la ruta relativa con separador del SO sobre rutas construidas con el join nativo → en Windows la clave lleva backslash: el sync inserta 43 + retira 43 = 86 defectos y el GSH cambia sin cambiar código. Windows no rompió nada: reveló que la identidad ya estaba contaminada por el SO. El arreglo es una frontera, no un parche: canon()/disco() en un solo lugar (módulo común) y toda la superficie de clave pasa por canon(). El join nativo solo para tocar disco; jamás para una clave que entra a la BD. Resolución de rutas en runtime: env explícita → relativo a __file__ → raíz del taller → NO_VERIFICADO con la ruta buscada; jamás ROJO por ruta de otro SO; jamás fabricar el archivo que un check busca.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-068-1` | ninguna clave de tabla gobernada (contracts.ruta_archivo, dependencies.origen/destino, entities.id, views.ruta, deliverables.nombre, ssot_meta con ruta) contiene el separador nativo del SO: toda clave pasa por canon() → POSIX | bloqueante | SELECT de claves con LIKE '%\%' en las tablas gobernadas + revisión de los upserts: la clave nace de canon(), no de os.path.join |
| `CRIT-068-2` | el mismo taller extraído en Linux y Windows produce el mismo GSH, contracts = 43 (no 86) y dependencies sin namespace partido: la identidad no depende del SO donde se ejecuta | V2: contracts y dependencies se comparan por digest derivado; mismo paquete, mismo GSH y validate VERDE en Windows y WSL. | bloqueante | prueba cruzada: extraer en ambos SO → tgd_validate VERDE con GSH idéntico → SELECT COUNT(*) contracts = 43 en ambos |
| `CRIT-068-3` | toda resolución de ruta en runtime sigue el orden env explícita → __file__ → raíz del taller → NO_VERIFICADO con la ruta buscada; ninguna verificación falla ROJO por una ruta de otro SO ni fabrica el archivo que busca | bloqueante | revisión de las funciones de resolución + corrida con TGD_RAIZ inexistente: salida NO_VERIFICADO con la ruta, exit ≠ 0 sin ROJO falso |

## ADR-069 — Check 54 · ANTI-HARDCODEO por AST: 12 clases medidas, no grep ciego (ADR-042)

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** arquitectura

**Decisión.** Cada clase de hardcoding es un patrón AST reconocible; un check que reconoce el patrón atrapa todos los casos presentes y futuros de esa clase, en vez de depender de que un humano note cada instancia tres versiones después. 12 clases medidas en el código vivo del motor: H1 ruta absoluta POSIX (1 caso: la máquina de la IA en el módulo de diagnóstico), H2 ruta Windows absoluta, H3 separador nativo que fluye a clave de tabla gobernada (3 flujos en el escáner de contratos), H4 backslash en literal-ruta, H5 open() relativo sin ancla, H6 open() de texto sin encoding (6), H7 dominio específico en el core, H8 SO sin rama alternativa, H9 comando POSIX-only sin guarda, H10 constante donde hay binding, H11 ruta fuera del taller (1: la misma H1), H12 credencial hex64 literal. Historia exenta por ley (ejemplos y evidencia de correcciones, specs del diario y comandos de hallazgos → inventario, no defecto). Whitelist declarada en el SSoT con motivo, no hardcodeada. Umbral con grandfathering medido y ventana en la salida («N constantes examinadas desde #X · M exentas con motivo»). Check complementario EVIDENCIA-FABRICADA: artefacto creado fuera de la puerta para satisfacer un check → ROJO; crear el estado del hijo dummy que el check de hijo busca debe cazarse — un check que se satisface creando su propio insumo no verifica nada.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-069-1` | el check 54 examina por AST las 12 clases H1-H12 sobre el código vivo del motor y devuelve hallazgo con archivo, línea y valor; grep ciego está prohibido como detector Ampliado por B7 (2026-12-11): universo automatico sobre todo archivo fuente vivo (.py por AST en motor+herramientas, .mjs/.js por examen textual H1/H2/H9 en 10_Frontend), sin tope fijo; historia e instalador-fotos inventariados exentos por ley. | bloqueante | correr el check 54 sobre el motor: hallazgos con línea exacta; inyectar un defecto de cada clase en copia sandbox y verificar que lo caza (12 negativas armadas) |
| `CRIT-069-2` | historia exenta por ley: 09_Ejemplos/, 04_Evidencia_Correcciones/, changeset_spec.spec_json y audit_findings.comando se listan como inventario, no como defectos; toda whitelist declara motivo y vive en el SSoT, no en el código | bloqueante | correr el check con la exención activa: los archivos de historia aparecen como inventario contado con ventana, no como ROJO |
| `CRIT-069-3` | el check EVIDENCIA-FABRICADA marca ROJO cuando un artefacto de evidencia se crea fuera de la puerta para satisfacer un check (negativa armada: crear hijo_estado.json dummy y verificar caza) | bloqueante | negativa armada en sandbox²: crear el dummy → check ROJO nombrando el archivo y el check que lo buscaba |
| `CRIT-069-4` | la salida del check declara ventana: constantes examinadas N desde eslabón #X, exentas M con motivo — un conteo sin ventana es NO_VERIFICADO | bloqueante | inspección de la salida del check: números con numerador/denominador y origen |
| `CRIT-069-5` | el detector 54 cubre H9 sha256sum y H3 la sentencia de borrado; sobre el pre-#557 da 2 bloqueantes y sobre el vivo 0 (cobertura, no severidad) | bloqueante | estado/T3_POST_FIX.json + 04_Evidencia_Correcciones/BATTERY_O12.log |
| `CRIT-083-1` | las funciones del ecosistema (unificar/cierre) viven en 06_Herramientas_Auditor, no en el motor contratado | bloqueante | sql:SELECT COUNT(*) FROM contracts WHERE ruta_archivo LIKE '%tgd_unificar%' OR ruta_archivo LIKE '%tgd_cierre%' = 0 y glob 06_Herramientas_Auditor/tgd_unificar_vistas.py = 1 |
| `CRIT-083-2` | OBS-1 rechaza sha256 placeholder (hex-64) en deliverables | bloqueante | sql:SELECT COUNT(*) FROM deliverables WHERE sha256 NOT GLOB '[0-9a-f]*' OR sha256 LIKE 'PENDIENTE%' = 0 y la negativa demostrada en el log de batería (sha='PENDIENTE' → ROJO) |
| `CRIT-083-4` | la historia se cuenta como inventario exento del check 54 (≥1 archivo de 09_Ejemplos/04_Evidencia en la ventana) | advertencia | salida del check 54 contiene 'de historia exentos por ley' con número > 0; negativa: ventana solo MOTOR → 0 exentos y el cotejo ROJO |

## ADR-070 — VISTA_PROGRESO: observación de progreso del taller en cada cierre (función pura de la BD)

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** arquitectura

**Decisión.** El progreso del taller es un dato derivable, no una opinión: la vista lo re-deriva del diario con SELECT ro (RI-8: la memoria consulta, nunca ejecuta) — trayectoria por fase (eslabones del diario anclados a tareas), cobertura criteria→ADR, ruido de cadena (defect_log ROJO/(ROJO+VERDE) con ventana del histórico), automatización (checks deterministas vs hallazgos manuales). Se ejecuta en cada cierre de fase/sesión y el snapshot ESTADO_PROGRESO viaja en el paquete para continuidad entre sesiones. Toda métrica declara ventana (numerador/denominador, origen del conteo). Identidad POSIX por ley (canon) — portable. Resolución de la BD: env → __file__ → NO_VERIFICADO con la ruta buscada (jamás ROJO por ruta). El snapshot no reemplaza al GSH firmado: es observación, no estado.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-070-1` | la VISTA_PROGRESO re-deriva toda métrica desde el diario con SELECT ro y declara ventana en cada una (trayectoria, cobertura, ruido, automatización): copiar números de un informe anterior es ROJO | bloqueante | correr la vista y comparar cada número contra SELECT directo: coincidencia exacta |
| `CRIT-070-2` | la vista se ejecuta al cierre de cada fase/sesión y su snapshot ESTADO_PROGRESO viaja en el paquete para continuidad entre sesiones (incluye GSH, trayectoria por fase, criterios, ruido, sagas V) | bloqueante | verificar la presencia del snapshot en el paquete y su correspondencia con la BD extraída |
| `CRIT-070-3` | la vista es portable por ley: rutas POSIX (canon), sin H1/H2 en su propio código, y resuelve la BD por env → __file__ → NO_VERIFICADO (jamás ROJO por ruta de otro SO) | bloqueante | barrido AST de la vista misma (H1/H2 = 0) + corrida con TGD_RAIZ inexistente → NO_VERIFICADO |
| `CRIT-083-6` | nid_mermaid() en declaración+arista+class: 0 nodos fantasma en los flowcharts | advertencia | nivel0.mmd: ids declarados == ids en aristas (4=4) y 'D-STOCK' crudo ausente; negativa: declaración con id crudo → declarado≠aristas → ROJO |

## ADR-121 — T10/T12: C03 y C19 COMPLETA con denominador; C09 bloqueada por duplicacion

**Estado:** accepted · **Fecha:** 2026-11-18 · **Dominio:** arquitectura

**Decisión.** T10/T12: C03 (ataques con medicion de suficiencia) y C19 (memoria de proyecto) se declaran COMPLETA con denominador: C03 5/12 criterios EJECUTADO y C19 11/18. CAP-02 exige >=1 criterio EJECUTADO; los no ejecutados NO se amnistian: quedan declarados en ventana/motivo como cobertura adversarial adicional y, en C03, la suficiencia JEV real sigue externa (C05). Precedente: C12 COMPLETA con 1/4 (ADR-114). T11 C09 NO se declara COMPLETA: su estado es DUPLICADA y el grafo tiene ciclo C09<->C20 (depende_de en ambos sentidos); requiere decision de deduplicacion, no una ejecucion de criterios. Regla nueva CRIT-034-2: toda capacidad COMPLETA declara criterios_EJECUTADO/total y sus no ejecutados.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-034-2` | toda capacidad COMPLETA declara criterios_EJECUTADO/total y nombra sus no ejecutados; CAP-02 exige >=1 EJECUTADO y ninguna capacidada COMPLETA oculta cobertura parcial | bloqueante | CAPACIDADES_C03_C19_COMPLETA.json + PROOF_611_CAPS.log + tgd_capability_check CAP-02 |

## ADR-122 — T3: H9 por propiedad AST; lista negra retirada

**Estado:** accepted · **Fecha:** 2026-11-18 · **Dominio:** arquitectura

**Decisión.** T3: H9 deja de ser una lista de 6 nombres POSIX (grep/sed/chmod/tee/find/sha256sum) y pasa a PROPIEDAD AST: todo subprocess/os.system con programa LITERAL externo (no Python) exige una guarda de plataforma (sys.platform/os.name/platform.system); los comandos dinamicos se declaran NO CONCLUYENTES. La propiedad encontro una violacion real que la lista no veia: 06_Herramientas_Auditor/tgd_scanner_contexto.py ejecutaba ['ps','aux'] sin guarda; se corrige con if sys.platform != 'win32'. Negativa armada: literal sin guarda -> H9; con guarda, sys.executable y comando dinamico -> 0. Cierra H9-LISTA-NEGRA.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-034-3` | H9 es propiedad: cualquier programa literal externo en subprocess/os.system sin guarda de plataforma es bloqueante; la lista de nombres no se usa; los comandos dinamicos se declaran no concluyentes | bloqueante | PROOF_612_H9.log (4 casos + motor) + tgd_check_54 |

## ADR-129 — D3/D4: C04 1/1 COMPLETA y 14 destinos del pool

**Estado:** accepted · **Fecha:** 2026-11-19 · **Dominio:** arquitectura

**Decisión.** D3/D4: C04 (plan adaptativo) se cierra con 1/1 criterio EJECUTADO (CRIT-034-5, runner F0-F6) y deja de ser PARCIAL con 0 criterios. Los 14 criterios propuestos sin capacidad se asignan por la puerta: C11 5 (AGENTS + CRIT-083-6), C08 6 (F12/F13/EMPTY_STORE/CRIT-066-1), C02 2 (EVIDENCE_CURATION_BIAS/SCOPE_LIMITS), C12 1 (ENTREGA-AUTOCERT-C5). El pool propuesto queda 46/46 ligado; ninguna capacidad se declara COMPLETA por el minimo. | deriva de ADR-128 (arista auto)

## ADR-131 — C05: guard JEV + eje de criterios ejecutados; CRIT-065-1 medido

**Estado:** accepted · **Fecha:** 2026-11-19 · **Dominio:** arquitectura

**Decisión.** C05: F12-JEV-GUARD-TOTAL ejecutado (INSERT crudo en jev_evaluations aborta con tgd_tx_valid; 13 filas escritas por el motor) y JEV_EJE_CRITERIOS ejecutado (la pregunta tipo score fija criteria[0]=benigna y [1]=peligrosa; la instruccion declara que el eje es el ORDEN). CRIT-065-1 NO se marca: jev=13 coincide con el resumen, pero broker_events=8 no tiene conteo publicado; falta el informe. C05 queda 8/9, no COMPLETA. | deriva de ADR-130 (arista auto)

## ADR-132 — C05 COMPLETA 9/9: conteos re-cotejados y techo externo declarado

**Estado:** accepted · **Fecha:** 2026-11-19 · **Dominio:** arquitectura

**Decisión.** C05 COMPLETA 9/9: CRIT-065-1 se ejecuta re-cotejando el informe historico C1_7_FORMAS (7 y 8 filas heredadas) contra el vivo (jev 13>=7, broker 8=8) y PDR-041 (0 lectores). Los 9 criterios internos quedan EJECUTADO; el endpoint real 401/403 queda como techo externo declarado con razon+ventana+precedente A13-N06 (decision del Propietario 2026-11-19). C05 pasa a COMPLETA 9/9; el techo externo no se cuenta como criterio interno. | deriva de ADR-131 (arista auto)

## ADR-134 — Fanout 9 acotado al validador orquestador

**Estado:** accepted · **Fecha:** 2026-11-19 · **Dominio:** arquitectura

**Decisión.** El check 62 anade una conexion a tgd_validate (9) y el contrato global limita 8. Se declara una excepcion ACOTADA por archivo: tgd_validate.py limite_fanout=9; el global sigue 8 y tgd_preflight queda 7/8. Precedente: tgd_amend size 61440 (ADR-058). PROOF_628_FANOUT.log: 9/9, preflight 7/8, amend 61440.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-034-10` | el fanout 9 es una excepcion por archivo del validador; el limite global sigue 8 y el resto de modulos no sube | bloqueante | PROOF_628_FANOUT.log |

## ADR-135 — Seed de capacidades no revierte estados ejecutados (C05 reparada)

**Estado:** accepted · **Fecha:** 2026-11-19 · **Dominio:** arquitectura

**Decisión.** #628 re-sembro C05 desde CRITERIOS_ADV y lo devolvio a PARCIAL: el seed no reflejaba los estados vigentes (CRIT-065-1 ejecutado en #626). Se repara con un seed propio que re-siembra C05 COMPLETA 9/9 y los 9 estados EJECUTADO + CRIT-034-11. Regla: todo capability_upsert re-siembra el estado vigente de los criterios que toca; un seed no revierte lo ejecutado. | deriva de ADR-134 (arista auto)

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-034-11` | todo capability_upsert re-siembra el estado vigente de sus criterios; el seed no revierte un EJECUTADO ni un COMPLETA ya declarado | bloqueante | PROOF_629_C05_SEED.log + C05 9/9 post-amend |

## ADR-137 — Guard de no-downgrade de capacidad y C05 restaurada

**Estado:** accepted · **Fecha:** 2026-11-19 · **Dominio:** arquitectura

**Decisión.** #630 revirtio C05 a PARCIAL porque CRITERIOS_ADV tenia la fila vieja. Se corrigen las dos cosas: (a) el registro aborta CAPACITY_DOWNGRADE_SIN_ADR si un seed intenta pasar una capacidad COMPLETA a otro estado; (b) CRITERIOS_ADV se actualiza a C05 COMPLETA 9/9 y se re-aplica por la puerta. C05 vuelve a COMPLETA 9/9; el guard impide la clase. CRIT-034-13. | deriva de ADR-136 (arista auto)

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-034-13` | una capacidad COMPLETA no puede degradarse por capability_upsert; el intento aborta CAPACITY_DOWNGRADE_SIN_ADR y exige ADR | bloqueante | PROOF_631_GUARD.log (3 casos) + C05 9/9 |

## ADR-216 — Contrato de persistencia sustituible

**Estado:** accepted · **Fecha:** 2026-11-22 · **Dominio:** arquitectura

**Decisión.** El frente de desacoplamiento se abre por decisión. Primera unidad: un contrato de persistencia con dos proveedoras reales (filesystem y memoria). Un consumidor sin tecnología importada funcionó igual con ambas en copia. No se afirma迁移 completa: los módulos actuales siguen importando sqlite3.

## ADR-217 — Primer consumidor desacoplado de la persistencia

**Estado:** accepted · **Fecha:** 2026-11-22 · **Dominio:** arquitectura

**Decisión.** Se migró el consumidor de menor radio medido (0 importadores internos y 0 externos) al contrato. Mismo GSH con dos proveedoras. El criterio del frente se precisó: 0 imports en consumidores, 1 permitido en el adaptador.

## ADR-218 — Unidad 3 del frente con corrección de proveedor

**Estado:** accepted · **Fecha:** 2026-11-22 · **Dominio:** arquitectura

**Decisión.** La migración reveló que el proveedor filesystem anteponía URI también en escritura; se separó la rama readonly de la de escritura. El consumidor elegido por radio medido pasó a usar el contrato y terminó su corrida VERDE en copia. Radio: 25 → 24 consumidores con tecnología directa.

## ADR-219 — Unidad 4 con horizontales clasificados

**Estado:** accepted · **Fecha:** 2026-11-22 · **Dominio:** arquitectura

**Decisión.** Las 13 coincidencias de broker eran guards y plantillas, no importes reales. Con medición doble corregida se eligió el consumidor con CLI completa y su corrida terminó VERDE en copia. Radio: 24 → 23.

## ADR-220 — Frente de adaptadores cerrado 6/6

**Estado:** accepted · **Fecha:** 2026-11-22 · **Dominio:** arquitectura

**Decisión.** Los dos consumidores restantes no ten?an connect directo pero si tipos de excepcion de la tecnologia. El contrato los re-exporta confinados. Radio final: 21 consumidores, 1 adaptador, sustitucion real probada.

## ADR-223 — Guard portable a núcleos limpios

**Estado:** accepted · **Fecha:** 2026-11-23 · **Dominio:** arquitectura

**Decisión.** El paquete abortó porque el núcleo limpio no tenía ADAPTER_MIGRADOS. Los generadores de núcleos siembran ahora la misma semilla leída del vivo. La ausencia de un módulo sólo es regresión si ese módulo tiene contrato: los núcleos que no lo entregan no enrojan. Las 3 negativas siguen vivas.

## ADR-AGENTS-NUCLEO-1727 — AGENTS-NUCLEO cableado al validador

**Estado:** accepted · **Fecha:** 2026-12-01 · **Dominio:** arquitectura

**Decisión.** El check AGENTS-NUCLEO (sha256 del bloque invariante == ancla en ssot_meta) se registra en tgd_validate.CHECKS. Antes solo lo ejecutaba tgd_agents_card.py --check nucleo.

## ADR-AMEND-GUARD-1580 — Amend: guardia ssot_meta con fallback

**Estado:** accepted · **Fecha:** 2026-12-01 · **Dominio:** arquitectura

**Decisión.** La guardia del amend coteja ssot_meta cuando existe; si no existe (sandbox sin ssot_meta), cae al CHECKPOINT_VERAZ. Restaura la prueba P24.10 sin perder el race fix.

## ADR-AMEND-GUARD2-1593 — Amend: SPEC_SIN_EXPECT_HASH restaurado

**Estado:** accepted · **Fecha:** 2026-12-01 · **Dominio:** arquitectura

**Decisión.** La guardia del amend rechaza la spec sin expect_hash incluso si ssot_meta y CHECKPOINT_VERAZ no estan disponibles (sandbox sin estado).

## ADR-ARBITER-FIX-1394 — Arbitro de patrones: guarda de no-regeneracion

**Estado:** accepted · **Fecha:** 2026-11-30 · **Dominio:** arquitectura

**Decisión.** El amend no inserta una pattern_proposal de variante si ya existe una aceptada con el mismo patron_id. Esto rompe el bucle infinito de changesets (120 en el ciclo 220) y permite que el arbitro drene las 110 pendientes.

## ADR-ARBITER-ORDER-1411 — Arbiter: marca antes del amend

**Estado:** accepted · **Fecha:** 2026-11-30 · **Dominio:** arquitectura

**Decisión.** El arbitro marca la propuesta como aceptada antes de aplicar el pattern_upsert; la guarda del amend consulta las aceptadas y no regenera la misma variante.

## ADR-ATAQUES-REG-1658 — Ataques D1/S1/C5b con registro

**Estado:** accepted · **Fecha:** 2026-12-01 · **Dominio:** arquitectura

**Decisión.** La copia de los ataques D1/S1/C5b incluye registro/VERIFICACIONES.jsonl para que el validate emita veredicto y el paquete cierre.

## ADR-C09-RETIRO-180 — Retiro C09 por dedup C09?C20

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** C20 es el superviviente; C09 se retira por duplicidad 15/15 y absorci?n de sus 4 criterios ?nicos. Decisi?n del Propietario.

## ADR-CACHE-1205 — Cach? determinista y consumidor real

**Estado:** accepted · **Fecha:** 2026-11-27 · **Dominio:** arquitectura

**Decisión.** La clave se deriva de partici?n, herramienta, consulta, par?metros y versiones; el contexto de vigencia es metadata invalidable. cache_entries/cache_access son diario gobernado y tgd_testsel consume la selecci?n real de bater?a.

## ADR-CAP-CHECKS-1726 — Checks del registro de capacidades

**Estado:** accepted · **Fecha:** 2026-12-01 · **Dominio:** arquitectura

**Decisión.** El registro de capacidades gana 4 checks de integridad: CAP-CHECKS (check_code declarado), CAP-DAG (extremos de aristas), CAP-OPS (ops en el registro tipado), CAP-MODULES (rutas existentes).

## ADR-CAP-GUARD-1725 — Registro de capacidades gobernado

**Estado:** accepted · **Fecha:** 2026-12-01 · **Dominio:** arquitectura

**Decisión.** Las 7 tablas del registro de capacidades (capabilities, capability_criteria, capability_modules, capability_ops, capability_checks, capability_edges, capability_coverage) entran a TABLES: guard de escritura, dump canonico y GSH. Antes tenian 0 triggers y eran mutables por SQL directo sin TX_OWNER.

## ADR-CHECKPOINT-BLOCKS-1244 — Bloques append-only para diarios y evidencia viva

**Estado:** accepted · **Fecha:** 2026-11-28 · **Dominio:** arquitectura

**Decisión.** Se autoriza schema v15 con checkpoint_blocks, checkpoint_coverage y checkpoint_artifacts. Toda escritura nueva debe quedar cubierta por un bloque can?nico firmado HMAC; los diarios siguen fuera del GSH. La evidencia se congela antes de publicar y se resuelve por hash/finding. No se compacta ni borra historia. La custodia externa, retenci?n, legal hold y no-repudio siguen siendo decisiones externas pendientes.

## ADR-CHECKPOINT-CORE-V15 — Integración CORE real de checkpoints v15

**Estado:** accepted · **Fecha:** 2026-11-30 · **Dominio:** arquitectura

**Decisión.** Integra el CORE real de bloques HMAC, cobertura y artefactos; backfill sólo 69 sesiones derivables del CONTROL y 17 legacy explícitas. Declara excepción F13 de exports para el módulo canónico único. Custodia externa sigue reservada.

## ADR-CHECKPOINTS-NUCLEO-1651 — Checkpoints: NO_APLICA en nucleo limpio

**Estado:** accepted · **Fecha:** 2026-12-01 · **Dominio:** arquitectura

**Decisión.** El check CHECKPOINTS retorna NO_APLICA si no existe checkpoint_blocks: el nucleo limpio no tiene checkpoints y el paquete no debe abortar por ello.

## ADR-CICLO-177 — ADR-CICLO-177

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** TREN_177 y evidencia base

## ADR-CICLO-178 — ADR-CICLO-178

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** dedup C09/C20: diseño y absorción de 4 criterios únicos

## ADR-CICLO-179 — ADR-CICLO-179

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** F13-TECHO-52K-NOTA ejecutado con fixture

## ADR-D5-ORDEN-1215 — Orden D5 antes del ancla de evidencia

**Estado:** accepted · **Fecha:** 2026-11-27 · **Dominio:** arquitectura

**Decisión.** D5_EVIDENCIA y D5_ROOT se generan antes de inventariar la evidencia estable; as? el manifiesto firma la ra?z y los archivos que la respaldan.

## ADR-ENLACES-140 — ADR-ENLACES-140

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** Enlazar los 11 criterios ejecutados a capacidades para bajar el cuello de interconexión.

## ADR-ENLACES-155 — ADR-ENLACES-155

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** Los 11 techos quedan visibles en el sentido criterio→capacidad; no se cuentan como EJECUTADO.

## ADR-EVAL3-001 — EVAL3: acreditacion de criterios por positiva + negativa ROJA + ausencia

**Estado:** accepted · **Fecha:** 2026-12-02 · **Dominio:** arquitectura

**Decisión.** Ningun criterio de dominio se acredita con el solo cotejo positivo. EVAL3 ejecuta tres lados declarados en el descriptor: positiva (cotejo==esperado y cobertura>0), negativa (mutacion declarada que produce ROJA observada dentro de SAVEPOINT) y ausencia (con universo 0 el criterio no se acredita). La op criteria_evidence_upsert consume el seed de M3, rehashea m3_cotejos.json y exige el lado observado antes de marcar EJECUTADO.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `EVAL3-AUSENCIA` | EVAL3 vacia las tablas de ingesta y exige universo 0 con 0 violaciones: sin universo el criterio NO se acredita (anti-vacuidad) | bloqueante | tgd_criteria_runner.py EVAL3 ausencia · m3_cotejos.json: universo 0, acreditable false |
| `EVAL3-NEGATIVA` | EVAL3 aplica la mutacion declarada dentro de SAVEPOINT y exige ROJA observada (violaciones >= esperado_min) antes de acreditar | bloqueante | tgd_criteria_runner.py EVAL3 negativa · m3_cotejos.json: R-MIN-01 mutacion -> 1 violacion ROJA; fixture sin ROJA -> REFUTADO |
| `EVAL3-POSITIVA` | EVAL3 ejecuta el lado positivo de cada regla del descriptor sobre la ingesta y solo acredita con cobertura >= universo_minimo | bloqueante | tgd_criteria_runner.py EVAL3 positiva · m3_cotejos.json: 3/3 reglas, universo 3/3, 0 violaciones |

## ADR-EXCEPTIONS-LIFECYCLE-1659 — Excepciones: ciclo de vida con supersede

**Estado:** accepted · **Fecha:** 2026-12-01 · **Dominio:** arquitectura

**Decisión.** Una excepcion no se reescribe: se sustituye por id nuevo con supersedes, y la anterior pasa a superseded en la misma transaccion solo si la sustituta esta activa, vigente, con revisor distinto y supersedes reciproco. El centinela se resuelve por alcance __TECHO_ENFORCEMENT__, no por id literal.

## ADR-F13-PREFLIGHT-183 — Excepci?n m?nima F13 preflight

**Estado:** accepted · **Fecha:** 2026-11-25 · **Dominio:** arquitectura

**Decisión.** tgd_preflight 58091B > 57344B por escanear tgd_delivery. Excepci?n m?nima 59392B (+747B), precedente tgd_amend 61440; sin cambio de l?gica; revisar al pr?ximo motor.

## ADR-FINAL-143 — ADR-FINAL-143

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** Auditoría final: 270/285 leyes, 274/285 interconexión, MURO de 15.

## ADR-FINAL-165 — ADR-FINAL-165

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** Interconexión completa; N6 sigue 0 hasta dominio real absorbido.

## ADR-FRONTEND-233 — Frontend local gobernado: proyecciÃ³n read-only, intake y registro aditivo (H-P0..H-P8)

**Estado:** accepted · **Fecha:** 2026-12-04 · **Dominio:** arquitectura

**Decisión.** El frontend TGD es una superficie local de auditorÃ­a, no una vista decorativa. Se declara: (1) puertos propios 7431/7433 (padre) y 7432/7434 (hijo), en 127.0.0.1, verificados libres antes de abrir y nunca 3000/5173/8080/8000; (2) la BD gobernada se abre readOnly + query_only; la UI y el gateway no escriben; cualquier POST de mutaciÃ³n responde 405 READONLY_MUTACION_RECHAZADA; (3) intake y registro aditivo producen PROPUESTAS en estado/PROPUESTAS_FRONTEND, fuera del SSoT, que solo entran por preflight -> amend --expect-hash; (4) toda herramienta/skill/MCP/plugin/CLI exige contrato (pin o sha256), negativa y ADR accepted; sin eso la propuesta se rechaza con SUPPLY_CHAIN_*; (5) el frontend es agnÃ³stico al dominio: lee entidades, procesos, flujos y decisiones de la BD y se instala con el hijo; (6) cada nÃºmero se muestra con su check y su artefacto; sin check no se muestra; (7) presupuesto de calidad medido: LCP < 2500 ms, INP < 200 ms, CLS < 0.1, contraste >= 4.5, placeholders = 0, fps mediano >= 30; si falla, la implementaciÃ³n se rechaza; (8) sin dependencias npm: Node 24 nativo, Canvas y SVG. LÃ­mite declarado: el contract_scan del motor es AST de Python; el gateway/checker Node se compensa con tools/check.mjs y la absorciÃ³n como capability_declare queda diferida con deuda explÃ­cita.

## ADR-GATE-DOUBLE-1216 — Doble de coherencia independiente del gate

**Estado:** accepted · **Fecha:** 2026-11-27 · **Dominio:** arquitectura

**Decisión.** El gate se contrasta con un doble de coherencia independiente: inventario AST de los checks declarados, parsing propio de los resultados, recuento y veredicto propios. El runner no cierra el ciclo si el doble no coincide con validate o si su GSH diverge. No es un segundo reducer sobre los booleanos del gate: lee la salida y el inventario por separado.

## ADR-GRAFO-158 — ADR-GRAFO-158

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** Los techos enlazados quedan gobernados por PDR-000; los extremos del grafo son decisiones declaradas.

## ADR-H25-REFUTADO-1235 — H25 refutado: el Buscador no usa exploraci?n aleatoria

**Estado:** accepted · **Fecha:** 2026-11-28 · **Dominio:** arquitectura

**Decisión.** La deuda H25 describ?a un piso epsilon con random.Random(semilla=prior+id). El AST vivo del motor no importa random ni llama Random/random; modo_pre ordena por peso bayesiano, frecuencia e id, sin rama de exploraci?n. La deuda se cierra por refutaci?n/supersede. Esto no cierra H15/H21/H23 ni sustituye HSM/KMS.

## ADR-HA-1 — Adaptadores de reloj de proceso independientes del harness (H-A1..H-A6)

**Estado:** accepted · **Fecha:** 2026-12-04 · **Dominio:** arquitectura

**Decisión.** El reloj de proceso lee firmas de trabajo y rutas de log desde 10_Frontend/adapters.json; el harness detectado elige su adaptador y uno desconocido cae a genérico con confianza baja. Un proceso cuenta como trabajo solo si tiene token de tarea y es intérprete/runner, excluyendo al propio gateway y su cadena de ancestros. Zombie sin delta de CPU no cuenta. Ninguna firma puede vivir fuera del registro.

## ADR-HA-2 — Absorción supply-chain del skill Diagram Design para autoría editorial de diagramas

**Estado:** accepted · **Fecha:** 2026-12-04 · **Dominio:** arquitectura

**Decisión.** Se absorbe un subconjunto verificado de cathrynlavery/diagram-design en commit 8a6398c954b61fd98e0a7cfbd4f384ec10e1b7d6, licencia MIT, con sha256 por archivo y negativa de red/sombras. Es capacidad de autoría de HTML+SVG estático; el flujo en vivo se dibuja con ui/diagram.mjs. Sin descargas en caliente ni fuentes remotas.

## ADR-HI-1 — Estabilizador de arranque: handoff y presupuesto de contexto como capability gobernada

**Estado:** accepted · **Fecha:** 2026-12-05 · **Dominio:** arquitectura

**Decisión.** El estabilizador lee AGENTS.md, el handoff vigente y harness.config.json; alerta HANDOFF_AUSENTE / PRESUPUESTO_EXCEDIDO y desaparece al corregir. Es read-only, no instala nada y no escribe en la BD. Su negativa exige que la alerta desaparezca al crear el handoff o subir el presupuesto.

## ADR-HQ-ACCIONES-HISTORIAL — Historial de acciones por boton en estado/ (ts, accion, rc, duracion)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Los botones ejecutaban scripts invisibles: no quedaba registro de quien ejecuto que ni con que resultado. Este slice appende una linea JSON por accion a estado/HQ_234/ACCIONES_HISTORIAL.jsonl (validar/proceso/limpiar/regen al terminar; paquete al lanzarse y al cerrar con su rc real -2 si fue cancelado; cancelar al pedirse), expone historial_ultimo en /api/actions/estado y la lista completa en /api/actions/historial. El panel de la Vista Motor muestra la ultima accion registrada al abrirse. El historial vive en estado/ como el outbox: evidencia operativa, no SSoT.

## ADR-HQ-ACCIONES-SCRIPT — Botones de mantenimiento por script en la Vista Motor (validar, cotejo, limpiar, regenerar, paquete)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La auditoria por modulo encontro lo que faltaba: ninguna vista podia actualizarse sola ni ejecutar un mantenimiento sin pedirlo por chat (regenerar vistas, validar, cotejar, limpiar el sandbox o empaquetar). Este slice agrega el runner whitelist del gateway (/api/actions/*): comandos fijos sin input del usuario y sin SQL - validar con --sin-diario, proceso+cotejo, limpiar copias >=1d, regen (501 honesto donde el script no existe, p. ej. un hijo) - y el paquete completo tgd_package como job unico en segundo plano (202; 409 si ya corre) con estado y cola en /api/actions/estado. La Vista Motor estrena la seccion Mantenimiento por script con los cinco botones, salida visible y polling del paquete. El guard read-only de la BD queda intacto: son las herramientas gobernadas las que ejecutan, como siempre por la puerta fuera de la UI.

## ADR-HQ-ACTUALIZACION-AUTO — Actualizacion automatica de las vistas (refresco suave + ventana de Sesion ampliable)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Auditoria por modulo en vivo (estado/HQ_234/AUDITORIA_FRONTEND_MODULOS.md: 8 vistas, 0 errores de consola, 0 HTTP>=400): lo que faltaba no era datos sino frescura. Fuera de Sesion las vistas se congelaban hasta navegar, y en Sesion ?cargar mas? no podia pasar de la ventana de 600 aunque el gateway construye 2857. Este slice: refresco suave cada 30 s (y ante cambio de GSH por SSE) que nunca pisa al usuario - salta con foco en un campo, drawer abierto o pestana oculta, y en Sesion solo refresca la chrome porque ella ya hace polling -; la chrome muestra la hora de los datos; ?cargar mas? en Sesion amplia la ventana a 8000 al agotarla sin disparar alertas; y el texto del comparador de backup deja de fijar nombre/sha (hoy coincid?an, ma?ana mentirian: se leen del endpoint del archivo real).

## ADR-HQ-ADV-LOADONCE — Conteo de hallazgos test en memoria con equivalencia total

**Estado:** accepted · **Fecha:** 2026-12-09 · **Dominio:** arquitectura

**Decisión.** _n_hallazgos_test carga una vez los hallazgos tipo test y cuenta por substring #cid. Medido sobre la BD viva: barrido 1914 changesets 1,64 s (SQL LIKE x4) -> 0,68 s (memoria), 0 diferencias de conteo. La aguja es solo digitos: sin comodines ni letras, substring == LIKE %%.

## ADR-HQ-ADV-MUTA — ADV mide mutación de motor por contratos, no por menciones del grafo

**Estado:** accepted · **Fecha:** 2026-12-06 · **Dominio:** arquitectura

**Decisión.** Un changeset que solo añade aristas o metadatos no muta el código del motor: ADV y ADVERSARIAL solo exigen battery_proof cuando la spec trae contract_sync, capability_declare o capability_retire. Las menciones de módulos en impacto por aristas de grafo no cuentan como mutación.

## ADR-HQ-ALERTAS-HONESTAS — Alertas honestas: evidencia historica no pinta rojo eterno y la puerta no alarma por iterar

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La Sesion disparaba 'check rojo' por CHECK.json del 2026-12-06 (fallo por puertos ocupados de su propia corrida, 165h viejo) pintado rojo para siempre por el gateway, y trataba cada PREFLIGHT_IMPACTO_INCOMPLETO de la iteracion de specs como un error de escritura. Este slice honesta ambas: un evento check solo es rojo si su evidencia tiene menos de 48h (si no, se declara historico en el detalle), la UI solo alerta por rojos de menos de 24h, y las negativas PREFLIGHT_* se rotulan como rechazo esperado de la puerta al iterar (queda registrado y al completar la spec entra). Nada se oculta: los eventos siguen visibles en la lista con su gravedad historica declarada.

## ADR-HQ-AMEND-PRELOAD — Amend sin triple trabajo: F16 combinado, sincronizar y derivacion con preloads

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Tres cortes de precarga en la ruta caliente del amend (cada amend de bateria paga esto): (1) sincronizar precarga el dict de generadores con una sola query en vez de un SELECT por archivo (sin saltar INSERTs: ts_sincronizado es semantica, no gasto). (2) El hook F16 llamaba clasificar_op + divergentes_de (2 queries de la misma fila + 2 _comparar por op variante) y patron_de por op; ahora clasificar_y_divergentes devuelve veredicto+divergentes con una fila/_comparar y el hook cachea patron_de por nombre en la tx. (3) derivar_grafo precarga decisions y entities como sets (antes un SELECT por ref/autor/modulo) y pasa las aristas esperadas ya calculadas a reparar_derivacion_usa (antes re-escaneaba contracts). Sandbox: contracts tras sincronizar identicos salvo los 4 archivos editados (su propio hash), grafo derivado byte a byte identico, y clasificacion F16 nueva==vieja en muestras conforme/divergente/variante.

## ADR-HQ-ANCLA-DOMINIO — Ancla de dominio por perfil: contratos .rs/.go derivados al grafo (puerta abierta a otros lenguajes)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Un proyecto hijo declara sus raices de dominio en la meta DOMINIO_EXTRAER_RAICES (lista {raiz, lenguaje}) por meta_set en su puerta; a partir de ahi, cada .rs/.go de esas raices tiene contrato en la misma tabla (hash de superficie del extractor, generador extractor-rust/go, conexiones = archivos internos resueltos + el modulo extractor) y la derivacion existente lo vuelve nodo del grafo con aristas usa: F09 vigila su drift, OBS-2/H07 su conectividad, y Atlas/tgd_deps lo ven como cualquier nodo. Sin la meta (el taller hoy) el ancla no genera nada. PUERTA ABIERTA documentada en _EXTRACTORES_DOMINIO: un lenguaje nuevo = su modulo extractor tgd_<lang>_extract con extraer(raiz) + una entrada en el mapa + su capacidad declarada; el resto del proceso (contrato, deriva, drift, grafo) ya es generico. Verificado antes de gobernar en copia desechable con la spec real dentro: baseline sin meta VERDE, con meta+amend F09/OBS-2/H07/H06 VERDE y drift plantado en un .rs cazado por F09 con su ruta, restaurado a VERDE.

## ADR-HQ-ARBOL-COMPARTIDO — Árbol AST compartido: preflight/diagnostic/arbiter consumen arbol_cacheado

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** tgd_preflight parseaba los modulos grandes de ops tres veces al importar (claves, formas y rutas), diagnostic los re-parseaba dos veces mas al derivar, y el arbiter mantenia su propia cache de arboles: ~7 parses de los mismos archivos por validate y 12 por amend en frio. Ahora los seis sitios consumen tgd_contract_scan.arbol_cacheado (mismo arbol, solo lectura en todos los usos). La pared no se vuelve tautologica: PARED-PUERTA sigue comparando el dict declarado contra el re-derivado por codigo independiente; solo se comparte el parseo. Sandbox: FORMAS_POR_OP, RUTAS_POR_OP, OPERACIONES_VALIDAS (como conjuntos), derivaciones de diagnostic y formas del arbiter identicos antes/despues; import de preflight 0,23s -> 0,22s en frio (en validate completo el arbol ya viene poblado por F09).

## ADR-HQ-ARTEFACTOS-DORMIDOS — checkpoint_artifacts dormida por diseno: escritor vivo, cero artefactos declarados en el taller

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** checkpoint_artifacts lleva 0 filas en vivo y en un hijo fresco, con el escritor vivo en tgd_checkpoints (inserta una fila por artefacto declarado al crear cada bloque de checkpoint). Medido: ningun changeset del taller pasa artefactos al append de checkpoints ? la tabla duerme por ausencia de uso, no por codigo muerto, y poblarla artificialmente (registrar los logs que ya viven como evidencia ordinaria) seria inventar una semantica que nadie pidio. Declaracion de este slice: la tabla queda dormida-por-diseno hasta que un slice ancle un artefacto real a un bloque (entonces su fila nace con el bloque y CHECKPOINTS la audita como hoy con coverage). Sin cambios de codigo: solo se registra la decision con su evidencia de busqueda.

## ADR-HQ-AST-CACHE — Cache AST por proceso con clave (ruta, mtime_ns, tamano)

**Estado:** accepted · **Fecha:** 2026-12-09 · **Dominio:** arquitectura

**Decisión.** ast_sha256 cachea por (ruta absoluta, mtime_ns, tamano) dentro del proceso: si el archivo cambia, la clave cambia. extraer_contrato reutiliza su arbol para hash_codigo en vez de re-parsear. Misma salida byte a byte verificada contra baseline de 90 hashes; segunda pasada 1,01 s -> 0,0 s en sandbox.

## ADR-HQ-ATLAS-DENOMINADOR — Atlas con denominador honesto y tour que no reaparece tras el refresco

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Dos hallazgos de la auditoria por modulo: la capa decisiones del Atlas (585 nodos derivados) no cuadraba con la tabla decisions (588 accepted + superseded) sin que la vista lo declarara, y el tour de bienvenida volvia a aparecer sobre la vista cada vez que el refresco suave re-renderizaba. Este slice agrega a la leyenda la nota ?capas = nodos del grafo derivado ? decisiones en BD: N? con el conteo del snapshot, y marca los re-render por refresco (_sinGuia) para que la guia solo aparezca en navegacion real del usuario, nunca por una actualizacion automatica.

## ADR-HQ-ATLAS-DEPS — Atlas: el inspector separa inferiores/superiores/horizontales y entrega el comando del agente

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El inspector del Atlas agrupaba las aristas en una lista plana truncada a 12 sin direccion: un agente (o una persona) no podia ver de un vistazo de que depende un nodo, quien depende de el (directo y en cadena) ni sus pares. Ahora depsOf() clasifica salientes (inferiores), entrantes (superiores) con cierre transitivo, y horizontales (co-dependientes), con la misma semantica que tgd_deps.py: verificado en sandbox contra el grafo real del gateway (tgd_battery.py: 8 salientes, 13 entrantes, 182 transitivos, identicos en ambas surface) y con grafo sintetico dirigido. El boton «para el agente» copia el comando tgd_deps del nodo; Enter en la busqueda abre el nodo en el inspector; el enlace #/atlas?nodo=<id> abre directo en el nodo. La procedencia ya no cita un validate rancio (decía 70/70).

## ADR-HQ-ATOMICIDAD — Atomicidad obligatoria: cada pedido se descompone en cambiosets atomicos con su sandbox y su prueba

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** Declaracion de disciplina (orden del Propietario 2026-12-11): todo trabajo entra por la puerta descompuesto en partes atomicas — un changeset, una preocupacion, con su sandbox de equivalencia en copia, su negativa que sigue disparando y su medicion antes/despues. Nada de megapacks que mezclen corregir, medir y presentar. Si una parte falla su propio sandbox, se detiene ahi y se registra el aborto; no se arrastra al siguiente slice. Esta decision no edita el bloque invariante (eso exige enmienda ADR-072 aparte si el Propietario la ordena): gobierna el metodo de trabajo desde esta fecha, y los slices de esta jornada ya nacieron atomicos por esta regla.

## ADR-HQ-AUDIT-ACCIONABLE — Auditoria accionable: razonamiento con tasa y filtro sin-pasos, leyes citadas reales, glosario sin blanco y contador de propuestas

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** La vista de Auditoria era observadora en tres puntos y ahora actua: (1) Razonamiento de cada prueba filtraba en silencio los hallazgos sin pasos (la vista solo mostraba los que tenian); ahora la tira declara con/sin pasos y su porcentaje sin razonamiento, con filtro por defecto en los SIN pasos y accion explicita hacia el evento real de Sesion ? medido hoy: 8 con pasos, 0 sin pasos en la ventana del endpoint (total 12), asi que la tasa se ve en vez de esconderse. (2) El censo de propuestas declara su total en la cabecera de Necesidades (154 en el outbox, verificado contra el registro 154/4/150 actualizado) en vez de obligar a contar filas paginadas. (3) ?La ley que se cita? ya no es solo el bloque invariante: debajo lista las leyes (ADR/PDR) citadas de verdad en decisiones y negativas recientes, contadas de los eventos y enlazadas al Atlas ? no hay una sola ley citada, hay las que la fase usa. (4) La tarjeta de cobertura del glosario arranca diciendo ?censo en curso? en vez de quedarse en blanco hasta que llega el barrido. Verificado: node --check, la UI sirviendo el archivo nuevo desde disco y los conteos de la API de razonamiento.

## ADR-HQ-AUDIT-FIX — Correcciones de la auditor?a externa: ramas N2, documentaci?n y script hu?rfano

**Estado:** accepted · **Fecha:** 2026-12-06 · **Dominio:** arquitectura

**Decisión.** Se corrigen las desviaciones medidas por los tres subagentes sin inventar datos: censo honesto de ramas por proceso, ADR visible en N2, 28 reglas PROMO_HUB y eliminaci?n del script fixtures.mjs inexistente. Las deudas con condici?n externa se escalan, no se cierran.

## ADR-HQ-AUDITORIA-CALIDAD — Auditoria de calidad gobernada: evaluacion registrada, arreglos por slices posteriores

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** Evaluacion exhaustiva de calidad de gobernanza SIN implementar arreglos (documento estado/HQ_234/AUDITORIA_CALIDAD.md, mediciones read-only sobre BD viva y filesystem). Veredicto: la gobernanza es mas fuerte en lo que registra que en lo que se ve — cadena, contratos, bateria y nucleo cuadran a sha (96/96 modulos con contrato, nucleo==vivo motor y frontend, AGENTS==BD), y lo que falta es superficie honesta y aire en los techos. Hallazgos registrados como deudas firmadas (no amnistiadas, no corregidas en este changeset): 8 modulos a >94% de su techo (telemetry a 9 bytes), 2 huerfanos reales sin main ni importadores, sin vista/accion Motor en la UI (el motor esta activo pero disperso e invisible como identidad), 4 rutas HTTP de escritura sin consumidor, cache_access muerta en vivo, 2 tablas en cero sin proposito declarado, 'patrones' con dos universos (vault 30 vs BD 89), 61 modulos sin caso nominal y cobertura fina NO_MEDIDA, versiones de dataset sin registro en BD, y jev_receipts_v2 fuera de las listas canonicas. Cada deuda trae su slice propuesto en el documento; implementarlos requiere orden expresa posterior.

## ADR-HQ-AUDITORIA-FORENSE — Auditoria forense: ruido medido, cuello _copia y patron de poda segura (sin podar aun)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Investigacion forense pedida por el Propietario, completa en estado/HQ_234/AUDITORIA_FORENSE.md (34 hipotesis con veredicto y evidencia). Hallazgos: (1) el 94.28% de defect_log (73.857 filas) repite codigo+detalle+estado sin una sola transicion en 78.334 filas: ruido por el criterio informativo declarado, pero anclado al manifiesto (hasta_id) - podarlo exige reanclaje conjunto con prueba de equivalencia, no borrado. (2) El cuello de botella son las copias: 120 _copia() por bateria; copytree 2.62s y _copia real 8.85s medidos hoy (hardcopyhistorico 1.477s en BATOPT_DIAG E2; la BD de 50MB copia en 0.04s: dominan las operaciones por fichero, 2.213 ficheros/94.7MB). (3) El reproceso lo genera la pila por slice (2 snapshots, 3-4 validates, 2 regen) mas la bateria completa por paquete. (4) Raiz: 35 zips antiguos (463MB), 98 spec sueltos, git con 8.280 entradas - podables fuera de gobernanza tras verificar referencias, no tocados hoy. Este changeset registra el patron PAT-PROC-PODA-001 (telemetria -> equivalencia en copia -> negativa que dispara -> reversion probada) para que toda poda futura sea segura o no sea; no ejecuta ninguna poda.

## ADR-HQ-AUDITORIA-NECESIDAD — Auditoria de necesidad: respuesta medida a si todos los procesos y ciclos son necesarios

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Pregunta expresa del Propietario (solo pregunta, sin recortes): si todos los procesos y ciclos del motor son necesarios. Respuesta medida y clasificada en estado/HQ_234/AUDITORIA_NECESIDAD.md: NO todos por igual. Necesarios y en uso: puerta preflight/amend, F09, checks de cadena/firma/ancla/drift/escritura, sandbox por slice, bateria de 118 ataques, dataset depurado, cotejo_registro. Necesarios pero caros: bateria completa por paquete (FINAL39: 1546s), molde+genesis por cambio frontend, regen doble por slice, FINALes seriados (39). Bajo uso medido: patrones con exito 12/92, cache_access 21, JEV 192 recibos (uso fuerte solo en B3). Dormidos declarados: checkpoint_artifacts (0), solape multi-actor (prevalencia 0), drill vencido, encoding baseline 13. Ceremonia revisable: 6 filas INFO del proceso que no miden, defect_log 76768 VERDE de ruido. Conclusion: sistema evidencia-maximalista, no minimo; cada capa nacio de un incidente real y nunca hubo poda periodica. Podar queda como decision futura del Propietario con esta evidencia; hoy no se retira nada.

## ADR-HQ-AUTOAUDITORIA — Auto-cuestionario con evidencia: calidad, herencia en el hijo, limpieza, dataset y deudas nuevas

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Auto-cuestionario pedido por el Propietario y respondido con mediciones del dia en estado/HQ_234/AUTOAUDITORIA.md (15 preguntas). Veredictos: la mejora se ejecuto con calidad intacta (118/118 antes y despues, 73/73 tras cada slice, sin_runner=0); el hijo NO hereda aun la optimizacion (esta en molde29: sin pool/hilos/zips_link medidos en su tgd_battery.py, 92/101 ficheros iguales al nucleo33, validate propio 73/73; hereda reinstalando desde FINAL43); la limpieza del sandbox es segura (solo TEMP >=1d; tras ejecutarla hoy: validate VERDE, delta 0/34, git taller limpio); el dataset sirve como corpus gobernado (v8 vigente, split temporal, rutas 8->0, benchmark 1.25% falsos verdes) pero esta congelado (corte 2026-12-12 05:53, BD ya 2425 specs) y su utilidad de entrenamiento es NO_MEDIDA; el pool no contamina veredictos (guardan stat + BD siempre recopiada + dos abortos fail-closed que lo probaron); lo no medido queda listado (hijo encendido, entrenamiento, snapshot compartido, que checks dispararon); deuda nueva declarada (techos battery subidos con declaracion, wrappers en 8 ficheros, complejidad del pool); cero podas ejecutadas en la tanda.

## ADR-HQ-B3-REVISION-A — Revision manual B3 (tanda A): 55 hallazgos con veredicto por la puerta

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Revision manual B3 tanda B3A: 55 hallazgos sin veredicto revisados uno a uno por el agente (dossier con hipotesis/comando/resultado/salida_hash leido por ficha) con JEV como segundo revisor (110/110 dossiers con recibo persistido banda PASA, agente-b3rev@fase62; evidencia en estado/BATOPT_EXP/B3_jev.jsonl y B3_verdicts.json). Los originales estan sellados por checkpoint (un UPDATE aborta en la base, medido en P53): cada revision nace como hallazgo nuevo enlazado (<id>-REV-B3) con su veredicto y motivo, via la op nueva finding_revision (fail-closed: original vacio, revision inexistente, enum cerrado). El conteo historico de vacios no baja (los sellados quedan intactos por diseno); el cierre se mide como originales CON revision registrada. La op nace gobernada en este changeset (contrato re-anclado por contract_sync). Techo de tgd_battery_f11d declarado en 78000 en B3A (76561B medidos con P48-P53).

## ADR-HQ-B3-REVISION-B — Revision manual B3 (tanda B): 55 hallazgos restantes, vacios a cero

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Revision manual B3 tanda B3B: 55 hallazgos sin veredicto revisados uno a uno por el agente (dossier con hipotesis/comando/resultado/salida_hash leido por ficha) con JEV como segundo revisor (110/110 dossiers con recibo persistido banda PASA, agente-b3rev@fase62; evidencia en estado/BATOPT_EXP/B3_jev.jsonl y B3_verdicts.json). Los originales estan sellados por checkpoint (un UPDATE aborta en la base, medido en P53): cada revision nace como hallazgo nuevo enlazado (<id>-REV-B3) con su veredicto y motivo, via la op nueva finding_revision (fail-closed: original vacio, revision inexistente, enum cerrado). El conteo historico de vacios no baja (los sellados quedan intactos por diseno); el cierre se mide como originales CON revision registrada. Segunda tanda: la op ya gobierna desde B3A; aqui solo se aplican las 55 revisiones restantes. Techo de tgd_battery_f11d declarado en 78000 en B3A (76561B medidos con P48-P53).

## ADR-HQ-B4-REVISION — Revision B4: propuestas pendientes arbitradas (0) y excepciones activas re-confirmadas con vencimiento

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Las 6 propuestas de patron pendientes quedaron arbitradas por la puerta interna del arbiter (aceptadas una a una con presupuesto de 1, probado antes en copia: #561 PAT-FORM-EXCEPTION-UPSERT gana cerrar, #568-571 PAT-FORM-PROCESS-DROP, #572 PAT-FORM-CRITERIA-INSERT-SUFFIX): pendientes=0 verificado por SQL en vivo. Las 18 excepciones activas se revisaron una a una: 7 muro_operativo (ANCHOR_STALE, ENFORCEMENT, ENTREGA-AUTOCERT-C5, SIGNATURE_INVALID y las tres MULTIMEDIA_USB) vencen 2027-03-31 y 10 techo_historico (hashes/evidencia historica irrecuperable sin reescribir: su propio motivo prohibe la reescritura) vencen 2027-12-31, mas EXC-PREFIRMA-2027-03 de B2. Ninguna esta vencida hoy (2026-12-12) y ninguna se renueva en papel antes de tiempo: cada una se revisa contra su evidencia al acercarse su expiracion, y renovar sin evidencia nueva seria exactamente el vicio que el registro existe para evitar. Este changeset solo registra la revision; sin cambios de codigo ni de excepciones.

## ADR-HQ-BAT-REAL — Correccion gobernada del proof de bateria del ciclo frontend

**Estado:** accepted · **Fecha:** 2026-12-07 · **Dominio:** arquitectura

**Decisión.** El changeset #2064 declaro 97/99 con un log de 88/97: fue una re-ancladura con conteo erroneo, no una re-ejecucion. Se corrige con decision y meta gobernada, y se ancla la corrida fresca 97/97 precedida de sandbox P28 7/7 y P29-P34 6/6. No se reescribe la historia: se documenta la correccion en un changeset nuevo.

## ADR-HQ-BAT-REAL-2 — Aclaracion del proof de bateria (supersedes ADR-HQ-BAT-REAL)

**Estado:** accepted · **Fecha:** 2026-12-07 · **Dominio:** arquitectura

**Decisión.** El changeset #2064 declaro 97/97 con un log de 88/97 (BATERIA_220_FINAL4.log): re-ancladura con conteo erroneo, no re-ejecucion. Correccion gobernada en #2065: corrida fresca 97/97 BATERIA_HQ_CLEAN.log sha 86163d43..., sandbox previo P28 7/7 y P29-P34 6/6. Supersedes ADR-HQ-BAT-REAL (texto con error de tecleo 97/99).

## ADR-HQ-BAT-SOLO-B — Batería: validate --solo por caso en P01/P06-P15

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** tgd_battery._validar(copia, solo) corre tgd_validate.py --solo <checks> cuando el caso los declara; sin solo corre los 72 (histórico). Migración medida en sandbox (SANDBOX_SLICE_B.log, 11/11 OK en aislado): P01 testigo H02 (su ok no depende del validate, solo el detalle), P06/P10 NEW-01, P07/P12/P15 H01, P08/P09/P13/P14 NEW-02, P11 CHECKPOINTS. Los sitios que asertan VERDE total o conteos quedan FULL por diseño (principio: el subconjunto solo donde la aserción es de un defecto concreto). reproducir_* (D1/S1/C5b) queda FULL: su log es evidencia de aceptación del paquete, no de batería.

## ADR-HQ-BAT-SOLO-C — Batería: validate --solo en f10 (H02) y f11b (PREFLIGHT)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** tgd_battery_f10 P24.7: la primera corrida de validate solo aserta [VERDE] H02 y la ausencia de la línea de defecto SSOT_META_STALE (solo H02 la emite) -> --solo H02; la segunda corrida aserta VERDE TOTAL (_verde_total sobre el payload) y queda FULL por diseño. tgd_battery_f11b P25.18: dos corridas asertan el token PREFLIGHT_EVIDENCE_INCOMPLETA y [VERDE] PREFLIGHT -> --solo PREFLIGHT en ambas. P25.23 aserta VERDE total y queda FULL. Sandbox pre-amend: P25.18 CONFORME; P24.7 con H02-solo VERDE y sin SSOT_META_STALE (sí/sí) pero FALLA en su 2ª corrida FULL por el drift interim de contratos de los archivos recién editados (se resuelve con el contract_sync de este changeset; se re-corre tras el amend).

## ADR-HQ-BAT-SOLO-D — Batería: validate --solo HONESTY/PATTERN en familias f15/f16

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** tgd_battery_f15 P28.04 y tgd_battery_f16 P30 asertan [ROJO] HONESTY -> --solo HONESTY. tgd_battery_f16 P31: la corrida de drift aserta el token PATTERN_DRIFT_STALE -> --solo PATTERN; la corrida base y la final cuentan [ROJO] totales (relativo a la base) y quedan FULL por diseño. Las familias corren una vez por batería (caché _FAMILIA_CACHE), así que el ahorro es por corrida de familia.

## ADR-HQ-BATERIA-PALANCAS — Batería: familias en procesos paralelos, hash-pyc en sus copias y scheduling LPT

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Tres palancas de la evaluacion de presupuesto, sin tocar amplitud: (B1) los mains de f15/f16 corren sus tests en ProcessPoolExecutor(3) — por proceso, nunca hilos, porque algunos tests manipulan sys.modules/sys.path en proceso — con resultados recolectados por indice (orden y log identicos); medido f15 29s->23s y f16 154s->128s, mismas conformidades. (B2) _copia de ambas familias compila el motor con CHECKED_HASH tras copiar (mismo mecanismo seguro #2098; P31 muta tgd_amend_ops en su copia y el hash recompila al importar). (B3) El padre paralelo envia primero los tests mas largos segun el artefacto previo (heuristica de orden, no asercion; los resultados se ordenan por idx como siempre). Sandbox: familias CLI 13/13 y subconjunto en copia 5/5 en 177s.

## ADR-HQ-BATOPT-CASOS-NUEVOS — Bateria: casos nuevos P37 UTC-EXPLICITO y P38 tamper de cache AST (denominador 98->100)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Dos huecos medidos de deteccion se vuelven casos de bateria. P37: el check 61 UTC-EXPLICITO no tenia ninguna negativa en la bateria (0 menciones en los modulos de bateria); ahora planta una conversion naive fromisoformat().timestamp() en el motor de la copia y exige ROJO con archivo y linea, tras baseline VERDE. P38: la cache AST firmada de H2 no tenia caso; ahora puebla entradas en frio, manipula una (ast a ceros) y exige el mismo VERDE por deteccion HMAC y recomputo, y repite con clave erronea (miss). Sandbox en copia: P37 conforme en verde completo (baseline y cazo tras plantar); variante con tzinfo explicito da VERDE (el check discrimina, el caso no es tautologico); variante con drift real de motor da F09 ROJO (si el motor deriva, P38 cae). P38 en el sandbox pre-amend puebla las 90 entradas pero su F09 es ROJO por el drift interim de los propios edits sin gobernar (patron P27.13): la prueba plena es post-amend. La poblacion crece 98->100 y el slice incluye el cambio deliberado en tgd_testsel.py que re-clavea la cache de seleccion (su hash es la version, regla declarada en S3). El primer amend aborto por techo (tgd_battery.py 60142B > 60000B por los registros P37/P38): la excepcion declarada en S3 sube a 61000B en este mismo slice, sin reescribir el modulo.

## ADR-HQ-BATOPT-DERIVA — Grafo: derivar la arista usa tgd_battery_f11d -> tgd_battery (OBS-2 tras #2141)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Tras el changeset de hardcopy (#2141), OBS-2 quedo ROJO en el validate posterior: CONEXIONES SIN ARISTA tgd_battery_f11d.py -> tgd_battery.py. La conexion nace del import en tiempo de ejecucion del guardian P36 y ya esta declarada en el contrato sincronizado; falta derivar la arista usa desde contracts.conexiones (mismo patron que la deriva tras #2099 en #2100). Este changeset corre contract_sync raiz sin edicion de motor: deriva las aristas usa que los contratos ya declaran y el grafo vuelve a coincidir con el codigo. Demostrado en sandbox dentro de una copia desechable con la spec real (preflight + amend en la copia + OBS-2 re-ejecutado alli). La primera corrida de sandbox en copia aplico el amend sin la llave raiz contract_sync y OBS-2 siguio ROJO en la copia (la reparacion de usa la exige: tgd_amend if spec.contract_sync) - evidencia de que la condicion es necesaria.

## ADR-HQ-BATOPT-FRONTEND — Flujo: la bateria se lee del artefacto (100 casos, copias y subprocesos por prueba)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El panel de la bateria en Flujo ya no lleva el denominador tecleado en el titulo (Las 97) sino el total del artefacto de la ultima corrida, y cada fila muestra copias y subprocesos lanzados por esa prueba (telemetria gobernada en S2), con el check que ejerce incluido P36 (guardian hardlink), P37 (UTC-EXPLICITO solo) y P38 (F09 solo en tres corridas de cache). Sin artefacto legible el panel declara sin-dato, jamas un numero inventado. La ayuda usa los ejemplos Bueno/Malo con el denominador vigente (100). La interpretacion INT-BATERIA-97 queda intacta: describe su corrida historica congelada, no la vigente.

## ADR-HQ-BATOPT-HARDCOPY — Bateria: copia de ataque con hardlinks solo en subarboles de solo lectura + guardian P36

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La copia desechable de cada prueba enlaza por hardlink SOLO los subarboles que ningun caso escribe in-place (instalador, 10_Frontend, 08_Hijo, 09_Ejemplos y la documentacion 05/06/07: cero menciones como destino de escritura en los modulos de bateria, auditado). Motor, vistas, instrucciones, evidencia y la BD siguen siendo copia real byte a byte; la BD jamas se enlaza. El hardlink total se descarto por medido: Escribir in-place sobre un enlace corrompe el snapshot compartido (negativa en sandbox: sha del snapshot temporal cambio y el guardian por stat lo detecto) y los snippets escriben in-place en motor, vistas e instrucciones. Quien necesite mutar un enlazado usa _escribible (unlink + copia real). El worker paralelo y el recorrido serial verifican por stat que el snapshot no cambio durante la prueba: si cambio, el resultado es INVALIDO fail-closed, nunca CONFORME. Caso nuevo P36 (denominador 97->98): demuestra el peligro sobre un par sacrificial, que el guardian lo detecta y que _escribible deja el snapshot intacto por sha mutando solo la copia. Numeros en copia: _copia mediana 4.915s (copytree pristine) -> 2.51s (whitelist; el full-hardlink prototipo era 1.477s y no se adopto por riesgo), seg_copias por caso menores que E0 en P01/P06/P09, snapshot intacto tras 5 pruebas. P27.13 cae solo por el drift interim del propio edit sin gobernar (VERDE total) y se re-corre tras el amend. La puerta aborto el primer intento con CACHE_KEY_AMBIGUOUS (la cache de seleccion de bateria guarda los 97 ids bajo el hash de tgd_testsel.py; al crecer PRUEBAS a 98 la clave colisiono, fail-closed, sin changeset). Este slice incluye el cambio deliberado en tgd_testsel.py que documenta el deber de re-clavear al cambiar la poblacion: su hash es la version de la cache, asi la poblacion nueva (98 ids) se almacena bajo clave nueva y la vieja queda para su descarte por contexto en el resolver. El amend aborto ademas por techo de archivo (tgd_battery.py 59717B/37 exports > 57344/34): este slice declara la excepcion en LIMITES_POR_ARCHIVO (tamano 60000, exports 38) con el precedente de slices anteriores, sin reescribir el modulo.

## ADR-HQ-BATOPT-P38-SIN-DIARIO — Bateria: P38 aisla la cache AST del sellado de checkpoints (--sin-diario)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Correccion del caso P38 recien gobernado (#2144): su tercera corrida (clave erronea sobre la cache ajena) imprimia F09 VERDE pero el proceso abortaba despues al sellar el checkpoint con la clave falsa (CHECKPOINT_CHAIN_BROKEN, fail-closed correcto del motor), asi el caso caia en rojo por el sellado y no por la cache. El caso ahora corre sus tres validates con --sin-diario (aislamiento que el sandbox E4 ya habia medido con VERDE en clave erronea), midiendo solo la recomputacion de la cache firmada: frio puebla, tamper detectado por HMAC y recomputado, clave erronea = miss y recomputo, mismo VERDE en las tres. Sin cambio de motor fuera de la bateria; la poblacion no cambia (100).

## ADR-HQ-BATOPT-TELEMETRIA — Bateria: telemetria por prueba (copias/subprocesos/validar y segundos) en el JSON

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Cada prueba de la bateria paralela ahora publica en su fila del JSON cuantas copias del arbol lanzo, cuantos subprocesos ejecuto (y cuantos fueron validate) y en que se fue el tiempo de copias y subprocesos. Medido antes de gobernar: la pared de la bateria la dominan copias y subprocesos (41-89% en las muestras de conteo E0), pero el artefacto solo publicaba segundos totales. El conteo envuelve correr/_copia/_validar en el embudo unico tgd_battery (las familias delegan ahi en tiempo de ejecucion; parchearlas tambien contaba doble, medido en sandbox P27.13: 18 subprocesos y seg_subprocesos mayor que la pared del caso). Sandbox en copia serial: conteos exactos contra E0 en P01 (1/3/1), P06 (1/2/1), P09 (1/1/1) y P27.13 (1/10/0); veredictos conformes en los tres primeros y P27.13 cae solo por el drift interim de contratos del propio edit sin gobernar (su asercion es VERDE total; lo resuelve el contract_sync de este changeset y se re-corre tras el amend). Sin cambio de comportamiento: los wrappers cuentan y restauran en finally; mismas pruebas, mismo formato de log.

## ADR-HQ-BATOPT-WORKERS — Bateria: workers por defecto cpu//2 (tope 4) en vez de 8/nucleos

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Default de paralelismo de la bateria alineado con la contencion medida en copias: en esta maquina de 4 nucleos el trabajo esta dominado por copia del arbol y subprocesos, y 8 workers inflan el CPU total x4.7 sin bajar la pared (experimento back-to-back en subconjunto fijo de 6: W1 49.3s, W2 35.2s, W4 44.7s, W8 42.5s; veredictos identicos). Sandbox before/after en copia (SANDBOX_S1_FINAL.log): antes default=4 (47.6s) vs 8 (59.2s); despues default=2 verificado en el JSON de corrida (workers_usados=2), 6/6 conformes en ambas configs, con varianza entre corridas declarada por spikes de copia. Cambia tgd_battery_parallel (formula del default y del CLI, docstring sin denominador fijo) y tgd_package (default del flag --workers, misma formula). Sin cambio de amplitud: mismas pruebas, mismo ataque a copia propia, un --workers explicito siempre manda.

## ADR-HQ-BENCHMARK-IMPACTO — Benchmark de impacto sin entrenar: declarado F1=0.5996 sobre n=157 con oro

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** benchmark_impacto(conn) en tgd_dataset_health: entrada spec, salida el conjunto de nodos de impact_analyses, split temporal 80/20 por orden de changeset (el mismo de adjudicacion). Baselines sin entrenar, medidos en vivo: vacio F1=0; declarado en la spec (impacto.nodos que el autor cita) P=0.671 R=0.6456 F1=0.5996; pistas en operaciones (ids/rutas que la spec nombra) P=0.6761 pero R=0.0704 (preciso y miope); top50 frecuentes del train F1=0.2176. Macro P/R/F1 solo sobre el test CON oro (157 de 400: sin filas de impacto no hay verdad que medir, y se declara el denominador). El recall es la metrica que manda: declarar impacto de menos es el error caro para el despachador. Caso P44 nuevo (denominador 105->106): la funcion corre en la copia y exige el orden medido (declarado > top50 > vacio, recall declarado >= 0.5). CLIs --benchmark-impacto y --json comparten la misma funcion (sin salida por dos caminos). El primer amend aborto CACHE_KEY_AMBIGUOUS (fail-closed, rollback limpio, sin changeset nuevo) porque la cache de seleccion versiona por sha de tgd_testsel.py: este slice anade el parrafo F4b a ese modulo, que re-clavea la cache para la poblacion 106 (regla documentada BATOPT S3). El segundo intento aborto FILE_TOO_LARGE (tgd_battery.py 61180B > 61000B, rollback limpio): la excepcion de tamano se declara en LIMITES_POR_ARCHIVO (61000->62000) dentro de este mismo slice, patron S3.

## ADR-HQ-BENCHMARKS-DERIVADOS — Benchmarks derivados sin entrenar: patron, razonamiento y solape-proxy medidos

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Tres funciones nuevas en tgd_dataset_health con CLI propio (--benchmark-patron/-razonamiento/-solape, json con --json): (1) patron: split temporal por first_seen_cs sobre formas activas; vacio=0, mas frecuente=0.0 y memoria=0.0 en el test (n=11: son formas nuevas no vistas en train ? la tarea sin extraccion es dura, y se declara). (2) razonamiento: siguiente tipo de paso con baselines frecuente (0.0121) y Markov-1 (1.0, n=331): la tuberia de auditoria considerada->evidencia->elegida->resultado es determinista, asi que el 1.0 mide la plantilla y no una capacidad transferible ? la salvedad queda en el docstring y en la salida. (3) solape: proxy declarado mientras el registro de ocupaciones acumula historia real ? pares consecutivos de changesets aplicados, etiqueta 'comparten nodo raro' (frecuencia train <=5%; con nodos ubicuos la prevalencia era 0.89 y no discriminaba: medido en prototipo y corregido antes de implementar): prevalencia 0.4 en 130 pares, siempre-disjunto y memoria en 0.6. Caso P47 (108->109, re-claveo G): las tres funciones corren en la copia y exigen el orden medido. Cuando las ocupaciones reales den etiqueta declaracion-contra-declaracion, el proxy se retira y queda registrado aqui por que.

## ADR-HQ-BUILD-RELOAD — Recarga automatica al cambiar el codigo de la UI (ui_build en /api/status)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El servidor UI ya enviaba Cache-Control no-store; el problema medido es otro: una SPA viva conserva los modulos ya importados y tras un cambio de codigo seguia ejecutando la version anterior hasta recargar a mano (verificado en la auditoria: la pesta?a mostraba 0 botones nuevos). Este slice publica ui_build en /api/status (huella por stat del shell y las vistas, barata de calcular) y la SPA, cuando la huella cambia en los eventos de estado, recarga duro la pagina - con las mismas guardas del refresco suave (foco en un campo, drawer abierto o pestana oculta lo impiden) - importando asi los modulos nuevos sin que nadie pida la actualizacion.

## ADR-HQ-C09-REWIRE — Rewire C09->C20: la deduplicacion declarada en #1117 se completa en los enlaces

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La capacidad C09 (absorcion de documentacion de dominios) fue retirada por dedup hacia C20 en #1117 con el motivo registrado, pero sus enlaces quedaron vivos: 6 modulos de herramientas de dominio, el check NEW-04 y 19 criterios seguian declarados bajo una capacidad retirada (medido por SQL en la auditoria C5). Los 19 criterios ya estaban en C20 (subconjunto completo); los modulos y NEW-04 solo vivian en C09. Este slice completa la deduplicacion con la op nueva capability_rewire (falla cerrado si el origen no esta RETIRADA o el destino no existe): mueve modulos/checks/criterios de C09 a C20 y retira los enlaces y aristas del origen. Caso P51 (112->113, re-claveo C5): la op real en la copia deja C09 sin enlaces y a C20 con los 6 modulos y NEW-04. Sin cambios en los modulos movidos: solo cambia quien los declara. Techos declarados en este slice: tgd_amend_ops exports 36 y tgd_battery tamano 64000 (63245B medidos con P51) y tgd_battery_f11d 72000 (70210B medidos).

## ADR-HQ-C4-MAPA — Mapa de criterios completo: 319 clasificados y 5 advertencia declarados informativos sin runner

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Extension de tgd_cobertura con la seccion de criterios: cada uno de los 319 queda clasificado por como se ejercita hoy (con_emisor en codigo productivo ex-semilla y ex-bateria, via_cotejo cuando su cotejo nombra un check/caso/herramienta existente, dominio_dormido cuando su SQL apunta a tablas fuera de este taller, historico cuando su cotejo es evidencia puntual ya descargada en su fase, o sin_runner). Medido: con_emisor 101, via_cotejo 54, historico 56, dominio_dormido 34, sin_runner 75. El subconjunto advertencia sin runner es exactamente 5 (GRAPH_CYCLE/NUMBERING_GAP/REEXECUTION_WASTE/SCOPE_CREEP/SUPERSEDE_MISSING): se marcan INFORMATIVO DECLARADO por suffix gobernado en este slice ? sin inventar runners para criterios cuya especificacion ejecutable no existe en el arbol. Los 70 bloqueantes sin runner nominal quedan inventariados por el mapa (principios enforced por checks con otros nombres o por cotejo historico) como pendientes de mapeo fino, visibles y contados, no ocultos. Caso P54 (115->116, re-claveo C4) como centinela: si aparece un sexto advertencia sin runner, la bateria lo caza hasta declararlo. Techo de tgd_battery_f11d declarado en 79000B/42 exports en este slice (78598B/41 medidos con P54).

## ADR-HQ-C4-MAPAFINO — Mapeo fino C4 completo: los 319 criterios clasificados, cero sin runner

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El clasificador de criterios de tgd_cobertura pasa a cinco clases con reglas deterministas y overrides manuales citados: con_emisor (codigo en motor ex-semilla/ex-bateria o en 06 tools, con normalizacion guion-bajo/guion), via_cotejo (el cotejo nombra un check del registro, un caso Pxx existente o una herramienta que existe), dominio_dormido (SQL sobre tablas fuera del taller), historico (verificacion puntual ya descargada: conteos y evidencia archivada de su fase) y normativo (el cotejo ES la instruccion de revision). Medido en vivo: 101/70/80/34/34 = 319 y sin_runner=0 en ambas severidades; los 5 advertencia antes sin runner quedaron clasificados (GRAPH_CYCLE via H06, SUPERSEDE_MISSING con emisor desde su runner del slice SUP, y NUMBERING_GAP/REEXECUTION_WASTE/SCOPE_CREEP como normativos con su instruccion en el cotejo ? sus marcas INFORMATIVO del slice C4 siguen siendo ciertas en el fondo). Los overrides manuales (15) llevan su evidencia nombrable en el propio mapa. P54 aserta el conjunto vacio: cualquier criterio nuevo sin clasificar rompe la bateria hasta declararlo.

## ADR-HQ-CACHE-FIRMADA — Caché AST persistente firmada entre procesos (opt-in por entorno)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** ast_sha256 puede consultar una cache persistente firmada cuando TGD_AST_CACHE_DIR y la clave maestra del entorno del proceso estan en el entorno (la bateria la fija por defecto a un dir temporal): clave por contenido (sha256 de los bytes leidos una vez + version de CPython + AST_STABLE_V1), entrada texto {v,src,ast,mac} con HMAC de dominio ASTCACHE_V1 verificada con compare_digest antes de confiar, escritura atomica (tmp+replace), topes 8192 ficheros/64MiB con expulsion LRU. Sin ambas variables la cache ni se intenta (validate humano no escribe nada); cualquier duda (formato, firma, tamano) es miss y recomputo stdlib. El hit no puebla el arbol cacheado (quien necesita el arbol re-parsea, correcto). Sandbox en copias: F09 frio 4,81s -> caliente 2,5s con el mismo veredicto en los 4 modos (frio/caliente/tamper/sin-dir); entrada manipulada detectada por HMAC y recomputada. Sin dependencias nuevas (stdlib puro: hmac+hashlib ya estaban).

## ADR-HQ-CACHE-VIVA — Cache de seleccion poblada en vivo: cada bateria deja su acceso registrado

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** tgd_cache.resolver ya escribia en cache_access en cada llamada y poblar_desde_bateria ya corria en cada amend (preparar_cache), pero seleccionar_con_cache no tenia ningun llamante en vivo: cache_access llevaba 0 filas mientras cache_entries tenia 12 ? telemetria muerta. Ahora tgd_package._correr_bateria abre la tanda resolviendo la seleccion contra la BD viva (_poblar_cache_viva: pobla y resuelve con el GSH vigente, deja la fila de acceso, y devuelve el motivo impreso en el log de la bateria). Si el poblado falla, se declara en el log y la bateria corre igual: la cache es telemetria de seleccion, nunca la prueba de aceptacion. Caso P48 (109->110, re-claveo B6 en tgd_testsel): en la copia, _poblar_cache_viva deja cache_access>=1. Decision del Propietario en el plan adaptativo (Ciclo 3): poblarlo en vivo.

## ADR-HQ-CAPREF-C09 — C09 declarada con su destino: elements_ref cierra la deduplicacion sin resucitarla

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Consecuencia medida del slice C5 (#2305): al migrar los enlaces de C09 a C20, la capacidad retirada quedo sin modulos y sin elements_ref, y CAP-04 la lista como SIN-HUERFANA (validate 70/72 junto a la ola PATTERN esperada del hash de tgd_amend_ops). La salida honesta no es borrar la fila retirada (su motivo_estado es la trazabilidad de la dedup #1117) ni resucitarla con un modulo de adorno: es declararla con su destino. La op nueva capability_elements_ref fija elements_ref con fail-closed por id, sin tocar estado ni funcional; C09 queda RETIRADA y declarada (absorbida por C20, enlaces migrados por rewire #2305). Caso P52 (113->114, re-claveo C5b): en la copia, rewire + elements_ref dejan C09 en 0 modulos con su ref exacta. Techo de exports de tgd_battery_f11d declarado en 40 por el caso nuevo.

## ADR-HQ-CARD-DERIVED — La tarjeta deriva sus conteos de las fuentes vivas

**Estado:** accepted · **Fecha:** 2026-12-09 · **Dominio:** arquitectura

**Decisión.** tgd_agents_card cuenta checks del gate parseando las listas CHECKS/CHECKS_CAP/CHECKS_ADV y appends de tgd_validate.py, y lista ops observadas en specs aplicadas (json op), sin constantes 54/28. La primera version de este cambio uso mal la variable ops (JSON completo): se corrigio antes de gobernar y la tarjeta volvio a 5,5 KB con AGENTS-CONFORME VERDE.

## ADR-HQ-CHECK — Check de escritura gobernada en taller

**Estado:** accepted · **Fecha:** 2026-12-06 · **Dominio:** arquitectura

**Decisión.** Toda escritura en el frente 10_Frontend se compara contra una baseline gobernada en store_records; el delta sin changeset bloquea el cierre. El check es read-only y se declara con contrato AST y arista autoriza.

## ADR-HQ-CHECK54-1P — Check 54 en una pasada con huella identica

**Estado:** accepted · **Fecha:** 2026-12-09 · **Dominio:** arquitectura

**Decisión.** _examinar_archivo construye padres, docstrings, guardas H9 y dumps de If en una sola BFS y reutiliza ese material en H8/H9; H3 hace una sola caminata por funcion (canon estructural mas caso literal, vars de join/relpath y executes) en vez de dump(fun) entero y dos walks. Huella de hallazgos sobre 100 archivos identica (sha 80457347e3cb...) y tiempo 3,36 -> 1,65 s.

## ADR-HQ-CHECK54-REGEX — check_54: regex precompiladas, import único y sin leer fuente si hay árbol

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** check_54 compilaba patrones con re.search por constante (hasta 5 busquedas de dominio por literal, armando el patron cada vez y antes del filtro barato de longitud), importaba tgd_contract_scan dentro del bucle por archivo y leia el fuente completo aunque el arbol cacheado ya existiera. Ahora: regex de dominio y de plantilla precompiladas a nivel de modulo (la de plantilla conserva la semantica exacta original de doble backslash literal, verificada con snippets plantados), filtro len<60 primero, un solo import fuera del bucle y lectura de fuente solo si no hay arbol cacheado. Sandbox: hallazgos en snippets plantados por clase (H2/H4/H7/H12/H5/H6) y detalle real identicos antes/despues; tiempo en caliente 0,96s -> 0,83s.

## ADR-HQ-CHECK54-TOTAL — check_54 automatico total: universo vivo .py + .mjs/.js sin tope fijo

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El check 54 deja de tener ventana parcial por zona: el universo se calcula en cada corrida sobre todo archivo fuente vivo — motor y herramientas .py por AST (12 clases) y frontend .mjs/.js por examen textual espejo (H1 ruta de maquina, H2 literal de dominio, H9 programa literal), con linea exacta. Excluidos declarados: instalador/ (foto) e historia por ley ADR-069 (inventario contado, no defecto). Medido antes de gobernar sobre el arbol vivo: 157 archivos examinados; los unicos bloqueantes nuevos fueron 15 literales de ruta de maquina en 12 tools de medicion del frontend (corregidos en este mismo slice: la raiz del workspace ahora se deriva de import.meta.url con override por entorno, sin literales) y 4 spawns literales de los lanzadores (start.mjs abre el navegador por plataforma; session.mjs invoca powershell para backup-diff), adoptados por la whitelist JS declarada en el SSoT con su motivo (fila WHITELIST_ANTI_HARDCODEO_JS, fusionada en _whitelist sin tocar la fila historica). Criterio CRIT-069-1 enmendado con el alcance nuevo. Verificado en copia: amend + ANTI-HARDCODEO/F09/TALLER_WRITE_GOVERNED VERDE con el universo completo.

## ADR-HQ-CHECK54-TREE — check_54 reusa el árbol AST cacheado (sin re-parsear el motor)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** tgd_check_54 re-parseaba cada archivo del motor aunque F09/contract_scan ya había parseado y cacheado su árbol en el mismo proceso de validate. Ahora el barrido pasa arbol_cacheado(ruta) a _examinar_archivo (solo lectura: BFS/walk sin mutar el árbol) y _literales_semilla usa el mismo cache. Sandbox: detalle de hallazgos byte a byte idéntico antes/después; tiempo en caliente 1,19-1,34s -> 0,85-1,02s (la primera corrida paga el poblamiento, que en validate ya ocurrió en F09). Sin cambio de amplitud: mismas 12 clases, mismo veredicto.

## ADR-HQ-CHECKPOINTS-PRELOAD — CHECKPOINTS: precarga única por verificar() (cobertura/artefactos/cuerpos/findings/rowids)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** verificar() de checkpoints releía lo mismo varias veces: cobertura y artefactos por bloque con query por bloque en la cadena, cuerpos parseados en cadena y otra vez en artefactos, _canon dos veces por bloque, _existe+SELECT por artefacto, rowids por intervalo con _max_rowid repetido y conteo de abiertas por intervalo, y estado_sesiones dos veces entre verificar() y check(). Ahora _precargar_cp carga todo una vez y lo comparte (parametros opcionales _previo en las funciones publicas, firmas compatibles); _verificar_full devuelve problemas+reporte calculando estado_sesiones una sola vez. Sandbox: listas de problemas reales y plantadas (hash roto, cobertura borrada, sha roto) byte a byte identicas antes/despues; verificar() 1,92s -> 1,28s.

## ADR-HQ-CKPT-BISECT — Cobertura por bisect con excepcion de techo declarada

**Estado:** accepted · **Fecha:** 2026-12-09 · **Dominio:** arquitectura

**Decisión.** _no_cubiertos precuenta inicios ordenados y maximo prefijo de fines (bisect) en vez de any lineal por fila: defect_log 0,17 -> 0,02 s, equivalencia exhaustiva 300 trials sinteticos y problemas [] identicos (sha 4f53cda1...). El Propietario autorizo el 2026-12-09 aumentar el techo en vez de reescribir el modulo: tgd_checkpoints.py pasa a limite_tamano 60000 y limite_exports 72 en LIMITES_POR_ARCHIVO, con esta decision como nota F13.

## ADR-HQ-COBERTURA-CACHE — Cobertura instantanea: cache por GSH en el gateway (nunca rancia)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La Vista Motor tardaba segundos en pintar la cobertura porque cada visita reejecutaba tgd_cobertura por subproceso Python, aunque el mapa solo cambia cuando cambia el estado gobernado. Este slice cachea el mapa en el gateway indexado por la GSH viva leida de ssot_meta: misma GSH, mismo mapa, respuesta inmediata con desde_cache declarado; GSH nueva recalcula siempre, asi que la cache no puede quedar rancia por construccion. La vista rotula si el mapa viene de cache o recien calculado.

## ADR-HQ-COBERTURA-MAPA — tgd_cobertura: el mapa modulo/check <-> casos se genera, no se afirma

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Nueva herramienta consultiva tgd_cobertura.py (patron tgd_proceso/tgd_deps): por cada modulo del motor declara su via de ejercicio medida ? nominal (su nombre en las fuentes de la bateria), clausura de imports desde los entrypoints del flujo completo (bateria, validate, amend, preflight, package, regen, microtest, init y todo CLI con __main__ como raiz), entrypoint propio, o SIN_VIA ? y por cada check si corre con --solo en algun caso o via validate completo. El registro de checks se parsea del codigo vivo (lista CHECKS + appends + extend CHECKS_CAP/CHECKS_ADV con resolucion de re-exportes): 72/72 cuadran contra el import vivo, y SIN_VIA=0 sobre 96 modulos (36 nominal, 36 clausura, 24 entrypoint). Con --estricto sale 1 si aparece un SIN_VIA. Caso P49 (110->111, re-claveo COB): el mapa sobre la copia iguala el registro de tgd_validate importado de la misma copia. Esto cierra la parte medible de A3/B5: los huecos reales que el mapa senale en el futuro seran filas con nombre propio.

## ADR-HQ-COBERTURA-RETIRO — Retiro de capability_coverage: tabla gobernada sin un solo escritor en el arbol

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** capability_coverage estaba en TABLES (dump canonico y GSH) y en el DDL del registro de capacidades, con 0 filas en el taller y en un hijo fresco, y ningun INSERT en todo el motor (medido: ni un escritor). Una tabla gobernada sin productor no es cobertura de nada: es superficie de esquema que el hash protege y nadie usa. Retiro en tres piezas coordinadas: sale de TABLES en tgd_common, sale su CREATE del DDL de tgd_capability_registry, y la migracion v18 de la cadena del amend la dropea (retiro de la tabla dentro de la TX, SCHEMA_VERSION 17->18) para que las bases existentes converjan en el primer amend posterior ? el mismo patron idempotente de v17. Los checks de capacidad CAP-* no la leen (viven de capability_modules/checks/criteria/edges, que quedan intactos). Verificado en copia: amend C2, tabla ausente tras el commit y F09/H02/CAP-05 VERDE; la genesis fresca ya no la crea porque su DDL salio del registro.

## ADR-HQ-COTEJO-REGISTRO — Cotejo unico cambio->registro en el proceso y limpieza de copias a >=1 dia

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Los cambios se observaban sin saber si quedaban registrados: los hallazgos nacen solo por la puerta (uno por changeset gobernado) y nada cotejaba en un solo punto el ultimo cambio contra su registro. tgd_proceso suma la fila cotejo_registro: ultimo changeset aplicado vs ultimo hallazgo (si el cambio es mas nuevo que el hallazgo, PENDIENTE antes de seguir), frontend vivo contra su sha gobernado en store_records (delta sin gobernar) y modulos sobre el techo por defecto contra su excepcion declarada en LIMITES_POR_ARCHIVO (F09 verifica cada uno contra su techo: la excepcion es declarada, no un pase silencioso; medido 6 sobre default, 6 con excepcion, 0 sin ella). De paso, la limpieza de copias del sandbox pasa de umbral >=7 dias (que nunca disparaba: 1185 copias <7d) a >=1 dia, y se ejecuta.

## ADR-HQ-D1-NOMBRES — Nombres que no colisionan: patrones del vault (30) vs formas operacionales (89 en BD)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La metrica publica 'Patrones' mostraba el conteo del vault curado (30 en TGD_Pattern_Vault.json) mientras la BD sostiene 89 formas operacionales activas que el arbiter verifica: dos numeros reales con la misma palabra, ilegibles para cualquier lector (y para cualquier modelo entrenado con la superficie). Correccion de superficie en catalog.mjs: la metrica existente se renombra 'Patrones del vault' con su detalle y fuente citados, y se publica la hermana 'Formas operacionales' con el conteo vivo de system_patterns activas desde la BD y el mismo check PATTERN. Sin cambios de datos: solo nombres y una consulta de conteo ya disponible en el catalogo.

## ADR-HQ-D6-TELEMETRIA — Telemetria de familias real: segundos por caso desde el JSON de f15/f16 al worker

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La bateria rendia los tiempos de las familias f15/f16 como ~0 en cada corrida: el worker en ruta de cache de familia devuelve al instante y su pared era el numero publicado, mientras el JSON del subproceso de la familia ni siquiera traia segundos por caso. Correccion en dos piezas cohesivas: (1) _ejecutar_una de tgd_battery_f15 y tgd_battery_f16 mide cada caso y emite segundos en su JSON; (2) _worker en tgd_battery_parallel usa ese segundos real cuando el caso viene de la cache de familia (con fallback a su pared si el campo no existe). El camino serial no cambia (ya media la pared incluyendo el subproceso). Verificado en snapshot: familia f15 corrida real y worker P28.04 con cache -> segundos=10.8 (antes ~0.0).

## ADR-HQ-DATASET-BENCH-VISIBLE — Benchmark y salud-puerta visibles en Auditoria (falsos verdes a la vista)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** La seccion Dataset de Auditoria (UI3 #2182) mostraba salud y export vigente, pero la linea base de adjudicacion —el benchmark sin entrenar con su tasa de falsos verdes— solo existia en la terminal del motor. Ahora: (1) el gateway suma al GET /api/dataset el campo benchmark llamando al motor con --benchmark --json (funcionalidad ya gobernada en D3 #2181; este slice no toca el motor), con benchmark=null declarado si la llamada falla; (2) la vista pinta el bloque Benchmark base (mayoria y heuristica: exactitud, falsos verdes con %, n_test) encabezado por la regla de que la metrica que manda es falsos verdes, y una fila salud-puerta con agente_id vacio (total y ultimos 100) y battery_proof con sha sobre el total de specs. Verificado en sandbox: node --check en ambos archivos, --benchmark --json del motor con claves medidas (split train 1593/test 399; mayoria FV=23 5.76%; heuristica FV=9 2.26%) y amend completo en copia desechable. El endpoint en vivo se confirma tras reiniciar el gateway con este codigo.

## ADR-HQ-DATASET-DEDUP — Exportacion de dataset deduplicada por spec_sha con estadisticas de contaminacion en el manifiesto

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La exportacion v1 incluia las 2013 specs con sus 29 duplicadas por sha (mismo contenido re-aplicado en distintos changesets), inflando su peso en cualquier entrenamiento. Ahora specs.jsonl deduplica por spec_sha256 (conserva la primera aparicion) y el manifiesto declara specs_duplicadas_excluidas, el rango temporal de las specs y cuantas contienen rutas de maquina (C:\Users: 2 medidas, tambien escapadas en el JSON crudo) ? estadisticas de descontaminacion sin borrar evidencia: las duplicadas siguen en la BD gobernada, solo salen de la foto de entrenamiento. El resumen declara unicas_sha256 junto al total y el caso P43 aserta la exportacion contra las unicas. Medido antes de gobernar: exportacion de prueba con 1984 unicas / 29 duplicadas / 2 con ruta, y P43 conforme en vivo con la asercion actualizada.

## ADR-HQ-DATASET-EJEMPLOS — Ejemplos de adjudicacion versionados: entrada/contexto/salida/provenance/split + descontaminacion asertada

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La exportacion v2 convierte las fuentes en EJEMPLOS de tarea: una fila ejemplos_adjudicacion.jsonl por spec unica con entrada (sha, expect_hash, operaciones, muestra de impacto, con_battery_proof), contexto minimo de base (criterios en la spec y contratos tocados desde su impacto), salida (estado del changeset), provenance declarada (puerta) y split temporal train/test por orden de changeset (corte al 80%) ? el par spec->resultado deja de reconstruirse a mano cruzando tablas. Descontaminacion: toda fila exportada pasa por redactado de rutas de maquina (C:\Users\<usuario> -> <HOME>) con conteo en manifiesto (rutas_redactadas=7 medidas) y asercion posterior rutas_post_redaccion=0 que ABORTA la exportacion si queda alguna (el detector v2/v3 discrepo en su momento ?0 frente a 2 con specs.jsonl identico? por el backslash escapado del JSON y las formas con barra: corregido por codepoints y verificado contra el conteo SQL independiente). Benchmark base SIN entrenar ningun modelo (--benchmark): split temporal 80/20 (test n=398) mayoria siempre-aplicado accuracy 0.9447 pero 22 falsos verdes (5.53%); heuristica sin battery_proof accuracy 0.3015 con 8 falsos verdes (2.01%) ? la linea base honesta contra la que medir cualquier mejora futura es la tasa de falsos verdes, no la exactitud. Salud como puerta: el resumen suma agente_id vacio (historico y recientes100), battery_proof estructurado (clave y con sha, 26.2% medido), defect_log (parado 2026-12-02, 3638 detalles truncados a 400) y contenidos repetidos entre hallazgos como informacion declarada, no como ruido oculto. Verificado en copia: P43 actualizada conforme (ejemplos==unicas, rutas_post=0, split presente) y ANTI-HARDCODEO verde sobre el regex por codepoints.

## ADR-HQ-DATASET-FORMATOS — Exportacion en tres formatos: jsonl, json y csv desde el mismo exportador

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** exportar() acepta formato jsonl|json|csv (stdlib puro: sin dependencias nuevas, el motor sigue sin terceros). jsonl = comportamiento historico (1 objeto por linea); json = array unico; csv = columnas por union de claves con dicts/listas serializados como JSON en la celda. La redaccion de rutas de maquina sigue siendo pre-serializar sobre los objetos, y la asercion rutas_post_redaccion==0 recorre los archivos escritos en cualquier formato: un formato nuevo no puede bypassear la descontaminacion. El manifiesto declara formato y los nombres llevan la extension correspondiente; formato desconocido aborta con ValueError (CLI con choices). P43 extendida: exporta los tres formatos en la copia y exige el mismo conteo de specs unicas y post=0 en cada uno. Verificado: exports csv/json de prueba (specs=1995, post=0), csv releido con csv.reader (81 recibos con header), P43 conforme en snapshot.

## ADR-HQ-DATASET-FORMATOS-UI — Formato de exportacion elegible en Auditoria: JSONL, CSV o JSON

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El boton de exportar de la seccion Dataset siempre exportaba JSONL: el formato era fijo aunque el motor ya sabe escribir csv y json (slice de formatos del motor). Ahora la vista ofrece un selector JSONL/CSV/JSON junto al boton, y el gateway valida el formato pedido (jsonl|json|csv; cualquier otro valor recibe DATASET_FORMATO_INVALIDO, nunca un default silencioso en una exportacion explicita) y lo pasa al motor con --formato. La respuesta declara la version creada y el formato usado; el manifiesto de cada version ya trae su campo formato. Verificado en sandbox: node --check en ambos archivos y amend completo en copia desechable; el endpoint en vivo (export csv real) se confirma tras reiniciar el gateway.

## ADR-HQ-DATASET-HEALTH — Salud del dataset de entrenamiento: auditoria de ruido y exportacion depurada versionada

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Nuevo modulo tgd_dataset_health.py: audita en solo lectura la data que el taller ya construyo sin llamarla asi (2011 specs completas con su resultado, 2145 pasos de razonamiento sobre 525 hallazgos, 81 recibos del juez externo con score/confidence, 338 rechazos codificados, 569 propuestas de patron con motivo, 2514 hallazgos) y nombra el ruido con conteos: medido hoy, UNA sola clase real (110 hallazgos sin veredicto, 4.4%) y cero en todas las demas fuentes. Con --exportar escribe el dataset depurado (JSONL por fuente + manifiesto con sha256 por archivo y GSH) excluyendo el ruido con filtros declarados ? la salud se integra al checklist del proceso (tgd_proceso, seccion dataset_health). Caso de bateria P43 permanente (denominador 104->105, re-claveo de seleccion en tgd_testsel): ruido plantado en copia (recibo sin modelo servido via sesion del motor de la copia; paso vacio sobre mini-BD sin guardas) cazado por el auditor y excluido de la exportacion con manifiesto. Evaluacion completa (inventario, por que la estructura sirve para entrenar y mejoras propuestas: dedup por spec_sha, particion temporal, descontaminacion, balanceo, cierre del ruido en origen, versionado) en estado/HQ_234/DATASET_EVAL.md. La exportacion es de uso interno (contiene textos del proyecto): no es dato publico.

## ADR-HQ-DATASET-JEV-EXCL — Export sin el veneno JEV: las evaluaciones sin score quedan fuera, declaradas

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La exportacion depurada incluia crudas las evaluaciones JEV legadas sin score (7 filas APROBADO con score NULL: el juez no estaba disponible y aun asi quedaron como veredicto). Como etiqueta de entrenamiento serian veneno: ensenarian 'aprobado' sin evidencia. Ahora exportar() las excluye (WHERE score IS NOT NULL, ademas del filtro de contradictorias ya existente) y el manifiesto declara jev_sin_score_excluidos con el conteo exacto (7 medido). P43 actualizada: exige que el conteo del manifiesto iguale el COUNT SQL de la copia. Verificado en sandbox: export de prueba evaluaciones=6 (13-7) con post=0, y P43 conforme en snapshot (7==7).

## ADR-HQ-DATASET-REGISTRO — Cada version real del dataset queda registrada en ssot_meta al exportar

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Las versiones DATASET_vN vivian solo como carpetas en estado/: ninguna consulta a la BD podia decir que versiones existen, con que GSH o en que formato. Ahora exportar() registra cada version REAL (destino estado/DATASET_vN) en ssot_meta bajo dataset:<version> con gsh, formato, conteos por archivo y sha del manifiesto, en la misma operacion de exportar (sesion de escritura del motor; si el registro falla, la exportacion se declara incompleta). Los destinos de prueba (tmp, BATOPT_EXP, copias de bateria) NO registran: la condicion es la ruta declarada, y P43 lo aserta contando las claves antes y despues de sus exportaciones de prueba en la copia. Es diario (fuera del GSH): registrar un export no invalida el expect_hash de ningun agente en vuelo. Verificado en copia: destino estado/DATASET_v99 dentro de la copia deja su fila solo en esa BD. Techo de tgd_battery_f11d declarado en 80000 en este slice (79005B medidos con la asercion D4 en P43).

## ADR-HQ-DATASET-VIGENTE — Dataset vigente por numero de version: DATASET_v10 ya manda (v9 no tapaba a v10)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Al exportar DATASET_v10 (2409 unicas, registrada en ssot_meta), tanto el gateway como la fila dataset_vigente del proceso seguian declarando v9 como vigente: el orden era lexicografico y 'v9' > 'v10' como texto. Este slice ordena por el numero de version en ambos sitios (server.mjs datasetVigente y tgd_proceso dataset_vigente). Medido tras el arreglo: proceso declara v10 con delta 0. La exportacion dejo el validate en rojo interim (meta reescrita fuera de TX: H01/NEW-02), que este mismo govern re-ancla (contract_sync en TX + regen re-publica manifiesto) dejando 73/73, como paso con v9 en su slice.

## ADR-HQ-DATASET-VISIBLE — Dataset visible en Auditoria: salud por fuente, conexiones para entrenar y exportacion versionada desde la UI

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** La salud del dataset era un informe de terminal: nadie la veia en la superficie gobernada. Ahora Auditoria monta la seccion Dataset para entrenamiento con tres piezas verificables: (1) salud por fuente medida en vivo via /api/dataset (el motor tgd_dataset_health en solo lectura: specs unicas por sha, pasos con/sin, recibos, rechazos, patrones y el ruido total con su clase), (2) como se conecta cada fuente para post-entrenamiento (spec->resultado, razonamiento->hallazgo, recibos y rechazos enlazados a su spec por sha) con los conteos reales, y (3) boton de exportacion que crea la siguiente version depurada en estado/DATASET_vN via /api/dataset/export (el gateway invoca al motor; escribe solo en estado/, como las propuestas, y nunca en la BD gobernada). El endpoint de salud reutiliza datasetVigente() del manifiesto vigente (version, gsh, duplicadas, split temporal y rutas post-redaccion). Verificado: node --check en ambos archivos, la UI sirviendo audit.mjs nuevo desde disco con la seccion presente, y la logica de exportacion ya probada via motor en D3 (DATASET_v2 con dedup y rutas_post=0). El endpoint en vivo se confirma tras reiniciar el gateway con este codigo, declarado en la tarea.

## ADR-HQ-DATOS-VIVOS — Alarma de datos viejos: SIN VIVO con antiguedad si el SSE se corta

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Con el refresco automatico, el riesgo nuevo es mostrar una foto vieja como si fuera viva cuando el canal SSE muere. Este slice declara la frescura en la chrome: si el stream de estado se corta, el punto pasa a error y el rail muestra SIN VIVO con la hora de los datos y su antiguedad en segundos (refrescada cada 5 s); cualquier mensaje de estado o actividad posterior limpia la alarma sola. Asi, una vista congelada se reconoce al instante y nunca se confunde con el estado vivo.

## ADR-HQ-DELIVERY-ESTATICO — tgd_delivery adoptado: import estatico en amend (consumo visible en el grafo)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** tgd_cycle_audit resulto huerfano real y se retiro en A2a; tgd_delivery es el caso contrario medido uno a uno: tgd_amend lo consumia via __import__ en dos sitios (registro de la op delivery_insert y preparar_schema_v17 dentro de la tx), invisible para el grafo de contratos y para cualquier clausura de imports. El modulo solo importa tgd_common, asi que el import estatico en la cabecera de tgd_amend no crea ciclo (verificado por AST y en ensayo). Con esto su consumidor queda declarado en el contrato (fanout de amend +1, re-anclado por contract_sync de este changeset) y ningun analisis futuro lo marcara huerfano por error. tgd_capability_registry sigue con __import__ en dos sitios: queda para su propia evaluacion uno a uno (su grafo de imports es otro).

## ADR-HQ-DELTA-GOB — Gobernanza del delta de la negativa controlada de escritura

**Estado:** accepted · **Fecha:** 2026-12-06 · **Dominio:** arquitectura

**Decisión.** La escritura directa en 10_Frontend/README.md fue cazada como ROJO por TALLER_WRITE_GOVERNED. El delta se gobierna con store_record file:<ruta> que ancla sha256 y changeset, con battery_proof; no se amnistía ni se oculta.

## ADR-HQ-DEPS-CLI — tgd_deps: dependencias superiores/inferiores/horizontales para el agente antes de la spec

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Consulta rapida de dependencias en 0.18s por nodo desde dependencies activas y contracts: INFERIORES (directas salientes), SUPERIORES (entrantes directas + cierre transitivo, que es lo que un cambio puede romper y debe ir en impacto.nodos segun ADR-031) y HORIZONTALES (co-dependientes). Sandbox en vivo: salida identica al SQL directo independiente en tgd_battery.py (13 superiores directos, 182 transitivos), tgd_contract_scan.py (hub: 15 directos) y ADR-033; nodo inexistente sale con codigo 2 y candidatos. La tarjeta de arranque (tgd_agents_card, seccion Comandos) ahora ordena correr tgd_deps ANTES de escribir la spec: la obligacion ya existia en la pared de preflight (impacto incompleto = rechazo), esto la hace cumplible en segundos en vez de reconstruir el grafo a mano. contract_sync raiz incluido para derivar la arista usa del modulo nuevo (patron #2142). Sin escritura: conexion solo lectura.

## ADR-HQ-DICT-JSON — Registros JSON estructurados fuera de la amnistía de tokens del diccionario

**Estado:** accepted · **Fecha:** 2026-12-06 · **Dominio:** arquitectura

**Decisión.** La baseline y las correcciones file:<ruta> de TALLER_WRITE_GOVERNED son JSON con esquema: sus campos son dato estructurado, no átomos del lenguaje del diccionario. La amnistía ADR-012 §9 sigue exigible para composiciones en prosa; la exención se limita a JSON parseable y se declara con contrato y batería.

## ADR-HQ-DRILL-FRESH — Frescura visible del drill de restauración con alerta a 90 días

**Estado:** accepted · **Fecha:** 2026-12-06 · **Dominio:** arquitectura

**Decisión.** El drill de restauración se muestra con días transcurridos desde el artefacto HG_DRILL_*.json más nuevo (mtime declarado), alerta ROJA si supera 90 días y ámbar entre 61 y 90, siempre con el sha256 del artefacto. La función drillState es pura para que el umbral se verifique con fecha simulada sin tocar la evidencia real.

## ADR-HQ-DSH-DETECTION — Deteccion DSH incorporada en el gateway sin degradar OpenCode (expand acotado)

**Estado:** superseded · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Auditoria en vivo (capturas del Propietario, 2026-12-13): la vista Harness declaraba OpenCode 99% (score 8: env OPENCODE_SESSION_ID+OPENCODE, configs y marker) mientras la sesion activa corre en DeepSeek Harness, y la vista Sesion cargaba lento. Causa medida: el gateway (127.0.0.1:7433, PID 3876, hijo de start.mjs 13524 con el lanzador ya muerto) heredo al arrancar el entorno OPENCODE_* de su shell; su cadena de procesos ya no contiene a ningun harness y el score por entorno (x3) dominaba. Ademas, collectLogSignals con el adaptador dsh tardaba >50s en sandbox y >120s (timeout) en vivo: expand() reescaneaba el directorio base en cada recursion sobre ~/.dsh. Este slice (una preocupacion: deteccion DSH viable) suma las senales reales de DSH en harness.mjs (env DSH_PROFILE/PROFILE_DIR/INSTALL_DIR/NODE_EXECUTABLE, proceso DeepSeek Harness/dsh-desktop-host en cadena y en lista, candidatos de config reales del perfil desktop en vez del inexistente ~/.dsh/config.json) y reparte el peso: la cadena de ancestros vale 6 (simetrico para todos los harnesses; OpenCode intacto donde se lanza desde OpenCode), los procesos sueltos en maquina bajan de 2 a 1. En adapters.json la entrada dsh se renombra DeepSeek Harness (dsh) y sus log_globs pasan a rutas concretas poco profundas (sesiones .jsonl.zstd y logs del plugin-manager). En adapters.mjs, expand() hace una sola caminata acotada (profundidad 6, 3000 dirs, sin node_modules) con regex de ruta completa: dsh 48ms en vivo (antes >120s) y opencode 0ms con el mismo resultado. Ensayo en copia desechable (SANDBOX_DSHDET.log): opencode_only huerfano detecta opencode 7>3 (sin degradacion), dsh_only detecta dsh 24>1, ambos entornos con cadena DSH detecta dsh 15>7 (relanzamiento del gateway desde shell DSH con entorno heredado). Ningun adaptador se elimina ni se degrada: los 6 (opencode, claude-code, codex, cursor, dsh, generic) permanecen; el hijo hereda via molde.

## ADR-HQ-DSH-DETECTION-FECHA — Deteccion DSH incorporada en el gateway sin degradar OpenCode (expand acotado) — fecha corregida

**Estado:** accepted · **Fecha:** 2026-12-13 · **Dominio:** arquitectura

**Decisión.** Auditoria en vivo (capturas del Propietario, 2026-12-13): la vista Harness declaraba OpenCode 99% (score 8: env OPENCODE_SESSION_ID+OPENCODE, configs y marker) mientras la sesion activa corre en DeepSeek Harness, y la vista Sesion cargaba lento. Causa medida: el gateway (127.0.0.1:7433, PID 3876, hijo de start.mjs 13524 con el lanzador ya muerto) heredo al arrancar el entorno OPENCODE_* de su shell; su cadena de procesos ya no contiene a ningun harness y el score por entorno (x3) dominaba. Ademas, collectLogSignals con el adaptador dsh tardaba >50s en sandbox y >120s (timeout) en vivo: expand() reescaneaba el directorio base en cada recursion sobre ~/.dsh. Este slice (una preocupacion: deteccion DSH viable) suma las senales reales de DSH en harness.mjs (env DSH_PROFILE/PROFILE_DIR/INSTALL_DIR/NODE_EXECUTABLE, proceso DeepSeek Harness/dsh-desktop-host en cadena y en lista, candidatos de config reales del perfil desktop en vez del inexistente ~/.dsh/config.json) y reparte el peso: la cadena de ancestros vale 6 (simetrico para todos los harnesses; OpenCode intacto donde se lanza desde OpenCode), los procesos sueltos en maquina bajan de 2 a 1. En adapters.json la entrada dsh se renombra DeepSeek Harness (dsh) y sus log_globs pasan a rutas concretas poco profundas (sesiones .jsonl.zstd y logs del plugin-manager). En adapters.mjs, expand() hace una sola caminata acotada (profundidad 6, 3000 dirs, sin node_modules) con regex de ruta completa: dsh 48ms en vivo (antes >120s) y opencode 0ms con el mismo resultado. Ensayo en copia desechable (SANDBOX_DSHDET.log): opencode_only huerfano detecta opencode 7>3 (sin degradacion), dsh_only detecta dsh 24>1, ambos entornos con cadena DSH detecta dsh 15>7 (relanzamiento del gateway desde shell DSH con entorno heredado). Ningun adaptador se elimina ni se degrada: los 6 (opencode, claude-code, codex, cursor, dsh, generic) permanecen; el hijo hereda via molde.

**Nota de enmienda.** Correccion de fecha: el tooling de gobierno fijo 2026-12-10 en vez de la fecha real de aplicacion (2026-12-13); contenido tecnico intacto, correccion solo de fecha via sustituta porque la decision es inmutable.

## ADR-HQ-DSH-PLUGINS-SCAN — Deteccion DSH escanea los plugins del perfil y la vista los refleja

**Estado:** accepted · **Fecha:** 2026-12-13 · **Dominio:** arquitectura

**Decisión.** Pedido del Propietario tras DSHDET: DSH trabaja con plugins y, cuando se detecta DSH, el sistema debe escanear los plugins que usa y reflejarlos, sin degradar a OpenCode ni a los demas harnesses (sus caracteristicas agnosticas se conservan). En gateway/harness.mjs, detectHarness ahora lee el perfil activo (DSH_PROFILE_DIR o ~/.dsh/profiles/<DSH_PROFILE|desktop>/package.json, via el readJson existente, sin red) y publica sus bundles en tres sitios: la evidencia del harness dsh como bundles:N, per_harness[dsh].plugins con la lista, y summary.dsh_plugins con el conteo. En ui/views/harness.mjs, el detalle por harness pinta una fila plugins solo cuando la lista no esta vacia; OpenCode y el resto quedan visualmente igual. Medido en espejo desechable (SANDBOX_PLUGINS.log): detectado dsh con bundles:29, plugins 29 == los 29 bundles del perfil real medidos por separado, node --check 0 en ambos archivos. Sin perfil legible, la lista sale vacia y declarada (sin inventar plugins).

## ADR-HQ-DSHDET-GOBIERNO — Gobierno de archivos DSHDET: ancla sha de los 3 archivos del slice en tgd_taller_write

**Estado:** superseded · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El slice ADR-HQ-DSH-DETECTION (#2607) aplico por la puerta con COMMIT y dejo validate ROJO 72/73 por TALLER_WRITE_GOVERNED: 3 archivos con delta sin changeset (10_Frontend/adapters.json, 10_Frontend/gateway/adapters.mjs, 10_Frontend/gateway/harness.mjs). Causa medida en tgd_taller_write_gate: el esperado sale de la BASELINE (cs 1988) mas los registros file:<ruta> de store_records tgd_taller_write; el slice #2607 no escribio esos registros. Este slice correctivo no toca codigo: ancla con store_record_upsert el sha256 ya ensayado en sandbox de los tres archivos (adapters.json d6fc7940d18f8b1d7878ded213cef2fbe8882a664f2660e6b93c48c345adc18c; adapters.mjs d17a58dcfbcf2282931081a661507ad6fc84e5e92c2a52ca7006075288062dca; harness.mjs 61f7d99083dada3c9fdb8a6196d983d4e9e323e79550f388f3c232980b654454), con ref_decision a esta decision. Sin amnistia: el delta se gobierna declarandolo, no se oculta; si un sha difiriera del archivo vivo, el check seguiria ROJO.

## ADR-HQ-DSHDET-GOBIERNO-FECHA — Gobierno de archivos DSHDET: ancla sha de los 3 archivos del slice en tgd_taller_write — fecha corregida

**Estado:** accepted · **Fecha:** 2026-12-13 · **Dominio:** arquitectura

**Decisión.** El slice ADR-HQ-DSH-DETECTION (#2607) aplico por la puerta con COMMIT y dejo validate ROJO 72/73 por TALLER_WRITE_GOVERNED: 3 archivos con delta sin changeset (10_Frontend/adapters.json, 10_Frontend/gateway/adapters.mjs, 10_Frontend/gateway/harness.mjs). Causa medida en tgd_taller_write_gate: el esperado sale de la BASELINE (cs 1988) mas los registros file:<ruta> de store_records tgd_taller_write; el slice #2607 no escribio esos registros. Este slice correctivo no toca codigo: ancla con store_record_upsert el sha256 ya ensayado en sandbox de los tres archivos (adapters.json d6fc7940d18f8b1d7878ded213cef2fbe8882a664f2660e6b93c48c345adc18c; adapters.mjs d17a58dcfbcf2282931081a661507ad6fc84e5e92c2a52ca7006075288062dca; harness.mjs 61f7d99083dada3c9fdb8a6196d983d4e9e323e79550f388f3c232980b654454), con ref_decision a esta decision. Sin amnistia: el delta se gobierna declarandolo, no se oculta; si un sha difiriera del archivo vivo, el check seguiria ROJO.

**Nota de enmienda.** Correccion de fecha: el tooling de gobierno fijo 2026-12-10 en vez de la fecha real de aplicacion (2026-12-13); contenido tecnico intacto, correccion solo de fecha via sustituta porque la decision es inmutable.

## ADR-HQ-ENCODING-CHECK — Detector de encoding en el arbol: caza UTF-16/mojibake antes del falso negativo

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Un falso negativo real de esta jornada (marcador con acento buscado como texto sobre un artefacto leido con otro codec) concluyo ?no esta? cuando si estaba: la comprobacion miente y nadie la nota. Nuevo modulo tgd_encoding_check.py que escanea el arbol (texto: BOM UTF-16, UTF-8 invalido, nulos, reemplazos U+FFFD y patrones de mojibake construidos por codepoints para no auto-detectarse) y sale con codigo 1 si hay hallazgos. Baseline medida en el arbol vivo: 13 hallazgos preexistentes declarados (mojibake historico en tgd_battery_f16 y su copia del molde, vistas generadas desde textos de decisiones con mojibake, measure_cwv y text.mjs) ? el detector los nombra; limpiarlos es slice posterior por archivo con su equivalencia. Caso de bateria P41 permanente (denominador 102->103, re-claveo de seleccion en tgd_testsel) y orden en la tarjeta de arranque: correrlo ANTES de afirmar un verificado por texto. contract_sync raiz para derivar la arista usa a tgd_common (canon de rutas).

## ADR-HQ-ENLACE-PROCEDENCIA — Enlaces profundos evento->procedencia: Auditor?a e Atlas abren el origen exacto

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Reportado por el Propietario: desde el detalle de un evento, 'ver checks y procedencia en Auditoria' solo cambiaba de modulo y 'ver en el Atlas' perdia el nodo (la regex de refs solo capturaba ADR-<digitos>, nunca ADR-HQ-*). Este slice cablea el destino exacto: incidente o changeset enlazan a #/audit?incidente=<finding o su HQ-ADV-<cs>> y Auditoria abre ese expediente; negativa enlaza a #/audit?negativa=<codigo> con scroll a la seccion de negativas; check enlaza a #/audit?metrica=battery abriendo el drawer de esa metrica; y el Atlas recibe ?nodo=<id> desde refs completas o desde artifact decisions#<id>. La procedencia deja de ser un indirecto generico.

## ADR-HQ-EVENTOS-VIVOS — Eventos vivos de decisiones y checks en Sesion (sin retirarlos: alimentarlos)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Diagnostico medido: en la ventana de 600 eventos habia 0 decisiones y 0 checks, aunque los totales por tipo declaran decision=524 y check=10. Causa: los branches salian solo de audit_reasoning historico y los checks solo de nueve ficheros de evidencia antiguos; las decisiones nuevas de cada slice y las corridas nuevas nunca entraban, y lo historico quedaba fuera del corte por fecha. Son mecanismos del ecosistema y se quedan: este slice los alimenta. Las ultimas 400 decisiones de la tabla entran como eventos decision con su branch (titulo, texto, decisions#id; ts = fecha al mediodia UTC, declarado porque la tabla no guarda hora), el ultimo log BATERIA_V62_FINAL entra como evento check de hoy con su N/N real, y la ventana garantiza hasta 3 representantes recientes por tipo aunque la fecha los deje fuera del limite.

## ADR-HQ-EXTRAER-HASH — extraer_contrato reusa el hash AST cacheado (sin re-hashear)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** extraer_contrato calculaba _sha_desde_arbol(tree) siempre, aunque ast_sha256 ya habia calculado y cacheado ese mismo hash en el proceso (doble hash por archivo en F09 y en cada amend con contract_sync). Ahora hash_codigo sale de ast_sha256(ruta): mismo valor por construccion (misma funcion sobre el mismo arbol), cache-hit tras el primer calculo. Sandbox: huellas de contrato identicas en 89/90 archivos (la unica distinta es tgd_contract_scan.py por su propio edit, que re-ancla contract_sync) y extraccion x90 en caliente de 1,09s a 0,26s.

## ADR-HQ-EXTRAER-TREE — extraer_contrato reusa el árbol AST cacheado (sin re-parsear)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** tgd_contract_scan.extraer_contrato re-parseaba cada archivo aunque ast_sha256 ya había parseado y cacheado su árbol en el mismo proceso. Ahora usa arbol_cacheado(ruta) (el texto se sigue leyendo solo para la cabecera). El árbol se solo-lee (walk + body), nunca se muta. Medido en sandbox: huella de contrato idéntica en 89/90 archivos (la única distinta es tgd_contract_scan.py por su propio edit, que re-ancla contract_sync) y tiempo de extracción x90 de 1,36s a 0,92s con la caché caliente en ambos casos. Sin cambio de amplitud: mismos contratos, mismo veredicto.

## ADR-HQ-FAM-OVERLAP — Batería: familias f15/f16 solapadas con el pool (worker por PID)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** tgd_battery_parallel corría las familias f15/f16 en serie ANTES del pool (medido: 28s + 184s de pared muerta). Ahora ambas corren en hilos concurrentes mientras el pool ejecuta los demás tests; los tests de familia (P28.*, P29-P34) se envían solo con la cache lista. El worker además resuelve la prueba por PID (no por índice): el índice del padre solo ordena. Sin cambio de amplitud: mismas pruebas, misma cache por corrida, mismo ataque a copia propia por test. Sandbox en copia con subconjunto de 5 tests (P01/P06/P13/P28.04/P29): 5/5 conformes en 208s.

## ADR-HQ-FAM-PARALELAS — Batería: familias f15/f16 en paralelo entre sí (solape con pool descartado por medido)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Corrección del solape de #2092, descartado por medido: en la batería final completa la familia f16, compitiendo con 8 workers sobre 4 núcleos, superó su timeout de 900 s y la corrida murió sin veredicto (rc=1). La forma segura conserva la mitad del ahorro: f15 y f16 corren en hilos concurrentes ENTRE SÍ antes del pool (ahorro: la más corta deja de sumar en serie), con la máquina dedicada a ellas como hasta ahora, y los tests de familia entran al pool con la cache lista (H11 intacto). Sandbox en copia: subconjunto de 5 tests 5/5 en 212s. El worker por PID de #2092 se conserva.

## ADR-HQ-FIX-P2711-FECHA — Bateria P27.11 hermetico: llave mock del caso sin depender del entorno — fecha corregida

**Estado:** accepted · **Fecha:** 2026-12-13 · **Dominio:** arquitectura

**Decisión.** La bateria serial FINAL52 (117/118, unico fallo P27.11) y la corrida del paquete (117/118 fail-closed) midieron la misma causa: el caso P27.11 intercepta J.llamar_endpoint con un score 7.5 fuera de rango, pero evaluar_spec corta a jev_sin_configurar cuando cfg[TGD_JEV_API_KEY] esta vacia, antes de llamar al transporte interceptado. El caso dependia asi de que el proceso lanzador tuviera una llave ambiental (en el entorno OpenCode del operador FINAL50 la habia; en DSH no). Fix de una linea en el propio caso: cfg[TGD_JEV_API_KEY] se completa con un valor mock sin red (bateria-mock-sin-red) solo si falta. Cero semantica JEV nueva: el rango [0,1] se valida en el extractor y en evaluar_spec igual que antes; P27.9 (sin --api) y P27.1 (mock por respuesta) verificados vecinos en verde (aislados 3/3 sobre copias). La bateria deja de heredar secretos del entorno: la llave real sigue viviendo solo fuera del repo cuando se usa de verdad.

**Nota de enmienda.** Correccion de fecha: el tooling de gobierno fijo 2026-12-10 en vez de la fecha real de aplicacion (2026-12-13); contenido tecnico intacto, correccion solo de fecha via sustituta porque la decision es inmutable.

## ADR-HQ-FIX-P2711-HERMETICO — Bateria P27.11 hermetico: llave mock del caso sin depender del entorno

**Estado:** superseded · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La bateria serial FINAL52 (117/118, unico fallo P27.11) y la corrida del paquete (117/118 fail-closed) midieron la misma causa: el caso P27.11 intercepta J.llamar_endpoint con un score 7.5 fuera de rango, pero evaluar_spec corta a jev_sin_configurar cuando cfg[TGD_JEV_API_KEY] esta vacia, antes de llamar al transporte interceptado. El caso dependia asi de que el proceso lanzador tuviera una llave ambiental (en el entorno OpenCode del operador FINAL50 la habia; en DSH no). Fix de una linea en el propio caso: cfg[TGD_JEV_API_KEY] se completa con un valor mock sin red (bateria-mock-sin-red) solo si falta. Cero semantica JEV nueva: el rango [0,1] se valida en el extractor y en evaluar_spec igual que antes; P27.9 (sin --api) y P27.1 (mock por respuesta) verificados vecinos en verde (aislados 3/3 sobre copias). La bateria deja de heredar secretos del entorno: la llave real sigue viviendo solo fuera del repo cuando se usa de verdad.

## ADR-HQ-FIXH9-CANCELAR — FIXH9: cancelar el paquete con guarda de plataforma (check54 limpio)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El slice CANCEL (#2567) entro por la puerta pero dejo el validate ROJO 72/73: check54 H9 cazo el programa literal taskkill en execFile (server.mjs) como subproceso sin guarda. No se amnistia: este slice lo corrige eligiendo el programa por plataforma en variable (win32: taskkill /T /F para matar el arbol; resto de plataformas: SIGTERM al hijo), misma semantica de cancelacion y H9 limpio como el resto del gateway (PYEXE por variable).

## ADR-HQ-FIXLIB-POOL — FIXLIB: wrappers _liberar_copia por modulo en f10/f11 (FINAL41 cazado en seco, nada roto en vivo)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El paquete FINAL41 aborto fail-closed (89/118, nada empaquetado) ANTES de empaquetar: la migracion de liberaciones del slice RESET dejo B._liberar_copia(tmp) en f10/f11, donde B es import perezoso dentro de _copia() y no existe a nivel de modulo en los casos (NameError B en P23/P24/P25). El pool en si no fallo: los demas familias pasaron y los casos aislados f11._p25_1 y f10._p24_8 dan True con el arreglo. Este slice restaura el patron de la casa: wrapper _liberar_copia por modulo con import perezoso dentro (como _copia() en f8/f10/f11) y llamadas sin prefijo en f10/f11. La equivalencia completa la exige el paquete FINAL42 (118/118); si volviera a fallar, el pool se revierte por la puerta conservando el resto de OPT.

## ADR-HQ-FIXLIB2-POOL — FIXLIB2: wrappers _liberar_copia en f8/f9 (mismo patron perezoso, FINAL42 cazado en seco)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El paquete FINAL42 aborto fail-closed (12 casos, nada empaquetado): los casos de f8/f9 (P23.8-P24.6, P24.9/P24.10) quedaron con B._liberar_copia sin B a nivel de modulo, porque su import de tgd_battery tambien es perezoso dentro de _copia() - el mismo defecto que FIXLIB arreglo en f10/f11 y que mi auditoria inicial dio por bueno al ver el import en las primeras lineas. Este slice aplica el mismo patron de la casa en f8/f9: wrapper _liberar_copia por modulo con import perezoso dentro y llamadas locales. Casos reales aislados f8._p23_8 y f9._p24_9 en True con el pool activo. La equivalencia completa la exige el paquete FINAL43 (118/118); si el pool volviera a fallar, se revierte entero por la puerta conservando OPT.

## ADR-HQ-FIXREP-EVENTOS — FIXREP: representantes completos y check desde el FINAL mas nuevo real

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La verificacion en vivo del slice EVENTOS encontro dos restos: la ventana traia una sola decision (el representante solo se agregaba si el kind estaba ausente del todo) y el evento check tomo el BATERIA_V62_FINAL18 local porque buscaba en un solo directorio, cuando las corridas recientes por boton dejan su FINAL en estado/HQ_234. Este slice completa: top-up hasta 3 representantes recientes por kind decision/check y busqueda del FINAL mas nuevo entre ambas evidencias con deduplicacion por nombre.

## ADR-HQ-FLOW-BASELINE — Baseline TALLER_WRITE con nombre canónico 10_Frontend/ (corrección de #2103)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Correccion de registro de #2103: las filas store_record_upsert se escribieron con registro 'file:taller/10_Frontend/...' y la linea base gobernada usa 'file:10_Frontend/...' (relativo a taller/), por lo que TALLER_WRITE_GOVERNED siguio viendo delta en los 3 archivos. Este changeset escribe las filas con el nombre canonico y el sha256 vigente de cada archivo. Las filas con prefijo taller/ quedan huerfanas declaradas (no hay op de borrado; el gate lee solo el nombre canonico). Sin cambios de contenido en los archivos.

## ADR-HQ-FLOW-BATTERY97 — Las 97 visibles en Flujo: cada prueba con su check, desde el artefacto de la corrida

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La vista Flujo gana el panel Las 97 pruebas de la bateria: lista las 97 pruebas de la ultima corrida registrada (resultado, que ataca, check que ejercita y segundos), leida del artefacto JSON 11_pruebas_activas_v7_5.json via /api/files/read (read-only, sin tocar el gateway). El mapa prueba->check es la declaracion de diseno de los slices B/C/D (solo donde la asercion es puntual; completo donde es verde-total/conteos; la puerta para las familias de preflight/amend/broker) y va comentado como tal en el codigo. Sin artefacto legible el panel declara sin-dato: ningun numero se teclea en la vista. Verificado en navegador sobre 7431 (97 filas + grupos, muestras P06/P31/P25.18 con su check).

## ADR-HQ-FLOW-CLARO — Flujo legible y veraz: etapas por defecto, strip con artefacto vencido declarado, rechazos traducidos

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La vista Flujo se reorienta al usuario no-tecnico (evaluacion exhaustiva en estado/HQ_234/FLOW_EVAL_V62.md): por defecto muestra El camino de un cambio (etapas numeradas con el texto simple que el backend ya servia), con el DFD como vista tecnica secundaria. El strip deja de mentir por omision: validate solo se muestra verde si el gsh de su artefacto es el vivo del snapshot (si no, VENCIDO con ambos gsh); restore sin hardcode 70/70 (fecha y conteo reales del drill); criterios no-verde se marca; abortos con denominador total del snapshot. Los rechazos frecuentes se traducen en llano (8 codigos reales de la BD) y la ruta de spec se recorta (sin rutas absolutas). Glosario/ayuda sin denominadores congelados. Sin cambio de backend ni de datos: solo presentacion veraz de lo que ya existe. Diagrama del camino en estado/ARCHIFY_234/tgd-camino-v62.html (archify finalize pass).

## ADR-HQ-FLOW-UX — Flujo entendible: intro guiada, evidencia a un clic y etiquetas llanas (solo presentación)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La vista Flujo gana la capa de lectura para quien no sabe nada (propuestas U1-U6 en estado/HQ_234/FLOW_UX_V62.md), sin tocar backend ni datos: intro guiada en 3 preguntas en el panel de etapas; tarjetas del strip clicables a su evidencia (validate/criteria a #/audit) con nombre de artefacto visible y sha en el titulo (el que ya servia metrics.check); niveles DFD con nombre llano conservando el id (N1 Procesos, N2 Procesos y modulos, N3 Modulos y archivos); tabla de Procesos agrupada TGD vs otros dominios sembrados con el criterio impreso; etiquetas de evento en llano en la estela y en el recorrido; badge de cambios sellados con el total vivo del snapshot. Verificado en navegador sobre 7431 (sandbox slice U): todo numero visible deriva de snapshot/metricas/artefactos ya servidos; nada nuevo se teclea.

## ADR-HQ-FLOW-VIVO — Tira de Flujo viva: validate por sesion BD y bateria por ultimo FINAL (sin artefactos congelados)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El strip de Flujo declaraba ?vencido? sobre Validate y mostraba baterias 105/105 correctas en su dia pero congeladas: leia artefactos historicos (VALIDATE_FINAL_V62.json de otro GSH, PACKAGE_FINAL.out) que nadie volvia a escribir. La honestidad era correcta y la fuente, no. Este slice deriva las metricas de fuentes vivas: validate desde la ultima audit_sessions (veredicto y gsh_al_cierre contra el vivo; si difieren, el vencido se sigue declarando con ambos gsh) y baterias desde el ultimo BATERIA_V62_FINAL*.log real (118/118); el drill vencido conserva su alerta y declara su orden de repeticion al autorizar custodia. Los artefactos viejos quedan como rastro citado, nunca como verdad del presente.

## ADR-HQ-FLUJO-ACTUALIZADO — Etapas del flujo alineadas con la arquitectura vigente (tgd_deps, JEV, bateria telemetrica) + chip JEV en Sesion

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** Las etapas del Flujo (nivel 1) y su proyeccion en Sesion describian el ciclo anterior a BATOPT: sin el paso de dependencias previo a la spec, sin JEV en la decision y con un check generico sin telemetria. Ahora los textos simples de etapa nombran el mecanismo real: preflight llega tras tgd_deps (la consulta obligatoria de la tarjeta), la decision se toma con JEV si esta configurado, el changeset se aplica sobre copia verificada y el check es la bateria con copias/subprocesos medidos. Ademas, la tarjeta de Metricas de Sesion muestra el estado JEV sin secretos (proveedor/modelo/configurado desde /api/status): el agente y la persona ven la misma configuracion gobernada (#2166) sin que ninguna llave viaje a la UI. Verificado: node --check en ambos archivos, la UI sirve el session.mjs nuevo desde disco y las etapas nuevas se sirven tras reiniciar el gateway (declarado).

## ADR-HQ-FORMS-B3 — Forma registrada para finding_revision (las revisiones B3 ya tienen canon)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Las 55 unidades finding_revision aplicadas en B3A (#2384) no tenian forma canonica registrada: la telemetria propone variantes de formas existentes, no formas de operaciones nuevas, y sin forma el check PATTERN las cuenta SIN_FORMAS. Este slice registra PAT-FORM-FINDING-REVISION con la forma que el arbiter extrae hoy del codigo vivo (requeridos finding_id/motivo/veredicto, opcional actor), la misma plantilla de las formas de capacidad y ref_decision en este changeset. Con esto la tanda B3B aplica revisiones ya canonicas y la unica ola restante es la de drift del hash de tgd_amend_ops, que se re-extrae con el arbitro tras el commit.

## ADR-HQ-FORMS-REWIRE — Formas registradas para capability_rewire y capability_elements_ref (sin unidades huerfanas)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Las dos ops nuevas del ciclo C5 (capability_rewire en #2305 y capability_elements_ref en #2306) commitearon y funcionaron, pero ninguna forma canonica quedo registrada para ellas: el check PATTERN_CONTORMANCE las cuenta como PATTERN_SIN_FORMAS (2 de 5609 unidades sin forma), porque la telemetria solo propone variantes de formas existentes, no formas de operaciones nuevas. Este slice las registra por pattern_upsert con la forma exacta que el arbiter extrae del codigo vivo hoy (--extraer sobre cada op), la misma plantilla de PAT-FORM-CAPABILITY-DECLARE y ref_decision en este mismo changeset. Verificado en copia: tras el alta, PATTERN vuelve a VERDE con 0 sin formas.

## ADR-HQ-FRESCO-DB — Base fresca: derivación FK-segura y micro-test autocontenido (DIAG/H06)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** En una base recién fundada (hijo sin sembrar) el motor vivo abortaba: derivar_grafo insertaba entities con ref_decision ADR-030/ADR-033 y aristas autoriza desde esos ADR sin comprobar existencia en ESTA base (IntegrityError FK y DEP_ENDPOINT_UNDECLARED en el micro-test de instalación, medido en sandbox de hijo fresco). Fix en tgd_graph: _ref_decision() devuelve la ref solo si la decisión existe aquí; las aristas autoriza de registro y de contract_sync solo se emiten con origen declarado. En el taller (ADR-030/033 presentes) el comportamiento es idéntico. Fix en tgd_microtest_f11: tras su fundación en el sandbox registra Parte 0 y T.11/T.12 de F22-Q-V9 (ids MT-P0/MT-T11, en la copia desechable) para que DIAG-VERIFIED/GATE-PLAN no regresen en bases frescas sin hallazgos de la fase. Sandbox: hijo fresco ok_global=true sin regresión; copia del taller fundación/legítimo commit y 9/9 ataques (SPEC-ANCLA pre-amend = drift interim del propio fix).

## ADR-HQ-FRONT-COBERTURA — Cobertura por clase visible en la Vista Motor (lane frontend, primera variedad real de ocupacion)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La Vista Motor mostraba de la cobertura solo el total y la lista de sin runner; el mapa de criterios (319) tiene cinco clases con conteos que la superficie no exponia. Este slice las publica: /api/cobertura suma criterios_por_clase (conteo directo del mapa de tgd_cobertura) y la vista los pinta como fila propia. Ademas es la primera declaracion de ocupacion con lane frontend en la historia: el tooling ahora toma el conjunto de los extras del slice (nodos propios) en vez de los primeros diez globales, asi que la variedad de carriles nace de trabajo real sin colisionar con la declaracion motor vigente ? el benchmark de solape real deja de ser degenerado por construccion y pasa a medir variedad verdadera (su prevalencia seguira en 0 hasta que dos lanes se solapen de verdad, declarado en su nota).

## ADR-HQ-FRONTEND-CICLO — Frontend y flujo en vivo: campos declarados, aristas explicadas y movimiento real

**Estado:** accepted · **Fecha:** 2026-12-07 · **Dominio:** arquitectura

**Decisión.** La tabla de propuestas usa solo campos declarados; la ausencia se dice sin dato declarado. El detalle de arista muestra composicion declarada y sha/fecha/enlace como ausencia declarada. La estela se actualiza por SSE con eventos reales; si no los hay, conserva el historico fechado. Ninguna columna se rellena por inferencia.

## ADR-HQ-GO-DERIVA — Grafo: derivar la arista usa tgd_go_extract -> tgd_common (OBS-2 tras #2160)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Tras el extractor Go (#2160), OBS-2 quedo ROJO en el validate posterior: CONEXIONES SIN ARISTA tgd_go_extract -> modulo comun. La conexion ya esta declarada en el contrato sincronizado; falta derivar la arista usa con contract_sync raiz (mismo patron que #2142 y #2150). Sin edicion de motor: el grafo vuelve a coincidir con los contratos. Demostrado en sandbox dentro de una copia desechable con la spec real (preflight + amend en la copia + OBS-2 re-ejecutado alli en VERDE).

## ADR-HQ-GO-EXTRACTOR — Extractor Go stdlib en canary: items/imports/hash de superficie para dominios no-Python

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** Nuevo modulo tgd_go_extract.py (stdlib puro, sin dependencias del motor): extrae items fn/struct/enum/trait/type/union/const/static/impl/macro_rules/mod con su modulo, aristas use/mod de la crate y un hash de superficie por archivo (kind:nombre@modulo) estable ante formato y comentarios, analogo al hash AST de Python. Medido antes de gobernar: crate sintetica 13/13 items y 4/4 use exactos con cargo check rc=0; archivo real itoa-1.0.19/src/lib.rs 15/15 nombres coincidentes con regex independiente; el hash no se mueve con comentarios y si al renombrar superficie. Limitaciones declaradas: macros opacos, ambas ramas cfg (sobre-aproxima, lado seguro), sin expansion de proc-macros, v1 sin hash de cuerpo. La capacidad C13 ya declaraba el hueco (0 TS/Rust; extractores en probacion): esta es la pieza de codigo que faltaba, en canary y sin activacion de ancla .rs todavia (el anclaje por perfil de dominio es el slice siguiente). Caso de bateria P39 permanente (denominador 100->101, re-claveo de la cache de seleccion en tgd_testsel conforme a la regla S3).

## ADR-HQ-GRAFO-CACHE — Atlas sin espera infinita: grafo cacheado por GSH + timeout con reintentar

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Reportado: el Atlas se queda en 'leyendo el grafo...' esperando. Medido: en reposo el endpoint tarda 70-115ms, pero recalcula el grafo completo (1456 nodos, 2070 aristas, 4 tablas) en cada peticion y la vista esperaba sin timeout ni aviso - bajo carga (bateria/paquete ocupando el gateway) eso se convierte en espera indefinida percibida. Este slice cachea el grafo en el gateway por (scope, GSH, layers) exacta - misma GSH mismo grafo, GSH nueva recalcula, hit declarado desde_cache - y la vista pide con timeout de 20s, avisa a los 8s y ofrece reintentar. Nunca una espera muda.

## ADR-HQ-HANDOFF-HEAD — Correcci?n gobernada de cabeceras de HANDOFF y HQ

**Estado:** accepted · **Fecha:** 2026-12-07 · **Dominio:** arquitectura

**Decisión.** La GSH ya estaba al d?a; se corrigen fecha validate y censo de abiertas. El bloque siguiente original se conserva y se a?ade rengl?n de correcci?n con changeset. HQ declara el valor vivo: VERDE 72/72, cerrado por H-Q con deudas externas no cerradas.

## ADR-HQ-HASH-STREAM — Hashing canónico en streaming (mismos bytes, sin materializar el dump)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** hash_tabla_where y state_hash materializaban la carga completa (join gigante + query LIMIT 0 extra para las columnas) en cada llamada. Ahora hashean por filas con los mismos separadores y prefijos, alimentados desde un generador _dump_partes compartido con dump_canonico (que conserva su salida de texto para compatibilidad). Sandbox: GSH y hash_tabla de 4 tablas byte a byte identicos antes/despues; defect_log (el diario grande) 0,46s -> 0,38s y state_hash 0,06s -> 0,05s. Sin cambio de identidad: el GSH publicado no se mueve ni un bit.

## ADR-HQ-HERENCIA-SIEMPRE — Vigias anti-congelamiento: herencia_hijo y dataset_vigente en el checklist del proceso

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El hijo debe heredar siempre y el dataset nunca congelarse del todo sin avisar. Este slice suma dos filas medida en tgd_proceso: herencia_hijo compara por sha el motor del hijo junto al workspace contra el nucleo vigente del molde (PENDIENTE con la lista si va atras; INFO si no hay hijo) y dataset_vigente compara las specs unicas exportadas de la version vigente contra las vivas en la BD (PENDIENTE si el rezago supera 10: reexportar con el boton de la Vista Motor). Medido en vivo al escribirlo: herencia_hijo PENDIENTE 92/101 (9 modulos de bateria atras: el hijo esta en molde29) y, tras exportar DATASET_v9 (2397 unicas, split 1917/480, rutas 8->0), dataset_vigente OK con delta 0. P42 ok en aislado. Cierra el ciclo reinstalando el hijo desde el molde que nace de este slice y verificando herencia_hijo en OK.

## ADR-HQ-HIJO-ASISTENTE — Asistente de hijo fresco por boton (genesis en staging, sin encender el hijo)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Probar que un hijo nuevo nace sano exigia correr a mano el patron de molde (copiar instalador/ a un staging, instalar_molde.py, leer su validate). Este slice lo vuelve un boton: POST /api/actions/hijo copia taller/instalador a estado/HIJO_FRESCO_<fecha>/ y ejecuta instalar_molde.py sobre ese staging (genesis + microtest + validate del hijo fresco), devolviendo staging, rc y salida, con registro en el historial. Sin input de rutas del usuario (el nombre lo genera el servidor), sin SQL y SIN encender ningun servidor del hijo: el hijo real sigue apagado por orden expresa. Donde instalar_molde.py no existe (hijo instalado) responde 501 honesto.

## ADR-HQ-HIJO-SELFRECONOCIDO — HIJO-VERIFIED se reconoce a si mismo (hijo instalado en su raiz, validate 73/73 en sitio)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Al actualizar el hijo real (instalado fresco desde el molde26 en TGD_NUEVO_PROYECTO, microtest 9/9 y refuerzos VERDE), su validate quedo 72/73 con el unico rojo HIJO-VERIFIED: el resolver buscaba el paquete hijo en hijo_generado/hijo anidados o junto al taller, pero un hijo agnostico instalado ES el proyecto (su raiz tiene LLAVE_HIJO.txt + SEMILLA_V3.json + SEMILLA_ORIGEN_SHA256, exactamente la forma que el propio check ya contempla para dir_hijo). Este slice suma la forma auto-hijo al resolver solo con ambos marcadores presentes (el padre no los tiene: su resolucion por 08_Hijo queda intacta, medida True en ambos contextos).

## ADR-HQ-HONESTIDAD-CHECKS — Sin checks fabricados: CAP-02 derivado con artefacto real, Sesion sin check inventado y propuestas paginadas

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** Tres fabricaciones de apariencia de check retiradas, medidas en el codigo vivo: (1) Sesion: al abrir una metrica el cliente fabricaba un objeto check con el id de la metrica como codigo y sha256 null; ahora abre el drawer sin check inventado (el propio drawer muestra SIN CHECK cuando no hay artefacto). (2) Catalogo CAP-02: el estado era green fijo con artifact null aunque el conteo era 22/23; ahora el estado se deriva del conteo (gap si no es N/N) y el artefacto es el MAPA_AB vigente con su sha real (mismo arreglo en criteria y debts, que citaban un MAPA_AB_1897 hardcoded). (3) La tabla de propuestas cortaba en 80 filas sin aviso dejando 74 invisibles de 154; ahora pagina de 80 en 80 con controles y total visible. Verificado por importacion directa del catalogo (capabilities 22/23 en gap con artifact MAPA_AB_2164 y sha real) y node --check en los tres archivos; el gateway en vivo tomara la logica nueva al reiniciarse (declarado, no se reinicia sin orden).

## ADR-HQ-IMPACT-1PASS — IMPACT-EVIDENCE en una pasada (sets precargados, spec parseada una vez)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** tgd_instrument_check ejecutaba ~3.000 queries puntuales (una por changeset en contexto, otra en impacto, otra en cobertura) y parseaba cada spec dos veces: medido 1,54s de su tiempo en 2.278 executes. Ahora una sola precarga compartida (ids aplicados ordenados, set de sesiones, set de impact_analyses, specs parseadas una vez con centinela de ilegible) alimenta los tres checks, con firmas publicas intactas y ramas de error preservadas (ilegible: impacto salta, cobertura cuenta spec_ilegible). Sandbox: listas reales y plantadas (sin sesion, sin impacto, sin spec, spec corrupta) byte a byte identicas antes/despues; tiempo real 1,54s -> 0,29s.

## ADR-HQ-JEV-CONFIG — Proveedor y modelo de JEV gobernados por meta; la llave solo por entorno

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El proveedor/modelo de JEV vivian como defaults en el codigo mas .env opcional (sin .env en el taller): cambiarlos exigia editar codigo sin rastro de configuracion. Ahora se gobiernan en ssot_meta (JEV_PROVEEDOR=openrouter, JEV_MODELO=typesafe/jev-1.14, JEV_ENDPOINT=decisions de OpenRouter — los valores de los 81 recibos reales registrados en jev_receipts_v2) y tgd_jev_api.cargar_env(conn) los lee con precedencia entorno > meta > .env > defaults. La llave SIGUE solo por entorno (TGD_JEV_API_KEY u OPENROUTER_API_KEY, ADR-082): jamas en la BD, jamas en el frontend. El status del gateway publica proveedor/modelo/configurado sin valores secretos. Verificado en copia: sin meta manda el default typesafe/jev-1.14, con meta manda la meta, y TGD_JEV_MODEL del entorno gana a ambas; regresion P27.4 (mock) conforme. Historico: el camino analogico z-ai-chat de las evaluaciones de noviembre ya no existe en el codigo (solo quedan sus filas); el modelo de decision vigente es el de typesafe.

## ADR-HQ-JEV-DIARIO — jev_receipts_v2 clasificada como diario (guard total, fuera del GSH)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** jev_receipts_v2 (81 recibos del juez externo, la unica etiqueta no autorreferencial del dataset) no aparecia en ninguna lista canonica de tgd_common: tabla viva sin clasificar (medido en la auditoria de calidad: 0 menciones). La misma historia le paso a jev_evaluations en Fase 12 (declarada diario y nunca anadida: escribible por SQL crudo sin traza, AT-16/AT-16c). Decision del Propietario (plan adaptativo, Ciclo 3): se clasifica como DIARIO en TABLAS_DIARIO con su comentario de fase — guard total sobre la tabla, FUERA del GSH (registrar un recibo no invalida el expect_hash de un agente en vuelo, mismo regimen que defect_log/jev_evaluations). Sin cambios de comportamiento en el camino de escritura del juez (ya escribe dentro de sesion del motor).

## ADR-HQ-JEV-FUNDACION — jev_receipts_v2 nace en la fundacion y fanout de amend declarado en 10

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Consecuencia medida de C1 (#2228): al clasificar jev_receipts_v2 como diario, el inventario esperado de guards la exige desde la fundacion, pero la tabla solo nacia en la primera evaluacion JEV real ? un hijo fresco abortaba la genesis (V3_MANIFEST_PRELIM_FALLO en REAL14, sin manifiesto publicado). La correccion estructural no es filtrar el inventario (el check NEW-02 prohibe filtrar por existencia desde A13b), sino crear la tabla donde nacen las demas del esquema esperado: el amend ahora llama tgd_jev_gate.preparar_schema(conn) en cada TX (idempotente, patron v17). Segunda consecuencia medida al reintentar la genesis: los imports estaticos de A2b/C1b subieron el fanout de tgd_amend a 9 > 8 y la fundacion abortaba por CONTRACT_FANOUT_EXCEEDED; el limite se declara en 10 en LIMITES_POR_ARCHIVO con su porqu? (mismo patron que validate). Verificado con genesis completa REAL17 en staging temporal: instalacion rc=0 y validate del hijo 72/72 VERDE. El slice anterior de molde (REAL14) queda como evidencia del fallo, no como entrega.

## ADR-HQ-JEV-PERMANENTE — Configuracion JEV permanente: propuesta del Propietario consumida por la puerta

**Estado:** accepted · **Fecha:** 2026-12-12 · **Dominio:** arquitectura

**Decisión.** La propuesta de configuracion JEV del Propietario (estado/PROPUESTAS_FRONTEND sha bbf90bbcafd2..., 2026-12-12: proveedor=openrouter, modelo=typesafe/jev-1.14, variable OPENROUTER_API_KEY) quedo guardada como propuesta pero nunca consumida: por diseno del intake, guardar no instala nada, y en la UI ni siquiera se veia aplicada porque el selector de variable jamas se inicializaba desde el status (volvia siempre a la primera opcion). Este slice la consume por la puerta: redeclara por meta_set los tres valores gobernados exactos que la propuesta pide y que ssot_meta ya tenia (openrouter / typesafe/jev-1.14 / endpoint de decisiones), cita la propuesta como origen, y hace visible la permanencia: el gateway publica fuente_llave (solo el NOMBRE de la variable presente en su entorno, jamas el valor) y el selector de Harness se inicializa desde ahi. La llave sigue viviendo solo en el entorno del proceso: nadie la persiste en BD ni en UI, aqui ni en ningun slice.

## ADR-HQ-JS-ANCLA — Ancla de dominio JS: el frontend entra a contracts (drift cazado por F09)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El taller declara su raiz de dominio frontend en ssot_meta DOMINIO_EXTRAER_RAICES ([{raiz: 10_Frontend, lenguaje: js}]) y el mapa de extractores de tgd_contract_scan suma el lenguaje js (tgd_js_extract, generador extractor-js, extension .mjs: los 50 archivos del frontend vivo son .mjs, 0 .js). Con contract_sync, las 50 superficies .mjs entran a la tabla contracts con su hash de superficie por archivo y sus conexiones internas resueltas (imports relativos a basenames del dominio): desde aqui, editar el frontend sin contract_sync es drift cazado por F09, igual que un .py. Verificado en copia antes de gobernar: amend con el ancla, contratos extractor-js creados, mutacion plantada en un .mjs -> F09 ROJO en la copia, y restauracion -> F09 VERDE. Limitacion declarada: las aristas salen del extractor por regex (imports con expresion no se numeran) y .js queda fuera del ancla hasta que exista el primero.

## ADR-HQ-JS-EXTRACTOR — Extractor JS stdlib en canary: items/imports/rutas + hash de superficie del frontend

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** tgd_js_extract.py espeja el patron gobernado de los extractores Rust/Go (ADR-071): extraer(raiz) devuelve items (funcion/clase/constante/export/ruta /api/), aristas de import entre archivos del dominio, archivos_sha256 via el util comun y hash_superficie (kind:nombre@modulo). Las rutas se leen de los literales antes de blanquear (son las aristas hacia el gateway); los comentarios se blanquean (un fantasma en comentario no cuenta). Limitaciones declaradas en su docstring (plantillas por prefijo, imports dinamicos no numerados, sin JSX/TS). Se declara en canary CAP:EXTRACTOR_JS_STDLIB (probation, patron spec_2157) SIN ancla de dominio todavia: la activacion (meta DOMINIO_EXTRAER_RAICES con raiz 10_Frontend) es el slice siguiente, tras ver F09/OBS-2 en copia. Caso P50 (111->112): sintetico exacto + hash que cambia al mutar + frontend real de la copia (50 archivos, 3025 items, rutas /api/dataset). Techos declarados en este slice: tgd_battery 62000->63000 y tgd_battery_f11d 66000->69000 por el crecimiento medido de la bateria (68105B con P50).

## ADR-HQ-LIMPIEZA-COPIAS — Limpieza del sandbox completa: inventario con todos los prefijos propios en TEMP

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El inventario de copias temporales solo cubria tres prefijos (tgd_adversarial_/tgd_snap_/tgd_evid_): medido en TEMP quedaban fuera 412 directorios tgd_broker_* y los p28_/p29_ de las familias de bateria, que se acumulaban sin que nadie los viera ni los limpiara. Este slice suma esos prefijos al inventario de tgd_proceso (de 1335 a 1762 copias inventariadas, 101 de >=1 dia al medir): la limpieza sigue siendo solo TEMP >=1 dia via --limpiar-copias o el boton de la Vista Motor, y el proyecto jamas se toca.

## ADR-HQ-MEMO-RO — Memoización solo-lectura de hashes canónicos (snapshot + data_version)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** hash_tabla_where y state_hash se calculaban 2-3 veces por validate sobre el mismo snapshot (changeset_spec en NEW-02 y SPEC-ANCLA; state_hash al inicio, en NEW-02 y al cierre). Ahora se memorizan por conexion solo cuando es readonly (PRAGMA query_only) y dentro de la transaccion snapshot, con PRAGMA data_version en la clave; fuera de ese regimen (escritura/publicacion, TOCTOU tras COMMIT) nunca se memoriza y se recalcula. Sandbox: segunda llamada en el snapshot ~0,0s con el mismo digest; en copia plantada el valor queda congelado dentro de la tx y difiere correctamente al salir y recomputar. Sin exports nuevos en tgd_common (inline, limite 34 intacto).

## ADR-HQ-MICROTEST-FIX — Micro-test vivo: revisores en su fundación y E3c caza SQL en operación

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El micro-test del motor vivo estaba roto en dos puntos (medido sobre copia del taller): su spec de fundación (ADR-MT-F11) no declaraba proponente/evaluador y el guard DECISION_SIN_REVISION la rechazaba (commit=False también en el taller, no solo en el hijo); y el ataque E3c esperaba PREFLIGHT_DELETE_SIN_WHERE por el motivo en prosa, cuando el preflight vigente caza el SQL solo en las operaciones (cierre PARED-SQL-PROSA documentado en tgd_preflight R8). Fix: revisores distintos declarados en la fundación y E3c mudado a una operación meta_set con DELETE sin WHERE (misma intención, código esperado idéntico). Sandbox sobre copia del taller: fundación commit=true, ataques 9/9, legítimo commit=true; el veredicto aún regresa SPEC-ANCLA por el drift interim de contratos del propio fix (lo resuelve el contract_sync de este changeset; se re-corre tras el amend).

## ADR-HQ-MIRADA-UNA — Una sola mirada por defecto en Flujo: adios 'dos miradas' y tabla de Procesos duplicada

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El Propietario pregunto por que 'El mismo camino, dos miradas' en la seccion de Procesos. Medido en el codigo: no eran dos, eran tres botones (etapas visible, DFD oculto, payload oculto) mas una seccion Procesos separada cuya tabla duplica el nivel N1 del propio DFD que ya define 'Procesos y modulos'. Este slice lo simplifica sin retirar contenido: titulo 'El recorrido de un cambio', botones en llano (Etapas (simple) por defecto, Plano tecnico, Datos que viajan), texto que lo explica en una frase, y la tabla de Procesos declarados fundida dentro del panel del plano tecnico donde pertenece (mismo #proc-table, el mount la sigue llenando igual).

## ADR-HQ-MODULO-RENAME — Nombre propio del check de escritura gobernada y reparación de arista

**Estado:** accepted · **Fecha:** 2026-12-06 · **Dominio:** arquitectura

**Decisión.** El check TALLER_WRITE_GOVERNED es un módulo interno del motor (tgd_taller_write_gate.py), no una herramienta externa absorbida. Se retira la declaración de capability duplicada, se declara el módulo real y se decae la arista sin extremo declarado introducida en #2012.

## ADR-HQ-MOLDE-CIERRE-GENESIS — Génesis v2 del molde: manifiesto, entrega ZIP, dataset reconciliado y publicación final

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La genesis del molde (tgd_activar_hijo, solo en el núcleo) se corrige en los puntos medidos uno a uno instalando desde staging: (1) el manifiesto se publica de verdad (--publicar tras regenerar vistas; sin flag solo imprimía ayuda y NEW-02 nacía roto); (2) la entrega OBS-1 es un ZIP real en el padre del proyecto (donde OBS-1 lo busca) con el manifiesto publicado dentro, registrado con su sha — no el sha del .db; (3) el dataset PREFLIGHT nace reconciliado 0=0 CON reset de la secuencia AUTOINCREMENT (borrar filas sin reset descuadra el conteo para siempre, medido en el micro-test del hijo); (4) vistas/índice/manifiesto finales DESPUÉS de entrega y reconciliación (TGD_07 los cuenta: generarlos antes los deja rancios, H01); (5) ssot_meta.ADAPTER_MIGRADOS sembrado en fundación (la lista que el scan vivo exige como fuente, F09). Instalación fresca medida: rc=0, pared cazada+aplicada, refuerzos VERDE, micro-test 9/9, hijo 68/72 — los 4 rojos restantes son dominio propio del proyecto (A01/A03/CAP-01/CAP-05), que no se siembran (sin plantillas): los declara la gobernanza de cada hijo y quedan en DEUDA-MOLDE-VIVO-72 revisada.

## ADR-HQ-MOLDE-SYNC-BATOPT — Molde sincronizado con el motor BATOPT (hijo fresco 72/72, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se sincroniza con el motor vivo tras BATOPT (#2138 workers, #2139 telemetria, #2141 hardcopy+guardian, #2142 deriva, #2144 casos P37/P38, #2145 P38 sin-diario, #2146 frontend): los 90 modulos vivos + los 4 de genesis con sus parches de la genesis v2 intactos + frontend vivo (77 archivos). Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT_REF, nunca el hijo real): instalacion fresca rc=0, micro-test 9/9, refuerzos R1-R8 VERDE y validate del hijo fresco 72/72 VERDE (dominio NO_APLICA declarado por perfil, exigible con PERFIL_EXIGIR_DOMINIO=1). Asi todo proyecto hijo nuevo nace con el motor actual y puede trabajar su propio dominio (p. ej. Rust) sin sembrar el del taller. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT10 — Molde re-sincronizado tras registro/dataset visible (hijo fresco 72/72, sin encender hijos)

**Estado:** superseded · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor vivo tras deps/atlas/arbiter (#2148 tgd_deps, #2150 OBS-2 truncado, #2151-2154 revalidacion PATTERN, #2155 Atlas) (incluye lo de BATOPT #2138-#2146 y #2141 hardcopy+guardian, #2142 deriva, #2144 casos P37/P38, #2145 P38 sin-diario, #2146 frontend): los 93 modulos vivos + los 4 de genesis con sus parches de la genesis v2 intactos + frontend vivo (77 archivos). Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT11_REAL, nunca el hijo real): instalacion fresca rc=0, micro-test 9/9, refuerzos R1-R8 VERDE y validate del hijo fresco 72/72 VERDE (dominio NO_APLICA declarado por perfil, exigible con PERFIL_EXIGIR_DOMINIO=1). Asi todo proyecto hijo nuevo nace con el motor actual y puede trabajar su propio dominio (p. ej. Rust) sin sembrar el del taller. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT10B — Molde10 alineado con dataset visible (hijo fresco 72/72, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** Correccion de identidad de ADR-HQ-MOLDE-SYNC-BATOPT10 (#2183): su titulo quedo identico al de ADR-HQ-MOLDE-SYNC-BATOPT9 (la transformacion del script de gobierno no coincidio y el reemplazo fallo en silencio), y INTEGRIDAD-DECISION lo caza como LAW_CONFLICT (dos decisiones accepted con igual dominio+titulo). Las decisiones son inmutables: no se renombra, se sustituye. Esta decision supersede a la anterior con titulo unico que nombra su alcance real; el contenido tecnico es el mismo (nucleo sincronizado con el motor vivo y genesis REAL11 en temporal con hijo fresco 72/72, ya probado en #2183 y sin cambios). Sin cambios de archivos en este changeset.

**Nota de enmienda.** Correccion de identidad: titulo duplicado con ADR-HQ-MOLDE-SYNC-BATOPT9 en #2183; se sustituye sin tocar el contenido tecnico.

## ADR-HQ-MOLDE-SYNC-BATOPT11 — Molde11 con benchmark visible en Auditoria (hijo fresco 72/72, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el frontend vivo tras UI4 (#2186: benchmark base y fila salud-puerta visibles en Auditoria via /api/dataset) y la correccion de identidad de molde10 (#2185, BATOPT10B con titulo unico). Overlay de esta tanda: 2 archivos (10_Frontend/gateway/server.mjs y 10_Frontend/ui/views/audit.mjs) con sha vivo==nucleo verificado antes de gobernar; el motor no cambio desde el overlay de molde10. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT12_REAL, nunca el hijo real): instalacion fresca rc=0, micro-test ok, refuerzos R1-R8 VERDE y validate del hijo fresco 72/72 VERDE (gsh hijo 90afd29d92e1..., dominio NO_APLICA por perfil). Asi todo proyecto hijo nuevo nace con el benchmark visible y el modulo de dataset. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT12 — Molde12 con benchmarks derivados y exportacion multiformato (hijo fresco 72/72, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor y el frontend vivos tras la tanda dataset-completa (#2188 exclusion JEV, #2189 formatos jsonl/json/csv, #2190 selector de formato en Auditoria, #2192 benchmark de impacto P44, #2193 abort atribuido P45, #2208 ocupacion firmada P46, #2209 forma del sobre con ocupacion opcional, #2224 benchmarks derivados P47): overlay completo de los 96 modulos vivos del motor + 4 de genesis con sus parches intactos + frontend vivo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT13_REAL, nunca el hijo real): instalacion fresca rc=0, micro-test ok, refuerzos R1-R8 VERDE y validate del hijo fresco 72/72 VERDE (gsh hijo fdd868e0593b..., dominio NO_APLICA por perfil). Asi todo proyecto hijo nuevo nace con exportacion multiformato descontaminada, benchmarks sin entrenar y ocupacion firmada. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT13 — Molde13 ciclo calidad 1-3: techos, huerfanos, cache viva (hijo fresco 72/72, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor vivo tras el ciclo de calidad 1-3 del plan adaptativo (#2228 jev_receipts_v2 como diario, #2229 techos justificados sin partir, #2230 retiro del huerfano tgd_cycle_audit, #2231 import estatico de tgd_delivery, #2246 cache de seleccion poblada en vivo P48, #2247 jev_receipts_v2 creada en cada TX del amend + fanout de amend declarado en 10): overlay completo de los modulos vivos del motor (95 tras el retiro) + 4 de genesis con sus parches intactos + frontend vivo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT17_REAL, nunca el hijo real): instalacion fresca rc=0 tras dos abortos diagnosticados y corregidos (manifiesto sin publicar por tabla ausente en fundacion, y fanout 9>8 de amend), micro-test ok, refuerzos R1-R8 VERDE y validate del hijo fresco 72/72 VERDE (gsh hijo a22ab8c76fd4...). Asi todo proyecto hijo nuevo nace con la fundacion sana y la cache de seleccion viva. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT14 — Molde14 con casos P45/P46 aislados del registro vivo (hijo fresco 72/72, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor vivo tras los arreglos de aislamiento de los casos P45/P46 (#2263/#2264): ambos casos se volvieron fragiles cuando el registro vivo de ocupaciones (C6) y el crecimiento del grafo los alcanzaron, y hoy eligen nodos libres del conjunto vigente y citan el impacto que la pared nombra. Overlay completo de los modulos vivos del motor (95 tras el retiro de A2a) + genesis. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT18_REAL, nunca el hijo real): instalacion fresca rc=0, micro-test ok, refuerzos R1-R8 VERDE y validate del hijo fresco 72/72 VERDE (gsh hijo cc78cf46278b...). Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT15 — Molde15 ciclo 2: cobertura, extractor JS y check54 total (hijo fresco 72/72, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor vivo tras el ciclo 2 del plan adaptativo (#2266 mapa de cobertura P49, #2267 extractor JS en canary P50, #2268 ancla de dominio JS en contracts, #2269 check_54 automatico total con whitelist JS y tools sin literales, #2270 whitelist asegurada en la fundacion): overlay completo de los modulos vivos del motor + frontend vivo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT21_REAL, nunca el hijo real): instalacion fresca rc=0 tras corregir dos fallos cazados por la propia genesis (tabla jev_receipts ausente en fundacion y whitelist no sembrada), micro-test ok,validate del hijo fresco 72/72 VERDE (gsh hijo 985c7ea09e71...). Asi todo proyecto hijo nuevo nace con cobertura medible, superficie JS contratada y check_54 completo. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT16 — Molde16 ciclo 3: datos sin tablas fantasma y dedup C09 completada (hijo fresco 72/72)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor vivo tras el ciclo 3 del plan adaptativo (#2286 retiro de capability_coverage con migracion v18, #2305 rewire C09->C20, #2306 elements_ref de C09, #2371 formas de las ops nuevas): overlay completo de los modulos vivos del motor + frontend vivo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT22_REAL, nunca el hijo real): instalacion fresca rc=0, micro-test ok,validate del hijo fresco 72/72 VERDE (gsh hijo 912001a294e4...), sin capability_coverage en su esquema (SCHEMA_VERSION 18) y con ambas filas whitelist de nacimiento. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT17 — Molde17 con P51 idempotente (hijo fresco 72/72, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor vivo tras el arreglo de idempotencia de P51 (#2373): el caso de rewire ahora exige el desenlace (C09 sin enlaces, C20 con modulos y NEW-04) en ambos mundos, antes y despues del slice que lo produjo. Overlay del unico archivo cambiado (tgd_battery_f11d.py) sobre el nucleo de molde16. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT23_REAL, nunca el hijo real): instalacion fresca rc=0, validate del hijo fresco 72/72 VERDE (gsh hijo a2c01c4b2986...). Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT18 — Molde18 ciclo 4: JEV permanente, revisiones B3 y check54 total (hijo fresco 72/72)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor vivo tras el ciclo 4 del plan adaptativo (#2375 configuracion JEV permanente consumida y visible, #2376 ventana pre-firma B2, arbitraje de propuestas a 0 pendientes, #2384/#2454 revisiones manuales B3 de los 110 hallazgos con JEV como segundo revisor, #2385 forma de finding_revision): overlay completo de los modulos vivos del motor + frontend vivo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT24_REAL, nunca el hijo real): instalacion fresca rc=0, micro-test ok, validate del hijo fresco 72/72 VERDE (gsh hijo 9e929ebecfba...). Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT19 — Molde19 ciclos 4-5: JEV permanente, B3 completo y superficie Motor (hijo fresco 72/72)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor vivo tras los ciclos 4-5 del plan adaptativo (#2375 configuracion JEV permanente y visible, #2376 ventana pre-firma B2, arbitraje a 0 pendientes y revision B4R #2383, revisiones manuales B3 110/110 con JEV #2384/#2454 y forma #2385, #2456 mapa de criterios C4 con 5 advertencia declarados informativos, #2457 rutas-guardia D3, #2458 registro de versiones de dataset D4, #2459 telemetria de familias D6, #2460 nombres D1 y #2461 vista Motor D2): overlay completo de los modulos vivos del motor + frontend vivo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT25_REAL, nunca el hijo real): instalacion fresca rc=0, micro-test ok, validate del hijo fresco 72/72 VERDE (gsh hijo 3f8b76af4da1...). Asi todo proyecto hijo nuevo nace con la superficie del motor visible y el dataset registrable. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT2 — Molde re-sincronizado tras deps/atlas (hijo fresco 72/72, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor vivo tras deps/atlas/arbiter (#2148 tgd_deps, #2150 OBS-2 truncado, #2151-2154 revalidacion PATTERN, #2155 Atlas) (incluye lo de BATOPT #2138-#2146 y #2141 hardcopy+guardian, #2142 deriva, #2144 casos P37/P38, #2145 P38 sin-diario, #2146 frontend): los 91 modulos vivos + los 4 de genesis con sus parches de la genesis v2 intactos + frontend vivo (77 archivos). Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT2_REAL, nunca el hijo real): instalacion fresca rc=0, micro-test 9/9, refuerzos R1-R8 VERDE y validate del hijo fresco 72/72 VERDE (dominio NO_APLICA declarado por perfil, exigible con PERFIL_EXIGIR_DOMINIO=1). Asi todo proyecto hijo nuevo nace con el motor actual y puede trabajar su propio dominio (p. ej. Rust) sin sembrar el del taller. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT20 — Molde19 ciclos 4-5: JEV permanente, B3 completo y superficie Motor (hijo fresco 72/72)

**Estado:** superseded · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor vivo tras el cierre del ciclo 4 y el resto del 3: el proxy de solape se retiro por decision del Propietario (sin dependencia ni uso real) y lo sustituye benchmark_solape_real declaracion-contra-declaracion (P55), el mapa de criterios C4 quedo completo con clasificacion en cinco clases y centinela P54, y el criterio SUPERSEDE_MISSING gano runner real como check 73 del gate, que caz? y este molde acompana la reparacion de las 4 inconsistencias historicas (#2463). Overlay completo de los modulos vivos del motor + frontend vivo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT26_REAL, nunca el hijo real): instalacion fresca rc=0, validate del hijo fresco 73/73 VERDE (gsh hijo b50b6985ccc7...). Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT20B — Molde20 con solape real y check SUPERSEDE (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El criterio SUPERSEDE_MISSING (advertencia) no tenia runner: el mapa C4 lo clasifico sin emisor y al construirle su check el veredicto fue inmediato ? 4 decisiones aceptadas declaran superseder a otra que sigue accepted sin replaced_by (ADR-043 sobre PDR-041, ADR-058 sobre ADR-023, ADR-HSM-ENTORNO-UMBRAL-1261 sobre ADR-022, ADR-SUPERSEDE-TECHO-155 sobre ADR-TECHO-TRAZ-147). Este slice gobierna las dos piezas: (1) el runner check_supersede_consistente en tgd_capability_check (registro bidireccional supersedes<->replaced_by, check 73 del gate), ejercitado por P56 (la inconsistencia plantada hace ROJO y el espejo la baja); (2) la reparacion de los 4 pares por la via de retiro que la propia op de decisiones ya gobernaba (mismo contenido intacto, estado superseded, replaced_by=la sustituta accepted que ya declaraba el supersede). Sin reescribir texto de ninguna decision: solo se completa el ciclo de vida que quedo a medias. Con esto el conjunto advertencia sin runner queda vacio (P54 actualizado a registro dinamico de checks). Techo de tgd_battery_f11d declarado en 86000B/44 exports en este slice (84378B/43 medidos con P54-P56). Las tres filas pre-firma (firmantes NULL) se retiran firmadas por los autores de la sustituta: la op excluye proponente/evaluador de la comparacion de contenido solo cuando la fila original carece de ambos (la guarda de sustituta aceptada no cambia).

**Nota de enmienda.** Correccion de identidad: titulo duplicado con ADR-HQ-MOLDE-SYNC-BATOPT19 por transformacion silenciosa del script; se sustituye sin tocar el contenido tecnico (nucleo ya sincronizado y probado en genesis REAL26).

## ADR-HQ-MOLDE-SYNC-BATOPT21 — Molde19 ciclos 4-5: JEV permanente, B3 completo y superficie Motor (hijo fresco 72/72)

**Estado:** superseded · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor vivo tras el arreglo de zona horaria de paquete_listo (#2546) y el cierre de los ciclos 4-5: unico archivo cambiado desde molde20, tgd_proceso.py (comparacion UTC del zip). Overlay de ese archivo sobre el nucleo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT27_REAL, nunca el hijo real): instalacion fresca rc=0, validate del hijo fresco 73/73 VERDE (gsh hijo 750163bef205...). Tras este changeset se ejecuta el empaquetado completo, que deja el zip instalable posterior a este molde y el paso 17 del checklist en OK. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT21B — Molde21 con paquete_listo en UTC (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El criterio SUPERSEDE_MISSING (advertencia) no tenia runner: el mapa C4 lo clasifico sin emisor y al construirle su check el veredicto fue inmediato ? 4 decisiones aceptadas declaran superseder a otra que sigue accepted sin replaced_by (ADR-043 sobre PDR-041, ADR-058 sobre ADR-023, ADR-HSM-ENTORNO-UMBRAL-1261 sobre ADR-022, ADR-SUPERSEDE-TECHO-155 sobre ADR-TECHO-TRAZ-147). Este slice gobierna las dos piezas: (1) el runner check_supersede_consistente en tgd_capability_check (registro bidireccional supersedes<->replaced_by, check 73 del gate), ejercitado por P56 (la inconsistencia plantada hace ROJO y el espejo la baja); (2) la reparacion de los 4 pares por la via de retiro que la propia op de decisiones ya gobernaba (mismo contenido intacto, estado superseded, replaced_by=la sustituta accepted que ya declaraba el supersede). Sin reescribir texto de ninguna decision: solo se completa el ciclo de vida que quedo a medias. Con esto el conjunto advertencia sin runner queda vacio (P54 actualizado a registro dinamico de checks). Techo de tgd_battery_f11d declarado en 86000B/44 exports en este slice (84378B/43 medidos con P54-P56). Las tres filas pre-firma (firmantes NULL) se retiran firmadas por los autores de la sustituta: la op excluye proponente/evaluador de la comparacion de contenido solo cuando la fila original carece de ambos (la guarda de sustituta aceptada no cambia).

**Nota de enmienda.** Correccion de identidad: titulo duplicado con ADR-HQ-MOLDE-SYNC-BATOPT19 por transformacion silenciosa del script de molde; se sustituye sin tocar el contenido tecnico (nucleo ya sincronizado y probado en genesis REAL27).

## ADR-HQ-MOLDE-SYNC-BATOPT22 — Molde19 ciclos 4-5: JEV permanente, B3 completo y superficie Motor (hijo fresco 72/72)

**Estado:** superseded · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor vivo tras el cierre de los ciclos 4-5 y el resto del 3: el overlay de molde21 quedo atras en tres archivos editados despues (tgd_battery_f11d, tgd_cobertura, tgd_delivery), medido por tgd_proceso (herencia_molde PENDIENTE 94/97). Este slice lo resincroniza completo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT28_REAL, nunca el hijo real): instalacion fresca rc=0, validate del hijo fresco 73/73 VERDE (gsh hijo 8350c2d5f0c4...). Tras este changeset se corre el empaquetado completo, que deja el zip instalable posterior a este molde con paquete_listo en OK. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT22B — Molde22 con mapa C4 completo y solape real (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El criterio SUPERSEDE_MISSING (advertencia) no tenia runner: el mapa C4 lo clasifico sin emisor y al construirle su check el veredicto fue inmediato ? 4 decisiones aceptadas declaran superseder a otra que sigue accepted sin replaced_by (ADR-043 sobre PDR-041, ADR-058 sobre ADR-023, ADR-HSM-ENTORNO-UMBRAL-1261 sobre ADR-022, ADR-SUPERSEDE-TECHO-155 sobre ADR-TECHO-TRAZ-147). Este slice gobierna las dos piezas: (1) el runner check_supersede_consistente en tgd_capability_check (registro bidireccional supersedes<->replaced_by, check 73 del gate), ejercitado por P56 (la inconsistencia plantada hace ROJO y el espejo la baja); (2) la reparacion de los 4 pares por la via de retiro que la propia op de decisiones ya gobernaba (mismo contenido intacto, estado superseded, replaced_by=la sustituta accepted que ya declaraba el supersede). Sin reescribir texto de ninguna decision: solo se completa el ciclo de vida que quedo a medias. Con esto el conjunto advertencia sin runner queda vacio (P54 actualizado a registro dinamico de checks). Techo de tgd_battery_f11d declarado en 86000B/44 exports en este slice (84378B/43 medidos con P54-P56). Las tres filas pre-firma (firmantes NULL) se retiran firmadas por los autores de la sustituta: la op excluye proponente/evaluador de la comparacion de contenido solo cuando la fila original carece de ambos (la guarda de sustituta aceptada no cambia).

**Nota de enmienda.** Correccion de identidad: titulo duplicado con ADR-HQ-MOLDE-SYNC-BATOPT19 por transformacion silenciosa del script de molde (cuarto caso); se sustituye sin tocar el contenido tecnico (nucleo ya sincronizado y probado en genesis REAL28).

## ADR-HQ-MOLDE-SYNC-BATOPT23 — Molde23 nucleo resincronizado (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor vivo tras el slice FRONT (#2551: cobertura por clase en la ruta y la Vista Motor, con la primera ocupacion de lane frontend de la historia ? el benchmark de solape real ya muestra 2 pares (actor,lane) con trabajo verdadero). Overlay completo de los modulos vivos del motor (97) + frontend vivo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT29_REAL, nunca el hijo real): instalacion fresca rc=0, validate del hijo fresco 73/73 VERDE (gsh hijo d593e23e13a7...). Tras este changeset se corre el empaquetado completo, que deja el zip instalable posterior a este molde con paquete_listo en OK. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT24 — Molde24 nucleo resincronizado con patrones/totales/cotejo (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor vivo tras los slices PATRONES (#2553: tabla completa de patrones absorbidos por categoria en el Registro, BD 92 + vault 30 con censo real), TOTVIS (#2554: totales_db en Sesion e incidentes total/ultimo en Auditoria, ventana honesta sin borrar nada), COTEJO (#2555: fila cotejo_registro en el proceso - ultimo changeset vs ultimo hallazgo, sha del frontend vivo, techos declarados - y limpieza de copias >=1 dia ejecutada) y TARJETA (#2556: plantilla AGENTS sin numeros rancios). Overlay completo de los modulos vivos del motor y el frontend vivo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT30_REAL, nunca el hijo real): instalacion fresca rc=0, micro-test ok, refuerzos VERDE, validate del hijo fresco 73/73 VERDE (gsh hijo 7dab1ec98101...). Tras este changeset se corre el empaquetado completo, que deja el zip instalable posterior a este molde con paquete_listo en OK. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT25 — Molde25 nucleo resincronizado con actualizacion auto y acciones (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el frontend vivo tras los slices AUTO (#2558: refresco suave cada 30s con guardas, ventana de Sesion ampliable 600->8000 y backup sin sha fijo; auditoria por modulo en estado/HQ_234/AUDITORIA_FRONTEND_MODULOS.md) y ACCIONES (#2559: whitelist /api/actions/* en el gateway - validar/proceso/limpiar/regen y paquete completo como job asincrono con estado - mas el panel Mantenimiento por script en la Vista Motor; verificadas en vivo: validar VERDE rc=0, proceso con cotejo, desconocida 404, regen REGEN_OK). Overlay completo del frontend vivo y el motor. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT31_REAL, nunca el hijo real): instalacion fresca rc=0, micro-test ok, refuerzos VERDE, validate del hijo fresco 73/73 VERDE (gsh hijo c1c7fc934812...). Tras este changeset se genera el paquete completo (via la propia accion por script), que deja el zip instalable posterior a este molde con paquete_listo en OK. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT26 — Molde26 nucleo resincronizado con build-reload/cobcache/vivo/limpieza (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor y el frontend vivos tras los slices BUILD (#2561: /api/status publica ui_build y la SPA recarga duro al cambiar el codigo, sin Ctrl+F5), COBCACHE (#2562: cobertura cacheada por GSH exacta en el gateway - fria 1403ms, caliente 2ms medidos - nunca rancia), VIVO (#2563: alarma SIN VIVO con antiguedad de datos si el SSE se corta) y LIMPIEZA (#2564: el inventario de copias del sandbox suma los prefijos propios tgd_broker y p28_/p29_ medidos en TEMP; 103 copias >=1d borradas ejecutando la limpieza, solo TEMP). Overlay completo del motor y el frontend vivos. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT32_REAL, nunca el hijo real): instalacion fresca rc=0, validate del hijo fresco 73/73 VERDE (gsh hijo 21fc6a02d7ae...). Tras este changeset se genera el paquete completo con la accion por script, que deja el zip instalable posterior a este molde con paquete_listo en OK. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT27 — Molde27 nucleo resincronizado con timeout/cancelar/historial/hijo/atlas (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor y el frontend vivos tras las propuestas 4-8 de la auditoria: TIMEOUT (#2566: timeoutMs en api.mjs, aviso a los 8s y boton reintentar en cobertura/dataset/patrones), CANCEL (#2567 + FIXH9 #2568: cancelar el paquete por el arbol con guarda de plataforma, rc=-2, progreso aproximado por bitacora etiquetado; verificado en vivo con job real cancelado y validate restaurado), HIST (#2569: ACCIONES_HISTORIAL.jsonl con ts/accion/rc/duracion y ultima accion visible), HIJO (#2570: asistente hijo-fresco por boton - staging HIJO_FRESCO_<ts> + genesis sin encender el hijo; verificado en vivo 73/73) y ATLAS (#2571: leyenda con denominador BD declarado y tour que no reaparece tras el refresco). Overlay completo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT33_REAL, nunca el hijo real): instalacion fresca rc=0, validate del hijo fresco 73/73 VERDE (gsh hijo 3971deaa6ba9...). Tras este changeset se genera el paquete completo con la accion por script. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT28 — Molde28 nucleo resincronizado con eventos/flow vivos (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor y el frontend vivos tras atender la observacion del Propietario: decisiones y checks no aparecian en Eventos (ventana 600 con 0 de cada uno, medido) pese a ser parte del ecosistema. EVENTOS (#2573) los alimenta sin retirarlos: ultimas 400 decisiones de la tabla como eventos con branch, ultimo FINAL de bateria como check vigente y representantes por tipo en ventana; FLOW (#2574) deriva la tira de fuentes vivas (validate por la ultima sesion BD, bateria por el ultimo FINAL 118/118, drill vencido declarado) en vez de artefactos congelados que declaraban ?vencido?; UNBUF (#2575) lanza el paquete con -u para que su progreso se mueva en vivo; FIXREP (#2576) completa representantes a 3 y busca el FINAL mas nuevo entre ambas evidencias. Overlay completo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT34_REAL, nunca el hijo real): instalacion fresca rc=0, validate del hijo fresco 73/73 VERDE (gsh hijo dd1a897b5e1c...). Tras este changeset se genera el paquete completo con la accion por script. El hijo real se actualiza desde ese paquete sin encenderlo aun. Hijos existentes: no heredan solos.

## ADR-HQ-MOLDE-SYNC-BATOPT29 — Molde29 nucleo resincronizado con hijo-autorreconocido (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo se re-sincroniza tras FIXHIJO (#2578): al actualizar el hijo real desde el molde26, su validate en su propia raiz quedo 72/73 con el unico rojo HIJO-VERIFIED, porque el resolver solo buscaba paquetes anidados (hijo_generado/hijo) y no la forma auto-hijo instalada (raiz con LLAVE_HIJO.txt + SEMILLA_V3.json + SEMILLA_ORIGEN_SHA256, la misma que el check ya contemplaba para dir_hijo). El resolver ahora se reconoce a si mismo solo con ambos marcadores (el padre no los tiene: su ruta 08_Hijo queda intacta, medida). Probado en sandbox fiel (check=True en ambos contextos) y por la puerta. Overlay completo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT35_REAL): instalacion fresca rc=0, hijo fresco 73/73 VERDE (gsh hijo 8de6b63eba3b...). Tras este changeset: paquete FINAL39 por boton y reinstalacion del hijo real desde el molde29 (respaldo del anterior), sin encenderlo.

## ADR-HQ-MOLDE-SYNC-BATOPT3 — Molde re-sincronizado tras Rust (hijo fresco 72/72, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor vivo tras deps/atlas/arbiter (#2148 tgd_deps, #2150 OBS-2 truncado, #2151-2154 revalidacion PATTERN, #2155 Atlas) (incluye lo de BATOPT #2138-#2146 y #2141 hardcopy+guardian, #2142 deriva, #2144 casos P37/P38, #2145 P38 sin-diario, #2146 frontend): los 91 modulos vivos + los 4 de genesis con sus parches de la genesis v2 intactos + frontend vivo (77 archivos). Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT4_REAL, nunca el hijo real): instalacion fresca rc=0, micro-test 9/9, refuerzos R1-R8 VERDE y validate del hijo fresco 72/72 VERDE (dominio NO_APLICA declarado por perfil, exigible con PERFIL_EXIGIR_DOMINIO=1). Asi todo proyecto hijo nuevo nace con el motor actual y puede trabajar su propio dominio (p. ej. Rust) sin sembrar el del taller. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT30 — Molde30 nucleo resincronizado con _copia hibrida (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo se re-sincroniza tras OPT (#2582): 32 hipotesis medidas en estado/HQ_234/OPTIMIZACION_CUANTIADA.md y la hibrida segura aplicada al _copia de la bateria (zips de entrega por enlace duro auditado sin escritores in-place; copias reales en 8 hilos medido 2.82s->1.64s; _copia completa nueva mediana 1.25s en caliente). Rechazadas con evidencia: enlazar evidencia (C2 corrompe el snapshot), copia minimal general (validate 68/73), motor enlazado sin auditoria de escritores. Techo de tgd_battery.py declarado 66000B. La equivalencia la prueba la bateria completa del paquete FINAL40 con su wall-clock frente a FINAL39 (1546s). Overlay completo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT36_REAL): instalacion fresca rc=0, hijo fresco 73/73 VERDE (gsh hijo 51046c5e78d0...). El hijo real actualizado a molde29 NO se reinstala en esta tanda (sin orden nueva); sigue apagado.

## ADR-HQ-MOLDE-SYNC-BATOPT31 — Molde31 nucleo resincronizado con pool de copias (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo se re-sincroniza tras RESET (#2584): pool de copias con reset auditado en la bateria (liberar resetea al snapshot - reales por stat con recopia en hilos, enlaces re-enlazados, BD siempre recopiada, extras del caso borrados - o borra con rmtree ante cualquier duda; sin marcador, comportamiento clasico). 111 liberaciones migradas en 8 ficheros. Medido: ciclo crear+liberar en caliente 0.19s frente a ~1.25s crear + ~2.2s borrar; correccion verificada en 3 procesos frescos (mutaciones restauradas, GSH copia == snapshot); P42 ok. La equivalencia completa la exige el paquete FINAL41 (118/118 con wall comparado contra FINAL40 905s). Overlay completo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT37_REAL): instalacion fresca rc=0, hijo fresco 73/73 VERDE (gsh hijo ab66edd9fdc3...). El hijo real queda en molde29 sin encender; reinstalarlo a molde31 espera orden.

## ADR-HQ-MOLDE-SYNC-BATOPT32 — Molde32 nucleo resincronizado con fixlib-pool (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo se re-sincroniza tras FIXLIB (#2586): el paquete FINAL41 aborto fail-closed (89/118, nada empaquetado) porque la migracion de liberaciones del pool dejo B._liberar_copia en f10/f11 donde B es import perezoso local a _copia() (NameError en P23/P24/P25, medido en el log). El arreglo restaura el patron de la casa: wrapper _liberar_copia por modulo con import perezoso dentro, como _copia(). Casos reales f11._p25_1 y f10._p24_8 en True aislados con el pool activo. La equivalencia completa la exige el paquete FINAL42 (118/118 con wall comparado contra FINAL40 905s). Overlay completo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT38_REAL): instalacion fresca rc=0, hijo fresco 73/73 VERDE (gsh hijo c438eacb5884...). El hijo real queda en molde29 sin encender.

## ADR-HQ-MOLDE-SYNC-BATOPT33 — Molde33 nucleo resincronizado con fixlib2-pool (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo se re-sincroniza tras FIXLIB2 (#2588): FINAL42 aborto fail-closed (12 casos, nada empaquetado) por el mismo patron perezoso en f8/f9 que FIXLIB arreglo en f10/f11 - B no existe a nivel de modulo en esas familias (NameError medido en el log). Wrappers _liberar_copia por modulo con import perezoso dentro, como _copia() en la casa; casos reales f8._p23_8 y f9._p24_9 en True aislados con el pool activo. La equivalencia completa la exige el paquete FINAL43 (118/118 con wall comparado contra FINAL40 905s). Overlay completo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT39_REAL): instalacion fresca rc=0, hijo fresco 73/73 VERDE (gsh hijo e5ee45a6cdda...). El hijo real queda en molde29 sin encender.

## ADR-HQ-MOLDE-SYNC-BATOPT34 — Molde34 nucleo resincronizado con vigias herencia/dataset (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo se re-sincroniza tras HERENCIA (#2591): el hijo debe heredar siempre y el dataset no congelarse sin avisar. tgd_proceso suma dos vigias medidas en cada corrida: herencia_hijo compara por sha el motor del hijo junto al workspace contra el nucleo vigente (medido PENDIENTE 92/101 al nacer el slice: el hijo estaba en molde29) y dataset_vigente compara specs unicas exportadas vs vivas (PENDIENTE si el rezago pasa de 10). DATASET_v9 exportada en esta tanda (2397 unicas, split 1917/480, delta 0). Overlay completo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT40_REAL): instalacion fresca rc=0, hijo fresco 73/73 VERDE (gsh hijo 350d4f93fb...). Tras el paquete FINAL44 se reinstala el hijo real desde este molde (con respaldo del molde29) y herencia_hijo debe pasar a OK; el hijo sigue sin encenderse.

## ADR-HQ-MOLDE-SYNC-BATOPT35 — Molde35 nucleo resincronizado con alertas-honestas y enlaces (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo se re-sincroniza tras dos correcciones reportadas por el Propietario en el frontend: ALERTAS (#2593: la evidencia historica de checks ya no pinta rojo eterno - severidad solo si el artefacto tiene menos de 48h, p.ej. el CHECK.json del 2026-12-06 con fallo por puertos ocupados; banner de check rojo solo si es fresco <24h; negativas PREFLIGHT_* rotuladas como rechazo esperado de la puerta al iterar, no como error de escritura) y ENLACE (#2594: el drawer de un evento enlaza al origen exacto - incidente/HQ-ADV en Auditoria con expediente abierto, negativa a su seccion, check a la metrica de bateria, y nodo ADR-HQ-* al Atlas con la regex completa y artifact decisions#; Auditoria honra los parametros del hash al montar). Overlay completo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT41_REAL): instalacion fresca rc=0, hijo fresco 73/73 VERDE (gsh hijo 40e81c27c864...). El hijo real queda en molde34 sin encender; reinstalarlo a molde35 espera orden.

## ADR-HQ-MOLDE-SYNC-BATOPT36 — Molde36 nucleo resincronizado con tour-vista y mirada-una (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo se re-sincroniza tras TOUR (#2596) y MIRADA (#2597), reportadas por el Propietario en Flujo: el tour de bienvenida tapaba la vista en cualquier ruta (arrancaba siempre tras cada recarga por cambio de codigo si nunca se salto) - ahora solo arranca en Atlas y se salta solo al navegar fuera, persistiendo como su boton; y 'El mismo camino, dos miradas' eran en realidad tres botones con la tabla de Procesos duplicada abajo del nivel N1 del propio DFD - ahora una sola mirada por defecto (Etapas simple), Plano tecnico con su tabla de Procesos dentro, y Datos que viajan, con titulos en llano. Overlay completo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT43_REAL): instalacion fresca rc=0, hijo fresco 73/73 VERDE (gsh hijo d3ce973ff732...). El hijo real queda en molde34 sin encender; reinstalarlo a molde36 espera orden.

## ADR-HQ-MOLDE-SYNC-BATOPT37 — Molde37 nucleo resincronizado con grafo-cache (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo se re-sincroniza tras GRAFO (#2599): el Atlas se quedaba en 'leyendo el grafo...' esperando sin timeout cuando el gateway tenia carga (el endpoint recalculaba el grafo completo en cada peticion: medido 70-115ms en reposo y picos de 695ms). Ahora /api/graph cachea por (scope,GSH,layers) exacta - misma GSH mismo grafo, GSH nueva recalcula, hit declarado desde_cache - y la vista pide con timeout de 20s, aviso a los 8s y boton reintentar: nunca una espera muda. Overlay completo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT44_REAL): instalacion fresca rc=0, hijo fresco 73/73 VERDE (gsh hijo b2575d4df96e...). El hijo real queda en molde34 sin encender.

## ADR-HQ-MOLDE-SYNC-BATOPT38 — Molde38 nucleo resincronizado con respira-cache-sesion (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo se re-sincroniza tras RESPIRA (#2601): el frontend entero se quedaba esperando (Atlas en 'tardando >8s', Motor en 'consultando', Sesion en 'cargando') porque collectSession cuesta ~950ms sincronicos por llamada y lo invocan el poll de 5s, el push SSE de 10s y cada broadcast - bloqueando el bucle del gateway en cascada bajo carga. Ahora collectSession cachea 2s por (scope,limit) coalesciendo esas llamadas, api.get acota toda espera a 25s por defecto (TIMEOUT tipado que los catch ya pintan) y la vista Sesion no solapa cargas y declara el fallo con reintento por pulso. Overlay completo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT45_REAL): instalacion fresca rc=0, hijo fresco 73/73 VERDE (gsh hijo 479703f7cca7...). El hijo real queda en molde34 sin encender.

## ADR-HQ-MOLDE-SYNC-BATOPT39 — Molde39 nucleo resincronizado con dataset-vigente-por-numero (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo se re-sincroniza tras FIXVIG (#2603): al exportar DATASET_v10 (2409 unicas, registrada en ssot_meta), el vigente elegido por orden lexicografico seguia siendo v9 en el gateway y en la fila dataset_vigente del proceso ('v9' > 'v10' como texto). Ahora ambos ordenan por el numero de version: medido v10 vigente con delta 0 en el proceso y validate restaurado a 73/73 tras el govern (la exportacion fuera de TX deja H01/NEW-02 interim que este changeset re-ancla, mismo patron que v9). Overlay completo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT46_REAL): instalacion fresca rc=0, hijo fresco 73/73 VERDE (gsh hijo 3221bf3ba193...). El hijo real queda en molde34 sin encender.

## ADR-HQ-MOLDE-SYNC-BATOPT4 — Molde re-sincronizado tras Go/ancla/MWG (hijo fresco 72/72, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor vivo tras deps/atlas/arbiter (#2148 tgd_deps, #2150 OBS-2 truncado, #2151-2154 revalidacion PATTERN, #2155 Atlas) (incluye lo de BATOPT #2138-#2146 y #2141 hardcopy+guardian, #2142 deriva, #2144 casos P37/P38, #2145 P38 sin-diario, #2146 frontend): los 93 modulos vivos + los 4 de genesis con sus parches de la genesis v2 intactos + frontend vivo (77 archivos). Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT5_REAL, nunca el hijo real): instalacion fresca rc=0, micro-test 9/9, refuerzos R1-R8 VERDE y validate del hijo fresco 72/72 VERDE (dominio NO_APLICA declarado por perfil, exigible con PERFIL_EXIGIR_DOMINIO=1). Asi todo proyecto hijo nuevo nace con el motor actual y puede trabajar su propio dominio (p. ej. Rust) sin sembrar el del taller. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT40 — Molde40 nucleo resincronizado con sesion-por-huella (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo se re-sincroniza tras RESPIRA2 (#2605): el frontend entero se quedaba esperando (Atlas en 'tardando >8s', Motor en 'consultando', Sesion en 'cargando', chrome en 'conectando...') porque collectSession es sincrono y caro (~950ms medido con limit 600) y lo invocan el poll de 5s, el push SSE de 10s y cada broadcast: sin cambios en la BD se recalculaba igual, bloqueando el bucle del gateway en cascada bajo carga. Ahora la proyeccion se cachea por huella de cambio (BD+WAL size@mtime + outbox, tope 30s): sin cambios se reutiliza entre polls/pushes y con cambios se recalcula al instante; y la chrome declara 'sin vivo reintentando hace Xs' aun sin primer status. Overlay completo. Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT47_REAL): instalacion fresca rc=0, hijo fresco 73/73 VERDE (gsh hijo a1a76cece7c6...). El hijo real queda en molde39 sin encender.

## ADR-HQ-MOLDE-SYNC-BATOPT41 — Molde40 nucleo resincronizado con deteccion DSH incorporada (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-13 · **Dominio:** arquitectura

**Decisión.** El nucleo se re-sincroniza tras DSHDET (#2607) y su gobierno (#2608): la vista Harness declaraba OpenCode 99% mientras la sesion activa corre en DeepSeek Harness, porque el gateway heredo el entorno OPENCODE_* de su lanzador y collectLogSignals(dsh) bloqueaba mas de 120s con el expand recursivo viejo. Ahora harness.mjs suma las senales reales de DSH (env DSH_PROFILE/PROFILE_DIR/INSTALL_DIR/NODE_EXECUTABLE, proceso DeepSeek Harness en cadena y lista, configs reales del perfil desktop), reparte el peso hacia la cadena de ancestros (simetrico; OpenCode intacto desde OpenCode) y adapters.mjs expande con una sola caminata acotada (dsh: 48ms medidos en vivo; opencode 0ms, mismo resultado). Overlay completo de los 3 archivos. Medido antes de gobernar en staging temporal (estado/MOLDE_BATOPT48_REAL): instalacion fresca rc=0 en 108s, micro-test ok, hijo fresco 73/73 VERDE (gsh hijo 4da33494bdff...). El hijo real queda en molde39 sin encender (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT42 — Molde40 nucleo resincronizado con deteccion DSH y bateria hermetica (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-13 · **Dominio:** arquitectura

**Decisión.** El nucleo se re-sincroniza tras FIXP2711 (#2610), que sigue a DSHDET (#2607/#2608) y molde41 (#2609): la bateria completa media 117/118 en serial (FINAL52) con unico fallo P27.11, porque el caso dependia de una llave ambiental para ejercitar el rechazo de score malformado sobre un transporte interceptado. Ahora el caso inyecta su propia llave mock sin red solo si falta (cero semantica JEV nueva; P27.11/P27.9/P27.1 aislados 3/3) y la bateria vuelve a ser hermetica al entorno. Overlay completo (tgd_battery_f11d). Medido antes de gobernar en staging temporal (estado/MOLDE_BATOPT49_REAL): instalacion fresca rc=0 en 102s, micro-test ok, hijo fresco 73/73 VERDE (gsh hijo 20e528d187b9...). El hijo real queda en molde39 sin encender (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT43 — Molde40 nucleo resincronizado con escaneo de plugins DSH (hijo fresco 73/73, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-13 · **Dominio:** arquitectura

**Decisión.** El nucleo se re-sincroniza tras FECHAS (#2612) y PLUGINS (#2613), que siguen a FIXP2711 (#2610) y molde42 (#2611): cuando el sistema detecta DSH, ahora escanea los plugins del perfil activo (bundles de package.json: bundles:29 medidos en sandbox y en vivo) y la vista Harness los refleja en el detalle por harness, sin degradar a OpenCode ni a los demas adaptadores. Las decisiones viejas con fecha fija erronea de tooling quedan corregidas por sustitutas con fecha real (las decisiones son inmutables) y govern_slice ya usa fecha dinamica. Overlay completo (gateway/harness.mjs + ui/views/harness.mjs). Medido antes de gobernar en staging temporal (estado/MOLDE_BATOPT50_REAL): instalacion fresca rc=0 en 118s, micro-test ok, hijo fresco 73/73 VERDE (gsh hijo 179ed2b0446c...). El hijo real queda en molde39 sin encender (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT5 — Molde re-sincronizado tras JEV-CFG/honestidad (hijo fresco 72/72, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor vivo tras deps/atlas/arbiter (#2148 tgd_deps, #2150 OBS-2 truncado, #2151-2154 revalidacion PATTERN, #2155 Atlas) (incluye lo de BATOPT #2138-#2146 y #2141 hardcopy+guardian, #2142 deriva, #2144 casos P37/P38, #2145 P38 sin-diario, #2146 frontend): los 93 modulos vivos + los 4 de genesis con sus parches de la genesis v2 intactos + frontend vivo (77 archivos). Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT6_REAL, nunca el hijo real): instalacion fresca rc=0, micro-test 9/9, refuerzos R1-R8 VERDE y validate del hijo fresco 72/72 VERDE (dominio NO_APLICA declarado por perfil, exigible con PERFIL_EXIGIR_DOMINIO=1). Asi todo proyecto hijo nuevo nace con el motor actual y puede trabajar su propio dominio (p. ej. Rust) sin sembrar el del taller. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT6 — Molde re-sincronizado tras flujo/auditoria accionable (hijo fresco 72/72, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor vivo tras deps/atlas/arbiter (#2148 tgd_deps, #2150 OBS-2 truncado, #2151-2154 revalidacion PATTERN, #2155 Atlas) (incluye lo de BATOPT #2138-#2146 y #2141 hardcopy+guardian, #2142 deriva, #2144 casos P37/P38, #2145 P38 sin-diario, #2146 frontend): los 93 modulos vivos + los 4 de genesis con sus parches de la genesis v2 intactos + frontend vivo (77 archivos). Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT7_REAL, nunca el hijo real): instalacion fresca rc=0, micro-test 9/9, refuerzos R1-R8 VERDE y validate del hijo fresco 72/72 VERDE (dominio NO_APLICA declarado por perfil, exigible con PERFIL_EXIGIR_DOMINIO=1). Asi todo proyecto hijo nuevo nace con el motor actual y puede trabajar su propio dominio (p. ej. Rust) sin sembrar el del taller. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT7 — Molde re-sincronizado tras patrones/JEV visible (hijo fresco 72/72, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor vivo tras deps/atlas/arbiter (#2148 tgd_deps, #2150 OBS-2 truncado, #2151-2154 revalidacion PATTERN, #2155 Atlas) (incluye lo de BATOPT #2138-#2146 y #2141 hardcopy+guardian, #2142 deriva, #2144 casos P37/P38, #2145 P38 sin-diario, #2146 frontend): los 93 modulos vivos + los 4 de genesis con sus parches de la genesis v2 intactos + frontend vivo (77 archivos). Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT8_REAL, nunca el hijo real): instalacion fresca rc=0, micro-test 9/9, refuerzos R1-R8 VERDE y validate del hijo fresco 72/72 VERDE (dominio NO_APLICA declarado por perfil, exigible con PERFIL_EXIGIR_DOMINIO=1). Asi todo proyecto hijo nuevo nace con el motor actual y puede trabajar su propio dominio (p. ej. Rust) sin sembrar el del taller. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT8 — Molde re-sincronizado tras encoding/proceso/dataset (hijo fresco 72/72, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor vivo tras deps/atlas/arbiter (#2148 tgd_deps, #2150 OBS-2 truncado, #2151-2154 revalidacion PATTERN, #2155 Atlas) (incluye lo de BATOPT #2138-#2146 y #2141 hardcopy+guardian, #2142 deriva, #2144 casos P37/P38, #2145 P38 sin-diario, #2146 frontend): los 93 modulos vivos + los 4 de genesis con sus parches de la genesis v2 intactos + frontend vivo (77 archivos). Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT9_REAL, nunca el hijo real): instalacion fresca rc=0, micro-test 9/9, refuerzos R1-R8 VERDE y validate del hijo fresco 72/72 VERDE (dominio NO_APLICA declarado por perfil, exigible con PERFIL_EXIGIR_DOMINIO=1). Asi todo proyecto hijo nuevo nace con el motor actual y puede trabajar su propio dominio (p. ej. Rust) sin sembrar el del taller. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-BATOPT9 — Molde re-sincronizado tras registro/dataset visible (hijo fresco 72/72, sin encender hijos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se re-sincroniza con el motor vivo tras deps/atlas/arbiter (#2148 tgd_deps, #2150 OBS-2 truncado, #2151-2154 revalidacion PATTERN, #2155 Atlas) (incluye lo de BATOPT #2138-#2146 y #2141 hardcopy+guardian, #2142 deriva, #2144 casos P37/P38, #2145 P38 sin-diario, #2146 frontend): los 93 modulos vivos + los 4 de genesis con sus parches de la genesis v2 intactos + frontend vivo (77 archivos). Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT10_REAL, nunca el hijo real): instalacion fresca rc=0, micro-test 9/9, refuerzos R1-R8 VERDE y validate del hijo fresco 72/72 VERDE (dominio NO_APLICA declarado por perfil, exigible con PERFIL_EXIGIR_DOMINIO=1). Asi todo proyecto hijo nuevo nace con el motor actual y puede trabajar su propio dominio (p. ej. Rust) sin sembrar el del taller. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).

## ADR-HQ-MOLDE-SYNC-V62 — Molde sincronizado con el motor mejorado V62 (hijo fresco 72/72, deuda cerrada)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El nucleo de taller/instalador se sincroniza con el motor vivo tras las mejoras gobernadas (#2091 extraer-tree, #2092/#2097 familias, #2093 workers, #2098 pycache hash-validado en la bateria del hijo, #2099 check54-tree, #2101 checks de perfil): los 90 modulos vivos + 4 de genesis con sus parches de #2096 intactos + frontend vivo. Instalacion fresca medida desde staging: rc=0, refuerzos R1-R8 VERDE, micro-test 9/9 y validate del hijo 72/72 VERDE (dominio en NO_APLICA declarado por perfil, exigible con PERFIL_EXIGIR_DOMINIO=1 cuando el proyecto declare su dominio). DEUDA-MOLDE-VIVO-72 se cierra: lo estructural lo resuelve la genesis v2 (#2096) y lo de dominio queda como opt-in de perfil por proyecto, sin plantillas sembradas. Hijos existentes sin cambios.

## ADR-HQ-MOLDE-TAREA-FIX12 — Re-anclaje de tareas molde11/molde12 a su changeset real (GATE-PLAN)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** El script de gobierno de molde12 derivo del de molde11 sin renombrar el task_id: el task_upsert con id TAREA-HQ-MOLDE-SYNC-BATOPT11 y changeset_id nuevo (#2225) actualizo la fila existente y le robo el ancla a TAREA-HQ-MOLDE-SYNC-BATOPT11 original, dejando al changeset #2187 sin prueba de cierre (GATE-PLAN ROJO, medido tras el commit: la tarea correcta existe pero apunta al changeset equivocado). Este slice re-ancla ambas tareas a su changeset real con dos task_upsert: BATOPT11 vuelve a #2187 con su evidencia original, y BATOPT12 nace anclada a #2225 con la evidencia de la genesis REAL13. Sin cambios de archivos.

## ADR-HQ-MOLDE-VIVO — Molde del instalador refrescado al motor vivo con deuda declarada (hijo 61/72 al nacer)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El molde del instalador (taller/instalador/nucleo) se refresca al motor vivo gobernado (01_Motor_SSoT: 90 módulos vivos + 4 de génesis propios del núcleo; 10_Frontend vivo). La génesis (tgd_activar_hijo.py, solo existe en el núcleo) se adapta al motor vivo con cuatro neutralizaciones medidas en instalación fresca de staging: revisores proponente/evaluador de instalación en la ley V3 y en ops de la semilla; omisión declarada de las redefiniciones ADR-101/ADR-103 de remate_final (inmutabilidad viva); FK en OFF durante la tx de semilla (la derivación referencia ADR del taller de origen no sembrados: 14 de 94 módulos); migraciones v15->v14->v13 tras el changeset de fundación con control de génesis explícito y changeset de transición (cadena H02 continua). Instalación fresca medida (estado/MOLDE_REF): INSTALAR rc=0, pared negativa cazada y positiva aplicada, refuerzos R1-R8 VERDE, micro-test 9/9, validate del hijo 61/72. Deuda declarada DEUDA-MOLDE-VIVO-72: el hijo nace con 11 rojos — 3 preexistentes con el molde viejo (NEW-02, NEW-03, PREFLIGHT) y 8 propios de checks del motor vivo que asumen dominio/artefactos de taller (F09, A01, A03, OBS-1, HIJO-VERIFIED, AGENTS-NUCLEO, CAP-01, CAP-05), remediables por la gobernanza propia del hijo. Los hijos ya instalados NO cambian (cada uno conserva su motor).

## ADR-HQ-MWG-TABLES — Tablas del frontend segun Modern Web Guidance (responsive-table): caption, region, scope y sticky

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** La guia responsive-table de Modern Web Guidance (skill oficial de Chrome para agentes web, v1.0) exige fundacion semantica (table/thead/th con scope), contenedor region con tabindex y nombre accesible, caption, headers sticky y adaptacion por contenedor. Medido antes del cambio: la tabla de bateria de Flujo tenia thead pero sin caption, sin region tabindex y sin sticky; la lista accesible del Atlas tampoco tenia scope. Este slice aplica la guia a esas dos tablas y al CSS compartido (.table-wrap con container-type inline-size, thead sticky, caption con estilo), verificado con node --check, servidor sirviendo los archivos nuevos byte a byte y contraste antes/despues de las marcas de la guia. La guia se adopta como criterio de los slices frontend futuros (buscarla primero, como manda su skill), sin migrar el frontend vanilla actual a ningun framework: React/Astro/Svelte/Solid/Vue quedan evaluados para perfiles de hijo (ver FRONTEND_STACK_EVAL.md), no impuestos al taller.

## ADR-HQ-NEC-COBERTURA-2063 — Viabilidad gobernada de N-COBERTURA

**Estado:** accepted · **Fecha:** 2026-12-07 · **Dominio:** arquitectura

**Decisión.** Veredicto viable para N-COBERTURA. Evidencia: GET /api/process-coverage 40/40 procesos ? 12 aristas de 1625 ? 113 flujos ? 524 ramas. Condici?n de cierre: censo con denominador; sin atribuci?n de ramas por texto. No se instala nada desde la UI; la puerta decide. Negativa: si la evidencia o la condici?n no se mantienen, la necesidad vuelve a abierta.

## ADR-HQ-NEC-CONTRATOS-DOMINIO-2063 — Viabilidad gobernada de N-CONTRATOS-DOMINIO

**Estado:** accepted · **Fecha:** 2026-12-07 · **Dominio:** arquitectura

**Decisión.** Veredicto viable_con_condicion para N-CONTRATOS-DOMINIO. Evidencia: 90 contratos AST .py; 0 .mjs; DEUDA-FRONTEND-NODE-CONTRACT declarada. Condici?n de cierre: no cerrar hasta contrato AST para Node o adaptador Python. No se instala nada desde la UI; la puerta decide. Negativa: si la evidencia o la condici?n no se mantienen, la necesidad vuelve a abierta.

## ADR-HQ-NEC-EVIDENCIA-FRESCA-2063 — Viabilidad gobernada de N-EVIDENCIA-FRESCA

**Estado:** accepted · **Fecha:** 2026-12-07 · **Dominio:** arquitectura

**Decisión.** Veredicto viable para N-EVIDENCIA-FRESCA. Evidencia: m?trica restore: d?as desde HG_DRILL m?s nuevo + sha256 del artefacto; alerta >90 verificada con fecha simulada. Condici?n de cierre: drill vencido debe mostrarse ROJO, nunca verde. No se instala nada desde la UI; la puerta decide. Negativa: si la evidencia o la condici?n no se mantienen, la necesidad vuelve a abierta.

## ADR-HQ-NEC-IMPACTO-2063 — Viabilidad gobernada de N-IMPACTO

**Estado:** accepted · **Fecha:** 2026-12-07 · **Dominio:** arquitectura

**Decisión.** Veredicto viable para N-IMPACTO. Evidencia: preflight APROBADO con bloque impacto {nodos,no_visibles,nodos_transitivos}; aristas declaradas. Condici?n de cierre: spec sin impacto no pasa. No se instala nada desde la UI; la puerta decide. Negativa: si la evidencia o la condici?n no se mantienen, la necesidad vuelve a abierta.

## ADR-HQ-NEC-NEGATIVAS-2063 — Viabilidad gobernada de N-NEGATIVAS

**Estado:** accepted · **Fecha:** 2026-12-07 · **Dominio:** arquitectura

**Decisión.** Veredicto viable para N-NEGATIVAS. Evidencia: GET /api/session by_kind.negative=272; preflight_rejects=30; negative visible en UI. Condici?n de cierre: badge con censo y enlace al evento real. No se instala nada desde la UI; la puerta decide. Negativa: si la evidencia o la condici?n no se mantienen, la necesidad vuelve a abierta.

## ADR-HQ-NEC-PUERTOS-2063 — Viabilidad gobernada de N-PUERTOS

**Estado:** accepted · **Fecha:** 2026-12-07 · **Dominio:** arquitectura

**Decisión.** Veredicto viable para N-PUERTOS. Evidencia: /api/healthy ok en 7433; check:ports con 7431/7433 padre y 7436/7438 hijo. Condici?n de cierre: puerto ocupado/prohibido aborta. No se instala nada desde la UI; la puerta decide. Negativa: si la evidencia o la condici?n no se mantienen, la necesidad vuelve a abierta.

## ADR-HQ-NEEDS-SELECT — Selección de necesidades sin veredicto como propuesta a estudiar

**Estado:** accepted · **Fecha:** 2026-12-06 · **Dominio:** arquitectura

**Decisión.** Enviar a la próxima sesión crea una PROPUESTA con no_es_instalacion=true; por eso la falta de veredicto de viabilidad no deshabilita la selección. Solo un veredicto no viable, rechazado o archivado bloquea. La puerta sigue decidiendo y nada se instala desde la UI.

## ADR-HQ-OBS2-DERIVE — Derivar las aristas usa de contracts.conexiones (OBS-2 tras #2099)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La arista 'usa' tgd_check_54.py -> tgd_contract_scan.py nace de la conexion declarada en el contrato #2099 pero no se derivo porque la derivacion de usa exige la clave raiz contract_sync en la spec (F22-I, reparar_derivacion_usa). OBS-2 cazo la divergencia en el validate posterior (DERIVATION != REALITY: CONEXIONES SIN ARISTA). Este changeset deriva con contract_sync raiz: sincroniza contratos (sin cambio de hashes) y deriva las aristas usa que contracts.conexiones ya declara. Sin edicion de motor; el grafo queda igual que el codigo.

## ADR-HQ-OBS2-TRUNCADO — OBS-2: detalle de derivacion sin truncar a media palabra + perdon acotado de la cola legada

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Al crecer el motor a 91 modulos, la fila de derivacion #211 del changeset de tgd_deps quedo truncada a 2000 caracteres a media palabra (mod:tg) y OBS-2 la cazaba como nodo fantasma en cada validate. Dos correcciones: (1) el generador (tgd_graph, sitios ADR-033 y ADR-033-REG) ahora corta el detalle en limite de token con marcador +TRUNCADO (que no es nodo), nunca a media palabra; (2) OBS-2 ignora SOLO el token final cuando el detalle legado mide exactamente 2000 y ese token mod: no termina en .py (resto de truncado, no declaracion). Sandbox en copia: _detalle_corto deja 116 tokens completos + marcador; OBS-2 en copia con la fila #211 legacy da VERDE; un fantasma plantado en medio del detalle (via sesion del motor en la copia) sigue dando ROJO nombrado. Sin amnistia: la divergencia real se arreglo en el generador y la regla legacy esta acotada a la cola truncada exacta. El primer amend de este slice aborto por un defecto de la propia edicion (helper insertado dentro de _derivar_registro, TypeError al desempaquetar, changeset #2149 abortado registrado); corregido y reprobado en sandbox con llamada real a derivar_grafo en copia antes de re-gobernar.

## ADR-HQ-OBS3-BATCH — Conteo OBS-3 en una pasada con semantica identica

**Estado:** accepted · **Fecha:** 2026-12-09 · **Dominio:** arquitectura

**Decisión.** verificar_postcommit precuenta aristas activas por extremo en una sola lectura (auto-arista cuenta 1, como el OR original) y suma por token desde el diccionario. Medido: 2,31 s -> 0,01 s, mismo resultado [] y equivalencia 0 discrepancias contra la logica antigua por token.

## ADR-HQ-OCUPACION-FIRMADA — Ocupacion firmada: declarar, persistir y rechazar el solape duro (PREFLIGHT_OCUPACION_*)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La spec puede declarar ocupacion{actor,lane,conjunto,vence_ts} (clave adoptada en SOBRE_CERRADO por esta enmienda). El preflight la valida fail-closed: sobre cerrado de campos, actor igual a TGD_AGENTE_ID del entorno (la identidad se firma desde el entorno, no desde el texto), lane no vacia, conjunto no vacio citado en el impacto declarado, vence_ts ISO con zona y futura (UTC-EXPLICITO) ? codigos PREFLIGHT_OCUPACION_INVALIDA y PREFLIGHT_OCUPACION_SOLAPADA. El solape duro se detecta contra el registro vivo en ssot_meta (tabla-diario, fuera del hash de estado): mismo nodo vigente ocupado por otro carril o actor. El amend persiste la declaracion dentro de la misma TX (clave ocupacion:<actor>:<lane> con changeset_id): si la TX abota, no persiste. Con esto el dataset futuro nace con atribucion y solapes etiquetados de forma natural (declaracion contra declaracion), habilitando el benchmark de solape. Caso P46 (107->108, re-claveo F6 en tgd_testsel): A declara y persiste, B solapa y el preflight lo rechaza con el codigo propio, C disjunta aprueba ? todo en la copia. Techos declarados en LIMITES_POR_ARCHIVO: tgd_preflight 59392->62000 (61123B medidos con la validacion) y tgd_battery_f11d 62000 (59269B con P44-P46), patron S3/F4b.

## ADR-HQ-OCUPACION-OPCIONAL — La ocupacion es opcional en la forma del sobre (las specs viejas no faltan en ella)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** extraer_forma('spec') del arbitro clasifica todo campo del sobre como requerido salvo contract_sync/spec_version/impacto: al adoptar la clave ocupacion en F6 (#2208), la forma re-extraida la marco requerida y las specs historicas sin ella (p. ej. #1820/#1827/#1843, con propuesta rechazada TTL_PAR) pasaron a PATTERN_STRUCTURAL_DIVERGENCE. Correccion de diseno en el punto exacto de adopcion: ocupacion entra en la tupla de opcionales de extraer_forma (como contract_sync cuando nacio), porque un campo adoptado despues no puede ser requerido para las specs que ya existian sin el. Verificado por ensayo completo en copia desechable: amend de este slice (contract_sync re-ancla el hash del arbitro editado -> _drift falso -> la relajacion de battery_proof vuelve a aplicar), escanar+revalidar del arbitro y validate --solo PATTERN en VERDE en la copia. En vivo, tras este changeset, se repite el ciclo del arbitro y el validate completo debe quedar VERDE con las formas re-extraidas (ocupacion opcional).

## ADR-HQ-OPT-CUANTIADA — Optimizacion cuantificada del cuello _copia: zips enlazados + copia real en paralelo (32 hipotesis medidas)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Sobre la auditoria forense (cuello = copias del sandbox por caso), 32 hipotesis medidas en estado/HQ_234/OPTIMIZACION_CUANTIADA.md. Aplicada la hibrida segura: los zips de entrega de la raiz viajan por enlace duro (fallback a copia; ningun caso de bateria escribe in-place un zip existente - auditado por grep: el unico escritor crea entrega_bateria.zip nuevo) y las copias reales de _copia_arbol (1.667 ficheros) van en paralelo con 8 hilos (medido 2.82s serial vs 1.64s; _copia completa nueva: mediana 1.25s en caliente frente a 6.26s de la anterior en las mismas condiciones de medicion). Rechazadas con evidencia: enlazar evidencia (una escritura in-place sobre enlace corrompe el snapshot, demostrado), copia minimal general (validate completo 68/73 en minimal), mas workers (contencion medida), validate in-process (ahorro ~18s contra perder aislamiento). Techo de tgd_battery.py declarado 66000B en LIMITES_POR_ARCHIVO (exports intactos). La equivalencia la exige el paquete: bateria completa 118/118 con wall-clock comparado contra FINAL39 (1546s); si no mejora o rompe, se revierte por la puerta.

## ADR-HQ-OPT-RESET — Pool de copias con reset en la bateria: crear+liberar en 0.19s (antes ~3.4s)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Siguiente palanca medida tras OPT: borrar una copia costaba ~2-3s y crearla ~1.25s, por caso. Este slice reutiliza las copias: _copia() saca de un pool por proceso (tope 4) una copia ya reseteada por _liberar_copia(), que restaura el estado del snapshot (reales por stat+recopia en hilos, enlaces re-enlazados si fueron des-enlazados, BD siempre recopiada del snapshot, extras del caso borrados, zips re-enlazados, estado/registro recreados) y ante cualquier duda borra con rmtree como siempre. Las 111 liberaciones rmtree(tmp) de los 8 ficheros de bateria migran a _liberar_copia (sin marcador de pool el comportamiento es el clasico, fail-safe). Medido: ciclo crear+liberar en caliente 0.19s x3; correccion verificada en 3 procesos frescos (BD/fichero/motor mutados quedan restaurados, GSH copia == snapshot); P42 ok. Techos declarados: tgd_battery.py 71000B/42 exports. La equivalencia completa la exige el paquete FINAL41 (118/118 con wall comparado contra FINAL40 905s).

## ADR-HQ-P45-OCUPACION — P45 declara su propia ocupacion y converge su impacto (el gate ya no lo deja sin fila)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** FINAL22 cazo la segunda fragilidad de caso por crecimiento del sistema: P45 mutaba la spec mas reciente, que desde C6 ya trae ocupacion{actor del tooling} generada por govern_slice.build_spec; el caso fijaba otro actor solo en el entorno, la pared rechazaba en el gate (PREFLIGHT_OCUPACION_INVALIDA por actor distinto al firmado) y el amend no persistia fila abortada ? el caso media una fila que nunca nacio. Correccion en dos piezas, mismo patron que FIXP46: (1) el caso declara su propia ocupacion firmada (agente-p45@test, lane motor, conjunto=[la decision atacada], vence +1d), y (2) convergencia dinamica del impacto citando los nodos que la pared nombra en cada rechazo, en vez de la lista fija que el grafo ya supero. Sin cambios en el motor: la pared tenia razon dos veces. La corrida FINAL22 queda como evidencia (109/110, unico fallo este); esta correccion se recertifica en la FINAL siguiente. El crecimiento del caso (convergencia+ocupacion) declara su techo en 66000B en LIMITES_POR_ARCHIVO dentro de este mismo slice (64667B medidos, patron B6); exports intactos en 36.

## ADR-HQ-P46-AISLAMIENTO — P46 aislado del registro vivo de ocupaciones (nodos libres del conjunto vigente)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** FINAL21 lo cazo: con el tooling declarando ocupacion en cada slice (C6), la copia de la bateria hereda el registro vivo y el caso P46 elegia su nodo A sin mirar: la propia pared rechazaba su spec A por solape contra la ocupacion real del tooling (mismo nodo, otro actor) y el caso caia aunque el mecanismo F6 funcionaba ? de hecho funcionaba demasiado bien. Correccion del caso: antes de elegir nodos, se leen los conjuntos vigentes de ssot_meta en la copia y solo se usan nodos del impacto fuera de todo conjunto vivo (si no quedan 2, el caso falla con el detalle). Sin cambios en el motor de ocupacion: la pared tenia razon. La corrida 1 de FINAL21 (36/110) fue un fallo ambiental de esa ejecucion (validate sin veredicto en workers; los casos muestreados pasan en aislamiento y la corrida 2 identica dio 109/110 con este unico fallo real).

## ADR-HQ-P51-IDEMPOTENTE — P51 idempotente: el desenlace del rewire se exige igual antes y despues del slice C5

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** FINAL25 lo cazo: P51 exigia antes>0 enlaces en C09 (estado pre-rewire), pero tras gobernar C5 en vivo la copia de la bateria ya nace con C09 recableada y el caso caia sobre un estado que el propio slice habia producido. Correccion del caso, sin tocar la op: el desenlace exigible es el mismo en ambos mundos (C09 sin enlaces; C20 con los modulos migrados y NEW-04), y la op es idempotente sobre un origen ya vacio (mueve 0 filas y no falla). El detalle del caso sigue reportando el antes medido para que la transicion quede visible en el log.

## ADR-HQ-PAQ-ENLACE — paquete_listo enlazado a P7 Publicacion (fin de la huerfan?a del grafo)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El slice PAQ registro el proceso paquete_listo en la tabla processes pero sin aristas: H07 lo declara nodo sin ninguna relacion (blast radius ciego) y DFD-2 sin flujo que lo cubra (validate 71/73, medido tras el commit). El enlace con semantica real ya existe en el grafo: P7 Publicacion y acta declara en su descripcion el empaquetado del taller como parte de su cierre. Este slice enlaza paquete_listo -> P7 con dependencia afecta (la reconciliacion depreca las usa sin conexion AST, medido) y flujo paquete_instalable (el zip posterior al molde alimenta la publicacion), y deja la fila del proceso exactamente donde el grafo la necesita. Verificado en copia: H07 y DFD-2 VERDE tras el enlace.

## ADR-HQ-PAQ-FLUJO — El flujo paquete_instalable se compone con el atomo paquete (diccionario cerrado respetado)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El slice FIXPAQ (#2540) enlazo paquete_listo a P7 con dependencia afecta y flujo nuevo, pero la composicion del flujo se escribio en prosa libre (zip posterior al molde -> publicacion): el chequeo de diccionario (F02/DFD-1) exige que todo token de una composicion sea un atomo definido en elements o en los registros, y nacio ROJO por tokens sin definir. Correccion gobernada en dos piezas: (1) el atomo paquete entra a elements con su formato y regla (el zip instalable posterior al molde que alimenta la publicacion), y (2) el flujo se versiona con flow_set a la composicion { paquete }, que es el vocabulario cerrado del DFD. La arista afecta activa no cambia: H07 sigue verde y DFD-2 sigue cubierto, ahora con composicion valida.

## ADR-HQ-PAQ-ZONAHORARIA — paquete_listo compara en UTC: el zip fresco ya no nace PENDIENTE por zona horaria

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Tras el empaquetado completo que dejo paquete_listo en PENDIENTE sobre un zip recien escrito, la causa medida es de comparacion, no de paquete: el chequeo formatea el mtime del zip con fromtimestamp sin zona (hora local) y lo compara contra los ts UTC de changesets en la BD; en UTC-4 todo zip parece anterior a su propio molde durante 4 horas. Correccion de una linea con su porqu? en el codigo: el mtime se convierte a UTC explicito antes de comparar (UTC-EXPLICITO, ADR-076). El paquete completo ya cerro antes de este arreglo (zip 27145701B, bateria 118/118, ataques cerrados); este slice solo gobierna la comparacion para que el paso 17 diga la verdad.

## ADR-HQ-PAQFIX-PROSA — La cita ADR-050 en delivery vuelve a ser prosa (el vaciador ya no la cuenta como rastro)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El empaquetado completo aborto en el Vaciador Evolutivo (NEW-E/B5): el mensaje de error de delivery_insert cita la ley como (ADR-050 seccion 3) en un literal cuyo resto fuera del id mide exactamente 5 caracteres ? la regla exige mas de 5 para contar como cita en prosa, asi que el identificador pelado se conto como valor cableado del taller y el nucleo no pudo viajar. La correccion no borra la cita ni la esconde en un comentario: la convierte en la prosa completa que siempre fue (segun la ley de entregas ADR-050, valida el recibo externo), con lo que B5 la reconoce como cita y el vaciador verifica 0 rastros. Verificado en solitario antes de gobernar: tgd_evolve rc=0 con nucleo limpio (NEW-01/02/03 VERDE en su validador; los checks de datos en ROJO por diseno hasta el onboarding, deuda H20 ya revisada).

## ADR-HQ-PAQUETE-CANCELAR — Cancelar el paquete en curso con progreso aproximado declarado

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El job del paquete completo corria ~25 min sin manera de detenerlo desde la UI. Este slice agrega la cancelacion por el arbol de procesos (taskkill /T /F: tgd_package anida los procesos de la bateria y matar solo al padre dejaria huerfanos), con cierre rc=-2 cancelado, 409 honesto si no hay job, y progreso aproximado en el estado (bytes de bitacora frente a la corrida previa, etiquetado siempre como aproximado, mas segundos transcurridos). La Vista Motor estrena el boton cancelar y muestra avance y tiempo en su polling.

## ADR-HQ-PAQUETE-LISTO — Paquete listo permanente: paso 17 del proceso verifica el zip instalable contra el ultimo molde

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Regla del Propietario: con cada actualizacion debe quedar un hijo empaquetado listo para instalar cuando el decida. Medido: el zip existente era del 2026-12-01, anterior a todos los moldes de diciembre ? vencido en silencio. Este slice lo convierte en procedimiento verificable: el checklist del agente (tgd_proceso) gana el paso paquete_listo, que exige el zip posterior al ultimo changeset de molde (si no, PENDIENTE con la evidencia exacta y el comando a correr), y el proceso queda registrado en la tabla processes por process_insert. El empaquetado mismo se ejecuta tras este slice con tgd_package completo (publica, acepta, corre la bateria y firma el zip con sus valores externos), y el paso 17 lo deja en OK observable en cada sesion siguiente.

## ADR-HQ-PAQUETE-UNBUF — Paquete por boton sin buffer (-u): progreso visible durante la corrida

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** En FINAL37 el progreso aproximado por bitacora se quedo en ~0 casi toda la corrida: la salida de tgd_package al pipe va buffereada y el log solo crec?a al final. Este slice lanza el paquete con python -u, asi la bitacora del job se escribe en vivo y el porcentaje aproximado (y la cola visible) se mueven durante los ~25 minutos, no solo al terminar.

## ADR-HQ-PATRONES-ABSORB — Absorcion de patrones GOBERNANZA analizados: 10 cuadran y 2 formas --suffix se corrigen a su uso real

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Analisis uno a uno de las 12 formas PAT-FORM s en GOBERNANZA solicitadas para absorcion, contra la forma que el codigo vivo lee hoy (extraer_forma del arbiter): 8 coinciden exactas (EXCEPTION-UPSERT, CAPABILITY-REWIRE, CRITERIA-INSERT, TASK-UPSERT con 8 exitos, TASK-LINK-CORRECT, STORE-RECORD-UPSERT, STORE-INSERT, STORE-AMEND) y quedan absorbidas tal cual; 2 registradas son mas estrictas que la sobre-aproximacion del extractor y eso es correcto (CAPABILITY-ELEMENTS-REF exige id que el codigo siempre lee por subscrito; STORE-WRITER-DECLARE exige store_id/writer que son su contrato) y tambien se absorben sin cambios. Las 2 restantes estan mal registradas: sus shapes exigen los campos de la variante base (criteria / description+level+name) que ninguna unidad --suffix trae jamas ? el uso real de CRITERIA-INSERT-SUFFIX es {code, suffix} y el de PROCESS-INSERT-SUFFIX es {id, suffix} (opcionales parent_id/rol): se corrigen por pattern_upsert a su shape real en este slice, con la misma plantilla y ref_decision. Verificado en copia: tras el alta corregida, PATTERN sigue VERDE (las unidades suffix historicas conforman con la forma corregida).

## ADR-HQ-PATRONES-JEV — Patrones visibles en Auditoria y configuracion JEV visible/accionable en Harness (sin secretos)

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** Dos huecos de visibilidad cerrados con el mismo principio (lo que se afirma se ve, con artefacto): (1) Patrones: las formas F16 se vigilaban en cada validate pero no tenian elemento propio en pantalla; el catalogo ahora publica la metrica Patrones con el conteo de formas del vault (30), estado derivado del artefacto validate vigente (rojo solo si PATTERN rojea) y el sha real de TGD_Pattern_Vault.json. (2) Configuracion JEV en la vista Harness: seccion Modelo de decision que muestra lo gobernado (proveedor/modelo/endpoint/configurado desde /api/status, sin secretos) y permite preparar el cambio con selectores de variable de entorno (solo el NOMBRE, jamas el valor), proveedor y modelo (seleccion o texto libre, con sugerencias de los registros reales), guardando una PROPUESTA con sha en el outbox ? aplicar sigue exigiendo meta_set por la puerta (#2166). Verificado: node --check en ambos archivos, metrica Patrones por importacion directa del catalogo (30 formas, green, sha del vault) y la UI sirviendo el harness nuevo desde disco; el catalogo en vivo se actualiza al reiniciar el gateway (declarado en la tarea).

## ADR-HQ-PATRONES-TABLA — Tabla completa de patrones absorbidos por categoria en el Registro (BD + vault)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El Registro mostraba como 'patrones para analizar' los ultimos 12 de system_patterns (LIMIT 12 en /api/patterns), sin estado ni universo: los patrones ya absorbidos seguian pareciendo pendientes y el censo mentia (12/8/1 salian de la ventana, no de la tabla; propuestas reales 572). Este slice publica el universo completo: la ruta devuelve los 92 patrones activos agrupados en la vista por categoria (GOBERNANZA y el resto de dominio/seguridad/resiliencia) con tipo, estado, disparador, confianza, exitos y usos reales (system_pattern_usage), censo por COUNT y un resumen del vault de diseno (30) como tabla separada. Seleccionar un patron activo solo crea una propuesta de analisis: nada se aplica sin la puerta, como siempre.

## ADR-HQ-PERFIL-AGNOSTICO — Checks de perfil: AGENTS-NUCLEO/HIJO-VERIFIED se adaptan al hijo agnóstico

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Dos checks del motor vivo asumen la forma de taller y nacen rojos en todo hijo agnóstico (medido en instalación fresca 61/72): AGENTS-NUCLEO exige AGENTS.md anclado, pero el hijo V8 usa MANUAL_AGENTE.md normativo por diseño; HIJO-VERIFIED exige el paquete evolutivo anidado hijo/TGD_Core_Evolution, pero el hijo agnóstico ES el proyecto (su raíz es el paquete). Criterio hexagonal: son checks del adaptador de perfil taller, no del core. AGENTS-NUCLEO declara NO_APLICA solo con SEMILLA_ORIGEN_SHA256 en meta + MANUAL_AGENTE.md presente (el detalle lo nombra, nunca verde silencioso); HIJO-VERIFIED verifica la estructura real de la raíz del hijo (01_Motor_SSoT, 02_Base_Datos, README_MICROTEST.md) en vez del paquete anidado. En el taller ambos checks siguen su ruta completa sin cambio de exigencia (sandbox en copia: 2/2 VERDE en taller y 2/2 en hijo agnóstico). Excepción de techo declarada para tgd_checks_v2.py (60000 B en LIMITES_POR_ARCHIVO, mismo changeset): medía 57213/57344 B y el bloque de perfil no cabe en el techo vigente.

## ADR-HQ-PERFIL-DOMINIO — Perfil agnóstico: A01/A03/CAP-01/CAP-05 NO_APLICA declarado (opt-in por meta)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Los cuatro checks de dominio del taller (A01 quién testea al tester, A03 SLA/fallback, CAP-01 biyección contra el mapa C1 hardcodeado del taller, CAP-05 techo/ventana de capacidades) nacen rojos en todo hijo agnóstico: su dominio no se siembra (sin plantillas, diseño hexagonal: son checks del adaptador de perfil taller). Ahora, solo con SEMILLA_ORIGEN_SHA256 presente y sin opt-in: A01/A03 declaran NO_APLICA nombrando el binding sembrado; CAP-01 declara NO_APLICA con los faltan vs el mapa visibles; CAP-05 declara NO_APLICA sin ventana del proyecto. Con PERFIL_EXIGIR_DOMINIO=1 (meta que el hijo fija por su puerta cuando declara su dominio) los cuatro aplican completos. En el taller (sin SEMILLA) la ruta es byte a byte la anterior: sandbox 4/4 VERDE en copia del taller y 4/4 NO_APLICA declarado en hijo agnóstico.

## ADR-HQ-PRELOAD-MENOR — OBS-2 por sets precargados + file_sha256 con caché en proceso

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Dos cortes menores de la misma familia (no releer lo mismo): OBS-2 ejecutaba una subquery UNION por token del diario de derivaciones y recontaba las conexiones con una segunda query; ahora precarga la union de nodos una vez y acumula el conteo en su primer barrido (0,09s -> 0,01s medido). Y file_sha256 cachea por (ruta, mtime_ns, tamano) en proceso — mismo patron ya aceptado en _AST_CACHE: una reescritura cambia mtime o tamano y recomputa (sandbox: contenido mutado detectado, hash correcto). Sin cambio semantico en ninguno de los dos.

## ADR-HQ-PROCESO-AGENTE — Proceso del agente obligatorio y ejecutable: checklist completa sin que el usuario tenga que pedirla

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Nuevo modulo tgd_proceso.py: una sola pasada nombra y mide TODOS los procesos del trabajo (ninguno se descarta ni se olvida): plantilla de prompt mejorado (objetivo/criterio/negativa/dependencias), plan atomico por slices, consulta de dependencias previa por archivo tocado, revision JEV (proveedor/modelo/configurado sin secretos), sandbox en copia antes de la puerta, negativas y ataques constantes (ultima bateria registrada y negativas acumuladas), suficiencia de ataques (denominador vivo de casos), revision de los propios tests y herramientas, limpieza de copias temporales que llenan el disco (inventario por edad; borrado solo con --limpiar-copias y solo >=7 dias), recordatorio de patrones segun el caso (formas del vault y drift vigilado por PATTERN), capacidades que faltan (lenguajes presentes sin extractor gobernado), deteccion de rechazos y correcciones (rechazos y abortados en BD), memoria y estrategias (handoff contra el GSH vivo), encoding del arbol, salud del dataset y herencia al molde (hashes vivo vs nucleo). Es consultiva por defecto (sale 0) y estricta con --estricto (sale 1 si algo queda PENDIENTE): la obligacion vive en la tarjeta de arranque, que ordena correrla ANTES de afirmar un cambio listo ? el mismo mecanismo sirve a un agente debil (le recuerda cada paso) y fuerza el procesamiento completo (inteligencia, memoria y parseo estrategico de la tarea) sin depender de que el usuario lo pida. Caso de bateria P42 (denominador 103->104, re-claveo de seleccion en tgd_testsel): inventario/limpieza solo-viejas y capacidad faltante tsx-react detectada en arbol fake. contract_sync raiz para derivar la arista usa del modulo nuevo a tgd_common.

## ADR-HQ-PROOF-LINK — Reparación gobernada del enlace battery_proof↔estado

**Estado:** accepted · **Fecha:** 2026-12-06 · **Dominio:** arquitectura

**Decisión.** Una spec aplicada que omitió el gsh de su battery_proof se repara con spec_proof_link, cambioset nuevo, decisión y batería; no se reescribe la historia ni se relaja ADV. La op añade gsh, changeset_id y log_sha256 a la spec persistida.

## ADR-HQ-PYCACHE-HASH — Batería: snapshot con bytecode hash-validado (PEP 552), nunca por timestamp

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El snapshot de la batería precompila el motor con pycache CHECKED_HASH (hash del fuente, PEP 552) y cada copia hereda ese __pycache__. Medido en prototipo: con pyc por timestamp, una mutación que conserva mtime y tamaño sirve código RANCIO en silencio (viejo tras mutar); con hash, la misma mutación se detecta y recompila (nuevo). Filo timestamp descartado por inseguro aunque era igual de rápido. Ahorro medido por subproceso: validate de 2 checks 2,85s -> 2,07s con hash-pyc; compileall del snapshot cuesta ~1,5s una vez por corrida. Si compilar falla, las copias recompilan al vuelo: degrada velocidad, jamás corrección. Sin cambio de amplitud.

## ADR-HQ-REGISTRO-DATASET — Registro de patrones con recomendacion y seleccion, dataset visible en Auditoria y endpoint de exportacion

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** La seccion de patrones del Registro solo mostraba conteos de etapa: sin patrones concretos, sin recomendacion (las condiciones de uso/reuso existen en el registro pero no se ofrecian) y sin seleccion. Ahora: tarjeta de patron recomendado (mayor success_count registrado, con su disparador y confianza declarados), tabla de patrones recientes con seleccion por checkbox y layout fijo que ya no solapa la columna id con el lado derecho; el boton de analisis guarda una propuesta con sha (seleccionados + los sin exito sugeridos) en el outbox, sin aplicar nada. En Auditoria nace la seccion Dataset para entrenamiento: salud por fuente medida en vivo desde el endpoint /api/dataset (que invoca al motor en solo lectura), como se conecta cada fuente para post-entrenamiento, version vigente exportada y boton de exportacion depurada que escribe una version nueva en estado/DATASET_vN con manifiesto. El endpoint de exportacion vive en el canal de escritura ya gobernado del gateway (solo a estado/, como las propuestas): ningun secreto viaja y la BD gobernada no se toca. Verificado: node --check en los cuatro archivos, exportacion de prueba con dedup (1984 unicas, 29 duplicadas fuera) y conteos de razonamiento desde la API.

## ADR-HQ-RESPIRA — El frontend respira: cache TTL de sesion, timeout por defecto y cargas sin solape

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Reportado: todo el frontend se queda esperando (Atlas en 'tardando >8s', Motor en 'consultando', Sesion en 'cargando sesion...'). Medido: /api/session cuesta ~950ms SINCRONICOS por llamada (limit 600) y lo invocan el poll de la UI cada 5s, el push SSE cada 10s y cada broadcast por actividad: bloquea el bucle del gateway en cascada y, bajo la carga de una bateria, todas las vistas esperan minutos sin timeout. Este slice respira en tres capas: collectSession cachea 2s por (scope,limit) en el gateway coalesciendo polls/push/broadcasts; api.get gana timeout por defecto de 25s (error TIMEOUT que los catch existentes ya pintan, sin tocar los POST de acciones largas); y la vista Sesion no solapa cargas y declara el fallo con reintento por pulso en vez de 'cargando' eterno.

## ADR-HQ-RESPIRA2 — El gateway respira de verdad: sesion cacheada por huella de la BD (no por reloj) y chrome honesta

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Reportado: el frontend entero se queda esperando ('leyendo el grafo... tardando >8s' en Atlas, todo en cola, 'conectando...' perpetuo en la chrome). Causa raiz medida: collectSession es sincrono y caro (~950ms con limit 600 en reposo; los demas endpoints responden en 15-70ms segun el propio registro de actividad del gateway) y lo disparan el poll de la UI cada 5s, el push SSE cada 10s, los broadcasts por actividad y cada navegacion - bajo la carga de una bateria cada calculo se estira a segundos y bloquea el bucle en cascada. El TTL de 2s de RESPIRA coalescia solo dentro de su ventana. Este slice cachea la proyeccion por HUELLA de cambio (BD+WAL size@mtime + mtime del outbox de propuestas, tope 30s para refrescar proceso): sin cambios en disco se reutiliza entre polls/pushes; si la BD cambia, la clave cambia y se recalcula al instante. Y la chrome, sin primer status todavia, declara 'sin vivo reintentando hace Xs' en vez de un 'conectando...' infinito.

## ADR-HQ-RETIRE — Retiro event-sourced de declaraciones redundantes y escritor del check de escritura

**Estado:** accepted · **Fecha:** 2026-12-06 · **Dominio:** arquitectura

**Decisión.** La entidad tgd_taller_write era redundante: el almacén ya estaba declarado por store_insert en #1988. Se retira renombrando la fila (ADR-010, sin DELETE físico) y se declara el proceso P-HQ-WRITE-CHECK como escritor primario del almacén, con aristas que cierran el grafo.

## ADR-HQ-RETIRO-CYCLE-AUDIT — Retiro de tgd_cycle_audit: huerfano real verificado por AST (0 usos vivos)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** tgd_cycle_audit.py (4296B) no tiene main, ningun importador y ninguna referencia en codigo vivo (medido por AST sobre los 96 modulos: 0 imports, 0 strings; solo lo nombran specs congeladas en la raiz del taller y documentos generados). Es peso muerto contratado: ocupa contrato, nucleo y superficie de auditoria sin consumidor. Este changeset lo retira del motor vivo y del nucleo del instalador, con contract_sync que elimina su contrato del ancla. Verificado antes en copia desechable: archivo borrado en la copia + amend + validate --solo F09,CAP-MODULES,CAP-05 VERDE (ninguna capacidad lo declara, ningun check lo necesita). Si un uso dinamico apareciera fuera del arbol auditado, el modulo queda en git y se repone con consumidor declarado.

## ADR-HQ-RUST-EXTRACTOR — Extractor Rust stdlib en canary: items/use/hash de superficie para dominios no-Python

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** Nuevo modulo tgd_rust_extract.py (stdlib puro, sin dependencias del motor): extrae items fn/struct/enum/trait/type/union/const/static/impl/macro_rules/mod con su modulo, aristas use/mod de la crate y un hash de superficie por archivo (kind:nombre@modulo) estable ante formato y comentarios, analogo al hash AST de Python. Medido antes de gobernar: crate sintetica 13/13 items y 4/4 use exactos con cargo check rc=0; archivo real itoa-1.0.19/src/lib.rs 15/15 nombres coincidentes con regex independiente; el hash no se mueve con comentarios y si al renombrar superficie. Limitaciones declaradas: macros opacos, ambas ramas cfg (sobre-aproxima, lado seguro), sin expansion de proc-macros, v1 sin hash de cuerpo. La capacidad C13 ya declaraba el hueco (0 TS/Rust; extractores en probacion): esta es la pieza de codigo que faltaba, en canary y sin activacion de ancla .rs todavia (el anclaje por perfil de dominio es el slice siguiente). Caso de bateria P39 permanente (denominador 100->101, re-claveo de la cache de seleccion en tgd_testsel conforme a la regla S3).

## ADR-HQ-RUST-TCOMMON — Extractor Rust: hash crudo por archivo via tgd_common (sin huerfanos en bases frescas)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El extractor gobernado en #2157 no importaba nada del motor (solo stdlib): en el taller no se notaba (las aristas de decision le daban grado), pero una instalacion fresca medida dio validate del hijo 71/72 con H07 ROJO (tgd_rust_extract.py sin ninguna arista: contrato sin conexiones). Correccion genuina: el extractor usa tgd_common.file_sha256 para el hash crudo por archivo .rs (archivos_sha256 en su salida, mismo util que todo el motor), lo que crea su arista usa real y lo integra al grafo en cualquier base. Verificado antes de gobernar: modulo en vivo extrae 13 items con archivos_sha256 poblados y la misma hash de superficie; instalacion fresca desde el nucleo corregido (staging REAL4) da hijo 72/72 VERDE (antes 71/72 H07). contract_sync raiz para derivar la arista nueva.

## ADR-HQ-RUTAS-GUARDIA — Rutas files/write|delete: guardia 405 deliberada documentada (el retiro quedo refutado por medicion)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La auditoria D3 marco /api/files/write, /api/files/delete, /api/files/uploads y /api/activity como rutas sin consumidor en la UI. Medido en el Ciclo 5: uploads lo usa el intake y activity el cliente api (falsos positivos de la busqueda literal); write/delete YA responden 405 EXPLORADOR_READONLY por diseno — son la pared declarada del explorador read-only, y el tool de negativas tools/upload_negative.mjs aserta exactamente ese contrato (status 405 + codigo). Retirarlas no endureceria nada: cambiaria un rechazo explicito con codigo por un 404 ambiguo y romperia la prueba negativa. La hipotesis de retiro queda REFUTADA con evidencia; este slice documenta la guardia en el propio server.mjs (comentario junto a la ruta) y deja el inventario de rutas clasificado en esta decision: write/delete = guardia 405 intencional, uploads/activity con consumidor real.

## ADR-HQ-SALUD-PUERTA-ABORT — Salud-puerta F5: el abort del amend nace atribuido, corte en este changeset

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La ruta de abort de tgd_amend insertaba el changeset abortado SIN la columna agente_id, aunque la ruta de commit si la escribe desde TGD_AGENTE_ID (linea 567): por eso los aborts #2184 y #2191 quedaron con agente NULL pese a que el tooling de gobierno fija el entorno (govern_slice.run). El INSERT de abort ahora espeja exactamente la expresion del commit (columna condicional por PRAGMA + env o cadena vacia), con lo que aplicado y abortado comparten la misma fuente de identidad. Corte declarado: desde este changeset, todo abort nuevo nace atribuido; lo historico no se rellena (seria fabricar atribucion) y la salud lo sigue reportando (agente_id_vacio y ultimos100 en resumen()). Caso P45 nuevo (106->107, re-claveo F5 en tgd_testsel): en la copia, una spec que pasa preflight y aborta por DECISION_INMUTABLE persiste su fila abortada con el agente exacto del entorno fijado para el subproceso (agente-p45@test). Prototipo previo identico en snapshot: fila #2193 de la copia abortada con el agente correcto.

## ADR-HQ-SESION-FLUJO — Sesion/Flujo accionable: detalle al clic, colores por etapa, totales reales y JEV visible

**Estado:** accepted · **Fecha:** 2026-12-11 · **Dominio:** arquitectura

**Decisión.** La vista de Sesion se vuelve accionable en vez de observadora: (1) el conteo principal de cada etapa paso de estar saturado por la carga visible (600) a los totales historicos de la BD (2168 changesets, 334 rechazos, 506 decisiones, 2507 hallazgos, 2720 sesiones, 154 propuestas — medidos por importacion directa del gateway); (2) cada etapa lleva su color en nivel 1 y en el mapa nivel 2, con subdivisiones visibles (abortados, rojos, avisos) calculadas de los eventos cargados y declaradas como tal; las flechas van del color de su etapa destino y las vivas se animan (con guarda prefers-reduced-motion); el mapa ya no solapa las capas al crecer (alto dinamico); (3) clic en un evento abre el detalle completo (cuando, etapa/rol, gravedad, artefacto y sha, fuente, leyes citadas con enlace al Atlas); (4) decisiones/rechazos enlazan a su procedencia y al nodo citado, con el historial declarado; (5) el panel de mando lleva subtitulos por bloque y el kanban muestra conteos por columna con vacios explicados (sin propuestas ni aplicadas es el estado real, no un hueco); (6) Metricas declara la fuente y el detalle de cada numero (13/13 con fuente tras este cambio) y la configuracion JEV se ve como linea propia, nunca como badge tenue. Las etapas siguen siendo 7: lo que cambia es que cada una se lee con su color, su actor y su movimiento.

## ADR-HQ-SOLAPE-REAL — Solape real declaracion-contra-declaracion (el proxy por nodo raro se retira por decision del Propietario)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El benchmark proxy de solape (etiqueta 'comparten nodo raro <=5%', prevalencia 0.4 medida) no tenia dependencia ni uso en ninguna decision posterior: era una metrica en busca de pregunta. Decision del Propietario: sacarlo. Lo sustituye benchmark_solape_real sobre las declaraciones de ocupacion persistidas en las specs (campo ocupacion de changeset_spec): pares consecutivos declarados, etiqueta duro por la regla F6 del preflight (interseccion con lane o actor distinto), baselines siempre-disjunto y regla ingenua de interseccion. Medido en vivo: 29 declaraciones, un solo par (actor,lane) ? prevalencia 0 declarada como dato honesto, no como fallo: sin variedad de actores no hay benchmark que valga, y la variedad no se fabrica (el tooling ya acepta lane por slice para que nazca de trabajo real futuro). Caso P55 (116->117): con 4 declaraciones plantadas en la copia (2 actores x 2 lanes) el benchmark detecta el duro entre carriles y discrimina el par mismo-lane donde la regla ingenua falla. P47 actualizado a los campos reales.

## ADR-HQ-SPEC-HQ-ARB-CACHE — Cache de modulos en el arbitro de patrones

**Estado:** accepted · **Fecha:** 2026-12-09 · **Dominio:** arquitectura

**Decisión.** extraer_forma y modulo_de_op reutilizan texto/arbol cacheados por (ruta, mtime_ns, tamano) en vez de re-leer y re-parsear los 6 modulos por operacion. Formas identicas a la baseline (18 nombres, 0,61 -> 0,20 s en frio); los arboles son de solo lectura durante la extraccion.

## ADR-HQ-SUPERSEDE-REPAIR — SUPERSEDE-MISSING con runner (check 73) y las 4 inconsistencias reales reparadas

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El criterio SUPERSEDE_MISSING (advertencia) no tenia runner: el mapa C4 lo clasifico sin emisor y al construirle su check el veredicto fue inmediato ? 4 decisiones aceptadas declaran superseder a otra que sigue accepted sin replaced_by (ADR-043 sobre PDR-041, ADR-058 sobre ADR-023, ADR-HSM-ENTORNO-UMBRAL-1261 sobre ADR-022, ADR-SUPERSEDE-TECHO-155 sobre ADR-TECHO-TRAZ-147). Este slice gobierna las dos piezas: (1) el runner check_supersede_consistente en tgd_capability_check (registro bidireccional supersedes<->replaced_by, check 73 del gate), ejercitado por P56 (la inconsistencia plantada hace ROJO y el espejo la baja); (2) la reparacion de los 4 pares por la via de retiro que la propia op de decisiones ya gobernaba (mismo contenido intacto, estado superseded, replaced_by=la sustituta accepted que ya declaraba el supersede). Sin reescribir texto de ninguna decision: solo se completa el ciclo de vida que quedo a medias. Con esto el conjunto advertencia sin runner queda vacio (P54 actualizado a registro dinamico de checks). Techo de tgd_battery_f11d declarado en 86000B/44 exports en este slice (84378B/43 medidos con P54-P56). Las tres filas pre-firma (firmantes NULL) se retiran firmadas por los autores de la sustituta: la op excluye proponente/evaluador de la comparacion de contenido solo cuando la fila original carece de ambos (la guarda de sustituta aceptada no cambia).

## ADR-HQ-TARJETA-HONESTA — Tarjeta AGENTS honesta: sin numeros rancios en el bloque derivado

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** La plantilla del bloque derivado afirmaba que el check 54 examina 66 de ~601 archivos (ventana superada en #2269: universo completo 157 examinados, .py por AST y .js/.mjs textual) y que el endpoint JEV no existia (gobernado por ssot_meta desde #2166, verificado en vivo). La tarjeta se presentaba como VISTA y mentia en prosa. Este slice retira los numeros de la plantilla (la ventana la declara la salida del check54) y actualiza lo no-existente a lo medido; la tarjeta viva se regenera en el cierre con la firma C2, nunca a mano.

## ADR-HQ-TECHOS-JUSTIFICADOS — Techos justificados sin partir: telemetry y diagnostic con techo declarado y porqu? medido

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Auditoria A1 medida: 8 modulos a >94% de su techo, con tgd_telemetry.py a 9 bytes del limite default (57335/57344B). Decision del Propietario en el plan adaptativo: techos justificados sin partir, en vez de descomposiciones rapidas o subidas silenciosas. Este slice declara techo explicito para los dos modulos que vivian del default (telemetry 62000, diagnostic_check 60000) con la justificacion escrita en LIMITES_POR_ARCHIVO: hubs transversales de responsabilidad unica (telemetria del gate / diagnostico de checks) cuyo corte dispersaria invariantes que hoy se leen en un solo modulo; con revision obligada si un slice los toca y supera el 98% (ahi la descomposicion se re-discute con numeros nuevos). Los techos ya declarados de battery, validate, f11d, preflight, checkpoints y checks_v2 quedan como estaban, ahora amparados por la misma regla de revision. Sin cambios de logica: solo comentarios y dos entradas de techo en el registro.

## ADR-HQ-TIMEOUT-RETRY — Timeouts con reintentar en las secciones lentas (cobertura, dataset, patrones)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Las secciones lentas (cobertura y dataset de la Vista Motor, patrones del Registro) se quedaban en ?consultando?? sin limite ni salida: si el calculo tardaba, parecian rotas. Este slice agrega timeoutMs al cliente api (AbortController y error TIMEOUT tipado, retrocompatible con las llamadas actuales), aviso honesto a los 8 s (?tardando mas de 8 s, calculo real en curso?) y, al vencer el timeout duro (60 s cobertura/patrones, 120 s dataset), mensaje con boton reintentar que recarga exactamente la misma seccion. Nada se inventa mientras tanto: sin respuesta no hay numeros.

## ADR-HQ-TOTALES-VISIBLES — Totales reales de BD visibles en Sesion y Auditoria (ventana honesta, nada borrado)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Sesion mostraba 211 eventos y Auditoria pocos incidentes sin denominador: parecia perdida de datos. Medido: la BD esta intacta (2552 changesets, 2853 hallazgos, 77458 defect_log); lo que cambio es la ventana construida por el gateway (limit 600 por defecto en la UI, paginacion de 60). Este slice hace la ventana honesta: /api/session expone totales_db por tipo contados en la BD y la vista declara visibles, ventana, construidos e historico; /api/incidents devuelve el total y el ultimo hallazgo, y Auditoria muestra reconstruibles visibles, total en BD y ultimo registrado (HQ-ADV-2552 al cierre). Si un cambio no tiene hallazgo, se ve aqui y el cotejo del proceso lo marca.

## ADR-HQ-TOUR-VISTA — El tour ya no tapa Flujo: solo arranca en Atlas y se salta al navegar fuera

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Reportado: la vista de Flujo 'no carga bien ni completo'. Diagnosticado en el navegador real: todos los componentes cargan (tira viva, bateria con su tabla, etapas con conteos, DFD y procesos; 0 errores de consola y 0 HTTP>=400), pero el tour de bienvenida -que arranca en cualquier ruta si nunca se salto- se sentaba sobre la vista en su paso 1/7 (Atlas) y cada recarga dura por cambio de codigo lo reiniciaba. Este slice lo acota sin retirarlo: el tour solo arranca si la vista inicial es Atlas, y navegar a otra vista lo salta persistiendo como su propio boton de saltar (la guia contextual por vista sigue disponible con el boton de ayuda). Ademas la lista de etapas muestra su esqueleto de carga mientras llega /api/session.

## ADR-HQ-TRAZA-GATE — Trazabilidad exigible en la pared, no dependiente del ingenio del modelo

**Estado:** accepted · **Fecha:** 2026-12-06 · **Dominio:** arquitectura

**Decisión.** La pared rechaza toda spec F22-Q sin tarea de cierre anclada al changeset que nace, y toda necesidad insertada sin entidad y sin arista de su decisión. El validador caza el sha global repetido en el historial de necesidades. Con esto, los defectos de trazabilidad dejan de depender de que el agente los recuerde.

## ADR-HQ-TREE-CACHE — Arboles AST y locales cacheados por proceso con clave de frescura

**Estado:** accepted · **Fecha:** 2026-12-09 · **Dominio:** arquitectura

**Decisión.** tgd_contract_scan guarda el arbol parseado junto al hash (misma clave ruta+mtime_ns+tamano) y expone arbol_cacheado; extraer_contrato cachea el listado de locales por directorio. check_utc_explicito usa arbol_cacheado con fallback a parseo errors=ignore si el cache falla. Medido: utc aislado 0,56 -> 0,16 s en caliente; extraer x90 similar (locales 90 listdir eran 0,058 s: ganancia pequena declarada).

## ADR-HQ-UI-ZONE — Zona horaria del navegador, fuente única de necesidades y procedencia legible

**Estado:** accepted · **Fecha:** 2026-12-06 · **Dominio:** arquitectura

**Decisión.** Las fechas se convierten a la zona detectada por el navegador (America/Caracas para este usuario) desde UTC; el tablero de necesidades usa las dos fuentes gobernadas; el timeline usa el catálogo completo de branches; una negativa no cuenta como avance; el panel de batería acepta BATERIA y BATERÍA. Todo se ancla por sha en store_records.

## ADR-HQ-VALIDATE-SOLO — validate --solo: subconjunto declarado de checks para la batería, default intacto

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** tgd_validate.py acepta --solo ID[,ID...] (o --solo=ID): corre exactamente los checks pedidos, con el mismo código y el mismo detalle por check; el denominador del veredicto es lo corrido (sin flag: 72, comportamiento histórico). Id desconocido = exit 2 explícito, sin veredicto. Medido en copia desechable (estado/PROTO_BATERIA/EQUIV_SOLO_REAL.log): detalle idéntico full-vs-solo en NEW-02, H02, NEW-01, H01, F09 y ANTI-HARDCODEO; full 20,35 s vs solo NEW-02 6,97 s y ANTI-HARDCODEO 2,66 s en la misma copia. Excepción de techo: tgd_validate.py medía 57307/57344 B — el flag no cabe en el techo vigente; se declara limite_tamano 60000 en LIMITES_POR_ARCHIVO en este mismo changeset (precedente ADR-CHECKPOINTS-BISECT). La batería adversarial consume el flag por caso en los slices siguientes; el uso humano sin flag no cambia.

## ADR-HQ-VENTANA-PREFIRMA — Ventana pre-firma declarada: excepcion formal + marca sin_firma en el dataset

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** 219 decisiones historicas carecen de proponente y evaluador (medido: eran pre-firma, anteriores a la exigencia de ADR-050; el check de integridad solo la exige post-umbral). Decision del Propietario en el plan adaptativo: ventana marcada mas marca en el dataset, sin fabricar firmas. Este slice (1) registra la excepcion formal EXC-PREFIRMA-2027-03 en exception_registry con su alcance medido, motivo, riesgo y controles, y (2) el exportador marca cada ejemplo con decisiones[] y sin_firma=true si alguna decision que su spec crea pertenece a la ventana, mas ventana_prefirma en el manifiesto (219 decisiones, 205 ejemplos marcados, medido en vivo). P43 exige que el conteo del manifiesto iguale el SQL de la copia. La historia no se reescribe: se declara y se etiqueta. Techo de tgd_battery_f11d declarado en 74000 en este slice (73641B medidos con la extension de P43).

## ADR-HQ-VIABILIDAD-2061 — Veredicto de viabilidad gobernado de las necesidades abiertas

**Estado:** accepted · **Fecha:** 2026-12-07 · **Dominio:** arquitectura

**Decisión.** Se declara viabilidad de las 6 necesidades abiertas con evidencia medida y condici?n de cierre. Ninguna se cierra por decreto: el cambio sigue exigiendo preflight?amend y la deuda Node permanece hasta contrato AST real.

## ADR-HQ-VISTA-MOTOR — Vista Motor: el motor se ve como tal (estado, cobertura, dataset y su accion, agrupados)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** El hueco D2 medido: el motor estaba activo pero invisible como identidad ? no habia vista ni accion llamada Motor en las 7 superficies, y el usuario no encontro 'la accion en modo motor' porque lo del motor vivia disperso con otros nombres (exportar en Auditoria, para-el-agente en Atlas, JEV en Harness). Este slice crea la vista Motor (08, sin renumerar las existentes ni sus atajos): estado vivo desde /api/status (GSH, changesets, JEV con fuente_llave), cobertura generada en vivo via la ruta nueva /api/cobertura (tgd_cobertura --json: vias de los modulos y checks con solo), dataset (salud, version vigente, benchmark de falsos verdes) y la accion de exportar del motor con selector de formato ? cada seccion declara sin dato cuando su API no responde, nunca inventa numeros. Verificado en sandbox: node --check en los tres archivos y ensayo del amend en copia.

## ADR-HQ-WHITELIST-FUNDACION — Whitelist anti-hardcodeo asegurada en la fundacion (el hijo nace con sus exenciones declaradas)

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** Consecuencia medida de B7 (#2269): el check_54 extendido examina el frontend tambien en un hijo fresco, pero la genesis agnostica no siembra las filas WHITELIST_* de domain_literals (el hijo nacia con 3 literales y ninguna whitelist), asi que los lanzadores declarados exentos en el taller nacian bloqueantes H9 en el hijo (genesis REAL19/REAL20 ROJO 71/72 ANTI-HARDCODEO, medido). Correccion en el camino de fundacion, no en el detector: (1) tgd_seed_data.LITERALS suma ambas filas whitelist para quien siembre desde la semilla, y (2) el amend asegura las filas en cada TX (preparar_whitelist en tgd_instrument_write, INSERT OR IGNORE con los defaults exactos de las filas gobernadas a esta fecha; si el taller las enmienda despues, el default no se toca solo: diverge y se re-discute). Verificado con genesis completa REAL21 en staging temporal: hijo fresco 72/72 VERDE. El slice de molde anterior (REAL19) queda como evidencia del fallo cazado.

## ADR-HQ-WORKERS-CORES — Batería: workers por defecto = núcleos (tope 8), explícito manda

**Estado:** accepted · **Fecha:** 2026-12-10 · **Dominio:** arquitectura

**Decisión.** tgd_package --workers y tgd_battery_parallel.pruebas_paralelas tenían default fijo 8. A/B medido en subconjunto pesado de 6 tests sobre copia (workers=8: 238s; workers=4: 225s; ambos 6/6 conformes): la diferencia está dentro de la varianza de la máquina y 4 no es peor sobre esta máquina de 4 núcleos, con menos memoria por copia en vuelo. El default pasa a min(8, os.cpu_count()) en ambos puntos; un --workers explícito siempre manda y el tope de núcleos grandes sigue en 8. Sin cambio semántico: mismas pruebas, mismos resultados.

## ADR-HSM-ENTORNO-UMBRAL-1261 — H15: clave de entorno y separación de umbrales HSM/retención

**Estado:** accepted · **Fecha:** 2026-11-29 · **Dominio:** arquitectura

**Decisión.** ENMIENDA DE CLARIDAD (supersede ADR-022, sin cambiar la decisión de inversión). (1) La clave raíz vigente se lee de la variable de entorno de la clave raíz —nombre exacto en el motivo de esta spec—, no del código ni del paquete. La frase histórica de DEUDA-H15 sobre clave simétrica embebida describe el estado anterior y no el vigente. (2) H15/H21/H23 siguen abiertos: quien controla el proceso o el equipo puede leer la clave y no hay HSM/KMS, firma asimétrica operativa ni no-repudio de operador. (3) El umbral 10^4 de ADR-022 T1 es el umbral de activación/evaluación HSM y ya fue cruzado; el umbral 10^5 de DEUDA-SIN-CUOTAS es el umbral operativo de revisión de retención/rotación. No lo reinicia, no prorroga T1 y no convierte HSM en deuda no vencida. (4) La defensa operativa sigue siendo el canal externo; la inversión HSM/KMS sigue reservada al Propietario.

**Nota de enmienda.** Corrige dos notas rancias sin editar documentos: distingue la clave embebida histórica de la variable de entorno vigente y separa el trigger HSM 10^4 del umbral de retención 10^5.

## ADR-IMPACT-EVIDENCE-1731 — IMPACT-EVIDENCE en el validador

**Estado:** accepted · **Fecha:** 2026-12-01 · **Dominio:** arquitectura

**Decisión.** El check IMPACT-EVIDENCE (contexto, impacto y cobertura sin gaps) se registra en tgd_validate.CHECKS. Antes vivia en tgd_instrument_check sin cablear.

## ADR-INTER-157 — ADR-INTER-157

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** capacidad→criterio 23/23 y criterio→capacidad 285/285; des-enlazar uno dispara.

## ADR-JEV-RAG-1263 — JEV V2: resumen RAG acotado al agente emisor

**Estado:** accepted · **Fecha:** 2026-11-30 · **Dominio:** arquitectura

**Decisión.** El contexto RAG de JEV V2 incluye los rechazos previos del agente y el resumen de códigos acotado a ese mismo agente. El resumen global del dataset se retira: medido, bajaba la confidence de 0.88 a 0.10 y convertía specs benignas en JEV_NO_VERIFICADO. La evidencia es PROOF_JEV_RAG_1263.log con receipt real typesafe/jev-1.14-20261014.

## ADR-LIMITES-DISENO-1806 — Limites de diseno aceptados: H20 (nucleo limpio ROJO-esperado) y H24 (denominador en nucleo recien nacido)

**Estado:** accepted · **Fecha:** 2026-12-02 · **Dominio:** arquitectura

**Decisión.** H20 y H24 no son defectos reparables: son propiedades del nucleo recien nacido. H20: los checks de datos exigen la gobernanza del proyecto (P8, D1-D9, ADR-003, clave_cache); el onboarding la crea por changesets y el ROJO se apaga. H24: NEW-06 es estructuralmente VERDE en un nucleo vacio schema >=4; con 0 usos/0 outcomes no hay denominador sustantivo, y el denominador nace con el primer changeset. Se aceptan como limites de diseno; no se cierran por decreto ni se simula un denominador. Las deudas H20/H24 se cierran citando este ADR.

## ADR-MERKLE-1214 — D5 Merkle RFC 6962

**Estado:** accepted · **Fecha:** 2026-11-27 · **Dominio:** arquitectura

**Decisión.** D5 se puebla con changespecs reales, canonizaci?n JSON restringida, ?rbol RFC 6962, pruebas de inclusi?n y ra?z anclada en el manifiesto firmado.

## ADR-MICROTEST-CTX — El micro-test declara su contexto: veredicto consciente de la línea base

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** El veredicto del micro-test (tgd_microtest_f11.py) deja de exigir VERDE 35/35 incondicional e introduce la LINEA BASE: el validador corre sobre la copia prístina del sandbox ANTES de la fundación y lo que la base satisface por sí sola define lo que se le exige al final. Contexto onboardeado (línea base VERDE completa): se exige el juez completo, VERDE 35/35 y exit 0. Contexto semilla (cero decisiones, núcleo evolutivo recién nacido) o parcial: se exige CERO REGRESIÓN de los checks de seguridad/estructura que la base satisface por sí sola; los checks de dominio (bindings de procesos, almacenes, actas, colas humanas) quedan FUERA DE ALCANCE y se declaran por su nombre en el scoreboard, con nota de que exit!=0 y verde=false provienen del contexto, no de un defecto. El scoreboard reporta contexto, decisiones de la base, línea base completa (verde y rojo) y, en semilla/parcial, checks_base_verde, checks_fin_verde, regresion y fuera_de_alcance: el resultado es honesto con lo que realmente se prueba. La interpretación del ok por contexto está documentada para el comprador en README_MICROTEST.md, que viaja en la raíz de taller, núcleo y proyectos derivados y se ancla BAJO FIRMA en el pliego del manifiesto (PLIEGO_ARCHIVOS en tgd_checks_v2.py): reescribir cómo debe leerse la prueba sin re-firmar es ROJO INSTRUCCIONES_ANCLA. El caso de prueba test_microtest_onboardeado.py (evidencia de onboarding/) demuestra en vivo que sobre el taller onboardeado el micro-test da ok:true con VERDE 35/35, contracara del ok:true de semilla con regresion vacía.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `MT-CONTEXTO-HONESTO` | todo micro-test reporta su contexto y jamás reporta ok:false por diseño de semilla: en semilla, ok certifica no-regresión de seguridad/estructura y verde:false se declara fuera de alcance; en onboardeado, ok exige VERDE 35/35 | bloqueante | microtest scoreboard (contexto, regresion, fuera_de_alcance) + README_MICROTEST.md + test_microtest_onboardeado.py |

## ADR-MURO-162 — ADR-MURO-162

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** 15 techos: 4 históricos, 6 crypto, 5 dominio/vacuidad; MURO hasta nueva evidencia.

## ADR-MURO-185 — Ratificaci?n MURO de 13 techos

**Estado:** accepted · **Fecha:** 2026-11-25 · **Dominio:** arquitectura

**Decisión.** Se ratifican como MURO los 13 techos: ANCHOR_STALE, C-MULTIMEDIA_USB-MOD-10, C-MULTIMEDIA_USB-MOD-ACT, C-MULTIMEDIA_USB-MOD-CICLO, CACHE_KEY_AMBIGUOUS, CACHE_STALE, CRIT-067-1, CRIT-068-2, ENTREGA-AUTOCERT-C5, GATE_DOUBLE_MISMATCH, NUMBERING_GAP, ROOT_MISMATCH, SIGNATURE_INVALID. Raz?n: historia irrecuperable, criptograf?a/or?culo ausente o dominio no implementado. Ventana 2026-12-31; re-verificar al vencer.

## ADR-MURO-CRYPTO-139 — ADR-MURO-CRYPTO-139

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** MURO: Ed25519/anclas/caché requieren HSM; ADR-022 no disparado; no se simula oráculo.

## ADR-N6-INVENTARIO-159 — ADR-N6-INVENTARIO-159

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** N6=0; el recurso se arma con componentes verificados, no con dominio inventado.

## ADR-N6-RECURSO-160 — ADR-N6-RECURSO-160

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** Recurso de orquestación derivado: faro, runner, gate, repositorio, capacidades y TREN.

## ADR-NECESIDAD-HANDOFF-1979 — Necesidad N-HANDOFF aceptada para la próxima sesión

**Estado:** accepted · **Fecha:** 2026-12-06 · **Dominio:** arquitectura

**Decisión.** La propuesta estado/PROPUESTAS_FRONTEND/next-session-1796516639601.json (sha256 b356d75118f0265f1029db60974113fab945480e99f71b36e09ac19b011ec9bf) selecciona la necesidad N-HANDOFF 'Estabilizador de arranque con handoff y presupuesto' con prioridad 1 para la próxima sesión. Su capacidad ya fue absorbida en #1978 como CAP:ESTABILIZADOR_ARRANQUE con contrato y negativa (ADR-HI-1). La decisión registra la necesidad en el plan/handoff de la próxima sesión; no instala ni escribe la BD desde la UI. Criterio: la alerta HANDOFF_AUSENTE/PRESUPUESTO_EXCEDIDO aparece y desaparece al corregir.

## ADR-NECESIDAD-HANDOFF-1984 — Propuesta marcada en Auditoría re-anclada para la próxima sesión

**Estado:** accepted · **Fecha:** 2026-12-06 · **Dominio:** arquitectura

**Decisión.** El usuario marcó con check la necesidad N-HANDOFF en Auditoría; la propuesta estado/PROPUESTAS_FRONTEND/next-session-1796526547000.json tiene sha256 bceb0efee6ba09f094fa38209e28bef63efd104dd641792cdf24b974a7d12c62 y reemplaza el plan antes anclado b356d751. La capacidad CAP:ESTABILIZADOR_ARRANQUE ya existe desde #1978/ADR-HI-1; esta decisión solo re-ancla el plan elegido, sin instalar ni duplicar la capacidad.

## ADR-NUMBERING-GAP-1741 — Frontera append-only de NUMBERING_GAP: 12 huecos historicos declarados y ley ejecutable

**Estado:** accepted · **Fecha:** 2026-12-02 · **Dominio:** arquitectura

**Decisión.** La ley NUMBERING_GAP se ejecuta desde la frontera del changeset #1741. El censo completo es 12 huecos historicos (29,36,40,41,54,55,62,63,83,115,119,198), retirados antes de la disciplina append-only: quedan declarados irrecuperables y no se rellenan con registros fabricados. Un hueco nuevo despues de la frontera (p. ej. 235 sin 234->236) es ROJO. La excepcion EXC-TECHO-NUMBERING_GAP-2027-03 se marca retired, no se borra.

**Nota de enmienda.** Enmienda a ADR-001/ADR-025: el criterio se acota a la frontera append-only. El censo completo es 12: la ventana anterior omitia 198.

## ADR-OBSERVACION-234 — Observación en vivo de la sesión como proyección de artefactos gobernados

**Estado:** accepted · **Fecha:** 2026-12-04 · **Dominio:** arquitectura

**Decisión.** La vista Sesión proyecta artefactos existentes (changesets, negativas, hallazgos, decisiones, propuestas y evidencia de checks) mediante /api/session y SSE; no instrumenta el harness. Se distinguen dos relojes: el reloj del agente, basado en artefactos nuevos, y el reloj del monitor, basado en peticiones del gateway; el polling del monitor no se presenta como trabajo del agente. El comparador usa hashes, operaciones y checks con la nota explicitia 'sin evidencia de archivos completos'. No se muestran tokens consumidos ni coste porque no hay fuente gobernada. Las alertas usan banner in-page y notificación opcional del navegador. El export es ZIP con manifest y sha, limite 50 MB, verificable en otra instancia. Las 6 necesidades de observacion se registran como elementos y tareas gobernadas, y su avance se muestra en un tablero con estados derivados de fuentes reales.

## ADR-P24-FIX-1636 — P24.10: STATE_OUTDATED y abort visible

**Estado:** accepted · **Fecha:** 2026-12-01 · **Dominio:** arquitectura

**Decisión.** La guardia del amend lanza STATE_OUTDATED (no ESTADO_NO_VERDE) cuando el hash no coincide; si falta expect_hash, deja que el preflight re-ejecutado lo rechace y lo registre en preflight_rejects.

## ADR-P28-FIX-1622 — P28.02: GSH real y operacion hostil

**Estado:** accepted · **Fecha:** 2026-12-01 · **Dominio:** arquitectura

**Decisión.** P28.02 ataca la operacion (superficie ejecutable), no el motivo (prosa inerte). La guardia temprana no enmascara el gate; el amend imprime el abort. Cierra el falso verde por STATE_OUTDATED.

## ADR-P31-REG-1623 — P31: copia efimera con registro y sin db-shm

**Estado:** accepted · **Fecha:** 2026-12-01 · **Dominio:** arquitectura

**Decisión.** La copia efimera de P31 incluye registro/VERIFICACIONES.jsonl para que --escanar marque el drift; excluye los archivos de la base para evitar WinError 33 en copytree.

## ADR-P5-LEGACY-1735 — Deprecacion declarada de tabla muerta y claves legacy

**Estado:** accepted · **Fecha:** 2026-12-01 · **Dominio:** arquitectura

**Decisión.** Se declaran DEPRECADAS sin borrar: capability_coverage (0 filas), SSOT_VERSION (legacy 3.0; la version real es SCHEMA_VERSION), jev_evaluations (sustituida por jev_receipts_v2) y las claves de fase/cierre historicas. El borrado no existe como op: la historia es append-only.

## ADR-PATTERN-COMPLETE-1239 — Registro PATTERN completo y veredictos individuales

**Estado:** accepted · **Fecha:** 2026-11-28 · **Dominio:** arquitectura

**Decisión.** Completa las 35 operaciones registradas con formas AST y repara el puente de bater?a para que cada veredicto individual no dependa del exit agregado. P32 mide la forma universal real y P33 admite ayuda advisory no vac?a.

## ADR-PATTERN-COVER-1413 — PATTERN: propuesta aceptada cubre faltante en la forma

**Estado:** accepted · **Fecha:** 2026-12-01 · **Dominio:** arquitectura

**Decisión.** Una op historica sin verif_paso queda cubierta si la propuesta fue aceptada y la forma canonica del patron ya exige el campo. Solo es ROJO si el faltante no esta en la forma.

## ADR-PATTERN-FORMS-1238 — Formas AST completas para todas las operaciones usadas

**Estado:** accepted · **Fecha:** 2026-11-28 · **Dominio:** arquitectura

**Decisión.** Se registran 21 tipos operation ausentes y dos variantes suffix, derivados del AST vivo. semantic_rules=[] donde no existe invariante transversal; la forma estructural sigue siendo ejecutable. El check publica examinadas/total y falla ante cualquier unidad sin forma.

## ADR-PATTERN-HASH-1237 — Re-anclar hashes de formas spec tras schema v13

**Estado:** accepted · **Fecha:** 2026-11-28 · **Dominio:** arquitectura

**Decisión.** La migraci?n v13 cambi? el módulo de la puerta y dej? obsoletos los hash_codigo de las cuatro formas spec. Se re-extraen del m?dulo vivo y se actualizan por pattern_upsert, conservando forma y reglas. Esto repara drift; no cierra las 1597 unidades sin forma.

## ADR-PATTERN-NOPROP-1579 — PATTERN: sin propuesta, faltante cubierto por la forma

**Estado:** accepted · **Fecha:** 2026-12-01 · **Dominio:** arquitectura

**Decisión.** Si no hay propuesta para el changeset y el unico faltante ya esta en la forma canonica del patron, la op historica queda cubierta. Solo es ROJO si el faltante no esta en la forma.

## ADR-PATTERN-PROP-1578 — PATTERN: propuesta aceptada por changeset

**Estado:** accepted · **Fecha:** 2026-12-01 · **Dominio:** arquitectura

**Decisión.** El check PATTERN considera cubierta una variante si existe cualquier propuesta aceptada para el changeset, aunque el resolver haya elegido otro patron de forma.

## ADR-PORTABILIDAD-1196 — Portabilidad real Windows/WSL

**Estado:** accepted · **Fecha:** 2026-11-27 · **Dominio:** arquitectura

**Decisión.** El esquema se migra a triggers RAISE literales compatibles con SQLite 3.46/3.53 y el hash AST se normaliza para Python 3.14/3.15. CRIT-068-2 compara GSH y digests derivados, no un literal de contratos.

## ADR-PREFLIGHT-R8-1615 — Preflight: R8 escanea spec completa

**Estado:** accepted · **Fecha:** 2026-12-01 · **Dominio:** arquitectura

**Decisión.** El preflight escanea la spec completa (no solo operations) para SQL hostil, alineandose con el motor hijo. Cierra PARED-SQL-PROSA.

## ADR-PREFLIGHT-R8-REVERT-1616 — Preflight: R8 restaurado a operations-only

**Estado:** accepted · **Fecha:** 2026-12-01 · **Dominio:** arquitectura

**Decisión.** El preflight escanea solo las operaciones para SQL hostil, no la prosa. La prosa puede citar SQL sin ejecutarlo (PARED-SQL-PROSA).

## ADR-RACE-FIX-1398 — Amend: GSH vivo de ssot_meta, no snapshot

**Estado:** accepted · **Fecha:** 2026-11-30 · **Dominio:** arquitectura

**Decisión.** La guardia de estado del amend coteja el GLOBAL_STATE_HASH de ssot_meta (fuente de verdad) en lugar del CHECKPOINT_VERAZ (snapshot). Esto elimina el falso ESTADO_NO_VERDE cuando el arbiter aplica un amend y el snapshot queda stale.

## ADR-REAUDITORIA-163 — ADR-REAUDITORIA-163

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** GSH_antes == GSH_despues; 0 escrituras en el árbol gobernado.

## ADR-RETIRO-F22I-F22C — ADR-RETIRO-F22I-F22C

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** Retiro de entregables F22I y F22C, sustituidos por v8. Decisión del Propietario.

## ADR-SEGMENTACION-DIARIO-1808 — Segmentacion append-only del diario y ancla externa encadenada (H16/H22/SIN-CUOTAS)

**Estado:** accepted · **Fecha:** 2026-12-02 · **Dominio:** arquitectura

**Decisión.** El diario defect_log es append-only y no se compacta ni se borra. Se segmenta por checkpoint_blocks: cada validate sella su apendice con cobertura exacta y prev_hash (H4). El head de la cadena se liga con la llave padre en mano mediante tgd_anchor.py y se publica por un canal SEPARADO del paquete: sin esa publicacion el ancla no prueba fuera del perimetro. La cuota es el tamano de segmento (revision a 10^5), no una retencion destructiva. H22 y SIN-CUOTAS se cierran con esta politica; H16 queda solo en la publicacion del ancla externa.

## ADR-SIN-DANO-161 — ADR-SIN-DANO-161

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** 62/62 ×2, 0 falsas y compuesto 0,9474 sostenido.

## ADR-SPEC-SIN-HASH-1617 — Amend: SPEC_SIN_EXPECT_HASH en guardia ssot_meta

**Estado:** accepted · **Fecha:** 2026-12-01 · **Dominio:** arquitectura

**Decisión.** La guardia ssot_meta lanza SPEC_SIN_EXPECT_HASH (no ESTADO_NO_VERDE) cuando la spec carece de expect_hash. Restaura la prueba P24.10 sin perder el race fix.

## ADR-SUPERSEDE-TECHO-155 — ADR-SUPERSEDE-TECHO-155

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** El suplemento B3 mide 13 prosas, no 12; la deuda previa queda revisada, no reescrita.

## ADR-T14-GENERICO-001 — Dominio mínimo neutro (instalación desnuda)

**Estado:** accepted · **Fecha:** 2026-12-02 · **Dominio:** arquitectura

**Decisión.** Demostración de absorción sin dominio real: 3 reglas triviales verificables por cotejo SQL directo. Cada regla declara positiva, mutación negativa y cobertura para EVAL3: el hijo nace sabiendo absorber y sabiendo fallar.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `C-GENERICO-R-MIN-01` | todo valor ≤ umbral | advertencia | SELECT COUNT(*) FROM items WHERE valor > umbral |
| `C-GENERICO-R-MIN-02` | umbral estrictamente positivo | advertencia | SELECT COUNT(*) FROM items WHERE umbral <= 0 |
| `C-GENERICO-R-MIN-03` | sin celdas vacías | advertencia | SELECT COUNT(*) FROM items WHERE item IS NULL OR valor IS NULL |

## ADR-T14-MULTIMEDIA_USB-001 — Norma rectora del sistema de Multimedia USB Sede del Litoral

**Estado:** accepted · **Fecha:** 2026-11-09 · **Dominio:** arquitectura

**Decisión.** Monolito universitario que digitaliza el ciclo completo del Departamento de Multimedia: SOLICITUD → RESERVA → ENTREGA/PRESTAMO → DEVOLUCION → INCIDENCIAS/SANCIONES, con módulos MM-01..MM-10 (catálogo, reportes, configuración, producción, archivo digital, correspondencia). V1 acotada por fases F0-F3.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `C-MULTIMEDIA_USB-MOD-10` | el sistema declara EXACTAMENTE 10 módulos MM-01..MM-10 (visión global §1); ni módulos de más ni de menos [SUPERSEDED BY C-PROMO_HUB-HUB-SECC-CENSO] | bloqueante | SELECT COUNT(*) AS total FROM modulos WHERE modulo LIKE 'MM-%' HAVING COUNT(*) <> 10 |
| `C-MULTIMEDIA_USB-MOD-ACT` | todos los módulos del ciclo (MM-01..MM-10) están activos en la V1 (fases F0-F3 acotadas pero ciclo completo) [SUPERSEDED BY C-PROMO_HUB-HUB-SECC-ACTIVA] | bloqueante | SELECT modulo, estado FROM modulos WHERE estado != 'activo' |
| `C-MULTIMEDIA_USB-MOD-CICLO` | la numeración de módulos es contigua sin huecos (MM-01..MM-10, numeración monotónica) [SUPERSEDED BY C-PROMO_HUB-HUB-SECCION-CONTIGUA] | advertencia | SELECT modulo FROM modulos WHERE modulo LIKE 'MM-%' AND CAST(substr(modulo,4,2) AS INTEGER) NOT BETWEEN 1 AND 10 |

## ADR-T14-PROMO_HUB-001 — PROMO-HUB · hub promocional con 18+, media con consentimiento y comentarios moderados

**Estado:** accepted · **Fecha:** 2026-12-03 · **Dominio:** arquitectura

**Decisión.** Absorcion del dominio PROMO-HUB: 18+ gate, secciones contiguas, enlaces TikTok/Instagram separados y enlaces adulto fuera de la vista publica, media con titularidad/consentimiento/alt/licencia, comentarios moderados, rendimiento LCP/INP/CLS y sustitucion de media por el admin. Las imagenes reales las sustituye la administradora con consentimiento; el fixture es de dominio.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `C-PROMO_HUB-HUB-18` | el sitio exige mayoria de edad para el contenido adulto | advertencia | SELECT COUNT(*) FROM sitio WHERE mayor_edad <> 1 |
| `C-PROMO_HUB-HUB-ADMIN-EDAD` | todo admin tiene edad confirmada | advertencia | SELECT COUNT(*) FROM perfiles WHERE rol='admin' AND edad_confirmada<>1 |
| `C-PROMO_HUB-HUB-ADULTO-PUBLICO` | ningun enlace adulto aparece en la vista publica/compartible | advertencia | SELECT COUNT(*) FROM enlaces WHERE adulto = 1 AND publico = 1 |
| `C-PROMO_HUB-HUB-ANCLA-EXT` | el ancla externa esta publicada, verificada y con sha256 | bloqueante | SELECT COUNT(*) FROM entregas WHERE ancla_verificada<>1 OR release_publicado<>1 OR length(ancla_sha256)<>64 |
| `C-PROMO_HUB-HUB-CLS` | CLS <= 0.1 | advertencia | SELECT COUNT(*) FROM metricas WHERE cls > 0.1 |
| `C-PROMO_HUB-HUB-COMENTARIO-MODERADOR` | ningun comentario aprobado queda sin moderador | advertencia | SELECT COUNT(*) FROM comentarios WHERE estado='aprobado' AND (moderador IS NULL OR trim(moderador)='') |
| `C-PROMO_HUB-HUB-COMENTARIO-SECCION` | no hay comentarios en secciones no publicadas | advertencia | SELECT COUNT(*) FROM comentarios c JOIN secciones s ON s.id=c.seccion_id WHERE s.publicada<>1 |
| `C-PROMO_HUB-HUB-COMENTARIO-TEXTO` | todo comentario tiene texto | advertencia | SELECT COUNT(*) FROM comentarios WHERE trim(texto)='' |
| `C-PROMO_HUB-HUB-EFECTO-FALLBACK` | todo efecto activo declara fallback | advertencia | SELECT COUNT(*) FROM efectos WHERE activo=1 AND trim(fallback)='' |
| `C-PROMO_HUB-HUB-ENLACE-HTTPS` | todo enlace externo usa https | advertencia | SELECT COUNT(*) FROM enlaces WHERE https <> 1 |
| `C-PROMO_HUB-HUB-ENLACE-SIN-TOKEN` | ningun enlace lleva token/credencial en la URL | advertencia | SELECT COUNT(*) FROM enlaces WHERE lower(url) LIKE '%token=%' OR lower(url) LIKE '%access_token%' |
| `C-PROMO_HUB-HUB-INP` | INP <= 200 ms | advertencia | SELECT COUNT(*) FROM metricas WHERE inp > 200 |
| `C-PROMO_HUB-HUB-INSTA-SEP` | los enlaces de Instagram viven en su seccion Instagram | advertencia | SELECT COUNT(*) FROM enlaces e JOIN secciones s ON s.id=e.seccion_id WHERE e.plataforma='instagram' AND s.tipo<>'instagram' |
| `C-PROMO_HUB-HUB-LCP` | LCP <= 2.5 s | advertencia | SELECT COUNT(*) FROM metricas WHERE lcp > 2.5 |
| `C-PROMO_HUB-HUB-MEDIA-ALT` | toda media publicada tiene texto alternativo | advertencia | SELECT COUNT(*) FROM media WHERE publicada=1 AND trim(alt)='' |
| `C-PROMO_HUB-HUB-MEDIA-CONSENTIMIENTO` | toda media publicada tiene consentimiento | advertencia | SELECT COUNT(*) FROM media WHERE publicada=1 AND consentimiento<>1 |
| `C-PROMO_HUB-HUB-MEDIA-LICENCIA` | toda media publicada declara licencia | advertencia | SELECT COUNT(*) FROM media WHERE publicada=1 AND trim(licencia)='' |
| `C-PROMO_HUB-HUB-MEDIA-TITULARIDAD` | toda media publicada declara titularidad | advertencia | SELECT COUNT(*) FROM media WHERE publicada=1 AND titularidad<>1 |
| `C-PROMO_HUB-HUB-PRIVACIDAD` | el sitio declara politica de privacidad y de cookies | advertencia | SELECT COUNT(*) FROM sitio WHERE trim(politica_privacidad)='' OR trim(politica_cookies)='' |
| `C-PROMO_HUB-HUB-RECIBO-EXT` | el recibo externo declara asset_id, digest sha256 y fecha | bloqueante | SELECT COUNT(*) FROM entregas WHERE recibo_asset_id IS NULL OR length(recibo_digest)<>64 OR recibo_creado_en='' |
| `C-PROMO_HUB-HUB-SECC-ACTIVA` | todas las secciones declaradas estan publicadas/activas | bloqueante | SELECT COUNT(*) FROM secciones WHERE publicada<>1 |
| `C-PROMO_HUB-HUB-SECC-CENSO` | el hub declara exactamente 5 secciones publicadas (censo de la V1, sin fantasmas) | bloqueante | SELECT COUNT(*) FROM secciones WHERE publicada=1 AND (SELECT COUNT(*) FROM secciones WHERE publicada=1) <> 5 |
| `C-PROMO_HUB-HUB-SECCION-CONTIGUA` | el orden de las secciones publicadas es contiguo 1..N | advertencia | SELECT COUNT(*) FROM secciones WHERE publicada=1 AND (orden < 1 OR orden > (SELECT COUNT(*) FROM secciones WHERE publicada=1)) |
| `C-PROMO_HUB-HUB-SECCION-ORDEN` | no hay dos secciones publicadas con el mismo orden | advertencia | SELECT COUNT(*) FROM (SELECT orden FROM secciones WHERE publicada=1 GROUP BY orden HAVING COUNT(*) > 1) |
| `C-PROMO_HUB-HUB-SECCION-TITULO` | toda seccion publicada tiene titulo y orden positivo | advertencia | SELECT COUNT(*) FROM secciones WHERE publicada=1 AND (trim(titulo)='' OR orden<=0) |
| `C-PROMO_HUB-HUB-SECCION-VACIA` | toda seccion publicada tiene al menos un enlace o una media | advertencia | SELECT COUNT(*) FROM secciones s WHERE s.publicada=1 AND NOT EXISTS (SELECT 1 FROM enlaces e WHERE e.seccion_id=s.id) AND NOT EXISTS (SELECT 1 FROM media m WHERE m.seccion_id=s.id) |
| `C-PROMO_HUB-HUB-SUSTITUCION` | toda sustitucion de media tiene admin, consentimiento y media existente | advertencia | SELECT COUNT(*) FROM sustituciones s WHERE s.admin_id IS NULL OR s.consentimiento<>1 OR NOT EXISTS (SELECT 1 FROM media m WHERE m.id=s.media_id) |
| `C-PROMO_HUB-HUB-TIKTOK-SEP` | los enlaces de TikTok viven en su seccion TikTok | advertencia | SELECT COUNT(*) FROM enlaces e JOIN secciones s ON s.id=e.seccion_id WHERE e.plataforma='tiktok' AND s.tipo<>'tiktok' |

## ADR-TECHO-DOMINIO-136 — ADR-TECHO-DOMINIO-136

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** Dominio multimedia sin tablas; 0 archivos en rango 48-53 KB; edición de motor solo con enmienda.

## ADR-TECHO-SSOT-1730 — Techo de enmienda leido del SSoT

**Estado:** accepted · **Fecha:** 2026-12-01 · **Dominio:** arquitectura

**Decisión.** tgd_contract_scan lee TECHO_AMEND de ssot_meta para el limite de el amend; el literal de LIMITES_POR_ARCHIVO queda como fallback. Elimina la duplicacion de la constante.

## ADR-TREN-CIERRE-164 — ADR-TREN-CIERRE-164

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** 11/11 ciclos consumidos; continuidad persistida en artefacto.

## ADR-V82-CONTEXT-1243 — H10 contextual y H8 con default seguro

**Estado:** accepted · **Fecha:** 2026-11-28 · **Dominio:** arquitectura

**Decisión.** H10 s?lo marca valores de dominio en contexto ejecutable; claves de binding, ADR/PDR, semilla, remediaciones, pruebas, diccionarios y mensajes no son hardcoding. H8 acepta un default seguro previo a la rama de plataforma y exige else cuando no existe. La negativa de un valor real sigue en rojo.

## ADR-V82-H8-SAFE-1245 — H8 analiza variables usadas despu?s de la rama

**Estado:** accepted · **Fecha:** 2026-11-29 · **Dominio:** arquitectura

**Decisión.** Una rama de plataforma sin else es segura si toda variable que usa despu?s tiene default previo; variables locales de la rama no obligan else.

## ADR-VALIDATE-JSON-1736 — Validate con salida JSON

**Estado:** accepted · **Fecha:** 2026-12-01 · **Dominio:** arquitectura

**Decisión.** tgd_validate acepta --json y emite un objeto con veredicto, n_conformes, n_total, rojos, gsh y toctou. El faro lo consume con --sin-diario y ya no queda VALIDATE_NO_VERDE por falta de formato.

## ADR-VERIF-PASO-1412 — Arbitro: verif_paso derivado del registro

**Estado:** accepted · **Fecha:** 2026-11-30 · **Dominio:** arquitectura

**Decisión.** El arbitro anade verif_paso a sus specs leyendo el siguiente paso del registro append-only; el patron 449 lo exige y sin el la op diverge.

## JUEZ-C06-C08-137 — JUEZ-C06-C08-137

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** Veredicto del Propietario: C06 y C08 funcional VERDE con 7/7 y 28/28 criterios.

## JUEZ-C23-001 — Veredicto del Propietario: C23 funcional VERDE

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** El Propietario emite VERDE para C23 con la evidencia 7/7 criterios EJECUTADO + C23-FUNC benigno/8 hostiles y el proof PROOF_C23_FUNC_121.log. Autor y juez son identidades distintas: proponente agente@f22qv16-121, evaluador Propietario. No se simula al juez; la decisión es humana y verificable.

## N6-DISENO-138 — N6-DISENO-138

**Estado:** accepted · **Fecha:** 2026-11-24 · **Dominio:** arquitectura

**Decisión.** N6: dominio nuevo con 6 prerrequisitos; diseño aceptado, ejecución diferida.

