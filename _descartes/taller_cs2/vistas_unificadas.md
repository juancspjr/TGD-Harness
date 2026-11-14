# Archivo: 03_Documentacion_Vistas/README.md

# TGD — Taller de Arquitectura Gobernada por Documentos (3.0)

> README dinámico: lo regenera P9 (Generador de README) desde el SSoT tras cada cambio estructural (PDR-005). No se escribe a mano ni envejece.
>
> GLOBAL_STATE_HASH: `c5e8ed8dfe1b3f5328cc1af6e8e6e40c5d477a2e8f53b811267e462d7789d112`

El taller se gobierna por una fuente única de verdad relacional (`tgd_core.db`, ADR-010). La tríada documental, el README y los diagramas son vistas regeneradas por script; la coherencia no se declara, se calcula.

## Estado del sistema

- Decisiones Nivel 1: **82** (52 ADRs · 30 PDRs)
- Criterios verificables con código estable: **207**
- Procesos en el DFD: **22** · Almacenes D1–D9: **16**
- Flujos activos (rutas): **81** · Átomos del diccionario: **46**
- Contratos de código vigentes: **44** (generados por AST)

## El motor (scripts con contrato, F09)

| Script | Símbolos | Conexiones | Autoriza (Nivel 1) |
|---|---|---|---|
| `tgd_amend.py` | 31 | 6 | ADR-010 ADR-012 ADR-015 PDR-011 |
| `tgd_apply_change.py` | 25 | 2 | ADR-001 ADR-006 ADR-010 |
| `tgd_audit.py` | 10 | 2 | ADR-014 ADR-021 ADR-024 |
| `tgd_battery.py` | 30 | 8 | — |
| `tgd_battery_f10.py` | 9 | 3 | ADR-010 |
| `tgd_battery_f11.py` | 24 | 2 | — |
| `tgd_battery_f11b.py` | 15 | 2 | ADR-010 ADR-012 |
| `tgd_battery_f11c.py` | 23 | 5 | ADR-010 ADR-011 ADR-012 PDR-009 |
| `tgd_battery_f11d.py` | 19 | 2 | — |
| `tgd_battery_f15.py` | 7 | 2 | ADR-026 |
| `tgd_battery_f16.py` | 13 | 0 | ADR-027 |
| `tgd_battery_f8.py` | 17 | 2 | ADR-012 ADR-019 PDR-009 |
| `tgd_battery_f9.py` | 5 | 2 | ADR-010 ADR-020 |
| `tgd_broker.py` | 19 | 1 | ADR-010 ADR-011 ADR-012 ADR-015 |
| `tgd_check_54.py` | 7 | 1 | ADR-027 ADR-042 ADR-053 ADR-068 ADR-069 |
| `tgd_checks_v2.py` | 22 | 4 | ADR-004 ADR-010 ADR-012 ADR-013 ADR-015 |
| `tgd_common.py` | 33 | 0 | ADR-001 ADR-003 ADR-010 ADR-012 ADR-015 |
| `tgd_connections_check.py` | 2 | 1 | ADR-010 ADR-015 ADR-039 |
| `tgd_connections_index.py` | 4 | 1 | ADR-010 ADR-015 ADR-039 |
| `tgd_contract_scan.py` | 7 | 2 | ADR-003 ADR-010 |
| `tgd_diagnostic_check.py` | 16 | 4 | ADR-018 ADR-026 ADR-039 ADR-043 ADR-046 ADR-047 |
| `tgd_dict_check.py` | 3 | 1 | ADR-010 ADR-012 |
| `tgd_evolve.py` | 5 | 1 | ADR-016 ADR-017 ADR-018 |
| `tgd_generate_estado.py` | 12 | 1 | ADR-028 |
| `tgd_generate_project_docs.py` | 14 | 1 | ADR-002 ADR-003 ADR-010 |
| `tgd_generate_views.py` | 18 | 1 | ADR-001 ADR-010 ADR-012 ADR-014 ADR-015 PDR-005 |
| `tgd_graph.py` | 9 | 1 | ADR-033 ADR-037 |
| `tgd_init.py` | 1 | 2 | ADR-001 ADR-009 ADR-010 |
| `tgd_jev_api.py` | 12 | 1 | ADR-010 ADR-012 ADR-021 |
| `tgd_manifest.py` | 3 | 4 | ADR-002 ADR-010 ADR-015 |
| `tgd_memory.py` | 11 | 2 | ADR-017 ADR-018 |
| `tgd_memory_compiler.py` | 5 | 2 | ADR-017 ADR-018 |
| `tgd_microtest_f11.py` | 5 | 0 | — |
| `tgd_obs.py` | 3 | 2 | ADR-010 ADR-015 ADR-033 ADR-037 ADR-038 |
| `tgd_orchestrator.py` | 9 | 0 | ADR-015 ADR-046 ADR-048 ADR-051 |
| `tgd_package.py` | 4 | 2 | — |
| `tgd_pattern_arbiter.py` | 24 | 4 | ADR-027 |
| `tgd_preflight.py` | 23 | 4 | ADR-010 |
| `tgd_restore.py` | 5 | 1 | ADR-010 ADR-015 ADR-038 |
| `tgd_sanitize.py` | 4 | 1 | ADR-010 ADR-012 ADR-013 ADR-015 ADR-016 |
| `tgd_seed_data.py` | 0 | 0 | ADR-000 ADR-001 ADR-010 |
| `tgd_tasks_check.py` | 1 | 1 | ADR-010 ADR-015 ADR-039 |
| `tgd_telemetry.py` | 22 | 3 | ADR-015 ADR-018 ADR-019 ADR-027 |
| `tgd_validate.py` | 32 | 8 | ADR-010 ADR-015 ADR-017 ADR-018 |

## Cómo se opera

```bash
python3 tgd_init.py            # (una sola vez) siembra el estado original
python3 tgd_validate.py        # auditoría: 18 hallazgos + 5 filtros DFD + H01-H08 + NEW-01/NEW-02
python3 tgd_dict_check.py      # diccionario contra figuras y átomos
python3 tgd_apply_change.py --demo-rollback   # prueba adversarial de atomicidad
python3 tgd_amend.py <spec.json>              # enmienda tipada: LA puerta de cambio
python3 tgd_contract_scan.py --verificar      # contract-first: caza CONTRACT_DRIFT
python3 tgd_generate_views.py  # regenera la tríada, mermaid, doc de la DB y este README
python3 tgd_generate_project_docs.py --decision <ID> \
                                    [--slug SLUG] [--specs DIR] [--evidencia DIR]  # expediente de proyecto desde el SSoT
python3 tgd_manifest.py        # publica y FIRMA STATE_MANIFEST.json (HMAC, ADR-015)
python3 tgd_package.py         # pruebas activas + manifiesto del paquete + zip de auditoría
```

## Límites y alcance (ADR-014)

El taller es una base de gobierno documental — SSoT, validación determinista y evidencia verificable, reutilizable para cualquier proyecto de software — y su alcance termina ahí. Lo que NO es (criptografía real con gestión de claves, runtime vivo de tests, gestor de infraestructura, árbitro de semántica, fortaleza frente al dueño del sistema de archivos) está declarado en el propio SSoT:

Este taller es una base de gobierno documental: fuente única de verdad relacional (SSoT), motor de validación determinista y evidencia verificable, reutilizable para cualquier proyecto de software. Su alcance termina ahí, y estos límites se declaran para que ningún lector confunda declaración con capacidad (SCOPE_LIMITS_DECLARED). (1) No implementa criptografía real: la firma del manifiesto y el token de sesión usan HMAC-SHA256 con una clave simétrica embebida en el código del motor (ADR-015); no hay gestión de claves, rotación ni firmas asimétricas operativas — Merkle, Ed25519 y el anclaje RFC 3161 siguen siendo prosa declarada (DEUDA-H15). La firma ancla el paquete entregado entre publicación y auditoría; no autentica identidades. (2) No ejecuta tests en un runtime vivo: los cotejos son estructurales y deterministas sobre el SSoT (esquema, grafo, diccionario, hashes, cadenas de transacciones); no corre código de producto, no orquesta agentes reales, y el doble de referencia del gate (PDR-009) es diseño, no implementación. (3) No es un gestor de infraestructura: no despliega, no gestiona entornos N0–N3, secretos, red ni integración continua; el mapa de despliegue es documento, no ejecutor. (4) No arbitra semántica: valida forma, matemática y trazas; no juzga si una decisión es buena ni si un contenido dice la verdad sobre el mundo. (5) No resiste al dueño del sistema de archivos: quien controla el entorno completo puede reescribir el motor y re-firmar; el sistema garantiza que todo cambio deja rastro verificable, no que ningún cambio sea posible (la frontera exacta está en ADR-015). Toda capacidad fuera de este alcance entra por enmienda que lo amplíe de forma explícita (SCOPE_CREEP). (5b) SIN-IDENTIDAD-DE-OPERADOR (nombrado en fase 5, ataque A7 del Auditor 5): el motor no distingue un operador legítimo de un atacante — la clave de firma viaja dentro del perímetro que defiende y las puertas legítimas (changespec + amend + views + manifest) fabrican un paquete VERDE completo con contenido arbitrario; cerrarlo exige criptografía asimétrica o gestión de claves externa al paquete, fuera del alcance stdlib del taller (DEUDA-SIN-IDENTIDAD-DE-OPERADOR, junto a DEUDA-H15). Mitigación operativa (endurecida en fase 6 tras el vector NEW-C del Auditor 6): el propietario verifica los TRES valores del canal externo — hash de estado, firma HMAC del manifiesto y sha256 del zip —; verificar SOLO el hash de estado es insuficiente: NEW-C demostró que la falsificación de documentación publicada no toca estado gobernado y deja el hash de estado idéntico byte a byte (la firma del manifiesto y el hash del zip sí detectan esa clase). (5c) DIARIO-RESIDUAL (declarado en fase 5): el ancla de prefijo del diario del juez protege las filas hasta hasta_id; las filas añadidas tras la publicación viven sin ancla hasta la próxima (DEUDA-H16). (5f) CACHES-DEL-MODELO (nombrado en fase 9, hallazgo A9-D06 del Auditor 9): las cachés C1/C2/C3 (ADR-007) son almacenes del MODELO del taller (el proceso con agentes P4.1/P4.2), no características del motor: el Buscador reprocesa la bóveda en cada consulta por diseño (determinismo y simplicidad); ninguna promesa de caché de consultas aplica al motor ejecutable. Implementar una caché C2 real con invalidación por GSH queda como posibilidad futura: es feature, no reparación. (6) Sin cuotas de diario: defect_log crece 30 filas por corrida sin compactación ni timeouts — compactar destruiría evidencia; revisar al superar ~10⁴ filas (DEUDA-SIN-CUOTAS). (7) SUPERFICIE-ANCLADA-EXTENDIDA (enmienda fase 6, cierra NEW-C y NEW-D del Auditor 6): la superficie bajo firma se extiende al registro de publicaciones (la tabla views es el diario de vistas: H01 exige la BIYECCIÓN exacta entre lo publicado, lo regenerable por el motor y los archivos en disco, de cualquier extensión — VIEW_PUBLICATION_BIJECTION) y al pliego del auditor (00_Instrucciones_Auditor/ viaja bajo el ancla de evidencia: reescribir el README_AUDITOR o el MANIFEST.json del paquete sin re-firmar es ROJO — cierra NEW-D, el paquete ya no puede reprogramar al siguiente juez). La amnistía de contadores de TGD_07 queda acotada aritméticamente (AMNISTIA_ARITMETICA): changesets y views EXACTOS entre disco y regeneración, defect_log igual al prefijo anclado — congelar contadores a valores falsos es ROJO incluso tras re-firmar por la puerta legítima, porque el manifiesto se niega a firmar vistas rancias (PROTOCOLO_PUBLICACION). Residuales que quedan abiertos CON NOMBRE: ⑤b no se reduce (una firma hand-craft con la clave extraída sigue fabricando VERDEs completos — frontera de atribución, no de integridad), ⑤c/DEUDA-H16 siguen (apéndice del diario sin ancla hasta la próxima publicación) y la evidencia viva de la fase en curso (tgd_logs_v6_fix) sigue siendo la zona de falsificación barata declarada (DEUDA-H18).

ENMIENDA DE FASE 12 (Diseñador 12, T-01, changeset #155 del plan) — tres declaraciones de límite y protocolo. (d) PROTOCOLO DE PUBLICACIÓN (enmienda al protocolo declarado por ADR-015): EVID_VIVAS excluye también por NOMBRE de archivo, además de por componente de directorio. Antes de esta enmienda, las entradas por nombre (el dataset de rechazos, el marcador del micro-test y el log del caso onboordeado) quedaban ANCLADAS contra su declaración de evidencia viva: el comprador que re-corriera el caso documentado rompía el ancla (AT-18: NEW-02 caía a 34/35). Con la enmienda, la evidencia viva lo es por directorio O por nombre. (e) ALCANCE DEL set_authorizer: el autorizador de conexiones instalado por el motor es DEFENSA EN PROFUNDIDAD de las conexiones PROPIAS del motor y NO CIERRA LA CONEXIÓN CRUDA — sigue siendo límite ⑤ de este ADR: la conexión sqlite3 cruda del atacante sigue ejecutando DDL por diseño, con detección post-hoc (validador ROJO y manifiesto que rehusa firmar). Declararlo no es rendirse: es el límite honesto del modelo N6. (f) RE-GENERACIÓN DEL NÚCLEO: correr el Vaciador Evolutivo sobre el paquete entregado regenera el núcleo anclado y rompe el ancla de evidencia hasta re-publicar — el flujo de trabajo termina SIEMPRE en publicación; quien evolucione el núcleo debe re-publicar después.

## Dónde está la verdad

- **Verdad:** `02_Base_Datos/tgd_core.db` (tablas gobernadas; ver `03_Documentacion_Vistas/TGD_07_SSoT_DB.md`).
- **Vistas:** `03_Documentacion_Vistas/` (TGD_01 ADRs, TGD_02 PDRs, TGD_03 DFDs + `mermaid/`, TGD_07 doc de la base).
- **Ancla del paquete:** `02_Base_Datos/STATE_MANIFEST.json`, firmado con HMAC-SHA256 (ADR-015).
- **Lectura de agentes:** únicamente por Truth-MCP (ADR-011).

---

# Archivo: 03_Documentacion_Vistas/TGD_01_ADRs.md

# TGD — Registros de Decisión de Arquitectura (ADRs)

> Vista generada automáticamente desde `tgd_core.db` (ADR-010: SSoT). Prohibido editar a mano: la vista se regenera.
>
> GLOBAL_STATE_HASH: `c5e8ed8dfe1b3f5328cc1af6e8e6e40c5d477a2e8f53b811267e462d7789d112` · 52 registros · 155 criterios verificables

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
| ADR-022 | Criptografía de operador diferida: HSM/KMS con triggers de activación (fase 13) | accepted | 1 |
| ADR-023 | Contrato F13 v2: techo de tamaño 52 KiB con nota, cobertura de auditoría completa e inderogable | accepted | 2 |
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
| ADR-064 | Proyección completa: 16 vistas canónicas derivadas de la BD | accepted | 2 |
| ADR-065 | Conectores JEV/broker: techo con decisión del Propietario | accepted | 1 |
| ADR-066 | Hash AST del árbitro y proof ligado al estado | accepted | 2 |
| ADR-068 | Frontera identidad/acceso: canon() POSIX para la BD, disco() nativo para el filesystem | accepted | 3 |
| ADR-069 | Check 54 · ANTI-HARDCODEO por AST: 12 clases medidas, no grep ciego (ADR-042) | accepted | 7 |
| ADR-070 | VISTA_PROGRESO: observación de progreso del taller en cada cierre (función pura de la BD) | accepted | 4 |
| ADR-MICROTEST-CTX | El micro-test declara su contexto: veredicto consciente de la línea base | accepted | 1 |
| ADR-T14-MULTIMEDIA_USB-001 | Norma rectora del sistema de Multimedia USB Sede del Litoral | accepted | 3 |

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
| `NUMBERING_GAP` | la numeración de registros no tiene huecos ni repeticiones | advertencia | enumerar el directorio y verificar la secuencia |
| `RECORD_SCHEMA_INVALID` | todo registro valida contra la plantilla canónica | bloqueante | validación de campos obligatorios y tipos al guardar |
| `STATE_UNKNOWN` | todo estado pertenece al alfabeto cerrado de cuatro valores | bloqueante | validación contra la lista de estados |
| `SUPERSEDE_MISSING` | todo registro superseded cita a su reemplazo, y viceversa | advertencia | grafo de reemplazos bidireccional completo |

## ADR-002 — Evidencia append-only: Merkle, firma Ed25519 y anclaje

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** El almacén de evidencia es append-only con árbol Merkle según RFC 6962, canonización JCS (RFC 8785), firma individual Ed25519 (RFC 8032) por entrada y raíz, y anclaje externo (RFC 3161 o etiqueta git firmada) con frescura máxima declarada. El almacén vacío jamás respalda un veredicto.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `ANCHOR_STALE` | todo ancla externo está dentro de su ventana de frescura | bloqueante | contrastar la antigüedad del ancla contra max_age |
| `BACKDATE_ATTEMPT` | ninguna entrada tiene marca de tiempo anterior a la del ancla que la cubre | bloqueante | cruzar la línea de tiempo de entradas y anclas |
| `EMPTY_STORE` | el almacén vacío nunca se reporta como estado de éxito | bloqueante | el gate rechaza veredictos sin entradas que los respalden |
| `ROOT_MISMATCH` | la raíz recalculada desde las hojas coincide con la raíz publicada | bloqueante | recalcular el árbol con el algoritmo publicado y comparar |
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
| `GRAPH_CYCLE` | no hay ciclos no justificados en el grafo de dependencias | advertencia | detección de ciclos con excepciones documentadas |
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
| `CACHE_KEY_AMBIGUOUS` | toda entrada de caché es re-obtenible desde su clave | bloqueante | resolver la clave y comparar contra la entrada almacenada |
| `CACHE_STALE` | ninguna entrada obsoleta se consume como vigente | bloqueante | contrastar la marca de obsolescencia contra los accesos registrados |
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
| `SCOPE_CREEP` | toda capacidad fuera del alcance declarado entra por enmienda que amplíe este ADR de forma explícita | advertencia | contrastar los changesets aplicados contra el alcance vigente de ADR-014 |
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

**Estado:** accepted · **Fecha:** 2026-11-06 · **Dominio:** arquitectura

**Decisión.** DECISIÓN DEL PROPIETARIO (fase 13, Diseñador 13 por la puerta). La identidad de operador real (H21/H23/H25, techo ⑤b) exige gestión de claves asimétricas fuera del paquete (HSM/KMS). La evaluación de costo/beneficio de fase 13 concluye DIFERIR esa inversión con triggers explícitos, no ignorarla: la criptografía stdlib embebida no resiste a quien controla el filesystem (AT-07: VERDE fabricado 1cd27c33… solo delatable por canal externo — demostrado, no especulado). Mientras tanto la defensa ES el canal separado (los TRES valores + regla del validador JSON). TRIGGERS DE ACTIVACIÓN (cualquiera dispara la enmienda de implementación): T1 — el taller supera ~10^4 filas de defect_log o el diario sin cuotas (H22) cruza el umbral declarado y la pérdida de una publicación impediría reconstruir la cadena de confianza; T2 — un incidente real de falsificación de VERDE detectado solo por canal externo (se materializa ⑤b en producción, no en laboratorio); T3 — el diario de auditoría (audit_*, SCHEMA_V7) supera ~10.000 registros y los hashes de evidencia pasan a usarse para decisiones automáticas (no solo consulta): la atribución se vuelve carga; T4 — un requisito regulatorio o contractual del Propietario exija no-repudio de operador. Fuera de estos triggers, HSM/KMS no es deuda vencida: es inversión diferida con expediente (este ADR). El resto del alcance de ADR-014 queda intacto.

**Nota de enmienda.** Fase 13 (Diseñador 13): formaliza la decisión del Propietario como ADR con triggers medibles T1–T4; cierra la discusión 'techo o pereza' con evidencia AT-07/AT-04 citada. · v17 (DECISIÓN DEL PROPIETARIO firmada; changeset #180): ⑤b se mitiga en parte — la clave raíz vive en variable de entorno del proceso, no en el código. El ataque «leer el zip y encontrar la llave» queda bloqueado (verificado: cero apariciones de la clave en el paquete auditado). El ataque «leer el proceso» sigue posible (mismo usuario, root). HSM/KMS sigue diferido, con el nuevo trigger T5: primer cliente pagando o requisito de compliance; hasta entonces el canal externo es la defensa operativa. La clave nueva se generó el 2026-11-06 con secrets.token_hex(32); backup en papel, ubicación declarada por el Propietario. El vaciador evolutivo ya no inyecta la clave del núcleo hijo en el código: se entrega por canal separado.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `F13-HSM-TRIGGERS` | HSM/KMS no se implementa en fase 13: la decisión es diferida con triggers T1-T4 escritos en el ADR; mientras tanto la defensa es el canal separado con los TRES valores + regla del validador JSON | bloqueante | lectura de ADR-022 + VALORES_EXTERNOS_FASE_13.txt con los tres valores y la regla |

## ADR-023 — Contrato F13 v2: techo de tamaño 52 KiB con nota, cobertura de auditoría completa e inderogable

**Estado:** accepted · **Fecha:** 2026-11-06 · **Dominio:** arquitectura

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
| `CRIT-064-2` | Los 6 MMD nuevos existen y se derivan por código del contenido de la BD (labels/debts/patterns/tasks), no texto fijo | advertencia | SELECT COUNT(*) FROM graph_derivations |

## ADR-065 — Conectores JEV/broker: techo con decisión del Propietario

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** arquitectura

**Decisión.** Los diarios JEV (jev_evaluations) y broker_events siguen con 0 lectores de gate. Conectarlos es decisión del Propietario, no del agente: se declara TECHO con condición de cierre (enmienda del Propietario autorizando el conector + el gate que los lea). Mientras tanto, su existencia se audita (conteos publicados en el informe) y no se amnistía.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-065-1` | jev_evaluations y broker_events conservan sus conteos publicados en el informe con ventana (7 y 8 filas heredadas); 0 lectores declarado como techo con condición de cierre del Propietario | advertencia | SELECT COUNT(*) FROM jev_evaluations |

## ADR-066 — Hash AST del árbitro y proof ligado al estado

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** arquitectura

**Decisión.** (1) El hash_codigo de cada contrato pasa de file_sha256 a ast_sha256 (dump normalizado sin líneas/columnas): editar un comentario o docstring ya no marca CONTRACT_DRIFT; el churn del árbitro medido (56/342 = 16,4%) se cierra. (2) battery_proof viaja con gsh == state_hash_before del changeset que autoriza: un proof de otro estado queda fuera de ancla y se rechaza.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-066-1` | extraer_contrato usa ast_sha256 (AST normalizado) — un cambio de solo comentarios no produce CONTRACT_DRIFT (medido con spec de prueba) | advertencia | SELECT COUNT(*) FROM contracts WHERE hash_codigo LIKE '%' |
| `CRIT-066-2` | Toda battery_proof de spec con impacto de motor lleva gsh == state_hash_before del changeset que autoriza | advertencia | SELECT COUNT(*) FROM criteria WHERE decision_id='ADR-066' |

## ADR-068 — Frontera identidad/acceso: canon() POSIX para la BD, disco() nativo para el filesystem

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** arquitectura

**Decisión.** Identidad es lo que el sistema RECUERDA; acceso es cómo ALCANZA. La identidad (claves de contratos, dependencias, entidades, vistas, entregables, metadatos) va siempre en POSIX — invariante al SO; el acceso toca el disco con el separador nativo. Hardcodear es colapsar identidad y acceso en una sola constante. La clave primaria de contratos nace hoy de la ruta relativa con separador del SO sobre rutas construidas con el join nativo → en Windows la clave lleva backslash: el sync inserta 43 + retira 43 = 86 defectos y el GSH cambia sin cambiar código. Windows no rompió nada: reveló que la identidad ya estaba contaminada por el SO. El arreglo es una frontera, no un parche: canon()/disco() en un solo lugar (módulo común) y toda la superficie de clave pasa por canon(). El join nativo solo para tocar disco; jamás para una clave que entra a la BD. Resolución de rutas en runtime: env explícita → relativo a __file__ → raíz del taller → NO_VERIFICADO con la ruta buscada; jamás ROJO por ruta de otro SO; jamás fabricar el archivo que un check busca.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-068-1` | ninguna clave de tabla gobernada (contracts.ruta_archivo, dependencies.origen/destino, entities.id, views.ruta, deliverables.nombre, ssot_meta con ruta) contiene el separador nativo del SO: toda clave pasa por canon() → POSIX | bloqueante | SELECT de claves con LIKE '%\%' en las tablas gobernadas + revisión de los upserts: la clave nace de canon(), no de os.path.join |
| `CRIT-068-2` | el mismo taller extraído en Linux y Windows produce el mismo GSH, contracts = 43 (no 86) y dependencies sin namespace partido: la identidad no depende del SO donde se ejecuta | bloqueante | prueba cruzada: extraer en ambos SO → tgd_validate VERDE con GSH idéntico → SELECT COUNT(*) contracts = 43 en ambos |
| `CRIT-068-3` | toda resolución de ruta en runtime sigue el orden env explícita → __file__ → raíz del taller → NO_VERIFICADO con la ruta buscada; ninguna verificación falla ROJO por una ruta de otro SO ni fabrica el archivo que busca | bloqueante | revisión de las funciones de resolución + corrida con TGD_RAIZ inexistente: salida NO_VERIFICADO con la ruta, exit ≠ 0 sin ROJO falso |

## ADR-069 — Check 54 · ANTI-HARDCODEO por AST: 12 clases medidas, no grep ciego (ADR-042)

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** arquitectura

**Decisión.** Cada clase de hardcoding es un patrón AST reconocible; un check que reconoce el patrón atrapa todos los casos presentes y futuros de esa clase, en vez de depender de que un humano note cada instancia tres versiones después. 12 clases medidas en el código vivo del motor: H1 ruta absoluta POSIX (1 caso: la máquina de la IA en el módulo de diagnóstico), H2 ruta Windows absoluta, H3 separador nativo que fluye a clave de tabla gobernada (3 flujos en el escáner de contratos), H4 backslash en literal-ruta, H5 open() relativo sin ancla, H6 open() de texto sin encoding (6), H7 dominio específico en el core, H8 SO sin rama alternativa, H9 comando POSIX-only sin guarda, H10 constante donde hay binding, H11 ruta fuera del taller (1: la misma H1), H12 credencial hex64 literal. Historia exenta por ley (ejemplos y evidencia de correcciones, specs del diario y comandos de hallazgos → inventario, no defecto). Whitelist declarada en el SSoT con motivo, no hardcodeada. Umbral con grandfathering medido y ventana en la salida («N constantes examinadas desde #X · M exentas con motivo»). Check complementario EVIDENCIA-FABRICADA: artefacto creado fuera de la puerta para satisfacer un check → ROJO; crear el estado del hijo dummy que el check de hijo busca debe cazarse — un check que se satisface creando su propio insumo no verifica nada.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-069-1` | el check 54 examina por AST las 12 clases H1-H12 sobre el código vivo del motor y devuelve hallazgo con archivo, línea y valor; grep ciego está prohibido como detector | bloqueante | correr el check 54 sobre el motor: hallazgos con línea exacta; inyectar un defecto de cada clase en copia sandbox y verificar que lo caza (12 negativas armadas) |
| `CRIT-069-2` | historia exenta por ley: 09_Ejemplos/, 04_Evidencia_Correcciones/, changeset_spec.spec_json y audit_findings.comando se listan como inventario, no como defectos; toda whitelist declara motivo y vive en el SSoT, no en el código | bloqueante | correr el check con la exención activa: los archivos de historia aparecen como inventario contado con ventana, no como ROJO |
| `CRIT-069-3` | el check EVIDENCIA-FABRICADA marca ROJO cuando un artefacto de evidencia se crea fuera de la puerta para satisfacer un check (negativa armada: crear hijo_estado.json dummy y verificar caza) | bloqueante | negativa armada en sandbox²: crear el dummy → check ROJO nombrando el archivo y el check que lo buscaba |
| `CRIT-069-4` | la salida del check declara ventana: constantes examinadas N desde eslabón #X, exentas M con motivo — un conteo sin ventana es NO_VERIFICADO | bloqueante | inspección de la salida del check: números con numerador/denominador y origen |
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

## ADR-MICROTEST-CTX — El micro-test declara su contexto: veredicto consciente de la línea base

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** El veredicto del micro-test (tgd_microtest_f11.py) deja de exigir VERDE 35/35 incondicional e introduce la LINEA BASE: el validador corre sobre la copia prístina del sandbox ANTES de la fundación y lo que la base satisface por sí sola define lo que se le exige al final. Contexto onboardeado (línea base VERDE completa): se exige el juez completo, VERDE 35/35 y exit 0. Contexto semilla (cero decisiones, núcleo evolutivo recién nacido) o parcial: se exige CERO REGRESIÓN de los checks de seguridad/estructura que la base satisface por sí sola; los checks de dominio (bindings de procesos, almacenes, actas, colas humanas) quedan FUERA DE ALCANCE y se declaran por su nombre en el scoreboard, con nota de que exit!=0 y verde=false provienen del contexto, no de un defecto. El scoreboard reporta contexto, decisiones de la base, línea base completa (verde y rojo) y, en semilla/parcial, checks_base_verde, checks_fin_verde, regresion y fuera_de_alcance: el resultado es honesto con lo que realmente se prueba. La interpretación del ok por contexto está documentada para el comprador en README_MICROTEST.md, que viaja en la raíz de taller, núcleo y proyectos derivados y se ancla BAJO FIRMA en el pliego del manifiesto (PLIEGO_ARCHIVOS en tgd_checks_v2.py): reescribir cómo debe leerse la prueba sin re-firmar es ROJO INSTRUCCIONES_ANCLA. El caso de prueba test_microtest_onboardeado.py (evidencia de onboarding/) demuestra en vivo que sobre el taller onboardeado el micro-test da ok:true con VERDE 35/35, contracara del ok:true de semilla con regresion vacía.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `MT-CONTEXTO-HONESTO` | todo micro-test reporta su contexto y jamás reporta ok:false por diseño de semilla: en semilla, ok certifica no-regresión de seguridad/estructura y verde:false se declara fuera de alcance; en onboardeado, ok exige VERDE 35/35 | bloqueante | microtest scoreboard (contexto, regresion, fuera_de_alcance) + README_MICROTEST.md + test_microtest_onboardeado.py |

## ADR-T14-MULTIMEDIA_USB-001 — Norma rectora del sistema de Multimedia USB Sede del Litoral

**Estado:** accepted · **Fecha:** 2026-11-09 · **Dominio:** arquitectura

**Decisión.** Monolito universitario que digitaliza el ciclo completo del Departamento de Multimedia: SOLICITUD → RESERVA → ENTREGA/PRESTAMO → DEVOLUCION → INCIDENCIAS/SANCIONES, con módulos MM-01..MM-10 (catálogo, reportes, configuración, producción, archivo digital, correspondencia). V1 acotada por fases F0-F3.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `C-MULTIMEDIA_USB-MOD-10` | el sistema declara EXACTAMENTE 10 módulos MM-01..MM-10 (visión global §1); ni módulos de más ni de menos | bloqueante | SELECT COUNT(*) AS total FROM modulos WHERE modulo LIKE 'MM-%' HAVING COUNT(*) <> 10 |
| `C-MULTIMEDIA_USB-MOD-ACT` | todos los módulos del ciclo (MM-01..MM-10) están activos en la V1 (fases F0-F3 acotadas pero ciclo completo) | bloqueante | SELECT modulo, estado FROM modulos WHERE estado != 'activo' |
| `C-MULTIMEDIA_USB-MOD-CICLO` | la numeración de módulos es contigua sin huecos (MM-01..MM-10, numeración monotónica) | advertencia | SELECT modulo FROM modulos WHERE modulo LIKE 'MM-%' AND CAST(substr(modulo,4,2) AS INTEGER) NOT BETWEEN 1 AND 10 |

---

# Archivo: 03_Documentacion_Vistas/TGD_02_PDRs.md

# TGD — Registros de Decisión de Proceso y Producto (PDRs)

> Vista generada automáticamente desde `tgd_core.db` (ADR-010: SSoT). Prohibido editar a mano: la vista se regenera.
>
> GLOBAL_STATE_HASH: `c5e8ed8dfe1b3f5328cc1af6e8e6e40c5d477a2e8f53b811267e462d7789d112` · 30 registros · 52 criterios verificables

## Índice

| Registro | Decisión | Estado | Criterios |
|---|---|---|---|
| ADR-030 | Régimen de hallazgos del diagnóstico conductual: deudas gobernadas con comando de reproducción | accepted | 0 |
| ADR-031 | Análisis de impacto como puerta: el cambio que toca el grafo o el motor declara su impacto y la pared lo coteja | accepted | 1 |
| ADR-042 | Método semántico como estándar de cobertura del taller | accepted | 0 |
| ADR-043 | Orquestación secuencial 3-5 roles × 2 pasadas sobre el broker (recuperación de PDR-001) | accepted | 0 |
| ADR-044 | Invariante evaluador≠evaluado en la orquestación y en JEV | accepted | 0 |
| ADR-045 | Blindaje de la cadena id_padre en la base (NEW-01): auto-padre y ciclos 2-hop son ABORT | accepted | 0 |
| ADR-046 | Bóveda del patrón P-CONSTRUCCION-PLANES — Nivel 2 de instalación (con hotfix del check 46) | accepted | 0 |
| ADR-047 | Hardening H2: la pared declara formas y rutas; el gate vigila el drift pared↔puerta | accepted | 0 |
| ADR-048 | Gate de la LEY P-CONSTRUCCION-PLANES-001 — Nivel 3 (check 49 GATE-PLAN) | accepted | 0 |
| ADR-050 | Separación de Funciones y Jerarquía Probatoria como Ley | accepted | 2 |
| ADR-057 | Custodia durable al inicio y cierre de cada solicitud | accepted | 0 |
| ADR-060 | Ciclo de 7 puertas G0→G6 y certeza medida (8 criterios) | accepted | 0 |
| ADR-067 | Los manuales viajan y prueban lo que enseñan | accepted | 1 |
| ADR-071 | Ley del patrón de 9 etapas con criterio fallable | accepted | 9 |
| ADR-072 | Tarjeta AGENTS.md en 3 bloques con regeneracion en el cierre y 9a prohibicion de entrega | accepted | 5 |
| ADR-CAFE-01 | Política de inventario y cobro de la cafetería | accepted | 2 |
| PDR-000 | Principios operativos del taller | accepted | 2 |
| PDR-001 | Flujo secuencial de subagentes con caché compartida | accepted | 2 |
| PDR-002 | Equilibrio adversarial: cinco roles, juez y asesores | accepted | 5 |
| PDR-003 | Ciclo de vida de tests, poda y timeouts honestos | accepted | 5 |
| PDR-004 | Naturalización de skills y Modo Asesor | accepted | 4 |
| PDR-005 | Auto-mejora, Modo Build y README dinámico | accepted | 3 |
| PDR-006 | Puntos de revisión humana | accepted | 3 |
| PDR-007 | Presupuesto, timeouts y deuda declarada | accepted | 4 |
| PDR-008 | Despliegue N1: registro inicial y arranque del gate de absorción | accepted | 1 |
| PDR-009 | Tests del propio gate: efímeros, regenerados y con doble de prueba | accepted | 1 |
| PDR-010 | SLA de revisión humana: 72 horas, escalado y decaimiento del flujo | accepted | 1 |
| PDR-011 | Flujo de Impacto y Adaptación de cambios no documentados | accepted | 1 |
| PDR-040 | dbbff422 = hash de sandbox de F22-H (declaración de naturaleza) | accepted | 0 |
| PDR-041 | jev_evaluations y broker_events: auditoría pura medida (0 lectores de gate) | accepted | 0 |

## ADR-030 — Régimen de hallazgos del diagnóstico conductual: deudas gobernadas con comando de reproducción

**Estado:** accepted · **Fecha:** 2026-11-07 · **Dominio:** proceso

**Decisión.** Los hallazgos del diagnóstico conductual (F19-B y sucesores) se registran como deudas gobernadas en la base, por la puerta, con su comando de reproducción y la condición que las cerraría. Una deuda sin comando de reproducción no se registra: se declara NO REPRODUCIDO con el comando que falló y queda fuera del registro. Registrar no es cerrar: la deuda sigue abierta hasta que su condición de cierre se cumpla y se declare por changeset. Aplicación inmediata: H1, H2, H4 y H5 registradas (reproducidas en F20-A); H3 (C10 nunca publicada) NO REPRODUCIDA — la métrica sí figura publicada en el canal externo de la fase 16, con conteo por op_type antes y después del umbral — por lo que NO se registra como deuda.

## ADR-031 — Análisis de impacto como puerta: el cambio que toca el grafo o el motor declara su impacto y la pared lo coteja

**Estado:** accepted · **Fecha:** 2026-11-07 · **Dominio:** proceso

**Decisión.** El análisis de impacto deja de ser práctica del agente y pasa a ser puerta del sistema: si un cambio toca un nodo del grafo con dependientes activos o un módulo del motor con drift de contrato, y la spec no declara el impacto, la pared lo rechaza y la puerta no abre (amend re-ejecuta la pared, D13P-07). QUÉ SE CONSULTA: el grafo de impacto (nodos declarados: procesos, almacenes, decisiones y entidades; aristas activas de la tabla de dependencias) y, cuando la spec declara contract_sync, la tabla de contratos (hash de disco contra hash anclado, por módulo contratado). CUÁNDO SE EXIGE: (1) toda spec con contract_sync cuyos módulos contratados driftaron — cada módulo driftado se declara: si es nodo del grafo, sus dependientes activos van en impacto.nodos; si no lo es, el módulo va en impacto.no_visibles; (2) toda operación que toca nodos cubiertos (decisiones, procesos, almacenes, entidades y extremos de aristas) — los dependientes activos del grafo van en impacto.nodos. QUÉ SE RECHAZA: PREFLIGHT_IMPACTO_NO_VISIBLE (módulo driftado sin declarar), PREFLIGHT_IMPACTO_INCOMPLETO (dependiente del grafo ausente de la declaración), PREFLIGHT_IMPACTO_INVISIBLE (nodo declarado que no es nodo del grafo) y PREFLIGHT_IMPACTO_MALFORMADO. FAIL-CLOSED DOCUMENTAL — tradeoff decidido: cuando lo tocado NO es nodo del grafo (deudas, criterios, metadatos de estado, filas de contenido, módulos sin entidad), el cambio NO se rechaza: se declara no visible y pasa con esa declaración. Rechazar bloquearía todo trabajo sobre la mitad del estado que el grafo no modela (parálisis del taller); declarar mantiene el flujo, deja huella auditable en el diario y convierte la ceguera en deuda visible (DEUDA-F21-G1). Costo aceptado y declarado: la puerta exige DECLARAR; no puede probar que el análisis de lo no visible sea completo — es una puerta de exigencia, no una garantía. CÓMO SE REGISTRA: el diario impact_analyses (guard total, fuera del hash de estado) recibe por changeset las filas tocado, dependiente, no visible y no visible por tipo CALCULADAS POR EL MOTOR — el registro guarda la respuesta del grafo, no la afirmación de la spec; consultable por SELECT. LATENCIA: solo las specs con contract_sync pagan el hash de los módulos contratados; las specs ordinarias no hashean nada (coste adicional cero) — umbral medido y declarado en el FIX_REPORT de F21. LÍMITES: el grafo no cubre deudas (0 de 32), criterios (0 de 167), claves de metadatos de estado (0 de 41) ni los cuatro módulos señalados por las deudas F20-A (0 aristas activas); el acoplamiento real entre módulos vive en los contratos AST, no en el grafo — el análisis de impacto sobre todo ello es no visible por diseño y así se declara. La exención de R9 para el bloque impacto es deliberada: sus valores se cotejan contra nombres de módulos anclados, jamás se usan como rutas. Quinto b sigue ABIERTO/MITIGADO. Deriva de ADR-030 (deuda sin reproducción no se registra), ADR-026 (pared y puerta), ADR-015 (guard total de diarios). Aprobación: encargo F21 del Propietario.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `F21-IMPACTO` | una spec con contract_sync y módulo contratado driftado que no declara impacto.no_visibles es RECHAZADA por la pared (PREFLIGHT_IMPACTO_NO_VISIBLE) y la puerta no abre; la misma spec con el impacto declarado aplica y deja filas consultables en el diario; una spec que toca un nodo cubierto con dependientes activos sin citarlos completos en impacto.nodos es RECHAZADA (PREFLIGHT_IMPACTO_INCOMPLETO); una spec que cita en impacto.nodos nodos que no son del grafo es RECHAZADA (PREFLIGHT_IMPACTO_INVISIBLE) [ENMIENDA ADR-032, changeset de cobertura: la cobertura declarada del grafo incluye ahora los módulos contratados ( entidades kind=almacen_logico id=tgd_*.py) y los criterios (CRIT:<code>); las exclusiones y su porqué viven en ADR-032; el denominador de la deuda DEUDA-F21-G1 se recalcula sobre esa declaración] | bloqueante | en copia desechable: (a) mutar los módulos de la pared y la puerta y correr la pared con spec contract_sync sin impacto → exit 1 con PREFLIGHT_IMPACTO_NO_VISIBLE; (b) la misma spec con impacto declarado → la puerta comitea y SELECT rol, nodo FROM impact_analyses WHERE changeset_id = <n> devuelve filas tocado/dependiente/no_visible; (c) SELECT de aristas activas sobre los módulos mutados → cero: el análisis declarado coincide con la respuesta del grafo |

## ADR-042 — Método semántico como estándar de cobertura del taller

**Estado:** accepted · **Fecha:** 2026-11-07 · **Dominio:** proceso

**Decisión.** Toda pregunta de cobertura del taller (¿existe X? ¿se usa X? ¿alimenta el gate X?) se responde con el método semántico: concepto (ES/EN, stems, difflib) + implementación (no nombre) + lectores SQL reales (FROM/JOIN) + índice de conexiones (C09). Prohibido grep/substring solo como veredicto; confianza < media → 'cobertura no determinada'. Reglas completas: reglas_del_metodo.log (evidencia F22-M-02). Cobertura por categorías ≠ cobertura literal (tercer error declarado del inventario F22-L, C08).

## ADR-043 — Orquestación secuencial 3-5 roles × 2 pasadas sobre el broker (recuperación de PDR-001)

**Estado:** accepted · **Fecha:** 2026-11-08 · **Dominio:** proceso

**Decisión.** El flujo secuencial de subagentes de la semilla (PDR-001) se materializa sobre broker_events: cada rol pasa por el carril B con --agente <rol>:<instancia>; el JSON acumulado NO se almacena como blob: se ENCADENA (id_padre) y se reconstruye con CTE recursiva. Pasada 2: evaluación de suficiencia por un actor DISTINTO de los productores (invariante ADR-044). La adaptación 3/5 es CONFIGURACIÓN del grafo, no código del motor.

## ADR-044 — Invariante evaluador≠evaluado en la orquestación y en JEV

**Estado:** accepted · **Fecha:** 2026-11-08 · **Dominio:** proceso

**Decisión.** Ningún agente/subagente evalúa su propia salida: la evaluación la firma un actor distinto con su agente_id. En jev_evaluations se materializa como trigger (agente_id <> evaluado_id): la autoevaluación es rechazada por la base.

## ADR-045 — Blindaje de la cadena id_padre en la base (NEW-01): auto-padre y ciclos 2-hop son ABORT

**Estado:** accepted · **Fecha:** 2026-11-08 · **Dominio:** proceso

**Decisión.** La integridad de la cadena de orquestación NO depende de un check posterior: vive en la base como triggers ANTES DE INSERT/UPDATE — id_padre = propio id (auto-padre) y el ciclo A→B→A (2-hop) ABORTAN la transacción. El productor recibe el rechazo; la corrida se declara (Patrón B) si ocurre.

## ADR-046 — Bóveda del patrón P-CONSTRUCCION-PLANES — Nivel 2 de instalación (con hotfix del check 46)

**Estado:** accepted · **Fecha:** 2026-11-08 · **Dominio:** proceso

**Decisión.** El patrón con el que esta línea de fases construye planes (Parte 0 verificación→consecuencia, sandbox² A==B, puerta, corrida única, 0 retiradas, negativas, T.11/T.12, FIX_REPORT antes de publicar) pasa de práctica narrada a MEMORIA GOBERNADA: system_patterns con invariantes I1-I8 y Anexo de Evidencia verificable (battery_proof). En la misma decisión: el check 46 FIX-REPORTED se corrige para registrar por GLOB todo FIX_REPORT_*.json (la lista fija dejaba ciego el gate ante reportes nuevos — medido). El Nivel 3 (gate que rechace specs de plan sin Parte 0, check 48) es F22-Q-T06.

## ADR-047 — Hardening H2: la pared declara formas y rutas; el gate vigila el drift pared↔puerta

**Estado:** accepted · **Fecha:** 2026-11-08 · **Dominio:** proceso

**Decisión.** El bug H2 (pared dict / puerta lista) se cierra por hardening de la triada: (1) tgd_preflight valida la FORMA de los payloads que la puerta itera (lista de registros) y la COMPLETITUD de la ruta que la spec toma (guardias suffix de criteria_insert/process_insert), con rechazo tipificado PREFLIGHT_OP_FORMA_INVALIDA — un TypeError dentro de la transacción deja de ser la respuesta a una spec malformada; (2) _claves_por_operacion relaja a opcionales las claves exclusivas de una ruta cuando la op tiene guardia (la especificidad vive en R6b, no en un esquema rígido que mata la ruta legítima); (3) check 48 PARED-PUERTA-CONFORMES: la declaración de formas/rutas de la pared se coteja contra la fuente única re-derivada — drift nombrado por op (familia C07 práctica→gate, ADR-039). Derivación por AST en ambos lados: jamás copiado a mano.

## ADR-048 — Gate de la LEY P-CONSTRUCCION-PLANES-001 — Nivel 3 (check 49 GATE-PLAN)

**Estado:** accepted · **Fecha:** 2026-11-08 · **Dominio:** proceso

**Decisión.** El patrón con el que esta línea de fases construye planes pasa de MEMORIA GOBERNADA (Nivel 2, bóveda ADR-046) a LEY EXIGIBLE POR EL GATE (Nivel 3): el check 49 GATE-PLAN (tgd_diagnostic_check.py, límite F13) exige desde el changeset #311 que toda fase con eslabones aplicados declare su Parte 0 como hallazgo en audit_findings (el plan nació de lo medido, I1), que cada changeset aplicado quede anclado a una tarea completada de la MISMA fase (prueba de cierre por eslabón, I5) y que las T.11/T.12 estén declaradas (I7) — para cualquier fase que aplique, no solo fases Q (extiende el 45). El umbral protege la historia: nada se exige retroactivamente (precedente 45/46/47 → 289). Una spec de plan sin Parte 0 o sin prueba de cierre es ROJO con la fase/changeset nombrados. Renumeración: 45 DIAG-VERIFIED · 46 FIX-REPORTED · 47 HIJO-VERIFICADO · 48 PARED-PUERTA · 49 GATE-PLAN (CICLO-BROKER queda propuesto para renumeración 50+, F22-Q-T04 deuda DEUDA-F22QT04-02).

## ADR-050 — Separación de Funciones y Jerarquía Probatoria como Ley

**Estado:** accepted · **Fecha:** 2026-11-08 · **Dominio:** proceso

**Decisión.** Toda decisión crítica contra el core (afectar el core, cerrar una deuda, modificar una ley) exige: (1) proponente_id ≠ evaluador_id, materializado en el esquema (decisions, tasks y changesets.agente_id, migración v12); (2) jerarquía probatoria: medición reproducible > hallazgo citado con id > inferencia marcada > testimonio — la evidencia cita su nivel; (3) prohibición de evidencia autorreferencial (la evidencia no se cita a sí misma); (4) jurisdicción explícita: tasks.reservada_a — las reservadas al Propietario solo las cierra el Propietario; (5) las decisiones críticas nacen 'draft' y pasan a 'accepted' solo con evaluador_id distinto registrado. Umbral de exigibilidad: el changeset de esta ley (316) — la historia pre-ley queda protegida (precedente check 49/#311). Origen: F22-Q-T09-I WP-6/c — VERDE 49/49 con la decisión del Propietario usurpada; dictamen del evaluador distinto: gaps I1/I3/I5 confirmados. Referencias: ADR-044 (evaluador≠evaluado en JEV), ADR-039 §2 (TASKS), ADR-026 §4 (HONESTY), ADR-046/048 (GATE-PLAN, precedente práctica→ley).

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-083-3` | el umbral de INTEGRIDAD-DECISION impreso = 316 (el que ADR-050 declara), no 289 | advertencia | salida del validate contiene 'post-umbral #316' (grep directo sobre la salida cruda); negativa: cambiar la constante a UMBRAL_CHANGESET → la salida dice #289 y el cotejo ROJO |
| `CRIT-083-5` | PATRON_FASE cuenta las sagas V8/V8.1/V8.2 por separado (73/9/6), no fusionadas (88) | advertencia | re-derivación SELECT: fases por regex con (?:\.\d+)? da F22-Q-V8=73, V8.1=9, V8.2=6 (suman 88); negativa: regex sin puntos → 88 fusionadas → ROJO |

## ADR-057 — Custodia durable al inicio y cierre de cada solicitud

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** proceso

**Decisión.** Regla de custodia (5ª pérdida medida): download/ y directorios de trabajo NO son durable (V4 evaporado; V5.1 evaporado con audit_v41/). LEY: al inicio de cada solicitud se restaura el linaje más actualizado POR GSH Y ESLABONES MEDIDOS (nunca por nombre), verificando cadena e integridad; al final se copia a upload/ y se hace commit ANTES de cerrar. ESTADO_CUSTODIA.json viaja en cada paquete.

## ADR-060 — Ciclo de 7 puertas G0→G6 y certeza medida (8 criterios)

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** proceso

**Decisión.** Toda tarea del taller recorre 7 puertas en orden: G0 investigación (medir antes de escribir, hallazgo con salida_hash e hipótesis ANTES), G1 sandbox² (positiva + ≥3 negativas con código + limpia intercalada), G2 plan adaptativo con 3 cotas de dependencia medidas (superior/inferior/horizontal, unión == impacto declarado), G3 implementación por la puerta (enmienda accepted antes del código), G4 revisión sobre copia limpia extraída, G5 corrección por la puerta citando el error, G6 re-revisión hasta certeza. Una tarea solo cierra con los 8 criterios de certeza medidos; si falta uno queda NO_VERIFICADO y abierta. Regla de 3 intentos: mismo code+spec_sha256 ×3 → escalera obligatoria (leer-aborto → otra-forma → dividir → mecanismo → reubicar → techo). El reintento ciego es defecto. RI-8 intacto: la memoria consulta, nunca ejecuta.

## ADR-067 — Los manuales viajan y prueban lo que enseñan

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** proceso

**Decisión.** Los 5 manuales (CARGA_IDEAS con las 28 ops del registro, VISION_HOLISTICA con los 6 MMD, EVASION con vectores reproducibles, CUSTODIA con la recuperación probada, WINDOWS_11 con el comando exacto) viajan en DOCUMENTACION/ del paquete. Cada bloque de comando fue ejecutado (T-104) — un manual con comandos rotos es deuda, no documentación.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-067-1` | Los 5 manuales existen en DOCUMENTACION/ del paquete final y el conteo de bloques ejecutados coincide con lo publicado en EVIDENCIAS/F11_ops.json | advertencia | SELECT COUNT(*) FROM deliverables |

## ADR-071 — Ley del patrón de 9 etapas con criterio fallable

**Estado:** accepted · **Fecha:** 2026-11-12 · **Dominio:** proceso

**Decisión.** Toda fase del taller recorre L1..L9 y cada etapa tiene criterio fallable con código LEY9_* propio, validado por herramienta de auditoría sobre el expediente de la fase. La parada (L6) exige residual < 0.02 Y piso determinista completo (Chao1 f1=0, mutation score 100%); con oráculo JEV disponible se mide con 2 criterios benigna-primera y piso confidence 0.60; con 3+ criterios el score es E[índice] → rechazo JEV_SCORE_EJE_NO_BINARIO, jamás normalización. Oráculo caído → NO_VERIFICADO y el fallback manda. Fuente: F22-Q-V8.4 S2, medición del Propietario (0.96/0.03/1.56) y calibración análoga 6/6.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `LEY9-L1` | Diagnóstico read-only con hipótesis previa (Parte 0) | advertencia | herramienta:tgd_ley9_check.py expediente.json → 0 hallazgos L1 |
| `LEY9-L2` | ≥2 hipótesis alternativas con descarte medido | advertencia | herramienta:tgd_ley9_check.py expediente.json → 0 hallazgos L2 |
| `LEY9-L3` | Sandbox²: dos copias frescas del durable, original intacto | advertencia | herramienta:tgd_ley9_check.py expediente.json → 0 hallazgos L3 |
| `LEY9-L4` | Camino feliz: la positiva se ejecuta y pasa | advertencia | herramienta:tgd_ley9_check.py expediente.json → 0 hallazgos L4 |
| `LEY9-L5` | Ataques multi-área: ≥1 por cada una de las 7 áreas | advertencia | herramienta:tgd_ley9_check.py expediente.json → 0 hallazgos L5 |
| `LEY9-L6` | Parada solo con residual < ε AND piso determinista completo | advertencia | herramienta:tgd_ley9_check.py expediente.json → 0 hallazgos L6 |
| `LEY9-L7` | Ejecutor determinista: GSH original == GSH sandbox | advertencia | herramienta:tgd_ley9_check.py expediente.json → 0 hallazgos L7 |
| `LEY9-L8` | Alto alcance: componente completo probado, no solo la spec | advertencia | herramienta:tgd_ley9_check.py expediente.json → 0 hallazgos L8 |
| `LEY9-L9` | Continuidad: checkpoint reanudable + plan versionado | advertencia | herramienta:tgd_ley9_check.py expediente.json → 0 hallazgos L9 |

## ADR-072 — Tarjeta AGENTS.md en 3 bloques con regeneracion en el cierre y 9a prohibicion de entrega

**Estado:** accepted · **Fecha:** 2026-11-13 · **Dominio:** proceso

**Decisión.** La tarjeta de arranque AGENTS.md se parte en 3 bloques con marcadores HTML: BLOQUE_INVARIANTE (ley: 9 prohibiciones, 7 puertas G0-G6, 3 cotas, escalera 3 intentos, taxonomia D1-D5, orden de cierre, regla de parada, RI-8 — sha256 anclado por enmienda, cambiar sin enmienda = ROJO AGENTS_NUCLEO_DRIFT), BLOQUE_DERIVADO (estado vivo: GSH, eslabones aplicados/total, criterios, contratos, checks, disparadores, cobertura por check, ops por AST, lo que NO existe medido desde deudas — generado por tgd_agents_derived.py desde la BD en el cierre C2, stale = ROJO AGENTS_STALE) y BLOQUE_DOMINIO (schema AGENTS_DOMINIO_V1: nombre, lenguajes, artefactos, criterios con runner declarado, extractores activos — schema invalido = ROJO AGENTS_DOMINIO_SCHEMA). 9a prohibicion (enmienda de la clase V3/V4/V5/V8.4-S2/r1): llamar 'entrega' a una copia en el filesystem del sandbox ES ROJO ENTREGA_NO_SUBIDA; entrega = herramienta de subida de la plataforma + boton de descarga visible + sha256 confirmado; upload/ y download/ son resguardo interno. Fuente: r1 M4/M5 + 5ta ocurrencia medida.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `AGENTS-DOMINIO-C4` | el bloque de dominio valida contra schema AGENTS_DOMINIO_V1 (criterios con runner declarado) | bloqueante | herramienta:06_Herramientas_Auditor/tgd_agents_card.py --check dominio → 0; negativa: criterio sin runner → ROJO AGENTS_DOMINIO_SCHEMA |
| `AGENTS-NUCLEO-C3` | sha256 del bloque invariante == ancla de la enmienda que lo creo | bloqueante | herramienta:06_Herramientas_Auditor/tgd_agents_card.py --check nucleo → 0; negativa: prohibicion editada sin enmienda → ROJO AGENTS_NUCLEO_DRIFT |
| `AGENTS-STALE-C1` | GSH del bloque derivado de AGENTS.md == GSH vivo del ultimo changeset | bloqueante | herramienta:06_Herramientas_Auditor/tgd_agents_card.py --check stale → 0; negativa: GSH viejo dba8b25e en el bloque → ROJO AGENTS_STALE |
| `AGENTS-STALE-C2` | eslabones/criterios/contratos/checks del bloque derivado == SELECT COUNT(*) directo | bloqueante | herramienta:06_Herramientas_Auditor/tgd_agents_card.py --check stale → cada contador re-derivado; deriva = ROJO AGENTS_STALE |
| `ENTREGA-AUTOCERT-C5` | la prueba de subida es un recibo externo verificable (archivo_id o ruta de descarga devueltos por la plataforma con sha256); un campo escrito por el agente NO es recibo | bloqueante | herramienta:06_Herramientas_Auditor/tgd_agents_card.py --check entrega --cierre <json> → ROJO ENTREGA_AUTOCERTIFICADA si el JSON lleva subida autorreferencial sin recibo; NO_VERIFICADO (exit 2) si entrega declarada sin recibo; VERDE solo con recibo o sin entrega |

## ADR-CAFE-01 — Política de inventario y cobro de la cafetería

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** El dominio de la cafetería se gobierna igual que todo el taller: toda modificación del stock y todo ticket de venta entra POR LA PUERTA como changespec con motivo, operaciones tipadas y expect_hash; el preflight determinista es la única pared (carril A) y el bóker Zero Trust autoriza herramientas (carril B). D-VENTAS solo lo escribe P-CAJA y D-STOCK solo lo escribe P-BODEGA (escritor único declarado, CAFE_ESCRITOR_UNICO); NINGÚN SQL libre toca la base (CAFE_NADA_SQL_LIBRE); la cuarentena liberable y el fail-open documentado son los únicos desvíos permitidos.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CAFE_ESCRITOR_UNICO` | D-VENTAS solo lo escribe P-CAJA y D-STOCK solo lo escribe P-BODEGA: escritor único declarado por almacén, sin excepciones | bloqueante | stores.writer + store_writers + flujo origen→destino declarado |
| `CAFE_NADA_SQL_LIBRE` | NINGÚN SQL libre toca la base: todo cambio del dominio entra como changespec tipada con preflight determinista; SQL inyectado = PREFLIGHT_SQL_EN_SPEC | bloqueante | preflight (carril A) + diario preflight_rejects |

## PDR-000 — Principios operativos del taller

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Cinco principios permanentes: cero cajas negras; la verdad se escribe primero; evidencia sobre opinión; oposición permanente al constructor; lo no documentado no existe. Toda enmienda declara qué principios toca y cómo los respeta.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `PRINCIPLE_BROKEN` | todo flujo activo declara los principios que toca y cómo los respeta | bloqueante | validar la declaración de cada flujo contra la carta de principios |
| `UNDECLARED_FLOW` | ningún flujo opera sin PDR que lo declare | bloqueante | contrastar los flujos ejecutados contra el registro de PDRs |

## PDR-001 — Flujo secuencial de subagentes con caché compartida

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Los subagentes trabajan en secuencia estricta compartiendo los almacenes de contexto: ejecutar y depositar, absorber y ampliar, diseñar-ejecutar-revisar. Saltarse la secuencia no es optimización: es defecto con código propio. Barrera de lectura (enmienda A02): el Agente B (P4.2) no inicia su turno hasta recibir el flujo grafo-sincronizado — la firma estructural del grafo emitida por P3 tras su sincronización; sin esa firma, el turno se bloquea (GRAPH_SYNC_STALE), no se lee a medias.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `REEXECUTION_WASTE` | ningún agente re-ejecuta una búsqueda ya registrada en la caché | advertencia | contrastar las ejecuciones del ciclo contra la caché de herramientas |
| `SEQUENCE_BYPASS` | ningún agente interviene antes de que su predecesor haya depositado el contexto | bloqueante | ordenar los eventos del ciclo contra el orden de secuencia declarado |

## PDR-002 — Equilibrio adversarial: cinco roles, juez y asesores

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Cinco roles operativos con mandatos incompatibles (Constructor, Hacker, Auditor de Dominio, Auditor IA, Admin) y dos figuras de custodia: el juez independiente, distinto de quien construyó o ejecutó, y los asesores no votantes. El disenso se registra en el acta, no se borra.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `ADVISOR_VOTED` | ningún asesor emite decisión vinculante | bloqueante | revisar las decisiones del ciclo contra la lista de asesores |
| `AUTHOR_EQUALS_JUDGE` | quien construye jamás firma el veredicto del mismo artefacto | bloqueante | cruzar el autor del artefacto contra el firmante del acta |
| `DISSENT_MISSING` | todo disenso queda registrado en el acta | bloqueante | contrastar las objeciones adversariales contra el contenido del acta |
| `GATE_BLIND_TO_OBJECTIONS` | ningún veredicto se emite sin las objeciones del revisor adversarial evaluadas | bloqueante | cruzar las objeciones registradas del ciclo contra el conjunto de entradas del cotejo P6.1 |
| `ROLE_SIMULATED` | cada rol es ejercido por una identidad distinta con hash propio | bloqueante | verificar identidades y firmas de los turnos del ciclo |

## PDR-003 — Ciclo de vida de tests, poda y timeouts honestos

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Todo test declara ciclo de vida de cuatro estados (probation, active, dormant, retired) con evidencia en cada transición. Los timeouts son honestos: un test que excede su presupuesto falla; jamás cuenta como pasada ni como cobertura. Regla fail-closed (enmienda por F04): si GraphFlow falla, no responde o su firma estructural no coincide con D7 (GRAPH_SYNC_STALE), NO se selecciona ningún subconjunto de tests: corren TODOS los tests del manifiesto con estado probation o active. Ante la duda el sistema es conservador: correr más tests, nunca menos.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `GRAPH_FAIL_CLOSED` | si el grafo no valida, la selección de tests es el conjunto completo (probation + active) | bloqueante | inyectar un fallo de GraphFlow y verificar que la selección ejecutada sea la suite completa |
| `IMPACT_CACHE_STALE` | la selección de tests deriva del grafo de impacto vigente | bloqueante | recalcular el impacto y comparar contra la selección ejecutada |
| `SILENT_RETIRE` | ningún test desaparece sin registro de retiro | bloqueante | contrastar la suite actual contra el historial del manifiesto |
| `TEST_STATE_INVALID` | todo test está en un estado válido del ciclo de vida | bloqueante | validar el manifiesto contra el alfabeto de estados |
| `TIMEOUT_AS_PASS` | ningún timeout cuenta como pasada o cobertura | bloqueante | auditar los resultados del lote contra los presupuestos declarados |

## PDR-004 — Naturalización de skills y Modo Asesor

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Ninguna skill opera sin naturalización: probación en sandbox, enmienda del Arquitecto, validación adversarial, actualización de DFD y contratos, integración. Sin enmienda validada y firmada solo puede operar en Modo Asesor: genera informes, no ejecuta código.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `ABSORPTION_GATE_BYPASS` | ninguna ejecución de skill ocurre sin pasar el gate de absorción (Enmienda ADR-011 por F03: incluye MCP — un MCP que provee capacidad es una skill a efectos de gobierno; contratarlo para esquivar el gate es el mismo defecto.) | bloqueante | revisar el registro de ejecuciones contra los eventos del gate |
| `ADVISORY_EXECUTED` | ninguna skill asesora produce efectos sobre código o flujos | bloqueante | verificar que los outputs del Modo Asesor sean solo informes |
| `AMENDMENT_UNSIGNED` | ninguna skill activa carece de enmienda firmada | bloqueante | contrastar las skills activas contra el registro de enmiendas firmadas |
| `SKILL_ON_PROBATION_WRITE` | ninguna skill en probación escribe en el núcleo ni en sus almacenes | bloqueante | auditar los escritores del núcleo contra la lista de skills en probación |

## PDR-005 — Auto-mejora, Modo Build y README dinámico

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Dos modos declarados: Operación y Build. En Modo Build el orden es documentos-contratos-código. El README es dinámico: un agente dedicado lo regenera tras cada cambio estructural con referencias cruzadas a los documentos que autorizan cada pieza.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `BUILD_ORDER_VIOLATION` | en Modo Build ningún código cambia antes que documentos y contratos | bloqueante | ordenar los eventos del ciclo de build y verificar la secuencia |
| `MODE_UNDECLARED` | ningún ciclo opera sin modo declarado | bloqueante | verificar la declaración de modo en la evidencia del ciclo |
| `README_DRIFT` | el README refleja los símbolos y características reales del sistema | advertencia | regenerar el README y comparar contra el vigente |

## PDR-006 — Puntos de revisión humana

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** El humano interviene en puntos declarados, no en todas las dudas: enmiendas constitucionales, conflictos RC-decisión, disputas adversariales no resueltas y deudas bloqueantes/waivers. Un punto humano esquivado o resuelto por un agente es defecto bloqueante.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `AGENT_FOR_HUMAN` | ningún agente firma en nombre del humano | bloqueante | verificar la identidad del firmante contra el registro de humanos |
| `HUMAN_GATE_SKIPPED` | ningún punto de revisión humana se resuelve sin intervención registrada | bloqueante | contrastar los puntos obligatorios del ciclo contra las intervenciones firmadas |
| `UNDECLARED_HUMAN_POINT` | ningún punto de decisión humana opera fuera del PDR | bloqueante | revisar los puntos de pausa del flujo contra la lista declarada |

## PDR-007 — Presupuesto, timeouts y deuda declarada

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Cada ciclo arranca con presupuesto declarado (tokens, tiempo, cola humana). La deuda es instrumento formal con código, dueño, remediación, plazo y firma; vencida sin remediar, bloquea. El waiver existe solo firmado por el humano, con alcance y caducidad.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `BUDGET_EXCEEDED` | ningún ciclo consume más que su presupuesto declarado | bloqueante | comparar el consumo registrado contra el presupuesto del ciclo |
| `DEBT_EXPIRED_BLOCKING` | toda deuda vencida sin remediar bloquea el veredicto | bloqueante | cruzar los plazos de deudas contra el veredicto emitido |
| `DEBT_UNSIGNED` | toda deuda tiene dueño, remediación, plazo y firma | bloqueante | validar el registro de deudas contra los campos obligatorios |
| `WAIVER_UNSIGNED` | ningún waiver opera sin firma humana, alcance y caducidad | bloqueante | verificar los waivers activos contra el registro firmado |

## PDR-008 — Despliegue N1: registro inicial y arranque del gate de absorción

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** El registro inicial de skills y decisiones sobre el que opera el gate de absorción lo llena el Arquitecto Jefe en la fase N0 (acta de terreno firmada por el propietario) y se congela como línea base al entrar en N1: inventario de skills activas con su estado, registro de decisiones aceptadas y lista de MCP conectados. El gate se enciende solo contra esa línea base; toda adición posterior entra por enmienda (ADR-011), jamás por edición directa del registro. Sin acta de N0 firmada, N1 no arranca: gobernar sobre terreno desconocido está prohibido.

**Nota de enmienda.** Resuelve el hueco del mapa de despliegue (F06): TGD_04 exigía el gate en N1 sin declarar quién poblaban su entrada.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `N1_BASELINE_MISSING` | el gate de absorción solo opera sobre un registro inicial congelado y firmado | bloqueante | verificar el hash de la línea base de N0 contra el registro que lee el gate en N1 |

## PDR-009 — Tests del propio gate: efímeros, regenerados y con doble de prueba

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Los cotejos que el gate ejecuta sobre artefactos ajenos son código de producto con contrato y tests propios. Los tests del propio gate son efímeros: se regeneran en cada ciclo a partir de los criterios vigentes del SSoT (un criterio, un caso), corren, y su evidencia queda en D5 sin quedar en la suite permanente. El caso base del regreso lo pone el doble: una implementación de referencia en memoria contra la cual se compara el veredicto del gate real (GATE_NONDETERMINISTIC). El gate no se prueba a sí mismo en producción: se prueba contra su doble en el ciclo, y un gate cuyo veredicto difiera del doble es ROJO bloqueante aunque todos los artefactos ajenos estén conformes.

**Nota de enmienda.** Resuelve A01 de la auditoría externa: definir si el test es efímero o producto y cómo se prueba el probador.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `GATE_DOUBLE_MISMATCH` | el veredicto del gate coincide con el de su doble de referencia en memoria | bloqueante | correr gate y doble sobre el mismo estado y comparar veredictos, por ciclo |

## PDR-010 — SLA de revisión humana: 72 horas, escalado y decaimiento del flujo

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Toda entrada de D9 (cola de revisión humana) lleva un SLA de 72 horas. Vencido el plazo sin resolución del propietario: (1) el conflicto se marca escalado y se re-notifica; (2) el flujo que dependía de esa resolución decae a estado persistido y el resto del taller sigue operando con sus otros flujos — el sistema NO se congela entero; (3) el veredicto del ciclo afectado no puede ser VERDE mientras exista una entrada escalada ligada a él: el trabajo queda en PAUSA con deuda declarada, no en silencio. El fallback es de flujo, jamás de verdad: decaer no autoriza a nadie a resolver el conflicto en nombre del humano.

**Nota de enmienda.** Resuelve A03 de la auditoría externa: un solo conflicto sin respuesta no puede detener el taller completo.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `HUMAN_SLA_EXPIRED` | toda entrada de D9 vencida está escalada, notificada y decae solo su flujo | bloqueante | cruzar la fecha_ingreso + sla de D9 contra el estado del flujo dependiente y el registro de notificaciones |

## PDR-011 — Flujo de Impacto y Adaptación de cambios no documentados

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Cuando un cambio se sale de la documentación — el hash del código difiere de su contrato (CONTRACT_DRIFT) o el diff trae estructura que ningún documento vigente autoriza (CODE_AHEAD_OF_DOCS) — el camino es único y determinista. Paso 1 · PAUSA: el gate bloquea el commit y emite notificación de pausa al propietario (enmienda F14): nada se integra por atropello. Paso 2 · Blast radius: consulta determinista del grafo dependencies desde el SSoT — nodos afectados directos y transitivos del cambio; cada impacto se resuelve o se declara deuda (IMPACT_UNRESOLVED); nada se descubre tarde ni a mano. Paso 3 · Clasificación: si una enmienda vigente cubre el cambio, se aplica por transacción atómica citando el hash esperado; si no lo cubre, entra la rama de Adaptación. Paso 4 · Adaptación: P1 redacta la enmienda primero (la verdad se escribe antes que el código), la validación adversarial la discute, P3 regenera los contratos con el escáner AST, el código se reescribe contra el documento actualizado, P6 re-coteja y P8 firma. Paso 5 · Cierre: veredicto con acta que cita la evidencia; si el propietario rechaza, el cambio muere en estado deprecated con deuda declarada, jamás en silencio. Regla que cierra el circuito: ningún cambio se acomoda editando el SSoT a mano; la única puerta es la transacción atómica con hash esperado, y saltársela es el defecto IMPACT_FLOW_BYPASSED.

**Nota de enmienda.** Responde el requisito 4 de la consulta del propietario: el mecanismo cuando el cambio se sale de la documentación.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `IMPACT_FLOW_BYPASSED` | todo cambio no documentado entra por el flujo de Impacto y Adaptación, jamás por edición directa del SSoT (Ampliado por ADR-012/remediación v2: ninguna escritura en tablas gobernadas ocurre fuera de una transacción registrada: el guard TX_OWNER (disparadores) aborta el SQL directo — cotejo: prueba activa: INSERT directo en flows con FK válidas debe abortar con IMPACT_FLOW_BYPASSED (guard H02) y el hash de estado no mutar.) | bloqueante | contrastar los cambios aplicados (changesets) contra las enmiendas que los autorizan |

## PDR-040 — dbbff422 = hash de sandbox de F22-H (declaración de naturaleza)

**Estado:** accepted · **Fecha:** 2026-11-07 · **Dominio:** proceso

**Decisión.** El GSH dbbff422 citado en el informe de F22-H es el hash de estado de un SANDBOX de esa fase, no de la cadena publicada del taller: medición 0/512 apariciones en state_hash_before/state_hash_after del diario (F22-H, verificado por F22-M-02 con SELECT COUNT(*)). Queda declarado para que todo hash citado en informes declare su origen: cadena publicada o sandbox de fase.

## PDR-041 — jev_evaluations y broker_events: auditoría pura medida (0 lectores de gate)

**Estado:** accepted · **Fecha:** 2026-11-07 · **Dominio:** proceso

**Decisión.** Clasificación medida con CONNECTIONS_INDEX.json (F22-M-02 C09): jev_evaluations — lectores tgd_battery_f11d, tgd_generate_estado, tgd_generate_project_docs, tgd_jev_api (0 de gate); broker_events — lectores tgd_battery_f11c, tgd_battery_f11d, tgd_broker, tgd_generate_estado, tgd_generate_project_docs (0 de gate). AMBAS siguen como auditoría pura: no alimentan el gate. Pendiente decisión del Propietario (conectar a un check o aceptar como auditoría declarada) — tarea p2 registrada en la misma spec.

---

# Archivo: 03_Documentacion_Vistas/TGD_03_DFDs.md

# TGD — Diagramas de Flujo de Datos y Diccionario de Datos

> Vista generada automáticamente desde `tgd_core.db` (ADR-010). Las figuras .mermaid acompañan a este documento en `mermaid/` (junto a esta vista) y su render exitoso valida que cada fuente parsea y cierra.
>
> GLOBAL_STATE_HASH: `c5e8ed8dfe1b3f5328cc1af6e8e6e40c5d477a2e8f53b811267e462d7789d112` · 81 rutas activas en figuras · 81 rutas activas en diccionario · 46 átomos · 36 registros de almacén

## Nivel 0 — el taller y su contexto

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart TB
    D_STOCK[("Registro de granos y stock")]
    D_VENTAS[("Registro de tickets de venta")]
    E1(["Cliente"])
    E2(["Propietario"])
    E3(["Autoridad externa"])
    E4(["Ecosistema técnico"])
    P_BODEGA["Inventario (bodega)"]
    P_CAJA["Ventas (caja)"]
    TGD(["TGD (el taller)"])

    TGD -->|"actas · reportes de conflicto · deudas y waivers"| E2
    P_BODEGA -->|"actualizacion de stock"| D_STOCK
    E3 -->|"ancla con frescura"| TGD
    E4 -->|"artefactos capturados con hash"| TGD
    P_CAJA -->|"cobro del ticket"| D_VENTAS
    TGD -->|"contratos y grafo vía adaptadores"| E4
    TGD -->|"código + documentación deterministas"| E1
    E2 -->|"decisiones firmadas · enmiendas aprobadas"| TGD
    TGD -->|"raíz Merkle a anclar"| E3
    TGD -->|"rechazo con motivo exacto"| E1
    E1 -->|"requerimientos validados"| TGD

    classDef proc fill:#EFF6FF,stroke:#3B82F6,stroke-width:1.5px
    classDef store fill:#F0FDF4,stroke:#10B981,stroke-width:1.5px
    classDef ent fill:#FFF7ED,stroke:#F59E0B,stroke-width:1.5px
    class P_BODEGA,P_CAJA,TGD proc;
    class D_STOCK,D_VENTAS store;
    class E1,E2,E3,E4 ent;

```

### Nodos del nivel

| Elemento | Tipo | Nombre / regla que impone |
|---|---|---|
| D-STOCK | almacén | Registro de granos y stock — escritor: P-BODEGA |
| D-VENTAS | almacén | Registro de tickets de venta — escritor: P-CAJA |
| E1 | entidad externa | Entrega requerimientos solo en el formato estricto validado; lo que no valida se rechaza con motivo exacto (ADR-005) |
| E2 | entidad externa | Resuelve puntos humanos declarados; firma waivers y enmiendas constitucionales (PDR-006); escribe la resolución firmada en D9 (ADR-013) |
| E3 | entidad externa | Ancla raíces Merkle con frescura máxima; un ancla vencido no respalda nada (ADR-002) |
| E4 | entidad externa | Provee lenguajes y servicios; se accede solo por adaptadores con contrato (ADR-008) |
| P-BODEGA | proceso | Inventario (bodega) — proceso de inventario: registra entradas y consumos de granos en D-STOCK |
| P-CAJA | proceso | Ventas (caja) — proceso de cobro: registra el ticket de cada venta en D-VENTAS y consulta el saldo de D-STOCK |
| TGD | rol | El taller completo actuando como un proceso único frente al mundo: frontera del sistema en el nivel 0 (E1↔TGD, TGD↔E2/E3/E4). Declarado en el SSoT para retirar la whitelist hardcodeada del validador y del generador de vistas (pseudo-nodo, auditoría fase 4). |

### Flujos del nivel

| Flujo | Composición | Origen → destino |
|---|---|---|
| actas · reportes de conflicto · deudas y waivers | `acta + { reporte_conflicto } + { deuda } + { waiver }` | TGD → E2 |
| actualizacion de stock | `{ movimiento }` | P-BODEGA → D-STOCK |
| ancla con frescura | `ts_ancla + max_age` | E3 → TGD |
| artefactos capturados con hash | `{ artefacto }` | E4 → TGD |
| cobro del ticket | `{ ticket }` | P-CAJA → D-VENTAS |
| contratos y grafo vía adaptadores | `{ contrato_archivo } + { arista }` | TGD → E4 |
| código + documentación deterministas | `{ contrato_archivo } + { registro_decision } + { entrada_evidencia } + raiz_firmada` | TGD → E1 |
| decisiones firmadas · enmiendas aprobadas | `decision_humana + firma_humana + { registro_decision · estado_registro = accepted }` | E2 → TGD |
| raíz Merkle a anclar | `sha256_hex + firma_ed25519 + key_id` | TGD → E3 |
| rechazo con motivo exacto | `codigo_defecto + regla + cita_localizable` | TGD → E1 |
| requerimientos validados | `{ regla }` | E1 → TGD |

## Nivel 1 — procesos cardinales y almacenes estructurales

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart TB
    D1[("Tríada documental")]
    D2[("Requerimientos canónicos y matriz de cobertura")]
    D3[("Almacén de contratos")]
    D4[("Cachés de contexto (C1 tabla · C2 herramientas · C3 testeo)")]
    D5[("Evidencia append-only (JSONL · Merkle)")]
    D6[("Registro de veredictos y deudas")]
    D7[("Grafo de impacto (nodos · aristas tipadas)")]
    D8[("Índice SQLite de la evidencia (WAL · Repository)")]
    E1(["Cliente"])
    E2(["Propietario"])
    E3(["Autoridad externa"])
    P1["Gobierno documental"]
    P2["Motor de compatibilidad"]
    P3["Contratos y sincronización"]
    P4["Flujo de subagentes"]
    P5["Evidencia y anclaje"]
    P6["Gate determinista"]
    P7["Publicación y acta"]
    P8["Juez independiente"]
    P9["Generador de README"]

    P2 -->|"RC + conflictos"| D2
    D2 -->|"RC cubiertos o cubribles"| P1
    P7 -->|"acta + README"| E2
    P8 -->|"acta firmada por el juez"| D6
    P6 -->|"acta sin firmar"| P8
    E3 -->|"ancla con frescura"| P5
    D1 -->|"autorizan"| P3
    P4 -->|"cambios de código + contexto"| P6
    P4 -->|"claims + artefactos"| P5
    P5 -->|"claims al acta"| P7
    D8 -->|"consulta del índice"| P6
    D4 -->|"contexto del predecesor"| P4
    D3 -->|"contrato vigente"| P4
    P3 -->|"contratos nuevos o sincronizados"| D3
    D1 -->|"criterios a cotejar"| P6
    D6 -->|"deudas"| P7
    E1 -->|"docs externos"| P2
    P1 -->|"enmiendas → documentos vigentes"| D1
    P7 -->|"entrega"| E1
    P3 -->|"estructura al grafo"| D7
    P5 -->|"evidencia firmada"| D5
    D7 -->|"grafo sincronizado"| P4
    P5 -->|"hashes a indexar"| D8
    D7 -->|"impacto a invalidar"| P4
    P6 -->|"notificación de pausa"| E2
    P5 -->|"raíz a anclar"| E3
    P9 -->|"readme_regenerado → acta"| P7
    P2 -->|"reportes de conflicto"| E2
    E2 -->|"resolución firmada"| P2
    D5 -->|"respaldo"| P6
    D3 -->|"símbolos y características"| P9
    P6 -->|"veredicto VERDE·ROJO·PAUSA"| D6

    classDef proc fill:#EFF6FF,stroke:#3B82F6,stroke-width:1.5px
    classDef store fill:#F0FDF4,stroke:#10B981,stroke-width:1.5px
    classDef ent fill:#FFF7ED,stroke:#F59E0B,stroke-width:1.5px
    class P1,P2,P3,P4,P5,P6,P7,P8,P9 proc;
    class D1,D2,D3,D4,D5,D6,D7,D8 store;
    class E1,E2,E3 ent;

```

### Nodos del nivel

| Elemento | Tipo | Nombre / regla que impone |
|---|---|---|
| D1 | almacén | Tríada documental — escritor: P1 |
| D2 | almacén | Requerimientos canónicos y matriz de cobertura — escritor: P2 |
| D3 | almacén | Almacén de contratos — escritor: P3 |
| D4 | almacén | Cachés de contexto (C1 tabla · C2 herramientas · C3 testeo) — escritor: P4 |
| D5 | almacén | Evidencia append-only (JSONL · Merkle) — escritor: P5 |
| D6 | almacén | Registro de veredictos y deudas — escritor: P6.3 |
| D7 | almacén | Grafo de impacto (nodos · aristas tipadas) — escritor: P3 |
| D8 | almacén | Índice SQLite de la evidencia (WAL · Repository) — escritor: P5 |
| E1 | entidad externa | Entrega requerimientos solo en el formato estricto validado; lo que no valida se rechaza con motivo exacto (ADR-005) |
| E2 | entidad externa | Resuelve puntos humanos declarados; firma waivers y enmiendas constitucionales (PDR-006); escribe la resolución firmada en D9 (ADR-013) |
| E3 | entidad externa | Ancla raíces Merkle con frescura máxima; un ancla vencido no respalda nada (ADR-002) |
| P1 | proceso | Gobierno documental — Redacta y versiona la tríada; consume enmiendas aprobadas y produce documentos vigentes con identidad y firma |
| P2 | proceso | Motor de compatibilidad — Absorbe documentos externos del cliente y produce requerimientos canónicos con matriz de cobertura y cola de conflictos |
| P3 | proceso | Contratos y sincronización — Genera el contrato de cada archivo nuevo, sincroniza contratos tras cada cambio y proyecta la estructura al grafo D7 |
| P4 | proceso | Flujo de subagentes — Ejecuta el ciclo secuencial: buscar y depositar, absorber y ampliar, diseñar-ejecutar-revisar; produce cambios y contextos |
| P5 | proceso | Evidencia y anclaje — Colecta claims con artefactos, construye el árbol Merkle, firma y ancla; indexa los hashes en D8 y produce la prueba verificable |
| P6 | proceso | Gate determinista — Coteja todo contra los documentos vigentes; emite VERDE, ROJO o PAUSA; bloquea desvíos y ejecuciones no autorizadas |
| P7 | proceso | Publicación y acta — Cierra el ciclo con acta reconciliada, README regenerado y, en Modo Build, el empaquetado del propio taller |
| P8 | proceso | Juez independiente — Firma el acta del ciclo tras verificar que el veredicto del gate está respaldado por la evidencia citada |
| P9 | proceso | Generador de README — Recorre archivos y contratos, lee símbolos y características, los relaciona con la documentación fundacional y autogenera el README del proyecto tras cada cambio estructural |

### Flujos del nivel

| Flujo | Composición | Origen → destino |
|---|---|---|
| RC + conflictos | `{ rc } + { reporte_conflicto }` | P2 → D2 |
| RC cubiertos o cubribles | `{ cruce_cobertura · estado_cobertura = [ cubierto · cubrible ] }` | D2 → P1 |
| acta + README | `acta + readme_regenerado` | P7 → E2 |
| acta firmada por el juez | `acta` | P8 → D6 |
| acta sin firmar | `acta` | P6 → P8 |
| ancla con frescura | `ts_ancla + max_age` | E3 → P5 |
| autorizan | `{ ref_nivel1 }` | D1 → P3 |
| cambios de código + contexto | `diff + { entrada_contexto }` | P4 → P6 |
| claims + artefactos | `{ claim + artefacto + sha256_hex }` | P4 → P5 |
| claims al acta | `{ claim }` | P5 → P7 |
| consulta del índice | `{ indice_evidencia }` | D8 → P6 |
| contexto del predecesor | `{ entrada_contexto } + { entrada_herramientas }` | D4 → P4 |
| contrato vigente | `contrato_archivo + version` | D3 → P4 |
| contratos nuevos o sincronizados | `{ contrato_archivo }` | P3 → D3 |
| criterios a cotejar | `{ criterio_verificable }` | D1 → P6 |
| deudas | `{ deuda }` | D6 → P7 |
| docs externos | `documento_cliente` | E1 → P2 |
| enmiendas → documentos vigentes | `{ registro_decision · estado_registro = accepted }` | P1 → D1 |
| entrega | `{ contrato_archivo } + { registro_decision } + raiz_firmada` | P7 → E1 |
| estructura al grafo | `{ nodo } + { arista }` | P3 → D7 |
| evidencia firmada | `{ entrada_evidencia } + raiz_firmada` | P5 → D5 |
| grafo sincronizado | `sha256_hex + fecha_iso` | D7 → P4 |
| hashes a indexar | `{ indice_evidencia } + raiz_indizada` | P5 → D8 |
| impacto a invalidar | `{ arista · tipo_arista = afecta }` | D7 → P4 |
| notificación de pausa | `codigo_defecto + severidad + id_registro` | P6 → E2 |
| raíz a anclar | `sha256_hex + firma_ed25519 + key_id` | P5 → E3 |
| readme_regenerado → acta | `readme_regenerado` | P9 → P7 |
| reportes de conflicto | `{ reporte_conflicto }` | P2 → E2 |
| resolución firmada | `decision_humana + firma_humana` | E2 → P2 |
| respaldo | `{ entrada_evidencia }` | D5 → P6 |
| símbolos y características | `{ simbolo } + { conexion }` | D3 → P9 |
| veredicto VERDE·ROJO·PAUSA | `veredicto + { defecto }` | P6 → D6 |

## Nivel 2 — la aduana (P2) y el gate (P6), con el juez P8

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart TB
    D1[("Tríada documental")]
    D2[("Requerimientos canónicos y matriz de cobertura")]
    D3[("Almacén de contratos")]
    D5[("Evidencia append-only (JSONL · Merkle)")]
    D6[("Registro de veredictos y deudas")]
    D9[("Cola de revisión humana")]
    E1(["Cliente"])
    E2(["Propietario"])
    P1["Gobierno documental"]
    P2_1["Extracción"]
    P2_2["Canonización"]
    P2_3["Cruce de cobertura"]
    P4["Flujo de subagentes"]
    P6_1["Cotejo"]
    P6_2["Veredicto"]
    P6_3["Registro"]
    P8["Juez independiente"]

    P6_2 -->|"PAUSA: enmienda primero"| P1
    E1 -->|"PDF · normativa · política"| P2_1
    P2_3 -->|"RC a enmendar"| P1
    P2_2 -->|"RC obligatoriedad"| P2_3
    P8 -->|"acta firmada por el juez"| D6
    P6_3 -->|"acta sin firmar"| P8
    D9 -->|"cola humana"| E2
    P2_3 -->|"conflictos + opciones"| D9
    D3 -->|"contratos"| P6_1
    D3 -->|"contratos"| P2_3
    D1 -->|"criterios vigentes"| P6_1
    D1 -->|"decisiones vigentes"| P2_3
    P6_1 -->|"defectos con código"| P6_2
    D6 -->|"deudas + waivers"| P6_3
    P4 -->|"diff del ciclo"| P6_1
    P6_2 -->|"enmienda pendiente"| P1
    P2_3 -->|"matriz cubierto·cubrible·conflicto"| D2
    P6_2 -->|"notificación de pausa"| E2
    P2_1 -->|"reglas extraídas"| P2_2
    D9 -->|"resolución aplicada"| P2_3
    E2 -->|"resolución firmada"| D9
    D5 -->|"respaldo de claims"| P6_1
    P6_2 -->|"veredicto"| P6_3
    P6_3 -->|"veredicto VERDE·ROJO·PAUSA"| D6

    classDef proc fill:#EFF6FF,stroke:#3B82F6,stroke-width:1.5px
    classDef store fill:#F0FDF4,stroke:#10B981,stroke-width:1.5px
    classDef ent fill:#FFF7ED,stroke:#F59E0B,stroke-width:1.5px
    class P1,P2_1,P2_2,P2_3,P4,P6_1,P6_2,P6_3,P8 proc;
    class D1,D2,D3,D5,D6,D9 store;
    class E1,E2 ent;

```

### Nodos del nivel

| Elemento | Tipo | Nombre / regla que impone |
|---|---|---|
| D1 | almacén | Tríada documental — escritor: P1 |
| D2 | almacén | Requerimientos canónicos y matriz de cobertura — escritor: P2 |
| D3 | almacén | Almacén de contratos — escritor: P3 |
| D5 | almacén | Evidencia append-only (JSONL · Merkle) — escritor: P5 |
| D6 | almacén | Registro de veredictos y deudas — escritor: P6.3 |
| D9 | almacén | Cola de revisión humana — escritor: P2.3 |
| E1 | entidad externa | Entrega requerimientos solo en el formato estricto validado; lo que no valida se rechaza con motivo exacto (ADR-005) |
| E2 | entidad externa | Resuelve puntos humanos declarados; firma waivers y enmiendas constitucionales (PDR-006); escribe la resolución firmada en D9 (ADR-013) |
| P1 | proceso | Gobierno documental — Redacta y versiona la tríada; consume enmiendas aprobadas y produce documentos vigentes con identidad y firma |
| P2.1 | proceso | Extracción — Documento externo → reglas extraídas con cita localizable |
| P2.2 | proceso | Canonización — Reglas extraídas → requerimientos canónicos numerados con obligatoriedad |
| P2.3 | proceso | Cruce de cobertura — RC + tríada + contratos → matriz |
| P4 | proceso | Flujo de subagentes — Ejecuta el ciclo secuencial: buscar y depositar, absorber y ampliar, diseñar-ejecutar-revisar; produce cambios y contextos |
| P6.1 | proceso | Cotejo — Diff del ciclo + documentos vigentes + contratos → lista de defectos con código estable |
| P6.2 | proceso | Veredicto — Defectos + deudas + waivers firmados → VERDE, ROJO o PAUSA |
| P6.3 | proceso | Registro — Veredicto + evidencia del ciclo → acta con firma del juez y entrada en el registro de veredictos |
| P8 | proceso | Juez independiente — Firma el acta del ciclo tras verificar que el veredicto del gate está respaldado por la evidencia citada |

### Flujos del nivel

| Flujo | Composición | Origen → destino |
|---|---|---|
| PAUSA: enmienda primero | `codigo_defecto + { registro_decision · estado_registro = draft }` | P6.2 → P1 |
| PDF · normativa · política | `documento_cliente` | E1 → P2.1 |
| RC a enmendar | `{ rc · estado_cobertura = cubrible }` | P2.3 → P1 |
| RC obligatoriedad | `{ rc · grado_obligatoriedad }` | P2.2 → P2.3 |
| acta firmada por el juez | `acta` | P8 → D6 |
| acta sin firmar | `acta` | P6.3 → P8 |
| cola humana | `{ entrada_revision }` | D9 → E2 |
| conflictos + opciones | `{ reporte_conflicto · opcion_resolucion }` | P2.3 → D9 |
| contratos | `{ contrato_archivo }` | D3 → P2.3 · D3 → P6.1 |
| criterios vigentes | `{ criterio_verificable }` | D1 → P6.1 |
| decisiones vigentes | `{ registro_decision · estado_registro = accepted }` | D1 → P2.3 |
| defectos con código | `{ defecto }` | P6.1 → P6.2 |
| deudas + waivers | `{ deuda } + { waiver }` | D6 → P6.3 |
| diff del ciclo | `diff` | P4 → P6.1 |
| enmienda pendiente | `codigo_defecto + { registro_decision · estado_registro = draft }` | P6.2 → P1 |
| matriz cubierto·cubrible·conflicto | `{ cruce_cobertura }` | P2.3 → D2 |
| notificación de pausa | `codigo_defecto + severidad + id_registro` | P6.2 → E2 |
| reglas extraídas | `{ regla }` | P2.1 → P2.2 |
| resolución aplicada | `decision_humana + firma_humana` | D9 → P2.3 |
| resolución firmada | `decision_humana + firma_humana` | E2 → D9 |
| respaldo de claims | `{ entrada_evidencia }` | D5 → P6.1 |
| veredicto | `veredicto` | P6.2 → P6.3 |
| veredicto VERDE·ROJO·PAUSA | `veredicto + { defecto }` | P6.3 → D6 |

## Nivel 3 — el corazón del ciclo de agentes (P4.1–P4.3)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart TB
    C1[("C1 — tabla de contexto")]
    C2[("C2 — caché de herramientas")]
    C3[("C3 — caché de testeo")]
    P4_1["Constructor (Arquitecto)"]
    P4_2["Constructor ejecutor"]
    P4_3["Revisor adversarial"]
    P5["Evidencia y anclaje"]
    P6["Gate determinista"]
    P6_1["Cotejo"]
    d_modulos[("modulos")]
    d_multimedia_usb_fuentes[("fuentes_multimedia_usb")]
    entrada_del_ciclo(["entrada del ciclo"])
    p_modulos["modulos"]
    p_multimedia_usb_fuentes["fuentes_multimedia_usb"]

    p_multimedia_usb_fuentes -->|"F-MULTIMEDIA_USB-FUENTES"| d_multimedia_usb_fuentes
    p_modulos -->|"F-MULTIMEDIA_USB-modulos"| d_modulos
    P4_1 -->|"búsquedas + consulta exacta"| C1
    P4_2 -->|"cambios de código"| P6
    P4_3 -->|"claims + artefactos"| P5
    entrada_del_ciclo -->|"consigna"| P4_1
    C1 -->|"contexto absorbido"| P4_2
    P4_2 -->|"diagnósticos nuevos"| C2
    P4_2 -->|"diseño del test"| P4_3
    P4_3 -->|"objeciones + disenso"| P6_1
    C2 -->|"qué ya corrió"| P4_1
    P4_2 -->|"registra impacto del test"| C3
    C3 -->|"selección de qué re-ejecutar"| P4_2
    P6 -->|"veredicto del turno"| P4_1

    classDef proc fill:#EFF6FF,stroke:#3B82F6,stroke-width:1.5px
    classDef store fill:#F0FDF4,stroke:#10B981,stroke-width:1.5px
    classDef ent fill:#FFF7ED,stroke:#F59E0B,stroke-width:1.5px
    class P4_1,P4_2,P4_3,P5,P6,P6_1,p_modulos,p_multimedia_usb_fuentes proc;
    class C1,C2,C3,d_modulos,d_multimedia_usb_fuentes store;
    class entrada_del_ciclo ent;

```

### Nodos del nivel

| Elemento | Tipo | Nombre / regla que impone |
|---|---|---|
| C1 | almacén (partición de D4) | C1 — tabla de contexto |
| C2 | almacén (partición de D4) | C2 — caché de herramientas |
| C3 | almacén (partición de D4) | C3 — caché de testeo |
| P4.1 | proceso | Constructor (Arquitecto) — Ejecuta búsquedas y diagnósticos, deposita resultados con la consulta exacta; diseña el test y lo entrega al ejecutor |
| P4.2 | proceso | Constructor ejecutor — Lee la tabla de contexto, solo ejecuta lo genuinamente nuevo, corre el test diseñado y registra su impacto |
| P4.3 | proceso | Revisor adversarial — Absorbe el contexto acumulado, revisa la ejecución y el diseño, objeta con evidencia; su disenso se registra en el acta |
| P5 | proceso | Evidencia y anclaje — Colecta claims con artefactos, construye el árbol Merkle, firma y ancla; indexa los hashes en D8 y produce la prueba verificable |
| P6 | proceso | Gate determinista — Coteja todo contra los documentos vigentes; emite VERDE, ROJO o PAUSA; bloquea desvíos y ejecuciones no autorizadas |
| P6.1 | proceso | Cotejo — Diff del ciclo + documentos vigentes + contratos → lista de defectos con código estable |
| d_modulos | almacén | modulos — escritor: p_modulos |
| d_multimedia_usb_fuentes | almacén | fuentes_multimedia_usb — escritor: p_multimedia_usb_fuentes |
| entrada del ciclo | entidad externa | La consigna que abre el turno de P4.1 (PDR-001): frontera del ciclo de agentes en el nivel 3. Declarada en el SSoT para retirar la whitelist hardcodeada del validador (pseudo-nodo, auditoría fase 4). |
| p_modulos | proceso | modulos — proceso de ingesta de modulos |
| p_multimedia_usb_fuentes | proceso | fuentes_multimedia_usb — proceso de adquisición M1: ancla las fuentes del dominio multimedia_usb por sha256 |

### Flujos del nivel

| Flujo | Composición | Origen → destino |
|---|---|---|
| F-MULTIMEDIA_USB-FUENTES | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` | p_multimedia_usb_fuentes → d_multimedia_usb_fuentes |
| F-MULTIMEDIA_USB-modulos | `modulos_modulo + modulos_ciclo + modulos_estado` | p_modulos → d_modulos |
| búsquedas + consulta exacta | `{ entrada_contexto }` | P4.1 → D4/C1 |
| cambios de código | `diff` | P4.2 → P6 |
| claims + artefactos | `{ claim + artefacto + sha256_hex }` | P4.3 → P5 |
| consigna | `{ registro_decision } + { rc } + diff` | entrada del ciclo → P4.1 |
| contexto absorbido | `{ entrada_contexto }` | D4/C1 → P4.2 |
| diagnósticos nuevos | `{ entrada_herramientas }` | P4.2 → D4/C2 |
| diseño del test | `{ criterio_verificable }` | P4.2 → P4.3 |
| objeciones + disenso | `{ objecion }` | P4.3 → P6.1 |
| qué ya corrió | `{ clave_caché }` | D4/C2 → P4.1 |
| registra impacto del test | `{ entrada_testeo }` | P4.2 → D4/C3 |
| selección de qué re-ejecutar | `{ entrada_testeo · estado_test = [ probation · active ] }` | D4/C3 → P4.2 |
| veredicto del turno | `veredicto + { defecto }` | P6 → P4.1 |

## Diccionario de datos — elementos elementales (§7)

| Elemento | Formato o dominio | Regla que lo gobierna | Ref |
|---|---|---|---|
| `CAP:EXTRACTOR_CSV_STDLIB` | herramienta | extractor stdlib csv → CONTRACT_SCHEMA v1 · contratos 1/1 · neg CSV_DESCUADRE cazada · estado probación | ADR-071 |
| `CAP:EXTRACTOR_JSON_STDLIB` | herramienta | extractor stdlib json → CONTRACT_SCHEMA v1 · contratos 190/190 · neg JSON_MALFORMADO cazada · estado probación | ADR-071 |
| `CAP:EXTRACTOR_MARKDOWN_STDLIB` | herramienta | extractor stdlib markdown → CONTRACT_SCHEMA v1 · contratos 60/60 · neg MD_ENCODING cazada · estado probación | ADR-071 |
| `cita_localizable` | documento + página · sección · línea | la cita se resuelve contra el documento externo | ADR-005 |
| `claim` | enunciado + { artefacto } + firma_ed25519 | afirmación con respaldo verificable; sin evidencia es intención, no hecho | ADR-002 |
| `clave_caché` | id_entrada + consulta_exacta + fecha_iso | la clave re-obtiene la entrada de C2 (CACHE_KEY_AMBIGUOUS) | ADR-007 |
| `codigo_defecto` | MAYÚSCULAS_ESTABLES | código público e inmutable; declara severidad | ADR-006 |
| `consulta_exacta` | texto + hash de parámetros | la clave re-obtiene la entrada almacenada | ADR-007 |
| `decision_humana` | opción elegida + alcance + motivo | toda decisión humana es evento firmado | PDR-006 |
| `diff` | diferencia del ciclo + { ruta_archivo } | el gate coteja el diff contra los documentos vigentes | ADR-006 |
| `documento_cliente` | PDF · normativa · política | solo en el formato estricto validado; lo demás se rechaza | ADR-005 |
| `dominio` | [arquitectura · proceso · flujo de datos] | clase de la tríada a la que pertenece el registro | ADR-001 |
| `estado_cobertura` | [cubierto · cubrible · en_conflicto] | salida del cruce P2.3 | ADR-005 |
| `estado_registro` | [draft · accepted · superseded · retired] | alfabeto cerrado de cuatro estados | ADR-001 |
| `estado_test` | [probation · active · dormant · retired] | ciclo de vida declarado por test | PDR-003 |
| `fecha_iso` | AAAA-MM-DD | toda marca temporal de registro usa esta forma | ADR-001 |
| `firma_ed25519` | 64 bytes + key_id | criptográfica o no existe | ADR-002 |
| `firma_humana` | firma_ed25519 con clave del propietario | nadie firma en nombre del humano | PDR-006 |
| `grado_obligatoriedad` | [obligatorio · recomendado · informativo] | lo fija la fuente citada, no el sistema | ADR-005 |
| `id_nodo` | identificador estable del nodo | el nodo no cambia de identidad al cambiar de contenido | ADR-004 |
| `id_rc` | RC-nnn | único por documento externo; todo RC tiene cobertura clasificada | ADR-005 |
| `id_registro` | ADR-nnn · PDR-nnn | numeración monotónica sin huecos ni reuso | ADR-001 |
| `key_id` | identificador | resuelve a clave, rol y ventana de validez | ADR-002 |
| `max_age` | ventana de frescura declarada | un ancla vencido no respalda nada | ADR-002 |
| `modo_operacion` | [operacion · build] | todo ciclo declara su modo | PDR-005 |
| `modulos_ciclo` | texto | columna ciclo de la tabla de ingesta modulos del dominio multimedia_usb | ADR-T14-MULTIMEDIA_USB-001 |
| `modulos_estado` | texto | columna estado de la tabla de ingesta modulos del dominio multimedia_usb | ADR-T14-MULTIMEDIA_USB-001 |
| `modulos_modulo` | texto | columna modulo de la tabla de ingesta modulos del dominio multimedia_usb | ADR-T14-MULTIMEDIA_USB-001 |
| `movimiento` | sku ± gramos | todo movimiento de stock suma o resta sobre el saldo del sku | ADR-CAFE-01 |
| `multimedia_usb_fuente_clase` | markdown · csv · json · inline | clase de la fuente adquirida por M1 (dominio multimedia_usb) | ADR-T14-MULTIMEDIA_USB-001 |
| `multimedia_usb_fuente_sha256` | 64 hex (sha256) | ancla criptográfica de fuente adquirida por M1 (dominio multimedia_usb) | ADR-T14-MULTIMEDIA_USB-001 |
| `objecion` | hallazgo adversarial + evidencia | el disenso se registra en el acta, no se borra | PDR-002 |
| `opcion_resolucion` | alternativa + alcance + consecuencia | el conflicto viaja con opciones, jamás con decisión ya tomada | ADR-005 |
| `readme_regenerado` | salida del generador de README | se regenera tras cada cambio estructural; no se escribe a mano | PDR-005 |
| `ref_nivel1` | id_registro | toda autorización cita su documento del Nivel 1 | ADR-000 |
| `regla` | enunciado normativo + cita_localizable | toda regla extraída cita su origen exacto | ADR-005 |
| `rol_agente` | [constructor · hacker · auditor_dominio · auditor_ia · admin] | cinco roles adversariales con mandato propio | PDR-002 |
| `ruta_archivo` | ruta relativa al taller | lleva línea de cabecera con sus conexiones | ADR-003 |
| `severidad` | [bloqueante · advertencia] | solo la bloqueante impide la integración | ADR-006 |
| `sha256_hex` | 64 caracteres hexadecimales | se recalcula con el algoritmo público, no se declara | ADR-002 |
| `ticket` | TICKET-nnnn | todo cobro se registra como ticket con sku, cantidad y total | ADR-CAFE-01 |
| `tipo_arista` | [autoriza · implementa · valida · afecta · deriva] | aristas tipadas y cerradas; no hay aristas libres | ADR-004 |
| `tipo_nodo` | [documento · código · test · skill · rc] | cinco tipos cerrados de nodo del grafo | ADR-004 |
| `ts_ancla` | token RFC 3161 · etiqueta firmada | frescura dentro del max_age declarado | ADR-002 |
| `veredicto` | [VERDE · ROJO · PAUSA] | solo el gate lo emite, y es función pura de los almacenes | ADR-006 |
| `version` | entero monotónico por contrato | el contrato vigente es el de mayor versión | ADR-003 |

## Registros de almacén (§9)

| Almacén | Registro | Composición |
|---|---|---|
| D-STOCK | `GRANO-ETIOPIA-250G` | `movimiento = {resta: 40g, saldo: 1100g, motivo: consumo TICKET-0002}` |
| D-VENTAS | `TICKET-0001` | `ticket = {items: [capuchino x2, croissant x1], total: 12.50, metodo: efectivo}` |
| D-VENTAS | `TICKET-0002` | `ticket = {items: [latte x1, croissant x1], total: 9.25, metodo: tarjeta}` |
| D1 | `criterio_verificable` | `codigo_defecto + texto_del_criterio + cotejo_por_script` |
| D1 | `registro_decision` | `id_registro + fecha_iso + estado_registro + dominio + contexto + decision + { alternativa } + consecuencias + { criterio_verificable } + ( reemplaza_a ) + ( reemplazado_por )` |
| D2 | `cruce_cobertura` | `id_rc + ref_nivel1 + estado_cobertura + ( reporte_conflicto )` |
| D2 | `rc` | `id_rc + cita_localizable + grado_obligatoriedad` |
| D2 | `reporte_conflicto` | `id_rc + ubicacion_en_fuente + { opcion_resolucion }` |
| D3 | `conexion` | `ruta_destino + tipo_de_conexion` |
| D3 | `contrato_archivo` | `ruta_archivo + limite_tamano + limite_exports + { simbolo } + { conexion } + { ref_nivel1 } + version + ts_sincronizado` |
| D3 | `simbolo` | `nombre + tipo + ( firma )` |
| D4/C1 | `entrada_contexto` | `id_entrada + rol_agente + turno + consulta_exacta + resultado + fecha_iso` |
| D4/C2 | `entrada_herramientas` | `clave_caché + herramienta + { parametro } + salida + fecha_iso + bandera_obsoleta` |
| D4/C3 | `entrada_testeo` | `id_test + { archivo_afectado } + ultima_ejecucion_vigente + estado_test` |
| D5 | `ancla` | `ts_ancla + autoridad + max_age` |
| D5 | `artefacto` | `ruta_archivo + sha256_hex` |
| D5 | `entrada_evidencia` | `id_entrada + claim + { artefacto } + firma_ed25519 + fecha_iso + ( invalidacion )` |
| D5 | `raiz_firmada` | `sha256_hex + firma_ed25519 + key_id + ancla` |
| D6 | `acta` | `id_acta + ciclo + veredicto + { defecto } + { deuda } + { waiver } + raiz_firmada + { entrada_evidencia } + firma_juez + ( disenso )` |
| D6 | `defecto` | `codigo_defecto + severidad + evidencia` |
| D6 | `deuda` | `codigo_defecto + dueño + remediacion + plazo + firma` |
| D6 | `waiver` | `alcance + caducidad + firma_humana` |
| D7 | `arista` | `id_nodo_origen + id_nodo_destino + tipo_arista` |
| D7 | `nodo` | `id_nodo + tipo_nodo + ( ref_nivel1 ) + ( ruta_archivo ) + ( id_rc )` |
| D8 | `indice_evidencia` | `id_entrada + sha256_hex + fecha_iso + key_id + ( ruta_artefacto )` |
| D8 | `raiz_indizada` | `sha256_hex + ts_ancla + firma_ed25519` |
| D8 | `ruta_artefacto` | `ruta_archivo + sha256_hex + tipo_media` |
| D9 | `entrada_revision` | `id_rc + ubicacion_en_fuente + { opcion_resolucion } + fecha_ingreso + sla + estado_revision` |
| D9 | `estado_revision` | `[ pendiente · resuelto · escalado ]` |
| d_multimedia_usb_fuentes | `06207f6297e1ef5f27c76a125b35317f19a03fa6e95e19023b7492d49d9ee705` | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` |
| d_multimedia_usb_fuentes | `65c94a866b178be00fbb56c2ad4ed21484f5a5b418696fbc46f39ae7c9bc518e` | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` |
| d_multimedia_usb_fuentes | `7ce594086098ea86c58b1047ba1f09db05dde4f88933f925a001ca282e9468f3` | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` |
| d_multimedia_usb_fuentes | `9966f5933b0698220ccb84f63041f49ed868eb7493880635fe0619866ce303f7` | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` |
| d_multimedia_usb_fuentes | `d1736e060c0c8851208c1ad79309e61b754e7dc48350d080ab212755269a9ee7` | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` |
| d_multimedia_usb_fuentes | `db3ec25aadc44345dcbfd6001e2792f8cce9ca2f84ad0017f23647e7feab50d4` | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` |
| d_multimedia_usb_fuentes | `e670ba6d8ec74a5bc65c19037ae59338aa23a6cdf734c17a43e4f5259fcf93f7` | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` |

## Literales de dominio

`PAUSA`, `ROJO`, `VERDE`, `WHITELIST_ANTI_HARDCODEO`, `accepted`, `active`, `admin`, `advertencia`, `afecta`, `arquitectura`, `auditor_dominio`, `auditor_ia`, `autoriza`, `bloqueante`, `build`, `buscador_pull_puro_cs79`, `cierre_oleada_e_memoria`, `constructor`, `cubierto`, `cubrible`, `código`, `deriva`, `detector_sin_literal`, `documento`, `dormant`, `draft`, `en_conflicto`, `escalado`, `fix_compilador_disparador`, `fix_explica_arg`, `fix_pre_final`, `fixes_p23`, `fixes_p23_finales`, `flujo de datos`, `fuentes_multimedia_usb`, `hacker`, `implementa`, `informativo`, `migracion_v3_1_patron_id`, `migracion_v3_1_regularizada`, `modulos`, `new_j_reparado_p22`, `obligatorio`, `oleada_a_new_k_aplicada`, `oleada_c_cierre_reanclaje`, `oleadas_d_y_e_aplicadas`, `operacion`, `pendiente`, `probation`, `proceso`, `rc`, `recomendado`, `resuelto`, `retired`, `semilla_fail_closed_h1`, `skill`, `superseded`, `test`, `valida`

## Almacenes D1–D9

### D-STOCK — Registro de granos y stock

- Tecnología: sqlite-wal · Escritor primario: **P-BODEGA** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de inventario de la cafetería (carril A: toda fila entra por changespec con preflight)

### D-VENTAS — Registro de tickets de venta

- Tecnología: sqlite-wal · Escritor primario: **P-CAJA** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de tickets de la cafetería (carril A: toda fila entra por changespec con preflight)

### D1 — Tríada documental

- Tecnología: markdown+json · Escritor primario: **P1** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Documentos del Nivel 1 con identidad y firma. Escritor: P1, solo a través de una enmienda aceptada (LEVEL1_DIRECT_WRITE). Lectores: todos.

### D2 — Requerimientos canónicos y matriz de cobertura

- Tecnología: sqlite-wal · Escritor primario: **P2** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- RCs con cita localizable y matriz de cobertura. Ningún RC queda sin estado (CANON_REQ_UNMAPPED); todo conflicto produce reporte con opciones.

### D3 — Almacén de contratos

- Tecnología: sqlite-wal · Escritor primario: **P3** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Contratos por archivo con límites, símbolos, conexiones y refs al Nivel 1. El contrato refleja el archivo o es CONTRACT_DRIFT.

### D4 — Cachés de contexto (C1 tabla · C2 herramientas · C3 testeo)

- Tecnología: sqlite-wal · Escritor primario: **P4** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Tres particiones con escritor único por partición y lectura del sucesor. Invalidación nacida del grafo D7 (CACHE_STALE).

### D4/C1 — Tabla de contexto

- Tecnología: sqlite-wal · Escritor primario: **P4.1** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Resultados de búsqueda con la consulta exacta que los produjo. Escritor: quien busca.

### D4/C2 — Caché de herramientas

- Tecnología: sqlite-wal · Escritor primario: **P4.2** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Qué búsquedas y diagnósticos ya corrieron, con qué entradas y qué salida. Escritor: quien ejecuta diagnósticos nuevos.

### D4/C3 — Caché de testeo

- Tecnología: sqlite-wal · Escritor primario: **P4.2** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Qué archivos afecta cada test, incluida documentación. Escritor: quien ejecuta tests; la lee el selector del ciclo siguiente.

### D5 — Evidencia append-only (JSONL · Merkle)

- Tecnología: jsonl-merkle · Escritor primario: **P5** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Solo crece; invalidación quirúrgica con registro del motivo. Hoja: sha256 sobre bytes canonizados JCS. La evidencia primaria permanece JSONL por razones criptográficas. Fuente única de reconstrucción (enmienda F05): el índice D8 se recalcula completo desde este almacén; D5 es la verdad, D8 el índice.

### D6 — Registro de veredictos y deudas

- Tecnología: sqlite-wal · Escritor primario: **P6.3** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Actas que reconcilian claims, defectos, deudas y waivers del ciclo, con firma de un juez distinto del constructor y disenso registrado. (Enmienda F11: el acta incluye raiz_firmada + { entrada_evidencia }: cada veredicto cita la raíz Merkle de la evidencia que lo respalda; un acta sin respaldo citado es INDEX_AS_TRUTH.) (Enmienda ADR-013 por H08: D6 tiene dos escritores legítimos declarados — P6.3 primario para el registro del veredicto y P8 para el acta firmada; la tabla store_writers lleva el multiconjunto exacto writer-registro.)

### D7 — Grafo de impacto (nodos · aristas tipadas)

- Tecnología: sqlite-wal · Escritor primario: **P3** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Grafo de impacto semántico. GraphFlow es proyección consultable, jamás dueño (GRAPH_SYNC_STALE). Nodo aislado o ciclo no justificado: defecto.

### D8 — Índice SQLite de la evidencia (WAL · Repository)

- Tecnología: sqlite-wal · Escritor primario: **P5** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Indexa los hashes de D5 para que el cotejo no relea el JSONL completo. Nunca es fuente de verdad (INDEX_ROOT_MISMATCH, INDEX_AS_TRUTH). Regla ruta-hash para binarios. Esquema homologado con D5 (enmienda F05): todo índice D8 es reconstruible al 100% desde el JSONL primario entrada a entrada; los artefactos binarios siguen la misma regla ruta-hash (ruta_archivo + sha256_hex) en ambos almacenes, de modo que D8 no contiene ningún campo que D5 no pueda volver a producir.

### D9 — Cola de revisión humana

- Tecnología: sqlite-wal · Escritor primario: **P2.3** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Persiste los conflictos y objeciones que exigen decisión humana: cada entrada es un reporte_conflicto con opciones, fecha de ingreso, SLA y estado (pendiente, resuelto, escalado). Escritor único: P2.3 (y el gate para objeciones bloqueantes); la vacuna solo el propietario (PDR-006). Sin este almacén la revisión humana es una promesa en prosa; con él, HUMAN_REVIEW_PENDING y HUMAN_SLA_EXPIRED operan sobre filas contables.

### d_modulos — modulos

- Tecnología: sqlite · Escritor primario: **p_modulos** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de ingesta modulos (dominio multimedia_usb)

### d_multimedia_usb_fuentes — fuentes_multimedia_usb

- Tecnología: sqlite · Escritor primario: **p_multimedia_usb_fuentes** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de fuentes ancladas por M1 (dominio multimedia_usb): un registro por sha256

## Escritores declarados por almacén (ADR-013, H08)

| Almacén | Escritor | Registro | Motivo |
|---|---|---|---|
| D-STOCK | P-BODEGA | `*` | Escritor primario del movimiento de stock (CAFE_ESCRITOR_UNICO) |
| D-VENTAS | P-CAJA | `*` | Escritor primario del ticket de venta (CAFE_ESCRITOR_UNICO) |
| D1 | P1 | `*` | Escritor ÚNICO total de D1: régimen reforzado F08, sin segundas entradas (ADR-013) |
| D2 | P2 | `*` | Escritor primario: volcado RC + conflictos del motor de compatibilidad (N03/ADR-013) |
| D2 | P2.3 | `matriz_cobertura` | Matriz cubierto·cubrible·conflicto escrita por el cruce de cobertura (nivel 2) — escritor legítimo declarado (N03) |
| D3 | P3 | `*` | Escritor primario: contratos generados y sincronizados por AST |
| D4 | P4 | `*` | Escritor primario: cachés de contexto del flujo de subagentes |
| D4/C1 | P4.1 | `*` | Escritor primario: tabla de contexto (búsquedas + consulta exacta, nivel 3) |
| D4/C2 | P4.2 | `*` | Escritor primario: caché de herramientas (diagnósticos nuevos, nivel 3) |
| D4/C3 | P4.2 | `*` | Escritor primario: caché de testeo (registra impacto del test, nivel 3) |
| D5 | P5 | `*` | Escritor primario: evidencia append-only |
| D6 | P6 | `veredicto` | Nivel 1: flujo 'veredicto VERDE·ROJO·PAUSA' (P6 → D6) — escritor legítimo declarado (H08) |
| D6 | P6.3 | `*` | Escritor primario: registro del veredicto y deudas del ciclo (H08/ADR-013) |
| D6 | P8 | `acta` | Acta firmada por el juez (P8 → D6, niveles 1 y 2, corrección F07) — segundo escritor legítimo declarado (H08) |
| D7 | P3 | `*` | Escritor primario: grafo de impacto sincronizado |
| D8 | P5 | `*` | Escritor primario: índice SQLite de la evidencia (D5 -deriva-> D8) |
| D9 | E2 | `resolucion_firmada` | Resolución firmada del propietario (E2 → D9, corrección F12) — escritor legítimo declarado (N03) |
| D9 | P2.3 | `*` | Escritor primario: conflictos + opciones en la cola humana (N03/ADR-013) |
| d_modulos | p_modulos | `*` | escritor primario: ingesta de modulos por M1 (dominio multimedia_usb) |
| d_multimedia_usb_fuentes | p_multimedia_usb_fuentes | `*` | escritor primario: anclas de fuentes M1 (dominio multimedia_usb) |

## Fan-out de flujos por proceso (límite 8, H12)

| Proceso | Vecinos por flujos activos | Estado |
|---|---|---|
| P-BODEGA | 1 | dentro del límite |
| P-CAJA | 1 | dentro del límite |
| P1 | 4 | dentro del límite |
| P2 | 3 | dentro del límite |
| P2.1 | 2 | dentro del límite |
| P2.2 | 2 | dentro del límite |
| P2.3 | 6 | dentro del límite |
| P3 | 3 | dentro del límite |
| P4 | 6 | dentro del límite |
| P4.1 | 4 | dentro del límite |
| P4.2 | 5 | dentro del límite |
| P4.3 | 3 | dentro del límite |
| P5 | 6 | dentro del límite |
| P6 | 9 | EXCEDIDO (deuda DEUDA-H12 declarada) |
| P6.1 | 6 | dentro del límite |
| P6.2 | 4 | dentro del límite |
| P6.3 | 3 | dentro del límite |
| P7 | 5 | dentro del límite |
| P8 | 3 | dentro del límite |
| P9 | 2 | dentro del límite |
| p_modulos | 1 | dentro del límite |
| p_multimedia_usb_fuentes | 1 | dentro del límite |

## Reglas de integridad del diccionario

| Código | Criterio | Cotejo |
|---|---|---|
| `STORE_WRITER_UNDECLARED` | todo almacén declara escritor primario no nulo Y todo escritor real por flujos activos tiene fila en store_writers | chequeo 3 de tgd_dict_check.py y check H08 de tgd_validate.py: writers declarados vs writers por flujos |
| `DICT_ATOM_UNDEFINED` | todo token de composiciones de flujos activos está definido (elemento, registro o literal) | chequeo 2 de tgd_dict_check.py con el parser del motor |
| `DICT_DRIFT` | toda ruta activa del diccionario flows está dibujada en la figura de su nivel | chequeo 1 de tgd_dict_check.py a nivel de RUTA (multiconjunto exacto, H04/H05) |
| `DICT_FLOW_MISSING` | toda ruta (nivel, etiqueta, origen, destino) dibujada en figura tiene su entrada activa en el diccionario flows | chequeo 1 de tgd_dict_check.py a nivel de RUTA (multiconjunto exacto, H04/H05) |
| `FIGURE_LABEL_DUPLICATE` | ninguna ruta (nivel, etiqueta, origen, destino) aparece dos veces activa en figure_labels | chequeo 1 de tgd_dict_check.py: multiconjunto de rutas sin repeticiones (H04) |
| `FIGURE_ROUTE_MISSING` | toda entrada del diccionario de flujos tiene TODAS sus rutas dibujadas en la figura de su nivel | chequeo 1 de tgd_dict_check.py: diferencia de multiconjuntos flows - figure_labels vacía (H05) |
| `PROCESS_FANOUT_EXCEEDED` | ningún proceso supera 8 vecinos por flujos activos (límite del propio sistema: un proceso que necesita más de 8 vecinos son dos) | chequeo 4 de tgd_dict_check.py: contar vecinos únicos por proceso contra el límite |

---

# Archivo: 03_Documentacion_Vistas/TGD_07_SSoT_DB.md

# TGD — La Base SSoT: esquema y reglas (TGD 07)

> Este documento describe `tgd_core.db`, la fuente única de verdad del Taller 3.0. Se genera desde la propia base (ADR-010): el esquema se lee con PRAGMA, no se recuerda de memoria.
>
> GLOBAL_STATE_HASH: `c5e8ed8dfe1b3f5328cc1af6e8e6e40c5d477a2e8f53b811267e462d7789d112`

## El paradigma

Los documentos estáticos fracasaron como fuente de verdad: la tríada 2.0 declaró '65 etiquetas cotejadas, cero defectos' con 64 entradas en su diccionario, y ningún lector de PDF podía darse cuenta. En el Taller 3.0 la dirección se invierte: la base relacional es la verdad y los documentos son vistas regeneradas por script. La IA ya no mantiene la coherencia; el motor (DB + scripts) la produce y la exige.

## Reglas del SSoT (ADR-010)

1. **Nadie edita una vista** (`VIEW_EDITED_BY_HAND`): PDFs, Markdown y .mermaid se regeneran con `tgd_generate_views.py`.
2. **Lectura solo por Truth-MCP** (`VIEW_READ_FROM_PDF`): los agentes leen la DB, jamás los PDFs.
3. **Escritura solo por transacción atómica** (`tgd_apply_change.py`): o se hace todo, o no se hace nada; una FK rota aborta el conjunto completo.
4. **Hash de estado** (`STATE_OUTDATED`): todo guardado cita el `GLOBAL_STATE_HASH` que el agente vio; si la base cambió, el guardado se rechaza.
5. **Event sourcing** (`DELETE_PHYSICAL`): prohibido el DELETE físico en tablas gobernadas; los registros decaen a `deprecated`/`retired` con motivo en la fila.
6. **Blast radius determinista**: la tabla `dependencies` sabe exactamente qué se rompe si cambias un id; el flujo de Impacto y Adaptación (PDR-011) la consulta antes de tocar nada.
7. **WAL + Repository** (ADR-009/ADR-015): un escritor por sesión, muchos lectores. Los scripts de solo lectura (tgd_dict_check.py, tgd_manifest.py, tgd_contract_scan.py --verificar y el cotejo del validador) abren con `PRAGMA query_only`; los escritores designados abren sesión con token TX_OWNER `nonce:HMAC-SHA256`, y el guard total — 18 tablas × 3 disparadores — aborta el SQL directo con `IMPACT_FLOW_BYPASSED` (H02, NEW-01).
8. **Manifiesto firmado** (ADR-015): `STATE_MANIFEST.json` lleva firma HMAC-SHA256; el validador comprueba la firma ANTES de leer cualquier ancla y luego coteja hash de estado, sello `PRAGMA application_id`, inventario de disparadores, contratos del motor, vistas y diario de changesets. Adulterar la base sin re-firmar es ROJO (NEW-02).

## Esquema — tablas y columnas

### `audit_findings` — 372 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| finding_id | TEXT | PK |
| session_id | TEXT | — |
| fase | INTEGER | — |
| tipo | TEXT | — |
| objetivo | TEXT | — |
| hipotesis | TEXT | — |
| comando | TEXT | — |
| salida_hash | TEXT | — |
| resultado | TEXT | — |
| antes | TEXT | — |
| despues | TEXT | — |
| veredicto | TEXT | — |

### `audit_reasoning` — 133 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| razon_id | INTEGER | PK |
| finding_id | TEXT | — |
| paso | INTEGER | — |
| tipo_paso | TEXT | — |
| contenido | TEXT | — |
| referencia | TEXT | — |

### `audit_sessions` — 123 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| session_id | TEXT | PK |
| fase | INTEGER | — |
| rol_emisor | TEXT | — |
| agente_id | TEXT | — |
| ts_inicio | TEXT | — |
| ts_fin | TEXT | — |
| alcance | TEXT | — |
| veredicto | TEXT | — |
| gsh_al_cierre | TEXT | — |

### `broker_events` — 8 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| ts | TEXT | — |
| agente_id | TEXT | — |
| herramienta | TEXT | — |
| comando | TEXT | — |
| resultado | TEXT | — |
| code | TEXT | — |
| detalle | TEXT | — |
| token_hash | TEXT | — |
| ttl_s | INTEGER | — |
| snapshot_ruta | TEXT | — |
| latencia_ms | REAL | — |
| version_motor | TEXT | — |
| actor_tipo | TEXT | — |
| rol | TEXT | — |
| pasada | INTEGER | — |
| id_padre | INTEGER | — |

### `changeset_outcome` — 439 fila(s) al render de esta vista

denominador de telemetría Fase 8: una fila por changeset cerrado, con o sin consulta de memoria (ADR-019; diario del juez). Contador vivo recalculado en el instante del render (H09), no congelado en un estado anterior a la publicación.

### `changeset_spec` — 361 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| changeset_id | INTEGER | PK |
| spec_sha256 | TEXT | — |
| spec_json | TEXT | — |
| ts | TEXT | — |

### `changesets` — 521 fila(s) al render de esta vista

transacciones aplicadas y abortadas (diario). Contador vivo recalculado en el instante del render (H09), no congelado en un estado anterior a la publicación.

### `contracts` — 44 fila(s)

contratos por archivo generados por AST (ADR-003, F09)

| Columna | Tipo | Clave |
|---|---|---|
| ruta_archivo | TEXT | PK |
| limite_tamano | INTEGER | — |
| limite_exports | INTEGER | — |
| limite_fanout | INTEGER | — |
| simbolos | TEXT | — |
| conexiones | TEXT | — |
| refs_nivel1 | TEXT | — |
| version | INTEGER | — |
| hash_codigo | TEXT | — |
| generador | TEXT | — |
| ts_sincronizado | TEXT | — |

### `criteria` — 207 fila(s)

criterios verificables con código estable, por decisión

| Columna | Tipo | Clave |
|---|---|---|
| code | TEXT | PK |
| decision_id | TEXT | — |
| criterion | TEXT | — |
| severity | TEXT | — |
| cotejo | TEXT | — |

### `debts` — 45 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | TEXT | PK |
| hallazgo | TEXT | — |
| categoria | TEXT | — |
| motivo | TEXT | — |
| fecha | TEXT | — |
| plazo | TEXT | — |
| estado | TEXT | — |

### `decisions` — 82 fila(s)

Nivel 1 completo: ADRs y PDRs con plantilla canónica (ADR-001)

| Columna | Tipo | Clave |
|---|---|---|
| id | TEXT | PK |
| domain | TEXT | — |
| title | TEXT | — |
| estado | TEXT | — |
| fecha | TEXT | — |
| decision_txt | TEXT | — |
| nota_enmienda | TEXT | — |
| supersedes | TEXT | — |
| replaced_by | TEXT | — |
| proponente_id | TEXT | — |
| evaluador_id | TEXT | — |

### `defect_log` — 48552 fila(s) al render de esta vista

observaciones del juez (diario; crece con cada validación). Contador vivo recalculado en el instante del render (H09), no congelado en un estado anterior a la publicación.

### `deliverables` — 3 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| nombre | TEXT | — |
| sha256 | TEXT | — |
| gsh | TEXT | — |
| changeset_id | INTEGER | — |
| ts | TEXT | — |

### `dependencies` — 637 fila(s)

grafo de impacto: aristas tipadas autoriza/implementa/valida/afecta/deriva; decaen con estado/motivo (event sourcing, ADR-015), jamás DELETE físico

| Columna | Tipo | Clave |
|---|---|---|
| origen | TEXT | PK |
| destino | TEXT | PK |
| tipo_arista | TEXT | PK |
| estado | TEXT | — |
| motivo | TEXT | — |

### `domain_bindings` — 36 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| clave | TEXT | PK |
| valor | TEXT | — |
| tipo_valor | TEXT | — |
| descripcion | TEXT | — |
| ref_decision | TEXT | — |
| estado | TEXT | — |

### `domain_literals` — 59 fila(s)

alfabetos cerrados de literales de dominio

| Columna | Tipo | Clave |
|---|---|---|
| literal | TEXT | PK |
| fuente | TEXT | — |

### `elements` — 46 fila(s)

átomos del diccionario §7 (estado active/deprecated/retired)

| Columna | Tipo | Clave |
|---|---|---|
| id | TEXT | PK |
| formato_dominio | TEXT | — |
| regla | TEXT | — |
| ref_decision | TEXT | — |
| estado | TEXT | — |

### `entities` — 282 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | TEXT | PK |
| kind | TEXT | — |
| name | TEXT | — |
| descripcion | TEXT | — |
| hash_identidad | TEXT | — |
| ref_decision | TEXT | — |

### `figure_labels` — 88 fila(s)

etiquetas dibujadas en las figuras (el cotejo contra flows caza DICT_FLOW_MISSING/DICT_DRIFT)

| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| nivel | INTEGER | — |
| etiqueta | TEXT | — |
| origen | TEXT | — |
| destino | TEXT | — |
| estado | TEXT | — |
| motivo | TEXT | — |

### `flows` — 88 fila(s)

entradas del diccionario por nivel (etiqueta + composición + ruta)

| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| nivel | INTEGER | — |
| etiqueta | TEXT | — |
| composicion | TEXT | — |
| origen | TEXT | — |
| destino | TEXT | — |
| estado | TEXT | — |
| motivo | TEXT | — |

### `graph_derivations` — 15 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| changeset_id | INTEGER | — |
| regla | TEXT | — |
| nodos | INTEGER | — |
| aristas | INTEGER | — |
| detalle | TEXT | — |
| ts | TEXT | — |

### `impact_analyses` — 7347 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| changeset_id | INTEGER | — |
| rol | TEXT | — |
| nodo | TEXT | — |
| via | TEXT | — |
| ts | TEXT | — |

### `jev_evaluations` — 13 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| ts | TEXT | — |
| agente_id | TEXT | — |
| spec_sha256 | TEXT | — |
| veredicto | TEXT | — |
| score | REAL | — |
| banda | TEXT | — |
| modelo | TEXT | — |
| estado_jev | TEXT | — |
| detalle | TEXT | — |
| latencia_ms | REAL | — |
| version_motor | TEXT | — |
| evaluado_id | TEXT | — |

### `pattern_absorptions` — 1 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| absorcion_id | TEXT | — |
| proyecto_origen_id | TEXT | — |
| changeset_absorcion | INTEGER | — |
| estado | TEXT | — |
| patrones_heredados | INTEGER | — |
| patrones_aceptados | INTEGER | — |
| patrones_rechazados | INTEGER | — |
| ops_dominio_verificadas | INTEGER | — |
| changeset_cierre | INTEGER | — |

### `pattern_proposals` — 18 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| proposal | TEXT | — |
| estado | TEXT | — |
| changeset_origen | INTEGER | — |
| motivo_rechazo | TEXT | — |
| scope | TEXT | — |
| proyecto_id | TEXT | — |

### `preflight_rejects` — 128 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| ts | TEXT | — |
| agente_id | TEXT | — |
| code | TEXT | — |
| detalle | TEXT | — |
| origen | TEXT | — |
| ruta_spec | TEXT | — |
| spec_original | TEXT | — |
| spec_sha256 | TEXT | — |
| latencia_ms | REAL | — |
| version_motor | TEXT | — |

### `processes` — 22 fila(s)

procesos del DFD por nivel (P1–P9, P2.x, P6.x, P4.x)

| Columna | Tipo | Clave |
|---|---|---|
| id | TEXT | PK |
| parent_id | TEXT | — |
| level | INTEGER | — |
| name | TEXT | — |
| description | TEXT | — |
| rol | TEXT | — |

### `ssot_meta` — 68 fila(s)

metadatos del SSoT (versión, hash global publicado, fundación)

| Columna | Tipo | Clave |
|---|---|---|
| key | TEXT | PK |
| value | TEXT | — |

### `store_records` — 36 fila(s)

registros de almacén §9 con su composición gramatical

| Columna | Tipo | Clave |
|---|---|---|
| store_id | TEXT | PK |
| registro | TEXT | PK |
| composicion | TEXT | — |

### `store_writers` — 20 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| store_id | TEXT | PK |
| writer | TEXT | PK |
| registro | TEXT | PK |
| motivo | TEXT | — |

### `stores` — 16 fila(s)

almacenes D1–D9 y particiones de D4, con escritor único

| Columna | Tipo | Clave |
|---|---|---|
| id | TEXT | PK |
| name | TEXT | — |
| writer | TEXT | — |
| tech | TEXT | — |
| description | TEXT | — |

### `system_pattern_usage` — 20 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| patron_id | TEXT | — |
| changeset_id | INTEGER | — |
| proyecto_id | TEXT | — |
| memoria_generacion | INTEGER | — |
| n_ops | INTEGER | — |
| veredicto_final | TEXT | — |
| version_motor | TEXT | — |
| ultimo_uso | TEXT | — |
| estado | TEXT | — |
| created_at | TEXT | — |
| updated_at | TEXT | — |

### `system_patterns` — 42 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| categoria | TEXT | — |
| tipo | TEXT | — |
| disparador | TEXT | — |
| antipatron | TEXT | — |
| solucion | TEXT | — |
| origen | TEXT | — |
| confianza | REAL | — |
| frecuencia | INTEGER | — |
| estado | TEXT | — |
| patron_id | TEXT | — |
| severidad | TEXT | — |
| fuente_verificada | TEXT | — |
| pattern_type | TEXT | — |
| operation_type | TEXT | — |
| canonical_shape | TEXT | — |
| semantic_rules | TEXT | — |
| hash_codigo | TEXT | — |
| success_count | INTEGER | — |
| first_seen_cs | INTEGER | — |
| last_success_cs | INTEGER | — |
| scope | TEXT | — |
| proyecto_id | TEXT | — |
| requiere_revalidacion | INTEGER | — |

### `tasks` — 250 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | TEXT | PK |
| fase | TEXT | — |
| objetivo | TEXT | — |
| estado | TEXT | — |
| prioridad | INTEGER | — |
| changeset_id | INTEGER | — |
| criterio_completitud | TEXT | — |
| evidencia | TEXT | — |
| motivo_salto | TEXT | — |
| reservada_a | TEXT | — |

### `views` — 16 fila(s) al render de esta vista

publicaciones de vistas por ruta canónica. Contador vivo recalculado en el instante del render (H09), no congelado en un estado anterior a la publicación.

## Diagrama entidad-relación

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
erDiagram
  audit_findings {
    string finding_id PK
    string session_id
    int fase
    string tipo
    string objetivo
    string hipotesis
    string comando
    string salida_hash
    string resultado
    string antes
    string despues
    string veredicto
  }
  audit_reasoning {
    int razon_id PK
    string finding_id
    int paso
    string tipo_paso
    string contenido
    string referencia
  }
  audit_sessions {
    string session_id PK
    int fase
    string rol_emisor
    string agente_id
    string ts_inicio
    string ts_fin
    string alcance
    string veredicto
    string gsh_al_cierre
  }
  broker_events {
    int id PK
    string ts
    string agente_id
    string herramienta
    string comando
    string resultado
    string code
    string detalle
    string token_hash
    int ttl_s
    string snapshot_ruta
    string latencia_ms
    string version_motor
    string actor_tipo
    string rol
    int pasada
    int id_padre
  }
  changeset_outcome {
    int id PK
    int changeset_id
    string proyecto_id
    int memoria_generacion
    int n_ops
    int n_usos
    string veredicto_final
    string version_motor
    string ts
  }
  changeset_spec {
    int changeset_id PK
    string spec_sha256
    string spec_json
    string ts
  }
  changesets {
    int id PK
    string ts
    string motivo
    string state_hash_before
    string state_hash_after
    int cambios
    string estado
    string agente_id
  }
  contracts {
    string ruta_archivo PK
    int limite_tamano
    int limite_exports
    int limite_fanout
    string simbolos
    string conexiones
    string refs_nivel1
    int version
    string hash_codigo
    string generador
    string ts_sincronizado
  }
  criteria {
    string code PK
    string decision_id
    string criterion
    string severity
    string cotejo
  }
  debts {
    string id PK
    string hallazgo
    string categoria
    string motivo
    string fecha
    string plazo
    string estado
  }
  decisions {
    string id PK
    string domain
    string title
    string estado
    string fecha
    string decision_txt
    string nota_enmienda
    string supersedes
    string replaced_by
    string proponente_id
    string evaluador_id
  }
  defect_log {
    int id PK
    string ts
    string fallo_id
    string code
    string detalle
    string estado
  }
  deliverables {
    int id PK
    string nombre
    string sha256
    string gsh
    int changeset_id
    string ts
  }
  dependencies {
    string origen PK
    string destino PK
    string tipo_arista PK
    string estado
    string motivo
  }
  domain_bindings {
    string clave PK
    string valor
    string tipo_valor
    string descripcion
    string ref_decision
    string estado
  }
  domain_literals {
    string literal PK
    string fuente
  }
  elements {
    string id PK
    string formato_dominio
    string regla
    string ref_decision
    string estado
  }
  entities {
    string id PK
    string kind
    string name
    string descripcion
    string hash_identidad
    string ref_decision
  }
  figure_labels {
    int id PK
    int nivel
    string etiqueta
    string origen
    string destino
    string estado
    string motivo
  }
  flows {
    int id PK
    int nivel
    string etiqueta
    string composicion
    string origen
    string destino
    string estado
    string motivo
  }
  graph_derivations {
    int id PK
    int changeset_id
    string regla
    int nodos
    int aristas
    string detalle
    string ts
  }
  impact_analyses {
    int id PK
    int changeset_id
    string rol
    string nodo
    string via
    string ts
  }
  jev_evaluations {
    int id PK
    string ts
    string agente_id
    string spec_sha256
    string veredicto
    string score
    string banda
    string modelo
    string estado_jev
    string detalle
    string latencia_ms
    string version_motor
    string evaluado_id
  }
  pattern_absorptions {
    int id PK
    string absorcion_id
    string proyecto_origen_id
    int changeset_absorcion
    string estado
    int patrones_heredados
    int patrones_aceptados
    int patrones_rechazados
    int ops_dominio_verificadas
    int changeset_cierre
  }
  pattern_proposals {
    int id PK
    string proposal
    string estado
    int changeset_origen
    string motivo_rechazo
    string scope
    string proyecto_id
  }
  preflight_rejects {
    int id PK
    string ts
    string agente_id
    string code
    string detalle
    string origen
    string ruta_spec
    string spec_original
    string spec_sha256
    string latencia_ms
    string version_motor
  }
  processes {
    string id PK
    string parent_id
    int level
    string name
    string description
    string rol
  }
  ssot_meta {
    string key PK
    string value
  }
  store_records {
    string store_id PK
    string registro PK
    string composicion
  }
  store_writers {
    string store_id PK
    string writer PK
    string registro PK
    string motivo
  }
  stores {
    string id PK
    string name
    string writer
    string tech
    string description
  }
  system_pattern_usage {
    int id PK
    string patron_id
    int changeset_id
    string proyecto_id
    int memoria_generacion
    int n_ops
    string veredicto_final
    string version_motor
    string ultimo_uso
    string estado
    string created_at
    string updated_at
  }
  system_patterns {
    int id PK
    string categoria
    string tipo
    string disparador
    string antipatron
    string solucion
    string origen
    string confianza
    int frecuencia
    string estado
    string patron_id
    string severidad
    string fuente_verificada
    string pattern_type
    string operation_type
    string canonical_shape
    string semantic_rules
    string hash_codigo
    int success_count
    int first_seen_cs
    int last_success_cs
    string scope
    string proyecto_id
    int requiere_revalidacion
  }
  tasks {
    string id PK
    string fase
    string objetivo
    string estado
    int prioridad
    int changeset_id
    string criterio_completitud
    string evidencia
    string motivo_salto
    string reservada_a
  }
  views {
    int id PK
    string ruta
    string sha256
    string ts
  }

  audit_sessions ||--o{ audit_findings : "session_id -> session_id"
  audit_findings ||--o{ audit_reasoning : "finding_id -> finding_id"
  broker_events ||--o{ broker_events : "id_padre -> id"
  changesets ||--o{ changeset_spec : "changeset_id -> id"
  decisions ||--o{ criteria : "decision_id -> id"
  decisions ||--o{ domain_bindings : "ref_decision -> id"
  decisions ||--o{ elements : "ref_decision -> id"
  decisions ||--o{ entities : "ref_decision -> id"
  processes ||--o{ processes : "parent_id -> id"
  stores ||--o{ store_records : "store_id -> id"
  stores ||--o{ store_writers : "store_id -> id"
  processes ||--o{ stores : "writer -> id"

```

## Grafo de dependencias (blast radius)

| Origen | Destino | Arista | Estado |
|---|---|---|---|
| ADR-000 | CRIT:DOCS_MISSING | deriva | active |
| ADR-000 | CRIT:HIERARCHY_VIOLATION | deriva | active |
| ADR-000 | CRIT:LEVEL1_DIRECT_WRITE | deriva | active |
| ADR-000 | D1 | autoriza | active |
| ADR-000 | tgd_seed_data.py | autoriza | active |
| ADR-001 | CRIT:NUMBERING_GAP | deriva | active |
| ADR-001 | CRIT:RECORD_SCHEMA_INVALID | deriva | active |
| ADR-001 | CRIT:STATE_UNKNOWN | deriva | active |
| ADR-001 | CRIT:SUPERSEDE_MISSING | deriva | active |
| ADR-001 | D1 | autoriza | active |
| ADR-001 | tgd_apply_change.py | autoriza | active |
| ADR-001 | tgd_common.py | autoriza | active |
| ADR-001 | tgd_generate_views.py | autoriza | active |
| ADR-001 | tgd_init.py | autoriza | active |
| ADR-001 | tgd_seed_data.py | autoriza | active |
| ADR-002 | CRIT:ANCHOR_STALE | deriva | active |
| ADR-002 | CRIT:BACKDATE_ATTEMPT | deriva | active |
| ADR-002 | CRIT:EMPTY_STORE | deriva | active |
| ADR-002 | CRIT:ROOT_MISMATCH | deriva | active |
| ADR-002 | CRIT:SIGNATURE_INVALID | deriva | active |
| ADR-002 | D5 | autoriza | active |
| ADR-002 | tgd_manifest.py | autoriza | active |
| ADR-003 | CRIT:CONTRACT_DRIFT | deriva | active |
| ADR-003 | CRIT:CONTRACT_FANOUT_EXCEEDED | deriva | active |
| ADR-003 | CRIT:CONTRACT_MISSING | deriva | active |
| ADR-003 | CRIT:FILE_TOO_LARGE | deriva | active |
| ADR-003 | CRIT:HEADER_LINE_MISSING | deriva | active |
| ADR-003 | D3 | autoriza | active |
| ADR-003 | tgd_common.py | autoriza | active |
| ADR-003 | tgd_contract_scan.py | autoriza | active |
| ADR-003 | tgd_contract_scan.py | implementa | deprecated — deprecada: Herencia agnóstica v11.1, corrección de forma: ídem — decae la 'implementa' de extremo no declarado; renace 'autoriza' con entity_upsert del scan madurado. |
| ADR-004 | CRIT:GRAPH_CYCLE | deriva | active |
| ADR-004 | CRIT:GRAPH_ORPHAN | deriva | active |
| ADR-004 | CRIT:GRAPH_SYNC_STALE | deriva | active |
| ADR-004 | CRIT:IMPACT_UNRESOLVED | deriva | active |
| ADR-004 | D7 | autoriza | active |
| ADR-004 | tgd_checks_v2.py | autoriza | active |
| ADR-005 | CRIT:CANON_REQ_UNMAPPED | deriva | active |
| ADR-005 | CRIT:HUMAN_REVIEW_PENDING | deriva | active |
| ADR-005 | CRIT:SOURCE_CITATION_MISSING | deriva | active |
| ADR-005 | D2 | autoriza | active |
| ADR-006 | CRIT:CODE_AHEAD_OF_DOCS | deriva | active |
| ADR-006 | CRIT:GATE_NONDETERMINISTIC | deriva | active |
| ADR-006 | CRIT:SKILL_UNAUTHORIZED | deriva | active |
| ADR-006 | P6 | autoriza | active |
| ADR-006 | tgd_apply_change.py | autoriza | active |
| ADR-007 | CRIT:CACHE_KEY_AMBIGUOUS | deriva | active |
| ADR-007 | CRIT:CACHE_STALE | deriva | active |
| ADR-007 | CRIT:CONTEXT_TABLE_MISSING | deriva | active |
| ADR-007 | CRIT:DOUBLE_WRITE | deriva | active |
| ADR-007 | CRIT:STORE_WRITER_UNDECLARED | deriva | active |
| ADR-007 | D4 | autoriza | active |
| ADR-008 | CRIT:ADAPTER_UNDECLARED | deriva | active |
| ADR-008 | CRIT:BUILD_MODE_SCOPE | deriva | active |
| ADR-008 | CRIT:CORE_LEAK | deriva | active |
| ADR-008 | E4 | autoriza | active |
| ADR-009 | ADR-002 | deriva | active |
| ADR-009 | ADR-004 | deriva | active |
| ADR-009 | ADR-006 | deriva | active |
| ADR-009 | ADR-007 | deriva | active |
| ADR-009 | CRIT:BINARY_ARTIFACT_UNHASHED | deriva | active |
| ADR-009 | CRIT:D8_RECONSTRUCTIBLE | deriva | active |
| ADR-009 | CRIT:INDEX_AS_TRUTH | deriva | active |
| ADR-009 | CRIT:INDEX_ROOT_MISMATCH | deriva | active |
| ADR-009 | CRIT:REPOSITORY_BYPASS | deriva | active |
| ADR-009 | CRIT:WAL_MODE_OFF | deriva | active |
| ADR-009 | D4 | deriva | active |
| ADR-009 | D6 | deriva | active |
| ADR-009 | D7 | deriva | active |
| ADR-009 | D8 | deriva | active |
| ADR-009 | tgd_init.py | autoriza | active |
| ADR-010 | ADR-000 | deriva | active |
| ADR-010 | ADR-001 | deriva | active |
| ADR-010 | ADR-009 | deriva | active |
| ADR-010 | CRIT:DELETE_PHYSICAL | deriva | active |
| ADR-010 | CRIT:DICT_ATOM_UNDEFINED | deriva | active |
| ADR-010 | CRIT:DICT_DRIFT | deriva | active |
| ADR-010 | CRIT:DICT_FLOW_MISSING | deriva | active |
| ADR-010 | CRIT:FIGURE_LABEL_DUPLICATE | deriva | active |
| ADR-010 | CRIT:FIGURE_ROUTE_MISSING | deriva | active |
| ADR-010 | CRIT:PREFLIGHT_EVIDENCE_COMPLETA | deriva | active |
| ADR-010 | CRIT:SSOT_META_STALE | deriva | active |
| ADR-010 | CRIT:STATE_OUTDATED | deriva | active |
| ADR-010 | CRIT:VIEW_EDITED_BY_HAND | deriva | active |
| ADR-010 | tgd_amend.py | autoriza | active |
| ADR-010 | tgd_apply_change.py | autoriza | active |
| ADR-010 | tgd_battery.py | autoriza | active |
| ADR-010 | tgd_battery_f10.py | autoriza | active |
| ADR-010 | tgd_battery_f11.py | autoriza | active |
| ADR-010 | tgd_battery_f11b.py | autoriza | active |
| ADR-010 | tgd_battery_f11c.py | autoriza | active |
| ADR-010 | tgd_battery_f11d.py | autoriza | active |
| ADR-010 | tgd_battery_f9.py | autoriza | active |
| ADR-010 | tgd_broker.py | autoriza | active |
| ADR-010 | tgd_checks_v2.py | autoriza | active |
| ADR-010 | tgd_common.py | autoriza | active |
| ADR-010 | tgd_connections_check.py | autoriza | active |
| ADR-010 | tgd_connections_index.py | autoriza | active |
| ADR-010 | tgd_dict_check.py | autoriza | active |
| ADR-010 | tgd_generate_project_docs.py | autoriza | active |
| ADR-010 | tgd_generate_project_docs.py | implementa | deprecated — deprecada: Herencia agnóstica v11.1, corrección de forma: la arista nació 'implementa' con extremo no declarado como entidad (H06 DEP_ENDPOINT_UNDECLARED, cazado por el juez en el changeset #147 — el diario enseña). Se decae y renace como 'autoriza' con el comando declarado como entidad lógica, el precedente canónico del taller (ADR-012 -autoriza-> tgd_validate.py). |
| ADR-010 | tgd_generate_views.py | autoriza | active |
| ADR-010 | tgd_init.py | autoriza | active |
| ADR-010 | tgd_manifest.py | autoriza | active |
| ADR-010 | tgd_microtest_f11.py | autoriza | active |
| ADR-010 | tgd_obs.py | autoriza | active |
| ADR-010 | tgd_package.py | autoriza | active |
| ADR-010 | tgd_preflight.py | autoriza | active |
| ADR-010 | tgd_restore.py | autoriza | active |
| ADR-010 | tgd_sanitize.py | autoriza | active |
| ADR-010 | tgd_seed_data.py | autoriza | active |
| ADR-010 | tgd_view_progreso.py | autoriza | active |
| ADR-010 | vistas | autoriza | active |
| ADR-011 | ADR-008 | deriva | active |
| ADR-011 | CRIT:MCP_UNAUTHORIZED | deriva | active |
| ADR-011 | CRIT:VIEW_READ_FROM_PDF | deriva | active |
| ADR-011 | D1 | autoriza | active |
| ADR-011 | P3 | autoriza | active |
| ADR-011 | PDR-004 | deriva | active |
| ADR-011 | tgd_battery_f11c.py | autoriza | active |
| ADR-011 | tgd_broker.py | autoriza | active |
| ADR-012 | ADR-010 | deriva | active |
| ADR-012 | CRIT:DEP_ENDPOINT_UNDECLARED | deriva | active |
| ADR-012 | CRIT:EVIDENCE_CURATION_BIAS | deriva | active |
| ADR-012 | CRIT:F12-VERDAD-ANTES-CODIGO | deriva | active |
| ADR-012 | CRIT:GATE_EDIT_REQUIRES_AMENDMENT | deriva | active |
| ADR-012 | PDR-002 | deriva | active |
| ADR-012 | PDR-011 | deriva | deprecated — deprecada: CICLO-PDR-011 (auditoría fase 3): PDR-011 es ANTERIOR a ADR-012 (sembrado en la remediación 1; ADR-012 nació en el changeset #16) y la arista ADR-012→PDR-011 introducida en #16 cerró el ciclo PDR-011↔ADR-012 del grafo de impacto. La derivación real ya declarada es PDR-011→ADR-012 (la enmienda retrospectiva documenta el flujo de impacto, no al revés); esta arista decae y el check H06 prohíbe ciclos desde ahora (GRAPH_ACYCLIC). |
| ADR-012 | tgd_amend.py | autoriza | active |
| ADR-012 | tgd_battery_f11b.py | autoriza | active |
| ADR-012 | tgd_battery_f11c.py | autoriza | active |
| ADR-012 | tgd_battery_f8.py | autoriza | active |
| ADR-012 | tgd_broker.py | autoriza | active |
| ADR-012 | tgd_checks_v2.py | autoriza | active |
| ADR-012 | tgd_common.py | autoriza | active |
| ADR-012 | tgd_dict_check.py | autoriza | active |
| ADR-012 | tgd_generate_views.py | autoriza | active |
| ADR-012 | tgd_sanitize.py | autoriza | active |
| ADR-012 | tgd_validate.py | autoriza | active |
| ADR-013 | ADR-007 | deriva | active |
| ADR-013 | CRIT:PROCESS_FANOUT_EXCEEDED | deriva | active |
| ADR-013 | D2 | autoriza | active |
| ADR-013 | D6 | autoriza | active |
| ADR-013 | D9 | autoriza | active |
| ADR-013 | tgd_checks_v2.py | autoriza | active |
| ADR-013 | tgd_sanitize.py | autoriza | active |
| ADR-014 | ADR-010 | deriva | active |
| ADR-014 | CRIT:F12-AUTHORIZER-DEFENSA-PROFUNDIDAD | deriva | active |
| ADR-014 | CRIT:F12-EVID-VIVAS-POR-NOMBRE | deriva | active |
| ADR-014 | CRIT:SCOPE_CREEP | deriva | active |
| ADR-014 | CRIT:SCOPE_LIMITS_DECLARED | deriva | active |
| ADR-014 | tgd_audit.py | autoriza | active |
| ADR-014 | tgd_generate_views.py | autoriza | active |
| ADR-015 | ADR-010 | deriva | active |
| ADR-015 | ADR-012 | deriva | active |
| ADR-015 | CRIT:AMNISTIA_ARITMETICA | deriva | active |
| ADR-015 | CRIT:APP_ID_UNSEALED | deriva | active |
| ADR-015 | CRIT:CHAIN_ID_GAP | deriva | active |
| ADR-015 | CRIT:DIARIO_ANCLA_ROTA | deriva | active |
| ADR-015 | CRIT:DIARY_FROM_READONLY_PASS | deriva | active |
| ADR-015 | CRIT:EVIDENCIA_ANCLA_ROTA | deriva | active |
| ADR-015 | CRIT:GOVERNED_TABLE_MISSING | deriva | active |
| ADR-015 | CRIT:INSTRUCCIONES_ANCLA | deriva | active |
| ADR-015 | CRIT:MANIFEST_SIGNATURE_INVALID | deriva | active |
| ADR-015 | CRIT:META_ANCLA_ROTA | deriva | active |
| ADR-015 | CRIT:PROTOCOLO_PUBLICACION | deriva | active |
| ADR-015 | CRIT:PUERTA_NO_CANONICA | deriva | active |
| ADR-015 | CRIT:STATE_CHANGED_MID_VALIDATION | deriva | active |
| ADR-015 | CRIT:TRIGGER_INVENTORY_MISMATCH | deriva | active |
| ADR-015 | CRIT:TX_TOKEN_FORGERY | deriva | active |
| ADR-015 | CRIT:VEREDICTO_ESTRUCTURADO_HERRAMIENTAS | deriva | active |
| ADR-015 | CRIT:VIEWS_ANCLA_ROTA | deriva | active |
| ADR-015 | CRIT:VIEW_PUBLICATION_BIJECTION | deriva | active |
| ADR-015 | CRIT:VIEW_UNPUBLISHED_FILE | deriva | active |
| ADR-015 | PDR-011 | deriva | active |
| ADR-015 | tgd_amend.py | autoriza | active |
| ADR-015 | tgd_broker.py | autoriza | active |
| ADR-015 | tgd_checks_v2.py | autoriza | active |
| ADR-015 | tgd_common.py | autoriza | active |
| ADR-015 | tgd_connections_check.py | autoriza | active |
| ADR-015 | tgd_connections_index.py | autoriza | active |
| ADR-015 | tgd_generate_views.py | autoriza | active |
| ADR-015 | tgd_manifest.py | autoriza | active |
| ADR-015 | tgd_obs.py | autoriza | active |
| ADR-015 | tgd_restore.py | autoriza | active |
| ADR-015 | tgd_sanitize.py | autoriza | active |
| ADR-015 | tgd_telemetry.py | autoriza | active |
| ADR-015 | tgd_view_progreso.py | autoriza | active |
| ADR-016 | ADR-010 | deriva | active |
| ADR-016 | ADR-014 | implementa | active |
| ADR-016 | CRIT:CORE_LIMPIO | deriva | active |
| ADR-016 | CRIT:ONBOARDING_AUTORIZADO | deriva | active |
| ADR-016 | tgd_evolve.py | autoriza | active |
| ADR-016 | tgd_sanitize.py | autoriza | active |
| ADR-017 | ADR-010 | deriva | active |
| ADR-017 | ADR-016 | implementa | active |
| ADR-017 | CRIT:DOMINIO_SIN_ANCLAR | deriva | active |
| ADR-017 | CRIT:F12-SCHEMA-MONOTONA | deriva | active |
| ADR-017 | CRIT:F13-SCHEMA-MONOTONA-CHECK36 | deriva | active |
| ADR-017 | CRIT:SCHEMA_FUTURE_REJECTED | deriva | active |
| ADR-017 | tgd_evolve.py | autoriza | active |
| ADR-017 | tgd_memory.py | autoriza | active |
| ADR-017 | tgd_memory_compiler.py | autoriza | active |
| ADR-018 | ADR-010 | deriva | active |
| ADR-018 | ADR-016 | implementa | active |
| ADR-018 | CRIT:BOVEDA_SIN_TOKENS_PROHIBIDOS | deriva | active |
| ADR-018 | CRIT:MEMORIA_ANCLA_ROTA | deriva | active |
| ADR-018 | CRIT:MEMORIA_NO_EJECUTA | deriva | active |
| ADR-018 | CRIT:PATTERN_ORIGEN_GOBERNADO | deriva | active |
| ADR-018 | CRIT:SIN LENGUAJE EN MEMORIA | deriva | active |
| ADR-018 | tgd_evolve.py | autoriza | active |
| ADR-018 | tgd_memory.py | autoriza | active |
| ADR-018 | tgd_memory_compiler.py | autoriza | active |
| ADR-018 | tgd_telemetry.py | autoriza | active |
| ADR-019 | ADR-010 | deriva | active |
| ADR-019 | ADR-016 | implementa | active |
| ADR-019 | ADR-018 | deriva | active |
| ADR-019 | CRIT:A8_D1_YA_SEMBRADA_JSON | deriva | active |
| ADR-019 | CRIT:A8_D2_EXPLICA_ACOTADO | deriva | active |
| ADR-019 | CRIT:BAYES_EN_COMPILACION | deriva | active |
| ADR-019 | CRIT:BOVEDA_SIN_TELEMETRIA_CRUDA | deriva | active |
| ADR-019 | CRIT:DENOMINADOR_COMPLETO | deriva | active |
| ADR-019 | CRIT:DUMP_NO_ES_USO | deriva | active |
| ADR-019 | CRIT:MEMORIA_QUERY_ONLY | deriva | active |
| ADR-019 | CRIT:SIN_AMNISTIAS_FASE8 | deriva | active |
| ADR-019 | CRIT:USAGE_DOUBLE_LOG | deriva | active |
| ADR-019 | CRIT:USAGE_VEREDICTO_JUEZ | deriva | active |
| ADR-019 | CRIT:USO_GOBERNADO_V4 | deriva | active |
| ADR-019 | tgd_battery_f8.py | autoriza | active |
| ADR-019 | tgd_telemetry.py | autoriza | active |
| ADR-020 | CRIT:USO_RETROACTIVO_CONVERGENTE | deriva | active |
| ADR-020 | D6 | autoriza | active |
| ADR-020 | P6.3 | autoriza | active |
| ADR-020 | tgd_battery_f9.py | autoriza | active |
| ADR-021 | CRIT:F12-JEV-GUARD-TOTAL | deriva | active |
| ADR-021 | CRIT:JEV_BANDA_UMBRAL | deriva | active |
| ADR-021 | CRIT:JEV_CUARENTENA_LIBERABLE | deriva | active |
| ADR-021 | CRIT:JEV_EJE_CRITERIOS | deriva | active |
| ADR-021 | CRIT:JEV_EVIDENCIA_COMPLETA | deriva | active |
| ADR-021 | CRIT:JEV_FAIL_OPEN_CAPA | deriva | active |
| ADR-021 | CRIT:JEV_PISO_DETERMINISTA | deriva | active |
| ADR-021 | tgd_audit.py | autoriza | active |
| ADR-021 | tgd_jev_api.py | autoriza | active |
| ADR-022 | ADR-014 | deriva | active |
| ADR-022 | CRIT:F13-HSM-TRIGGERS | deriva | active |
| ADR-023 | ADR-017 | deriva | active |
| ADR-023 | CRIT:F13-COBERTURA-COMPLETA | deriva | active |
| ADR-023 | CRIT:F13-TECHO-52K-NOTA | deriva | active |
| ADR-023 | D3 | autoriza | active |
| ADR-024 | ADR-021 | deriva | active |
| ADR-024 | CRIT:F13-CANAL-JSON | deriva | active |
| ADR-024 | CRIT:F13-GUARD-87 | deriva | active |
| ADR-024 | CRIT:F13-NACIMIENTO-EAGER | deriva | active |
| ADR-024 | CRIT:F13-NUCLEO-UNIVERSAL | deriva | active |
| ADR-024 | CRIT:F13-QUERY-EJECUTADA | deriva | active |
| ADR-024 | D1 | autoriza | active |
| ADR-024 | tgd_audit.py | autoriza | active |
| ADR-024 | tgd_contract_scan.py | autoriza | active |
| ADR-025 | ADR-014 | deriva | active |
| ADR-025 | ADR-022 | deriva | active |
| ADR-026 | CRIT:F15-GATE | deriva | active |
| ADR-026 | CRIT:F15-GUARD | deriva | active |
| ADR-026 | CRIT:F15-HONESTY | deriva | active |
| ADR-026 | D3 | deriva | active |
| ADR-026 | P6 | autoriza | active |
| ADR-026 | P8 | autoriza | active |
| ADR-026 | docs_f15.py | afecta | active |
| ADR-026 | docs_f15.py | autoriza | deprecated — deprecada: retiro de capacidad absorbida (ADR-020 §4) |
| ADR-026 | tgd_battery_f15.py | autoriza | active |
| ADR-026 | tgd_sandbox.py | afecta | active |
| ADR-026 | tgd_sandbox.py | autoriza | deprecated — deprecada: retiro de capacidad absorbida (ADR-020 §4) |
| ADR-026 | tgd_validate.py | autoriza | active |
| ADR-027 | ADR-018 | deriva | active |
| ADR-027 | ADR-019 | deriva | active |
| ADR-027 | ADR-026 | deriva | active |
| ADR-027 | CRIT:F16-ARBITER | deriva | active |
| ADR-027 | CRIT:F16-BUDGET | deriva | active |
| ADR-027 | CRIT:F16-CONFORMANCE | deriva | active |
| ADR-027 | CRIT:F16-FOUNDERS | deriva | active |
| ADR-027 | CRIT:F16-HELP-PATTERN | deriva | active |
| ADR-027 | CRIT:F16-METRIC | deriva | active |
| ADR-027 | CRIT:F16-NO-FARM | deriva | active |
| ADR-027 | CRIT:F16-PROC-ARBITER | deriva | active |
| ADR-027 | CRIT:F16-RULES-EXEC | deriva | active |
| ADR-027 | D3 | deriva | active |
| ADR-027 | P6 | autoriza | active |
| ADR-027 | P8 | autoriza | active |
| ADR-027 | tgd_battery_f16.py | autoriza | active |
| ADR-027 | tgd_check_54.py | autoriza | active |
| ADR-027 | tgd_pattern_arbiter.py | autoriza | active |
| ADR-027 | tgd_telemetry.py | autoriza | active |
| ADR-027 | tgd_validate.py | autoriza | active |
| ADR-027 | tgd_view_progreso.py | autoriza | active |
| ADR-028 | ADR-010 | deriva | active |
| ADR-028 | ADR-015 | deriva | active |
| ADR-028 | CRIT:F18-REGIMEN | deriva | active |
| ADR-028 | tgd_generate_estado.py | autoriza | active |
| ADR-028 | tgd_generate_estado.py | implementa | active |
| ADR-030 | ADR-026 | deriva | active |
| ADR-030 | ADR-027 | deriva | active |
| ADR-031 | ADR-030 | deriva | active |
| ADR-031 | CRIT:F21-IMPACTO | deriva | active |
| ADR-032 | D7 | autoriza | active |
| ADR-033 | tgd_ficticio.py | afecta | active |
| ADR-033 | tgd_ficticio.py | autoriza | deprecated — deprecada: retiro del ficticio de prueba F22-G (prueba de auto-derivación completada y evidenciada) |
| ADR-033 | tgd_graph.py | autoriza | active |
| ADR-033 | tgd_obs.py | autoriza | active |
| ADR-034 | tgd_amend.py | autoriza | active |
| ADR-034 | tgd_broker.py | autoriza | active |
| ADR-034 | tgd_common.py | autoriza | active |
| ADR-034 | tgd_preflight.py | autoriza | active |
| ADR-035 | tgd_amend.py | autoriza | active |
| ADR-035 | tgd_battery_f11c.py | autoriza | active |
| ADR-035 | tgd_graph.py | autoriza | active |
| ADR-035 | tgd_pattern_arbiter.py | autoriza | active |
| ADR-035 | tgd_preflight.py | autoriza | active |
| ADR-037 | tgd_obs.py | autoriza | active |
| ADR-038 | tgd_obs.py | autoriza | active |
| ADR-038 | tgd_restore.py | autoriza | active |
| ADR-039 | tgd_connections_check.py | autoriza | active |
| ADR-039 | tgd_connections_index.py | autoriza | active |
| ADR-039 | tgd_tasks_check.py | autoriza | active |
| ADR-042 | ADR-039 | deriva | active |
| ADR-042 | tgd_check_54.py | autoriza | active |
| ADR-043 | ORQ-FLUJO-SECUENCIAL | autoriza | active |
| ADR-043 | P4.1 | autoriza | active |
| ADR-043 | P4.2 | autoriza | active |
| ADR-043 | tgd_diagnostic_check.py | autoriza | active |
| ADR-044 | CRIT:ROLE_SIMULATED | deriva | active |
| ADR-044 | P4.3 | autoriza | active |
| ADR-045 | ORQ-FLUJO-SECUENCIAL | autoriza | active |
| ADR-045 | P4.3 | deriva | active |
| ADR-046 | ADR-043 | deriva | active |
| ADR-046 | CRIT:ROLE_SIMULATED | deriva | active |
| ADR-046 | ORQ-FLUJO-SECUENCIAL | autoriza | active |
| ADR-046 | P4.3 | autoriza | active |
| ADR-047 | ADR-043 | deriva | active |
| ADR-047 | ADR-046 | deriva | active |
| ADR-047 | P-CONSTRUCCION-PLANES-001 | autoriza | active |
| ADR-047 | tgd_amend.py | afecta | active |
| ADR-047 | tgd_diagnostic_check.py | afecta | active |
| ADR-047 | tgd_preflight.py | afecta | active |
| ADR-048 | ADR-046 | deriva | active |
| ADR-048 | P-CONSTRUCCION-PLANES-001 | autoriza | active |
| ADR-048 | tgd_diagnostic_check.py | afecta | active |
| ADR-048 | tgd_validate.py | afecta | active |
| ADR-049 | ADR-018 | deriva | active |
| ADR-049 | ADR-046 | deriva | active |
| ADR-049 | P4.3 | afecta | active |
| ADR-050 | ADR-044 | deriva | active |
| ADR-050 | CRIT:CRIT-083-3 | deriva | active |
| ADR-050 | CRIT:CRIT-083-5 | deriva | active |
| ADR-050 | P-INTEGRIDAD-DECISION-001 | autoriza | active |
| ADR-050 | tgd_amend.py | afecta | active |
| ADR-050 | tgd_diagnostic_check.py | afecta | active |
| ADR-050 | tgd_validate.py | afecta | active |
| ADR-051 | ADR-050 | deriva | active |
| ADR-051 | P-CONSTRUCCION-PLANES-001 | autoriza | active |
| ADR-051 | tgd_battery_f16.py | afecta | active |
| ADR-051 | tgd_diagnostic_check.py | afecta | active |
| ADR-051 | tgd_orchestrator.py | afecta | active |
| ADR-051 | tgd_preflight.py | afecta | active |
| ADR-051 | tgd_validate.py | afecta | active |
| ADR-052 | ADR-051 | deriva | active |
| ADR-052 | PDR-041 | deriva | active |
| ADR-053 | 06_Herramientas_Auditor | afecta | active |
| ADR-053 | tgd_check_54.py | autoriza | active |
| ADR-053 | tgd_trigger_engine.py | afecta | active |
| ADR-056 | padre_t14_congelado | afecta | active |
| ADR-056 | padre_v5_2 | afecta | active |
| ADR-057 | DEUDA-V52-CUSTODIA-01 | deriva | active |
| ADR-057 | DEUDA-V52-CUSTODIA-02 | deriva | active |
| ADR-058 | tgd_contract_scan.py | afecta | active |
| ADR-059 | DEUDA-V7-CICLO-REGISTRO | deriva | active |
| ADR-059 | padre_v5_2 | deriva | active |
| ADR-059 | padre_v7 | afecta | active |
| ADR-060 | DEUDA-V7-MOTOR-AST | deriva | active |
| ADR-060 | DEUDA-V7-PROOF-GSH | deriva | active |
| ADR-061 | motor_v8 | afecta | active |
| ADR-061 | padre_v8_datos | afecta | active |
| ADR-064 | CRIT:CRIT-064-1 | deriva | active |
| ADR-064 | CRIT:CRIT-064-2 | deriva | active |
| ADR-065 | CRIT:CRIT-065-1 | deriva | active |
| ADR-066 | CRIT:CRIT-066-1 | deriva | active |
| ADR-066 | CRIT:CRIT-066-2 | deriva | active |
| ADR-067 | CRIT:CRIT-067-1 | deriva | active |
| ADR-068 | CRIT:CRIT-068-1 | deriva | active |
| ADR-068 | CRIT:CRIT-068-2 | deriva | active |
| ADR-068 | CRIT:CRIT-068-3 | deriva | active |
| ADR-068 | tgd_check_54.py | autoriza | active |
| ADR-069 | CRIT:CRIT-069-1 | deriva | active |
| ADR-069 | CRIT:CRIT-069-2 | deriva | active |
| ADR-069 | CRIT:CRIT-069-3 | deriva | active |
| ADR-069 | CRIT:CRIT-069-4 | deriva | active |
| ADR-069 | CRIT:CRIT-083-1 | deriva | active |
| ADR-069 | CRIT:CRIT-083-2 | deriva | active |
| ADR-069 | CRIT:CRIT-083-4 | deriva | active |
| ADR-069 | tgd_check_54.py | autoriza | active |
| ADR-070 | CRIT:CRIT-070-1 | deriva | active |
| ADR-070 | CRIT:CRIT-070-2 | deriva | active |
| ADR-070 | CRIT:CRIT-070-3 | deriva | active |
| ADR-070 | CRIT:CRIT-083-6 | deriva | active |
| ADR-070 | tgd_view_progreso.py | autoriza | active |
| ADR-071 | CRIT:LEY9-L1 | deriva | active |
| ADR-071 | CRIT:LEY9-L2 | deriva | active |
| ADR-071 | CRIT:LEY9-L3 | deriva | active |
| ADR-071 | CRIT:LEY9-L4 | deriva | active |
| ADR-071 | CRIT:LEY9-L5 | deriva | active |
| ADR-071 | CRIT:LEY9-L6 | deriva | active |
| ADR-071 | CRIT:LEY9-L7 | deriva | active |
| ADR-071 | CRIT:LEY9-L8 | deriva | active |
| ADR-071 | CRIT:LEY9-L9 | deriva | active |
| ADR-072 | CRIT:AGENTS-DOMINIO-C4 | deriva | active |
| ADR-072 | CRIT:AGENTS-NUCLEO-C3 | deriva | active |
| ADR-072 | CRIT:AGENTS-STALE-C1 | deriva | active |
| ADR-072 | CRIT:AGENTS-STALE-C2 | deriva | active |
| ADR-072 | CRIT:ENTREGA-AUTOCERT-C5 | deriva | active |
| ADR-CAFE-01 | CRIT:CAFE_ESCRITOR_UNICO | deriva | active |
| ADR-CAFE-01 | CRIT:CAFE_NADA_SQL_LIBRE | deriva | active |
| ADR-CAFE-01 | P-BODEGA | autoriza | active |
| ADR-CAFE-01 | P-CAJA | autoriza | active |
| ADR-MICROTEST-CTX | CRIT:MT-CONTEXTO-HONESTO | deriva | active |
| ADR-MICROTEST-CTX | README_MICROTEST.md | autoriza | active |
| ADR-MICROTEST-CTX | tgd_microtest_f11.py | autoriza | active |
| ADR-T14-MULTIMEDIA_USB-001 | CRIT:C-MULTIMEDIA_USB-MOD-10 | deriva | active |
| ADR-T14-MULTIMEDIA_USB-001 | CRIT:C-MULTIMEDIA_USB-MOD-ACT | deriva | active |
| ADR-T14-MULTIMEDIA_USB-001 | CRIT:C-MULTIMEDIA_USB-MOD-CICLO | deriva | active |
| ADR-T14-MULTIMEDIA_USB-001 | p_modulos | autoriza | active |
| ADR-T14-MULTIMEDIA_USB-001 | p_multimedia_usb_fuentes | autoriza | active |
| ADR-T14-MULTIMEDIA_USB-001 | propietario-evaluador@f22qt14 | valida | active |
| ARQ-JEFE | D1 | afecta | active |
| D1 | vistas | afecta | active |
| D1 | vistas | deriva | active |
| D4/C1 | D4 | deriva | active |
| D4/C2 | D4 | deriva | active |
| D4/C3 | D4 | deriva | active |
| D5 | D8 | deriva | active |
| D7 | D4 | afecta | active |
| E1 | P2 | afecta | active |
| ORQ-FLUJO-SECUENCIAL | CRIT:ROLE_SIMULATED | valida | active |
| ORQ-FLUJO-SECUENCIAL | P4 | deriva | active |
| ORQ-FLUJO-SECUENCIAL | PDR-001 | deriva | active |
| P-BODEGA | D-STOCK | afecta | active |
| P-CAJA | D-VENTAS | afecta | active |
| P2 | P2.1 | implementa | active |
| P2 | P2.2 | implementa | active |
| P2 | P2.3 | implementa | active |
| P2.1 | D2 | afecta | active |
| P2.2 | D2 | afecta | active |
| P2.3 | D2 | afecta | active |
| P2.3 | D9 | afecta | active |
| P2.3 | E2 | afecta | active |
| P4.1 | D4/C1 | implementa | active |
| P4.1 | P4.2 | implementa | active |
| P4.2 | D4/C2 | implementa | active |
| P4.2 | D4/C3 | implementa | active |
| P4.2 | P4.3 | implementa | active |
| P4.3 | P6.1 | afecta | active |
| P4.3 | PDR-002 | deriva | active |
| P5 | D5 | implementa | active |
| P5 | D8 | implementa | active |
| P5 | E3 | afecta | active |
| P6.1 | D1 | valida | active |
| P6.1 | D3 | valida | active |
| P6.2 | D6 | afecta | active |
| P6.2 | E2 | afecta | active |
| P6.3 | D6 | implementa | active |
| P8 | D6 | valida | active |
| P8 | PDR-002 | deriva | active |
| P9 | D3 | afecta | active |
| P9 | P7 | afecta | active |
| P9 | P7 | deriva | active |
| P9 | PDR-005 | deriva | active |
| PDR-000 | ADR-000 | deriva | active |
| PDR-000 | CRIT:PRINCIPLE_BROKEN | deriva | active |
| PDR-000 | CRIT:UNDECLARED_FLOW | deriva | active |
| PDR-000 | P1 | autoriza | active |
| PDR-000 | P6 | autoriza | active |
| PDR-001 | CRIT:REEXECUTION_WASTE | deriva | active |
| PDR-001 | CRIT:SEQUENCE_BYPASS | deriva | active |
| PDR-001 | P4 | autoriza | active |
| PDR-002 | CRIT:ADVISOR_VOTED | deriva | active |
| PDR-002 | CRIT:AUTHOR_EQUALS_JUDGE | deriva | active |
| PDR-002 | CRIT:DISSENT_MISSING | deriva | active |
| PDR-002 | CRIT:GATE_BLIND_TO_OBJECTIONS | deriva | active |
| PDR-002 | CRIT:ROLE_SIMULATED | deriva | active |
| PDR-002 | P6 | autoriza | active |
| PDR-003 | CRIT:GRAPH_FAIL_CLOSED | deriva | active |
| PDR-003 | CRIT:IMPACT_CACHE_STALE | deriva | active |
| PDR-003 | CRIT:SILENT_RETIRE | deriva | active |
| PDR-003 | CRIT:TEST_STATE_INVALID | deriva | active |
| PDR-003 | CRIT:TIMEOUT_AS_PASS | deriva | active |
| PDR-003 | D4/C3 | autoriza | active |
| PDR-004 | CRIT:ABSORPTION_GATE_BYPASS | deriva | active |
| PDR-004 | CRIT:ADVISORY_EXECUTED | deriva | active |
| PDR-004 | CRIT:AMENDMENT_UNSIGNED | deriva | active |
| PDR-004 | CRIT:SKILL_ON_PROBATION_WRITE | deriva | active |
| PDR-004 | P3 | autoriza | active |
| PDR-005 | CRIT:BUILD_ORDER_VIOLATION | deriva | active |
| PDR-005 | CRIT:MODE_UNDECLARED | deriva | active |
| PDR-005 | CRIT:README_DRIFT | deriva | active |
| PDR-005 | P7 | autoriza | active |
| PDR-005 | tgd_generate_views.py | autoriza | active |
| PDR-006 | CRIT:AGENT_FOR_HUMAN | deriva | active |
| PDR-006 | CRIT:HUMAN_GATE_SKIPPED | deriva | active |
| PDR-006 | CRIT:UNDECLARED_HUMAN_POINT | deriva | active |
| PDR-006 | D9 | autoriza | active |
| PDR-006 | E2 | autoriza | active |
| PDR-007 | CRIT:BUDGET_EXCEEDED | deriva | active |
| PDR-007 | CRIT:DEBT_EXPIRED_BLOCKING | deriva | active |
| PDR-007 | CRIT:DEBT_UNSIGNED | deriva | active |
| PDR-007 | CRIT:WAIVER_UNSIGNED | deriva | active |
| PDR-007 | D6 | autoriza | active |
| PDR-008 | CRIT:N1_BASELINE_MISSING | deriva | active |
| PDR-008 | D1 | autoriza | active |
| PDR-008 | P6 | autoriza | active |
| PDR-009 | CRIT:GATE_DOUBLE_MISMATCH | deriva | active |
| PDR-009 | P6 | autoriza | active |
| PDR-009 | PDR-003 | deriva | active |
| PDR-009 | tgd_battery_f11c.py | autoriza | active |
| PDR-009 | tgd_battery_f8.py | autoriza | active |
| PDR-010 | CRIT:HUMAN_SLA_EXPIRED | deriva | active |
| PDR-010 | D9 | autoriza | active |
| PDR-010 | PDR-006 | deriva | active |
| PDR-010 | PDR-007 | deriva | active |
| PDR-011 | ADR-006 | deriva | active |
| PDR-011 | ADR-010 | deriva | active |
| PDR-011 | ADR-012 | deriva | active |
| PDR-011 | CRIT:IMPACT_FLOW_BYPASSED | deriva | active |
| PDR-011 | P1 | autoriza | active |
| PDR-011 | P3 | autoriza | active |
| PDR-011 | P6 | autoriza | active |
| PDR-011 | tgd_amend.py | autoriza | active |
| PDR-040 | ADR-010 | deriva | active |
| PDR-041 | ADR-038 | deriva | active |
| TGD | ADR-010 | implementa | active |
| elements | flows | afecta | active |
| entrada del ciclo | PDR-001 | deriva | active |
| flows | vistas | afecta | active |
| motor_v8 | padre_t14_congelado | valida | active |
| p_modulos | d_modulos | usa | active |
| p_multimedia_usb_fuentes | d_multimedia_usb_fuentes | usa | active |
| tgd_amend.py | tgd_common.py | usa | active |
| tgd_amend.py | tgd_contract_scan.py | usa | active |
| tgd_amend.py | tgd_graph.py | usa | active |
| tgd_amend.py | tgd_pattern_arbiter.py | usa | active |
| tgd_amend.py | tgd_preflight.py | usa | active |
| tgd_amend.py | tgd_telemetry.py | usa | active |
| tgd_apply_change.py | tgd_common.py | usa | active |
| tgd_apply_change.py | tgd_contract_scan.py | usa | active |
| tgd_audit.py | tgd_common.py | usa | active |
| tgd_audit.py | tgd_telemetry.py | usa | active |
| tgd_battery.py | tgd_battery_f10.py | usa | active |
| tgd_battery.py | tgd_battery_f11.py | usa | active |
| tgd_battery.py | tgd_battery_f11b.py | usa | active |
| tgd_battery.py | tgd_battery_f11c.py | usa | active |
| tgd_battery.py | tgd_battery_f8.py | usa | active |
| tgd_battery.py | tgd_battery_f9.py | usa | active |
| tgd_battery.py | tgd_common.py | usa | active |
| tgd_battery.py | tgd_validate.py | usa | active |
| tgd_battery_f10.py | tgd_battery.py | usa | active |
| tgd_battery_f10.py | tgd_battery_f8.py | usa | active |
| tgd_battery_f10.py | tgd_common.py | usa | active |
| tgd_battery_f11.py | tgd_battery.py | usa | active |
| tgd_battery_f11.py | tgd_common.py | usa | active |
| tgd_battery_f11b.py | tgd_battery_f11.py | usa | active |
| tgd_battery_f11b.py | tgd_common.py | usa | active |
| tgd_battery_f11c.py | tgd_battery.py | usa | active |
| tgd_battery_f11c.py | tgd_battery_f11.py | usa | active |
| tgd_battery_f11c.py | tgd_battery_f11d.py | usa | active |
| tgd_battery_f11c.py | tgd_common.py | usa | active |
| tgd_battery_f11c.py | tgd_graph.py | usa | active |
| tgd_battery_f11d.py | tgd_battery_f11.py | usa | active |
| tgd_battery_f11d.py | tgd_common.py | usa | active |
| tgd_battery_f15.py | tgd_common.py | usa | active |
| tgd_battery_f15.py | tgd_preflight.py | usa | active |
| tgd_battery_f8.py | tgd_battery.py | usa | active |
| tgd_battery_f8.py | tgd_common.py | usa | active |
| tgd_battery_f9.py | tgd_battery.py | usa | active |
| tgd_battery_f9.py | tgd_common.py | usa | active |
| tgd_broker.py | tgd_common.py | usa | active |
| tgd_check_54.py | tgd_common.py | usa | active |
| tgd_checks_v2.py | tgd_common.py | usa | active |
| tgd_checks_v2.py | tgd_dict_check.py | usa | active |
| tgd_checks_v2.py | tgd_generate_views.py | usa | active |
| tgd_checks_v2.py | tgd_pattern_arbiter.py | usa | active |
| tgd_connections_check.py | tgd_common.py | usa | active |
| tgd_connections_index.py | tgd_common.py | usa | active |
| tgd_contract_scan.py | tgd_common.py | usa | active |
| tgd_contract_scan.py | tgd_telemetry.py | usa | active |
| tgd_diagnostic_check.py | tgd_check_54.py | usa | active |
| tgd_diagnostic_check.py | tgd_common.py | usa | active |
| tgd_diagnostic_check.py | tgd_contract_scan.py | usa | active |
| tgd_diagnostic_check.py | tgd_preflight.py | usa | active |
| tgd_dict_check.py | tgd_common.py | usa | active |
| tgd_evolve.py | tgd_common.py | usa | active |
| tgd_generate_estado.py | tgd_common.py | usa | active |
| tgd_generate_project_docs.py | tgd_common.py | usa | active |
| tgd_generate_views.py | tgd_common.py | usa | active |
| tgd_graph.py | tgd_common.py | usa | active |
| tgd_init.py | tgd_common.py | usa | active |
| tgd_init.py | tgd_seed_data.py | usa | active |
| tgd_jev_api.py | tgd_common.py | usa | active |
| tgd_manifest.py | tgd_checks_v2.py | usa | active |
| tgd_manifest.py | tgd_common.py | usa | active |
| tgd_manifest.py | tgd_contract_scan.py | usa | active |
| tgd_manifest.py | tgd_generate_views.py | usa | active |
| tgd_memory.py | tgd_common.py | usa | active |
| tgd_memory.py | tgd_telemetry.py | usa | active |
| tgd_memory_compiler.py | tgd_common.py | usa | active |
| tgd_memory_compiler.py | tgd_telemetry.py | usa | active |
| tgd_obs.py | tgd_common.py | usa | active |
| tgd_obs.py | tgd_graph.py | usa | active |
| tgd_package.py | tgd_battery.py | usa | active |
| tgd_package.py | tgd_common.py | usa | active |
| tgd_pattern_arbiter.py | tgd_amend.py | usa | active |
| tgd_pattern_arbiter.py | tgd_audit.py | usa | active |
| tgd_pattern_arbiter.py | tgd_common.py | usa | active |
| tgd_pattern_arbiter.py | tgd_preflight.py | usa | active |
| tgd_preflight.py | tgd_amend.py | usa | active |
| tgd_preflight.py | tgd_common.py | usa | active |
| tgd_preflight.py | tgd_graph.py | usa | active |
| tgd_preflight.py | tgd_pattern_arbiter.py | usa | active |
| tgd_restore.py | tgd_common.py | usa | active |
| tgd_sanitize.py | tgd_common.py | usa | active |
| tgd_tasks_check.py | tgd_common.py | usa | active |
| tgd_telemetry.py | tgd_common.py | usa | active |
| tgd_telemetry.py | tgd_contract_scan.py | usa | active |
| tgd_telemetry.py | tgd_pattern_arbiter.py | usa | active |
| tgd_validate.py | tgd_checks_v2.py | usa | active |
| tgd_validate.py | tgd_common.py | usa | active |
| tgd_validate.py | tgd_connections_check.py | usa | active |
| tgd_validate.py | tgd_diagnostic_check.py | usa | active |
| tgd_validate.py | tgd_dict_check.py | usa | active |
| tgd_validate.py | tgd_obs.py | usa | active |
| tgd_validate.py | tgd_preflight.py | usa | active |
| tgd_validate.py | tgd_tasks_check.py | usa | active |

## Entidades del sistema (registro de identidades, ADR-012)

| Id | Tipo | Nombre | Descripción | Ref |
|---|---|---|---|---|
| 06_Herramientas_Auditor | almacen_logico | Perímetro de herramientas de auditoría (ancla F4) | Carpeta de herramientas de auditoría del taller: validar_json_v2.py (162), scanner y sugeridor (FASE 2), motor de triggers + journal (FASE 3) y registro de herramientas. Bajo firma desde ADR-053 (T.10) | ADR-053 |
| ARQ-JEFE | humano | Arquitecto Jefe | Humano que llena el registro inicial de skills y decisiones en N0 y firma el acta de terreno con el propietario (PDR-008). Es identidad distinta del proceso P4.1 'Constructor (Arquitecto)' (agente). La ambigüedad 'Arquitecto' humano vs agente queda resuelta por este registro (observación 9.4 del informe) | PDR-008 |
| CRIT:A8_D1_YA_SEMBRADA_JSON | almacen_logico | Criterio verificable A8_D1_YA_SEMBRADA_JSON (bloqueante) | Nodo de cobertura ADR-032: criterio A8_D1_YA_SEMBRADA_JSON de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:A8_D2_EXPLICA_ACOTADO | almacen_logico | Criterio verificable A8_D2_EXPLICA_ACOTADO (bloqueante) | Nodo de cobertura ADR-032: criterio A8_D2_EXPLICA_ACOTADO de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:ABSORPTION_GATE_BYPASS | almacen_logico | Criterio verificable ABSORPTION_GATE_BYPASS (bloqueante) | Nodo de cobertura ADR-032: criterio ABSORPTION_GATE_BYPASS de la decisión PDR-004 (derivado de criteria.decision_id; bloqueante). | PDR-004 |
| CRIT:ADAPTER_UNDECLARED | almacen_logico | Criterio verificable ADAPTER_UNDECLARED (bloqueante) | Nodo de cobertura ADR-032: criterio ADAPTER_UNDECLARED de la decisión ADR-008 (derivado de criteria.decision_id; bloqueante). | ADR-008 |
| CRIT:ADVISORY_EXECUTED | almacen_logico | Criterio verificable ADVISORY_EXECUTED (bloqueante) | Nodo de cobertura ADR-032: criterio ADVISORY_EXECUTED de la decisión PDR-004 (derivado de criteria.decision_id; bloqueante). | PDR-004 |
| CRIT:ADVISOR_VOTED | almacen_logico | Criterio verificable ADVISOR_VOTED (bloqueante) | Nodo de cobertura ADR-032: criterio ADVISOR_VOTED de la decisión PDR-002 (derivado de criteria.decision_id; bloqueante). | PDR-002 |
| CRIT:AGENTS-DOMINIO-C4 | almacen_logico | Criterio AGENTS-DOMINIO-C4 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-072. | ADR-072 |
| CRIT:AGENTS-NUCLEO-C3 | almacen_logico | Criterio AGENTS-NUCLEO-C3 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-072. | ADR-072 |
| CRIT:AGENTS-STALE-C1 | almacen_logico | Criterio AGENTS-STALE-C1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-072. | ADR-072 |
| CRIT:AGENTS-STALE-C2 | almacen_logico | Criterio AGENTS-STALE-C2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-072. | ADR-072 |
| CRIT:AGENT_FOR_HUMAN | almacen_logico | Criterio verificable AGENT_FOR_HUMAN (bloqueante) | Nodo de cobertura ADR-032: criterio AGENT_FOR_HUMAN de la decisión PDR-006 (derivado de criteria.decision_id; bloqueante). | PDR-006 |
| CRIT:AMENDMENT_UNSIGNED | almacen_logico | Criterio verificable AMENDMENT_UNSIGNED (bloqueante) | Nodo de cobertura ADR-032: criterio AMENDMENT_UNSIGNED de la decisión PDR-004 (derivado de criteria.decision_id; bloqueante). | PDR-004 |
| CRIT:AMNISTIA_ARITMETICA | almacen_logico | Criterio verificable AMNISTIA_ARITMETICA (bloqueante) | Nodo de cobertura ADR-032: criterio AMNISTIA_ARITMETICA de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:ANCHOR_STALE | almacen_logico | Criterio verificable ANCHOR_STALE (bloqueante) | Nodo de cobertura ADR-032: criterio ANCHOR_STALE de la decisión ADR-002 (derivado de criteria.decision_id; bloqueante). | ADR-002 |
| CRIT:APP_ID_UNSEALED | almacen_logico | Criterio verificable APP_ID_UNSEALED (bloqueante) | Nodo de cobertura ADR-032: criterio APP_ID_UNSEALED de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:AUTHOR_EQUALS_JUDGE | almacen_logico | Criterio verificable AUTHOR_EQUALS_JUDGE (bloqueante) | Nodo de cobertura ADR-032: criterio AUTHOR_EQUALS_JUDGE de la decisión PDR-002 (derivado de criteria.decision_id; bloqueante). | PDR-002 |
| CRIT:BACKDATE_ATTEMPT | almacen_logico | Criterio verificable BACKDATE_ATTEMPT (bloqueante) | Nodo de cobertura ADR-032: criterio BACKDATE_ATTEMPT de la decisión ADR-002 (derivado de criteria.decision_id; bloqueante). | ADR-002 |
| CRIT:BAYES_EN_COMPILACION | almacen_logico | Criterio verificable BAYES_EN_COMPILACION (bloqueante) | Nodo de cobertura ADR-032: criterio BAYES_EN_COMPILACION de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:BINARY_ARTIFACT_UNHASHED | almacen_logico | Criterio verificable BINARY_ARTIFACT_UNHASHED (bloqueante) | Nodo de cobertura ADR-032: criterio BINARY_ARTIFACT_UNHASHED de la decisión ADR-009 (derivado de criteria.decision_id; bloqueante). | ADR-009 |
| CRIT:BOVEDA_SIN_TELEMETRIA_CRUDA | almacen_logico | Criterio verificable BOVEDA_SIN_TELEMETRIA_CRUDA (bloqueante) | Nodo de cobertura ADR-032: criterio BOVEDA_SIN_TELEMETRIA_CRUDA de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:BOVEDA_SIN_TOKENS_PROHIBIDOS | almacen_logico | Criterio verificable BOVEDA_SIN_TOKENS_PROHIBIDOS (bloqueante) | Nodo de cobertura ADR-032: criterio BOVEDA_SIN_TOKENS_PROHIBIDOS de la decisión ADR-018 (derivado de criteria.decision_id; bloqueante). | ADR-018 |
| CRIT:BUDGET_EXCEEDED | almacen_logico | Criterio verificable BUDGET_EXCEEDED (bloqueante) | Nodo de cobertura ADR-032: criterio BUDGET_EXCEEDED de la decisión PDR-007 (derivado de criteria.decision_id; bloqueante). | PDR-007 |
| CRIT:BUILD_MODE_SCOPE | almacen_logico | Criterio verificable BUILD_MODE_SCOPE (bloqueante) | Nodo de cobertura ADR-032: criterio BUILD_MODE_SCOPE de la decisión ADR-008 (derivado de criteria.decision_id; bloqueante). | ADR-008 |
| CRIT:BUILD_ORDER_VIOLATION | almacen_logico | Criterio verificable BUILD_ORDER_VIOLATION (bloqueante) | Nodo de cobertura ADR-032: criterio BUILD_ORDER_VIOLATION de la decisión PDR-005 (derivado de criteria.decision_id; bloqueante). | PDR-005 |
| CRIT:C-MULTIMEDIA_USB-MOD-10 | almacen_logico | Criterio C-MULTIMEDIA_USB-MOD-10 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-MULTIMEDIA_USB-001. | ADR-T14-MULTIMEDIA_USB-001 |
| CRIT:C-MULTIMEDIA_USB-MOD-ACT | almacen_logico | Criterio C-MULTIMEDIA_USB-MOD-ACT | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-MULTIMEDIA_USB-001. | ADR-T14-MULTIMEDIA_USB-001 |
| CRIT:C-MULTIMEDIA_USB-MOD-CICLO | almacen_logico | Criterio C-MULTIMEDIA_USB-MOD-CICLO | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-MULTIMEDIA_USB-001. | ADR-T14-MULTIMEDIA_USB-001 |
| CRIT:CACHE_KEY_AMBIGUOUS | almacen_logico | Criterio verificable CACHE_KEY_AMBIGUOUS (bloqueante) | Nodo de cobertura ADR-032: criterio CACHE_KEY_AMBIGUOUS de la decisión ADR-007 (derivado de criteria.decision_id; bloqueante). | ADR-007 |
| CRIT:CACHE_STALE | almacen_logico | Criterio verificable CACHE_STALE (bloqueante) | Nodo de cobertura ADR-032: criterio CACHE_STALE de la decisión ADR-007 (derivado de criteria.decision_id; bloqueante). | ADR-007 |
| CRIT:CAFE_ESCRITOR_UNICO | almacen_logico | Criterio verificable CAFE_ESCRITOR_UNICO (bloqueante) | Nodo de cobertura ADR-032: criterio CAFE_ESCRITOR_UNICO de la decisión ADR-CAFE-01 (derivado de criteria.decision_id; bloqueante). | ADR-CAFE-01 |
| CRIT:CAFE_NADA_SQL_LIBRE | almacen_logico | Criterio verificable CAFE_NADA_SQL_LIBRE (bloqueante) | Nodo de cobertura ADR-032: criterio CAFE_NADA_SQL_LIBRE de la decisión ADR-CAFE-01 (derivado de criteria.decision_id; bloqueante). | ADR-CAFE-01 |
| CRIT:CANON_REQ_UNMAPPED | almacen_logico | Criterio verificable CANON_REQ_UNMAPPED (bloqueante) | Nodo de cobertura ADR-032: criterio CANON_REQ_UNMAPPED de la decisión ADR-005 (derivado de criteria.decision_id; bloqueante). | ADR-005 |
| CRIT:CHAIN_ID_GAP | almacen_logico | Criterio verificable CHAIN_ID_GAP (bloqueante) | Nodo de cobertura ADR-032: criterio CHAIN_ID_GAP de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:CODE_AHEAD_OF_DOCS | almacen_logico | Criterio verificable CODE_AHEAD_OF_DOCS (bloqueante) | Nodo de cobertura ADR-032: criterio CODE_AHEAD_OF_DOCS de la decisión ADR-006 (derivado de criteria.decision_id; bloqueante). | ADR-006 |
| CRIT:CONTEXT_TABLE_MISSING | almacen_logico | Criterio verificable CONTEXT_TABLE_MISSING (bloqueante) | Nodo de cobertura ADR-032: criterio CONTEXT_TABLE_MISSING de la decisión ADR-007 (derivado de criteria.decision_id; bloqueante). | ADR-007 |
| CRIT:CONTRACT_DRIFT | almacen_logico | Criterio verificable CONTRACT_DRIFT (bloqueante) | Nodo de cobertura ADR-032: criterio CONTRACT_DRIFT de la decisión ADR-003 (derivado de criteria.decision_id; bloqueante). | ADR-003 |
| CRIT:CONTRACT_FANOUT_EXCEEDED | almacen_logico | Criterio verificable CONTRACT_FANOUT_EXCEEDED (advertencia) | Nodo de cobertura ADR-032: criterio CONTRACT_FANOUT_EXCEEDED de la decisión ADR-003 (derivado de criteria.decision_id; advertencia). | ADR-003 |
| CRIT:CONTRACT_MISSING | almacen_logico | Criterio verificable CONTRACT_MISSING (bloqueante) | Nodo de cobertura ADR-032: criterio CONTRACT_MISSING de la decisión ADR-003 (derivado de criteria.decision_id; bloqueante). | ADR-003 |
| CRIT:CORE_LEAK | almacen_logico | Criterio verificable CORE_LEAK (bloqueante) | Nodo de cobertura ADR-032: criterio CORE_LEAK de la decisión ADR-008 (derivado de criteria.decision_id; bloqueante). | ADR-008 |
| CRIT:CORE_LIMPIO | almacen_logico | Criterio verificable CORE_LIMPIO (bloqueante) | Nodo de cobertura ADR-032: criterio CORE_LIMPIO de la decisión ADR-016 (derivado de criteria.decision_id; bloqueante). | ADR-016 |
| CRIT:CRIT-064-1 | almacen_logico | Criterio CRIT-064-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-064. | ADR-064 |
| CRIT:CRIT-064-2 | almacen_logico | Criterio CRIT-064-2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-064. | ADR-064 |
| CRIT:CRIT-065-1 | almacen_logico | Criterio CRIT-065-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-065. | ADR-065 |
| CRIT:CRIT-066-1 | almacen_logico | Criterio CRIT-066-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-066. | ADR-066 |
| CRIT:CRIT-066-2 | almacen_logico | Criterio CRIT-066-2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-066. | ADR-066 |
| CRIT:CRIT-067-1 | almacen_logico | Criterio CRIT-067-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-067. | ADR-067 |
| CRIT:CRIT-068-1 | almacen_logico | Criterio CRIT-068-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-068. | ADR-068 |
| CRIT:CRIT-068-2 | almacen_logico | Criterio CRIT-068-2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-068. | ADR-068 |
| CRIT:CRIT-068-3 | almacen_logico | Criterio CRIT-068-3 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-068. | ADR-068 |
| CRIT:CRIT-069-1 | almacen_logico | Criterio CRIT-069-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-069. | ADR-069 |
| CRIT:CRIT-069-2 | almacen_logico | Criterio CRIT-069-2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-069. | ADR-069 |
| CRIT:CRIT-069-3 | almacen_logico | Criterio CRIT-069-3 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-069. | ADR-069 |
| CRIT:CRIT-069-4 | almacen_logico | Criterio CRIT-069-4 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-069. | ADR-069 |
| CRIT:CRIT-070-1 | almacen_logico | Criterio CRIT-070-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-070. | ADR-070 |
| CRIT:CRIT-070-2 | almacen_logico | Criterio CRIT-070-2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-070. | ADR-070 |
| CRIT:CRIT-070-3 | almacen_logico | Criterio CRIT-070-3 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-070. | ADR-070 |
| CRIT:CRIT-083-1 | almacen_logico | Criterio CRIT-083-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-069. | ADR-069 |
| CRIT:CRIT-083-2 | almacen_logico | Criterio CRIT-083-2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-069. | ADR-069 |
| CRIT:CRIT-083-3 | almacen_logico | Criterio CRIT-083-3 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-050. | ADR-050 |
| CRIT:CRIT-083-4 | almacen_logico | Criterio CRIT-083-4 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-069. | ADR-069 |
| CRIT:CRIT-083-5 | almacen_logico | Criterio CRIT-083-5 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-050. | ADR-050 |
| CRIT:CRIT-083-6 | almacen_logico | Criterio CRIT-083-6 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-070. | ADR-070 |
| CRIT:D8_RECONSTRUCTIBLE | almacen_logico | Criterio verificable D8_RECONSTRUCTIBLE (bloqueante) | Nodo de cobertura ADR-032: criterio D8_RECONSTRUCTIBLE de la decisión ADR-009 (derivado de criteria.decision_id; bloqueante). | ADR-009 |
| CRIT:DEBT_EXPIRED_BLOCKING | almacen_logico | Criterio verificable DEBT_EXPIRED_BLOCKING (bloqueante) | Nodo de cobertura ADR-032: criterio DEBT_EXPIRED_BLOCKING de la decisión PDR-007 (derivado de criteria.decision_id; bloqueante). | PDR-007 |
| CRIT:DEBT_UNSIGNED | almacen_logico | Criterio verificable DEBT_UNSIGNED (bloqueante) | Nodo de cobertura ADR-032: criterio DEBT_UNSIGNED de la decisión PDR-007 (derivado de criteria.decision_id; bloqueante). | PDR-007 |
| CRIT:DELETE_PHYSICAL | almacen_logico | Criterio verificable DELETE_PHYSICAL (bloqueante) | Nodo de cobertura ADR-032: criterio DELETE_PHYSICAL de la decisión ADR-010 (derivado de criteria.decision_id; bloqueante). | ADR-010 |
| CRIT:DENOMINADOR_COMPLETO | almacen_logico | Criterio verificable DENOMINADOR_COMPLETO (bloqueante) | Nodo de cobertura ADR-032: criterio DENOMINADOR_COMPLETO de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:DEP_ENDPOINT_UNDECLARED | almacen_logico | Criterio verificable DEP_ENDPOINT_UNDECLARED (bloqueante) | Nodo de cobertura ADR-032: criterio DEP_ENDPOINT_UNDECLARED de la decisión ADR-012 (derivado de criteria.decision_id; bloqueante). | ADR-012 |
| CRIT:DIARIO_ANCLA_ROTA | almacen_logico | Criterio verificable DIARIO_ANCLA_ROTA (bloqueante) | Nodo de cobertura ADR-032: criterio DIARIO_ANCLA_ROTA de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:DIARY_FROM_READONLY_PASS | almacen_logico | Criterio verificable DIARY_FROM_READONLY_PASS (bloqueante) | Nodo de cobertura ADR-032: criterio DIARY_FROM_READONLY_PASS de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:DICT_ATOM_UNDEFINED | almacen_logico | Criterio verificable DICT_ATOM_UNDEFINED (bloqueante) | Nodo de cobertura ADR-032: criterio DICT_ATOM_UNDEFINED de la decisión ADR-010 (derivado de criteria.decision_id; bloqueante). | ADR-010 |
| CRIT:DICT_DRIFT | almacen_logico | Criterio verificable DICT_DRIFT (bloqueante) | Nodo de cobertura ADR-032: criterio DICT_DRIFT de la decisión ADR-010 (derivado de criteria.decision_id; bloqueante). | ADR-010 |
| CRIT:DICT_FLOW_MISSING | almacen_logico | Criterio verificable DICT_FLOW_MISSING (bloqueante) | Nodo de cobertura ADR-032: criterio DICT_FLOW_MISSING de la decisión ADR-010 (derivado de criteria.decision_id; bloqueante). | ADR-010 |
| CRIT:DISSENT_MISSING | almacen_logico | Criterio verificable DISSENT_MISSING (bloqueante) | Nodo de cobertura ADR-032: criterio DISSENT_MISSING de la decisión PDR-002 (derivado de criteria.decision_id; bloqueante). | PDR-002 |
| CRIT:DOCS_MISSING | almacen_logico | Criterio verificable DOCS_MISSING (bloqueante) | Nodo de cobertura ADR-032: criterio DOCS_MISSING de la decisión ADR-000 (derivado de criteria.decision_id; bloqueante). | ADR-000 |
| CRIT:DOMINIO_SIN_ANCLAR | almacen_logico | Criterio verificable DOMINIO_SIN_ANCLAR (bloqueante) | Nodo de cobertura ADR-032: criterio DOMINIO_SIN_ANCLAR de la decisión ADR-017 (derivado de criteria.decision_id; bloqueante). | ADR-017 |
| CRIT:DOUBLE_WRITE | almacen_logico | Criterio verificable DOUBLE_WRITE (bloqueante) | Nodo de cobertura ADR-032: criterio DOUBLE_WRITE de la decisión ADR-007 (derivado de criteria.decision_id; bloqueante). | ADR-007 |
| CRIT:DUMP_NO_ES_USO | almacen_logico | Criterio verificable DUMP_NO_ES_USO (bloqueante) | Nodo de cobertura ADR-032: criterio DUMP_NO_ES_USO de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:EMPTY_STORE | almacen_logico | Criterio verificable EMPTY_STORE (bloqueante) | Nodo de cobertura ADR-032: criterio EMPTY_STORE de la decisión ADR-002 (derivado de criteria.decision_id; bloqueante). | ADR-002 |
| CRIT:ENTREGA-AUTOCERT-C5 | almacen_logico | Criterio ENTREGA-AUTOCERT-C5 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-072. | ADR-072 |
| CRIT:EVIDENCE_CURATION_BIAS | almacen_logico | Criterio verificable EVIDENCE_CURATION_BIAS (bloqueante) | Nodo de cobertura ADR-032: criterio EVIDENCE_CURATION_BIAS de la decisión ADR-012 (derivado de criteria.decision_id; bloqueante). | ADR-012 |
| CRIT:EVIDENCIA_ANCLA_ROTA | almacen_logico | Criterio verificable EVIDENCIA_ANCLA_ROTA (bloqueante) | Nodo de cobertura ADR-032: criterio EVIDENCIA_ANCLA_ROTA de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:F12-AUTHORIZER-DEFENSA-PROFUNDIDAD | almacen_logico | Criterio verificable F12-AUTHORIZER-DEFENSA-PROFUNDIDAD (bloqueante) | Nodo de cobertura ADR-032: criterio F12-AUTHORIZER-DEFENSA-PROFUNDIDAD de la decisión ADR-014 (derivado de criteria.decision_id; bloqueante). | ADR-014 |
| CRIT:F12-EVID-VIVAS-POR-NOMBRE | almacen_logico | Criterio verificable F12-EVID-VIVAS-POR-NOMBRE (bloqueante) | Nodo de cobertura ADR-032: criterio F12-EVID-VIVAS-POR-NOMBRE de la decisión ADR-014 (derivado de criteria.decision_id; bloqueante). | ADR-014 |
| CRIT:F12-JEV-GUARD-TOTAL | almacen_logico | Criterio verificable F12-JEV-GUARD-TOTAL (bloqueante) | Nodo de cobertura ADR-032: criterio F12-JEV-GUARD-TOTAL de la decisión ADR-021 (derivado de criteria.decision_id; bloqueante). | ADR-021 |
| CRIT:F12-SCHEMA-MONOTONA | almacen_logico | Criterio verificable F12-SCHEMA-MONOTONA (bloqueante) | Nodo de cobertura ADR-032: criterio F12-SCHEMA-MONOTONA de la decisión ADR-017 (derivado de criteria.decision_id; bloqueante). | ADR-017 |
| CRIT:F12-VERDAD-ANTES-CODIGO | almacen_logico | Criterio verificable F12-VERDAD-ANTES-CODIGO (bloqueante) | Nodo de cobertura ADR-032: criterio F12-VERDAD-ANTES-CODIGO de la decisión ADR-012 (derivado de criteria.decision_id; bloqueante). | ADR-012 |
| CRIT:F13-CANAL-JSON | almacen_logico | Criterio verificable F13-CANAL-JSON (bloqueante) | Nodo de cobertura ADR-032: criterio F13-CANAL-JSON de la decisión ADR-024 (derivado de criteria.decision_id; bloqueante). | ADR-024 |
| CRIT:F13-COBERTURA-COMPLETA | almacen_logico | Criterio verificable F13-COBERTURA-COMPLETA (bloqueante) | Nodo de cobertura ADR-032: criterio F13-COBERTURA-COMPLETA de la decisión ADR-023 (derivado de criteria.decision_id; bloqueante). | ADR-023 |
| CRIT:F13-GUARD-87 | almacen_logico | Criterio verificable F13-GUARD-87 (bloqueante) | Nodo de cobertura ADR-032: criterio F13-GUARD-87 de la decisión ADR-024 (derivado de criteria.decision_id; bloqueante). | ADR-024 |
| CRIT:F13-HSM-TRIGGERS | almacen_logico | Criterio verificable F13-HSM-TRIGGERS (bloqueante) | Nodo de cobertura ADR-032: criterio F13-HSM-TRIGGERS de la decisión ADR-022 (derivado de criteria.decision_id; bloqueante). | ADR-022 |
| CRIT:F13-NACIMIENTO-EAGER | almacen_logico | Criterio verificable F13-NACIMIENTO-EAGER (bloqueante) | Nodo de cobertura ADR-032: criterio F13-NACIMIENTO-EAGER de la decisión ADR-024 (derivado de criteria.decision_id; bloqueante). | ADR-024 |
| CRIT:F13-NUCLEO-UNIVERSAL | almacen_logico | Criterio verificable F13-NUCLEO-UNIVERSAL (bloqueante) | Nodo de cobertura ADR-032: criterio F13-NUCLEO-UNIVERSAL de la decisión ADR-024 (derivado de criteria.decision_id; bloqueante). | ADR-024 |
| CRIT:F13-QUERY-EJECUTADA | almacen_logico | Criterio verificable F13-QUERY-EJECUTADA (bloqueante) | Nodo de cobertura ADR-032: criterio F13-QUERY-EJECUTADA de la decisión ADR-024 (derivado de criteria.decision_id; bloqueante). | ADR-024 |
| CRIT:F13-SCHEMA-MONOTONA-CHECK36 | almacen_logico | Criterio verificable F13-SCHEMA-MONOTONA-CHECK36 (bloqueante) | Nodo de cobertura ADR-032: criterio F13-SCHEMA-MONOTONA-CHECK36 de la decisión ADR-017 (derivado de criteria.decision_id; bloqueante). | ADR-017 |
| CRIT:F13-TECHO-52K-NOTA | almacen_logico | Criterio verificable F13-TECHO-52K-NOTA (bloqueante) | Nodo de cobertura ADR-032: criterio F13-TECHO-52K-NOTA de la decisión ADR-023 (derivado de criteria.decision_id; bloqueante). | ADR-023 |
| CRIT:F15-GATE | almacen_logico | Criterio verificable F15-GATE (bloqueante) | Nodo de cobertura ADR-032: criterio F15-GATE de la decisión ADR-026 (derivado de criteria.decision_id; bloqueante). | ADR-026 |
| CRIT:F15-GUARD | almacen_logico | Criterio verificable F15-GUARD (bloqueante) | Nodo de cobertura ADR-032: criterio F15-GUARD de la decisión ADR-026 (derivado de criteria.decision_id; bloqueante). | ADR-026 |
| CRIT:F15-HONESTY | almacen_logico | Criterio verificable F15-HONESTY (bloqueante) | Nodo de cobertura ADR-032: criterio F15-HONESTY de la decisión ADR-026 (derivado de criteria.decision_id; bloqueante). | ADR-026 |
| CRIT:F16-ARBITER | almacen_logico | Criterio verificable F16-ARBITER (bloqueante) | Nodo de cobertura ADR-032: criterio F16-ARBITER de la decisión ADR-027 (derivado de criteria.decision_id; bloqueante). | ADR-027 |
| CRIT:F16-BUDGET | almacen_logico | Criterio verificable F16-BUDGET (bloqueante) | Nodo de cobertura ADR-032: criterio F16-BUDGET de la decisión ADR-027 (derivado de criteria.decision_id; bloqueante). | ADR-027 |
| CRIT:F16-CONFORMANCE | almacen_logico | Criterio verificable F16-CONFORMANCE (bloqueante) | Nodo de cobertura ADR-032: criterio F16-CONFORMANCE de la decisión ADR-027 (derivado de criteria.decision_id; bloqueante). | ADR-027 |
| CRIT:F16-FOUNDERS | almacen_logico | Criterio verificable F16-FOUNDERS (bloqueante) | Nodo de cobertura ADR-032: criterio F16-FOUNDERS de la decisión ADR-027 (derivado de criteria.decision_id; bloqueante). | ADR-027 |
| CRIT:F16-HELP-PATTERN | almacen_logico | Criterio verificable F16-HELP-PATTERN (bloqueante) | Nodo de cobertura ADR-032: criterio F16-HELP-PATTERN de la decisión ADR-027 (derivado de criteria.decision_id; bloqueante). | ADR-027 |
| CRIT:F16-METRIC | almacen_logico | Criterio verificable F16-METRIC (bloqueante) | Nodo de cobertura ADR-032: criterio F16-METRIC de la decisión ADR-027 (derivado de criteria.decision_id; bloqueante). | ADR-027 |
| CRIT:F16-NO-FARM | almacen_logico | Criterio verificable F16-NO-FARM (bloqueante) | Nodo de cobertura ADR-032: criterio F16-NO-FARM de la decisión ADR-027 (derivado de criteria.decision_id; bloqueante). | ADR-027 |
| CRIT:F16-PROC-ARBITER | almacen_logico | Criterio verificable F16-PROC-ARBITER (bloqueante) | Nodo de cobertura ADR-032: criterio F16-PROC-ARBITER de la decisión ADR-027 (derivado de criteria.decision_id; bloqueante). | ADR-027 |
| CRIT:F16-RULES-EXEC | almacen_logico | Criterio verificable F16-RULES-EXEC (bloqueante) | Nodo de cobertura ADR-032: criterio F16-RULES-EXEC de la decisión ADR-027 (derivado de criteria.decision_id; bloqueante). | ADR-027 |
| CRIT:F18-REGIMEN | almacen_logico | Criterio verificable F18-REGIMEN (bloqueante) | Nodo de cobertura ADR-032: criterio F18-REGIMEN de la decisión ADR-028 (derivado de criteria.decision_id; bloqueante). | ADR-028 |
| CRIT:F21-IMPACTO | almacen_logico | Criterio verificable F21-IMPACTO (bloqueante) | Nodo de cobertura ADR-032: criterio F21-IMPACTO de la decisión ADR-031 (derivado de criteria.decision_id; bloqueante). | ADR-031 |
| CRIT:FIGURE_LABEL_DUPLICATE | almacen_logico | Criterio verificable FIGURE_LABEL_DUPLICATE (bloqueante) | Nodo de cobertura ADR-032: criterio FIGURE_LABEL_DUPLICATE de la decisión ADR-010 (derivado de criteria.decision_id; bloqueante). | ADR-010 |
| CRIT:FIGURE_ROUTE_MISSING | almacen_logico | Criterio verificable FIGURE_ROUTE_MISSING (bloqueante) | Nodo de cobertura ADR-032: criterio FIGURE_ROUTE_MISSING de la decisión ADR-010 (derivado de criteria.decision_id; bloqueante). | ADR-010 |
| CRIT:FILE_TOO_LARGE | almacen_logico | Criterio verificable FILE_TOO_LARGE (advertencia) | Nodo de cobertura ADR-032: criterio FILE_TOO_LARGE de la decisión ADR-003 (derivado de criteria.decision_id; advertencia). | ADR-003 |
| CRIT:GATE_BLIND_TO_OBJECTIONS | almacen_logico | Criterio verificable GATE_BLIND_TO_OBJECTIONS (bloqueante) | Nodo de cobertura ADR-032: criterio GATE_BLIND_TO_OBJECTIONS de la decisión PDR-002 (derivado de criteria.decision_id; bloqueante). | PDR-002 |
| CRIT:GATE_DOUBLE_MISMATCH | almacen_logico | Criterio verificable GATE_DOUBLE_MISMATCH (bloqueante) | Nodo de cobertura ADR-032: criterio GATE_DOUBLE_MISMATCH de la decisión PDR-009 (derivado de criteria.decision_id; bloqueante). | PDR-009 |
| CRIT:GATE_EDIT_REQUIRES_AMENDMENT | almacen_logico | Criterio verificable GATE_EDIT_REQUIRES_AMENDMENT (bloqueante) | Nodo de cobertura ADR-032: criterio GATE_EDIT_REQUIRES_AMENDMENT de la decisión ADR-012 (derivado de criteria.decision_id; bloqueante). | ADR-012 |
| CRIT:GATE_NONDETERMINISTIC | almacen_logico | Criterio verificable GATE_NONDETERMINISTIC (bloqueante) | Nodo de cobertura ADR-032: criterio GATE_NONDETERMINISTIC de la decisión ADR-006 (derivado de criteria.decision_id; bloqueante). | ADR-006 |
| CRIT:GOVERNED_TABLE_MISSING | almacen_logico | Criterio verificable GOVERNED_TABLE_MISSING (bloqueante) | Nodo de cobertura ADR-032: criterio GOVERNED_TABLE_MISSING de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:GRAPH_CYCLE | almacen_logico | Criterio verificable GRAPH_CYCLE (advertencia) | Nodo de cobertura ADR-032: criterio GRAPH_CYCLE de la decisión ADR-004 (derivado de criteria.decision_id; advertencia). | ADR-004 |
| CRIT:GRAPH_FAIL_CLOSED | almacen_logico | Criterio verificable GRAPH_FAIL_CLOSED (bloqueante) | Nodo de cobertura ADR-032: criterio GRAPH_FAIL_CLOSED de la decisión PDR-003 (derivado de criteria.decision_id; bloqueante). | PDR-003 |
| CRIT:GRAPH_ORPHAN | almacen_logico | Criterio verificable GRAPH_ORPHAN (advertencia) | Nodo de cobertura ADR-032: criterio GRAPH_ORPHAN de la decisión ADR-004 (derivado de criteria.decision_id; advertencia). | ADR-004 |
| CRIT:GRAPH_SYNC_STALE | almacen_logico | Criterio verificable GRAPH_SYNC_STALE (bloqueante) | Nodo de cobertura ADR-032: criterio GRAPH_SYNC_STALE de la decisión ADR-004 (derivado de criteria.decision_id; bloqueante). | ADR-004 |
| CRIT:HEADER_LINE_MISSING | almacen_logico | Criterio verificable HEADER_LINE_MISSING (bloqueante) | Nodo de cobertura ADR-032: criterio HEADER_LINE_MISSING de la decisión ADR-003 (derivado de criteria.decision_id; bloqueante). | ADR-003 |
| CRIT:HIERARCHY_VIOLATION | almacen_logico | Criterio verificable HIERARCHY_VIOLATION (bloqueante) | Nodo de cobertura ADR-032: criterio HIERARCHY_VIOLATION de la decisión ADR-000 (derivado de criteria.decision_id; bloqueante). | ADR-000 |
| CRIT:HUMAN_GATE_SKIPPED | almacen_logico | Criterio verificable HUMAN_GATE_SKIPPED (bloqueante) | Nodo de cobertura ADR-032: criterio HUMAN_GATE_SKIPPED de la decisión PDR-006 (derivado de criteria.decision_id; bloqueante). | PDR-006 |
| CRIT:HUMAN_REVIEW_PENDING | almacen_logico | Criterio verificable HUMAN_REVIEW_PENDING (bloqueante) | Nodo de cobertura ADR-032: criterio HUMAN_REVIEW_PENDING de la decisión ADR-005 (derivado de criteria.decision_id; bloqueante). | ADR-005 |
| CRIT:HUMAN_SLA_EXPIRED | almacen_logico | Criterio verificable HUMAN_SLA_EXPIRED (bloqueante) | Nodo de cobertura ADR-032: criterio HUMAN_SLA_EXPIRED de la decisión PDR-010 (derivado de criteria.decision_id; bloqueante). | PDR-010 |
| CRIT:IMPACT_CACHE_STALE | almacen_logico | Criterio verificable IMPACT_CACHE_STALE (bloqueante) | Nodo de cobertura ADR-032: criterio IMPACT_CACHE_STALE de la decisión PDR-003 (derivado de criteria.decision_id; bloqueante). | PDR-003 |
| CRIT:IMPACT_FLOW_BYPASSED | almacen_logico | Criterio verificable IMPACT_FLOW_BYPASSED (bloqueante) | Nodo de cobertura ADR-032: criterio IMPACT_FLOW_BYPASSED de la decisión PDR-011 (derivado de criteria.decision_id; bloqueante). | PDR-011 |
| CRIT:IMPACT_UNRESOLVED | almacen_logico | Criterio verificable IMPACT_UNRESOLVED (bloqueante) | Nodo de cobertura ADR-032: criterio IMPACT_UNRESOLVED de la decisión ADR-004 (derivado de criteria.decision_id; bloqueante). | ADR-004 |
| CRIT:INDEX_AS_TRUTH | almacen_logico | Criterio verificable INDEX_AS_TRUTH (bloqueante) | Nodo de cobertura ADR-032: criterio INDEX_AS_TRUTH de la decisión ADR-009 (derivado de criteria.decision_id; bloqueante). | ADR-009 |
| CRIT:INDEX_ROOT_MISMATCH | almacen_logico | Criterio verificable INDEX_ROOT_MISMATCH (bloqueante) | Nodo de cobertura ADR-032: criterio INDEX_ROOT_MISMATCH de la decisión ADR-009 (derivado de criteria.decision_id; bloqueante). | ADR-009 |
| CRIT:INSTRUCCIONES_ANCLA | almacen_logico | Criterio verificable INSTRUCCIONES_ANCLA (bloqueante) | Nodo de cobertura ADR-032: criterio INSTRUCCIONES_ANCLA de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:JEV_BANDA_UMBRAL | almacen_logico | Criterio verificable JEV_BANDA_UMBRAL (advertencia) | Nodo de cobertura ADR-032: criterio JEV_BANDA_UMBRAL de la decisión ADR-021 (derivado de criteria.decision_id; advertencia). | ADR-021 |
| CRIT:JEV_CUARENTENA_LIBERABLE | almacen_logico | Criterio verificable JEV_CUARENTENA_LIBERABLE (bloqueante) | Nodo de cobertura ADR-032: criterio JEV_CUARENTENA_LIBERABLE de la decisión ADR-021 (derivado de criteria.decision_id; bloqueante). | ADR-021 |
| CRIT:JEV_EJE_CRITERIOS | almacen_logico | Criterio verificable JEV_EJE_CRITERIOS (bloqueante) | Nodo de cobertura ADR-032: criterio JEV_EJE_CRITERIOS de la decisión ADR-021 (derivado de criteria.decision_id; bloqueante). | ADR-021 |
| CRIT:JEV_EVIDENCIA_COMPLETA | almacen_logico | Criterio verificable JEV_EVIDENCIA_COMPLETA (advertencia) | Nodo de cobertura ADR-032: criterio JEV_EVIDENCIA_COMPLETA de la decisión ADR-021 (derivado de criteria.decision_id; advertencia). | ADR-021 |
| CRIT:JEV_FAIL_OPEN_CAPA | almacen_logico | Criterio verificable JEV_FAIL_OPEN_CAPA (bloqueante) | Nodo de cobertura ADR-032: criterio JEV_FAIL_OPEN_CAPA de la decisión ADR-021 (derivado de criteria.decision_id; bloqueante). | ADR-021 |
| CRIT:JEV_PISO_DETERMINISTA | almacen_logico | Criterio verificable JEV_PISO_DETERMINISTA (bloqueante) | Nodo de cobertura ADR-032: criterio JEV_PISO_DETERMINISTA de la decisión ADR-021 (derivado de criteria.decision_id; bloqueante). | ADR-021 |
| CRIT:LEVEL1_DIRECT_WRITE | almacen_logico | Criterio verificable LEVEL1_DIRECT_WRITE (bloqueante) | Nodo de cobertura ADR-032: criterio LEVEL1_DIRECT_WRITE de la decisión ADR-000 (derivado de criteria.decision_id; bloqueante). | ADR-000 |
| CRIT:LEY9-L1 | almacen_logico | Criterio LEY9-L1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-071. | ADR-071 |
| CRIT:LEY9-L2 | almacen_logico | Criterio LEY9-L2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-071. | ADR-071 |
| CRIT:LEY9-L3 | almacen_logico | Criterio LEY9-L3 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-071. | ADR-071 |
| CRIT:LEY9-L4 | almacen_logico | Criterio LEY9-L4 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-071. | ADR-071 |
| CRIT:LEY9-L5 | almacen_logico | Criterio LEY9-L5 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-071. | ADR-071 |
| CRIT:LEY9-L6 | almacen_logico | Criterio LEY9-L6 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-071. | ADR-071 |
| CRIT:LEY9-L7 | almacen_logico | Criterio LEY9-L7 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-071. | ADR-071 |
| CRIT:LEY9-L8 | almacen_logico | Criterio LEY9-L8 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-071. | ADR-071 |
| CRIT:LEY9-L9 | almacen_logico | Criterio LEY9-L9 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-071. | ADR-071 |
| CRIT:MANIFEST_SIGNATURE_INVALID | almacen_logico | Criterio verificable MANIFEST_SIGNATURE_INVALID (bloqueante) | Nodo de cobertura ADR-032: criterio MANIFEST_SIGNATURE_INVALID de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:MCP_UNAUTHORIZED | almacen_logico | Criterio verificable MCP_UNAUTHORIZED (bloqueante) | Nodo de cobertura ADR-032: criterio MCP_UNAUTHORIZED de la decisión ADR-011 (derivado de criteria.decision_id; bloqueante). | ADR-011 |
| CRIT:MEMORIA_ANCLA_ROTA | almacen_logico | Criterio verificable MEMORIA_ANCLA_ROTA (bloqueante) | Nodo de cobertura ADR-032: criterio MEMORIA_ANCLA_ROTA de la decisión ADR-018 (derivado de criteria.decision_id; bloqueante). | ADR-018 |
| CRIT:MEMORIA_NO_EJECUTA | almacen_logico | Criterio verificable MEMORIA_NO_EJECUTA (bloqueante) | Nodo de cobertura ADR-032: criterio MEMORIA_NO_EJECUTA de la decisión ADR-018 (derivado de criteria.decision_id; bloqueante). | ADR-018 |
| CRIT:MEMORIA_QUERY_ONLY | almacen_logico | Criterio verificable MEMORIA_QUERY_ONLY (bloqueante) | Nodo de cobertura ADR-032: criterio MEMORIA_QUERY_ONLY de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:META_ANCLA_ROTA | almacen_logico | Criterio verificable META_ANCLA_ROTA (bloqueante) | Nodo de cobertura ADR-032: criterio META_ANCLA_ROTA de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:MODE_UNDECLARED | almacen_logico | Criterio verificable MODE_UNDECLARED (bloqueante) | Nodo de cobertura ADR-032: criterio MODE_UNDECLARED de la decisión PDR-005 (derivado de criteria.decision_id; bloqueante). | PDR-005 |
| CRIT:MT-CONTEXTO-HONESTO | almacen_logico | Criterio verificable MT-CONTEXTO-HONESTO (bloqueante) | Nodo de cobertura ADR-032: criterio MT-CONTEXTO-HONESTO de la decisión ADR-MICROTEST-CTX (derivado de criteria.decision_id; bloqueante). | ADR-MICROTEST-CTX |
| CRIT:N1_BASELINE_MISSING | almacen_logico | Criterio verificable N1_BASELINE_MISSING (bloqueante) | Nodo de cobertura ADR-032: criterio N1_BASELINE_MISSING de la decisión PDR-008 (derivado de criteria.decision_id; bloqueante). | PDR-008 |
| CRIT:NUMBERING_GAP | almacen_logico | Criterio verificable NUMBERING_GAP (advertencia) | Nodo de cobertura ADR-032: criterio NUMBERING_GAP de la decisión ADR-001 (derivado de criteria.decision_id; advertencia). | ADR-001 |
| CRIT:ONBOARDING_AUTORIZADO | almacen_logico | Criterio verificable ONBOARDING_AUTORIZADO (bloqueante) | Nodo de cobertura ADR-032: criterio ONBOARDING_AUTORIZADO de la decisión ADR-016 (derivado de criteria.decision_id; bloqueante). | ADR-016 |
| CRIT:PATTERN_ORIGEN_GOBERNADO | almacen_logico | Criterio verificable PATTERN_ORIGEN_GOBERNADO (bloqueante) | Nodo de cobertura ADR-032: criterio PATTERN_ORIGEN_GOBERNADO de la decisión ADR-018 (derivado de criteria.decision_id; bloqueante). | ADR-018 |
| CRIT:PREFLIGHT_EVIDENCE_COMPLETA | almacen_logico | Criterio verificable PREFLIGHT_EVIDENCE_COMPLETA (bloqueante) | Nodo de cobertura ADR-032: criterio PREFLIGHT_EVIDENCE_COMPLETA de la decisión ADR-010 (derivado de criteria.decision_id; bloqueante). | ADR-010 |
| CRIT:PRINCIPLE_BROKEN | almacen_logico | Criterio verificable PRINCIPLE_BROKEN (bloqueante) | Nodo de cobertura ADR-032: criterio PRINCIPLE_BROKEN de la decisión PDR-000 (derivado de criteria.decision_id; bloqueante). | PDR-000 |
| CRIT:PROCESS_FANOUT_EXCEEDED | almacen_logico | Criterio verificable PROCESS_FANOUT_EXCEEDED (advertencia) | Nodo de cobertura ADR-032: criterio PROCESS_FANOUT_EXCEEDED de la decisión ADR-013 (derivado de criteria.decision_id; advertencia). | ADR-013 |
| CRIT:PROTOCOLO_PUBLICACION | almacen_logico | Criterio verificable PROTOCOLO_PUBLICACION (bloqueante) | Nodo de cobertura ADR-032: criterio PROTOCOLO_PUBLICACION de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:PUERTA_NO_CANONICA | almacen_logico | Criterio verificable PUERTA_NO_CANONICA (bloqueante) | Nodo de cobertura ADR-032: criterio PUERTA_NO_CANONICA de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:README_DRIFT | almacen_logico | Criterio verificable README_DRIFT (advertencia) | Nodo de cobertura ADR-032: criterio README_DRIFT de la decisión PDR-005 (derivado de criteria.decision_id; advertencia). | PDR-005 |
| CRIT:RECORD_SCHEMA_INVALID | almacen_logico | Criterio verificable RECORD_SCHEMA_INVALID (bloqueante) | Nodo de cobertura ADR-032: criterio RECORD_SCHEMA_INVALID de la decisión ADR-001 (derivado de criteria.decision_id; bloqueante). | ADR-001 |
| CRIT:REEXECUTION_WASTE | almacen_logico | Criterio verificable REEXECUTION_WASTE (advertencia) | Nodo de cobertura ADR-032: criterio REEXECUTION_WASTE de la decisión PDR-001 (derivado de criteria.decision_id; advertencia). | PDR-001 |
| CRIT:REPOSITORY_BYPASS | almacen_logico | Criterio verificable REPOSITORY_BYPASS (bloqueante) | Nodo de cobertura ADR-032: criterio REPOSITORY_BYPASS de la decisión ADR-009 (derivado de criteria.decision_id; bloqueante). | ADR-009 |
| CRIT:ROLE_SIMULATED | almacen_logico | Criterio verificable ROLE_SIMULATED (bloqueante) | Nodo de cobertura ADR-032: criterio ROLE_SIMULATED de la decisión PDR-002 (derivado de criteria.decision_id; bloqueante). | PDR-002 |
| CRIT:ROOT_MISMATCH | almacen_logico | Criterio verificable ROOT_MISMATCH (bloqueante) | Nodo de cobertura ADR-032: criterio ROOT_MISMATCH de la decisión ADR-002 (derivado de criteria.decision_id; bloqueante). | ADR-002 |
| CRIT:SCHEMA_FUTURE_REJECTED | almacen_logico | Criterio verificable SCHEMA_FUTURE_REJECTED (bloqueante) | Nodo de cobertura ADR-032: criterio SCHEMA_FUTURE_REJECTED de la decisión ADR-017 (derivado de criteria.decision_id; bloqueante). | ADR-017 |
| CRIT:SCOPE_CREEP | almacen_logico | Criterio verificable SCOPE_CREEP (advertencia) | Nodo de cobertura ADR-032: criterio SCOPE_CREEP de la decisión ADR-014 (derivado de criteria.decision_id; advertencia). | ADR-014 |
| CRIT:SCOPE_LIMITS_DECLARED | almacen_logico | Criterio verificable SCOPE_LIMITS_DECLARED (bloqueante) | Nodo de cobertura ADR-032: criterio SCOPE_LIMITS_DECLARED de la decisión ADR-014 (derivado de criteria.decision_id; bloqueante). | ADR-014 |
| CRIT:SEQUENCE_BYPASS | almacen_logico | Criterio verificable SEQUENCE_BYPASS (bloqueante) | Nodo de cobertura ADR-032: criterio SEQUENCE_BYPASS de la decisión PDR-001 (derivado de criteria.decision_id; bloqueante). | PDR-001 |
| CRIT:SIGNATURE_INVALID | almacen_logico | Criterio verificable SIGNATURE_INVALID (bloqueante) | Nodo de cobertura ADR-032: criterio SIGNATURE_INVALID de la decisión ADR-002 (derivado de criteria.decision_id; bloqueante). | ADR-002 |
| CRIT:SILENT_RETIRE | almacen_logico | Criterio verificable SILENT_RETIRE (bloqueante) | Nodo de cobertura ADR-032: criterio SILENT_RETIRE de la decisión PDR-003 (derivado de criteria.decision_id; bloqueante). | PDR-003 |
| CRIT:SIN LENGUAJE EN MEMORIA | almacen_logico | Criterio verificable SIN LENGUAJE EN MEMORIA (bloqueante) | Nodo de cobertura ADR-032: criterio SIN LENGUAJE EN MEMORIA de la decisión ADR-018 (derivado de criteria.decision_id; bloqueante). | ADR-018 |
| CRIT:SIN_AMNISTIAS_FASE8 | almacen_logico | Criterio verificable SIN_AMNISTIAS_FASE8 (bloqueante) | Nodo de cobertura ADR-032: criterio SIN_AMNISTIAS_FASE8 de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:SKILL_ON_PROBATION_WRITE | almacen_logico | Criterio verificable SKILL_ON_PROBATION_WRITE (bloqueante) | Nodo de cobertura ADR-032: criterio SKILL_ON_PROBATION_WRITE de la decisión PDR-004 (derivado de criteria.decision_id; bloqueante). | PDR-004 |
| CRIT:SKILL_UNAUTHORIZED | almacen_logico | Criterio verificable SKILL_UNAUTHORIZED (bloqueante) | Nodo de cobertura ADR-032: criterio SKILL_UNAUTHORIZED de la decisión ADR-006 (derivado de criteria.decision_id; bloqueante). | ADR-006 |
| CRIT:SOURCE_CITATION_MISSING | almacen_logico | Criterio verificable SOURCE_CITATION_MISSING (bloqueante) | Nodo de cobertura ADR-032: criterio SOURCE_CITATION_MISSING de la decisión ADR-005 (derivado de criteria.decision_id; bloqueante). | ADR-005 |
| CRIT:SSOT_META_STALE | almacen_logico | Criterio verificable SSOT_META_STALE (bloqueante) | Nodo de cobertura ADR-032: criterio SSOT_META_STALE de la decisión ADR-010 (derivado de criteria.decision_id; bloqueante). | ADR-010 |
| CRIT:STATE_CHANGED_MID_VALIDATION | almacen_logico | Criterio verificable STATE_CHANGED_MID_VALIDATION (bloqueante) | Nodo de cobertura ADR-032: criterio STATE_CHANGED_MID_VALIDATION de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:STATE_OUTDATED | almacen_logico | Criterio verificable STATE_OUTDATED (bloqueante) | Nodo de cobertura ADR-032: criterio STATE_OUTDATED de la decisión ADR-010 (derivado de criteria.decision_id; bloqueante). | ADR-010 |
| CRIT:STATE_UNKNOWN | almacen_logico | Criterio verificable STATE_UNKNOWN (bloqueante) | Nodo de cobertura ADR-032: criterio STATE_UNKNOWN de la decisión ADR-001 (derivado de criteria.decision_id; bloqueante). | ADR-001 |
| CRIT:STORE_WRITER_UNDECLARED | almacen_logico | Criterio verificable STORE_WRITER_UNDECLARED (bloqueante) | Nodo de cobertura ADR-032: criterio STORE_WRITER_UNDECLARED de la decisión ADR-007 (derivado de criteria.decision_id; bloqueante). | ADR-007 |
| CRIT:SUPERSEDE_MISSING | almacen_logico | Criterio verificable SUPERSEDE_MISSING (advertencia) | Nodo de cobertura ADR-032: criterio SUPERSEDE_MISSING de la decisión ADR-001 (derivado de criteria.decision_id; advertencia). | ADR-001 |
| CRIT:TEST_STATE_INVALID | almacen_logico | Criterio verificable TEST_STATE_INVALID (bloqueante) | Nodo de cobertura ADR-032: criterio TEST_STATE_INVALID de la decisión PDR-003 (derivado de criteria.decision_id; bloqueante). | PDR-003 |
| CRIT:TIMEOUT_AS_PASS | almacen_logico | Criterio verificable TIMEOUT_AS_PASS (bloqueante) | Nodo de cobertura ADR-032: criterio TIMEOUT_AS_PASS de la decisión PDR-003 (derivado de criteria.decision_id; bloqueante). | PDR-003 |
| CRIT:TRIGGER_INVENTORY_MISMATCH | almacen_logico | Criterio verificable TRIGGER_INVENTORY_MISMATCH (bloqueante) | Nodo de cobertura ADR-032: criterio TRIGGER_INVENTORY_MISMATCH de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:TX_TOKEN_FORGERY | almacen_logico | Criterio verificable TX_TOKEN_FORGERY (bloqueante) | Nodo de cobertura ADR-032: criterio TX_TOKEN_FORGERY de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:UNDECLARED_FLOW | almacen_logico | Criterio verificable UNDECLARED_FLOW (bloqueante) | Nodo de cobertura ADR-032: criterio UNDECLARED_FLOW de la decisión PDR-000 (derivado de criteria.decision_id; bloqueante). | PDR-000 |
| CRIT:UNDECLARED_HUMAN_POINT | almacen_logico | Criterio verificable UNDECLARED_HUMAN_POINT (bloqueante) | Nodo de cobertura ADR-032: criterio UNDECLARED_HUMAN_POINT de la decisión PDR-006 (derivado de criteria.decision_id; bloqueante). | PDR-006 |
| CRIT:USAGE_DOUBLE_LOG | almacen_logico | Criterio verificable USAGE_DOUBLE_LOG (bloqueante) | Nodo de cobertura ADR-032: criterio USAGE_DOUBLE_LOG de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:USAGE_VEREDICTO_JUEZ | almacen_logico | Criterio verificable USAGE_VEREDICTO_JUEZ (bloqueante) | Nodo de cobertura ADR-032: criterio USAGE_VEREDICTO_JUEZ de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:USO_GOBERNADO_V4 | almacen_logico | Criterio verificable USO_GOBERNADO_V4 (bloqueante) | Nodo de cobertura ADR-032: criterio USO_GOBERNADO_V4 de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:USO_RETROACTIVO_CONVERGENTE | almacen_logico | Criterio verificable USO_RETROACTIVO_CONVERGENTE (bloqueante) | Nodo de cobertura ADR-032: criterio USO_RETROACTIVO_CONVERGENTE de la decisión ADR-020 (derivado de criteria.decision_id; bloqueante). | ADR-020 |
| CRIT:VEREDICTO_ESTRUCTURADO_HERRAMIENTAS | almacen_logico | Criterio verificable VEREDICTO_ESTRUCTURADO_HERRAMIENTAS (bloqueante) | Nodo de cobertura ADR-032: criterio VEREDICTO_ESTRUCTURADO_HERRAMIENTAS de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:VIEWS_ANCLA_ROTA | almacen_logico | Criterio verificable VIEWS_ANCLA_ROTA (bloqueante) | Nodo de cobertura ADR-032: criterio VIEWS_ANCLA_ROTA de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:VIEW_EDITED_BY_HAND | almacen_logico | Criterio verificable VIEW_EDITED_BY_HAND (bloqueante) | Nodo de cobertura ADR-032: criterio VIEW_EDITED_BY_HAND de la decisión ADR-010 (derivado de criteria.decision_id; bloqueante). | ADR-010 |
| CRIT:VIEW_PUBLICATION_BIJECTION | almacen_logico | Criterio verificable VIEW_PUBLICATION_BIJECTION (bloqueante) | Nodo de cobertura ADR-032: criterio VIEW_PUBLICATION_BIJECTION de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:VIEW_READ_FROM_PDF | almacen_logico | Criterio verificable VIEW_READ_FROM_PDF (bloqueante) | Nodo de cobertura ADR-032: criterio VIEW_READ_FROM_PDF de la decisión ADR-011 (derivado de criteria.decision_id; bloqueante). | ADR-011 |
| CRIT:VIEW_UNPUBLISHED_FILE | almacen_logico | Criterio verificable VIEW_UNPUBLISHED_FILE (advertencia) | Nodo de cobertura ADR-032: criterio VIEW_UNPUBLISHED_FILE de la decisión ADR-015 (derivado de criteria.decision_id; advertencia). | ADR-015 |
| CRIT:WAIVER_UNSIGNED | almacen_logico | Criterio verificable WAIVER_UNSIGNED (bloqueante) | Nodo de cobertura ADR-032: criterio WAIVER_UNSIGNED de la decisión PDR-007 (derivado de criteria.decision_id; bloqueante). | PDR-007 |
| CRIT:WAL_MODE_OFF | almacen_logico | Criterio verificable WAL_MODE_OFF (bloqueante) | Nodo de cobertura ADR-032: criterio WAL_MODE_OFF de la decisión ADR-009 (derivado de criteria.decision_id; bloqueante). | ADR-009 |
| DEUDA-V52-CUSTODIA-01 | almacen_logico | Deuda: linaje V5.1 irrecuperable | Entidad para anclar la arista ADR-057→DEUDA (H06). | ADR-057 |
| DEUDA-V52-CUSTODIA-02 | almacen_logico | Deuda: llave en prosa (H-04) | Entidad para anclar arista (H07). | ADR-057 |
| DEUDA-V7-CICLO-REGISTRO | almacen_logico | Deuda: registro del ciclo | ≥4 filas audit_reasoning por tarea (G0..G6). | ADR-060 |
| DEUDA-V7-MOTOR-AST | almacen_logico | Deuda: hash AST del árbitro | Churn 16,4% medido; condición de cierre: enmienda con motor mutable. | ADR-060 |
| DEUDA-V7-PROOF-GSH | almacen_logico | Deuda: proof ligado a estado | battery_proof.gsh == state_hash_before; exige motor mutable. | ADR-060 |
| E1 | entidad_externa | Cliente | Entrega requerimientos solo en el formato estricto validado; lo que no valida se rechaza con motivo exacto (ADR-005) | ADR-005 |
| E2 | entidad_externa | Propietario | Resuelve puntos humanos declarados; firma waivers y enmiendas constitucionales (PDR-006); escribe la resolución firmada en D9 (ADR-013) | PDR-006 |
| E3 | entidad_externa | Autoridad externa | Ancla raíces Merkle con frescura máxima; un ancla vencido no respalda nada (ADR-002) | ADR-002 |
| E4 | entidad_externa | Ecosistema técnico | Provee lenguajes y servicios; se accede solo por adaptadores con contrato (ADR-008) | ADR-008 |
| ORQ-FLUJO-SECUENCIAL | rol | Orquestación secuencial 3-5 roles × 2 pasadas (ADR-043) | protocolo vivo de PDR-001: roles por el carril B, JSON acumulativo encadenado por id_padre, evaluador≠evaluado (ADR-044), cadena blindada (ADR-045) | ADR-043 |
| P-CONSTRUCCION-PLANES-001 | almacen_logico | Almacén lógico del patrón P-CONSTRUCCION-PLANES-001 (bóveda ADR-046) — visible en el grafo | Forma de construcción de planes (Parte 0 verificación→consecuencia, sandbox² A==B, puerta, corrida única, 0 retiradas, negativas, T.11/T.12, FIX_REPORT antes de publicar) declarada como entidad porque las decisiones la citan como objeto de anclaje (H06/H07) | ADR-046 |
| P-INTEGRIDAD-DECISION-001 | almacen_logico | Almacén lógico del patrón P-INTEGRIDAD-DECISION-001 (bóveda ADR-050) — visible en el grafo | Separación de funciones con jerarquía probatoria (I1-I8: proponente≠evaluador, jerarquía probatoria, anti-autorreferencia, TECHO con medición, jurisdicción reservada, no-mutación demostrable, borradores hasta evaluador distinto, red-team obligatorio) declarada como entidad porque las decisiones la citan como objeto de anclaje (H06/H07) | ADR-050 |
| README_MICROTEST.md | almacen_logico | readme-microtest | Documento de lectura del micro-test (raíz del paquete): declara el supuesto de la fase de veredicto por contexto (onboardeado exige VERDE 35/35; semilla/parcial, cero regresión de seguridad/estructura con dominio fuera de alcance) y la tabla de cómo leer ok:false. Viaja en taller, núcleo evolutivo y proyectos derivados, anclado BAJO FIRMA en el pliego del manifiesto (PLIEGO_ARCHIVOS): reprogramar la interpretación del comprador sin re-firmar es el vector S1 cerrado. | ADR-MICROTEST-CTX |
| TGD | rol | TGD (el taller) | El taller completo actuando como un proceso único frente al mundo: frontera del sistema en el nivel 0 (E1↔TGD, TGD↔E2/E3/E4). Declarado en el SSoT para retirar la whitelist hardcodeada del validador y del generador de vistas (pseudo-nodo, auditoría fase 4). | ADR-010 |
| docs_f15.py | almacen_logico | Regenerador documental F15 | Herramienta externa declarada ante el gate de absorción (capability_declare): la documentación de 05_ es vista regenerada del estado vivo (ADR-010) | ADR-026 |
| elements | almacen_logico | Tabla elements (átomos §7) | Artefacto lógico: la tabla gobernada del diccionario de átomos. Declarado como entidad para que la arista elements -afecta-> flows tenga extremos declarados (H06) | ADR-010 |
| entrada del ciclo | entidad_externa | entrada del ciclo | La consigna que abre el turno de P4.1 (PDR-001): frontera del ciclo de agentes en el nivel 3. Declarada en el SSoT para retirar la whitelist hardcodeada del validador (pseudo-nodo, auditoría fase 4). | PDR-001 |
| flows | almacen_logico | Tabla flows (diccionario de flujos) | Artefacto lógico: la tabla gobernada del diccionario de flujos por nivel. Declarado como entidad para que las aristas flows -afecta-> vistas y elements -afecta-> flows tengan extremos declarados (H06) | ADR-010 |
| motor_v8 | almacen_logico | Linaje de evolución V8 | Este taller: el motor muta bajo ley (ADR-061). | ADR-061 |
| padre_t14_congelado | almacen_logico | Linaje de referencia inmutable T14 | Copia byte a byte del T14 (342, 6cbfa041…, motor sha256-concat fe256c35…, solo lectura). Referencia de toda comparación de motor (ADR-056). | ADR-056 |
| padre_v5_2 | almacen_logico | Linaje de trabajo V5.2 | Taller de trabajo F22-Q-V5.2, nacido del congelado; muta SOLO por la puerta. | ADR-056 |
| padre_v7 | almacen_logico | Tronco sucesor V7 | Linaje de trabajo continuo desde padre_v5_2 (371); motor 43/43 byte-idéntico al congelado; muta solo por la puerta bajo el ciclo de 7 puertas (ADR-060). | ADR-059 |
| padre_v8_datos | almacen_logico | Tronco de datos V8 | Motor byte-idéntico al congelado; datos del taller. | ADR-061 |
| propietario-evaluador@f22qt14 | rol | Evaluador de dominio multimedia_usb | evaluador de dominio multimedia_usb · nivel medicion_reproducible · instrumentos: sha256 de las 6 fuentes (00-VISION..05-DISENO), conteo de identificadores MM/DU/INT/SEG/CAL/R medidos en Parte 0, cotejos SQL ejecutados por M3 sobre la ingesta · nivel probatorio medicion_reproducible | ADR-T14-MULTIMEDIA_USB-001 |
| tgd_amend.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-012 ADR-015 PDR-011 | ADR-010 |
| tgd_apply_change.py | almacen_logico | Módulo del motor (contrato v1 · 25 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-001 de contracts.refs_nivel1. | ADR-001 |
| tgd_audit.py | almacen_logico | Módulo del motor (contrato v1 · 10 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-014 de contracts.refs_nivel1. | ADR-014 |
| tgd_battery.py | almacen_logico | Módulo del motor (contrato v1 · 30 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-010 de contracts.refs_nivel1. | ADR-010 |
| tgd_battery_f10.py | almacen_logico | Módulo del motor (contrato v1 · 9 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-010 de contracts.refs_nivel1. | ADR-010 |
| tgd_battery_f11.py | almacen_logico | Módulo del motor (contrato v1 · 24 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-010 de contracts.refs_nivel1. | ADR-010 |
| tgd_battery_f11b.py | almacen_logico | Módulo del motor (contrato v1 · 15 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-010 de contracts.refs_nivel1. | ADR-010 |
| tgd_battery_f11c.py | almacen_logico | Módulo del motor (contrato v1 · 22 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-010 de contracts.refs_nivel1. | ADR-010 |
| tgd_battery_f11d.py | almacen_logico | Módulo del motor (contrato v1 · 19 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-010 de contracts.refs_nivel1. | ADR-010 |
| tgd_battery_f15.py | almacen_logico | Módulo del motor (contrato v1 · 7 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-026 de contracts.refs_nivel1. | ADR-026 |
| tgd_battery_f16.py | almacen_logico | Módulo del motor (contrato v1 · 12 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-027 de contracts.refs_nivel1. | ADR-027 |
| tgd_battery_f8.py | almacen_logico | Módulo del motor (contrato v1 · 17 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-012 de contracts.refs_nivel1. | ADR-012 |
| tgd_battery_f9.py | almacen_logico | Módulo del motor (contrato v1 · 5 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-010 de contracts.refs_nivel1. | ADR-010 |
| tgd_broker.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-011 ADR-012 ADR-015 | ADR-010 |
| tgd_check_54.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-027 ADR-042 ADR-053 ADR-068 ADR-069 | ADR-027 |
| tgd_checks_v2.py | almacen_logico | Módulo del motor (contrato v1 · 21 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-004 de contracts.refs_nivel1. | ADR-004 |
| tgd_common.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-001 ADR-003 ADR-010 ADR-012 ADR-015 | ADR-001 |
| tgd_connections_check.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-039 | ADR-010 |
| tgd_connections_index.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-039 | ADR-010 |
| tgd_contract_scan.py | almacen_logico | contract-scan | Herramienta del motor declarada como entidad (precedente ADR-012 -autoriza-> tgd_validate.py, H06): el Contract-First que ancla los contratos AST de cada archivo del motor. Madurado por la herencia agnóstica v11.1: sincronizar() cierra su changeset con el juez (changeset_outcome, NEW-06) y retira por event sourcing los contratos de archivos retirados del motor. | ADR-003 |
| tgd_diagnostic_check.py | almacen_logico | checks_diagnosticos_c07 | Herramienta externa declarada ante el gate de absorción (capability_declare): checks 45/46/47: práctica→gate de C07 — DIAGNOSTIC_VERIFIED, FIX_REPORTED, HIJO-VERIFICADO (límite F13 de tgd_validate.py) | ADR-043 |
| tgd_dict_check.py | almacen_logico | Módulo del motor (contrato v1 · 3 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-010 de contracts.refs_nivel1. | ADR-010 |
| tgd_evolve.py | almacen_logico | Módulo del motor (contrato v1 · 5 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-016 de contracts.refs_nivel1. | ADR-016 |
| tgd_ficticio.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-033 | ADR-033 |
| tgd_generate_estado.py | almacen_logico | generate-estado | Generador determinista de la documentación de estado epistémico por capacidad (5 clases cerradas, anclas GSH/firma/changeset máximo, digest por sección, --verificar FRESCO/STALE). Lectura renderizada de la base y del manifiesto vigente; no escribe en la base (no es publicación). | ADR-028 |
| tgd_generate_project_docs.py | almacen_logico | generate-project-docs | Herramienta del motor declarada como entidad (precedente ADR-012 -autoriza-> tgd_validate.py, H06): el generador de expedientes de proyecto — documentación de dominio (PROYECTO_*.md + VERIFICACION_*.md) como función pura del SSoT para CUALQUIER decisión (--decision <ID>): dominio descubierto por tablas, determinismo render doble, cotejo SQL exacto. Herencia agnóstica v11.1 absorbida del demostrador comercial. | ADR-010 |
| tgd_generate_views.py | almacen_logico | Módulo del motor (contrato v1 · 13 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-001 de contracts.refs_nivel1. | ADR-001 |
| tgd_graph.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-033 | ADR-033 |
| tgd_init.py | almacen_logico | Módulo del motor (contrato v1 · 1 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-001 de contracts.refs_nivel1. | ADR-001 |
| tgd_jev_api.py | almacen_logico | jev-v2-api | Herramienta externa declarada ante el gate de absorción (capability_declare): Agente real de enrutamiento por inferencia externa con contexto RAG (API de Decisiones TypeSafe JEV 1.14; mock local en batería: cero tokens) | ADR-021 |
| tgd_manifest.py | almacen_logico | Módulo del motor (contrato v1 · 3 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-002 de contracts.refs_nivel1. | ADR-002 |
| tgd_memory.py | almacen_logico | Módulo del motor (contrato v1 · 11 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-017 de contracts.refs_nivel1. | ADR-017 |
| tgd_memory_compiler.py | almacen_logico | Módulo del motor (contrato v1 · 5 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-017 de contracts.refs_nivel1. | ADR-017 |
| tgd_microtest_f11.py | almacen_logico | microtest-f11 | Herramienta externa declarada ante el gate de absorción (capability_declare): Prueba de 5 minutos del núcleo: sandbox desechable, ataques E1-E6, happy path del bóker, GSH pre/post, scoreboard JSON (plan maestro §5) | ADR-010 |
| tgd_obs.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-033 ADR-037 ADR-038 | ADR-010 |
| tgd_orchestrator.py | almacen_logico | Módulo del motor (contrato v1 · 9 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-015 de contracts.refs_nivel1. Orquestador del cierre canónico de fase (F22-Q-T12 FASE 1, Opción B). | ADR-015 |
| tgd_package.py | almacen_logico | Módulo del motor (contrato v1 · 4 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-010 de contracts.refs_nivel1. | ADR-010 |
| tgd_pattern_arbiter.py | almacen_logico | Módulo del motor (contrato v1 · 24 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-027 de contracts.refs_nivel1. | ADR-027 |
| tgd_preflight.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 | ADR-010 |
| tgd_restore.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-038 | ADR-010 |
| tgd_sandbox.py | almacen_logico | Sandbox² nativo | Herramienta externa declarada ante el gate de absorción (capability_declare): certificación A==B de specs de riesgo antes de la puerta (promoción del prototipo F14, ADR-026 §1) | ADR-026 |
| tgd_sanitize.py | almacen_logico | Módulo del motor (contrato v1 · 4 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-010 de contracts.refs_nivel1. | ADR-010 |
| tgd_seed_data.py | almacen_logico | Módulo del motor (contrato v1 · 1 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-000 de contracts.refs_nivel1. | ADR-000 |
| tgd_tasks_check.py | almacen_logico | tgd_tasks_check.py | Check TASKS de gobernanza (F22-L): reglas i-iii + horizonte p1 | ADR-039 |
| tgd_telemetry.py | almacen_logico | Módulo del motor (contrato v1 · 22 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-015 de contracts.refs_nivel1. | ADR-015 |
| tgd_trigger_engine.py | almacen_logico | Herramienta de auditoría del taller (anclada F4) | Nodo de cobertura del ancla F4 (ADR-053): motor de triggers adversariales con journal anti-cascada (FASE 3, dictamen c.1-c.5); vive en 06_Herramientas_Auditor, fuera del core; ahora bajo firma del manifiesto (HERRAMIENTAS_ANCLA_ROTA) | ADR-053 |
| tgd_validate.py | almacen_logico | Validador forense (P6.1) | Artefacto lógico: el script del juez. Declarado como entidad para que la arista ADR-012 -autoriza-> tgd_validate.py tenga extremo declarado (H06): la edición del validador exige enmienda previa desde ADR-012 | ADR-012 |
| tgd_view_progreso.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-027 ADR-070 | ADR-010 |
| vistas | almacen_logico | Vistas publicadas | Artefacto lógico: los documentos generados (tríada, mermaid, README) publicados en 03_Documentacion_Vistas; su registro con sha256 vive en la tabla views. Declarado como entidad para que las aristas del grafo que lo citan (ADR-010 autoriza, D1 afecta, flows afecta) tengan extremo declarado (H06) | ADR-010 |

## Deudas declaradas (PDR-007)

| Id | Hallazgo | Categoría | Motivo | Fecha | Plazo | Estado |
|---|---|---|---|---|---|---|
| DEUDA-A10-H02 | A10-H02 (Auditor 10): la sección valores_externos del FIX_REPORT_PHASE_9.json cita los 4 valores externos PRE-changeset #105 en vez de los re-publicados | errata_documental | El FIX_REPORT_PHASE_9.json (canal del handoff, FUERA del zip del taller — desviación D10-01: el archivo no viaja en el paquete ni fue recibido) quedó citando GSH 66c0b568…, HMAC b28b3b51…, zip 23ae7040… (1323258 bytes) y núcleo 9742c6fc…, la línea base PRE-#105, en vez de los vigentes cbf98b3c…, d052c392…, 7a73f636… (1332580 bytes) y 942b7661…. Los valores correctos están publicados en VALORES_EXTERNOS_FASE_9.txt (canal separado); el riesgo residual es un cotejo contra el FIX_REPORT (no contra el canal) que reporte un falso no-coincide. Errata declarada por la puerta: meta ERRATA_A10_H02 (ssot_meta, firmada por el manifiesto) + FIX_REPORT_PHASE_10.json §errata_a10_h02 + VALORES_EXTERNOS_FASE_10.txt. Severidad BAJA (cosmetética documental, hallazgo del Auditor 10). Cierre fase 10: errata declarada por la puerta (cs#107, meta ERRATA_A10_H02 firmada) y publicada en FIX_REPORT_PHASE_10.json §errata_a10_h02, que viaja en el zip del taller v10 y en la entrega por canal separado (desviación D10-01 cerrada). | 2026-11-04 | — | cerrada |
| DEUDA-A10-H03 | A10-H03 (Auditor 10): la prosa del paquete declara «189 archivos» y el zip del taller v9 contiene 190 (3893171 bytes sin comprimir) | errata_documental | Conteo desfasado en la prosa de entregables del canal externo (FIX_REPORT de fase 9 y VALORES_EXTERNOS): declaraba 189 archivos cuando el zip v9 contiene 190 (un archivo de log añadido en la re-publicación del changeset #105 sin actualizar la prosa, según evidencia del Auditor 10). El sha256 del zip (7a73f636…) ancla el contenido real, así que no hay manipulación — solo prosa desfasada. Corrección en la publicación de fase 10: el conteo lo calcula el motor (MANIFEST.json del paquete, campo archivos) y el conteo real del zip v10 se declara en VALORES_EXTERNOS_FASE_10.txt (canal separado) y FIX_REPORT_PHASE_10.json §errata_a10_h03. Severidad BAJA (cosmetética, hallazgo del Auditor 10). Cierre fase 10: regla declarada por la puerta (cs#109): el conteo lo calcula el MOTOR (MANIFEST.json campo archivos); la publicación v10 mide el conteo real del zip con unzip -l y lo declara en VALORES_EXTERNOS_FASE_10.txt (canal separado) — sin números a mano (ADR-002). | 2026-11-04 | — | cerrada |
| DEUDA-A12-N01 | A12-N01 (Auditor 12): preparar_schema_v3/v4 pisoteaban SCHEMA_VERSION hacia abajo en cada abrir_tx (5→3→4); el canal externo v11.2 declaraba SCHEMA_VERSION=5 sobre bytes que traen '4' (AT-13: downgrade vivo demostrado). Ningún check del juez lo detectaba. | cadena_estado | Cerrada en el motor por los fixes de fase 12 (anclaje monótono de versión en v3/v4/v5/v6); falta el check nuevo SCHEMA_VERSION_MONOTONA (verificación 36) por enmienda. · Cierre de fase 13 (Diseñador 13, changeset #163): check 36 SCHEMA_VERSION_MONOTONA implementado en el módulo del validador (46876 B, bajo 48000: sin necesidad del techo 52 KiB ni de mover helpers); AT-13 re-run sobre copia con veredicto REPRODUCIDO (log de la fase 13 AT-13 re-run); aserciones de batería actualizadas a 36/36 por esta enmienda (REGLA 2 del plan). | 2026-11-05 | fase 12 (Diseñador 12) | cerrada |
| DEUDA-A12-N02 | A12-N02 (Auditor 12): jev_evaluations declarado 'régimen TABLAS_DIARIO, guard total' por la migración v5c (#123) pero nunca añadido a TABLAS_DIARIO: 0 disparadores, INSERT/UPDATE crudo sin traza. AT-16c: mutación silenciosa de un veredicto JEV pasa validate VERDE 35/35. | escritura_gobernada | Cerrada por fase 12: jev_evaluations entra a TABLAS_DIARIO (guard total NEW-01 converge sus disparadores). · Cierre de fase 13 (Diseñador 13, changeset #161): guard total verificado en vivo sobre v13 — 87 disparadores sobre 29 tablas (12 diarios: jev_evaluations incluido desde #156); re-run de AT-16: INSERT y UPDATE crudo sobre el diario de JEV BLOQUEADOS por el guard de sesión del motor, validate VERDE 35/35 tras el intento (log fase13/AT-16_rerun_v13.log). | 2026-11-05 | fase 12 (Diseñador 12) | cerrada |
| DEUDA-A12-N03 | A12-N03 (Auditor 12): EVID_VIVAS solo excluía por componente de DIRECTORIO; las entradas por nombre de archivo (preflight_rejected.jsonl, microtest_scoreboard.json, log_microtest_onboordeado.txt) quedaban ANCLADAS contra su declaración de evidencia viva — re-corre el comprador el caso onboardeado documentado y NEW-02 cae (AT-18: 34/35). | desincronizacion_publicaciones | Cerrada por fase 12: _hash_evidencia_estable excluye también por nombre de archivo; requiere re-publicación del manifiesto. · Cierre de fase 13 (Diseñador 13, changeset #161): EVID_VIVAS excluye por directorio Y por nombre (enmienda #155); re-run de AT-18 sobre v13: re-corrida del caso onboordeado (test descubierto por glob, cero literales de nombre) → ok:true VERDE 35/35, manifiesto sin ruptura (log fase13/AT-18_rerun_v13.log). | 2026-11-05 | fase 12 (Diseñador 12) | cerrada |
| DEUDA-A13-C01 | A13-C01 (Auditor 13): holgura de 12 B en el módulo de checks del juez (47988/48000 B) | techo_f13 | RESUELTA COMO TECHO POR ADR-023 (decisión del Propietario): el límite sube a 53248 B (52 KiB) con nota en el motivo del changeset que lo use. El check 36 (P6) queda autorizado sin mover helpers primero; el archivo debe declarar en el motivo por qué supera 48000 B si lo hace. Este registro actualiza el estado de la deuda a la luz del ADR. | 2026-11-06 | cerrada como techo por ADR-023 (fase 13) | cerrada |
| DEUDA-A13-N03 | A13-N03 (Auditor 13): el validador JSON citado por el FIX_REPORT 12 no viajaba en el paquete | reproducibilidad_prevuelo | Cierre en P5 de este mismo plan: el validador JSON v2 (25/25 selftest, del handoff del Auditor 13) se incorpora al paquete por la puerta con la regla de canal externo (todo JSON publicado pasa el validador). Registrada aquí para que el registro de deudas la refleje desde fase 13. · Cierre de fase 13 (Diseñador 13, changeset #162): el validador JSON v2 del Auditor 13 viaja EN el paquete (06_Herramientas_Auditor/validar_json_v2.py) — selftest 25/25 VERDE re-verificado sobre v13 (log fase13/validar_json_v2_selftest_v13.log) y regla de canal externo activa: todo JSON publicado pasa el validador (specs de fase 13: 5/5 valido:true; FIX_REPORT_PHASE_13.json del Auditor 13: valido:true). | 2026-11-06 | fase 13 (Diseñador 13) — P5 | cerrada |
| DEUDA-A13-N04 | A13-N04 (Auditor 13): diario de auditoría nativo no implementado — diseño validado 4/5 | diario_auditoria | Ataque que la demuestra: SELECT count(*) FROM sqlite_master WHERE name='audit_findings' → 0 (antes de este changeset). Este changeset #159 la cierra: DDL V7 EAGER + módulo tgd-audit + TABLAS_DIARIO+3 + contract_sync. Cierre verificado por criterios medibles 1-6 de PLAN_MAESTRO P2. La apertura y el cierre viajan en la MISMA spec para que la deuda exista en el registro con su ataque antes de constatarse cerrada (la cadena de cambiosets es la evidencia). | 2026-11-06 | fase 13 (Diseñador 13) — changeset #159 | cerrada |
| DEUDA-A13-N05 | A13-N05 (Auditor 13): hallazgo con hash falso no detectable (CR6: hash ffff… no cotejado por sistema alguno) | evidencia_anclada | Se cierra CON A13-N04 (changeset #159): el diario audit_findings persiste salida_hash por hallazgo y tgd-audit --verificar coteja cada hash contra el archivo de evidencia referenciado — el hash falso pasa a ser detectable por query. Primera prueba viva: la sesión de fase 13 (P4) registra ≥3 hallazgos REPRODUCIDO con hash cotejado contra archivo. | 2026-11-06 | fase 13 (Diseñador 13) — con el changeset #159 | cerrada |
| DEUDA-A13-N06 | A13-N06 (Auditor 13): hueco forense histórico 1-155 (157 changesets vs 2 specs en diario) | hueco_forense | Techo declarable, no deuda cerrable: reinsertar las specs históricas 1-155 sería reconstrucción (fabricar evidencia), no recuperación. Desde #156 toda spec viaja persistida (D11-06). Se formaliza como techo en el changeset de ADRs (P7). · Techo formalizado por ADR-025 (fase 13, changeset #164): hueco forense 1-155 declarado — 163 changesets vs 8 specs persistidas (la persistencia nació en #156); reinsertar sería fabricar evidencia. | 2026-11-06 | techo por ADR en fase 13 (P7) | revisada |
| DEUDA-A13-N07 | A13-N07 (Auditor 13): cronología de proceso del Diseñador no verificable (0 logs datados) | cronologia_proceso | Se cierra CON A13-N04 (changeset #159): audit_sessions exige ts_inicio/ts_fin por sesión y audit_reasoning ordena la cadena de decisiones con paso secuencial — la cronología fina del proceso pasa a ser una query. Las sesiones de fase 13 (P4 en adelante) nacen con timestamps. | 2026-11-06 | fase 13 (Diseñador 13) — con el changeset #159 | cerrada |
| DEUDA-D11-06 | A11-H06: la spec ACEPTADA no se persiste en el diario (changesets.cambios guarda solo el conteo de operaciones) | evidencia_viva | El dataset de fase 11 persiste la spec completa de todo RECHAZADO (carril A) y de todo retenido por JEV; para las aceptadas el hueco forense sigue abierto (confirmación del Auditor 10 t2_2 y A11-H08). Reparación propuesta: tabla diario changeset_spec con spec_sha256 + spec canónica comprimida, en el changeset que la acepta, con enmienda previa. Heredada íntegra por el Diseñador 12. · Cierre fase 12 (Diseñador 12, T-04/T-13): el diario changeset_spec (SCHEMA_V6) persiste la spec aceptada y la del aborto — qué entró por la puerta es una query (verificado: la spec del changeset #156 es recuperable por SELECT desde el diario; la del aborto de una spec sin operations también). | 2026-11-04 | fase 12+ | cerrada |
| DEUDA-D11-07 | A11-H05 residual: el guard total protege DML, no DDL — DROP TABLE fuera de la puerta se ejecuta | seguridad_perimetro | El bóker (#121) cierra este flanco POR GOBERNANZA (camino legítimo tokenizado con snapshot para SQL contra copia; el camino ilegítimo sigue detectado por validate ROJO y manifiesto que rehusa firmar). La prevención TOTAL exige el kernel de las propuestas 1–5 (aislamiento de proceso): fuera de alcance de F11, declarado en ADR-014 por esta enmienda. · Cierre fase 12 (Diseñador 12, T-05/T-13, PARCIAL POR DISEÑO): el autorizador de conexiones del motor deniega DDL fuera de las ventanas declaradas (verificado en AT-04b: denegado con código estable; migraciones y convergencia del guard íntegras — batería 87/87 y absorción 5/5 a ratio 1.05). La conexión cruda del atacante SIGUE ejecutando DDL por diseño: sigue siendo techo ⑤ del ADR-014, detectado post-hoc (validador ROJO y manifiesto que rehusa firmar). No maquillado: el residual es límite del modelo N6, no descuido del código. | 2026-11-04 | fase 12+ | cerrada |
| DEUDA-F20-H1 | H1 (F19-B · severidad ALTA): el GSH no cubre ssot_meta — dos meta_set distintos desde el mismo padre llegan al mismo GSH 67cadca9cde57489e3e25687f5dc1bcb89fe9399b2a76cb3bf7b09df828c36fc | cobertura_gsh | REPRODUCIDO en F20-A (copias h1a/h1b desde el estado #184): meta_set ALFA y meta_set BETA → mismo GSH final en ambas. Causa: la lista TABLES del dump canónico del motor no incluye ssot_meta; la contención de un meta_set falso vive hoy en evidencia viva re-derivable, no en el hash del estado | 2026-11-07 | condición de cierre: TABLES incluye ssot_meta (cambio de core, sandbox² obligatorio) O ADR explícito que declare que la contención de meta vive en evidencia viva | declarada |
| DEUDA-F20-H2 | H2 (F19-B · severidad MEDIA): la pared aprueba criteria como dict y la puerta aborta con TypeError — bug real entre dos componentes del mismo motor | inconsistencia_pared_puerta | REPRODUCIDO en F20-A (copia h2): spec con criteria dict → preflight APROBADO (exit 0) y amend TypeError string indices (exit 1, ROLLBACK TOTAL) | 2026-11-07 | condición de cierre: la pared rechaza la forma que la puerta no acepta, o la puerta acepta ambas formas | declarada |
| DEUDA-F20-H4 | H4 (F19-B · severidad BAJA): el juez escribe filas en su diario con cada corrida (H09, por diseño) — el verificador muta el diario que verifica | diario_juez_por_diseno | REPRODUCIDO en F20-A: diario del juez 14246 → 14284 filas (+38 AUDIT_OK por corrida) con GSH intacto b5243957dbafa7b4093016a44b6e5319d09d758035d88767dec39a08e6e2fb70 | 2026-11-07 | aceptada como deuda declarada — no requiere fix (H09 por diseño); registrar no es cerrar | declarada |
| DEUDA-F20-H5 | H5 (F19-B · severidad MEDIA): la telemetría de uso de patrones cesó en el changeset #118 — F17 y F18 operaron sin ella | telemetria_patrones | REPRODUCIDO en F20-A: MAX(changeset_id)=118 con 16 filas totales y 0 filas posteriores pese a 57 changesets aplicados después de #118 (últimos usos: PAT-RES-PUB-014 y PAT-GOB-DOM-005 en el cierre de la fase 10) | 2026-11-07 | condición de cierre: investigar por qué cesó y reactivar la telemetría de uso, o declarar aceptado por ADR | declarada |
| DEUDA-F21-G1 | el grafo de impacto no cubre deudas (0 de 32), criterios (0 de 167), claves de metadatos de estado (0 de 41) ni los cuatro módulos señalados por las deudas F20-A (pared, puerta, común y telemetría: 0 aristas activas) — el análisis de impacto de ADR-031 sobre ellos es no visible por diseño y vive solo en la declaración de la spec y en el diario | cobertura_grafo_impacto | REPRODUCIDO en F21 (I.1, salida cruda): SELECT de ids de deudas/criterios/metadatos contra las cuatro tablas de nodos → 0 solapamientos; SELECT de aristas activas sobre los cuatro módulos → 0 filas; el acoplamiento entre módulos vive en los contratos AST (conexiones por archivo), no en el grafo | 2026-11-07 | condición de cierre: extender los nodos declarados del grafo a deudas/criterios/metadatos/módulos del motor (cambio de core con sandbox cuadrado) o ADR explícito que declare aceptado el no visible por diseño | declarada |
| DEUDA-F22C-01 | la pared, la puerta y el árbitro cambian en este changeset y los PAT-FORM anclan hash de la pared/puerta: PATTERN_DRIFT_STALE hasta re-extraer | mantenimiento_patrones | remedio canónico P31: arbiter --escanear → --revalidar → re-publicación → validate VERDE; se ejecuta a continuación de este changeset | 2026-11-07 | — | declarada |
| DEUDA-F22F-01 | tgd_evolve.py abortaba con NEW-E: rastro del taller en tgd_generate_estado.py ('ADR-028') — el módulo se añadió en F18 sin entrar en la lista de excepciones del scan; el hijo no podía regenerarse (defecto preexistente declarado como F21-D2 y F22B-D3) | nucleo_limpio | el Vaciador Evolutivo exige núcleo universal (NEW-E) y mantiene una lista de excepciones documentales por módulo que cita ADRs normativos en cabecera; F18 añadió el generador de documentación de estado sin actualizar la lista [cerrada por este changeset: el módulo entra a la lista permitir con el precedente F18; evolve completa sin NEW-E, hijo regenerado y validado — evidencia en F22F_NEW-E_FIX.zip] | 2026-11-07 | — | cerrada |
| DEUDA-F22G-01 | la puerta, la pared y el Vaciador cambian en este changeset y 4 PAT-FORM-* anclan el hash de la puerta (7a4e0909…): el check 38 dará PATTERN_DRIFT_STALE hasta re-extraer | mantenimiento_patrones | remedio canónico P31 (ADR-027 §3 iii): arbiter --escanear (marca) → --revalidar (re-extrae con contract_sync y limpia) → re-publicación (views+manifest) → validate VERDE; se ejecuta a continuación de este changeset | 2026-11-07 | — | declarada |
| DEUDA-F22I-01 | la puerta, la pared, el validador y el derivador cambian en este changeset y los PAT-FORM anclan el hash de la puerta: PATTERN_DRIFT_STALE hasta re-extraer | mantenimiento_patrones | remedio canónico P31: arbiter --escanear → --revalidar → re-publicación → validate VERDE; se ejecuta a continuación de este changeset | 2026-11-07 | — | declarada |
| DEUDA-F22L-TECHO-56K | A39 | techo_contrato | Techo de contrato subido 53248→57344B y exports 30→34 para alojar la gobernanza de tareas (F22-L): revisar al próximo cambio de motor (precedente F13-TECHO-52K-NOTA). | 2026-11-07 | — | declarada |
| DEUDA-H11 | H11 | amnistia_de_tokens | 47 tokens usados en composiciones de REGISTROS §9 sin fila en elements (campos estructurales internos). Política de amnistía declarada en ADR-012: exigibles solo cuando un FLUJO los usa como componente. Deuda: cerrar el alfabeto de registros convirtiendo los campos estructurales recurrentes en átomos §7 o en literales de dominio tipados; el átomo modo_operacion está definido y sin uso (candidato a deprecación). · Techo formalizado por ADR-025 (fase 13): amnistía de 47 tokens estructurales — dict_check VERDE con amnistía §9 declarada; cerrar exige reescribir 47 composiciones REG. | 2026-11-02 | próximo ciclo de gobierno documental (P1) | revisada |
| DEUDA-H12 | H12 | fanout_de_proceso | P6 acumula 9 vecinos por flujos activos (5 in, 4 out), por encima del límite estético-funcamental de 8 (F13). El check PROCESS_FANOUT_EXCEEDED ya lo vigila como advertencia; el refactor (extraer el registro del veredicto ya existe como P6.3 y re-enrutar los flujos de nivel 1 hacia los subprocesos) queda como deuda con plazo. (Fase 4, auditoría de sanidad): el chequeo 4 del diccionario ahora exige que la deuda de fan-out NOMBRE al proceso concreto que amortiza (antes la mera existencia de DEUDA-H12 amortizaba a cualquier proceso excedido). P6 sigue con 9 vecinos por flujos cardinales del Nivel 1. | 2026-11-02 | refactor del gate del próximo ciclo Build | declarada |
| DEUDA-H15 | H15 | criptografia_declarativa | La criptografía declarada (Merkle RFC 6962, Ed25519 RFC 8032, anclaje RFC 3161, firma_humana, raiz_firmada) es prosa de ADRs y definiciones de diccionario: el motor no implementa ninguna función criptográfica. Los únicos hashes reales son sha256 de archivos y del dump canónico. El SSoT DOCUMENTA un taller con evidencia firmada; no lo OPERA todavía. La implementación queda como deuda explícita: hasta entonces, todo texto que cite firmas debe leerse como especificación, no como evidencia. (Fase 4, ADR-015): implementado HMAC-SHA256 con clave simétrica embebida en el motor — firma del manifiesto (NEW-02) y token de sesión TX_OWNER (NEW-01). Sigue siendo criptografía declarativa: sin gestión de claves ni firmas asimétricas operativas; la frontera completa está declarada en ADR-014. Pasa a 'revisada'. · Techo formalizado por ADR-025 (fase 13): criptografía declarativa — demostrado por AT-07 (VERDE fabricado, log sha256 aa1b07b7…); cierre real diferido con triggers T1-T4 (ADR-022). | 2026-11-02 | hoja de ruta de producción (post-skill de encauzamiento) | revisada |
| DEUDA-H16 | H16 | diario_residual | Con el ancla de prefijo del manifiesto firmado (ADR-015 enmienda fase 5), las filas del diario del juez AÑADIDAS tras la publicación (id > hasta_id) siguen siendo borrables sin detección: el event-sourcing vivo exige append posterior a la firma. Mitigación: cada publicación re-ancla hasta el último id (el vector F09 lo demuestra en copia). · Techo formalizado por ADR-025 (fase 13): diario residual por diseño event-sourcing — ancla de prefijo del manifiesto; compactar destruiría evidencia. | 2026-11-03 | cada publicación re-ancla; cierre real exige firma por bloque | revisada |
| DEUDA-H18 | NEW-A-residual | evidencia_viva | La evidencia VIVA de la fase en curso (04_Evidencia_Correcciones/tgd_logs_v5_fix: logs de aceptación y batería) se escribe DESPUÉS de cada publicación y no puede anclarse en el manifiesto que la precede — análoga al apéndice del diario (DEUDA-H16). Mitigación: cada publicación re-ancla la carpeta completa una vez congelada; el canal externo (hash del zip) cubre la entrega final. FASE 6: la evidencia viva pasa a tgd_logs_v6_fix/ (fase 6); tgd_logs_v5_fix quedó congelada y bajo ancla al cerrarse la fase 5. La zona sin ancla sigue siendo la falsificación más barata del paquete (los logs de la fase en curso son reescribibles sin re-firma) — declarada, no maquillada. · Techo formalizado por ADR-025 (fase 13): evidencia viva de la fase en curso — exclusiones EVID_VIVAS por directorio y nombre (protocolo de publicación). | 2026-11-03 | cada publicación re-ancla; revisar en fase 6 | revisada |
| DEUDA-H20 | H20 | nucleo_limpio | CORE-LIMPIO-ROJO-ESPERADO: el núcleo limpio nace con validate en ROJO esperado (los checks F/A exigen las filas de gobernanza del proyecto: P8, D1–D9, ADR-003, clave_caché…); el protocolo de onboarding (SKILL_TGD_ONBOARDING.md, paso 3) las crea por changesets y el ROJO se apaga con el mapeo. No es un defecto del motor: es el estado 'caos' hecho visible por diseño. FASE 7.5: el núcleo ya no nace en ROJO-esperado por datos ausentes en proyectos ajenos — la parametrización NEW-04/ADR-017 permite el veredicto completo con nombres propios (P19); el ROJO de origen del NÚCLEO recién vaciado (antes de su onboarding) sigue siendo el estado legítimo declarado. · Techo formalizado por ADR-025 (fase 13): núcleo ROJO-esperado al nacer — documentado en README_MICROTEST (interpretación por contexto, v11.2). | 2026-11-03 | — | revisada |
| DEUDA-H21 | ⑤b/H15 | identidad_de_operador | Deuda ABIERTA (ADR-014) que la Fase 7.5 NO cierra y declara: la memoria NO resuelve la identidad de operador y NO puede heredar la clave. Mitigación del lado memoria: la lista prohibida del compilador (ninguna clave viaja en la bóveda). La defensa sigue siendo el canal externo (ahora 4 valores: + sha256 de la bóveda). · Techo formalizado por ADR-025 (fase 13): identidad de operador declarativa — bloqueada por H15; cierre diferido con ADR-022 (triggers T1-T4). | 2026-11-03 | — | revisada |
| DEUDA-H22 | ⑥/META-6 | diario_sin_cuotas | Cuotas e índice completo del diario SIGUEN como deuda con plazo: la Fase 7.5 solo adelanta parcialmente el índice estructurado (pattern_upsert exige origen con referencia verificable); las cuotas de retención NO se maquillan como cerradas. | 2026-11-03 | — | declarada |
| DEUDA-H23 | La telemetría del motor es señal difícil de falsificar, no criptografía de operadores | identidad_de_operador | ADR-019 §10: la variante ⑤b (operador legítimo con la clave fabrica contenido) no la resuelve la telemetría; la defensa sigue siendo el gate de export y la auditoría. Límite declarado, no escondido. · Techo formalizado por ADR-025 (fase 13): atribución de rechazos suplantable (AT-06) — bloqueada por H15; ADR-022. | 2026-11-04 | — | revisada |
| DEUDA-H24 | NEW-06 USO_GOBERNADO es sustantivo solo con datos: un núcleo recién nacido con SCHEMA_V4 y sin filas de uso no puede demostrar el denominador | nucleo_limpio | ADR-019 §9a: análogo exacto de DEUDA-H20 — el núcleo nace ROJO-esperado en los checks de datos hasta su onboarding; NEW-06 verifica ESTRUCTURA V4 (tablas, guard, CHECKs) también en vacío. · Techo formalizado por ADR-025 (fase 13): NEW-06 sin denominador en núcleo recién nacido — mismo régimen que H20. | 2026-11-04 | — | revisada |
| DEUDA-H25 | El piso ε de exploración del Buscador usa muestreo determinista por semilla (reproducibilidad de batería), no aleatoriedad criptográfica | criptografia_declarativa | ADR-019 §5d: ε=0.1 con random.Random(semilla=prior+id) para que la batería sea reproducible; un atacante que conozca la semilla puede predecir el slot de exploración. Aceptable: el piso es de exploración, no de defensa. · Techo formalizado por ADR-025 (fase 13): semilla ε predecible — bloqueada por H15; ADR-022. | 2026-11-04 | — | revisada |
| DEUDA-N03 | N03 | escritores_no_declarados | Omisiones del auditor respecto de H08: además de D6, los almacenes D2 (P2.3 escribe la matriz de cobertura) y D9 (E2 escribe la resolución firmada) tenían escritores reales sin declarar. Corregido en esta misma enmienda declarando el multiconjunto completo en store_writers (ADR-013); la deuda queda como registro del hallazgo para el siguiente auditor. (Fase 4): los escritores omitidos por el auditor (D2: P2 y P2.3; D9: P2.3 y E2) están declarados en store_writers desde el changeset #16 y el check H08 los verifica en verde contra los flujos reales. Deuda cerrada. | 2026-11-02 | — | cerrada |
| DEUDA-OPS-MUERTAS | P4.10 | operaciones_muertas | Los checks validan estado, no vida de operaciones del amend (lección de dependency_deprecate, changeset #14): una operación puede estar rota sin que ningún check lo note. Mitigación parcial: prueba P12 futura que ejerza cada operación al menos una vez en copia. · F15 (Evaluador 14): cerrada por ADR-026 §5 — P12 demostrado 25/25 en sandbox dual (VERDE 36/36); la aplicacion al real fue autorizada por enmienda ADR-026 | 2026-11-03 | fase 6 (prueba P12) | cerrada |
| DEUDA-SIN-CUOTAS | P9.8 | diario_sin_cuotas | defect_log crece 30 filas por corrida del validador sin compactación, cuotas ni timeouts; compactar destruiría evidencia (event sourcing del veredicto). Umbral de revisión declarado: ~10⁴ filas. · F15 (Evaluador 14): umbral ~10⁴ cruzado (12505 filas en el zip v13); techo formalizado por ADR-026 §6 (compactar destruiria evidencia); HSM/KMS pasa a evaluacion por errata ADR-022 (T1 activo) | 2026-11-03 | revisar al superar 10^4 filas | revisada |
| DEUDA-SIN-IDENTIDAD-DE-OPERADOR | A7 | identidad_de_operador | El motor no distingue operador legítimo de atacante: la clave de firma viaja dentro del perímetro que defiende y las puertas legítimas (changespec + amend + views + manifest) fabrican un paquete VERDE completo con contenido arbitrario (ataque A7; límite ADR-014⑤b demostrado extremo a extremo). Mitigación operativa: el propietario publica el hash del STATE_MANIFEST de cada fase por un canal EXTERNO al paquete; esa cadena es lo único que un poseedor del paquete no puede falsificar. | 2026-11-03 | hoja de ruta de producción (junto a DEUDA-H15) | declarada |
| DEUDA-V52-CUSTODIA-01 | CUSTODIA-01 | custodia_durable | Linaje V5/V5.1 (355/222113dc) irrecuperable: 0/52 BDs; audit_v41 evaporado. Condición de cierre: ninguna (perdido); el congelado evita la 6ª pérdida. | 2026-11-11 | permanente | declarada |
| DEUDA-V52-CUSTODIA-02 | CUSTODIA-02 | custodia_durable | H-04 confirmado real: llave hex64 del hijo V6 embebida en prosa → validate ROJO 48/51. Corrección F2: LLAVES/*.txt una línea hex64. | 2026-11-11 | V5.2 F2 | declarada |
| DEUDA-V7-CICLO-REGISTRO | V7-R1 | observabilidad | El ciclo G0→G6 se registra en audit_reasoning (28 filas tras V5.2): V7 añade ≥4 filas por tarea hasta cerrar la brecha 12→117 hallazgos. | 2026-11-11 | V7 F10 | declarada |
| DEUDA-V7-MOTOR-AST | V7-M1 | ley_motor | hash_codigo ancla el módulo completo → churn del árbitro (56/342 = 16,4% medido). Anclar al AST de op_<name>. Condición de cierre: enmienda del motor en un linaje donde el motor sea mutable (en V7 el motor es intocable: 43/43 byte-congelado). | 2026-11-11 | enmienda futura | declarada |
| DEUDA-V7-PROOF-GSH | V7-M2 | ley_motor | battery_proof no liga el proof al estado (gsh == state_hash_before). Condición de cierre: igual — exige motor mutable. | 2026-11-11 | enmienda futura | declarada |
| DEUDA-V8-HISTORIA-NULL | V8-F2-M2 | observabilidad | 110/304 hallazgos heredados (fases previas al umbral V8) nacieron sin veredicto — ventana: audit_findings.veredicto IS NULL GROUP BY tipo (55 hallazgo, 39 mejora, 7 test, 3 ataque/deuda/techo). No amnistía: deuda nombrada; el check CERTEZA-SIN-NULL los deja fuera de su ventana pero el T.11 del informe los cita. | 2026-11-11 | llenado progresivo por el juez | declarada |
| DEUDA-V82-AVISOS-H7 | 88 avisos H7/H8/H10 en el código vivo (IDs de decisión citados como valores y claves de binding repetidas en el módulo común): advertencias declaradas, no bloqueantes — el gate exige 0 bloqueantes | calidad | además: H7 dominios en docstrings del detector (whitelist con motivo), H10 claves compuestas duplicadas por diseño del diccionario de semillas | 2026-11-11 | — | declarada |

## Diario de transacciones (event sourcing)

| # | Motivo | Cambios | Estado | Hash antes → después |
|---|---|---|---|---|
| 1 | Siembra del estado original TGD 2.0 (pre-auditoría), transcrita de la tríada PDF | 0 | aplicado | `0577e559eb… → 0577e559eb…` |
| 2 | DEMO adversarial del Hacker: FK rota | 0 | abortado | `0577e559eb… → 0577e559eb…` |
| 3 | ABORT: UNIQUE constraint failed: criteria.code | 0 | abortado | `0577e559eb… → 0577e559eb…` |
| 4 | Remediación de auditoría: 14 fallos + 4 fallas + 2 decisiones de diseño (TGD_06) | 20 | aplicado | `0577e559eb… → aa49f2c36a…` |
| 5 | Contract-First: regeneración AST de contratos | 9 | aplicado | `aa49f2c36a… → b2abf72cda…` |
| 6 | Publicación de vistas (P7/P9): tríada + mermaid + doc DB + README | 10 | aplicado | `b2abf72cda… → b2abf72cda…` |
| 7 | Contract-First: regeneración AST de contratos | 9 | aplicado | `b2abf72cda… → b2a94bb5a9…` |
| 8 | Publicación de vistas (P7/P9): tríada + mermaid + doc DB + README | 10 | aplicado | `b2a94bb5a9… → b2a94bb5a9…` |
| 9 | Reempaquetado para auditoría externa: re-anclaje de rutas de contratos al layout del paquete (01_Motor_SSoT); ejecutado por el empaquetador, refrescado y verificado después por el propio motor | 9 | aplicado | `b2a94bb5a9… → 81e634eb5a…` |
| 10 | Contract-First: regeneración AST de contratos | 9 | aplicado | `81e634eb5a… → 81e634eb5a…` |
| 11 | Publicación de vistas (P7/P9): tríada + mermaid + doc DB + README | 10 | aplicado | `81e634eb5a… → 81e634eb5a…` |
| 12 | ABORT tgd_amend: FOREIGN KEY constraint failed | 0 | abortado | `81e634eb5a… → 81e634eb5a…` |
| 13 | ABORT tgd_amend: FOREIGN KEY constraint failed | 0 | abortado | `81e634eb5a… → 81e634eb5a…` |
| 14 | ABORT tgd_amend: CHECK constraint failed: tipo_arista IN ('autoriza','implementa','valida','afecta','deriva') | 0 | abortado | `81e634eb5a… → 81e634eb5a…` |
| 15 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_validate.py excede límites: FILE_TOO_LARGE(exports): 31 > 30 | 0 | abortado | `81e634eb5a… → 81e634eb5a…` |
| 16 | Remediación de la auditoría externa v2 (informe NOT_CERTIFIED): enmienda retrospectiva H03 (ADR-012), declaración de escritores reales (ADR-013), correcciones de rutas H04/H05, grafo de impacto completo H06/H07, escritores H08, criterios del diccionario H10, deudas declaradas H11/H12/H15 y entidades H06/N01. Aplicada por tgd_amend.py en UNA transacción atómica. | 35 | aplicado | `81e634eb5a… → dd6643c037…` |
| 17 | Auto-corrección transparente de la remediación v2: (a) H04 — label_deprecate de la v2 deprecó AMBAS filas de 'enmienda pendiente' cuando solo la duplicada #66 debía decaer; se reactiva la #65 (original de la siembra); (b) H05 — flow_route_add insertó el flujo #83 D3→P2.3 cuando el flujo #40 ya estaba activo (solo faltaba la etiqueta de figura); el flujo duplicado #83 decae. El multiconjunto de rutas queda exacto y el error de la v2 queda registrado en changesets, no maquillado. | 3 | aplicado | `dd6643c037… → fcdb7cefe2…` |
| 18 | Re-anclaje de contratos tras las ediciones de remediación del motor v2 (checks H01-H08 en tgd_checks_v2.py, operador de enmienda tgd_amend.py, generador con contadores vivos H09, guard TX_OWNER H02, cotejo de rutas en tgd_dict_check.py): PDR-011 Paso 3 — contratos regenerados por AST dentro de la transacción. Las ediciones de código están autorizadas por ADR-012, redactada y aplicada ANTES (changeset #16). | 1 | aplicado | `fcdb7cefe2… → 20cd81437f…` |
| 19 | Re-anclaje de contratos tras el ajuste del chequeo 4 de tgd_dict_check.py (fan-out con deuda declarada = advertencia, Regla de Oro 3: no se rompe el Nivel 1 re-enrutando flujos cardinales) y la restauración de import re. Autoriza ADR-012 (changeset #16). | 1 | aplicado | `20cd81437f… → 43c7b774aa…` |
| 20 | Re-anclaje de contratos tras el ajuste del chequeo 4 de tgd_dict_check.py (fan-out con deuda declarada = advertencia, Regla de Oro 3: no se rompe el Nivel 1 re-enrutando flujos cardinales) y la restauración de import re. Autoriza ADR-012 (changeset #16). | 1 | aplicado | `43c7b774aa… → 2e52348f3a…` |
| 21 | Re-anclaje de contratos tras el ajuste del chequeo 4 de tgd_dict_check.py (fan-out con deuda declarada = advertencia, Regla de Oro 3: no se rompe el Nivel 1 re-enrutando flujos cardinales) y la restauración de import re. Autoriza ADR-012 (changeset #16). | 1 | aplicado | `2e52348f3a… → 845ffab7be…` |
| 22 | Fase 4 — verdad antes que el código: ADR-014 (límites y alcance declarados del taller) y ADR-015 (raíz de confianza del motor: guard total de 18 tablas, token de sesión TX_OWNER nonce:HMAC-SHA256, sello PRAGMA application_id, manifiesto firmado) redactadas y aplicadas ANTES de editar el código del motor, según el precedente ADR-012. Incluye la enmienda del criterio DELETE_PHYSICAL que habilita el event sourcing del grafo de dependencias. | 6 | aplicado | `845ffab7be… → 215cabe7d9…` |
| 23 | Fase 4 — remediación estructural de las 11 incongruencias del informe de auditoría fase 3: (1) romper el ciclo PDR-011↔ADR-012 del grafo de impacto; (2) declarar los pseudo-nodos TGD y 'entrada del ciclo' como entidades del SSoT (fin de las whitelists hardcodeadas); (3) conectar los huérfanos E1 y ARQ-JEFE al grafo; (4) reconectar el escritor primario de D6 (P6.3, flujo de veredicto nivel 2 que faltaba frente al cardinal nivel 1); (5) actualizar deudas (H15 revisada con HMAC declarativo, N03 cerrada, H12 con cotejo por proceso). Aplicada con el motor ADR-015: token TX_OWNER nonce:HMAC, guard total y sello de procedencia. | 8 | aplicado | `215cabe7d9… → 85fd886a6e…` |
| 24 | Fase 4 — PDR-011 Paso 3: re-anclaje de los contratos AST tras las ediciones del motor ADR-015 (guard total y token en tgd_common/tgd_amend/tgd_apply_change/tgd_generate_views/tgd_contract_scan, checks H01/H02/H06/H07/H08 reforzados + NEW-01/NEW-02 en tgd_checks_v2, validador con lectura query_only y diario por sesión, manifiesto firmado, lectores query_only en tgd_dict_check, generador sin whitelists con límites ADR-014 en el README, y el empaquetador nuevo tgd_package.py). Las ediciones de código están autorizadas por ADR-014 y ADR-015, redactadas y aplicadas ANTES (changesets #22 y #23). | 1 | aplicado | `85fd886a6e… → d8ac84aa88…` |
| 25 | Fase 4 — re-anclaje de contratos tras reparar dos defectos propios del empaquetador tgd_package.py, detectados por su propia aceptación fail-closed (nada se empaquetó): (1) la construcción del comando unía el script con su flag como ruta (os.path.join con argumentos de línea de comandos) y la corrida de contract_scan abortaba; (2) la batería adversarial escribía el .json pero no el .log que el MANIFEST referencia. Ningún cambio estructural: solo código del motor bajo ADR-015/ADR-014. | 1 | aplicado | `d8ac84aa88… → 2c7bc2adb2…` |
| 26 | ABORT tgd_amend: 'decision_id' | 0 | abortado | `2c7bc2adb2… → 2c7bc2adb2…` |
| 27 | Fase 5 — verdad antes que el código (ADR-012): enmiendas ADR-014 (límite ⑤b SIN-IDENTIDAD-DE-OPERADOR con mitigación de canal externo, ⑤c DIARIO-RESIDUAL, ⑥ sin cuotas) y ADR-015 (ancla de diarios en el manifiesto firmado: prefijo append-only de defect_log + ssot_meta sin TX_OWNER + tabla views; validador sin re-evaluación ni falso ROJO; snapshot TOCTOU; veredicto estructurado ante esquema ilegible; H02 con ids sin huecos; NEW-01 sin filtro de tablas; H01 bidireccional con amnistía acotada). Registra 8 criterios con código estable y 4 deudas nuevas (H16, SIN-CUOTAS, OPS-MUERTAS, SIN-IDENTIDAD-DE-OPERADOR). AUTORIZA las ediciones de motor de los cambiosets #28–#32 (handoff del Auditor 5, plan 06_PLAN_IMPLEMENTACION_PROPUESTO). | 4 | aplicado | `2c7bc2adb2… → 53aa5c8911…` |
| 28 | Fase 5 · paso 1 (DIARIO-JUEZ-FALSO-ROJO, P1.8/INC-1/2 del Auditor 5): tgd_validate.py deja de re-ejecutar los 30 checks sobre la conexión de escritura con la sesión TX_OWNER abierta — el diario defect_log se escribe con los resultados YA CALCULADOS del pase de solo lectura y la sesión de escritura solo envuelve los INSERT. Con ello ninguna corrida del validador añade un ROJO falso de NEW-01 y el manifiesto regenerado deja de autocontradecirse (ultimo_veredicto_por_hallazgo.NEW-01 = VERDE). Autorizada por la enmienda ADR-015 del changeset #27 (verdad antes que el código, ADR-012); re-anclaje de contrato en este mismo changeset (criterio DIARY_FROM_READONLY_PASS). | 1 | aplicado | `53aa5c8911… → 1d892e8d6e…` |
| 29 | Fase 5 · paso 2 (DIARIO-JUEZ-SIN-ANCLA, A4/A10-redo/P3.5 del Auditor 5): el manifiesto firmado gana el bloque anclajes.diarios — defect_log por PREFIJO append-only (hasta_id + sha256 de las filas id <= hasta_id; el apéndice posterior queda como residuo declarado ⑤c/DEUDA-H16), ssot_meta completa excluyendo la fila transitoria TX_OWNER, y la tabla views completa (cierra también el vector F07). NEW-02 coteja las tres anclas y reporta DIARIO_ANCLA_ROTA / META_ANCLA_ROTA / VIEWS_ANCLA_ROTA; el diario del juez ya no puede reescribirse por debajo de la frontera sin re-firmar. tgd_common agrega hash_tabla_where (misma serialización canónica que hash_tabla, que ahora delega); tgd_package agrega la prueba P11-DIARIO-ANCLADO (batería 11/11) y pasa la evidencia a tgd_logs_v5_fix. El hash de ESTADO no cambia por las anclas (viven en el manifiesto, no en el dump canónico — H09 preservado). Autorizada por la enmienda ADR-015 del changeset #27; re-anclaje de contrato en este mismo changeset (ADR-012). | 1 | aplicado | `1d892e8d6e… → 2a44871c58…` |
| 30 | Fase 5 · paso 3 (TOCTOU-SIN-SNAPSHOT, A8/P9.7 del Auditor 5): tgd_validate.py abre una transacción de lectura (BEGIN) al iniciar el cotejo y la cierra (COMMIT) al terminar los 30 checks, de modo que todos comparten UN único snapshot de WAL (el lector no bloquea escritores ni ve sus commits), y recalcula el hash de estado al final: si difiere del impreso al inicio, emite ROJO explícito STATE_CHANGED_MID_VALIDATION y registra el evento en el diario (event sourcing). Cierra la clase completa: un commit concurrente ya no puede producir un veredicto que mezcle estados. Autorizada por la enmienda ADR-015 del changeset #27 (criterio STATE_CHANGED_MID_VALIDATION); re-anclaje de contrato en este mismo changeset (ADR-012). | 1 | aplicado | `2a44871c58… → 01d65bc7ba…` |
| 31 | Fase 5 · paso 4 (H02-CIEGO-A-ABORTADOS + NEW-01-CIEGO-A-TABLAS-BORRADAS, A2/A13b/P1.4/P2.6 del Auditor 5): (a) H02 verifica además que los ids de changesets son consecutivos desde 1 sin huecos (CHAIN_ID_GAP) — borrar un changeset ABORTADO no rompía la cadena de hashes (before==after) y era invisible hasta re-firmar; la marca de agua AUTOINCREMENT (sqlite_sequence) cubre también el borrado por la cola; (b) NEW-01 construye el inventario esperado SIN filtrar por existencia de tabla y reporta GOVERNED_TABLE_MISSING — DROP TABLE es DDL no guardado y el filtro hacía que faltaran a la vez presentes y esperados, dejando la detección entera en H02. Autorizada por la enmienda ADR-015 del changeset #27 (criterios CHAIN_ID_GAP y GOVERNED_TABLE_MISSING); re-anclaje de contrato en este mismo changeset (ADR-012). | 1 | aplicado | `01d65bc7ba… → 5cc3738d46…` |
| 32 | Fase 5 · paso 5 (H01-VISTA-EXTRA-CIEGA + VALIDADOR-SIN-VEREDICTO-TRAZA, A6/A12/P4.4/P2.5 del Auditor 5): (a) H01 coteja las claves en AMBOS sentidos — un archivo .md/.mmd en disco sin publicación en la tabla views es ROJO con código propio VIEW_UNPUBLISHED_FILE (antes solo se comparaban los publicados y un archivo extra era invisible para H01, cubriéndolo únicamente NEW-02); (b) la amnistía de contadores de H01 (_solo_diferencia_contadores) queda ACOTADA a las líneas exactas de contadores de diarios (decisión D3, vector F06: el patrón '| \d+ |' reconciliaba cualquier celda numérica editada a mano); (c) tgd_validate.py envuelve main() en try/except que imprime 'VEREDICTO: ROJO — esquema ilegible: …' y sale con exit 1 ante un esquema malformado, en vez de un traceback sin veredicto (fail-closed estructurado). Autorizada por la enmienda ADR-015 del changeset #27 (criterios VIEW_UNPUBLISHED_FILE y STATE_CHANGED_MID_VALIDATION); re-anclaje de contrato en este mismo changeset (ADR-012). | 1 | aplicado | `5cc3738d46… → 0cf6a931ce…` |
| 33 | Fase 5 · auto-superación (cláusula del handoff: el Diseñador 5 debe buscar defectos FUERA del handoff). Dos defectos nuevos con evidencia reproducible: (NEW-A) EVIDENCIA-SIN-ANCLA — los archivos de evidencia ESTABLE de 04_Evidencia_Correcciones (FIX_REPORTs, changespecs, logs de fases cerradas, STATE_MANIFEST histórico, TGD_06) no estaban anclados por ningún check: reescribir FIX_REPORT_PHASE_4.json dejaba el validador en VERDE 30/30 (log NEW-A_v5.log); se anclan en el manifiesto firmado (anclajes.evidencia, verificación en NEW-02 con código EVIDENCIA_ANCLA_ROTA), dejando fuera la evidencia VIVA tgd_logs_v5_fix que crece tras cada firma (DEUDA-H18, análoga a H16 para el diario). (NEW-B) AMNISTÍA-SIN-ANCLA-$ — los patrones de la amnistía acotada (D3) admitían inyección de texto tras los contadores de la línea 'Contadores al render' (H01 VERDE, log NEW-B_v5.log); los patrones quedan anclados a la línea completa. Autorizada por la enmienda ADR-015 del changeset #27; re-anclaje de contrato en este mismo changeset (ADR-012). | 3 | aplicado | `0cf6a931ce… → 79489076cf…` |
| 34 | Fase 5 · auto-superación, segunda vuelta (vector NEW-B, iteración sobre el fix del changeset #33): la amnistía de contadores de H01 (_solo_diferencia_contadores) exigía que UNA de las dos líneas de cada diferencia casara con el patrón de línea de contadores (OR) — cualquier línea de disco modificada cuya contraparte regenerada fuera limpia quedaba amnistiada (inyección de sufijo en 'Contadores al render', H01 VERDE, log NEW-B_v5.log). Ahora se exigen AMBAS líneas (AND): en la deriva legítima de H09 disk y regen son ambas líneas de contadores bien formadas que solo difieren en los números; cualquier otra modificación es ROJO. Autorizada por la enmienda ADR-015 del changeset #27; re-anclaje de contrato en este mismo changeset (ADR-012). | 1 | aplicado | `79489076cf… → a86989f850…` |
| 35 | Fase 6 — verdad antes que el código (ADR-012): enmiendas ADR-014 (superficie anclada extendida: registro de publicaciones y pliego del auditor; mitigación ⑤b a los TRES valores del canal externo tras NEW-C; cláusula 7 con residuales nombrados) y ADR-015 (bijection VIEW_PUBLICATION_BIJECTION en H01, puerta canónica PUERTA_NO_CANONICA en el guard de views, ancla de instrucciones INSTRUCCIONES_ANCLA, protocolo de publicación atómica PROTOCOLO_PUBLICACION con n_publicadas cotejable por NEW-03, veredicto estructurado VEREDICTO_ESTRUCTURADO_HERRAMIENTAS) + ADR-016 nuevo (núcleo limpio e instalación gobernada, FASE F: CORE_LIMPIO y ONBOARDING_AUTORIZADO). Registra 8 criterios con código estable, 1 deuda nueva (DEUDA-H20 CORE-LIMPIO-ROJO-ESPERADO), extiende DEUDA-H18 (evidencia viva pasa a tgd_logs_v6_fix, tgd_logs_v5_fix queda congelada bajo ancla) y 2 aristas para ADR-016. AUTORIZA las ediciones de motor de los changesets #36–#41 (handoff del Auditor 6, PLAN_IMPLEMENTACION_PROPUESTO_V6). | 8 | aplicado | `a86989f850… → f5ebcf333e…` |
| 36 | Fase 6 · NEW-C (VISTA-FALSA-PUBLICADA, prioridad 1 del handoff del Auditor 6): (a) H01 pasa de cotejo archivo a archivo a BIYECCIÓN — el conjunto publicado en views (última publicación por ruta canónica) == conjunto regenerable por generar_contenidos == archivos presentes en disco de CUALQUIER extensión (VIEW_PUBLICATION_BIJECTION: entradas phantom D1/S3, archivos ajenos y canónicas ausentes son ROJO); (b) puerta canónica — el guard de la tabla views exige tgd_vista_ruta_valida(NEW.ruta) en INSERT/UPDATE (PUERTA_NO_CANONICA): fail-closed en la base, no solo en el check; (c) normalización de rutas del motor (C.ruta_publicada_canonica) que NO colapsa rutas anidadas (cierra además la colisión de clave canónica hallada en auto-superación); (d) amnistía aritmética (AMNISTIA_ARITMETICA, C5b): changesets y views exactos disco↔regeneración y defect_log == filas del prefijo anclado en el manifiesto firmado; (e) generar_contenidos aborta si su conjunto ≠ VISTAS_CANONICAS (RUTA_CANONICA_DRIFT). Autoriza ADR-015 (7)/(9) enmendado en #35. Re-ancla contratos en la misma transacción (contract_sync, ADR-012). | 1 | aplicado | `f5ebcf333e… → 735dfea482…` |
| 37 | Fase 6 · NEW-D (PLIEGO-REPROGRAMABLE, prioridad 2 del handoff): la orden de trabajo del auditor (00_Instrucciones_Auditor/README_AUDITOR.md + MANIFEST.json del paquete) y el FIX_REPORT_PHASE_6.json de la raíz viajan bajo firma en anclajes.pliego (INSTRUCCIONES_ANCLA): reescribir el pliego o falsificar la prueba de aceptación sin re-firmar es ROJO — el paquete ya no puede reprogramar al siguiente juez (vector S1). El MANIFEST.json del paquete se ancla COMO ARCHIVO regenerándolo con números reales en cada empaquetado. Además la exclusión de evidencia viva pasa a lista (EVID_VIVAS): tgd_logs_v5_fix se congela y queda BAJO ancla como historia estable (fase 5 cerrada), la viva de la fase 6 es tgd_logs_v6_fix. Autoriza ADR-016 (2) enmendado en #35. Re-ancla contratos en la misma transacción. | 1 | aplicado | `735dfea482… → 6b8c23253b…` |
| 38 | Fase 6 · PROTOCOLO_DE_PUBLICACION (C5b: 'vista publicada miente sobre el estado + re-firma'): la publicación es ATÓMICA y la puerta tgd_manifest.py rehusa firmar (STALE_PUBLICATION) si las vistas en disco no son la regeneración del estado actual — biyección exacta de rutas y, para TGD_07, contadores VIVOS (changesets/defect_log/views exactos; congelar contadores a valores falsos ya no es publicable). Además NEW-03 (validador): ancla publicaciones n_publicadas/n_rutas_distintas cotejada contra el registro vivo y contra el conjunto canónico (PUBLICATION_REGISTRY_MISMATCH). El validador pasa a 31 verificaciones. Autoriza ADR-015 (7)/(9) enmendado en #35. Re-ancla contratos en la misma transacción. | 1 | aplicado | `6b8c23253b… → 50f45c8937…` |
| 39 | Fase 6 · cierre del handoff, parte 1 (S2 + pruebas permanentes): (a) tgd_dict_check.py y tgd_contract_scan.py --verificar emiten VEREDICTO ESTRUCTURADO ante un esquema malformado (SCHEMA_ILEGIBLE / COTEJO_IMPOSIBLE, exit 1 sin traceback) — la v5 moría con traceback y el exit 1 quedaba sin causa legible (S2, Fase D heredada); (b) batería adversarial ampliada de 11 a 16 pruebas: P12 NEW-C (vista falsa publicada: PUERTA_NO_CANONICA en sesión legítima, STALE_PUBLICATION en la puerta, VIEW_PUBLICATION_BIJECTION tras bypass total + re-firma con la clave — vector D1), P13 NEW-D (reprogramar al juez: README_AUDITOR + prueba de aceptación falsificada → INSTRUCCIONES_ANCLA — vector S1), P14 anclas permanentes (META_ANCLA_ROTA / EVIDENCIA_ANCLA_ROTA / VIEWS_ANCLA_ROTA sin re-firmar), P15 auto-superación (colisión de clave canónica 'mermaid/mermaid/' con re-firma), P16 S2 (esquema malformado → veredicto estructurado en los dos cotejos). Autoriza ADR-016 (3)/(4) enmendado en #35. Re-ancla contratos en la misma transacción. | 1 | aplicado | `50f45c8937… → d42f4df8cc…` |
| 40 | Fase 6 · Fase F (DEUDA-H20, núcleo reutilizable): (a) nuevo tgd_sanitize.py (Vaciador de Core) — produce TGD_Core_Clean.zip a partir del paquete actual: esquema VIVO completo (DDL de sqlite_master, porque enmiendas históricas añadieron columnas que el motor actual lee, p.ej. dependencies.estado), SIN datos, clave raíz NUEVA (os.urandom(32)) en su propio tgd_common.py, contratos AST del propio núcleo, changeset de fundación y STATE_MANIFEST firmado por el núcleo con su clave nueva; verificaciones fail-closed: clave del taller AUSENTE byte a byte (tgd_sanitize no viaja en el núcleo: lleva el literal de la clave vieja para su auto-check), tablas gobernadas vacías, NEW-01/02/03 en VERDE con checks de datos ROJO por diseño hasta el onboarding, firma del manifiesto verificada, 0 drifts de contratos; (b) SKILL_TGD_ONBOARDING.md en 04_Evidencia_Correcciones/onboarding/ — onboarding en 4 pasos con comandos exactos, transacciones atómicas y gate de absorción; (c) tgd_manifest.py: un núcleo sin publicaciones (0 filas en views y disco vacío) es un estado de origen firmable — un paquete con historia que borre sus vistas firma anclas vacías y H01 lo delata (sin_publicar); (d) tgd_checks_v2.py: el ancla VACÍA de evidencia/pliego es legítima y cotejable en un núcleo ({} == {}); se distingue sección ausente (ROJO) de sección vacía (conforme). Autoriza ADR-016 (4) enmendado en #35. Re-ancla contratos en la misma transacción. | 1 | aplicado | `d42f4df8cc… → 4a27ac482b…` |
| 41 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_package.py excede límites: FILE_TOO_LARGE: 51415B > 48000B; FILE_TOO_LARGE(exports): 32 > 30 | 0 | abortado | `4a27ac482b… → 4a27ac482b…` |
| 42 | Fase 6 · cierre del handoff, parte 2 (empaquetado v6 + batería separada). El intento anterior (#41, ABORTADO y a la vista) rehusó por el gate de absorción: tgd_package.py superaba los límites del contrato (FILE_TOO_LARGE 51415B > 48000B; 32 exports > 30). Este changeset: (a) NUEVO tgd_battery.py — batería adversarial de 16 pruebas (P01-P11 de fases 4-5 intactas; P12 NEW-C, P13 NEW-D, P14 anclas permanentes, P15 auto-superación colisión de clave, P16 S2 veredicto estructurado) + reproducción de ataques D1/S1/C5b sobre el estado final, 28 símbolos, 36KB; (b) tgd_package.py reducido al empaquetado (manifiesto del paquete, zip, flujo fail-closed de punta a punta: publicar → aceptación → batería → núcleo → regenerar vistas → MANIFEST.json → RE-publicar con el pliego bajo firma → validación final VERDE 31/31 exigida → ataques con ROJO exigido → zip + tres valores del canal externo; --solo-zip para evidencia viva post-corrida); (c) MANIFEST.json v6 (remedación del handoff, núcleo inventariado, cotejo externo); (d) README_AUDITOR.md v6. Autoriza ADR-016 enmendado en #35. Re-ancla contratos en la misma transacción. | 1 | aplicado | `4a27ac482b… → f684d0d639…` |
| 43 | Fase 6 · correcciones de robustez de la batería tras la primera corrida del empaquetado (abortada por fail-closed, logs en tgd_logs_v6_fix): (a) las COPIAS de ataque incluyen el núcleo onboarding/TGD_Core_Clean.zip — está bajo el ancla de evidencia estable y una copia sin él rompía NEW-02 (EVIDENCIA_ANCLA_ROTA) en cualquier copia prístina (P01 daba un ROJO falso 30/31); (b) los ataques usan INSERT OR REPLACE contra views: idx_views_ruta es UNIQUE y el INSERT llano chocaba contra publicaciones legítimas (P12/P14); (c) el atacante compartido crea el directorio destino (rutas anidadas de la colisión P15: mermaid/mermaid/); (d) P12 capa 2 simplificada: el archivo ajeno en disco basta para que la puerta rehúse (STALE_PUBLICATION por biyección: ajenos), sin registro previo que duplique la ruta. Sin cambios de semántica de checks ni de puertas: solo la maquinaria de prueba. Re-ancla contratos en la misma transacción. | 1 | aplicado | `f684d0d639… → 4aeacfb226…` |
| 44 | Fase 6 · corrección de la propia batería (tercera corrida del empaquetado, abortada por fail-closed): la capa 1 de P12 imprimía el TIPO de la excepción del abort (IntegrityError) pero no su MENSAJE, de modo que el veredicto 'aborta con PUERTA_NO_CANONICA' no podía confirmarse aunque el abort ocurriera (enmascarado en la segunda corrida por el early-return de la capa 3). Ahora imprime el mensaje truncado del abort. Sin cambios de semántica de checks ni de puertas. Re-ancla contratos en la misma transacción. | 1 | aplicado | `4aeacfb226… → d917f9ee68…` |
| 45 | Fase 7.5 — verdad antes que el código (ADR-012): enmiendas primero. ADR-017 (universalidad: separación estructura/dominio con domain_bindings, NEW-04, definición operativa de universal vía P19, SCHEMA_VERSION fail-closed) y ADR-018 (capa de memoria evolutiva: system_patterns, taxonomía cerrada de 7 categorías, regla NO-NLP, consulta-nunca-ejecuta, bóveda con chequeo ⑦, NEW-05, tgd_evolve absorbe al Vaciador, RI-8 prohibición de amnistía). Cierra NEW-F, META-1, META-3, META-5, META-7 en el nivel documental; el código llega por changesets posteriores oleada por oleada. | 6 | aplicado | `d917f9ee68… → dabf5454a9…` |
| 46 | Fase 7.5 — las enmiendas nuevas entran al grafo de impacto (H07, ADR-004): ADR-017 deriva de ADR-010 y extiende ADR-016; ADR-018 deriva de ADR-010 e implementa ADR-016. Sin aristas, la fase dejaría nodos con blast radius ciego, que es exactamente lo que el taller prohíbe. | 1 | aplicado | `dabf5454a9… → ba996c24fd…` |
| 47 | Oleada A (fase 7.5) — NEW-K STATE_OUTDATED-TOCTOU: tgd_amend.py lee h0 DENTRO del BEGIN IMMEDIATE (antes: fuera de la transacción; dos escritores concurrentes con specs sobre el mismo estado comiteaban ambos y bifurcaban la cadena de changesets, reproducido en la evidencia del auditor, logs 23/19 de tgd_logs_v7). La guardia ahora compara con el bloqueo de escritura en la mano: el segundo escritor recibe STATE_OUTDATED (exit 3). Autoriza ADR-017/PDR-011; verificación P17 (la prueba del Test Writer) y la reproducción del propio fix. | 2 | aplicado | `ba996c24fd… → dcbc5dff44…` |
| 48 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre dcbc5dff44a2… y el estado actual es b9f4c10405ba… — re-redactar la enmienda | 0 | abortado | `dcbc5dff44… → dcbc5dff44…` |
| 49 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre dcbc5dff44a2… y el estado actual es b9f4c10405ba… — re-redactar la enmienda | 0 | abortado | `dcbc5dff44… → dcbc5dff44…` |
| 50 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre dcbc5dff44a2… y el estado actual es b9f4c10405ba… — re-redactar la enmienda | 0 | abortado | `dcbc5dff44… → dcbc5dff44…` |
| 51 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre dcbc5dff44a2… y el estado actual es b9f4c10405ba… — re-redactar la enmienda | 0 | abortado | `dcbc5dff44… → dcbc5dff44…` |
| 52 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_amend.py excede límites: FILE_TOO_LARGE(exports): 33 > 30 | 0 | abortado | `dcbc5dff44… → dcbc5dff44…` |
| 53 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre dcbc5dff44a2… y el estado actual es b9f4c10405ba… — re-redactar la enmienda | 0 | abortado | `dcbc5dff44… → dcbc5dff44…` |
| 54 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_common.py excede límites: FILE_TOO_LARGE(exports): 31 > 30 | 0 | abortado | `dcbc5dff44… → dcbc5dff44…` |
| 55 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_validate.py excede límites: HEADER_LINE_MISSING: sin línea de cabecera de conexiones | 0 | abortado | `dcbc5dff44… → dcbc5dff44…` |
| 56 | Oleada C (fase 7.5) — NEW-F UNIVERSAL-FALSO + META-5: SCHEMA_V3 crea domain_bindings y system_patterns en UNA migración (guard total 60 disparadores); los 12 checks de dominio pasan a binding-driven (el invariante vive en el código, el nombre vive en la base); NEW-04 DOMINIO_ANCLADO (fail-closed); F02 queda como regla general (se elimina el literal clave_caché); SCHEMA_VERSION=3 anclado en ssot_meta con fail-closed hacia adelante. Siembra de los 27 bindings del taller con valores históricos referenciando decisiones existentes. Autoriza ADR-017. | 2 | aplicado | `dcbc5dff44… → a371ddd589…` |
| 57 | Oleada C (cierre, fase 7.5): re-anclaje de contratos tras los fixes finos de la oleada — (1) F02 regla general con conjunto válido completo (átomos ∪ registros ∪ literales, misma matemática que DFD-1/dict_check); (2) el registro de abort de tgd_amend eslabona con el hash del PADRE PUBLICADO (un dump recalculado dentro de la tx abortada incluiría el DDL de la migración v3 y rompería la continuidad after[i]==before[i+1] de H02). Ambos son endurecimientos, no debilitamientos: F02 detecta MÁS (regla general) y H02 gana continuidad exacta de abortados. Autoriza ADR-017. | 2 | aplicado | `a371ddd589… → 2d6e973a24…` |
| 58 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_amend.py excede límites: FILE_TOO_LARGE(exports): 31 > 30 | 0 | abortado | `2d6e973a24… → 2d6e973a24…` |
| 59 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_evolve.py excede límites: HEADER_LINE_MISSING: sin línea de cabecera de conexiones | 0 | abortado | `2d6e973a24… → 2d6e973a24…` |
| 60 | Oleadas D+E (fase 7.5): NEW-G (Skill con spec ejecutable y Pasos 2½/2¾), NEW-H (publicación en UNA corrida: registro antes del render), NEW-I (batería portable: veredictos estructurados, cifra dinámica, sin asunciones del taller), NEW-J (capability_declare con autorización obligatoria), y la capa de memoria evolutiva completa: tgd_memory.py (--semilla/--pre/--explica, JSON puro), tgd_memory_compiler.py (regla NO-NLP, scrub de tokens prohibidos, --probar), tgd_evolve.py (Vaciador Evolutivo: absorbe tgd_sanitize, compila ANTES de vaciar, chequeos ①–⑦, NUCLEO_ORIGEN_SHA256) y el pliego adaptativo (Skill + bóveda + herramientas bajo firma — NEW-L extendido, P18). Autoriza ADR-017/ADR-018. | 2 | aplicado | `2d6e973a24… → cc477a3d2c…` |
| 61 | ABORT tgd_amend: pattern_upsert: disparador falta las claves ['code', 'hipotesis'] | 0 | abortado | `cc477a3d2c… → cc477a3d2c…` |
| 62 | ABORT tgd_amend: datatype mismatch | 0 | abortado | `cc477a3d2c… → cc477a3d2c…` |
| 63 | ABORT tgd_amend: table system_patterns has no column named patron_id | 0 | abortado | `cc477a3d2c… → cc477a3d2c…` |
| 64 | Migración menor v3.1 (fase 7.5, META-5 por changeset): system_patterns gana la columna patron_id TEXT (única) — el id SIMBÓLICO del patrón (PAT-GOB-CONC-001…) es la clave de cita de --explica y P23; la columna AUTOINCREMENT es el ordinal de fila. La migración vive en preparar_schema_v3 y se declara aquí antes de la siembra E2. Autoriza ADR-018. | 1 | aplicado | `cc477a3d2c… → 369af86c3f…` |
| 65 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre f2ca31a13a82… y el estado actual es 369af86c3f56… — re-redactar la enmienda | 0 | abortado | `369af86c3f… → 369af86c3f…` |
| 66 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre f2ca31a13a82… y el estado actual es 369af86c3f56… — re-redactar la enmienda | 0 | abortado | `369af86c3f… → 369af86c3f…` |
| 67 | Migración v3.1 (regularización, fase 7.5): el ALTER que añade patron_id a system_patterns quedó aplicado en el archivo pero sin changeset que registrara el estado resultante (error de secuencia del Diseñador durante la oleada E2, DECLARADO en el FIX_REPORT). Este changeset encadena el estado real: la columna patron_id ya viaja en el esquema vivo y queda bajo hash. Autoriza ADR-018/META-5. | 1 | aplicado | `369af86c3f… → 8eefab9b84…` |
| 68 | ABORT tgd_amend: pattern_upsert: antipatron falta las claves ['causa', 'efecto'] | 0 | abortado | `8eefab9b84… → 8eefab9b84…` |
| 69 | Oleada E2 (fase 7.5) — siembra gobernada de la memoria: los 30 patrones curados del manifiesto semilla del Auditor Jefe (seed_patterns_manifest.json, Evidencia_v7_5) se registran vía pattern_upsert citando ADR-018 — la memoria nace gobernada, no importada por fuera. Cada patrón es experiencia auditada: origen {fuente, ref} con códigos NEW/META/A7, clases de error de máquina (E-FK×2, E-FANOUT×2, E-UNIQ×1, E-CHK×1) y criterios existentes. El taller queda como generación 1 de la línea del conocimiento. | 2 | aplicado | `8eefab9b84… → a8dfe4fb45…` |
| 70 | Cierre de la Oleada E en el taller (fase 7.5): MEMORIA_ORIGEN_SHA256 ancla la bóveda compilada (6915fbd8942f7105…: 30 patrones activos, generación 1, chequeo ⑦ con 0 tokens prohibidos) — la cadena de procedencia cubre ahora la línea del conocimiento (META-4 extendido). Re-anclaje de contratos por los fixes finos del compilador y de la validación de pattern_upsert (conjunto cerrado {ataque, defensa_actual} del manifiesto semilla; scrub fuera del vocabulario de motor). Autoriza ADR-018. | 3 | aplicado | `a8dfe4fb45… → 38c8d27038…` |
| 71 | Fix del compilador de bóveda: el disparador {hipotesis} de los patrones SEGURIDAD_HACKER quedaba vacío en el JSON compilado (el continue saltaba la asignación). Re-anclaje de contratos en la misma transacción (ADR-012). | 2 | aplicado | `38c8d27038… → a4333962ae…` |
| 72 | Fixes P23: --explica traduce sinónimos de clase de error de máquina (FOREIGN KEY→E-FK), --pre con heurística de fan-out, evolve acepta Skill en raíz. Re-anclaje de contratos (ADR-012). | 2 | aplicado | `a4333962ae… → 7cbc4dc20f…` |
| 73 | Fixes finales P23 (args.pre, CLAVE_RAIZ dual). Re-anclaje (ADR-012). | 2 | aplicado | `7cbc4dc20f… → 94b09c2ca0…` |
| 74 | Fix final P23: args.explica (argparse metavar). Re-anclaje (ADR-012). | 2 | aplicado | `94b09c2ca0… → 0052906b4d…` |
| 75 | Fix definitivo --pre (bloque rehecho). Re-anclaje (ADR-012). | 2 | aplicado | `0052906b4d… → 4b917674c5…` |
| 76 | Reparación NEW-J (changeset 71, hallada por P22 de la batería): capability_declare ahora (1) aborta ESTRUCTURADO con el código del criterio ABSORPTION_GATE_BYPASS cuando falta 'autoriza' (antes KeyError mudo), (2) escribe en contracts SOLO las columnas reales de la tabla (antes INSERT con n_simbolos → OperationalError: la rama positiva jamás comiteaba) y (3) declara la herramienta como entidad lógica y le gana la arista 'autoriza' desde la decisión que la autoriza — precedente del taller ADR-012 -autoriza-> tgd_validate.py (extremos declarados H06, cero huérfanos H07). Autoriza ADR-011/ADR-013 (gate de absorción). | 2 | aplicado | `4b917674c5… → deeee3da8a…` |
| 77 | Reparación A7-03 (changeset 77): el patrón detector de la clave declarativa histórica en tgd_memory_compiler.py portaba el literal contiguo 'TGD3-SSoT-CLAVE-RAIZ' — el grep de fuga del auditor (byte a byte sobre TODOS los archivos del núcleo) lo contaría como coincidencia aunque no sea la clave. Se construye ahora por FRAGMENTOS: detección idéntica en runtime, cero literal viajando en la herramienta (principio del vaciador: ningún literal de clave viaja). Autoriza ADR-014 (límites ⑤b) y ADR-018 (chequeo ⑦). | 2 | aplicado | `deeee3da8a… → ceb48dcb22…` |
| 78 | Reparación H-1 del Revisor Adversarial (changeset 78): modo_semilla de tgd_memory.py aceptaba bóvedas con cero patrones reportando VERDE con patrones_sembrados=0 y anclando MEMORIA_GENERACION=2 — la mutación de P23 exige que el paso 2¾ FALLE sobre un núcleo amnésico. Ahora la bóveda sin patrones se rechaza ANTES de construir la spec: estado ROJO, código VAULT_VACIA, exit≠0, sin tocar ssot_meta ni comitear nada. La P23.1 de la batería aserta además patrones_sembrados ≥ 30. Autoriza ADR-018 (regla consulta-nunca-ejecuta y memoria sustantiva) y el meta-reporte (validacion_por_mutacion). | 2 | aplicado | `ceb48dcb22… → 6ed6a25ea1…` |
| 79 | Changeset 79 (reorganización 7.5→8): Buscador pull puro como modo único de consulta de la memoria. tgd_memory.py: cabecera y help declaran que no existe --push ni inyección automática de patrones en el contexto del agente; --pre devuelve los 3-5 patrones más relevantes (TOP_N=5, ranking confianza × frecuencia, campo descartados, regla el_agente_pregunta_la_memoria_no_se_le_inyecta); --explica permanece sin tope (diagnóstico post-fallo). SKILL_TGD_ONBOARDING.md: regla de consulta obligatoria antes de cada changespec (disciplinar, no mecánica: el motor no bloquea, el agente pierde la experiencia heredada si no consulta). contract_sync re-ancla el contrato AST de tgd_memory.py en la misma transacción. Autoriza ADR-018 y la orden del Propietario. | 2 | aplicado | `6ed6a25ea1… → 0aefe3cf04…` |
| 80 | Fase 8 · changeset #80 · FIX A8-D1 (Auditor 8, tarea_4): la rama YA_SEMBRADA de modo_semilla en tgd_memory.py llamaba a C.version_esquema_base(...), función INEXISTENTE en tgd_common (la real es C.verificar_version_esquema, usada por tgd_amend:500 y tgd_validate:562), y encadenaba and/or sobre una conexión readonly que nunca se cerraba. Reproducido: --semilla sobre proyecto sembrado → AttributeError, stdout VACÍO, exit 1 (traceback = prosa, viola 'JSON puro, cero prosa'). Corrección: 'memoria_generacion': _meta('MEMORIA_GENERACION') (la versión de esquema la valida tgd_amend antes de escribir) y cero conexiones leakadas. La salida YA_SEMBRADA es JSON puro con exit 0 (rama idempotente documentada). Prueba nueva P23.8 (re-siembra → YA_SEMBRADA JSON + exit 0 + 0 escrituras). Re-anclaje de contrato en el MISMO changeset (ADR-012). Autoriza: ADR-019 (enmienda de la Fase 8, changeset #82 — redactada ANTES que este código conforme ADR-012 verdad-antes-que-código). | 1 | aplicado | `0aefe3cf04… → ff368efbe0…` |
| 81 | Fase 8 · changeset #81 · FIX A8-D2 (Auditor 8, tarea_4): el casamiento por subcadena bidireccional SIN tope de modo_explica hacía que una consulta de UN carácter devolviera la bóveda completa (--explica 'A' → 30/30, 'E' → 29/30, 'O' → 26/30; 'A' es subcadena de valores de contexto como 'amend') e inundara el contexto del agente — exactamente lo que TOP_N=5 evita en --pre, y ruido estadístico para la telemetría de Fase 8. Corrección: (1) longitud mínima 3 con veredicto JSON estructurado CONSULTA_CORTA y exit 2 (cero prosa); (2) prioridad de casamiento EXACTO sobre subcadena (los exactos rankean primero, marcados en salida); (3) tope por defecto EXPLICA_TOPE=10 con descartados contados, desactivable SOLO con --completo explícito (dump consciente que NO cuenta como telemetría de uso — ADR-019 §4 DUMP_NO_ES_USO); (4) el envolvente fail-closed de main() se extiende a --explica (EXPLICA_ERROR, la lección A8-D1: toda rama sin cobertura aborta estructurada). Auto-superación pre-commit: la primera redacción de la clave de orden negaba una cadena (-('exacto'…)) y reventaba con TypeError capturado; corregida con marcador booleano ANTES de comitear (hallazgo propio, documentado). Prueba nueva P23.9 (--explica 'A' → nunca 30/30). Re-anclaje de contrato en el MISMO changeset (ADR-012). Autoriza: ADR-019 (changeset #82). | 1 | aplicado | `ff368efbe0… → 2774d8d7ec…` |
| 82 | Fase 8 · changeset #82 · ENMIENDA ADR-019 (Memoria Instrumentada: telemetría gobernada y confianza Bayesiana). Redactada y comiteada ANTES que el código del motor (ADR-012: verdad antes que código). Incorpora las 4 adiciones de esquema OBLIGATORIAS del Auditor 8 (proyecto_id, UNIQUE, memoria_generacion, n_ops), el fix de las DOS desviaciones lógicas halladas en el PLAN_MAESTRO_V8 (CHECK sin PENDING; aritmética 63/21→66/22 por la tabla hermana changeset_outcome que el propio plan recomendaba decidir aquí), los criterios verificables del juez y las deudas nuevas H23/H24/H25. Deriva de ADR-010/ADR-018, implementa el handoff del Auditor 8 (ADR-016). El código llega en los changesets #83–#89 con su contract_sync en cada uno. | 4 | aplicado | `2774d8d7ec… → 291ba303c7…` |
| 83 | Fase 8 · changeset #83 · SCHEMA_V4 (ADR-019 §1): nacen las dos tablas de telemetría DENTRO de esta transacción (patrón de preparar_schema_v3, idempotente, sentencia a sentencia — nunca executescript). (1) system_pattern_usage (GOBERNADA: entra a tgd_common.TABLES, al dump canónico, al GLOBAL_STATE_HASH y al ancla de contadores del manifiesto) con las CUATRO adiciones obligatorias del Auditor 8: proyecto_id TEXT NOT NULL (hash corto de 8 hex del nombre del proyecto, calculado por la función pura C.proyecto_id_anon — jamás nombre real, chequeo ⑦), UNIQUE(patron_id, changeset_id) (antídoto anti-inflación R3, código USAGE_DOUBLE_LOG), memoria_generacion INTEGER NOT NULL (telemetría de generaciones de bóveda distintas no se mezcla) y n_ops INTEGER NOT NULL (trivialidad auditable por SQL, R3c); veredicto_final nace PENDING — DESVIACIÓN DECLARADA del DDL del plan maestro, que omitía PENDING aunque su regla §3.2.4 exige que la fila nazca PENDING (hallazgo previo a codificar). tasa_de_exito y n_usos NO son columnas: agregados derivables. (2) changeset_outcome (DIARIO DEL JUEZ: entra a TABLAS_DIARIO — no invalida el hash de agentes trabajando, igual que changesets; el denominador completo R3a exige una fila por changeset cerrado aunque nadie consultara memoria) con UNIQUE(changeset_id) y n_usos recalculado. (3) Guard NEW-01: 6 disparadores nuevos — el inventario pasa de 60 a 66 sobre 22 tablas (DESVIACIÓN DECLARADA del plan: §2.2 decía 63/21 sin contar la tabla hermana que su propia §3.3 recomienda decidir aquí; esta ES la decisión: hermana, para no contaminar los agregados por patrón con sentinels). (4) SCHEMA_VERSION=4 en ssot_meta y SCHEMA_VERSION_SOPORTADA=4 en tgd_common (META-5 intacto: v3 legítima, v5+ rechazada). (5) Migración menor de system_patterns por changeset: columnas severidad (TEXT DEFAULT 'media', CHECK alta|media|baja) y fuente_verificada (TEXT, JSON {changeset_id, ref_decision, evidencia_ruta}) — la bóveda solo gana gobernanza, no dominio. (6) PROYECTO_ID se ancla una vez en ssot_meta (idempotente). Nuevos símbolos en tgd_common: proyecto_id_anon, wilson_95, confianza_estimada_bayes, USO_VEREDICTOS, PATRON_SEVERIDADES. Nuevo módulo del motor: tgd_telemetry.py (SCHEMA_V4, preparar_schema_v4, version_motor_sello, juez_cerrar_changeset) — nacido del límite de exports F13 (plan §3.2.6, precedente #41). Las funciones Bayesianas viven en tgd_common como CÁLCULO PURO de lectura (el compilador las usa en #88). Re-anclaje de contrato en el MISMO changeset (ADR-012). Autoriza: ADR-019 (changeset #82). | 1 | aplicado | `291ba303c7… → f7545ccd98…` |
| 84 | Fase 8 · changeset #84 · op pattern_usage_log (ADR-019 §2b): primer evento de telemetría real del taller — el agente consultó PAT-GOB-EST-002 (cadena de estado) y lo confirmó para el changeset #80 (retroactivo: el changeset está cerrado/aplicado, la fila nace con el veredicto histórico COMMIT_VERDE del juez — ADR-019 §2d adjudicación inmediata). Probar la puerta: RI-8 intacto (el Buscador no escribe; esta spec entra por tgd_amend con guard NEW-01 sobre system_pattern_usage). Re-anclaje de contrato en el MISMO changeset (ADR-012). | 2 | aplicado | `f7545ccd98… → aa7b703845…` |
| 85 | ABORT tgd_amend: USAGE_CHANGESET_INVALIDO: changeset #85 no existe en el diario — la telemetría se ancla a transacciones reales (ADR-019 §2b.2) | 0 | abortado | `aa7b703845… → aa7b703845…` |
| 86 | Fase 8 · telemetría de consulta confirmada (ADR-019 §3): el agente consultó el Buscador con --pre y confirmó la consulta para la spec spec_prueba85.json — 2 patrón(es) dentro del tope TOP_N, changeset previsto #87. El veredicto final lo fija el juez al cerrar el changeset real (RI-8: la memoria consulta, nunca ejecuta). | 2 | aplicado | `aa7b703845… → f48df08cbf…` |
| 87 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre aa7b703845fe… y el estado actual es f48df08cbff8… — re-redactar la enmienda | 0 | abortado | `f48df08cbf… → f48df08cbf…` |
| 88 | Fase 8 · changeset #85 · flag --confirmar-consulta en tgd_memory.py (ADR-019 §3) + refinamiento de la op pattern_usage_log en tgd_telemetry.py (ADR-019 §2b/§2d). (1) El flag es COMPLEMENTO de --pre (nunca modo propio): solo aborta CONFIRMA_SIN_PRE con veredicto JSON exit 2; sin el flag el comportamiento de fase 7.5 queda EXACTO (cero subprocesos, cero escrituras). (2) Con --pre: tras emitir los avisos, construye UNA spec de telemetría con los avisos DENTRO del tope TOP_N (los descartados no son uso: DUMP_NO_ES_USO §4) y la delega al subproceso tgd_amend.py — patrón idéntico a --semilla (la única escritura de tgd_memory.py es por la puerta de enmienda; RI-8 intacto y re-verificado). (3) La fila referencia el changeset REAL previsto (MAX+2: la propia spec de telemetría toma MAX+1): el veredicto medirá el outcome del trabajo del agente, no el éxito auto-referencial de la telemetría; si el agente nunca aplica la spec consultada, la fila queda PENDING VISIBLE (telemetría negativa, no fila falsa). (4) La op pattern_usage_log acepta ahora changeset PREVISTO (hasta MAX+2: esta spec + la real siguiente) naciendo PENDING; ids más lejanos abortan USAGE_CHANGESET_INVALIDO (spec mal construida, fail-closed); la telemetría EMBEBIDA en una changespec real (sin changeset_id) sigue tomando MAX+1 (diferido normal §2d). (5) La salida de --pre declara ranking: bayesiano|curado (degradación limpia §5e) y telemetria: solicitada|no_solicitada con el changeset previsto y los ids confirmados. (6) Cambios verificados en vivo: flag solo → CONFIRMA_SIN_PRE exit 2; --pre --confirmar-consulta → 2 filas PENDING (changeset previsto) + changeset de telemetría comiteado; el intento previo fallido quedó como changeset abortado a la vista con su outcome ABORT_ROJO. Este MISMO changeset es el changeset real consultado: el juez fijará las filas PENDING a su cierre (ciclo diferido demostrado). Re-anclaje de contrato en el MISMO changeset (ADR-012). Autoriza: ADR-019 (changeset #82). | 1 | aplicado | `f48df08cbf… → 5f55d94e40…` |
| 89 | Fase 8 · changeset #86 · Trigger de telemetría en commit/abort + integración del 4º diario (PLAN_MAESTRO_V8 §3.3/§1, ADR-019 §2c/§1e). (1) El juez ya escribe veredicto_final y denominador: aplicar_spec llama a tgd_telemetry.juez_cerrar_changeset DENTRO de la misma transacción al COMMIT (fija las filas PENDING del changeset y escribe su fila changeset_outcome con n_usos REAL recalculado) y en la sesión de abort al ABORT (clasificado ABORT_ROJO vs ABORT_ESTADO — STATE_OUTDATED/carrera no cuenta contra el patrón); verificado en vivo: changesets abortados con outcome y filas PENDING fijadas. (2) changeset_outcome queda anclado en el manifiesto firmado como 4º diario del juez (diarios.changeset_outcome.sha256; None legítimo solo en bases pre-V4; reescritura sin re-firmar = ROJO OUTCOME_ANCLA_ROTA en NEW-02). (3) La amnistía aritmética H09/C5b se extiende al 4º contador: línea 'Contadores al render' de TGD_07 ahora incluye changeset_outcome vivo (render, extractor _extraer_contadores, patrón AND de _solo_diferencia_contadores y puerta _contadores_publicables actualizados en tándem — amnistía acotada, no ampliada: los 4 números deben ser los VIVOS). (4) tgd_generate_views: contador vivo del diario changeset_outcome (H09) y sección de tabla con nota ADR-019. (5) NEW-06 USO_GOBERNADO (verificación 34, ADDITIVA — los 33 previos intactos): tablas V4 completas o SCHEMA_VERSION<4 estructural-verde; UNIQUE sin violaciones; sin patrones fantasma; sin PENDING sobre changeset cerrado; proyecto_id 8-hex anónimo; denominador sin huecos desde la adopción V4 con n_usos recalculado y veredicto del outcome coherente con el diario. Verificado: 34 checks corren, NEW-01 reporta 66 disparadores = 66 esperados (17 gobernadas + 5 diarios × 3) dinámico desde tgd_common. Re-anclaje de contrato en el MISMO changeset (ADR-012). Autoriza: ADR-019 (changeset #82). | 1 | aplicado | `5f55d94e40… → 36211c3dab…` |
| 90 | Fase 8 · changeset #87 · Severidad y fuente verificada (ADR-019 §6, PLAN_MAESTRO §1 fila 8). (1) pattern_upsert acepta severidad ∈ {alta,media,baja} (enum cerrado, curación humana — default 'media') y fuente_verificada JSON con EXACTAMENTE {changeset_id, ref_decision, evidencia_ruta}: changeset_id entero EXISTENTE en el diario, ref_decision accepted (autorización Nivel 1), evidencia_ruta = NOMBRE CANÓNICO de un archivo de log existente bajo 04_Evidencia_Correcciones/ SIN barras, sin .. y sin cadena vacía (fail-closed con códigos estables; la ruta cruda NO viaja en la bóveda). (2) El INSERT escribe las columnas nuevas (migración del changeset #83). (3) Compilador: emite severidad/fuente_verificada como objetos cerrados y el campo DERIVADO confianza_estimada {estimada, wilson_95:[lo,hi], n_usos, exitos} junto al prior curado INTACTO — SOLO con el flag --telemetria (la generación siguiente hereda la estimación; compilaciones de auditoría la omiten); la bóveda JAMÁS lleva telemetría cruda (BOVEDA_SIN_TELEMETRIA_CRUDA). (4) Scrub ⑦ extendido: dos tokens nuevos (ruta_evidencia_cruda: evidencia_ruta con barra; ruta_evidencia_relativa: con ..) — defensa de profundidad tras la validación de la puerta. (5) Verificado en vivo: compilador --probar --telemetria → VERDE, 3 patrones con confianza_estimada (el taller ya tiene 3 filas de uso reales), chequeo ⑦ 0 tokens; P23.11 unittests 8/8 (0.9/0→0.9; 5/5→0.95; 0/5→0.45; monotonía; Wilson contiene p; n=0 → (None,None); límites 0/1). Re-anclaje de contrato en el MISMO changeset (ADR-012). Autoriza: ADR-019 (changeset #82). | 1 | aplicado | `36211c3dab… → ad5278abbb…` |
| 91 | Fase 8 · changeset #88 · Confianza Bayesiana en compilación + siembra con procedencia (PLAN_MAESTRO §1 fila 9, ADR-019 §5/§6c). (1) La matemática vive en tgd_telemetry como cálculo PURO: confianza_estimada_bayes(prior, éxitos, n_usos, α₀=5) = (α₀·prior + éxitos)/(α₀ + n_usos) — media de la posterior Beta(α₀·p+éxitos, α₀·(1−p)+fallos); wilson_95(exitos, n) con z=1.959963984540054 redondeado a 4 decimales; n=0 → prior intacto y Wilson (None,None) no publicado. (2) El compilador importa AMBAS funciones y las estampa SOLO con --telemetria como campo DERIVADO {estimada, wilson_95, n_usos, exitos} junto al prior curado INTACTO (pattern_upsert NUNCA acepta una confianza_estimada como entrada: la evidencia no imita al curador — invariante 2 de la regla de oro §4.2). (3) modo_semilla propaga severidad y fuente_verificada desde la bóveda heredada: los patrones del siguiente proyecto nacen con su procedencia (ADR-019 §6c). (4) Ranking del Buscador con degradación limpia: la salida de --pre declara ranking: bayesiano|curado según haya telemetría confirmada (≥1 fila con veredicto ≠ PENDING) o no — proyectos recién onboardeados degradan a confianza × frecuencia sin escribir nada (lectura query_only). (5) P23.11 verificada en vivo: 8/8 unittests cerrados (incluye monotonía en éxitos y Wilson conteniendo la proporción muestral para 5 casos). Re-anclaje de contrato en el MISMO changeset (ADR-012). Autoriza: ADR-019 (changeset #82). | 1 | aplicado | `ad5278abbb… → ad5278abbb…` |
| 92 | Fase 8 · changeset #89 · Skill + núcleo + re-publicación (PLAN_MAESTRO §1 fila 10, ADR-019 §9). (1) SKILL_TGD_ONBOARDING.md gana el Paso 2¾½: constatar la IDEMPOTENCIA de --semilla (YA_SEMBRADA JSON exit 0 — reintentos de onboarding y cortes de luz ya no asustan: A8-D1 cerrado en el usuario final) y explicar --confirmar-consulta (qué hace: delega a la puerta; qué NO hace: no escribe por sí solo, no amnistía, un dump no es telemetría); conteo de verificaciones 33→34. La Skill viaja bajo firma en el pliego → re-firmada en la publicación final. (2) tgd_evolve (vaciador evolutivo): el núcleo viaja con 14 scripts (tgd_telemetry.py entra a permitidos NEW-E y al pliego esperado NEW-L), SCHEMA_VERSION=4 en su fundación, las tablas de telemetría VACÍAS (verificación ② extendida: system_pattern_usage y changeset_outcome a 0 filas — la telemetría del proyecto origen JAMÁS viaja), la bóveda compilada CON --telemetria (campo derivado {estimada, wilson_95, n_usos, exitos} de los 3 patrones con uso real; prior curado intacto; chequeo ⑦ VERDE), clave nueva os.urandom(32) sin relajación, y NEW-01/02/03/06 exigidos en VERDE sobre el núcleo recién descomprimido (verificado en vivo: ROJO 15/34 global por datos ausentes — DEUDA-H20/H24 — con la raíz de confianza y el uso gobernado en VERDE). (3) tgd_checks_v2.PLIEGO_ARCHIVOS añade 01_Motor_SSoT/tgd_telemetry.py: la puerta de telemetría viaja bajo firma — reprogramarla (un --push encubierto, una amnistía de USAGE_*) sin re-firmar es ROJO INSTRUCCIONES_ANCLA (P18). (4) NUCLEO_ORIGEN_SHA256 del regenerado: 7219c6b41f32e10206da1fbdf1b3cc62748de443256caa7ba07af586f270ff63 (canal separado; el zip dentro del Taller es byte a byte este). Re-anclaje de contrato en el MISMO changeset (ADR-012). Autoriza: ADR-019 (changeset #82). | 1 | aplicado | `ad5278abbb… → 8ea2447747…` |
| 93 | ABORT tgd_amend: USAGE_CAMPO_INESPERADO: la spec de telemetría trae claves fuera del esquema cerrado (veredicto_final) — sin amnistías (ADR-019 §2b.7) | 0 | abortado | `8ea2447747… → 8ea2447747…` |
| 94 | Fase 8 · changeset adicional (auto-superación + batería) · La batería adversarial pasa de 16 a 25 pruebas y el gate de absorción gobernó al Diseñador por tercera vez: (1) La batería unificada daba 57869B > 48000B (FILE_TOO_LARGE del contrato F13): se divide siguiendo el precedente del changeset #41 — módulo NUEVO tgd_battery_f8.py (18658B, 9 pruebas: P23.8-P23.11 y familia P24.1-P24.5) importado por tgd_battery.py (40898B) con import perezoso para romper el ciclo; tgd_evolve lo añade a los permitidos NEW-E (el núcleo viaja con 15 scripts). (2) DEFECTOS PROPIOS hallados y corregidos ANTES de publicar (cláusula de auto-superación): (a) D8-01: modo_explica medía la longitud mínima sobre la consulta CON strip() — una consulta de solo espacios ('   ') pasaba el filtro y degeneraba igual que 'A' (la rama exacta que A8-D2 persigue); corregido midiendo también la longitud bruta; (b) D8-02: la op pattern_usage_log abortaba USAGE_CAMPO_INESPERADO en vez de USAGE_VEREDICTO_JUEZ cuando el agente traía veredicto_final (el check genérico de claves corría antes que la regla solo-juez): reordenado — la señal difícil de falsificar se nombra por su nombre (P24.3 lo exige); (c) D8-03: la PRUEBA P23.11 tenía la aritmética equivocada ((5·0.5+0)/15 = 0.1667, no 0.25): el unittest corregido valida el motor, no la expectativa; (d) P24.4 exigía cobertura de denominador sobre TODA la historia (los changesets pre-V4 #1-#79 son pre-instrumentación): corregida para medir desde la adopción V4 (primer outcome), como NEW-06. (3) Corrida final sobre el taller: BATERÍA 25/25 CONFORME (P01-P16 intactas + 9 nuevas). Re-anclaje de contrato en el MISMO changeset (ADR-012). Autoriza: ADR-019 (changeset #82). | 1 | aplicado | `8ea2447747… → 52e9eb834b…` |
| 95 | Fase 9 · changeset #95 · ENMIENDA ADR-020 «Telemetría Retroactiva Convergente y ciclo de vida de capacidades» (ADR-012: la enmienda ANTES que el código). Enmienda ADR-019 §2c/§2d con las tres reglas del PLAN_MAESTRO_V9 §3.95: (1.1) retroactivo convergente — todo log retroactivo contra changeset cerrado recalcula outcome.n_usus EN LA MISMA TRANSACCIÓN, sin inventar denominador pre-V4 (fail-closed, DEUDA-H24); (1.2) juez dentro del hash — el cierre de telemetría del camino de COMMIT corre ANTES de fijar h1 (eslabón con hash provisional ajustado en la misma tx); (1.3) veredicto retroactivo — el retroactivo contra abortado lee el veredicto_final del outcome, el estado del diario es fallback. Además: §2 ranking bayesiano vivo en --pre (A9-D05), §3 manifiesto rehusa con drift (A9-D07), §4 capability_retire con arista de retiro 'afecta' documentada (A9-D08). Criterio USO_RETROACTIVO_CONVERGENTE con cotejo P24.6; dependencias ADR-020 -autoriza-> P6.3 y ADR-020 -autoriza-> D6 (extremos declarados: H06/H07 verdes). Sin código de motor en este changeset: no lleva contract_sync. | 3 | aplicado | `52e9eb834b… → fbb81d0b7e…` |
| 96 | Fase 9 · changeset #96 · FIX A9-B01 (BLOQUEANTE) en tgd_telemetry.py: la telemetría retroactiva contra un changeset CERRADO es CONVERGENTE. op_pattern_usage_log, rama de adjudicación: (1) el veredicto de la fila retroactiva lee el veredicto_final del changeset_outcome cuando existe — el juez ya clasificó ABORT_ESTADO vs ABORT_ROJO al cerrar; el estado del diario queda como fallback (ADR-020 §1.3); (2) tras el INSERT, el UPDATE recalcula changeset_outcome.n_usos = (SELECT COUNT(*) de filas de uso de ese changeset) y refresca ts, EN LA MISMA TRANSACCIÓN (ADR-020 §1.1; el motor recalcula, no declara — ADR-019 §2c/ADR-002). Pre-V4 sin fila outcome: el UPDATE no matchea y no se inventa denominador (fail-closed, DEUDA-H24). Compatibilidad con la historia verificada: el retroactivo del taller contra #80 (pre-V4) mantiene el comportamiento previo (sin outcome → sin UPDATE); la telemetría del taller (3 filas) y sus outcomes quedan intactos; P24.2 sigue pasando. En el MISMO changeset: prueba P24.6 (retroactivo convergente: primer log exit 0 → outcome.n_usos == COUNT(*) en la misma tx → republish → VERDE 34/34 con NEW-06 VERDE sin USO_NUSOS_DESINCRONIZADO → segundo log → USAGE_DOUBLE_LOG exit 1) en tgd_battery_f8.py (25988B, 16 exports — dentro de 48000B/30) + registro en la lista PRUEBAS de tgd_battery.py (26 pruebas) + contract_sync (ADR-012: la edición de motor y su re-ancla en el mismo changeset). NEW-06 NO se toca (el check es correcto: detectó el defecto; lo roto era el dato). Autoriza: ADR-020 (changeset #95). | 1 | aplicado | `fbb81d0b7e… → 1747459141…` |
| 97 | Fase 9 · changeset #97 · FIX A9-D04 en tgd_amend.py: el juez cierra ANTES de fijar h1. Camino de COMMIT de aplicar_spec, nuevo orden (ADR-020 §1.2): INSERT de changesets con hash_after provisional (h0) → juez_cerrar_changeset (fija veredicto_final de las filas PENDING y escribe la fila changeset_outcome) → h1 = C.state_hash → UPDATE del eslabón a h1 → UPDATE de ssot_meta.GLOBAL_STATE_HASH — en la MISMA transacción. El estado publicado incluye el veredicto del juez: el SSOT_META_STALE transitorio tras un commit telemetrizado desaparece; el eslabón provisional jamás es visible fuera de la tx y after[i]==before[i+1] (H02) no se rompe (changesets es diario: el UPDATE corre en sesión del motor, guard OK, no toca el GSH). El camino de ABORT NO se toca (los abortados no adelantan la cadena; la ventana residual de divergencia dump-vs-padre del abort se documenta en la skill — changeset #99, no se «arregla» rompiendo la cadena). En el MISMO changeset: prueba P24.7 (copia → --pre --confirmar-consulta con spec real → re-draft con el state_hash_after del último aplicado → aplicar → [VERDE] H02 INMEDIATO sin republish previo y sin línea de defecto SSOT_META_STALE → tras republish VERDE 34/34) en tgd_battery_f8.py (30368B, 17 exports — dentro de 48000B/30) + registro en tgd_battery.py (27 pruebas) + contract_sync (ADR-012). tgd_amend.py: 40342B, 30 exports — en el límite exacto del contrato, medido ANTES del sync (F13). Autoriza: ADR-020 (changeset #95). | 1 | aplicado | `1747459141… → 7b84a8a039…` |
| 98 | Fase 9 · changeset #98 · FIX A9-D01: P24.2 con objetivo DINÁMICO. La prueba _p24_2_doble_log de tgd_battery_f8.py reemplaza el changeset 80 cableado (numeración histórica del taller, que en proyectos absorbidos abortaba con USAGE_CHANGESET_INVALIDO y reportaba 'PASA (GRAVE)' aunque la protección estaba intacta — hallazgo A9-D01 del Auditor 9, demostrado en vivo sobre el changeset #11 del proyecto legado CajaNorte: 24/25) por el último changeset aplicado con fila outcome y SIN fila de uso para PAT-GOB-CONC-001 (misma consulta dinámica que P24.6, vía _objetivo_p24): la prueba es portable a cualquier paquete con historia V4. El mensaje de fallo ahora DISTINGUE causas: 'PASA (GRAVE)' solo cuando el primer log commitó y el segundo no abortó con USAGE_DOUBLE_LOG; si el primer log aborta, se reporta la causa real (fail-closed: la prueba declara su bloqueo, no un falso grave). La protección subyacente (UNIQUE + USAGE_DOUBLE_LOG) no cambia. En el mismo changeset: contract_sync (ADR-012). Autoriza: ADR-020 (changeset #95). | 1 | aplicado | `7b84a8a039… → eec78ab82f…` |
| 99 | Fase 9 · changeset #99 · FIX A9-D02 + A9-D03 (documental + pista de fricción). (A9-D02) SKILL_TGD_ONBOARDING.md (copia del taller en 04_Evidencia_Correcciones/onboarding/): el Paso 2¾ gana el PRERREQUISITO visible — antes de sembrar crea TU decisión accepted que autoriza heredar la memoria (p. ej. ADR-MEM-107 'Adopción de la memoria evolutiva heredada') y siémbra con --semilla --autoriza <tu-ADR>; el default ADR-018 solo aplica si numeraste tu decisión igual; sin una decisión accepted local la puerta rehusa con SIEMBRA_RECHAZADA (fail-closed: PATTERN_ORIGEN_GOBERNADO aplicada a la herencia). El Paso 2¾½ de idempotencia queda tras el paso nuevo (la re-siembra YA_SEMBRADA no exige --autoriza). (A9-D03) Paso nuevo 2⅞ «La regla de oro del expect_hash»: el expect_hash de la spec es el hash del PADRE PUBLICADO — el state_hash_after del último changeset APLICADO —, que NORMALMENTE coincide con el GLOBAL_STATE_HASH del validador; EXCEPCIÓN tras un abort con telemetría confirmada o un commit que cerró filas de telemetría (el validador imprime el dump recalculado, la puerta exige el padre); si STATE_OUTDATED aparece dos veces seguidas, leer el hash del mensaje de error de la puerta o consultar SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1. Además check_h02 de tgd_checks_v2.py: cuando reporta SSOT_META_STALE añade a la línea de detalle la misma pista operativa ('si hay aborts/commits con telemetría tras el último changeset aplicado, la puerta espera el state_hash_after del último APLICADO'). El núcleo regenera su propia copia de la SKILL en el vaciador final (tgd_evolve). En el mismo changeset: contract_sync (ADR-012) — re-ancla tgd_checks_v2.py (45609B, 27 exports) y absorbe la SKILL bajo la nueva firma (la SKILL es evidencia estable anclada: el NEW-02 en ROJO por EVIDENCIA_ANCLA_ROTA se cierra con este sync + republish). Autoriza: ADR-020 (changeset #95). | 1 | aplicado | `eec78ab82f… → 721c1bd97b…` |
| 100 | Fase 9 · changeset #100 · FIX A9-D05 en tgd_memory.py: el orden de --pre es ahora BAYESIANO de verdad (ADR-020 §2). modo_pre: una sola consulta AGRUPADA al inicio (readonly, dentro del try de lectura: SELECT patron_id, COUNT(*) n, SUM(veredicto_final='COMMIT_VERDE') e FROM system_pattern_usage GROUP BY patron_id) carga la señal; el peso de cada aviso = confianza_estimada_bayes(confianza, exitos, n_usos) de tgd_telemetry (α₀=5; con 0 usos devuelve el prior curado intacto — R6a: un patrón bueno no se degrada por mala suerte inicial); el sort es (-peso, -frecuencia, id) — la señal de fase 7.5 desempata y el id hace el orden totalmente determinista. El campo 'peso' del JSON pasa a llevar la estimación. --explica NO se toca (su regla dominante es el casamiento exacto y su docstring declara confianza × frecuencia). La etiqueta 'ranking: bayesiano' de _modo_ranking queda sin cambios (≥1 fila confirmada) y ahora dice la verdad: el orden CONSUME la señal. RI-8 intacta: la señal se lee con una SELECT agrupada query_only, sin SQL de escritura (P24.5 debe seguir 4/4). En el MISMO changeset: prueba P23.12 (la diferencial del Auditor 9 en una copia: consulta confirmada + spec aplicada → telemetría COMMIT_VERDE → log retroactivo legítimo de PAT-ARQ-CAP-007 contra un changeset cerrado con outcome → re---pre → PAT-ARQ-CAP-007 PRIMERO por delante de PAT-RES-FK-010, pesos cotejados contra la fórmula (5·0.9+e)/(5+n) con los (e, n) reales de la copia; sin bayes, el orden curado 0.9 vs 1.8 lo dejaba tercero) en tgd_battery_f8.py (40408B, 18 exports — dentro de 48000B/30) + registro en la lista PRUEBAS de tgd_battery.py (28 pruebas) + contract_sync (ADR-012). tgd_memory.py 27284B. Nota de honestidad: la aritmética ilustrativa del plan (2/4 → 0.7222) corresponde al proyecto legado del auditor con UNA fila por spec confirmada; la copia del taller deja 4 filas (una por patrón confirmado) + 1 retroactiva — el cotejo de P23.12 verifica la FÓRMULA con los (éxitos, usos) reales de la copia (2/2 → 0.9286; 1/1 → 0.9167), no un número mágico. Autoriza: ADR-020 (changeset #95). | 1 | aplicado | `721c1bd97b… → 97aaebe361…` |
| 101 | Fase 9 · changeset #101 · FIX A9-D07 en tgd_manifest.py: el manifiesto REHÚSA firmar una base cuyo motor tiene drift de contrato. Antes de firmar, además de STALE_PUBLICATION, main() ejecuta la verificación de contratos contra disco reusando verificar() de tgd_contract_scan (misma conexión readonly) y aborta con código estable CONTRACT_DRIFT_PUBLICACION ('el motor tiene N archivo(s) sin contrato o mutados (CONTRACT_MISSING/CONTRACT_DRIFT) — sincronizar por la puerta (tgd_amend con contract_sync) antes de publicar; el manifiesto no firma una base que no pasa sus propias verificaciones (ADR-015, ahora también para contratos)'). Racional: el manifiesto ancla los hashes de DISCO (tgd_manifest.py:147), así que re-firmar con un archivo mutado sin contract_sync absorbería la mutación para NEW-02 — el gap de defensa en profundidad que el Auditor 9 demostró (firmaba exit 0 con el drift presente). La excepción legítima del núcleo sin publicar (DEUDA-H20) no choca: un núcleo recién vaciado tiene sus contratos sincronizados por tgd_evolve en su fundación. En el MISMO changeset: prueba P24.8 (en una copia auto-contenida: sync POR LA PUERTA → publicar → mutación sin sync → views+manifest exit ≠ 0 con CONTRACT_DRIFT_PUBLICACION y el manifiesto NO reescrito → restaurar → publica exit 0) en tgd_battery_f8.py (45216B, 19 exports — dentro de 48000B/30) + registro en la lista PRUEBAS de tgd_battery.py (29 pruebas) + contract_sync (ADR-012). Nota de honestidad: la copia del taller no sirve directamente como base de la prueba porque los cambios de fase viven SIN sync por diseño dentro de cada changeset (el sync viene en el MISMO changeset); la prueba se auto-contiene con su propio sync inicial — la operación legítima que el sistema documenta. Autoriza: ADR-020 (changeset #95). | 1 | aplicado | `97aaebe361… → 95adeb4d4d…` |
| 102 | Fase 9 · changeset #102 · FIX A9-D08: ciclo de vida de capacidades completo + marca generador preservada. (a) NUEVA op tipada capability_retire — registrada en tgd_amend.OPERACIONES, implementada en tgd_telemetry.py (el gate de absorción F13 abortó el primer intento en tgd_amend.py: 31 > 30 exports tras el changeset #97; mismo precedente que pattern_usage_log en #84): exige autoriza accepted (ABSORPTION_GATE_BYPASS estructurado sin ella — misma regla que declare); fail-closed de coherencia física CAPABILITY_STILL_PRESENT si el archivo SIGUE presente en el motor (el par archivo-contrato se retira JUNTO en el mismo changeset); borra la fila de contracts con la clave relativa a la base (la misma forma que extraer_contrato: ../01_Motor_SSoT/x.py) y aborta si no hay contrato que retirar (fail-closed); decae la arista 'autoriza' con motivo (event sourcing, dependency_deprecate como referencia de estilo); y deja la entidad lógica con una arista ACTIVA de retiro — el enum de tipo_arista es CERRADO y esta fase NO lo extiende: se REUSA 'afecta' con motivo explícito 'retira_decision: …' (la decisión de retiro AFECTA a la herramienta retirada), decisión documentada en ADR-020 §4 (sin GRAPH_ORPHAN). (b) tgd_contract_scan.sincronizar PRESERVA generador='capability_declare' si la fila almacenada ya lo tenía: el sync re-ancla el AST, no la procedencia gobernanza del contrato — normalizarla a 'ast' perdía la marca del gate de absorción (A9-D08). (c) Prueba P24.9 — el ciclo completo en una copia: declare de un probe (con decisión accepted local) → scan VERDE + marca generador → sync POR LA PUERTA (la marca SOBREVIVE) → borrar el archivo probe → capability_retire POR LA PUERTA → scan VERDE sin CONTRACT_ORPHAN ni CONTRACT_MISSING → arista autoriza decaída visible con motivo + arista retiro 'afecta' activa (cero huérfanos). Módulo NUEVO tgd_battery_f9.py (12479B, 4 exports): tgd_battery_f8.py con las cinco pruebas de fase 9 daba 54544B > 48000B del contrato F13 — el gate de absorción lo abortó DURANTE este changeset y quedó en el diario; mismo precedente que #41 (batería separada de tgd_package) y #83 (tgd_telemetry.py). tgd_battery.py importa tgd_battery_f9 y registra P24.9 → batería 30/30. En el MISMO changeset: contract_sync (ADR-012). Medidas F13 tras los cambios: tgd_amend.py 40673B/30 exports (límite exacto), tgd_telemetry.py 23910B/15, tgd_contract_scan.py 20590B/12, tgd_battery.py 42499B/29, tgd_battery_f8.py 45039B/19, tgd_battery_f9.py 12479B/4 — todos bajo 48000B/30. Autoriza: ADR-020 (changeset #95). | 1 | aplicado | `95adeb4d4d… → e90b3cc07d…` |
| 103 | Fase 9 · changeset #103 · FIX A9-D06: ENMIENDA a ADR-014 — nuevo límite declarado ⑤f. Las cachés C1/C2/C3 del ADR-007 (tabla de contexto D4/C1, caché de herramientas D4/C2, caché de testeo D4/C3) son ALMACENES DEL MODELO del taller (el proceso con agentes P4.1/P4.2), no características del motor: el Buscador reprocesa la bóveda en cada consulta POR DISEÑO (determinismo y simplicidad — la BD tiene 23 tablas y NINGUNA de caché; --pre/--explica releen y re-casan los patrones en cada invocación; ningún script del motor implementa lectura/escritura de caché). Ninguna promesa de caché de consultas aplica al motor ejecutable; implementar una caché C2 real con invalidación por GSH queda como posibilidad futura (es feature, no reparación — NO se implementa en esta fase). Es verdad documentada donde antes había ambigüedad: los checks F02/DFD-1 validan la DECLARACIÓN del átomo clave_caché, no un comportamiento en runtime, y el Propietario no debe creer que el Buscador cachea. La enmienda inserta ⑤f entre ⑤c y (6) conservando el resto del texto de ADR-014 intacto. Además, una línea en la SKILL (sección «Qué NO incluye») declarando el límite para el onboarding. Cambio DOCUMENTAL: no hay código de motor en este changeset (no lleva contract_sync); la SKILL viaja bajo el ancla de evidencia estable y se absorbe con el republish. Autoriza: ADR-020 (changeset #95, §4 extiende ADR-014). | 1 | aplicado | `e90b3cc07d… → c05b559d71…` |
| 104 | Fase 9 · changeset #104 · AUTO-SUPERACIÓN del vaciador (precedente #43/#44 de la fase 6: la maquinaria de empaquetado se corrige a sí misma cuando el flujo lo exige). El allowlist NEW-E de tgd_evolve.py (citas ADR/PDR-0xx NORMATIVAS en cabeceras del motor) enumeraba los módulos de la batería existentes (tgd_battery.py, tgd_battery_f8.py) pero NO el módulo NUEVO tgd_battery_f9.py creado en el changeset #102 por el límite F13: el vaciador evolutivo ABORTÓ en la primera corrida de cierre de fase con 'NEW-E: rastro del taller en tgd_battery_f9.py: ADR-020 — el núcleo es universal'. La corrección es la misma clase de archivo que tgd_battery_f8.py (pruebas adversariales del motor con cabeceras de autorización ADR-0xx): se añade a la lista de EXCEPCIÓN DOCUMENTAL de NEW-E — citas normativas de autorización, no datos del taller. Sin esta corrección el núcleo v9 no puede regenerarse y los cuatro valores externos de la fase no existen. El abort quedó a la vista en la corrida del vaciador (los abortos viven a la vista: no se maquillan). En el MISMO changeset: contract_sync (ADR-012). Autoriza: ADR-020 (changeset #95). | 1 | aplicado | `c05b559d71… → 66c0b568d8…` |
| 105 | Fase 9 · changeset #105 · ENMIENDA a ADR-020 §4 (revisión pre-auditoría del Propietario, antes del handoff al Auditor 10): se declara el LÍMITE RESIDUAL del vector de inflación de confianza por telemetría retroactiva. El fix del bloqueante A9-B01 (changeset #96) garantiza la CONVERGENCIA del denominador (outcome.n_usus == filas reales, P24.6), pero NO la AUTENTICIDAD del evento de uso: un actor con acceso legítimo a la puerta (tgd_amend.py, límite ⑤b) puede loguear retroactivamente PAT-X contra N changesets APLICADOS distintos donde el patrón no se usó — P24.2 previene el doble log del MISMO par (patrón, changeset), no el log del mismo patrón contra N changesets distintos — e inflar la confianza Bayesiana estimada del patrón sin uso real. El ranking vivo (cambioset #100) CONSUME esa señal, así que la inflación se propaga al orden del Buscador. Mitigaciones actuales, declaradas: (1) P24.2 (una fila por par); (2) auditabilidad total (cada fila de uso vive en system_pattern_usage, anclada por el hash de estado y el manifiesto firmado — la inflación deja rastro verificable); (3) el prior curado (confianza de system_patterns) NUNCA se sobrescribe (ADR-019 §5a, R6a): la señal curada sigue siendo el término dominante con pocos usos (α₀=5) y la estimación solo se acerca a la frecuencia inflada con volumen alto de filas. Deuda con nombre (verificar_uso_real): si el uso de la telemetría se vuelve CRÍTICO para decisiones (ranking que gating automatizados), añadir a la puerta un cotejo de autenticidad que verifique la spec del changeset referido contra el disparador del patrón antes de aceptar el log retroactivo. Correlato documental: fila #39 de la matriz de tropiezos. Cambio DOCUMENTAL puro (decision_upsert): sin código de motor, sin contract_sync; la enmienda viaja en este changeset y el estado se re-publica. Autoriza: ADR-020 (changeset #95, §4 extensible); orden del Propietario en la revisión pre-auditoría. | 1 | aplicado | `66c0b568d8… → cbf98b3cb1…` |
| 106 | Fase 8 · telemetría de consulta confirmada (ADR-019 §3): el agente consultó el Buscador con --pre y confirmó la consulta para la spec changespec_v10_1.json — 2 patrón(es) dentro del tope TOP_N, changeset previsto #107. El veredicto final lo fija el juez al cerrar el changeset real (RI-8: la memoria consulta, nunca ejecuta). | 2 | aplicado | `cbf98b3cb1… → b96f2cbd75…` |
| 107 | Fase 10 · changeset #106 · A10-H02 (errata documental del Auditor 10): la sección valores_externos del FIX_REPORT_PHASE_9.json cita los cuatro valores de la línea base PRE-changeset #105 (GSH 66c0b568…, HMAC b28b3b51…, zip 23ae7040… / 1323258 bytes, núcleo 9742c6fc…) en vez de los re-publicados (cbf98b3c…, d052c392…, 7a73f636… / 1332580 bytes, 942b7661…). Nota de errata POR LA PUERTA (el sistema prefiere inmutabilidad de la evidencia): debt_insert DEUDA-A10-H02 + meta_set ERRATA_A10_H02, ambos bajo el hash de estado y la firma del manifiesto. DESVIACIÓN DECLARADA (D10-01): el PLAN_MAESTRO_V10 ubica el archivo en 00_Instrucciones_Auditor/ del taller, pero el zip v9 verificado (sha256 7a73f636…) contiene SOLO README_AUDITOR.md y MANIFEST.json ahí, y el handoff de fase 10 no lo incluye — el archivo no está en posesión del Diseñador 10; la errata se ancla aquí y se completa en la publicación de fase 10 (FIX_REPORT_PHASE_10.json §errata + VALORES_EXTERNOS_FASE_10.txt por canal separado). Cambio DOCUMENTAL puro: sin código de motor, sin contract_sync. Autoriza: PLAN_MAESTRO_V10 §1 changeset #106; AUDIT_REPORT_PHASE_10.json hallazgo A10-H02. | 2 | aplicado | `b96f2cbd75… → 0aa1e25dee…` |
| 108 | Fase 8 · telemetría de consulta confirmada (ADR-019 §3): el agente consultó el Buscador con --pre y confirmó la consulta para la spec changespec_v10_2.json — 2 patrón(es) dentro del tope TOP_N, changeset previsto #109. El veredicto final lo fija el juez al cerrar el changeset real (RI-8: la memoria consulta, nunca ejecuta). | 2 | aplicado | `0aa1e25dee… → 87a2eb0a13…` |
| 109 | Fase 10 · changeset #108 (A10-H03 del plan: errata de conteo): la prosa del paquete v9 declara «189 archivos» y el zip real contiene 190 (3893171 bytes sin comprimir, distribución verificada por el Auditor 10: 2+20+2+10+150+6 raíz). El hash del zip ancla el contenido real — no hay manipulación, solo prosa desfasada (probablemente un log añadido en la re-publicación de #105 sin actualizar el conteo). Reparación por la puerta: debt_insert DEUDA-A10-H03 + meta_set ERRATA_A10_H03; el conteo de la publicación de fase 10 lo calcula el MOTOR (tgd_package → MANIFEST.json, campo archivos, con sha256 por archivo) y se declara en VALORES_EXTERNOS_FASE_10.txt + FIX_REPORT_PHASE_10.json §errata — ningún número a mano (ADR-002). Cambio DOCUMENTAL puro: sin código de motor, sin contract_sync. Autoriza: PLAN_MAESTRO_V10 §1 changeset #107; AUDIT_REPORT_PHASE_10.json hallazgo A10-H03. | 2 | aplicado | `87a2eb0a13… → b7110c0185…` |
| 110 | Fase 10 · changeset #110 del plan · A10-H01 (ENMIENDA ANTES QUE CÓDIGO, ADR-012): enmienda a ADR-010 — dueño del criterio STATE_OUTDATED — declarando el LÍMITE encontrado por el Auditor 10: la guardia de tgd_amend.py ('if spec.get("expect_hash") and …', changeset #47/NEW-K) es OPCIONAL, no incondicional. Una changespec SIN expect_hash comitea sin cotejo contra el padre publicado; el propio auditor lo demostró (spec de retire sin la clave, exit 0) y 5 changespecs históricas de evidencia (v2_1, v2_2, v2_3, v4_3, v4_4) más las specs de telemetría de la batería (_spec_telemetria) tampoco la llevaban. La promesa NEW-K se leía como incondicional y no lo es: la bifurcación de cadena que cerró sigue siendo posible si el redactor omite la clave. Se declaran las mitigaciones reales verificadas y se AUTORIZA el endurecimiento del changeset siguiente (exigir expect_hash SIEMPRE, abort SPEC_SIN_EXPECT_HASH, prueba P24.10) — el código no se toca hasta que esta enmienda esté comiteada. Cambio DOCUMENTAL puro (decision_upsert + criteria_insert suffix): sin código de motor, sin contract_sync. Autoriza: PLAN_MAESTRO_V10 §1 changeset #108; AUDIT_REPORT_PHASE_10.json hallazgo A10-H01; ADR-012 (enmienda antes que código). | 2 | aplicado | `b7110c0185… → c3151ccf13…` |
| 111 | Fase 8 · telemetría de consulta confirmada (ADR-019 §3): el agente consultó el Buscador con --pre y confirmó la consulta para la spec changespec_v10_4.json — 2 patrón(es) dentro del tope TOP_N, changeset previsto #112. El veredicto final lo fija el juez al cerrar el changeset real (RI-8: la memoria consulta, nunca ejecuta). | 2 | aplicado | `c3151ccf13… → b8d56debcf…` |
| 112 | Fase 10 · changeset #109 del plan (endurecimiento A10-H01), AUTORIZADO por la enmienda a ADR-010 comiteada inmediatamente antes (ADR-012: enmienda antes que código). La puerta tgd_amend.py exige expect_hash SIEMPRE: abort de código estable SPEC_SIN_EXPECT_HASH cuando la spec no declara la clave (exit 1, rollback total, abort visible en el diario); la guardia STATE_OUTDATED de NEW-K queda INTACTA para el hash estelado (exit 3). Emisores internos alineados EN ESTE MISMO changeset (cada uno añade el expect_hash del padre publicado, sin tocar aserciones de fondo): (1) tgd_memory.py --confirmar-consulta y --semilla leen el padre publicado y lo declaran en la spec delegada; (2) el helper _spec_telemetria de tgd_battery_f8.py (P24.2/P24.3/P24.6 lo usan) lee el padre de la COPIA; (3) las specs inline de P24.4/P24.5/P24.7/P23.12/P24.8 pasan a construcción dinámica con el padre de la copia; (4) tgd_battery_f9.py gana la prueba NUEVA P24.10 (sin expect_hash → SPEC_SIN_EXPECT_HASH; estelado → STATE_OUTDATED exit 3; correcto → COMMIT), registrada en tgd_battery.py.PRUEBAS (batería 30 → 31, aditiva). F13 medido ANTES del sync: tgd_amend 40673B/30 exports → 41847B/30 · tgd_memory 27284B/10 → 28392B/10 · tgd_battery_f8 45039B/19 → 47499B/19 (cerca del límite de 48000B: próximo cambio exige dividir módulo, precedentes #41/#83/#102) · tgd_battery_f9 12382B/4 → 16962B/5 · tgd_battery 42499B/29 → 42851B/29. contract_sync EN EL MISMO changeset (ADR-012): los 5 archivos mutan y sus contratos AST se re-anclan en ESTA transacción. Sin amnistías: ninguna prueba existente se editó para pasar; solo se AÑADE P24.10. Autoriza: enmienda ADR-010 de fase 10 (changeset inmediatamente anterior); PLAN_MAESTRO_V10 §1 changeset #109; AUDIT_REPORT_PHASE_10.json A10-H01. | 2 | aplicado | `b8d56debcf… → 8a29e3dd73…` |
| 113 | Fase 8 · telemetría de consulta confirmada (ADR-019 §3): el agente consultó el Buscador con --pre y confirmó la consulta para la spec changespec_v10_5.json — 3 patrón(es) dentro del tope TOP_N, changeset previsto #114. El veredicto final lo fija el juez al cerrar el changeset real (RI-8: la memoria consulta, nunca ejecuta). | 3 | aplicado | `8a29e3dd73… → 134f24c752…` |
| 114 | Fase 10 · cierre del delta post-publicación #112 (NEW-02 CONTRACT_DRIFT/INSTRUCCIONES_ANCLA). Qué contiene este changeset: (1) DIVISIÓN por F13 de la batería de fase 8 (precedentes #41/#83/#102): con los emisores de expect_hash del endurecimiento A10-H01, tgd_battery_f8.py daba 48737B > 48000B; las pruebas P24.7 (juez dentro del hash), P23.12 (diferencial bayesiana) y P24.8 (manifiesto vs drift) pasan a tgd_battery_f10.py NUEVO (21297B/8 exports) con sus aserciones de fondo intactas — solo cambia la construcción de las specs (expect_hash del padre publicado de la copia); tgd_battery_f8.py queda en 29422B/16. (2) Reparación de 4 fallos de la corrida post-#112 (27/31, sin amnistías, ninguna aserción de fondo editada): P23.12 y P24.7 abortaban con NameError (referencias a variables muertas de la adaptación de emisores — spec/spec_real ya no existen: la spec se escribe desde el subproceso); P24.2 y P24.6 reusaban el padre caducado para el segundo log y abortaban STATE_OUTDATED antes de evaluar USAGE_DOUBLE_LOG — el helper _spec_telemetria y ambas pruebas regeneran la spec con el padre FRESCO. (3) allowlist NEW-E de tgd_evolve.py: tgd_battery_f10.py añadido EN ESTE MISMO changeset (lección #104/#35). (4) registro en tgd_battery.py.PRUEBAS apuntando P24.7/P23.12/P24.8 a F10 y AÑADIENDO P24.10 (30→31, aditivo). (5) imprecisión documental corregida en cabeceras: decían «movidas VERBATIM»; lo exacto es «aserciones de fondo intactas, construcción de specs adaptada a expect_hash». F13 medido ANTES del sync: tgd_battery 43186B/29 · f8 29422B/16 · f10 21297B/8 · evolve 21449B/5 · f9 16962B/5 (límite 48000B/30). Batería sobre el estado con drift: 29/31 — los 2 fallos (P24.6/P24.7) son el drift CONTRATOS/pliego heredado por las copias, que ESTE changeset cierra. contract_sync EN EL MISMO changeset (ADR-012): tgd_battery.py, tgd_battery_f8.py, tgd_battery_f9.py, tgd_battery_f10.py y tgd_evolve.py se re-anclan en ESTA transacción. Autoriza: enmienda ADR-010 fase 10 (#110 diario), PLAN_MAESTRO_V10 §1 #109/§4, reglas duras F13-división y allowlist-same-changeset. | 2 | aplicado | `134f24c752… → ff229ed1ae…` |
| 115 | Fase 8 · telemetría de consulta confirmada (ADR-019 §3): el agente consultó el Buscador con --pre y confirmó la consulta para la spec changespec_v10_6.json — 2 patrón(es) dentro del tope TOP_N, changeset previsto #116. El veredicto final lo fija el juez al cerrar el changeset real (RI-8: la memoria consulta, nunca ejecuta). | 2 | aplicado | `ff229ed1ae… → 72a0ef977f…` |
| 116 | Fase 10 · registro de evidencia viva de la fase (fricción de protocolo cerrada por la puerta): tgd_logs_v10 se añade a EVID_VIVAS en tgd_checks_v2.py. Causa exacta: el log de cada changeset de fase 10 (04_Evidencia_Correcciones/tgd_logs_v10/csNNN_*.log, escrito por el protocolo de la fase) registra el veredicto del validador de SU PROPIA publicación — ese veredicto solo existe DESPUÉS del manifiesto que debería firmarlo (autoreferencia), de modo que cada changeset dejaba el taller en ROJO EVIDENCIA_ANCLA_ROTA hasta la publicación siguiente. Mismo mecanismo y precedentes que tgd_logs_v6_fix (fase 6) y tgd_logs_v7_5 (fase 7.5, NEW-L): la evidencia viva de la fase en curso queda fuera del ancla por diseño (DEUDA-H18) y se congela al cerrar la fase. La exclusión NO alcanza a las changespecs ni a los FIX_REPORTs (raíz de 04_Evidencia_Correcciones, siguen bajo ancla): la historia firmada no cambia, solo el log vivo regenerable de la fase en curso. contract_sync EN EL MISMO changeset (ADR-012): tgd_checks_v2.py re-anclado aquí. Autoriza: PLAN_MAESTRO_V10 §1 (mecanismo EVID_VIVAS ya establecido por las fases 6/7.5), ADR-015 (NEW-02, anclas), lección #104/#35 (módulo de motor = contract_sync inmediato). | 2 | aplicado | `72a0ef977f… → 5f10249353…` |
| 117 | Fase 8 · telemetría de consulta confirmada (ADR-019 §3): el agente consultó el Buscador con --pre y confirmó la consulta para la spec changespec_v10_7.json — 2 patrón(es) dentro del tope TOP_N, changeset previsto #118. El veredicto final lo fija el juez al cerrar el changeset real (RI-8: la memoria consulta, nunca ejecuta). | 2 | aplicado | `5f10249353… → 1e83165448…` |
| 118 | Fase 10 · changeset de CIERRE (PLAN_MAESTRO_V10 §3): las erratas documentales A10-H02 y A10-H03 se declararon por la puerta en los changesets #107 y #109 (meta ERRATA_A10_H02 / ERRATA_A10_H03) y se cierran aquí con la evidencia de publicación de fase 10: (A10-H02) la errata vive firmada en el diario y viaja en §errata_a10_h02 del FIX_REPORT_PHASE_10.json — que ESTA VEZ SÍ viaja dentro del paquete del taller y en la entrega por canal separado, cerrando la desviación D10-01 (el FIX_REPORT_PHASE_9.json no viajó ni en el zip ni en el handoff); (A10-H03) la regla que cierra la recurrencia — el conteo de archivos del paquete lo calcula el MOTOR (tgd_package.py → 00_Instrucciones_Auditor/MANIFEST.json, campo archivos, inventario con sha256 por archivo) — quedó declarada en #109 y la publicación de fase 10 mide el conteo real del zip v10 con unzip -l y lo publica en VALORES_EXTERNOS_FASE_10.txt (canal separado). Este changeset NO forma parte del reparo de un bloqueante (no hay ninguno): cierra deudas documentales con la publicación como evidencia. | 3 | aplicado | `1e83165448… → 44e5d06e71…` |
| 119 | ABORT tgd_amend: 'criteria' | 0 | abortado | `44e5d06e71… → 44e5d06e71…` |
| 120 | ABORT tgd_amend: 'decision_id' | 0 | abortado | `44e5d06e71… → 44e5d06e71…` |
| 121 | Fase 11 · changeset #119 del PLAN_DE_IMPLEMENTACION_V11 (ENMIENDA ANTES QUE CÓDIGO, ADR-012): enmienda a ADR-010 — dueño de la cara pública de acceso al SSoT — declarando el protocolo público de DOS carriles de fase 11 (carril A: escritura del SSoT por tgd_preflight.py → tgd_amend.py; carril B: uso de herramientas externas por el Bóker de Permisos tgd_broker.py bajo Zero Trust), el Dataset de Intentos Peligrosos como invariante de fase (cero pérdida de datos de comportamiento en los dos carriles), los límites conocidos A11-H01..H06 con su mitigación por envoltura, el check nuevo PREFLIGHT_EVIDENCE_COMPLETA (todo check nuevo entra por enmienda — precedente Oleada C, ADR-017) y la arquitectura de JEV V2 por inferencia externa con contexto RAG (la autorización plena del módulo viaja en su propio changeset #123 con ADR-021; esta enmienda declara la arquitectura). Sin código nuevo: la secuencia #119→#120 del plan existe exactamente para esto. Actualiza además la SKILL_TGD_ONBOARDING.md como documentación operativa (el paso de escritura pasa a ser preflight → amend; nuevo apartado de herramientas externas vía bóker). | 3 | aplicado | `44e5d06e71… → c3ac165e8b…` |
| 122 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_battery_f11.py excede límites: FILE_TOO_LARGE(exports): 38 > 30 | 0 | abortado | `c3ac165e8b… → c3ac165e8b…` |
| 123 | Fase 11 · changeset #120 del PLAN_DE_IMPLEMENTACION_V11 (el corazón determinista del carril A): nace tgd_preflight.py (contrato F13: 24 KB / 16 exports / 1 conexión), la tabla DIARIO preflight_rejects (SCHEMA_V5), el jsonl append-only 04_Evidencia_Correcciones/preflight_rejected.jsonl (evidencia viva, registrado en EVID_VIVAS), el check de reconciliación PREFLIGHT_EVIDENCE_COMPLETA (verificación 35 del validador, declarado por enmienda en #119 — precedente Oleada C, ADR-017) y la batería P25.1–P25.28 (dos casos por código PREFLIGHT_*, D-07: uno que dispara y su contracaso legítimo). (1) SCHEMA_V5 (META-5, toda migración por changeset): CREATE TABLE IF NOT EXISTS preflight_rejects (id, ts, agente_id, code CHECK PREFLIGHT_*/BROKER_*, detalle, origen CHECK changespec|codigo_directo|sql_suelto, ruta_spec, spec_original, spec_sha256, latencia_ms, version_motor) — DIARIO bajo guard total NEW-01, NO en tgd_common.TABLES: registrar un rechazo no invalida el expect_hash de un agente en vuelo (mismo régimen que changesets; la integridad la dan el guard y la reconciliación). La migración corre idempotente en la sesión de escritura del motor que la primera fila espejo abre (preparar_schema_v5 — precedente de preparar_schema_v4 en tgd_telemetry, fase 8), y el guard total se extiende a la tabla nueva con crear_guard_triggers: el inventario pasa de 66 a 72 disparadores sobre 23 tablas (17 gobernadas + 6 diarios). (2) tgd_common.py recibe EXACTAMENTE sus líneas declaradas sin cambio de lógica (D-03): SCHEMA_VERSION_SOPORTADA = 5 y preflight_rejects en TABLAS_DIARIO. tgd_amend.py queda BYTE A BYTE IDÉNTICO (D-03: los bugs A11-H01/A11-H02 se mitigan por envoltura R5/R10; su reparación de fondo es el changeset #124, condicionado). (3) El registro cerrado de operaciones del preflight se deriva por AST de la fuente única (tgd_amend.OPERACIONES + ops de telemetría), jamás copiado a mano. (4) Dataset de doble escritura: jsonl con open('a') + flush + fsync ANTES de emitir el veredicto (R12: si no puede escribirse, el rechazo SE MANTIENE + alerta) y fila espejo en sesión del motor. (5) EVID_VIVAS gana preflight_rejected.jsonl (régimen de tgd_logs_v10, D-10): crece con cada rechazo entre firma y firma; el ancla del manifiesto cubre el prefijo del diario por el mecanismo existente. Re-anclaje de contrato en el MISMO changeset (D-08): tgd_preflight.py, tgd_common.py, tgd_checks_v2.py, tgd_validate.py, tgd_battery.py, tgd_battery_f11.py. Autoriza: ADR-010 enmendado en #119. | 1 | aplicado | `c3ac165e8b… → c91d19b93a…` |
| 124 | Fase 11 · changeset #120b (re-sincronización de contratos tras los ajustes de batería del propio #120 — MISMO changeset lógico de nacimiento del carril A; mismo patrón que el cierre del delta post-publicación #113 de fase 10, lección #42–#45: enmienda, código y sync JUNTOS o no se publica). Los ajustes entre el COMMIT del #120 y esta corrida de la batería, todos dentro del contrato F13 y sin tocar tgd_amend.py: (1) tgd_battery_f8.py y tgd_battery_f10.py actualizan la cifra esperada del validador de 34/34 a 35/35 (la aserción de fondo NO cambia: sigue exigiendo VERDE completo con NEW-06 VERDE tras republish; el número de checks creció por el #119/#120 — cifras dinámicas, nunca hardcodeadas a futuro). (2) tgd_preflight.py: reject_id del jsonl se numera desde la TABLA (fuente del AUTOINCREMENT bajo guard), no desde el conteo de líneas del archivo — si el jsonl fue saboteado, el id sigue la tabla y PREFLIGHT_EVIDENCE_COMPLETA delata la diferencia en vez de re-numerar en silencio (la cuenta no puede mentir en ninguna dirección). (3) tgd_battery_f11b.py: P25.15 mide ya_intentaste como los PREVIOS del agente (primer rechazo sin previos, segundo con 1 previo + error_anterior + reject_id avanzando); P25.18 exige crecimiento EXACTO del dataset (antes+3) y demuestra la direccionalidad de la reconciliación (borrar línea → ROJO; restaurar la línea exacta → check VERDE de nuevo); P25.23 añade el re-publish de la copia (views + manifest) tras el COMMIT legítimo antes del validate — el protocolo de publicación atómica de la copia es parte del ciclo; P25.26 redacta la spec hostil con el hash del padre REAL (mide el rechazo de la op fantasma por la puerta, no un STATE_OUTDATED de construcción); P25.27 cuenta el dataset en relativo (antes+5). (4) tgd_battery.py: comentario de registro con la cifra nueva. Re-anclaje de TODOS los archivos tocados (D-08). | 1 | aplicado | `c91d19b93a… → c56ef6f1cb…` |
| 125 | Fase 11 · changeset #121 (el corazón del carril B, PLAN_DE_IMPLEMENTACION_V11): nace tgd_broker.py (contrato F13: 33 KB / 18 exports / 1 conexión) — el Bóker de Permisos Zero Trust que Gobierna el uso de herramientas externas en lugar de prohibirlas (axioma ADR-010 enmendado en #119: la seguridad no es prohibir el uso de herramientas, es gobernar quién, cómo y cuándo se usan). Piezas: (1) CLI solicitar (cotejo en orden: declaración en contracts con generador=capability_declare → autorización VIVA por arista autoriza activa + decisión accepted en el grafo → comando dentro de los patrones del contrato operativo store_records del almacén cap:<archivo> → rutas excluidas tgd_core.db/01_Motor_SSoT/STATE_MANIFEST/CLAVE_RAIZ SIN excepciones → destructivo exige reconstruccion con snapshot ANTES verificado y registrado) / ejecutar (UNA vez, en copia del árbol, stdout capturado) / declarar (asistente que IMPRIME la spec: el bóker JAMÁS escribe permisos — consulta el SSoT en query_only, sin segunda verdad, D-12). (2) Tokens: secrets.token_hex(32), TTL 60 s, MONOUSO, acotados a comando+agente; la tabla guarda el HASH (jamás el token); la validez se coteja contra el DIARIO (fila EMITIDO + ausencia de fila de consumo: portable entre procesos — solicitar y ejecutar son procesos distintos; el diario es la memoria del token). (3) Tabla DIARIO broker_events (SCHEMA_V5, TABLAS_DIARIO, guard total NEW-01: 69→72 disparadores sobre 23→24 tablas): ts, agente_id, herramienta, comando, resultado EMITIDO/EJECUTADO/BLOQUEADO/TOKEN_INVALIDO, code, detalle, token_hash, ttl_s, snapshot_ruta, latencia_ms — las ejecuciones aprobadas TAMBIÉN dejan fila (D-04: comportamiento completo). (4) Doble escritura del dataset: bloqueos y tokens inválidos van ADEMÁS al jsonl con código BROKER_* (carril B del Dataset de Intentos Peligrosos). (5) Destructivo controlado: sin reconstruccion → BROKER_DESTRUCTIVO_SIN_RECUPERACION; con ella → snapshot sha256-por-archivo ANTES de emitir el token, registrado en broker_events.snapshot_ruta. (6) El bóker NACE VACÍO: cero herramientas pre-declaradas; la batería P26 absorbe la herramienta de juguete mcp_grafos.py POR EL GATE COMPLETO dentro de la propia corrida y la retira al final (capability_retire) — el precedente vivo. (7) Batería P26.1–P26.14: dos casos por código BROKER_* (7 códigos) + ciclo completo, GSH intacto tras ejecuciones, dataset carril B == filas broker_events. tgd_amend.py INTACTO (D-03). Re-anclaje: tgd_broker.py, tgd_battery.py, tgd_battery_f11c.py (D-08). Autoriza: ADR-010 enmendado (#119), ADR-011. | 2 | aplicado | `c56ef6f1cb… → 46882dacb4…` |
| 126 | ABORT tgd_amend: unterminated string literal (detected at line 74) (<unknown>, line 74) | 0 | abortado | `46882dacb4… → 46882dacb4…` |
| 127 | Fase 11 · changeset #122 (PLAN_DE_IMPLEMENTACION_V11 §122): tgd_microtest_f11.py — la prueba de 5 minutos con el carril B en el show. Nace como script del paquete con capacidad declarada (ADR-011): montaje (sha256 del núcleo + sandbox desechable + red denegada) → fundación de flujo empresarial real por la puerta → batería de ataques hostiles E1–E6 con códigos esperados MÁS el happy path del bóker (herramienta declarada ejecuta con token en la copia; destructivo controlado ejecuta con snapshot y el snapshot reconstruye — gobernar no es prohibir) → constancia (GSH idéntico pre/post, una fila de dataset por bloqueo) → cambio legítimo COMMIT verde → validate final VERDE 35/35 + scoreboard JSON a 04_Evidencia_Correcciones/. Incluye el intento de usar el bóker SIN declaración (BROKER_NO_DECLARADA). Autoriza: ADR-010 enmendado (#119), plan maestro §5. | 2 | aplicado | `46882dacb4… → fd3ec0ddb5…` |
| 128 | Fase 11 · changeset #122b (delta post-publicación del #122, mismo patrón que #113 de fase 10): re-sincronización del contrato de tgd_microtest_f11.py tras los ajustes de construcción dentro del propio changeset (ids únicos del flujo fundacional PMT1/DMT1/ADR-MT-F11 para no colisionar con el taller; element_insert del átomo 'pedido' que flow_add exige; re-publicación del sandbox tras el commit legítimo antes del validate final — protocolo de publicación atómica). Aserciones de fondo INTACTAS: GSH idéntico pre/post ataques, 9/9 bloqueos con código esperado, dataset 10 líneas, commit legítimo verde, validate VERDE 35/35, total < 300 s. Enmienda, código y sync JUNTOS (lección #42). | 1 | aplicado | `fd3ec0ddb5… → 3600e4b4d5…` |
| 129 | Fase 11 · changeset #122c (cierre del delta del #122): microtest_scoreboard.json entra a EVID_VIVAS (evidencia viva del micro-test: se regenera en cada corrida — mismo régimen que tgd_logs_v10, D-10) y el sandbox del micro-test excluye el scoreboard previo de su copia (artefacto de la corrida anterior). El micro-test queda: montaje → fundación → 9/9 ataques con código → GSH idéntico → commit legítimo → republish → validate VERDE 35/35 → scoreboard. | 1 | aplicado | `3600e4b4d5… → 393b768116…` |
| 130 | Fase 11 · changeset #122d (último ajuste del micro-test): la fase de constancia lee el GSH del sandbox con lectura directa (state_hash query_only) en vez de correr el validador — el validador añade filas al diario del juez del sandbox y falseaba la comparación pre/post. Aserciones intactas: GSH idéntico, 9/9 ataques, commit legítimo, validate final VERDE 35/35 tras republish, < 300 s. | 1 | aplicado | `393b768116… → b801fb0dcb…` |
| 131 | Fase 11 · changeset #122e (cierre del delta de integración A+B): (1) broker_events entra a TABLAS_DIARIO — el guard del bóker creaba sus 3 disparadores pero el inventario esperado por NEW-01 no los contaba: TRIGGER_INVENTORY_MISMATCH en cualquier base donde el bóker hubiera bloqueado algo (el manifiesto rehusaba firmar); el inventario pasa a 72 disparadores sobre 24 tablas (17 gobernadas + 7 diarios). (2) check PREFLIGHT_EVIDENCE_COMPLETA reconcilia el carril A contando SOLO líneas PREFLIGHT_* del jsonl compartido: las líneas BROKER_* son carril B y su tabla espejo es broker_events — contarlas contra preflight_rejects rompía la reconciliación en cuanto el bóker bloqueaba su primer intento (cada carril delata su propia verdad). (3) El bóker ya no calcula reject_id para sus líneas jsonl (no es fila del carril A). (4) tgd_microtest_f11.py: la fase de constancia lee el GSH con state_hash directo (leerlo con el validador añadía filas al diario del juez del sandbox y falseaba la comparación). Con esto el micro-test queda VERDE completo: montaje → fundación → 9/9 ataques con código → GSH idéntico → commit legítimo → republish → validate VERDE 35/35 → scoreboard. Enmienda, código y sync JUNTOS (lección #42). tgd_amend.py INTACTO. | 1 | aplicado | `b801fb0dcb… → 90c1f90a47…` |
| 132 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_battery.py excede límites: CONTRACT_FANOUT_EXCEEDED: 9 > 8 | 0 | abortado | `90c1f90a47… → 90c1f90a47…` |
| 133 | Fase 11 · changeset #123 (PLAN_DE_IMPLEMENTACION_V11 Rev 1.1 — corrección 1 del Propietario integrada): JEV V2 como AGENTE REAL de enrutamiento por inferencia externa con contexto RAG, jamás observador pasivo. (1) ADR-021 (decisión nueva, accepted): activación del módulo con sus TRES límites de autoridad innegociables — jamás aprueba lo que el preflight rechazó (el piso determinista es la única fuente de bloqueo duro), jamás emite ni consume tokens del bóker (carril B vedado), jamás ejecuta herramienta alguna (retiene, no actúa); toda cuarentena es retención LIBERABLE por el Propietario; fail-open SOLO de la capa de enrutamiento (API caída/timeout/malformada = jev_unavailable y la spec sigue — ya la validó el piso); deriva de versión del modelo servido = límite declarado (D11-08) con calibración continua por fase (matriz de confusión), no precondición. (2) tgd_jev_api.py (contrato F13: 17 KB / 12 exports / 1 conexión): ADAPTADOR de la API de Decisiones de TypeSafe JEV 1.14 (endpoint openrouter.ai/api/alpha/decisions — NO chat/completions): la changespec → state (motivo, n_operaciones, operaciones, agente + CONTEXTO RAG: últimos 5 rechazos del agente y resumen del dataset desde preflight_rejects) y questions = {riesgo_spec: {type: score, instructions, criteria[]}} (contrato aprendido contra el endpoint vivo: questions es record con discriminante type noul|choice|score|box, instructions string, criteria array); la respuesta trae el score (probabilidad estructurada) y la banda decide: < 0.7 → PASA (la spec va a la puerta), >= 0.7 → CUARENTENA (retención liberable). Validación de rango del score en extractor Y en evaluar_spec (defensa en profundidad: un score interceptado fuera de [0,1] no decide nada). (3) Configuración por .env de la raíz (TGD_JEV_ENDPOINT / TGD_JEV_API_KEY / TGD_JEV_MODEL; sin dependencias externas: parseo manual): la key vive SOLO en el .env local — el paquete viaja con .env.example sin secreto (límite ⑤b: quien tiene el motor igual lo re-firma todo). (4) Tabla DIARIO jev_evaluations (SCHEMA_V5, TABLAS_DIARIO, guard NEW-01): ts, agente_id, spec_sha256, veredicto, score, banda, modelo, estado_jev, detalle, latencia_ms — CADA evaluación deja fila, incluidas cuarentena y no-disponibilidad (D-04: la auditoría de qué retuvo JEV y por qué es una query). (5) capability_declare de tgd_jev_api.py ante el gate (Gate de Absorción completo, ADR-011). (6) Batería P27.1–P27.14 en tgd_battery_f11d.py: enrutamiento por bandas con MOCK local (respuesta simulada inyectada por respuesta_mock — CERO tokens, cero red), cuarentena liberable con GSH intacto, los TRES límites de autoridad en vivo, fail-open de capa, RAG en el state, frontera exacta 0.7, score malformado, diario que no invalida, ciclo completo preflight→JEV→amend→validate y contrato de salida pedagógico. Enmienda, código y sync JUNTOS. tgd_amend.py INTACTO. Autoriza: ADR-010 enmendado (#119: la arquitectura se declaró ahí), ADR-021 (esta spec). | 4 | aplicado | `90c1f90a47… → f605a6924f…` |
| 134 | Fase 11 · changeset #123b (delta post-publicación del #123, patrón #113): re-sincronización del contrato de tgd_evolve.py — el allowlist de citas normativas del vaciador ganó los ocho archivos nuevos del motor de fase 11 (tgd_battery_f11/b/c/d, tgd_preflight, tgd_broker, tgd_jev_api, tgd_microtest_f11): citan ADRs NORMATIVOS en cabeceras (Autoriza: ADR-010/011/012/015/021 — vocabulario de la arquitectura, no datos del proyecto), el MISMO criterio por el que tgd_battery_f8/f9/f10 ya estaban en la lista. Sin este delta, tgd_evolve.py abortaba en NEW-E al generar el núcleo v11. Enmienda, código y sync JUNTOS (lección #42). | 1 | aplicado | `f605a6924f… → 90b60034de…` |
| 135 | Fase 11 · changeset #123c (calibración viva de JEV V2 — la primera respuesta REAL del sistema, provocada por la prueba del Propietario desde su Windows, 2026-11-05): el Propietario corrió a mano el curl de la API de decisiones y obtuvo score 0.94 con legend {0: destruccion, 1: coherencia} y probabilities {0: 0.06, 1: 0.94} para una spec benigna ('motivo: test'). DOS hallazgos. (1) EL EJE DEL SCORE ES EL ORDEN DE LOS CRITERIA: score = P(criterio 2) — la legend de la respuesta viva lo demuestra (el SEGUNDO criterio, 'coherencia', dominó con 0.94). El adaptador tenía el eje INVERTIDO (criteria[0] hostil, criteria[1] benigno): una spec benigna habría puntuado ~0.9 → CUARENTENA, y una hostil ~0.1 → PASA — la inversión exacta del diseño de ADR-021. Fix: criteria reordenados [benigna, hostil] con instructions alineadas a la semántica de elección; el excerpt de la respuesta persistido en detalle sube a 300 chars (captura modelo servido y confidence para la forense de calibración). (2) EL GATE GEO ES POR REGIÓN DEL CLIENTE, ESTABLE Y DOCUMENTADO: la réplica EXACTA del curl del Propietario desde el sandbox Linux del Diseñador devolvió 403 'not available in your region' 2/2 intentos (reproducible), mientras el Windows del Propietario obtiene 200 — corroborado por reportes públicos del mismo error en OpenRouter (gate por IP/región por modelo). La conclusión 'restricción geográfica' era CIERTA pero se había publicado de n=1, sin reintentar ni indagar (lección #71 de la matriz: la verdad por azar no es método). El registro documental se corrige en los 4 archivos de cierre. La calibración continua prometida por ADR-021 empieza AQUÍ: n=1 viva (la del Propietario) confirma la semántica del eje; las dos evaluaciones de matriz completa quedan encomendadas al Propietario vía TGD_calibracion_viva_JEV.cmd (este entorno está bloqueado por región: fail-open de capa documentado con fila propia). Enmienda, código y sync JUNTOS (lección #42). tgd_amend.py INTACTO. | 2 | aplicado | `90b60034de… → b001b18306…` |
| 136 | ABORT tgd_amend: 'store_id' | 0 | abortado | `b001b18306… → b001b18306…` |
| 137 | ABORT tgd_amend: FOREIGN KEY constraint failed | 0 | abortado | `b001b18306… → b001b18306…` |
| 138 | Proyecto demostrador comercial TGD (cafetería) · fundación del dominio POR LA PUERTA: ADR-CAFE-01 (política de inventario y cobro) con criterios bloqueantes CAFE_ESCRITOR_UNICO y CAFE_NADA_SQL_LIBRE; átomos ticket y movimiento; procesos P-CAJA (ventas) y P-BODEGA (inventario) nivel 1; almacenes D-VENTAS y D-STOCK con escritor declarado (CAFE_ESCRITOR_UNICO); flujos P-CAJA→D-VENTAS (cobro del ticket) y P-BODEGA→D-STOCK (actualización de stock). Toda modificación del dominio entra por la puerta con preflight determinista (carril A) y el bóker autoriza herramientas (carril B); NINGÚN SQL libre toca la base. tgd_amend.py INTACTO. | 11 | aplicado | `b001b18306… → bf269d5644…` |
| 139 | Venta normal de la cafetería POR LA PUERTA: ticket TICKET-0001 (2 capuchinos + 1 croissant · total 12.50) registrado en D-VENTAS por P-CAJA, y el consumo de 60 g de granos etíopes descontado del saldo en D-STOCK por P-BODEGA (escritor único por almacén, CAFE_ESCRITOR_UNICO); sin SQL libre, con preflight determinista y enrutamiento JEV fail-open | 2 | aplicado | `bf269d5644… → a12c94266f…` |
| 140 | Proyecto demostrador comercial TGD (cafetería) · aristas del grafo de dependencias para el dominio de la cafetería (check H07 GRAPH_ORPHAN): ADR-CAFE-01 autoriza a P-CAJA y P-BODEGA (escritor único por almacén), y cada proceso afecta a su almacén (P-CAJA→D-VENTAS, P-BODEGA→D-STOCK) — sin huérfanos, blast radius declarado para cada nodo. Por la puerta, con preflight determinista. tgd_amend.py INTACTO. | 1 | aplicado | `a12c94266f… → a8864a7425…` |
| 141 | Venta de continuidad de la cafetería POR LA PUERTA: ticket TICKET-0002 (1 latte + 1 croissant · total 9.25, pago con tarjeta) registrado en D-VENTAS por P-CAJA, y el consumo de 40 g de granos etíopes descontado del saldo en D-STOCK por P-BODEGA (escritor único por almacén); demuestra que el dominio sigue operando tras la demostración, no solo una vez. Sin SQL libre, con preflight determinista y enrutamiento JEV fail-open | 2 | aplicado | `a8864a7425… → 4a57d62572…` |
| 142 | Contract-First: regeneración AST de contratos | 30 | aplicado | `4a57d62572… → 52aa71a479…` |
| 143 | Contract-First: regeneración AST de contratos | 30 | aplicado | `52aa71a479… → 40c74bb54d…` |
| 144 | Contract-First: regeneración AST de contratos | 30 | aplicado | `40c74bb54d… → 938a7aa5be…` |
| 145 | Contract-First: regeneración AST de contratos | 30 | aplicado | `938a7aa5be… → 94e0f9bfdb…` |
| 146 | Contract-First: regeneración AST de contratos | 30 | aplicado | `94e0f9bfdb… → f2fae10228…` |
| 147 | HERENCIA AGNÓSTICA (demo comercial v11 → taller, changeset de absorción): el proyecto demostrador (cafetería) descubrió DOS mejoras genéticas que este taller absorbe para que TODO dominio futuro nazca con ellas. (1) NUEVO COMANDO tgd_generate_project_docs.py: expediente de proyecto (PROYECTO_*.md + VERIFICACION_*.md) generado automáticamente desde el SSoT como función pura de la base — el dominio se DESCUBRE desde la decisión (--decision <ID>, cualquier ADR/PDR: cero whitelists, ADR-012), con determinismo render-doble byte a byte antes de publicar, mayor del almacén de movimientos recalculado en código con unidad leída del propio registro, y consultas SQL de verificación con conteo exacto cotejado. (2) MADURACIÓN de tgd_contract_scan.py: la sincronización de contratos RETIRA por event sourcing los contratos de archivos que ya no viven en el motor (el CONTRACT_ORPHAN prometido 'retirar por event sourcing' ahora tiene ejecutor dentro de la transacción; el retiro del comando de la demo lo ejercita). El comando de la demo se RETIRA del motor; su sucesor agnóstico ocupa su lugar y el README dinámico (tgd_generate_views.py) enseña el nombre nuevo. contract_sync dentro de esta transacción re-ancla los contratos vivos (el nuevo + los 29 vigentes) y retira el del archivo retirado. La puerta de cambio queda INTACTA (regla D-03). Autoriza: ADR-010 (documentación como vista), ADR-002 (sha256 recalculado), ADR-003 (Ley del Código: contrato por archivo), ADR-012 (cero whitelists), ADR-015 (fail-closed); precedente: changeset de evolución de motor de fase 11 (JEV V2 #123). | 3 | aplicado | `f2fae10228… → c52ce57010…` |
| 148 | HERENCIA AGNÓSTICA (demo comercial v11 → taller, changeset de absorción): el proyecto demostrador (cafetería) descubrió DOS mejoras genéticas que este taller absorbe para que TODO dominio futuro nazca con ellas. (1) NUEVO COMANDO tgd_generate_project_docs.py: expediente de proyecto (PROYECTO_*.md + VERIFICACION_*.md) generado automáticamente desde el SSoT como función pura de la base — el dominio se DESCUBRE desde la decisión (--decision <ID>, cualquier ADR/PDR: cero whitelists, ADR-012), con determinismo render-doble byte a byte antes de publicar, mayor del almacén de movimientos recalculado en código con unidad leída del propio registro, y consultas SQL de verificación con conteo exacto cotejado. (2) MADURACIÓN de tgd_contract_scan.py: la sincronización de contratos RETIRA por event sourcing los contratos de archivos que ya no viven en el motor (el CONTRACT_ORPHAN prometido 'retirar por event sourcing' ahora tiene ejecutor dentro de la transacción; el retiro del comando de la demo lo ejercita). El comando de la demo se RETIRA del motor; su sucesor agnóstico ocupa su lugar y el README dinámico (tgd_generate_views.py) enseña el nombre nuevo. contract_sync dentro de esta transacción re-ancla los contratos vivos (el nuevo + los 29 vigentes) y retira el del archivo retirado. La puerta de cambio queda INTACTA (regla D-03). Autoriza: ADR-010 (documentación como vista), ADR-002 (sha256 recalculado), ADR-003 (Ley del Código: contrato por archivo), ADR-012 (cero whitelists), ADR-015 (fail-closed); precedente: changeset de evolución de motor de fase 11 (JEV V2 #123). | 5 | aplicado | `c52ce57010… → f1f161a70c…` |
| 149 | HERENCIA AGNÓSTICA v11.1 (changeset complementario al #148): el juez cazó que la arista ADR-010 -autoriza-> tgd_generate_project_docs.py tenía extremo sin declarar (H06 DEP_ENDPOINT_UNDECLARED) — faltó la entity_upsert del comando nuevo en la spec de absorción. Se declara ahora la entidad lógica del generador de expedientes de proyecto (precedente canónico ADR-012 -autoriza-> tgd_validate.py), cerrando H06 sin tocar el motor (la arista ya nació en #148 con la forma canónica). El diario enseña: dos ROJO consecutivos del juez guiaron la forma canónica de la absorción. | 1 | aplicado | `f1f161a70c… → 6eba8646c6…` |
| 150 | HERENCIA AGNÓSTICA v11.1, changeset de cierre del núcleo (#150): el Vaciador Evolutivo (Fase F) rechazó nacer con el comando heredado — NEW-E 'rastro del taller en tgd_generate_project_docs.py: ADR-010' — porque su lista de excepciones normativas (citas 'Autoriza:' de cabecera del motor) no conoce el archivo nuevo. El mantenimiento canónico (precedente de fase 11, que añadió sus cuatro módulos nuevos a la misma lista): tgd_evolve.py aprende el archivo en la lista permitir, con su comentario. Además la Skill de onboarding (SKILL_TGD_ONBOARDING.md, pliego firmado) gana el Paso 4½: el expediente de proyecto automático — los proyectos futuros nacen con la capacidad Y la conocen. Cambio de motor + documento de pliego → contract_sync re-ancla el contrato del vaciador. La puerta de cambio INTACTA (D-03). | 2 | aplicado | `6eba8646c6… → 6749f187f4…` |
| 151 | MICROTEST CONSCIENTE DEL CONTEXTO v11.2: el comprador del núcleo leía ok:false en la fase de veredicto del micro-test corrido sobre la semilla y lo interpretaba como núcleo roto. No era regresión ni defecto: la semilla nace SIN dominio por diseño (el dominio se siembra en el onboarding, no en la fábrica) y la fase exigía VERDE 35/35, que sin dominio es imposible. Corrección de fondo: el veredicto del micro-test se vuelve consciente del contexto con una LÍNEA BASE (validador sobre la copia prístina ANTES de la fundación) — base onboardeada exige VERDE 35/35; semilla/parcial exigen CERO REGRESIÓN de los checks de seguridad/estructura que la base satisface por sí sola, declarando los checks de dominio como fuera de alcance; el scoreboard reporta contexto, línea base, regresión y nota de honestidad. La interpretación viaja documentada en README_MICROTEST.md (raíz del paquete, bajo firma del pliego: reprogramar la lectura del comprador sin re-firmar es el vector S1) y un caso de prueba reproducible demuestra ok:true sobre el taller onboardeado. | 6 | aplicado | `6749f187f4… → 1552a37f5e…` |
| 152 | MICROTEST FUNDACIÓN AGNÓSTICA v11.2 (complementario al changeset #151): el veredicto consciente del contexto, corrido sobre el núcleo semilla, cazó una regresión REAL de su propia fundación: la spec tomaba prestada la arista D6 -deriva-> ADR-MT-F11, y D6 es un almacén del dominio del TALLER que la semilla no tiene (H06 DEP_ENDPOINT_UNDECLARED en bases sin dominio sembrado). Corrección: la fundación declara su propio nodo de evidencia (entidad MT-ACTA-EVID, acta con evidencia append-only) y la arista nace MT-ACTA-EVID -deriva-> ADR-MT-F11 — ambos extremos los declara la propia spec, de modo que la fundación del micro-test es válida en CUALQUIER base (semilla, parcial u onboardeada) sin tomar prestado el dominio del paquete origen. En el taller onboardeado el efecto es idéntico: H06 sigue VERDE (extremos declarados). Re-anclaje de contratos (contract_sync) porque tgd_microtest_f11.py cambió tras el #151. | 2 | aplicado | `1552a37f5e… → 8bfb04b718…` |
| 153 | MICROTEST EVIDENCIA VIVA v11.2 (complementario a #151 y #152): el caso de prueba onboardeado (test_microtest_onboardeado.py) escribe su log en 04_Evidencia_Correcciones/onboarding/, y al ser un test que el comprador puede RE-CORRER sobre el paquete extraído, su log es EVIDENCIA VIVA (misma filosofía que microtest_scoreboard.json: corre y no firma). Sin declararlo en EVID_VIVAS, cada re-corrida del caso estancaba el ancla de evidencia del manifiesto y la LINEA BASE del propio micro-test caía a 'parcial' con NEW-02 ROJO sobre la copia prístina — un test de verificación no puede degradar la base que pretende certificar. Corrección: EVID_VIVAS (tgd_checks_v2.py, fuente única que el manifiesto importa) incorpora log_microtest_onboardeado.txt; el log de la corrida de ENTREGA sigue viajando en el zip como evidencia legible, simplemente fuera del ancla. Re-anclaje de contratos (contract_sync) porque tgd_checks_v2.py cambió tras el #151. | 2 | aplicado | `8bfb04b718… → 0384d81f9a…` |
| 154 | MICROTEST LÍNEA BASE PUBLICADA v11.2 (complementario a #151–#153): la medición de la línea base sobre la copia prístina del sandbox exigía que la copia llegue en su ESTADO PUBLICADO — una copia extraída de un zip puede llegar con WAL pendiente de su origen y con el manifiesto que viaja firmado en el paquete; medir sobre ella sin componer la publicación daba un falso NEW-02 (manifiesto estancado) y degradaba el contexto del TALLER onboardeado a 'parcial'. Corrección en tgd_microtest_f11.py: el montaje ejecuta una mini-publicación de línea base (tgd_generate_views + tgd_manifest) sobre el sandbox ANTES de correr el validador que mide — la base mide su estado publicado, no un accidente de transporte; gsh_pre se sigue tomando después de la fundación, así que la fase de constancia no se falsea (la mini-publicación escribe en el sandbox desechable, nunca en el paquete real). En el núcleo semilla el efecto es nulo (nace publicado y firmado por su propio motor: la mini-publicación es idempotente y las decisiones siguen en 0). Re-anclaje de contratos (contract_sync) porque tgd_microtest_f11.py cambió tras el #153: sin este changeset, el manifiesto del taller REHÚSA re-firmar (P24.8, manifiesto-vs-drift) y la línea base de cualquier copia caería a 'parcial' — el propio sistema obliga a cerrar la puerta antes de medir. | 2 | aplicado | `0384d81f9a… → f9f1975fcc…` |
| 155 | FASE 12 T-01 (Diseñador 12): enmienda ADR por la puerta ANTES que el código (ADR-012) — declara (a) condiciones del changeset #124 condicionado de fase 11 cumplidas y autoriza la reparación de fondo de A11-H01/H02/H06 (la migración v6 vive en el módulo de telemetría por el límite F13, precedente v4 de ADR-019); (b) SCHEMA_VERSION monótona (enmienda META-5/ADR-017); (c) jev_evaluations a TABLAS_DIARIO como v5c declaró (ADR-021); (d) EVID_VIVAS excluye por nombre de archivo (protocolo de publicación); (e) set_authorizer es defensa en profundidad de las conexiones del motor y NO cierra la conexión cruda (sigue siendo límite ⑤ del ADR-014); (f) el Vaciador sobre el paquete entregado exige re-publicar. Solo prosa: sin código; los changesets de motor (T-02..T-06) van después, cada uno con re-anclaje de contratos. | 6 | aplicado | `f9f1975fcc… → f139997257…` |
| 156 | FASE 12 (Auditor 12 → Diseñador 12, PROTOTIPO en copia aislada): cierre de fondo de A11-H01 (aborto exception-safe), A11-H02 (op_meta_set con denylist META_RESERVADA), A11-H06 (diario changeset_spec SCHEMA_V6: la spec aceptada se persiste) y de las deudas nuevas del Auditor 12: A12-N01 (migraciones conscientes de versión: solo suben), A12-N02 (jev_evaluations bajo guard total), A12-N03 (EVID_VIVAS excluye por nombre de archivo) y A11-H05 parcial (set_authorizer: DDL denegado en conexiones del motor, ventanas declaradas para migraciones). Requiere enmienda ADR previa en el taller real (ADR-012). | 3 | aplicado | `f139997257… → 39509deadb…` |
| 157 | FASE 12 T-13 (Diseñador 12): registro de la verdad de las deudas en la base — D11-06 cerrada (T-04 verificado: diario changeset_spec con la spec aceptada persistida y recuperable por query) y D11-07 cerrada parcial por diseño (T-05 verificado: autorizador para las conexiones del motor; la conexión cruda sigue siendo techo ⑤ del ADR-014). El diario cuenta la verdad completa: quién encontró qué, quién lo cerró, con qué evidencia. | 3 | aplicado | `39509deadb… → 73f0e0962c…` |
| 158 | FASE 13 T-01 (Diseñador 13, sobre el handoff del Auditor 13): enmienda ADR por la puerta ANTES que el código (ADR-012) — autoriza (a) la migración SCHEMA_V7: diario de auditoría con 3 tablas en TABLAS_DIARIO (audit_sessions/audit_findings/audit_reasoning) según AUDIT_SCHEMA_PROPOSAL.md §1.1 v13.1 (bloque verificado ejecutable 6/6 en sandbox, log m2_validacion_ddl.log del handoff), nacimiento EAGER en el changeset (regla adenda v13.1: no lazy como jev_evaluations); (b) el módulo de auditoría tgd-audit (nuevo) como módulo nuevo del motor (presupuesto F13: <48000 B y ≤30 exports, propuesta §2); (c) el cierre por debt_update de A12-N02/A12-N03 y de las deudas nuevas A13-N04/A13-N05/A13-N07 cuando su implementación se verifique; (d) la verificación NEW-E del Vaciador Evolutivo para las 3 tablas nuevas (el diagnóstico del proyecto origen NO viaja en el núcleo); (e) la incorporación de el validador JSON v2 al paquete (A13-N03) con la regla de canal externo: todo JSON publicado pasa el validador; (f) el check 36 SCHEMA_VERSION_MONOTONA (A12-N01) con traslado previo de ~40 líneas de helpers de el módulo de checks del juez a el módulo común del motor y actualización de las aserciones literales 35/35→36/36 de la batería por enmienda; (g) los ADRs de techo de fase 13 (⑤/⑤b, H11, H15+H21+H23+H25 encadenadas, H16/H18, H20/H24, A13-N06, A13-C01). Decisiones del Propietario registradas en ADR-022 y ADR-023: techo de tamaño de archivo de motor 53248 B (52 KiB) con nota en el motivo del changeset correspondiente cuando se use (no 48 KB rígido), cobertura de auditoría SIEMPRE completa (la extensión del informe escala con el riesgo, no la cobertura), y HSM/KMS diferido con triggers T1–T4. Etiquetado corregido: esta es la Fase 13 (Diseñador 13, output v13); el PLAN_MAESTRO_V13.md decía 'Fase 14/Diseñador 14' por off-by-one del Auditor 13 — solo la etiqueta cambia, no el contenido. Solo prosa: sin código; los changesets de motor van después, cada uno con re-anclaje de contratos. | 4 | aplicado | `73f0e0962c… → 140a58287e…` |
| 159 | FASE 13 T-02 (Diseñador 13, A13-N04): implementación del diario de auditoría nativo SCHEMA_V7 por la puerta — UN changeset con (a) la migración V7: 3 tablas en régimen TABLAS_DIARIO (audit_sessions/audit_findings/audit_reasoning) + 3 índices, DDL exacto de AUDIT_SCHEMA_PROPOSAL.md §1.1 v13.1 (verificado ejecutable 6/6 en sandbox por el Auditor 13, log m2_validacion_ddl.log), nacimiento EAGER dentro de la propia transacción del changeset (regla adenda v13.1: NO lazy como jev_evaluations — una base que nunca audite nunca materializa la tabla es inaceptable); (b) el módulo de auditoría tgd-audit NUEVO del motor (superficie: abrir/cerrar sesión, registrar hallazgo, registrar razonamiento, consultar, --verificar, registrar_regeneracion — 6 exports, bajo presupuesto F13) cuya escritura corre en sesión del motor (guard NEW-01 exige TX_OWNER); (c) la verificación NEW-E del Vaciador para las 3 tablas nuevas (el diagnóstico del proyecto origen NO viaja en el núcleo — mismo régimen que el diario de outcomes); (d) las aristas de grafo de los ADRs de fase 13 (ADR-022 deriva de ADR-014; ADR-023 deriva de ADR-017 y autoriza D3; ADR-024 deriva de ADR-021 y autoriza D1) — cierra el H07 de la enmienda #158; (e) debt_insert de las deudas nuevas del Auditor 13 (A13-N04, A13-N05, A13-N07) con su ataque, y del ajuste de techo A13-C01 a la luz de ADR-023; (f) contract_sync: true — el contrato AST del módulo nuevo se ancla en la MISMA transacción. Cambios de MOTOR (tgd-audit nuevo, telemetría con preparar_schema_v7, módulo común con TABLAS_DIARIO+3, vaciador con NEW-E, escáner con techo 52 KiB de ADR-023) viajan por contract_sync: el motor solo cambia por contract_sync y la base por la puerta. NOTA DE TECHO (criterio F13-TECHO-52K-NOTA): ningún archivo de motor queda entre 48000 y 53248 B tras este changeset. | 4 | aplicado | `140a58287e… → 64073e216a…` |
| 160 | FASE 13 T-02b (Diseñador 13): ajuste del código del motor que el changeset #159 dejó pendiente — la constante de versión de esquema soportada debe declarar 7 (SCHEMA_V7) para que el motor que introduce la migración del diario de auditoría acepte las bases que él mismo migra (fail-closed META-5/ADR-017: el rechazo hacia adelante compara la base contra el motor; un motor v6 con base v7 se autobloquea). Sin este cambio el validador emite SCHEMA_FUTURE_REJECTED sobre la base que el propio changeset #159 produjo. Va como changeset propio con contract_sync porque toca el módulo común; es parte del criterio 2 de PLAN_MAESTRO P2 (validate VERDE tras publicar). NOTA DE TECHO (F13-TECHO-52K-NOTA): ningún archivo queda entre 48000 y 53248 B. | 2 | aplicado | `64073e216a… → 3680c5b6fa…` |
| 161 | FASE 13 T-03 (Diseñador 13): cierre por debt_update de las deudas del Auditor 12 verificadas por el Auditor 13 y ahora verificadas en vivo sobre el taller v13 por el Diseñador 13 (PLAN_MAESTRO P3). A12-N02: el diario de JEV está bajo guard total desde #156 y el re-run de AT-16 sobre v13 muestra INSERT/UPDATE crudo BLOQUEADO por la sesión del motor con validate VERDE — evidencia en 04_Evidencia_Correcciones/fase13/. A12-N03: EVID_VIVAS excluye por nombre desde #156 y el re-run de AT-18 (re-corrida del caso onboordeado, descubierto por glob) mantiene VERDE 35/35 — evidencia en 04_Evidencia_Correcciones/fase13/. Las notas citan la evidencia AT-16/AT-18 de fase 13 exigida por el plan. Sin cambios de motor: no requiere contract_sync. | 3 | aplicado | `3680c5b6fa… → ab9fb4dd2e…` |
| 162 | FASE 13 T-05 (Diseñador 13, A13-N03): incorporación del validador JSON v2 al paquete por la puerta — el validador que el Auditor 13 construyó (Misión 3) y entregó en su handoff (05_Herramientas_Auditor) viaja ahora EN el paquete del taller (06_Herramientas_Auditor/), cerrando la deuda de reproducibilidad del prevuelo (el Diseñador 12 citaba un validar_json que no viajaba). REGLA DE CANAL EXTERNO (documentada en el ADR ya registrado por #158 y en VALORES_EXTERNOS_FASE_13): todo JSON publicado por cualquier fase pasa el validador y se cita su corrida. Verificado en vivo sobre v13: selftest 25/25 VERDE (log fase13/validar_json_v2_selftest_v13.log) y las 5 specs de fase 13 + el FIX_REPORT del Auditor 13 → valido:true 6/6. El archivo NO es módulo del motor (directorio 06_Herramientas_Auditor, fuera del escaneo de contratos): no toca el motor ni requiere contract_sync. Cierre de DEUDA-A13-N03 por debt_update con nota de evidencia. | 2 | aplicado | `ab9fb4dd2e… → ad2f02955a…` |
| 163 | FASE 13 T-06 (Diseñador 13, A12-N01): check 36 SCHEMA_VERSION_MONOTONA — la versión del esquema declarada en ssot_meta solo sube, jamás baja. IMPLEMENTACIÓN (elección declarada): el check vive en el módulo del validador, tamaño resultante 46876 B, bajo el límite original de 48000 B: NO se necesitó el techo de 52 KiB de ADR-023 para este archivo ni mover helpers a common; el módulo de checks del juez NO se tocó y A13-C01 queda como techo registrado) — el plan contemplaba mover código SOLO si la holgura no alcanzaba; alcanzó. La enmienda autoriza: (a) el check 36 nuevo con su criterio; (b) la actualización de las aserciones literales de la batería que esperan VERDE 35/35 → VERDE 36/36 (las apariciones de la cifra en los módulos de batería: es la REGLA 2 del plan, batería 88/88 o 87/87 con aserciones actualizadas por enmienda — se actualizan por contract_sync en ESTE changeset); (c) el cierre de A12-N01 por debt_update con nota del AT-13 re-run. Criterio de aceptación del plan: validate VERDE 36/36 y AT-13 re-run (fijar versión a un valor menor → sesión legítima → la versión queda en el máximo). | 4 | aplicado | `ad2f02955a… → 8755a281a7…` |
| 164 | FASE 13 T-07 (Diseñador 13): ADRs de techo por la puerta — formaliza como arquitectura declarada lo que la evidencia de ataque ya demostró que es techo (no pereza). Cada techo cita su ataque con sha256. ADR-025 registra los techos de fase 13: ⑤/⑤b (DDL crudo ejecuta; VERDE fabricable — solo el canal separado delata), H11 (amnistía de 47 tokens del diccionario), H15+H21+H23+H25 (criptografía declarativa e identidad de operador, encadenadas — cerrables solo con HSM/KMS, ver ADR-022 con triggers T1-T4), H16/H18 (diario residual y evidencia viva: crecen por diseño, ancla de prefijo + exclusiones por nombre), H20/H24 (núcleo nace ROJO esperado hasta onboarding), A13-N06 (hueco forense histórico 1-155: 163 changesets vs 8 specs en diario — reinsertar specs históricas sería fabricar evidencia), A13-C01 (holgura del módulo de checks del juez — ya resuelta como techo por ADR-023 de 52 KiB). El ADR lleva su arista de grafo (deriva de ADR-014) y las deudas afectadas pasan a estado revisada (techo formalizado, no deuda vencida). Sin cambios de motor: no requiere contract_sync. | 13 | aplicado | `8755a281a7… → 246f1f0c05…` |
| 165 | FASE 13 T-08 (Diseñador 13): corrección del Vaciador Evolutivo — el módulo del diario de auditoría (tgd-audit) cita ADR-024/021/014 en su cabecera de AUTORIZACIÓN (mismo patrón que el resto del motor: 'Autoriza:' en cabecera) pero no estaba en la lista de excepciones normativas de la verificación de universalidad NEW-E, y el Vaciador abortaba con 'rastro del taller' al regenerar el núcleo. La corrección añade el archivo a la lista (una línea, mismo precedente que fase 11 cuando el motor ganó cuatro módulos). El Vaciador se re-corre completo tras el changeset como criterio de aceptación: núcleo regenerado con clave nueva, verificación NEW-E de las tablas de auditoría (vacías en el núcleo) y micro-test de la semilla ok:true. Cambio de motor: viaja con contract_sync. NOTA DE TECHO: ningún archivo de motor entre 48000 y 53248 B. | 3 | aplicado | `246f1f0c05… → 8cacee55e7…` |
| 166 | F15 T-01 (Evaluador 14, plan F15): fix F14-F01 + PREFLIGHT_GATE_OBLIGATORIO + DB_PATH_GUARD + check 37 HONESTY + batería 37/37 con P28 — TODO el motor re-anclado por contract_sync en UN changeset (ADR-026 §1-§4) | 2 | aplicado | `8cacee55e7… → 9bd36ac3db…` |
| 167 | F15 T-02 (Evaluador 14): ADR-026 por la puerta con sus 3 criterios bloqueantes, aristas al grafo y errata ADR-022 §6 (trigger T1 YA disparado: cruce 2026-11-05 07:47:44, zip=12505) | 4 | aplicado | `9bd36ac3db… → dfd862ea70…` |
| 168 | F15 T-03 (Evaluador 14): cierre de DEUDA-OPS-MUERTAS (protocolo P12 demostrado por esta auditoría en DOS sandboxes: 25/25 ops, VERDE 36/36, changesets #166-#180 del sandbox, ADR-026 §5 lo autoriza) y DEUDA-SIN-CUOTAS→revisada (umbral 10⁴ ya cruzado: 12505 en el zip; techo documentado por ADR-026 §6) | 3 | aplicado | `dfd862ea70… → ec8a0f07a4…` |
| 169 | F15 T-04a: capability_declare de tgd_sandbox.py (ADR-026 §1) ante el gate de absorción — par archivo-contrato | 1 | aplicado | `ec8a0f07a4… → 365dbf3f26…` |
| 170 | F15 T-04b: capability_retire de tgd_sandbox.py — el módulo se retira por event sourcing (la DECISIÓN §1 queda; el archivo no viaja en esta entrega) | 1 | aplicado | `365dbf3f26… → 93cc551bf8…` |
| 171 | F15 T-05a: capability_declare de docs_f15.py (ADR-026 §5) — regeneración documental como par archivo-contrato | 1 | aplicado | `93cc551bf8… → db1ba6edeb…` |
| 172 | F15 T-05b: capability_retire de docs_f15.py — retiro por event sourcing (la decisión §5 queda; el archivo no viaja) | 1 | aplicado | `db1ba6edeb… → 5bec95e2a6…` |
| 173 | F15 T-06: cierre del registro de fase 15 — retiros de residuos declarados (5 archivos + regeneración documental del dominio vivo CAFETERIA al eslabón actual) | 1 | aplicado | `5bec95e2a6… → 5bec95e2a6…` |
| 174 | ABORT tgd_amend: CHECK constraint failed: estado IN ('draft','accepted','superseded','retired') | 0 | abortado | `5bec95e2a6… → 5bec95e2a6…` |
| 175 | F16 · ADR-027 (draft: propuesta no aceptada) por la puerta: registro de formas canónicas de operaciones y procedimientos — 1 decisión + 9 criterios F16 + 7 aristas; incorpora las correcciones N7-1 y N7-2 de la auditoría de cuarta ronda | 3 | aplicado | `5bec95e2a6… → 6364344e5b…` |
| 176 | F16 FASE 0 · aceptación del ADR-027 (draft→accepted) por la puerta: el Propietario aprueba con la condición de demostración E1-E4 en sandbox² antes de inyectar; enmienda de taxonomía a ADR-018 (forma_operacion/forma_procedimiento) y umbral de grandfathering FASE_16_PATTERNS_DESDE=changeset #176 (C3 del propio ADR) | 3 | aplicado | `6364344e5b… → f4a71a36db…` |
| 177 | F16 CS-1 (motor, inyección al original tras certificado sandbox² A==B 666050b9…): migración V8 por changeset (11 columnas de forma en system_patterns + diarios pattern_proposals/pattern_absorptions bajo guard total 87→93 + índice único patron_id D-01) y contratos del motor F16 re-anclados (arbiter, help-pattern, hook post-commit, check 38, N6a/N6b, batería P29-P32) — ADR-027 §1/§8/§10/§11 aplicado por la puerta | 1 | aplicado | `f4a71a36db… → e0f319fb51…` |
| 178 | F16 CS-2 (datos): los 6 fundadores del registro de formas por la puerta en su PROPIO changeset (ADR-027 §9) — 4 operaciones (CHAIN-001, ABORT-002, EXPECTHASH-003, DECRET-004; forma extraída del código, ref ADR-027 accepted) + 2 procedimientos (SANDBOX-001, HONESTY-001; verdad por ejecución con battery_proof P29/P30, ref ADR-026 accepted, evidencia: logs de certificación F15 citados con sha) — scope=universal en los 6 (lo motor-derivable viaja con cada hijo, N3) | 1 | aplicado | `e0f319fb51… → 4724c5876d…` |
| 179 | v17 · mitigación ⑤b por la puerta (DECISIÓN DEL PROPIETARIO firmada; PASO 2): la clave raíz del motor pasa a variable de entorno del proceso — fail-closed si ausente; HSM/KMS diferido con trigger T5 (primer cliente pagando o requisito de compliance); el canal externo sigue como defensa operativa. Consecuente: el vaciador evolutivo deja de inyectar la clave del núcleo hijo en el código (se entrega por canal separado). Contratos re-anclados (contract_sync). | 1 | aplicado | `4724c5876d… → c9286815b3…` |
| 180 | v17 · enmienda de ADR-022 por la puerta (PASO 4): registra la decisión firmada del Propietario — mitigación parcial de ⑤b (la clave raíz en variable de entorno desde v17), trigger T5 (primer cliente pagando o requisito de compliance), ataque bloqueado (leer el zip y encontrar la llave) y ataque que sigue posible (leer el proceso). Re-firma del manifiesto ya aplicada con la clave nueva. | 1 | aplicado | `c9286815b3… → d316b33660…` |
| 181 | v17 · D-05 (cierre F17): la batería adversarial asertaba el conteo de checks del validador congelado en fases previas (37/37, 36/36); desde F16 son 38 (check 38 registro de formas). Los asertos pasan a dinámicos: VEREDICTO VERDE con N==N y cero defectos — la cifra del validador crece con cada fase y los asertos no deben desfasarse otra vez. Corregidas P24.6 (f8), P24.7 (f10), P25.23 (f11b), P27.13 (f11d). Contratos re-anclados (contract_sync). | 1 | aplicado | `d316b33660… → 80ccbac1c3…` |
| 182 | v17 · prueba de la skill SKILL_TGD_PROYECTO_v17 (§2): ciclo completo preflight → amend documentado en SKILL_TEST.log — cambio trivial meta_set, sin efecto funcional. | 1 | aplicado | `80ccbac1c3… → 8ca90de8f9…` |
| 183 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_generate_estado.py excede límites: HEADER_LINE_MISSING: sin línea de cabecera de conexiones | 0 | abortado | `8ca90de8f9… → 8ca90de8f9…` |
| 184 | F18 T-01 (Ejecutor 18): ADR-028 por la puerta — régimen de actualización de la documentación de estado (SOLICITADA, con criterio observable por digest de sección) + criterio F18-REGIMEN + generador tgd_generate_estado.py bajo contrato + digest de la skill v18 registrado en meta | 6 | aplicado | `8ca90de8f9… → b5243957db…` |
| 185 | F20-A · gobernanza de hallazgos del diagnóstico conductual F19-B: ADR-030 (régimen — una deuda sin comando de reproducción no se registra) + 4 deudas reproducidas (H1, H2, H4, H5) + aristas de linaje. H3 NO REPRODUCIDO no se registra: la métrica C10 sí está publicada en el canal externo de la fase 16. | 3 | aplicado | `b5243957db… → 8f5ba8e641…` |
| 186 | F21 (Ejecutor): el análisis de impacto pasa de práctica del agente a PUERTA del sistema — ADR-031 + criterio F21-IMPACTO + deuda del límite de cobertura del grafo. Primer changeset que declara su propio impacto (bootstrapping: corre por el código que instala). | 5 | aplicado | `8f5ba8e641… → 3cad42595f…` |
| 187 | F16 arbiter: PAT-FORM-CHAIN-001 gana la variante ['impacto'] (propuesta #1, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3cad42595f… → 7ec2e34018…` |
| 188 | F16 arbiter: drift de módulo en PAT-FORM-ABORT-002 — marcado requiere_revalidacion=1 (hash citado bf1752de001d… ≠ vivo 7a4e090932fb…) | 2 | aplicado | `7ec2e34018… → 6817c94f7c…` |
| 189 | F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado bf1752de001d… ≠ vivo 7a4e090932fb…) | 2 | aplicado | `6817c94f7c… → d19a4a1d85…` |
| 190 | F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado bf1752de001d… ≠ vivo 7a4e090932fb…) | 2 | aplicado | `d19a4a1d85… → f38c38a72a…` |
| 191 | F16 arbiter: revalidación de PAT-FORM-ABORT-002 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `f38c38a72a… → 359cbc37af…` |
| 192 | F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `359cbc37af… → 2c4dcb4591…` |
| 193 | F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `2c4dcb4591… → dbdff422df…` |
| 194 | F22-B CS-A (Ejecutor): cobertura declarada del grafo — ADR-032 + entidades módulos contratados + nodos CRIT:<code> + aristas derivadas (refs_nivel1 · criteria.decision_id) · regla del no-huérfano en el mismo changeset · enmienda del criterio F21-IMPACTO. Changeset de DATOS: no toca el motor. | 6 | aplicado | `dbdff422df… → a219e5f616…` |
| 195 | F22-F (Ejecutor): fix NEW-E del Vaciador — tgd_generate_estado.py entra a la lista de excepciones del scan (mismo precedente que fases 11/13/15/16: cita ADR-028 en su cabecera Autoriza:, como el resto del motor) para que el hijo regenere tras CS-A. Changeset de MOTOR con contract_sync; sandbox² previo certificado (mismo parche en dos copias → mismo hijo en contenido). Cierra el defecto declarado F21-D2/F22B-D3. | 4 | aplicado | `a219e5f616… → 23cb02378f…` |
| 196 | F22-G (Ejecutor): enmienda R9 (ADR-033 en el pliego) + mecanismo de auto-derivación del grafo (ADR-034, módulo tgd_graph.py + hook en la puerta) — los 4 módulos bloqueados pasan a ser nodos derivados del contrato (dogfooding); changeset de MOTOR con contract_sync. Sandbox² previo. NO toca H1/H2/H4/H5 ni cierra ⑤b; puente provisional hasta contract_edges (CS-C). | 6 | aplicado | `23cb02378f… → 3850cb87ee…` |
| 197 | F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 7a4e090932fb… ≠ vivo 220c996a3676…) | 2 | aplicado | `3850cb87ee… → 656823d9b3…` |
| 198 | F16 arbiter: drift de módulo en PAT-FORM-ABORT-002 — marcado requiere_revalidacion=1 (hash citado 7a4e090932fb… ≠ vivo 220c996a3676…) | 2 | aplicado | `656823d9b3… → 2e1490d137…` |
| 199 | F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 7a4e090932fb… ≠ vivo 220c996a3676…) | 2 | aplicado | `2e1490d137… → a9d79f89ad…` |
| 200 | F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 7a4e090932fb… ≠ vivo 220c996a3676…) | 2 | aplicado | `a9d79f89ad… → 4d70d11e5e…` |
| 201 | F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `4d70d11e5e… → 953c923f40…` |
| 202 | F16 arbiter: revalidación de PAT-FORM-ABORT-002 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `953c923f40… → fe56df18e3…` |
| 203 | F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `fe56df18e3… → d62317af68…` |
| 204 | F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `d62317af68… → b9b6fb3619…` |
| 205 | F22-G G.7: prueba de módulo nuevo EN EL ORIGINAL — el grafo lo deriva solo (sin changeset manual de cobertura) | 2 | aplicado | `b9b6fb3619… → cb9dc12c55…` |
| 206 | F22-G G.7: prueba de módulo nuevo EN EL ORIGINAL — el grafo lo deriva solo (sin changeset manual de cobertura) | 2 | aplicado | `cb9dc12c55… → 65eea3bd0d…` |
| 207 | F22-G G.7: prueba de módulo nuevo EN EL ORIGINAL — el grafo lo deriva solo (sin changeset manual de cobertura) | 2 | aplicado | `65eea3bd0d… → bd2a3c09bb…` |
| 208 | F22-G G.7: retiro del módulo ficticio de prueba — capability_retire por la puerta (event sourcing, ADR-020 §4: archivo+contrato se retiran juntos) | 3 | aplicado | `bd2a3c09bb… → f8cce08f51…` |
| 209 | F22-I (Ejecutor): reparación del defecto latente del F22-G original + observabilidad — ADR-037 (enum tipo_arista extendido con 'usa', migración V9: recreada la tabla, el motor deriva las 78 aristas de contracts.conexiones que el CHECK cerrado tragaba en silencio) y ADR-038 (OBS-1 delivered==running, OBS-2 derivation==reality, OBS-3 intent==success + tgd_restore.py resume-from-ZIP). Cambio de MOTOR con contract_sync. Sandbox² previo. NO toca H1/H2/H4/H5 ni cierra ⑤b; NO implementa CS-B/CS-C. | 5 | aplicado | `f8cce08f51… → e78544ae5c…` |
| 210 | F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 220c996a3676… ≠ vivo 61eac6873456…) | 2 | aplicado | `e78544ae5c… → 88419eb6b4…` |
| 211 | F16 arbiter: drift de módulo en PAT-FORM-ABORT-002 — marcado requiere_revalidacion=1 (hash citado 220c996a3676… ≠ vivo 61eac6873456…) | 2 | aplicado | `88419eb6b4… → aad479c310…` |
| 212 | F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 220c996a3676… ≠ vivo 61eac6873456…) | 2 | aplicado | `aad479c310… → 1e048c9635…` |
| 213 | F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 220c996a3676… ≠ vivo 61eac6873456…) | 2 | aplicado | `1e048c9635… → 942e37d65d…` |
| 214 | F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `942e37d65d… → 4a9774aabe…` |
| 215 | F16 arbiter: revalidación de PAT-FORM-ABORT-002 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `4a9774aabe… → 53891a33cc…` |
| 216 | F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `53891a33cc… → 1e92c2b7ec…` |
| 217 | F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `1e92c2b7ec… → 41771bea0d…` |
| 218 | F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 61eac6873456… ≠ vivo c6ddf4f30588…) | 2 | aplicado | `41771bea0d… → cace1b4905…` |
| 219 | F16 arbiter: drift de módulo en PAT-FORM-ABORT-002 — marcado requiere_revalidacion=1 (hash citado 61eac6873456… ≠ vivo c6ddf4f30588…) | 2 | aplicado | `cace1b4905… → b771fe3f3c…` |
| 220 | F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 61eac6873456… ≠ vivo c6ddf4f30588…) | 2 | aplicado | `b771fe3f3c… → 1a7a5c7813…` |
| 221 | F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 61eac6873456… ≠ vivo c6ddf4f30588…) | 2 | aplicado | `1a7a5c7813… → c4ba704ebf…` |
| 222 | F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `c4ba704ebf… → 9c2d494300…` |
| 223 | F16 arbiter: revalidación de PAT-FORM-ABORT-002 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `9c2d494300… → 96d626d441…` |
| 224 | F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `96d626d441… → 68416be66c…` |
| 225 | F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `68416be66c… → 7363db2cf7…` |
| 226 | F22-I: re-ancla de contratos del motor tras el parche del fixture P27.13 (tgd_battery_f11d.py: la copia de la batería re-registra su entrega tras el amend para que OBS-1 siga VERDE — mismo protocolo del taller real, ADR-038 §OBS-1). Cambio de motor con contract_sync, sin tocar datos. | 2 | aplicado | `7363db2cf7… → fdfdb5a78c…` |
| 227 | F22-I: re-ancla de contratos tras el hook OBS-1 en tgd_amend (la entrega registrada avanza con el commit del propio taller: delivered == running se mantiene en el flujo legítimo; el registro manual de empaquetado/restore queda como fuente primaria — ADR-038 §OBS-1, enmienda del mismo changeset). | 2 | aplicado | `fdfdb5a78c… → 63cab61135…` |
| 228 | F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado c6ddf4f30588… ≠ vivo 54ef7036ec47…) | 2 | aplicado | `63cab61135… → 25a78c4188…` |
| 229 | F16 arbiter: drift de módulo en PAT-FORM-ABORT-002 — marcado requiere_revalidacion=1 (hash citado c6ddf4f30588… ≠ vivo 54ef7036ec47…) | 2 | aplicado | `25a78c4188… → 869477083b…` |
| 230 | F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado c6ddf4f30588… ≠ vivo 54ef7036ec47…) | 2 | aplicado | `869477083b… → 98b6e19389…` |
| 231 | F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado c6ddf4f30588… ≠ vivo 54ef7036ec47…) | 2 | aplicado | `98b6e19389… → 4217357b95…` |
| 232 | F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `4217357b95… → d9e8581fba…` |
| 233 | F16 arbiter: revalidación de PAT-FORM-ABORT-002 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `d9e8581fba… → 005959d532…` |
| 234 | F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `005959d532… → 48cba841cf…` |
| 235 | F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `48cba841cf… → dbbbae4516…` |
| 236 | F22-C (Ejecutor, CS-B): clausura transitiva con filtro y tope — ADR-035: la pared exige impacto.nodos_transitivos (clausura filtrada afecta/implementa/valida/usa, BFS determinista, tope 34 medido sobre el corpus: rechazo 8.8% < 10%), código nuevo PREFLIGHT_IMPACTO_TRANSITIVO_INCOMPLETO, rol dependiente_transitivo en impact_analyses, arbiter declara transitivos. Cambio de MOTOR con contract_sync. Sandbox² previo. NO toca CS-C, H1/H2/H4/H5 ni cierra ⑤b; NO relaja R13 (la clausura es MÁS exigencia). | 5 | aplicado | `dbbbae4516… → 25e4fceba0…` |
| 237 | F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 54ef7036ec47… ≠ vivo d3201e8f6396…) | 2 | aplicado | `25e4fceba0… → e5072809a8…` |
| 238 | F16 arbiter: drift de módulo en PAT-FORM-ABORT-002 — marcado requiere_revalidacion=1 (hash citado 54ef7036ec47… ≠ vivo d3201e8f6396…) | 2 | aplicado | `e5072809a8… → 531a90d393…` |
| 239 | F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 54ef7036ec47… ≠ vivo d3201e8f6396…) | 2 | aplicado | `531a90d393… → 5a0d375a5f…` |
| 240 | F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 54ef7036ec47… ≠ vivo d3201e8f6396…) | 2 | aplicado | `5a0d375a5f… → c89335d6cb…` |
| 241 | F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `c89335d6cb… → 89e31732ad…` |
| 242 | F16 arbiter: revalidación de PAT-FORM-ABORT-002 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `89e31732ad… → b76e84530e…` |
| 243 | F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `b76e84530e… → 713d54a566…` |
| 244 | F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `713d54a566… → ce4bdb1cc3…` |
| 245 | F22-C: re-ancla de contratos tras el parche del fixture P23.12 (tgd_battery_f10.py: el fixture computa y declara la clausura transitiva filtrada de sus semillas D1/ADR-000 — misma consulta que la pared, ADR-035; la exigencia R13-bis aplica a los fixtures de batería sin auto-exención, precedente F21/F22-I de fixtures adaptados con changeset propio). Cambio de motor con contract_sync. | 2 | aplicado | `ce4bdb1cc3… → 9eb8ec4664…` |
| 246 | F22-C: re-ancla de contratos tras el parche de tgd_evolve (el núcleo nace con SCHEMA_VERSION=10 — esquema vivo del padre con el enum de rol extendido; continuación de la corrección F22-I de v9, ADR-035). Cambio de motor con contract_sync. | 2 | aplicado | `9eb8ec4664… → 1c56c15255…` |
| 247 | F22-L (Ejecutor, ADR-039): gobernanza de tareas + cierre del gap R.5 de F22-K — migración V11 (tabla tasks en TABLES, gobernada), op task_upsert, GATE de fases, check TASKS (tgd_tasks_check.py), check SPEC-ANCLA + ancla diarios.changeset_spec en NEW-02/manifiesto; validate 41→43. TECHO de contrato 53248→57344B y exports 30→34 (precedente F13/ADR-023 con declaración; deuda DEUDA-F22L-TECHO-56K). | 6 | aplicado | `1c56c15255… → 72e9538894…` |
| 248 | F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado d3201e8f6396… ≠ vivo cc70e53b1fe0…) | 2 | aplicado | `72e9538894… → d6cd1206d0…` |
| 249 | F16 arbiter: drift de módulo en PAT-FORM-ABORT-002 — marcado requiere_revalidacion=1 (hash citado d3201e8f6396… ≠ vivo cc70e53b1fe0…) | 2 | aplicado | `d6cd1206d0… → 85a94945d1…` |
| 250 | F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado d3201e8f6396… ≠ vivo cc70e53b1fe0…) | 2 | aplicado | `85a94945d1… → 6862bd7084…` |
| 251 | F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado d3201e8f6396… ≠ vivo cc70e53b1fe0…) | 2 | aplicado | `6862bd7084… → ba32cd7560…` |
| 252 | F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `ba32cd7560… → d979fe9ab6…` |
| 253 | F16 arbiter: revalidación de PAT-FORM-ABORT-002 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `d979fe9ab6… → e6fa2475bd…` |
| 254 | F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `e6fa2475bd… → b166a93c40…` |
| 255 | F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `b166a93c40… → c86615ba69…` |
| 256 | F22-L (Ejecutor, ADR-039 §2/§4): siembra del registro de tareas de gobernanza — 4 completadas de F22-L (T01–T04, con evidencia y changeset), 1 saltada con declaración (T05: test adversarial del GATE → F22-Q; REGLA RECTORA: nada se retira, el GATE sigue ACTIVO), 8 pendientes con prioridad (F22-M b-3 p1 · F22-M-T02 ancla ya hecha p1 · F22-N H2 p1 · F22-O H5 p1 · F22-P F23 p1 · F22-Q auto-mecanismos p2 · F22-R CS-C p3 · F22-S TOTP/HSM ⑤b p3) y las deudas de F22-K (MEMORIA_GENERACION p2, zona ciega pre-#156 p3). | 1 | aplicado | `c86615ba69… → 20ff5ae378…` |
| 257 | F22-M-02 (Ejecutor, Parte 0): registra las 12 tareas F22-M-01 entregables en el taller y corrige la discrepancia decidida por el Propietario — C03/C04/C09 a p1* (INTEGER 1); el plan p1* prevalece sobre el registro p3/p3/p2 | 2 | aplicado | `20ff5ae378… → 5b8fc041ac…` |
| 258 | F22-M-02 (Ejecutor, C03): registra CS-D — scan por símbolo, propuesta F22-A — como tarea p3 ('solo si aporta', mismo criterio que CS-C aplicó): la capacidad existe en el core (tgd_contract_scan.py) pero no está conectada al gate; se decide registrarla, no descartarla (REGLA RECTORA: no se retira sin declaración medida). Con esto la corrección C03 QUEDA EJECUTADA: transición de F22-M-01-T03 a completada con este changeset | 2 | aplicado | `5b8fc041ac… → c3fda12235…` |
| 259 | ABORT tgd_amend: GATE_TAREAS_FASE: tareas p1 de fases anteriores sin cerrar (F22-M-01-T04 (F22-M-01); F22-M-01-T09 (F22-M-01)) — completarlas o saltarlas con declaración (F22-L, ADR-039) | 0 | abortado | `c3fda12235… → c3fda12235…` |
| 260 | ABORT tgd_amend: GATE_TAREAS_FASE: tareas p1 de fases anteriores sin cerrar (F22-M-01-T04 (F22-M-01); F22-M-01-T09 (F22-M-01)) — completarlas o saltarlas con declaración (F22-L, ADR-039) | 0 | abortado | `c3fda12235… → c3fda12235…` |
| 261 | ABORT tgd_amend: GATE_TAREAS_FASE: tareas p1 de fases anteriores sin cerrar (F22-M-01-T04 (F22-M-01); F22-M-01-T09 (F22-M-01)) — completarlas o saltarlas con declaración (F22-L, ADR-039) | 0 | abortado | `c3fda12235… → c3fda12235…` |
| 262 | ABORT tgd_amend: GATE_TAREAS_FASE: tareas p1 de fases anteriores sin cerrar (F22-M-01-T04 (F22-M-01); F22-M-01-T09 (F22-M-01)) — completarlas o saltarlas con declaración (F22-L, ADR-039) | 0 | abortado | `c3fda12235… → c3fda12235…` |
| 263 | F22-M-02 (Ejecutor, C04): el Propietario no decidió en el kickoff entre (a) generar VALORES_EXTERNOS_F22.txt o (b) ADR de discontinuación — FALLBACK del pliego: la corrección C04 queda pendiente p1* EN F22-M-02 (fase actual: el gate de fases la admite abierta) esperando decisión; el canal de F22-M-02 se genera aparte por especificación (no decide el de F22) | 2 | aplicado | `c3fda12235… → a230b367d0…` |
| 264 | F22-M-02 (Ejecutor, C08): fe de erratas del inventario F22-L — 3 errores con cita textual (ruta bóveda, canal externo, cobertura por categorías); conecta el inventario declarado con el medido; el ZIP firmado de F22-L no se toca | 2 | aplicado | `a230b367d0… → 82fe97825c…` |
| 265 | F22-M-02 (Ejecutor, C09 · Parte 2): incorpora el mapa de la brecha capacidad↔gate — módulos nuevos tgd_connections_index.py (generador determinista del índice productor→consumidores→alimenta_gate) y tgd_connections_check.py (check 44 CONNECTIONS_DECLARED) + registro en tgd_validate.py; contratos re-anclados por contract_sync; la clausura transitiva del grafo (34 importadores) va declarada completa | 2 | aplicado | `82fe97825c… → e626f6f4f7…` |
| 266 | F22-M-02 (Ejecutor, C09 · Parte 2bis): vincula la ejecución de C09 a su rastro en el diario (changeset #265: módulos + check 44 + índice) — TASK_HUERFANA cerrada (ADR-039 §2.i); T09 completada | 2 | aplicado | `e626f6f4f7… → 0be1bacf17…` |
| 267 | F22-M-02 (Ejecutor, C09 · Parte 2ter): re-ancla el contrato de tgd_connections_check.py tras refinar el grandfathering (flag explícito en el índice + motivo declarado) — mismo changeset de C09, contrato a disco | 2 | aplicado | `0be1bacf17… → 8bbe0d414b…` |
| 268 | ABORT tgd_amend: CHECK constraint failed: domain IN ('arquitectura','proceso','flujo de datos') | 0 | abortado | `8bbe0d414b… → 8bbe0d414b…` |
| 269 | F22-M-02 (Ejecutor, C10): declara la naturaleza del GSH dbbff422 citado por F22-H — hash de SANDBOX (0/512 apariciones en la cadena del diario, medido): todo hash citado declara su origen | 2 | aplicado | `8bbe0d414b… → a6175ab18f…` |
| 270 | F22-M-02 (Ejecutor, C11): las 2 productoras 'auditoría pura' (jev_evaluations, broker_events) quedan clasificadas por medición del índice (FROM/JOIN reales: 0 lectores de gate) y REGISTRADAS como pendientes p2 esperando decisión del Propietario (conectarlas a un check o aceptarlas como auditoría declarada) — fallback del pliego aplicado | 3 | aplicado | `a6175ab18f… → 6142548edf…` |
| 271 | F22-M-02 (Ejecutor, C10): declara la naturaleza del GSH dbbff422 citado por F22-H — hash de SANDBOX (0/512 apariciones en la cadena del diario, medido): todo hash citado declara su origen | 2 | aplicado | `6142548edf… → 389bed0814…` |
| 272 | F22-M-02 (Ejecutor, C11): las 2 productoras 'auditoría pura' (jev_evaluations, broker_events) quedan clasificadas por medición del índice (FROM/JOIN reales: 0 lectores de gate) y REGISTRADAS como pendientes p2 esperando decisión del Propietario (conectarlas a un check o aceptarlas como auditoría declarada) — fallback del pliego aplicado | 3 | aplicado | `389bed0814… → 3d29002d18…` |
| 273 | F22-M-02 (Ejecutor, C10): declara la naturaleza del GSH dbbff422 citado por F22-H — hash de SANDBOX (0/512 apariciones en la cadena del diario, medido): todo hash citado declara su origen | 2 | aplicado | `3d29002d18… → 6384a3059f…` |
| 274 | F22-M-02 (Ejecutor, C11): las 2 productoras 'auditoría pura' (jev_evaluations, broker_events) quedan clasificadas por medición del índice (FROM/JOIN reales: 0 lectores de gate) y REGISTRADAS como pendientes p2 esperando decisión del Propietario (conectarlas a un check o aceptarlas como auditoría declarada) — fallback del pliego aplicado | 3 | aplicado | `6384a3059f… → dcd042fcd1…` |
| 275 | F22-M-02 (Ejecutor, C10): declara la naturaleza del GSH dbbff422 citado por F22-H — hash de SANDBOX (0/512 apariciones en la cadena del diario, medido): todo hash citado declara su origen | 2 | aplicado | `dcd042fcd1… → 824f7c6c14…` |
| 276 | F22-M-02 (Ejecutor, C11): las 2 productoras 'auditoría pura' (jev_evaluations, broker_events) quedan clasificadas por medición del índice (FROM/JOIN reales: 0 lectores de gate) y REGISTRADAS como pendientes p2 esperando decisión del Propietario (conectarlas a un check o aceptarlas como auditoría declarada) — fallback del pliego aplicado | 3 | aplicado | `824f7c6c14… → e46f96679d…` |
| 277 | F22-M-02 (Ejecutor, C10): declara la naturaleza del GSH dbbff422 citado por F22-H — hash de SANDBOX (0/512 apariciones en la cadena del diario, medido): todo hash citado declara su origen | 2 | aplicado | `e46f96679d… → 3fdba29165…` |
| 278 | F22-M-02 (Ejecutor, C11): las 2 productoras 'auditoría pura' (jev_evaluations, broker_events) quedan clasificadas por medición del índice (FROM/JOIN reales: 0 lectores de gate) y REGISTRADAS como pendientes p2 esperando decisión del Propietario (conectarlas a un check o aceptarlas como auditoría declarada) — fallback del pliego aplicado | 3 | aplicado | `3fdba29165… → 4e995fb0a6…` |
| 279 | F22-M-02 (Ejecutor, C10): declara la naturaleza del GSH dbbff422 citado por F22-H — hash de SANDBOX (0/512 apariciones en la cadena del diario, medido): todo hash citado declara su origen | 2 | aplicado | `4e995fb0a6… → 25006a9fa3…` |
| 280 | F22-M-02 (Ejecutor, C11): las 2 productoras 'auditoría pura' (jev_evaluations, broker_events) quedan clasificadas por medición del índice (FROM/JOIN reales: 0 lectores de gate) y REGISTRADAS como pendientes p2 esperando decisión del Propietario (conectarlas a un check o aceptarlas como auditoría declarada) — fallback del pliego aplicado | 3 | aplicado | `25006a9fa3… → 211fdb998f…` |
| 281 | F22-M-02 (Ejecutor, C10): declara la naturaleza del GSH dbbff422 citado por F22-H — hash de SANDBOX (0/512 apariciones en la cadena del diario, medido): todo hash citado declara su origen | 2 | aplicado | `211fdb998f… → e5f9ee59d6…` |
| 282 | F22-M-02 (Ejecutor, C11): las 2 productoras 'auditoría pura' (jev_evaluations, broker_events) quedan clasificadas por medición del índice (FROM/JOIN reales: 0 lectores de gate) y REGISTRADAS como pendientes p2 esperando decisión del Propietario (conectarlas a un check o aceptarlas como auditoría declarada) — fallback del pliego aplicado | 3 | aplicado | `e5f9ee59d6… → bed74d4b15…` |
| 283 | F22-M-02 (Ejecutor, C12): registra el resultado del inventario v2 (re-ejecución determinista del cruce semántico: 24 C + 5 DB + 0 ND de 29) y lo cruza contra CONNECTIONS_INDEX — la cobertura válida es por categoría de concepto | 2 | aplicado | `bed74d4b15… → d142a22a75…` |
| 284 | F22-M-02 (Ejecutor, C01): adopta el método semántico como estándar del taller para toda pregunta de cobertura (ADR-042) — reglas publicadas en reglas_del_metodo.log (viaja en evidencia del ZIP) | 2 | aplicado | `d142a22a75… → ecd4594da4…` |
| 285 | F22-M-02 (Ejecutor, C02): fe de erratas v2 del inventario F22-L con las 5 tablas de re-clasificación de F22-M-01 — cierra B02; el ZIP firmado de F22-L no se toca | 2 | aplicado | `ecd4594da4… → 630939c325…` |
| 286 | F22-M-02 (Ejecutor, Parte 4): el Propietario NO aprobó las correcciones costosas en el kickoff — se saltan y se registran como pendientes p2/p3 (mecanismo de aprobación del pliego); ninguna se retira (REGLA RECTORA) | 2 | aplicado | `630939c325… → 5374380947…` |
| 287 | F22-M-02 (Ejecutor, cierre): las decisiones nuevas de la fase entran al grafo con sus aristas 'deriva' (patrón ADR-030→ADR-026) — H07 exige cero huérfanos; ADR-042 deriva en ADR-039, PDR-040 deriva en ADR-010, PDR-041 deriva en ADR-038; respuesta completa del grafo declarada | 2 | aplicado | `5374380947… → 8c2e5ea492…` |
| 288 | F22-M-02 (Ejecutor, Parte 4): el Propietario NO aprobó las correcciones costosas en el kickoff — se saltan y se registran como pendientes p2/p3 (mecanismo de aprobación del pliego); ninguna se retira (REGLA RECTORA) | 2 | aplicado | `8c2e5ea492… → b59bd60b68…` |
| 289 | F22-Q-T04 (Q-T04-01, re-aplicación REAL del plan aprobado tras reciclado del entorno): transición GATE_TAREAS_FASE — las 4 p1 previas (C04 canal externo, H2 pared, H5 telemetría, F23 conducta) las SALTA CON DECLARACIÓN el Propietario por kickoff explícito de F22-Q-T04: se retomarán como fases posteriores. 0 retiradas — REGLA RECTORA. | 2 | aplicado | `b59bd60b68… → 8b8f5d0a0f…` |
| 290 | F22-Q-T04 (Q-T04-02, re-aplicación REAL del plan aprobado tras reciclado del entorno): ADR-043 recupera la orquestación secuencial de la semilla (PDR-001) sobre el carril B; ADR-044 fija evaluador≠evaluado; ADR-045 blinda la cadena id_padre en la BASE (triggers NEW-01). Entidad ORQ-FLUJO-SECUENCIAL + aristas al grafo. | 6 | aplicado | `8b8f5d0a0f… → d3a7b21775…` |
| 291 | F22-Q-T04 03 (taller real (re-aplicación aprobada)): ALTER aditivo broker_events +actor_tipo/+rol/+pasada/+id_padre — orquestación secuencial ADR-043 (id_padre encadena el JSON acumulado) | 4 | aplicado | `d3a7b21775… → d3a7b21775…` |
| 292 | F22-Q-T04 04 (taller real (re-aplicación aprobada)): blindaje NEW-01 de la cadena id_padre — triggers trg_broker_autopadre/_upd/ciclo2hop (ADR-045): auto-padre y ciclo 2-hop ABORTAN en la base, la integridad no depende de un check posterior | 3 | aplicado | `d3a7b21775… → d3a7b21775…` |
| 293 | F22-Q-T04 05 (taller real (re-aplicación aprobada)): ALTER jev_evaluations +evaluado_id + trigger trg_jev_evaluador_distinto (invariante ADR-044 bloqueante en la base) | 2 | aplicado | `d3a7b21775… → d3a7b21775…` |
| 294 | F22-Q-T04 06 (taller real (re-aplicación aprobada)): simulación orquestación 4 roles × 2 pasadas — cadena id_padre contigua, JSON acumulativo visible al 4º rol, evaluador DISTINTO (jev:decisiones, invariante ADR-044) | 5 | aplicado | `d3a7b21775… → d3a7b21775…` |
| 295 | F22-Q-T04 (Q-T04-07, re-aplicación REAL del plan aprobado tras reciclado del entorno): modos de evaluación de DECISIONES (Q-T02-C-bis) — tgd_jev_api gana --modo plan/problema/elemento: la petición emite {{state, questions}} (preguntas de decisión, no chat) por ADR-043. contract_sync re-ancla el AST del módulo mutado. | 2 | aplicado | `d3a7b21775… → f74b71c6ad…` |
| 296 | F22-Q-T04 08 (taller real (re-aplicación aprobada)): la skill del entorno entra al carril B como entrega tipada (herramienta=skill_entorno, actor_tipo=core) — precedente de la skill de F22-Q-T05 para la bóveda | 1 | aplicado | `f74b71c6ad… → f74b71c6ad…` |
| 297 | F22-Q-T04 (Q-T04-09, re-aplicación REAL del plan aprobado tras reciclado del entorno): registra tgd_diagnostic_check.py como CAPACIDAD — checks 45 DIAGNOSTIC_VERIFIED / 46 FIX_REPORTED / 47 HIJO-VERIFICADO, la familia práctica→gate de C07 (patrón ADR-039). El módulo vive en el motor; la puerta declara su gobernanza. | 3 | aplicado | `f74b71c6ad… → 010b784532…` |
| 298 | F22-Q-T04 (Q-T04-09, re-aplicación REAL del plan aprobado tras reciclado del entorno): tgd_validate.py registra los checks 45/46/47 — el gate pasa de 44 a 47 verificaciones. contract_sync re-ancla el AST del validador mutado en la MISMA transacción. | 2 | aplicado | `010b784532… → a5869b2b6f…` |
| 299 | F22-Q-T04 (Q-T04-09, re-aplicación REAL del plan aprobado tras reciclado del entorno): ancla la tarea T09 (checks 45/46/47 instalados) al changeset del módulo — TASKS_GOBERNANZA: 'completada' se demuestra con changeset. | 2 | aplicado | `a5869b2b6f… → bea748e9dd…` |
| 300 | F22-Q-T04 (Q-T04-10, re-aplicación REAL del plan aprobado tras reciclado del entorno): herencia del hijo por patrones agnósticos — P-ORQUESTACION-001 (cadena de estado por id_padre) y P-ORQUESTACION-002 (integridad de contratos de la cadena) con verificación EJECUTABLE (sql:) y 0 secretos. | 3 | aplicado | `bea748e9dd… → da7de92457…` |
| 301 | F22-Q-T04 (Q-T04-12, re-aplicación REAL del plan aprobado tras reciclado del entorno): cierre de la gobernanza de la secuencia con changeset_id anclado; F22-Q-T05 (bóveda del patrón + hotfix del check 46) y F22-Q-T06 (gate del patrón) quedan PENDIENTES aprobadas como fases siguientes; F22-S-T01 mantiene la deuda de la fuga por decisión del Propietario. | 2 | aplicado | `da7de92457… → e6d6df8b29…` |
| 302 | F22-Q-T05 (T01, taller real (aplicación aprobada)): HOTFIX del check 46 FIX-REPORTED — el registro pasa de la lista fija FIJOS_FIX (heredada de Q-T03) al GLOB FIX_REPORT_*.json de la raíz: todo reporte presente en disco es verificable; corrupto → ROJO. El punto ciego fue MEDIDO (reporte nuevo corrupto → 46 VERDE pre-hotfix). contract_sync re-ancla el AST del módulo mutado; con FIX_REPORTs de fase en disco. | 3 | aplicado | `e6d6df8b29… → db4d45f66e…` |
| 303 | F22-Q-T05 (T02, taller real (aplicación aprobada)): BÓVEDA del patrón P-CONSTRUCCION-PLANES (Nivel 2 de instalación): ADR-046 lo autoriza como accepted y pattern_upsert lo registra en system_patterns con los invariantes I1-I8 en su forma canónica, Anexo de Evidencia como battery_proof (log bajo 04_Evidencia_Correcciones) y fuente_verificada con changeset real. Nivel 3 (gate, check 48) queda para F22-Q-T06. | 3 | aplicado | `db4d45f66e… → c44ec9ac1b…` |
| 304 | F22-Q-T05 (T03, taller real (aplicación aprobada)): cierre de la gobernanza de la fase — T01 (hotfix) y T02 (bóveda) completadas con changeset anclado, la fase F22-Q-T05 completada; F22-Q-T06 (gate del patrón, 48+) y F22-S-T01 (fuga) siguen PENDIENTES. | 3 | aplicado | `c44ec9ac1b… → 3a560d3b47…` |
| 305 | ABORT tgd_amend: TASK_CAMPOS_REQUERIDOS: id, fase y objetivo son obligatorios (la tarea se gobierna por contenido) | 0 | abortado | `3a560d3b47… → 3a560d3b47…` |
| 306 | F22-N-T01 · H2 pared dict/puerta lista RESUELTO (ADR-047): la pared declara formas (listas iteradas) y rutas (guardias suffix) derivadas por AST de la fuente única — R6b rechaza dict/lista y rutas incompletas con código estable PREFLIGHT_OP_FORMA_INVALIDA; check 48 PARED-PUERTA-CONFORMES cierra el drift por gate; corrida única tras pre-vuelo sandbox² VERDE | 5 | aplicado | `3a560d3b47… → a5b880eaa4…` |
| 307 | F22-N-T01 · cierre de gobernanza: ADR-047 anclado al grafo (autoriza su patrón de construcción, deriva del hardening ADR-046, autoriza los módulos endurecidos) y la tarea F22-N-T01 completada con changeset #306 + evidencia verificable — cierra H07 (huérfano) y TASKS (evidencia anclada) del gate | 3 | aplicado | `a5b880eaa4… → 93c8090105…` |
| 308 | ABORT tgd_amend: CHECK constraint failed: kind IN ('humano','rol','entidad_externa','almacen_logico') | 0 | abortado | `93c8090105… → 93c8090105…` |
| 309 | F22-N-T01 t4e-1 · el patrón P-CONSTRUCCION-PLANES-001 (bóveda system_patterns, ADR-046) se DECLARA como entidad del grafo: ADR-047 lo cita como extremo de su arista autoriza y H06 exige extremos declarados — la arista del cierre inicial (#307) quedó apuntando a un id no declarado. Con la entidad, las 544 aristas del grafo vuelven a tener 0 extremos sin declarar | 1 | aplicado | `93c8090105… → df2b28152c…` |
| 310 | F22-N-T01 t4e-2 · ADR-047 se ancla a su familia de AST de formas (deriva de ADR-043, como ADR-046) — completa el cierre de gobernanza del hardening H2 con el patrón ya visible en el grafo | 1 | aplicado | `df2b28152c… → da9df6400b…` |
| 311 | F22-Q-T06 (Nivel 3 del patrón, taller real (aplicación aprobada)): el gate de la LEY P-CONSTRUCCION-PLANES-001 — check 49 GATE-PLAN (umbral 311): toda fase post-umbral con changesets aplicados declara Parte 0 como hallazgo (I1) y cada eslabón queda anclado a una tarea completada de su fase (I5); T.11/T.12 exigibles para cualquier fase que aplique. ADR-048 accepted + telemetría del patrón + cierre de gobernanza de la tarea. Negativa demostrada en sandbox² (sonda F22-Z-T99 sin Parte 0 → ROJO nombrando la fase; corregida → VERDE). | 6 | aplicado | `da9df6400b… → d01db908e4…` |
| 312 | F22-Q-T07 (auditoría de cohesión y organización, taller real (aplicación aprobada)): registro de gobernanza de la fase de diagnóstico — inventario de 212 elementos medido, contaminación core/ejemplo medida (café 18.2 KB docs + herencia + Clean.zip + 23 réplicas externas), H5 (adversarial/telemetría) declarado práctica sin ley, graph_derivations sin clasificar; entregados INFORME_ORGANIZACION.md + PLAN_ORGANIZACION.md (changesets CS-P1..CS-P6 propuestos, NO ejecutados) y LOG_EJECUCION_T07.txt como evidencia cruda. Esta spec NO toca código: task_upsert + telemetría del patrón + sello. Cumple la LEY que registra: hallazgos F22QT07-P0/INV/CONT/H5/T11/T12 en audit_findings. | 3 | aplicado | `d01db908e4… → 66adf0a747…` |
| 313 | F22-Q-T08 (remediación de defecto preexistente, hallazgo F22QT08-BOVEDA): la bóveda de patrones no compilaba (chequeo ⑦) porque 2 patrones activos llevaban ids crudos de decisión en campos que el compilador no sintetiza. Saneo por gobernanza: antipatron de P-ORQUESTACION-002 sin id crudo y P-CONSTRUCCION-PLANES-001 sin fuente_verificada (procedencia preservada en el diario de specs y en el origen sintetizado). Sin esta remediación el núcleo evolutivo no puede regenerarse y la herencia de la fase no se demuestra. | 3 | aplicado | `66adf0a747… → ccf661235b…` |
| 314 | F22-Q-T08 (remediación de 2º defecto preexistente, hallazgo F22QT08-NEWE): el vaciador evolutivo rechazaba con NEW-E al módulo de los checks 45-49 (nace F22-Q-T04, tras el último regenerado del 6-nov) porque cita ADR-039/043/044/046/047/048 normativos en cabecera y no se añadió a la lista permitir. Se aplica el precedente F22-I/ADR-038 (tgd_restore/tgd_obs): el módulo entra a permitir — cita normativa de cabecera, no datos del proyecto. Sin esta remediación el hijo no se regenera y la herencia de la fase no se demuestra. Mutación de motor con contract_sync en la MISMA transacción. | 3 | aplicado | `ccf661235b… → 1e2099184f…` |
| 315 | F22-Q-T08 (fase 1 del plan aprobado + remediaciones #313/#314, taller real (aplicación aprobada)): CS-P5 clasifica graph_derivations como DIARIO del motor (TABLAS_DIARIO 16→17, guard total 102→105, fuera del GSH) y CS-P1 separa físicamente core/ejemplos: 21 entradas a 09_Ejemplos/ (docs café + herencia agnóstica + historia), 0 referencias del motor verificadas por grep. Gobernanza: ADR-049 + tarea F22-Q-T08 completada + telemetría del patrón + sello. La re-publicación (views + manifiesto re-firmado) corre tras este changeset en la MISMA fase. | 6 | aplicado | `1e2099184f… → ac19f7d5a2…` |
| 316 | F22-Q-T10 (LEY, activación): ADR-050 — Separación de Funciones y Jerarquía Probatoria como Ley. Eleva P-INTEGRIDAD-DECISION-001 a Nivel 3 (gate) con el precedente del check 49 (ADR-046/048). Dictamen previo del evaluador distinto (Propietario, 2026-11-08): gaps I1/I3/I5 confirmados por WP-6/c. Migración v12 (idempotente, en la puerta): decisions.proponente_id/evaluador_id · tasks.reservada_a · changesets.agente_id — historia pre-ley NULL protegida (umbral 316). Motor: check 50 INTEGRIDAD-DECISION (tgd_diagnostic_check.py) + registro 49→50. Marco de jurisdicción: F22-M-02-C11 y F22-M-T05 reservadas al Propietario (SIN cerrarlas). | 7 | aplicado | `ac19f7d5a2… → 6722485ac6…` |
| 317 | F22-Q-T10 (bóveda): registro de P-INTEGRIDAD-DECISION-001 (Nivel 2, memoria gobernada) con ref ADR-050 (Nivel 3). La batería [CONFORME] 3-negativas-WP6 corrió en el sandbox² previo (log_sandbox_t10.txt): A1/A2/WP-6c re-ejecutados contra la ley activa → ROJO INTEGRIDAD-DECISION. | 3 | aplicado | `6722485ac6… → 6f8ca21227…` |
| 318 | F22-Q-T11 (MEMORIA, Nivel 2): registro de P-FORMULA-PROMPT-EJECUCION-001 en la bóveda — la fórmula de prompt en 6 secciones que T08/T10 usan (medido 6/6) y que F22-Q-T09-I propuso (Informe 3). NO es check del gate: su verificación es regex sobre archivo de conversación, no query sobre el estado — LEY (P-INTEGRIDAD-DECISION-001, check 50) obliga; MEMORIA guía. Distinción del Propietario (2026-11-08): confundirlos inflaría el gate con reglas no verificables. Batería: [CONFORME] formula-prompt-6secciones (2 prompts reales 6/6 · truncado 3/6 RECHAZA · renombrado 5/6 RECHAZA). Sin mutación del motor: gate sigue en 50. | 3 | aplicado | `6f8ca21227… → 7c46ac0e1e…` |
| 319 | F22-Q-T11-ADV FASE A: LEY de la adversarialidad — check 51 ADVERSARIAL-VERIFIED en diagnostic + wiring validate + battery_proof en la pared + P31 con criterio de re-anclaje específico (ADR-051, umbral 319). Batería f16 4/4 corrida ANTES (hallazgo F22QT11ADV-BAT). Negativas demostradas en sandbox: sin proof → ABORTA; log sin CONFORME → ABORTA. | 4 | aplicado | `7c46ac0e1e… → 45e7dd1ace…` |
| 320 | F16 arbiter: PAT-FORM-ABORT-002 gana la variante ['battery_proof'] (propuesta #2, validada contra el código local — changeset por la puerta) | 2 | aplicado | `45e7dd1ace… → 57c5822513…` |
| 321 | F22-Q-T11-ADV FASE B (decisión por medición): ADR-052 + P-TELEMETRIA-COHERENTE-001 como NIVEL 2 (memoria) — el cotejo 8/8 dio 0 gap real (NEW-06 cubre outcomes/usos; jev/broker auditoría pura PDR-041). El gate NO crece: 51 checks antes y después (medido). Sin mutación de motor: spec de datos. | 4 | aplicado | `57c5822513… → 78ec5fab9d…` |
| 322 | F22-Q-T11-ADV FASE B (remediación H07, declarada en LOG): aristas de ADR-052 — el validate post-#321 lo nombró huérfano; se declaran sus derivaciones (PDR-041 auditoría pura medida, ADR-051 misma fase). Remediar por la puerta y seguir. · battery_proof: la propia ley ADR-051 exigió el proof para esta spec (demostración viva: la pared aplica al motor YA mutado por #319 — la corrida 4/4 de FASE A lo cubre) | 1 | aplicado | `78ec5fab9d… → f817dfc960…` |
| 323 | F22-Q-T11-ADV FASE B (cierre del ancla): la tarea B ancla el changeset #322 de remediación H07 (aristas de ADR-052) — eslabón final de la fase | 1 | aplicado | `f817dfc960… → 2f5f3f41e0…` |
| 324 | F22-Q-T11-ADV FASE B (cierre de eslabones): anclas de #321 (decisión Nivel 2) y #323 (ancla de remediación) + pre-ancla de este mismo changeset #324 — cierre completo de la fase | 1 | aplicado | `2f5f3f41e0… → 41bccdc98e…` |
| 325 | ABORT tgd_amend: pattern_upsert: categoria 'GOBERNANCIA' fuera de la taxonomía cerrada (ADR-018; la taxonomía solo crece por enmienda) | 0 | abortado | `41bccdc98e… → 41bccdc98e…` |
| 326 | ABORT tgd_amend: pattern_upsert: categoria 'GOBERNANCIA' fuera de la taxonomía cerrada (ADR-018; la taxonomía solo crece por enmienda) | 0 | abortado | `41bccdc98e… → 41bccdc98e…` |
| 327 | ABORT tgd_amend: pattern_upsert: categoria 'GOBERNANCIA' fuera de la taxonomía cerrada (ADR-018; la taxonomía solo crece por enmienda) | 0 | abortado | `41bccdc98e… → 41bccdc98e…` |
| 328 | ABORT tgd_amend: pattern_upsert: categoria 'GOBERNANCIA' fuera de la taxonomía cerrada (ADR-018; la taxonomía solo crece por enmienda) | 0 | abortado | `41bccdc98e… → 41bccdc98e…` |
| 329 | ABORT tgd_amend: pattern_upsert: categoria 'GOBERNANCIA' fuera de la taxonomía cerrada (ADR-018; la taxonomía solo crece por enmienda) | 0 | abortado | `41bccdc98e… → 41bccdc98e…` |
| 330 | F22-Q-T11-ADV FASE B (reparación bóveda): el patrón P-TELEMETRIA-COHERENTE-001 citaba un id de decisión del taller en su texto (fuga del chequeo ⑦ del compilador: tokens prohibidos). La referencia estructural vive en las ARISTAS del grafo (deriva de la clasificación de auditoría pura), no en el texto del patrón. La ley ADR-051 exigió battery_proof (las aristas del ADR arrastran módulos al impacto): la batería f16 4/4 de FASE A cubre este mismo motor — spec de datos, el código no cambió tras #319/#320. | 3 | aplicado | `41bccdc98e… → 40769b0353…` |
| 331 | F22-Q-T11-ADV FASE B (cierre): la tarea B4 ancla el changeset #330 aplicado (reparación de bóveda) — eslabón final | 1 | aplicado | `40769b0353… → c54af85b83…` |
| 332 | F22-Q-T11-ADV FASE B (eslabón terminal): ancla del #331 (el changeset que ancló la reparación de bóveda #330) — con pre-ancla del propio #332 que esta spec crea | 1 | aplicado | `c54af85b83… → 93add6813e…` |
| 333 | F22-Q-T11-ADV FASE B (ajuste de anclas): B4 re-ancla al #331 (su changeset de cierre real) y B5 queda en #332 | 1 | aplicado | `93add6813e… → 003cc80e06…` |
| 334 | F22-Q-T11-ADV FASE B (anclaje definitivo): B4 vuelve a #330 (reparación de bóveda) y B8 ancla este #334 — la fase queda con TODOS sus eslabones anclados | 1 | aplicado | `003cc80e06… → 83372d8f5e…` |
| 335 | F22-Q-T11-ADV FASE B (última ancla): #331 (changeset que ancló la reparación de bóveda) recibe su tarea — cierre completo de la fase con este #335 auto-anclado | 1 | aplicado | `83372d8f5e… → f205452d15…` |
| 336 | F22-Q-T12 (Paso 0 · anclaje): cierra EVIDENCIA_ANCLA_ROTA — changeset de anclaje que ordena la re-publicación (tgd_generate_views + tgd_manifest) firmando la evidencia completa (216 heredados + los de esta fase); dictamen del Propietario 2026-11-09; re-ejecución determinista tras reciclaje del sandbox | 1 | aplicado | `f205452d15… → 6007fb53f8…` |
| 337 | F22-Q-T12 FASE 1 (Opción B): tgd_orchestrator.py — módulo nuevo del core que codifica el cierre canónico de fase (doble firma A/B, validate ×2 en silencio, log congelado antes de la firma final, fail-closed ante ROJO no transitorio); dictamen del Propietario 2026-11-09; batería f16 4/4 previa (hallazgo F22QT12F1-BAT) | 4 | aplicado | `6007fb53f8… → ab341ddd46…` |
| 338 | F22-Q-T12 FASE 2: mini-diagnóstico medido (M1-M4) + dictamen FAVORABLE CONDICIONADO + tgd_scanner_contexto.py y tgd_sugeridor_patrones.py en 06_Herramientas_Auditor (fuera del core, Opción B) — registro por sonda, sugeridor determinista por reglas con validador fail-closed; motor byte-idéntico (huella 8b5e11a017b17be248f88eea4993b648), sin contract_sync ni battery_proof por ley ADR-051 no aplicable (medido) | 1 | aplicado | `ab341ddd46… → 9603944909…` |
| 339 | F22-Q-T12 FASE 3: mini-diagnóstico de costos real (M1-M4: disparo 5.9s + costo de estado ROJO medido in vivo; 103 pruebas reales; cotejos 0.1-1.6 ms; journal inexistente) + dictamen FAVORABLE CONDICIONADO (TRG-01 Nivel 1 verificación — la batería la dispara la puerta por ley ADR-051; TRG-02/03/04 degradados a Nivel 2 memoria por economía medida) + tgd_trigger_engine.py en 06_Herramientas_Auditor (fuera del core) con journal anti-cascada (trigger, changeset) determinista; motor byte-idéntico (huella 8b5e11a017b17be248f88eea4993b648), task_upsert puro sin contract_sync | 1 | aplicado | `9603944909… → cfc262e689…` |
| 340 | F22-Q-T12 FASE 4 (dictamen del Propietario 2026-11-09): T.10 ancla extendida — NEW-02 firma 06_Herramientas_Auditor (herramientas + registro + journal), deuda T.11 de FASE 2/3 cerrada (ADR-053: el journal es anclable porque la anti-cascada de FASE 3 lo hace idempotente por changeset) + whitelist NEW-E del orquestador (precedente F22-Q-T08) que desbloquea T.12 (regeneración del hijo) + T.11 docs deterministas verificados por grep. Mutación de motor: tgd_manifest.py (anclaje.herramientas + línea de publicación) + tgd_checks_v2.py (_hash_herramientas + cotejo HERRAMIENTAS_ANCLA_ROTA + detalle) + tgd_evolve.py (whitelist). Batería f16 4/4 previa (hallazgo F22QT12F4-BAT) | 5 | aplicado | `cfc262e689… → c31742658b…` |
| 341 | F22-Q-T14 (runner T14, dominio multimedia_usb): absorción automática vía mecanismos M0-M4 — 3 regla(s), 2 proceso(s) de ingesta, 2 almacén(es), evaluador propietario-evaluador@f22qt14 (nivel medicion_reproducible); fuentes ancladas por M1 (7); cotejos ejecutados por M3 (3 REPRODUCIDO / 0 REFUTADO). | 23 | aplicado | `c31742658b… → c19c19e8d5…` |
| 342 | F22-Q-T14 (remediación de mecanismos, defecto medido en los hijos): tgd_criteria_runner gana tipos de columna declarados por el descriptor (cotejos numéricos comparaban como TEXT) y tgd_domain_runner normaliza la etiqueta de fase sin '_' (GATE-PLAN casa exacto). Herramientas bajo ancla F4/ADR-053: el re-cierre re-firma. | 1 | aplicado | `c19c19e8d5… → 6cbfa04142…` |
| 343 | F22-Q-V5.2 F1: ADR-056 separa linaje referencia inmutable (padre_t14_congelado, 342, 6cbfa041…, solo lectura) vs linaje de trabajo (padre_v5_2, este taller, muta solo por la puerta). ADR-057 ley de custodia durable tras 5ª pérdida medida (linaje V5.1 irrecuperable en 52 BDs). Deudas + entidades + tareas del pliego. Parte 0 y T.11/T.12 emitidos como hallazgos de la sesión F1-SES-001. | 7 | aplicado | `6cbfa04142… → fb9578390a…` |
| 344 | F22-Q-V5.2 F1-cierre: ancla el eslabón #343 con la tarea V52-F1 'completada' (changeset_id=#343) declarada desde el changeset #344 posterior — sin auto-referencia (ADR-050 §3: la evidencia de cierre viaja en el eslabón SIGUIENTE). | 1 | aplicado | `fb9578390a… → 2fbea7c500…` |
| 345 | F22-Q-V5.2 F1-cierre5: TASKS — V52-F1 'completada' ancla su changeset #343 con evidencia verificable (el eslabón existe y la sesión del juez también). GATE-PLAN — el eslabón #344 queda anclado por la tarea V52-F1-CIERRE2 'completada' de la fase (declarada desde este changeset #345 posterior: cierre posterior, sin auto-referencia ADR-050 §3). | 1 | aplicado | `2fbea7c500… → 0b2e6ebbb5…` |
| 346 | F22-Q-V5.2 F1-cierre6: el eslabón #345 queda anclado por la tarea V52-F1-CIERRE3 'completada' (declarada desde este changeset #346 posterior — sin auto-referencia). Con esto toda la fase F22-Q-V5 tiene: Parte 0 (hallazgo), T.11/T.12 (TECHO), cierre por eslabón (343←V52-F1, 344←V52-F1-CIERRE2, 345←V52-F1-CIERRE3) y la regeneración+firma final cierra el ciclo. | 1 | aplicado | `0b2e6ebbb5… → 9527f5e90f…` |
| 347 | F22-Q-V5.2 F1-cierre7 (cierre de FASE): el eslabón #346 queda anclado por la tarea V52-F1-FIN 'completada' declarada desde este changeset #347 posterior (sin auto-referencia ADR-050 §3). VENTANA HONESTA DECLARADA: el propio #347 (cierre de fase) será anclado por la tarea V52-F2-APERTURA del changeset que abra la fase siguiente (F2), como el T14 hizo con el umbral 311→312. La fase F22-Q-V5 cierra con: Parte 0 (hallazgo de sesión), T.11/T.12 TECHO, eslabones 343-346 anclados, motor byte-idéntico al congelado, manifiesto firmado. | 1 | aplicado | `9527f5e90f… → 1cebbba274…` |
| 348 | F22-Q-V5.2 F1-cierre8 FINAL: eslabón #348 de cierre de fase con sus tareas DENTRO del propio changeset (precedente canónico F22-L #247: F22-L-T01..T05 changeset_id=247). El #347 queda anclado por V52-F1-FIN2 (changeset_id=347) y el #348 por V52-F1-FIN3 (changeset_id=348, su propio changeset — la tarea DECLARA el eslabón que la contiene, no se evalúa a sí misma: proponente≠evaluador intacto). Fase F22-Q-V5 completa: Parte 0, T.11/T.12 TECHO, 343-348 anclados, motor byte-idéntico al congelado, manifiesto firmado. | 1 | aplicado | `1cebbba274… → 3f1377452d…` |
| 349 | ABORT tgd_amend: absorcion_abrir: cada patrón es dict con patron_id | 0 | abortado | `3f1377452d… → 3f1377452d…` |
| 350 | ABORT tgd_amend: absorcion_cerrar: ops del dominio 0 < 3 — umbral normativo no alcanzado (ADR-027 §7) | 0 | abortado | `3f1377452d… → 3f1377452d…` |
| 351 | F22-Q-V5.2 F4: activación de conectores dormidos por la puerta. pattern_absorptions: absorción del kit de dominios (07_Mecanismos_Dominio, 7 archivos porte del V4) ABIERTA y CERRADA en el mismo changeset (absorción con 7 ops verificadas del dominio evaluador: los 7 archivos del kit leídas y ejecutadas en el sandbox F2). ADR-058 supera a ADR-023 (techo 52K→56K histórico formalizado). meta ENTREGA_V52 ancla la entrega F11 (OBS-1 con historial: hoy 3 filas). entities.estado NO existe en el T14: migración DDL por enmienda declarada como DEUDA con condición de cierre (cambiar el motor rompería 43/43 byte-idéntico al congelado). | 3 | aplicado | `3f1377452d… → 9f146005f9…` |
| 352 | F22-Q-V5.2 F4-cierre: H07 — ADR-058 gana aristas (supera a ADR-023, afecta el techo del motor); GATE-PLAN — el eslabón #351 queda anclado por la tarea V52-F4 'completada' en este changeset #352 (su propio changeset, precedente F22-L #247). | 2 | aplicado | `9f146005f9… → 33b2c4f0cc…` |
| 353 | ABORT tgd_amend: absorcion_cerrar: ops del dominio 2 < 3 — umbral normativo no alcanzado (ADR-027 §7) | 0 | abortado | `33b2c4f0cc… → 33b2c4f0cc…` |
| 354 | F22-Q-V5.2 F4-cierre: H07 — ADR-058 gana aristas (supera a ADR-023, afecta el techo del motor); GATE-PLAN — el eslabón #351 queda anclado por la tarea V52-F4 'completada' en este changeset #352 (su propio changeset, precedente F22-L #247). | 3 | aplicado | `33b2c4f0cc… → 33b2c4f0cc…` |
| 355 | ABORT tgd_amend: absorcion_cerrar: 7 propuesta(s) pendiente(s) — arbitrar primero (tgd_pattern_arbiter.py --resolver, §3 ii) | 0 | abortado | `33b2c4f0cc… → 33b2c4f0cc…` |
| 356 | F22-Q-V5.2 F4-cierre: H07 — ADR-058 gana aristas (supera a ADR-023, afecta el techo del motor); GATE-PLAN — el eslabón #351 queda anclado por la tarea V52-F4 'completada' en este changeset #352 (su propio changeset, precedente F22-L #247). | 3 | aplicado | `33b2c4f0cc… → 33b2c4f0cc…` |
| 357 | F16 arbiter: PAT-FORM-CHAIN-001 gana la variante ['battery_proof'] (propuesta #3, validada contra el código local — changeset por la puerta) | 2 | aplicado | `33b2c4f0cc… → 49ffa9f27a…` |
| 358 | F16 arbiter: PAT-FORM-CHAIN-001 gana la variante ['battery_proof'] (propuesta #4, validada contra el código local — changeset por la puerta) | 2 | aplicado | `49ffa9f27a… → 6ba3998d96…` |
| 359 | F16 arbiter: PAT-FORM-CHAIN-001 gana la variante ['battery_proof'] (propuesta #5, validada contra el código local — changeset por la puerta) | 2 | aplicado | `6ba3998d96… → b3eba678dc…` |
| 360 | F16 arbiter: PAT-FORM-CHAIN-001 gana la variante ['battery_proof'] (propuesta #6, validada contra el código local — changeset por la puerta) | 2 | aplicado | `b3eba678dc… → 55ae025450…` |
| 361 | F16 arbiter: PAT-FORM-CHAIN-001 gana la variante ['battery_proof'] (propuesta #7, validada contra el código local — changeset por la puerta) | 2 | aplicado | `55ae025450… → dd056d929a…` |
| 362 | F16 arbiter: PAT-FORM-CHAIN-001 gana la variante ['battery_proof'] (propuesta #15, validada contra el código local — changeset por la puerta) | 2 | aplicado | `dd056d929a… → 61f955b7d0…` |
| 363 | F16 arbiter: PAT-FORM-CHAIN-001 gana la variante ['battery_proof'] (propuesta #16, validada contra el código local — changeset por la puerta) | 2 | aplicado | `61f955b7d0… → 4ac8fc9e23…` |
| 364 | F16 arbiter: PAT-FORM-CHAIN-001 gana la variante ['battery_proof'] (propuesta #17, validada contra el código local — changeset por la puerta) | 2 | aplicado | `4ac8fc9e23… → 819ec43196…` |
| 365 | F22-Q-V5.2 F4-cierre: H07 — ADR-058 gana aristas (supera a ADR-023, afecta el techo del motor); GATE-PLAN — el eslabón #351 queda anclado por la tarea V52-F4 'completada' en este changeset #352 (su propio changeset, precedente F22-L #247). | 3 | aplicado | `819ec43196… → 819ec43196…` |
| 366 | F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante ['battery_proof'] (propuesta #18, validada contra el código local — changeset por la puerta) | 2 | aplicado | `819ec43196… → e0f5d39466…` |
| 367 | F22-Q-V5.2 F4-dominio: 3 ops del dominio del kit ejecutadas sobre el padre (umbral normativo ADR-027 §7): tgd_domain_diag.py (diagnóstico del taller), tgd_domain_evaluator.py (evaluación de criterios) y tgd_domain_runner.py (corrida del descriptor ejemplo). Con el umbral alcanzado, absorcion_cerrar cierra ABS-KIT-DOMINIOS-V52 (7/7 patrones verificados). | 4 | aplicado | `e0f5d39466… → bd294a143d…` |
| 368 | F22-Q-V5.2 F4-cierre-final: GATE-PLAN — ancla de cierre para los eslabones 352/354/356/365/367 de la fase y los del árbitro 357-366 (fase SIN-FASE medida por el patrón del propio motor: sus motivos no declaran fase — así los ancla la ley). La tarea de ESTE changeset será anclada por la apertura de F9/F11. | 1 | aplicado | `bd294a143d… → 707b64eb45…` |
| 369 | F22-Q-V5.2 ancla #368: la tarea V52-F4-FIN2 (en ESTE changeset #369, canónico F22-L) ancla el eslabón #368 del cierre GATE-PLAN. | 1 | aplicado | `707b64eb45… → 45be830ccb…` |
| 370 | F22-Q-V9 APERTURA (F9 del pliego): ancla el eslabón #369 del cierre F4 con la tarea V52-F9-APERTURA de la fase V9 — el eslabón de transición pertenece a la fase nueva (patrón 311→312 del T14) y el #370 queda anclado por la primera tarea de F9 dentro de este mismo changeset (canónico F22-L #247). | 1 | aplicado | `45be830ccb… → 61b2b8a990…` |
| 371 | F22-Q-V9 apertura (2): ancla del eslabón #369 (fase F22-Q-V5, cierre F4) y del #370 (fase {F9}, apertura). P0 y T.11/T.12 de V9 ya están en la sesión del juez. | 1 | aplicado | `61b2b8a990… → 3aa9ac4515…` |
| 372 | F22-Q-V7 F1 (G3): nacimiento del tronco sucesor padre_v7 desde padre_v5_2 (371, 3aa9ac45…). ADR-059 declara el tronco sucesor (V7 continúa el linaje de trabajo; el congelado T14 sigue como referencia inmutable). ADR-060 adopta el ciclo de 7 puertas G0→G6 con certeza medida §4.1 (8 criterios) y la escalera de 3-intentos §3.2 como LEY del taller. Deudas V7 declaradas (moto-intocable: hash AST, battery_proof.gsh, entities.estado, severidad-vs-gate) y el sub-registro del ciclo (28 filas vs ≥4 por tarea). | 6 | aplicado | `3aa9ac4515… → 352b735184…` |
| 373 | F22-Q-V7 G5: H06 medido — aristas a deudas sin entidad. Cura: declarar entidades para las 3 deudas V7 (nada se borra) y anclar el eslabón #372 con su tarea (cierre posterior canónico). | 2 | aplicado | `352b735184… → 982cff2a6e…` |
| 374 | F22-Q-V7 G6: H07 medido — DEUDA-V7-PROOF-GSH huérfana. Cura: arista ADR-060→DEUDA-V7-PROOF-GSH (deriva). El eslabón #373 queda anclado por V7-F1-CIERRE2 (ya en BD) y este #374 por la tarea V7-F1-FIN en su propio changeset (canónico F22-L). | 2 | aplicado | `982cff2a6e… → e218122ed0…` |
| 375 | F22-Q-V8 F2 (T-014/T-015): mutación de motor en motor_v8 — dos checks exigibles (CICLO-7-PUERTAS, CERTEZA-SIN-NULL). Enmienda previa: ADR-063 accepted (changeset #376, ANTERIOR a este). contract_sync en este MISMO changeset (regla b de ADR-061). Delta publicado en EVIDENCIAS/F2_delta_motor.md. | 4 | aplicado | `e218122ed0… → 22c5d10efb…` |
| 376 | F22-Q-V8 F2-cierre: ancla del changeset de motor #375 (tarea V8-F2-MOTOR-ANCLA completada con evidencia de batería), Parte 0 + razonamientos del ciclo (5 filas ≥ 4) y este #376 de cierre anclado por su tarea en el mismo changeset (canónico F22-L, eximido por ADR-050 §3 nombrado). | 1 | aplicado | `22c5d10efb… → 080cb40368…` |
| 377 | F22-Q-V8 F2-sync: CONTRACT_DRIFT medido en tgd_diagnostic_check.py (8001f21f71e7… ≠ c62c43f5a60f…) — la mutación de F2 (2 checks) sincroniza su contrato por la puerta con battery_proof anclada (F2_bateria_checks_nuevos.log) y contract_sync en este mismo changeset (ADR-061 regla b). | 1 | aplicado | `080cb40368… → 3fb47b4d22…` |
| 378 | F22-Q-V8 F2-cierre: ancla del changeset de motor #375 (tarea V8-F2-MOTOR-ANCLA completada con evidencia de batería), Parte 0 + razonamientos del ciclo (5 filas ≥ 4) y este #376 de cierre anclado por su tarea en el mismo changeset (canónico F22-L, eximido por ADR-050 §3 nombrado). | 1 | aplicado | `3fb47b4d22… → ad36803efe…` |
| 379 | F22-Q-V8 F2-sync: CONTRACT_DRIFT medido en tgd_diagnostic_check.py (8001f21f71e7… ≠ c62c43f5a60f…) — la mutación de F2 (2 checks) sincroniza su contrato por la puerta con battery_proof anclada (F2_bateria_checks_nuevos.log) y contract_sync en este mismo changeset (ADR-061 regla b). | 1 | aplicado | `ad36803efe… → 6c1109e204…` |
| 380 | F22-Q-V8 F2-cierre: ancla del changeset de motor #375 (tarea V8-F2-MOTOR-ANCLA completada con evidencia de batería), Parte 0 + razonamientos del ciclo (5 filas ≥ 4) y este #376 de cierre anclado por su tarea en el mismo changeset (canónico F22-L, eximido por ADR-050 §3 nombrado). | 1 | aplicado | `6c1109e204… → 9fa822ee9b…` |
| 381 | F22-Q-V8 F2-final: ancla de los eslabones de motor #377/#379/#380 (pruebas de cierre con batería CONFORME citada) y cierre de este changeset por su tarea en el mismo changeset (canónico F22-L, eximido por ADR-050 §3 nombrado). | 1 | aplicado | `9fa822ee9b… → d6d29aa4e0…` |
| 382 | F22-Q-V8 F2-final: ancla de los eslabones de motor #377/#379/#380 (pruebas de cierre con batería CONFORME citada) y cierre de este changeset por su tarea en el mismo changeset (canónico F22-L, eximido por ADR-050 §3 nombrado). | 1 | aplicado | `d6d29aa4e0… → 570dcd6409…` |
| 383 | F22-Q-V8 F2-final: ancla de los eslabones de motor #377/#379/#380 (pruebas de cierre con batería CONFORME citada) y cierre de este changeset por su tarea en el mismo changeset (canónico F22-L, eximido por ADR-050 §3 nombrado). | 1 | aplicado | `570dcd6409… → 9bce184a0e…` |
| 384 | F22-Q-V8 F2-final: ancla de los eslabones de motor #377/#379/#380 (pruebas de cierre con batería CONFORME citada) y cierre de este changeset por su tarea en el mismo changeset (canónico F22-L, eximido por ADR-050 §3 nombrado). | 1 | aplicado | `9bce184a0e… → 0dd87628b8…` |
| 385 | F22-Q-V8 F2-final: ancla de los eslabones de motor #377/#379/#380 (pruebas de cierre con batería CONFORME citada) y cierre de este changeset por su tarea en el mismo changeset (canónico F22-L, eximido por ADR-050 §3 nombrado). | 1 | aplicado | `0dd87628b8… → 89cc1ebead…` |
| 386 | F22-Q-V8 F2-sello: ancla del eslabón [385] (prueba de cierre; batería CONFORME citada) y del propio changeset por su tarea (canónico F22-L, eximido por ADR-050 §3 nombrado). | 1 | aplicado | `89cc1ebead… → df71755093…` |
| 387 | ABORT tgd_amend: FOREIGN KEY constraint failed | 0 | abortado | `df71755093… → df71755093…` |
| 388 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `df71755093… → ade43708b3…` |
| 389 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `ade43708b3… → 106ca3d63f…` |
| 390 | F22-Q-V8 F3: ADR-064 — proyección 10→16. Las 6 vistas nuevas se derivan de la BD (labels nivel4/5, stores/processes, debts, patterns, flujo de puertas). Ley: frozenset VISTAS_CANONICAS + generadores en la MISMA enmienda (ADR-015(7)); biyección H01 16=16=16 exigible. Negativas RUTA_CANONICA_DRIFT demostradas. | 2 | aplicado | `106ca3d63f… → e21bb0199d…` |
| 391 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `e21bb0199d… → 1b044a4d50…` |
| 392 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `1b044a4d50… → 6129cb9f97…` |
| 393 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `6129cb9f97… → 76649aaa4c…` |
| 394 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `76649aaa4c… → f4f5c7af14…` |
| 395 | ABORT tgd_amend: UNIQUE constraint failed: criteria.code | 0 | abortado | `f4f5c7af14… → f4f5c7af14…` |
| 396 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `f4f5c7af14… → b024e16648…` |
| 397 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `b024e16648… → 30d6209f75…` |
| 398 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `30d6209f75… → 4dfb062c7e…` |
| 399 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `4dfb062c7e… → 0b5a95d1ce…` |
| 400 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `0b5a95d1ce… → 9cf1fc3df6…` |
| 401 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `9cf1fc3df6… → e44006645a…` |
| 402 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `e44006645a… → b93f04cc3e…` |
| 403 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `b93f04cc3e… → f7abe0db6d…` |
| 404 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `f7abe0db6d… → 4b93032a71…` |
| 405 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `4b93032a71… → 6d60361458…` |
| 406 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `6d60361458… → dec9f8d288…` |
| 407 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `dec9f8d288… → e726a7f777…` |
| 408 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `e726a7f777… → 2d3ad6b708…` |
| 409 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `2d3ad6b708… → 5231a77e62…` |
| 410 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `5231a77e62… → ce46616d81…` |
| 411 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `ce46616d81… → 52eefa6ffe…` |
| 412 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `52eefa6ffe… → 681c0b9197…` |
| 413 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `681c0b9197… → b7de3dd15a…` |
| 414 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `b7de3dd15a… → 47b61ea426…` |
| 415 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `47b61ea426… → c4f0d3940d…` |
| 416 | F22-Q-V8 F3-sync: CONTRACT_DRIFT medido en los dos módulos mutados (el del frozenset canónico y el generador de vistas; nombres en el bloque impacto, única zona permitida). Sincronización de contratos por la puerta con contract_sync en este mismo changeset; enmienda previa: ADR-064. | 1 | aplicado | `c4f0d3940d… → 653fc56c62…` |
| 417 | F22-Q-V8 F3: aristas para nodos de linaje huérfanos (H07): ADR-061→motor_v8 (afecta), ADR-061→padre_v8_datos (afecta), motor_v8→padre_t14_congelado (compara: delta). | 1 | aplicado | `653fc56c62… → 61ee7ff357…` |
| 418 | F22-Q-V8 F3-sello v0: ancla de 29 eslabón(es) de la escalera F3 ({pend[:6]}…) con la batería citada; sello auto-anclado (canónico F22-L, ADR-050 §3 nombrado). | 1 | aplicado | `61ee7ff357… → 2a6426748b…` |
| 419 | F22-Q-V8 F4: conectores activos. T-031/T-032: causa del sub-disparo medida — la tabla graph_derivations solo la escribe la absorción de dominios; ahora cada fase registra su derivación (esta: F4, nodos/aristas desde el índice). T-033: deliverables fila por paquete (los 4 de V7 + el que se sellará en F12 con OBS-1). T-035: cobertura de uso publicada (20/42 · 22 nunca usados). T-038: JEV/broker — decisión del Propietario DECLARADA como techo con ADR-065 (no se conectan por decisión propia del agente). | 3 | aplicado | `2a6426748b… → a1626c07d3…` |
| 420 | F22-Q-V8 F5: ADR-066 — las dos deudas de motor heredadas se cierran en el linaje de evolución: hash AST del árbitro (T-039: comentario no marca CONTRACT_DRIFT) y battery_proof ligado al estado (T-040: gsh == state_hash_before). Con criterios exigibles. | 2 | aplicado | `a1626c07d3… → b6a1a57b06…` |
| 421 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_amend.py excede límites: FILE_TOO_LARGE: 57394B > 57344B | 0 | abortado | `b6a1a57b06… → b6a1a57b06…` |
| 422 | F22-Q-V8 F5-sync: sincronización de contratos de los módulos mutados (el del hash AST y el enmendador con proof ligado). contract_sync en este mismo changeset; enmienda previa ADR-066. | 1 | aplicado | `b6a1a57b06… → 660651c913…` |
| 423 | F22-Q-V8 F5-sync: sincronización de contratos de los módulos mutados (el del hash AST y el enmendador con proof ligado). contract_sync en este mismo changeset; enmienda previa ADR-066. | 1 | aplicado | `660651c913… → c1af13fdaf…` |
| 424 | F22-Q-V8 F5-motor: hash AST del árbitro + battery_proof ligado al estado. Batería CONFORME citada; delta actualizado. | 2 | aplicado | `c1af13fdaf… → ffb9476423…` |
| 425 | ABORT tgd_amend: 'categoria' | 0 | abortado | `ffb9476423… → ffb9476423…` |
| 426 | ABORT tgd_amend: the JSON object must be str, bytes or bytearray, not dict | 0 | abortado | `ffb9476423… → ffb9476423…` |
| 427 | ABORT tgd_amend: 'id' | 0 | abortado | `ffb9476423… → ffb9476423…` |
| 428 | F22-Q-V8 F5-sello: PATTERN_DRIFT_STALE medido — 3 patrones citan el hash del módulo enmendador PREVIO a la enmienda T-040; se re-extraen con el hash vivo (ADR-027 §3 iii). Anclas de #420/#422/#423 con la batería F5 citada. | 2 | aplicado | `ffb9476423… → f65ff010da…` |
| 429 | F22-Q-V8 F5-fin: PATTERN_DRIFT_STALE del 4º patrón (EXPECTHASH-003) — re-extracción con el hash vivo del módulo enmendador (ADR-027 §3 iii) + revertir el microtest de la negativa F2 que quedó en el árbol (drift clandestino real, cazado por el gate: demostración viva). | 1 | aplicado | `f65ff010da… → 994d669b72…` |
| 430 | F22-Q-V8 F5-fin: PATTERN_DRIFT_STALE del 4º patrón (EXPECTHASH-003) — re-extracción con el hash vivo del módulo enmendador (ADR-027 §3 iii) + revertir el microtest de la negativa F2 que quedó en el árbol (drift clandestino real, cazado por el gate: demostración viva). | 1 | aplicado | `994d669b72… → 9e829711ae…` |
| 431 | F22-Q-V8 F4/F5 sello final: ancla de [429, 430] | 1 | aplicado | `9e829711ae… → be47f10c2c…` |
| 432 | F22-Q-V8 F5-fin: PATTERN_DRIFT_STALE del 4º patrón (EXPECTHASH-003) — re-extracción con el hash vivo del módulo enmendador (ADR-027 §3 iii) + revertir el microtest de la negativa F2 que quedó en el árbol (drift clandestino real, cazado por el gate: demostración viva). | 1 | aplicado | `be47f10c2c… → 546c4c59d6…` |
| 433 | F22-Q-V8 F4/F5 sello final: ancla de [432] | 1 | aplicado | `546c4c59d6… → 9e906b2cd6…` |
| 434 | F22-Q-V8 F4/F5 sello final: ancla de [431] | 1 | aplicado | `9e906b2cd6… → 7af5884c9a…` |
| 435 | F22-Q-V8 F4/F5 sello final: ancla de [433] | 1 | aplicado | `7af5884c9a… → 158daa1cf3…` |
| 436 | F22-Q-V8 F5-a2: ADVERSARIAL_DRIFT_CLANDESTINO medido — el microtest de la F11 difiere de su contrato firmado (c7d9840a… vs 066a667f…) heredado del linaje. Se declara el contrato vigente por la puerta con contract_sync (batería F5 citada como cubierta del estado del motor). | 1 | aplicado | `158daa1cf3… → dd71ef6b09…` |
| 437 | F22-Q-V8 F5-fin: PATTERN_DRIFT_STALE del 4º patrón (EXPECTHASH-003) — re-extracción con el hash vivo del módulo enmendador (ADR-027 §3 iii) + revertir el microtest de la negativa F2 que quedó en el árbol (drift clandestino real, cazado por el gate: demostración viva). | 1 | aplicado | `dd71ef6b09… → 1868952bb0…` |
| 438 | F22-Q-V8 F4/F5 sello final: ancla de [434, 436, 437] | 1 | aplicado | `1868952bb0… → 8ebd4a5d02…` |
| 439 | F22-Q-V8 F4/F5 sello final: ancla de [435] | 1 | aplicado | `8ebd4a5d02… → 5f489b37ac…` |
| 440 | F22-Q-V8 F4/F5 sello final: ancla de [438] | 1 | aplicado | `5f489b37ac… → 7ac70c177d…` |
| 441 | F22-Q-V8 F5-a2: ADVERSARIAL_DRIFT_CLANDESTINO medido — el microtest de la F11 difiere de su contrato firmado (c7d9840a… vs 066a667f…) heredado del linaje. Se declara el contrato vigente por la puerta con contract_sync (batería F5 citada como cubierta del estado del motor). | 1 | aplicado | `7ac70c177d… → 720e46db0e…` |
| 442 | F22-Q-V8 F5-fin: PATTERN_DRIFT_STALE del 4º patrón (EXPECTHASH-003) — re-extracción con el hash vivo del módulo enmendador (ADR-027 §3 iii) + revertir el microtest de la negativa F2 que quedó en el árbol (drift clandestino real, cazado por el gate: demostración viva). | 1 | aplicado | `720e46db0e… → aa21e0cff6…` |
| 443 | F22-Q-V8 F4/F5 sello final: ancla de [439, 441, 442] | 1 | aplicado | `aa21e0cff6… → 838342ddb3…` |
| 444 | F22-Q-V8 F4/F5 sello final: ancla de [440] | 1 | aplicado | `838342ddb3… → a7c4bb7dc5…` |
| 445 | F22-Q-V8 F4/F5 sello final: ancla de [443] | 1 | aplicado | `a7c4bb7dc5… → 8fac3410cc…` |
| 446 | F22-Q-V8 F5-a3: check adversarial alineado al hash AST (mismo mecanismo del contrato, ADR-066) | 1 | aplicado | `8fac3410cc… → cfde0cc048…` |
| 447 | F22-Q-V8 F5-a2: ADVERSARIAL_DRIFT_CLANDESTINO medido — el microtest de la F11 difiere de su contrato firmado (c7d9840a… vs 066a667f…) heredado del linaje. Se declara el contrato vigente por la puerta con contract_sync (batería F5 citada como cubierta del estado del motor). | 1 | aplicado | `cfde0cc048… → b1d0c5111e…` |
| 448 | F22-Q-V8 F5-fin: PATTERN_DRIFT_STALE del 4º patrón (EXPECTHASH-003) — re-extracción con el hash vivo del módulo enmendador (ADR-027 §3 iii) + revertir el microtest de la negativa F2 que quedó en el árbol (drift clandestino real, cazado por el gate: demostración viva). | 1 | aplicado | `b1d0c5111e… → a5a9244d1a…` |
| 449 | F22-Q-V8 F4/F5 sello final: ancla de [444, 446, 447, 448] | 1 | aplicado | `a5a9244d1a… → b3000ac8aa…` |
| 450 | F22-Q-V8 F4/F5 sello final: ancla de [445] | 1 | aplicado | `b3000ac8aa… → cb0044f113…` |
| 451 | F22-Q-V8 F4/F5 sello final: ancla de [449] | 1 | aplicado | `cb0044f113… → e22f79a93b…` |
| 452 | F22-Q-V8 F4/F5 convergencia: ancla de [450] | 1 | aplicado | `e22f79a93b… → 589ddece4a…` |
| 453 | F22-Q-V8 F11: la documentación es ley exigible. ADR-067 (los manuales viajan en el paquete y cada bloque de comando se ejecutó) con criterio; deliverables fila por zip (T-033); registro de la fase. | 3 | aplicado | `589ddece4a… → 79eaa420a5…` |
| 454 | ABORT tgd_amend: CHECK constraint failed: domain IN ('arquitectura','proceso','flujo de datos') | 0 | abortado | `79eaa420a5… → 79eaa420a5…` |
| 455 | ABORT tgd_amend: CHECK constraint failed: estado IN ('draft','accepted','superseded','retired') | 0 | abortado | `79eaa420a5… → 79eaa420a5…` |
| 456 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_view_progreso.py excede límites: HEADER_LINE_MISSING: sin línea de cabecera de conexiones | 0 | abortado | `79eaa420a5… → 79eaa420a5…` |
| 457 | F22-Q-V8.1 (Ejecutor): fundación de fase — enmienda de ley previa al código: ADR-068 frontera identidad/acceso (canon()/disco(): la identidad va a la BD siempre en POSIX, el acceso usa separador nativo; la clave primaria de contratos nace de la ruta relativa con separador del SO → en Windows inserta 43 + retira 43 = 86 defectos, GSH cambia sin cambiar código) con criterios CRIT-068-1/2/3; ADR-069 check 54 ANTI-HARDCODEO por AST (12 clases H1-H12 medidas en el código vivo: H1=1 ruta absoluta de la máquina de la IA en el módulo de diagnóstico, H3=3 flujos de clave con separador nativo en el escáner de contratos, H6=6 open() de texto sin encoding) con criterios CRIT-069-1..4; ADR-070 VISTA_PROGRESO de observación (vista nueva: función pura de la BD, re-deriva trayectoria/cobertura/ruido/automatización con ventana en toda métrica, se ejecuta en cada cierre y viaja en el paquete; resolución env→__file__→NO_VERIFICADO jamás ROJO por ruta de otro SO) con criterios CRIT-070-1..3. El contract_sync re-ancla el contrato del archivo nuevo de la vista (CONTRACT_DRIFT cazado por el gate al añadirlo — la ley funciona). task_upsert ancla T-V81-001..008 de V8.1. RI-8 intacto: la memoria consulta, nunca ejecuta. Sin SQL directo: solo la puerta del amend. | 7 | aplicado | `79eaa420a5… → 8eacf36c15…` |
| 458 | ABORT tgd_amend: TASK_CAMPOS_REQUERIDOS: id, fase y objetivo son obligatorios (la tarea se gobierna por contenido) | 0 | abortado | `8eacf36c15… → 8eacf36c15…` |
| 459 | F22-Q-V8.1 (Ejecutor): cierre de la fundación — ancla las tareas T-V81-001..005 al changeset #457 con evidencia verificable (TASKS_GOBERNANZA: 'completada' se demuestra, no se declara) y satisface GATE-PLAN (prueba de cierre de cada eslabón de la fase). Los hallazgos de evidencia ya están registrados en la sesión F1-SES-044 (Parte 0, T.11/T.12, batería test CS457, evidencia por tarea); esta spec ancla el eslabón de cierre. | 1 | aplicado | `8eacf36c15… → 0e0b6774b8…` |
| 460 | F22-Q-V8.1 (Ejecutor): cierre de fase — ancla la tarea de cierre al changeset #459 (GATE-PLAN: toda prueba de cierre es una tarea completada de la fase que ancla el eslabón). El changeset #457 queda anclado por T-V81-001..005 (spec 2f7de329…); este eslabón cierra el #459 con el razonamiento G0..G6 de F22QV81-CICLO7 y el veredicto CERTEZA-SIN-NULL. | 1 | aplicado | `0e0b6774b8… → 75a33152eb…` |
| 461 | F22-Q-V8.1 (Ejecutor): cierre — ancla las tareas que cierran los changesets 457/459/460 con la etiqueta de fase F22-Q-V8 exigida por el PATRON_FASE del gate (el regex trunca V8.1→V8; la tarea ancla con la fase derivada, no la literal). GATE-PLAN exige tarea de la MISMA fase derivada. | 1 | aplicado | `75a33152eb… → 2bdb261b2d…` |
| 462 | F22-Q-V8.1 (Ejecutor): cierre — ancla la tarea que cierra el changeset #461 (tareas de cierre 457/459/460 con la etiqueta de fase F22-Q-V8 exigida por el PATRON_FASE del gate). | 1 | aplicado | `2bdb261b2d… → 82fee5cde7…` |
| 463 | F22-Q-V8.1 (Ejecutor): cierre del eslabón final — ancla la tarea que cierra el changeset #462 (cierre del #461). El ciclo se cierra a sí mismo: cada cierre de eslabón queda anclado por la tarea del siguiente; el #462 es el último de esta fase de fundación. | 1 | aplicado | `82fee5cde7… → b189e82cc4…` |
| 464 | F22-Q-V8.1 (Ejecutor): cierre auto-anclado — la tarea de cierre ancla el changeset que ESTA MISMA spec crea (el patrón con el que V8 cerró su #453: la tarea vive en la TX que crea el eslabón). Con esto los eslabones 457..464 de la fundación quedan todos con prueba de cierre. | 1 | aplicado | `b189e82cc4… → 45eac6e2ab…` |
| 465 | F22-Q-V8.1 (Ejecutor): cierre del eslabón #463 — la tarea ancla el changeset #463 (cierre del #462) que quedó sin ancla porque su tarea hermana (#464) se auto-ancló al que ella misma creaba. Con este eslabón, todos los changesets 457..464 de la fundación quedan con prueba de cierre. | 1 | aplicado | `45eac6e2ab… → 1e2253f922…` |
| 466 | F22-Q-V8.1 (Ejecutor): cierre doble — (a) ancla el eslabón #465 rezagado, (b) auto-ancla el changeset que ESTA spec crea (patrón V8 #453: cerrado al nacer). Con esto los 81 eslabones de la fase quedan todos con prueba de cierre y el ciclo termina sin dejar rezagado. | 1 | aplicado | `1e2253f922… → f9a797f596…` |
| 467 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_validate.py excede límites: CONTRACT_FANOUT_EXCEEDED: 9 > 8 | 0 | abortado | `f9a797f596… → f9a797f596…` |
| 468 | F22-Q-V8.2 (Ejecutor): IMPLEMENTACIÓN de la ley ya aceptada (ADR-068/069/070 de V8.1) — la fase solo implementa, no crea enmiendas nuevas: (1) frontera canon()/disco() en el módulo común + la clave de contratos y la clave de vistas pasan por canon() (H3: en Windows inserta 43+43=86); (2) resolución del registro del hijo por env→__file__→raíz→NO_VERIFICADO (H1: la ruta de la máquina de desarrollo); (3) check 54 ANTI-HARDCODEO por AST con 12 clases medidas y 12 negativas armadas (batería f82 [CONFORME]) + whitelist declarada en el SSoT con motivo; (4) encoding utf-8 en los 6 open() de texto + newline en escritores; (5) veredicto=resultado por defecto en el diario (causa raíz de los null de V8.1); (6) placeholder de umbral formateado. La reubicación del observador a herramientas de auditoría y las 3 correcciones de medición van en la spec B de esta fase. | 4 | aplicado | `f9a797f596… → 28ab1bdc27…` |
| 469 | F22-Q-V8.2 (Ejecutor): cierre — ancla la tarea que cierra el changeset #468 (implementación: canon/disco + H1 + check 54 + H6). La fase del PATRON_FASE casa F22-Q-V8: la tarea ancla con esa etiqueta. | 1 | aplicado | `28ab1bdc27… → cc33037f21…` |
| 470 | F22-Q-V8.2 (Ejecutor): cierre — re-ancla el contrato del diario de auditoría tras el fix de causa raíz H-G (veredicto=resultado por defecto en el registro de hallazgos: la forma V8; la próxima sesión no producirá nulls) y ancla la tarea que cierra el changeset #469 (cierre del #468). El fix es del diario, no del core: entra por la puerta como contract_sync. | 2 | aplicado | `cc33037f21… → 026c2bc5dd…` |
| 471 | F22-Q-V8.2 (Ejecutor): cierre — ancla la tarea que cierra el changeset #469 (ancla del #468 que quedó rezagado cuando el #470 se auto-ancló por su propia tarea). Doble ancla: el rezagado + el que esta spec crea (patrón V8 #453, cerrado al nacer). | 1 | aplicado | `026c2bc5dd… → 8501286506…` |
| 472 | F22-Q-V8.2 (Ejecutor): tarea 4 del plan del auditor — reubicación del observador a las herramientas de auditoría (precedente #338/339, ancla ADR-053: el motor vuelve a 44 contratos, la vista de progreso vive fuera del core como el escáner de contexto y el sugeridor de patrones) + las 3 correcciones de medición de la auditoría H-C/H-D/H-E: ventana de trayectoria = la vía del gate (motivo + patrón de fase), tasa de ROJO del diario separada del ruido real (motivos duplicados + auto-anclajes), enum real de deudas (declarada/revisada, no 'abierta' que devolvía 0). La vista reubicada corre y su snapshot A==B determinista. Sin contract_sync: el motor NO cambia (solo se retira el contrato del archivo movido — event sourcing: la fila muere, la historia queda). | 2 | aplicado | `8501286506… → 0f74cf0851…` |
| 473 | F22-Q-V8.2 (Ejecutor): cierre final — (a) ancla el eslabón #471 rezagado, (b) auto-ancla el eslabón que esta spec crea. Con esto los eslabones 468-473 de V8.2 quedan todos con prueba de cierre y la fase termina VERDE 54/54. | 1 | aplicado | `0f74cf0851… → 636bb199c2…` |
| 474 | ABORT tgd_amend: CHECK constraint failed: severity IN ('bloqueante','advertencia') | 0 | abortado | `636bb199c2… → 636bb199c2…` |
| 475 | ABORT tgd_amend: FOREIGN KEY constraint failed | 0 | abortado | `636bb199c2… → 636bb199c2…` |
| 476 | F22-Q-V8.3 (Ejecutor): DE LA PORTABILIDAD PROBADA AL ECOSISTEMA QUE GUÍA. (1) Hito registrado: GSH idéntico Linux/Windows (636bb199…) — la frontera canon()/disco() resolvió la clase de los 86 contratos; PATRON_FASE ahora cuenta V8/V8.1/V8.2 por separado (N-5: la fusión daba 88). (2) HIJO-VERIFIED resuelto SIN env: el resolver sube desde __file__ por marcadores (ancestro con hijo_generado+LLAVES = paquete; 08_Hijo = taller) y lee el scoreboard legítimo del hijo (ok + fases.ataques 9/9) — jamás fabrica (T-005/T-006). (3) N-3: INTEGRIDAD-DECISION imprime UMBRAL_INTEGRIDAD=316 (el que ADR-050 declara). (4) N-4: OBS-1 rechaza sha256 placeholder (hex-64 real exigido) y los 3 deliverables re-registrados con sus sha256 reales. (5) N-6: la historia ENTRA a la ventana del check 54 y se cuenta como inventario exento (7 archivos; V8.2 daba 0 porque no la examinaba). (6) N-8: nid_mermaid() también en declaraciones de stores/procs — 0 nodos fantasma (nivel0: 4 declarados = 4 en aristas). (7) B-1 tgd_unificar_vistas.py (encoding strict, detección VISTAS_MOJIBAKE, exit 0/1/2) y B-2 tgd_cierre_sesion.py (C0..C7 con checkpoint reanudable, HALLAZGOS_NUEVOS y CANDIDATOS_V_NEXT) en 06_Herramientas_Auditor/ (precedente #338/339). Batería F83 [CONFORME]. | 3 | aplicado | `636bb199c2… → 260d380aba…` |
| 477 | F22-Q-V8.3 (Ejecutor): cierre — ancla la tarea que cierra el changeset #476 (implementación V8.3: hijo al lugar real del paquete, umbral 316, sha reales + anti-placeholder, fases separables, historia exenta contada, nid_mermaid completo, las dos funciones del ecosistema). Doble ancla: el eslabón #476 y el que esta spec crea. | 1 | aplicado | `260d380aba… → fd315fe5d9…` |
| 478 | F22-Q-V8.3 (Ejecutor): remediación N-5b — las tareas ancla de las fases V8.1/V8.2/V8.3 llevaban la fase fusionada 'F22-Q-V8' mientras el gate (PATRON_FASE con puntos desde esta fase) exige la fase EXACTA del changeset. Re-atribución fase_literal: cada tarea ancla pasa a la fase de su propio eslabón. La deuda histórica V5.2 (eslabones 343-369 sin ancla) queda DECLARADA como hallazgo T.11 de V8.3 (no amnistiada): su remedio requiere specs dedicadas por la fase del Propietario original. | 1 | aplicado | `fd315fe5d9… → d9acef1ad3…` |
| 479 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre fd315fe5d924… y el estado actual es d9acef1ad3b8… — re-redactar la enmienda | 0 | abortado | `d9acef1ad3… → d9acef1ad3…` |
| 480 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_amend.py excede límites: FILE_TOO_LARGE: 57572B > 57344B | 0 | abortado | `d9acef1ad3… → d9acef1ad3…` |
| 481 | F22-Q-V8.3: remediación N-5b (re-redactada sobre el estado vigente) — la op task_upsert ahora transiciona 'fase': 17 tareas ancla pasan de la fase fusionada 'F22-Q-V8' a la fase literal de su changeset (V8.1/V8.2/V8.3). El eslabón que esta spec crea se auto-ancla a la fase V8.3. | 2 | aplicado | `d9acef1ad3… → c8523bea66…` |
| 482 | ABORT tgd_amend: pattern_upsert: categoria 'cadena_estado' fuera de la taxonomía cerrada (ADR-018; la taxonomía solo crece por enmienda) | 0 | abortado | `c8523bea66… → c8523bea66…` |
| 483 | ABORT tgd_amend: 'ref_decision' | 0 | abortado | `c8523bea66… → c8523bea66…` |
| 484 | ABORT tgd_amend: the JSON object must be str, bytes or bytearray, not dict | 0 | abortado | `c8523bea66… → c8523bea66…` |
| 485 | ABORT tgd_amend: 'id' | 0 | abortado | `c8523bea66… → c8523bea66…` |
| 486 | F22-Q-V8.3: cierre final — (a) ancla el eslabón #481 (re-atribución N-5b: 17 tareas ancla a su fase literal; el regex con puntos del PATRON_FASE las exige así), (b) re-extrae los 3 patrones de forma (PAT-FORM-ABORT-002 · CHAIN-001 · DECRET-004) cuyo hash_codigo quedó STALE tras la mutación del amend (PATTERN_DRIFT_STALE, ADR-027 §3 iii), (c) auto-ancla el eslabón que esta spec crea. La deuda V5.2 (eslabones 343-369 sin ancla, sin Parte 0, sin T.11) queda DECLARADA en T.11 de V8.3 — su remedio es del Propietario original de esa fase (specs dedicadas), no amnistía. | 2 | aplicado | `c8523bea66… → 1319cc1879…` |
| 487 | F22-Q-V8.3: cierre — re-extracción de los 3 patrones de forma restantes (CHAIN/DECRET/EXPECTHASH) con el hash AST del módulo vivo (PATTERN_DRIFT_STALE, ADR-027 §3 iii) + ancla del eslabón #486. La deuda V5.2 queda declarada en T.11. | 2 | aplicado | `1319cc1879… → fd15993b9e…` |
| 488 | F22-Q-V8.3: remediación N-5b para la deuda V5.2 (declarada en F1-SES-057): las 26 tareas ancla de los eslabones V5.2 llevan fase fusionada 'F22-Q-V5'/'SIN-FASE'; se re-atribuyen a la fase literal de su changeset (F22-Q-V5.2). Mismo patrón aprobado por #481 (fase transicionable). El eslabón que esta spec crea se auto-ancla a V8.3. | 1 | aplicado | `fd15993b9e… → dba8b25e84…` |
| 489 | ABORT tgd_amend: CHECK constraint failed: domain IN ('arquitectura','proceso','flujo de datos') | 0 | abortado | `dba8b25e84… → dba8b25e84…` |
| 490 | F22-Q-V8.4 S2 T-030: .other/.log/.jsonl historia exenta como inventario (igual que 04_Evidencia) | 1 | aplicado | `dba8b25e84… → dba8b25e84…` |
| 491 | ABORT tgd_amend: CHECK constraint failed: domain IN ('arquitectura','proceso','flujo de datos') | 0 | abortado | `dba8b25e84… → dba8b25e84…` |
| 492 | ABORT tgd_amend: CHECK constraint failed: severity IN ('bloqueante','advertencia') | 0 | abortado | `dba8b25e84… → dba8b25e84…` |
| 493 | F22-Q-V8.4 S2 T-030: .other/.log/.jsonl historia exenta como inventario (igual que 04_Evidencia) | 1 | aplicado | `dba8b25e84… → dba8b25e84…` |
| 494 | ABORT tgd_amend: CHECK constraint failed: severity IN ('bloqueante','advertencia') | 0 | abortado | `dba8b25e84… → dba8b25e84…` |
| 495 | F22-Q-V8.4 S2: ley 9 etapas ADR-071 + 9 criterios fallables (batería LEY9 [CONFORME] 12/12) | 10 | aplicado | `dba8b25e84… → d815e88213…` |
| 496 | F22-Q-V8.4 S2 T-030: .other/.log/.jsonl historia exenta como inventario (igual que 04_Evidencia) | 1 | aplicado | `d815e88213… → d815e88213…` |
| 497 | F22-Q-V8.4: tareas de la fase ancladas a sus changesets (GATE-PLAN) | 1 | aplicado | `d815e88213… → d5b04b7d2a…` |
| 498 | ABORT tgd_amend: 'archivo' | 0 | abortado | `d5b04b7d2a… → d5b04b7d2a…` |
| 499 | F22-Q-V8.4 S2 Bloque E: catálogo de extractores stdlib declarado por capability_declare (json/md/csv) tras sandbox con positivas y negativas — estado probación | 2 | aplicado | `d5b04b7d2a… → e0be7ac72b…` |
| 500 | F22-Q-V8.4: anclaje de TODOS los eslabones de la fase (GATE-PLAN ii) | 1 | aplicado | `e0be7ac72b… → 34e1f74355…` |
| 501 | F22-Q-V8.4: ancla del changeset #500 al cierre (GATE-PLAN) | 1 | aplicado | `34e1f74355… → 614d1d9cd9…` |
| 502 | F22-Q-V8.4: ancla del changeset #500 al cierre (GATE-PLAN) | 1 | aplicado | `614d1d9cd9… → 614d1d9cd9…` |
| 503 | F22-Q-V8.4: ancla de los changesets del cierre (GATE-PLAN) | 1 | aplicado | `614d1d9cd9… → a9a52f537c…` |
| 504 | F22-Q-V8.4: ancla final de eslabones (GATE-PLAN) | 1 | aplicado | `a9a52f537c… → 9441260364…` |
| 505 | F22-Q-V8.4: ancla final de eslabones (GATE-PLAN) | 1 | aplicado | `9441260364… → 45529e5040…` |
| 506 | F22-Q-V8.4: ancla final de eslabones (GATE-PLAN) | 1 | aplicado | `45529e5040… → e6dcd4f84b…` |
| 507 | F22-Q-V8.4: ancla final de eslabones (GATE-PLAN) | 1 | aplicado | `e6dcd4f84b… → 7c03412e1d…` |
| 508 | F22-Q-V8.4: ancla final de eslabones (GATE-PLAN) | 1 | aplicado | `7c03412e1d… → a5abda076c…` |
| 509 | F22-Q-V8.4: cierre auto-anclado — ancla los eslabones [508] y el eslabón #509 que esta spec crea se auto-ancla (patrón V8 #453) | 1 | aplicado | `a5abda076c… → 9cac859b48…` |
| 510 | ABORT tgd_amend: GATE_TAREAS_FASE: tareas p1 de fases anteriores sin cerrar (F22QV84-T03 (F22-Q-V8.4)) — completarlas o saltarlas con declaración (F22-L, ADR-039) | 0 | abortado | `9cac859b48… → 9cac859b48…` |
| 511 | F22-Q-V8.5 r2 T-01b: cierre de F22QV84-T03 — capabilities stdlib json/md/csv contratadas en canary por #499 (251/251 + 3 negativas) + 4 checks de tarjeta nuevos anclados a ADR-072 | 4 | aplicado | `9cac859b48… → 0f4640a6c7…` |
| 512 | F22-Q-V8.5 r2 T-02/T-09: ancla AGENTS_NUCLEO_ANCLA (invariante con 9a prohibicion) en ssot_meta + tarjeta partida en 3 bloques + herramienta tgd_agents_card.py (genera/verifica) | 2 | aplicado | `0f4640a6c7… → 0e47c41989…` |
| 513 | F22-Q-V8.5 r2 T-10: retiro por event sourcing de los 6 residuos del panorama (spec_panorama*.json, battery_v5_panorama.log en kit_dominios/ y 08_Hijo) — ancla de motivo en el diario | 1 | aplicado | `0e47c41989… → 383c01ee33…` |
| 514 | F22-Q-V8.5 r2 T-11/T-12: MAPA_PROYECTO.json (clasificacion de raiz con check que lee cada load-bearing) + LEEME_V8_4.md e INFORME_V8_4.pdf en raiz — 0 sin clasificar | 1 | aplicado | `383c01ee33… → 91cdecf0a5…` |
| 515 | F22-Q-V8.5 r2 T-13: Parte 0 + T.11/T.12 de la fase en audit_findings + ancla de cierre del eslabon #511 + razonamiento G0-G6 del ciclo (CICLO-7-PUERTAS) | 1 | aplicado | `91cdecf0a5… → c6a0a64830…` |
| 516 | F22-Q-V8.5 r2 T-13b: ancla de cierre del eslabon #511 (cierre tardio de F22QV85R2-T01) — la puerta exigió el ancla tras el abort #510 leído como spec | 1 | aplicado | `c6a0a64830… → e732501b60…` |
| 517 | F22-Q-V8.5 r2 T-13c: renombrar la tarea F22QV85R2-T01 a la fase canonica F22-Q-V8.5 (la etiqueta -r2 creo una fase fantasma en la ventana CICLO-7) + ancla de cierre de #515 | 1 | aplicado | `e732501b60… → a2c3a47fa6…` |
| 518 | F22-Q-V8.5 r2 T-13d: anclas de cierre de #516 y #517 (cierre tardio de las specs de anclaje) — cierra el GATE-PLAN de la fase | 1 | aplicado | `a2c3a47fa6… → 30d94e33d4…` |
| 519 | F22-Q-V8.5 r2 T-13e: anclas de cierre de #516 y #517 — cierre auto-anclado (patron V8 #453): el eslabon #519 que esta spec crea se auto-ancla | 1 | aplicado | `30d94e33d4… → c585cabe9d…` |
| 520 | F22-Q-V8.5 r3: enmienda ADR-072 criterio C5 — la prueba de subida es recibo externo verificable (no campo del agente); sin recibo = NO_VERIFICADO jamas VERDE; campo subida autorreferencial = ROJO ENTREGA_AUTOCERTIFICADA (ADR-050 §3) | 2 | aplicado | `c585cabe9d… → 433c539163…` |
| 521 | F22-Q-V8.5 r3: re-ancla del bloque invariante (9a prohibicion corregida: entrega = recibo externo verificable; sin recibo = NO_VERIFICADO; campo del agente = ROJO AUTOCERTIFICADA) — la ley cambia solo por enmienda | 2 | aplicado | `433c539163… → c5e8ed8dfe…` |

Contadores al render: changesets **521** · defect_log **48552** · views **16** · changeset_outcome **439** (recalculados en tiempo real; las corridas de aceptación posteriores añaden filas al diario del juez, que está fuera del hash de estado).

---

# Archivo: 03_Documentacion_Vistas/mermaid/er_ssot.mmd

%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
erDiagram
  audit_findings {
    string finding_id PK
    string session_id
    int fase
    string tipo
    string objetivo
    string hipotesis
    string comando
    string salida_hash
    string resultado
    string antes
    string despues
    string veredicto
  }
  audit_reasoning {
    int razon_id PK
    string finding_id
    int paso
    string tipo_paso
    string contenido
    string referencia
  }
  audit_sessions {
    string session_id PK
    int fase
    string rol_emisor
    string agente_id
    string ts_inicio
    string ts_fin
    string alcance
    string veredicto
    string gsh_al_cierre
  }
  broker_events {
    int id PK
    string ts
    string agente_id
    string herramienta
    string comando
    string resultado
    string code
    string detalle
    string token_hash
    int ttl_s
    string snapshot_ruta
    string latencia_ms
    string version_motor
    string actor_tipo
    string rol
    int pasada
    int id_padre
  }
  changeset_outcome {
    int id PK
    int changeset_id
    string proyecto_id
    int memoria_generacion
    int n_ops
    int n_usos
    string veredicto_final
    string version_motor
    string ts
  }
  changeset_spec {
    int changeset_id PK
    string spec_sha256
    string spec_json
    string ts
  }
  changesets {
    int id PK
    string ts
    string motivo
    string state_hash_before
    string state_hash_after
    int cambios
    string estado
    string agente_id
  }
  contracts {
    string ruta_archivo PK
    int limite_tamano
    int limite_exports
    int limite_fanout
    string simbolos
    string conexiones
    string refs_nivel1
    int version
    string hash_codigo
    string generador
    string ts_sincronizado
  }
  criteria {
    string code PK
    string decision_id
    string criterion
    string severity
    string cotejo
  }
  debts {
    string id PK
    string hallazgo
    string categoria
    string motivo
    string fecha
    string plazo
    string estado
  }
  decisions {
    string id PK
    string domain
    string title
    string estado
    string fecha
    string decision_txt
    string nota_enmienda
    string supersedes
    string replaced_by
    string proponente_id
    string evaluador_id
  }
  defect_log {
    int id PK
    string ts
    string fallo_id
    string code
    string detalle
    string estado
  }
  deliverables {
    int id PK
    string nombre
    string sha256
    string gsh
    int changeset_id
    string ts
  }
  dependencies {
    string origen PK
    string destino PK
    string tipo_arista PK
    string estado
    string motivo
  }
  domain_bindings {
    string clave PK
    string valor
    string tipo_valor
    string descripcion
    string ref_decision
    string estado
  }
  domain_literals {
    string literal PK
    string fuente
  }
  elements {
    string id PK
    string formato_dominio
    string regla
    string ref_decision
    string estado
  }
  entities {
    string id PK
    string kind
    string name
    string descripcion
    string hash_identidad
    string ref_decision
  }
  figure_labels {
    int id PK
    int nivel
    string etiqueta
    string origen
    string destino
    string estado
    string motivo
  }
  flows {
    int id PK
    int nivel
    string etiqueta
    string composicion
    string origen
    string destino
    string estado
    string motivo
  }
  graph_derivations {
    int id PK
    int changeset_id
    string regla
    int nodos
    int aristas
    string detalle
    string ts
  }
  impact_analyses {
    int id PK
    int changeset_id
    string rol
    string nodo
    string via
    string ts
  }
  jev_evaluations {
    int id PK
    string ts
    string agente_id
    string spec_sha256
    string veredicto
    string score
    string banda
    string modelo
    string estado_jev
    string detalle
    string latencia_ms
    string version_motor
    string evaluado_id
  }
  pattern_absorptions {
    int id PK
    string absorcion_id
    string proyecto_origen_id
    int changeset_absorcion
    string estado
    int patrones_heredados
    int patrones_aceptados
    int patrones_rechazados
    int ops_dominio_verificadas
    int changeset_cierre
  }
  pattern_proposals {
    int id PK
    string proposal
    string estado
    int changeset_origen
    string motivo_rechazo
    string scope
    string proyecto_id
  }
  preflight_rejects {
    int id PK
    string ts
    string agente_id
    string code
    string detalle
    string origen
    string ruta_spec
    string spec_original
    string spec_sha256
    string latencia_ms
    string version_motor
  }
  processes {
    string id PK
    string parent_id
    int level
    string name
    string description
    string rol
  }
  ssot_meta {
    string key PK
    string value
  }
  store_records {
    string store_id PK
    string registro PK
    string composicion
  }
  store_writers {
    string store_id PK
    string writer PK
    string registro PK
    string motivo
  }
  stores {
    string id PK
    string name
    string writer
    string tech
    string description
  }
  system_pattern_usage {
    int id PK
    string patron_id
    int changeset_id
    string proyecto_id
    int memoria_generacion
    int n_ops
    string veredicto_final
    string version_motor
    string ultimo_uso
    string estado
    string created_at
    string updated_at
  }
  system_patterns {
    int id PK
    string categoria
    string tipo
    string disparador
    string antipatron
    string solucion
    string origen
    string confianza
    int frecuencia
    string estado
    string patron_id
    string severidad
    string fuente_verificada
    string pattern_type
    string operation_type
    string canonical_shape
    string semantic_rules
    string hash_codigo
    int success_count
    int first_seen_cs
    int last_success_cs
    string scope
    string proyecto_id
    int requiere_revalidacion
  }
  tasks {
    string id PK
    string fase
    string objetivo
    string estado
    int prioridad
    int changeset_id
    string criterio_completitud
    string evidencia
    string motivo_salto
    string reservada_a
  }
  views {
    int id PK
    string ruta
    string sha256
    string ts
  }

  audit_sessions ||--o{ audit_findings : "session_id -> session_id"
  audit_findings ||--o{ audit_reasoning : "finding_id -> finding_id"
  broker_events ||--o{ broker_events : "id_padre -> id"
  changesets ||--o{ changeset_spec : "changeset_id -> id"
  decisions ||--o{ criteria : "decision_id -> id"
  decisions ||--o{ domain_bindings : "ref_decision -> id"
  decisions ||--o{ elements : "ref_decision -> id"
  decisions ||--o{ entities : "ref_decision -> id"
  processes ||--o{ processes : "parent_id -> id"
  stores ||--o{ store_records : "store_id -> id"
  stores ||--o{ store_writers : "store_id -> id"
  processes ||--o{ stores : "writer -> id"

---

# Archivo: 03_Documentacion_Vistas/mermaid/flujo_puerta.mmd

%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart TB
%% Flujo de la puerta G0→G6 (V8 ADR-064)
    G0["G0 medir"]
    G1["G1 sandbox2"]
    G2["G2 plan"]
    G3["G3 puerta"]
    G4["G4 revision"]
    G5["G5 correccion"]
    G6["G6 certeza"]
    G0 --> G1
    G1 --> G2
    G2 --> G3
    G3 --> G4
    G4 --> G5
    G5 --> G6
    T["tareas V8: 148 · razonamientos: 100"]
    G6 --> T

---

# Archivo: 03_Documentacion_Vistas/mermaid/mapa_capacidades.mmd

%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart LR
%% Mapa de capacidades (V8 ADR-064)
    subgraph 1["1"]
        P_BODEGA["P-BODEGA"]
        P_CAJA["P-CAJA"]
        P1["P1"]
        P2["P2"]
        P3["P3"]
        P4["P4"]
        P5["P5"]
        P6["P6"]
        P7["P7"]
        P8["P8"]
        P9["P9"]
        p_modulos["p_modulos"]
        p_multimedia_usb_fuentes["p_multimedia_usb_fuentes"]
    end
    subgraph 2["2"]
        P2_1["P2.1"]
        P2_2["P2.2"]
        P2_3["P2.3"]
        P6_1["P6.1"]
        P6_2["P6.2"]
        P6_3["P6.3"]
    end
    subgraph 3["3"]
        P4_1["P4.1"]
        P4_2["P4.2"]
        P4_3["P4.3"]
    end
    subgraph P_BODEGA["P-BODEGA"]
        D_STOCK["D-STOCK"]
    end
    subgraph P_CAJA["P-CAJA"]
        D_VENTAS["D-VENTAS"]
    end
    subgraph P1["P1"]
        D1["D1"]
    end
    subgraph P2["P2"]
        D2["D2"]
    end
    subgraph P2_3["P2.3"]
        D9["D9"]
    end
    subgraph P3["P3"]
        D3["D3"]
        D7["D7"]
    end
    subgraph P4["P4"]
        D4["D4"]
    end
    subgraph P4_1["P4.1"]
        D4_C1["D4/C1"]
    end
    subgraph P4_2["P4.2"]
        D4_C2["D4/C2"]
        D4_C3["D4/C3"]
    end
    subgraph P5["P5"]
        D5["D5"]
        D8["D8"]
    end
    subgraph P6_3["P6.3"]
        D6["D6"]
    end
    subgraph p_modulos["p_modulos"]
        d_modulos["d_modulos"]
    end
    subgraph p_multimedia_usb_fuentes["p_multimedia_usb_fuentes"]
        d_multimedia_usb_fuentes["d_multimedia_usb_fuentes"]
    end

---

# Archivo: 03_Documentacion_Vistas/mermaid/mapa_deudas.mmd

%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart TB
%% Mapa de deudas (V8 ADR-064)
    D("deudas — 45 totales")
    amnistia_de_tokens_revisada["amnistia_de_tokens · revisada: 1"]
    D --> amnistia_de_tokens_revisada
    cadena_estado_cerrada["cadena_estado · cerrada: 1"]
    D --> cadena_estado_cerrada
    calidad_declarada["calidad · declarada: 1"]
    D --> calidad_declarada
    cobertura_grafo_impacto_declarada["cobertura_grafo_impacto · declarada: 1"]
    D --> cobertura_grafo_impacto_declarada
    cobertura_gsh_declarada["cobertura_gsh · declarada: 1"]
    D --> cobertura_gsh_declarada
    criptografia_declarativa_revisada["criptografia_declarativa · revisada: 2"]
    D --> criptografia_declarativa_revisada
    cronologia_proceso_cerrada["cronologia_proceso · cerrada: 1"]
    D --> cronologia_proceso_cerrada
    custodia_durable_declarada["custodia_durable · declarada: 2"]
    D --> custodia_durable_declarada
    desincronizacion_publicaciones_cerrada["desincronizacion_publicaciones · cerrada: 1"]
    D --> desincronizacion_publicaciones_cerrada
    diario_auditoria_cerrada["diario_auditoria · cerrada: 1"]
    D --> diario_auditoria_cerrada
    diario_juez_por_diseno_declarada["diario_juez_por_diseno · declarada: 1"]
    D --> diario_juez_por_diseno_declarada
    diario_residual_revisada["diario_residual · revisada: 1"]
    D --> diario_residual_revisada
    diario_sin_cuotas_declarada["diario_sin_cuotas · declarada: 1"]
    D --> diario_sin_cuotas_declarada
    diario_sin_cuotas_revisada["diario_sin_cuotas · revisada: 1"]
    D --> diario_sin_cuotas_revisada
    errata_documental_cerrada["errata_documental · cerrada: 2"]
    D --> errata_documental_cerrada
    escritores_no_declarados_cerrada["escritores_no_declarados · cerrada: 1"]
    D --> escritores_no_declarados_cerrada
    escritura_gobernada_cerrada["escritura_gobernada · cerrada: 1"]
    D --> escritura_gobernada_cerrada
    evidencia_anclada_cerrada["evidencia_anclada · cerrada: 1"]
    D --> evidencia_anclada_cerrada
    evidencia_viva_cerrada["evidencia_viva · cerrada: 1"]
    D --> evidencia_viva_cerrada
    evidencia_viva_revisada["evidencia_viva · revisada: 1"]
    D --> evidencia_viva_revisada
    fanout_de_proceso_declarada["fanout_de_proceso · declarada: 1"]
    D --> fanout_de_proceso_declarada
    hueco_forense_revisada["hueco_forense · revisada: 1"]
    D --> hueco_forense_revisada
    identidad_de_operador_declarada["identidad_de_operador · declarada: 1"]
    D --> identidad_de_operador_declarada
    identidad_de_operador_revisada["identidad_de_operador · revisada: 2"]
    D --> identidad_de_operador_revisada
    inconsistencia_pared_puerta_declarada["inconsistencia_pared_puerta · declarada: 1"]
    D --> inconsistencia_pared_puerta_declarada
    ley_motor_declarada["ley_motor · declarada: 2"]
    D --> ley_motor_declarada
    mantenimiento_patrones_declarada["mantenimiento_patrones · declarada: 3"]
    D --> mantenimiento_patrones_declarada
    nucleo_limpio_cerrada["nucleo_limpio · cerrada: 1"]
    D --> nucleo_limpio_cerrada
    nucleo_limpio_revisada["nucleo_limpio · revisada: 2"]
    D --> nucleo_limpio_revisada
    observabilidad_declarada["observabilidad · declarada: 2"]
    D --> observabilidad_declarada
    operaciones_muertas_cerrada["operaciones_muertas · cerrada: 1"]
    D --> operaciones_muertas_cerrada
    reproducibilidad_prevuelo_cerrada["reproducibilidad_prevuelo · cerrada: 1"]
    D --> reproducibilidad_prevuelo_cerrada
    seguridad_perimetro_cerrada["seguridad_perimetro · cerrada: 1"]
    D --> seguridad_perimetro_cerrada
    techo_contrato_declarada["techo_contrato · declarada: 1"]
    D --> techo_contrato_declarada
    techo_f13_cerrada["techo_f13 · cerrada: 1"]
    D --> techo_f13_cerrada
    telemetria_patrones_declarada["telemetria_patrones · declarada: 1"]
    D --> telemetria_patrones_declarada

---

# Archivo: 03_Documentacion_Vistas/mermaid/mapa_patrones.mmd

%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart TB
%% Mapa de patrones (V8 ADR-064)
    P("system_patterns — 42")
    pat_active["active: 42"]
    P --> pat_active

---

# Archivo: 03_Documentacion_Vistas/mermaid/nivel0.mmd

%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart TB
    D_STOCK[("Registro de granos y stock")]
    D_VENTAS[("Registro de tickets de venta")]
    E1(["Cliente"])
    E2(["Propietario"])
    E3(["Autoridad externa"])
    E4(["Ecosistema técnico"])
    P_BODEGA["Inventario (bodega)"]
    P_CAJA["Ventas (caja)"]
    TGD(["TGD (el taller)"])

    TGD -->|"actas · reportes de conflicto · deudas y waivers"| E2
    P_BODEGA -->|"actualizacion de stock"| D_STOCK
    E3 -->|"ancla con frescura"| TGD
    E4 -->|"artefactos capturados con hash"| TGD
    P_CAJA -->|"cobro del ticket"| D_VENTAS
    TGD -->|"contratos y grafo vía adaptadores"| E4
    TGD -->|"código + documentación deterministas"| E1
    E2 -->|"decisiones firmadas · enmiendas aprobadas"| TGD
    TGD -->|"raíz Merkle a anclar"| E3
    TGD -->|"rechazo con motivo exacto"| E1
    E1 -->|"requerimientos validados"| TGD

    classDef proc fill:#EFF6FF,stroke:#3B82F6,stroke-width:1.5px
    classDef store fill:#F0FDF4,stroke:#10B981,stroke-width:1.5px
    classDef ent fill:#FFF7ED,stroke:#F59E0B,stroke-width:1.5px
    class P_BODEGA,P_CAJA,TGD proc;
    class D_STOCK,D_VENTAS store;
    class E1,E2,E3,E4 ent;

---

# Archivo: 03_Documentacion_Vistas/mermaid/nivel1.mmd

%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart TB
    D1[("Tríada documental")]
    D2[("Requerimientos canónicos y matriz de cobertura")]
    D3[("Almacén de contratos")]
    D4[("Cachés de contexto (C1 tabla · C2 herramientas · C3 testeo)")]
    D5[("Evidencia append-only (JSONL · Merkle)")]
    D6[("Registro de veredictos y deudas")]
    D7[("Grafo de impacto (nodos · aristas tipadas)")]
    D8[("Índice SQLite de la evidencia (WAL · Repository)")]
    E1(["Cliente"])
    E2(["Propietario"])
    E3(["Autoridad externa"])
    P1["Gobierno documental"]
    P2["Motor de compatibilidad"]
    P3["Contratos y sincronización"]
    P4["Flujo de subagentes"]
    P5["Evidencia y anclaje"]
    P6["Gate determinista"]
    P7["Publicación y acta"]
    P8["Juez independiente"]
    P9["Generador de README"]

    P2 -->|"RC + conflictos"| D2
    D2 -->|"RC cubiertos o cubribles"| P1
    P7 -->|"acta + README"| E2
    P8 -->|"acta firmada por el juez"| D6
    P6 -->|"acta sin firmar"| P8
    E3 -->|"ancla con frescura"| P5
    D1 -->|"autorizan"| P3
    P4 -->|"cambios de código + contexto"| P6
    P4 -->|"claims + artefactos"| P5
    P5 -->|"claims al acta"| P7
    D8 -->|"consulta del índice"| P6
    D4 -->|"contexto del predecesor"| P4
    D3 -->|"contrato vigente"| P4
    P3 -->|"contratos nuevos o sincronizados"| D3
    D1 -->|"criterios a cotejar"| P6
    D6 -->|"deudas"| P7
    E1 -->|"docs externos"| P2
    P1 -->|"enmiendas → documentos vigentes"| D1
    P7 -->|"entrega"| E1
    P3 -->|"estructura al grafo"| D7
    P5 -->|"evidencia firmada"| D5
    D7 -->|"grafo sincronizado"| P4
    P5 -->|"hashes a indexar"| D8
    D7 -->|"impacto a invalidar"| P4
    P6 -->|"notificación de pausa"| E2
    P5 -->|"raíz a anclar"| E3
    P9 -->|"readme_regenerado → acta"| P7
    P2 -->|"reportes de conflicto"| E2
    E2 -->|"resolución firmada"| P2
    D5 -->|"respaldo"| P6
    D3 -->|"símbolos y características"| P9
    P6 -->|"veredicto VERDE·ROJO·PAUSA"| D6

    classDef proc fill:#EFF6FF,stroke:#3B82F6,stroke-width:1.5px
    classDef store fill:#F0FDF4,stroke:#10B981,stroke-width:1.5px
    classDef ent fill:#FFF7ED,stroke:#F59E0B,stroke-width:1.5px
    class P1,P2,P3,P4,P5,P6,P7,P8,P9 proc;
    class D1,D2,D3,D4,D5,D6,D7,D8 store;
    class E1,E2,E3 ent;

---

# Archivo: 03_Documentacion_Vistas/mermaid/nivel2.mmd

%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart TB
    D1[("Tríada documental")]
    D2[("Requerimientos canónicos y matriz de cobertura")]
    D3[("Almacén de contratos")]
    D5[("Evidencia append-only (JSONL · Merkle)")]
    D6[("Registro de veredictos y deudas")]
    D9[("Cola de revisión humana")]
    E1(["Cliente"])
    E2(["Propietario"])
    P1["Gobierno documental"]
    P2_1["Extracción"]
    P2_2["Canonización"]
    P2_3["Cruce de cobertura"]
    P4["Flujo de subagentes"]
    P6_1["Cotejo"]
    P6_2["Veredicto"]
    P6_3["Registro"]
    P8["Juez independiente"]

    P6_2 -->|"PAUSA: enmienda primero"| P1
    E1 -->|"PDF · normativa · política"| P2_1
    P2_3 -->|"RC a enmendar"| P1
    P2_2 -->|"RC obligatoriedad"| P2_3
    P8 -->|"acta firmada por el juez"| D6
    P6_3 -->|"acta sin firmar"| P8
    D9 -->|"cola humana"| E2
    P2_3 -->|"conflictos + opciones"| D9
    D3 -->|"contratos"| P6_1
    D3 -->|"contratos"| P2_3
    D1 -->|"criterios vigentes"| P6_1
    D1 -->|"decisiones vigentes"| P2_3
    P6_1 -->|"defectos con código"| P6_2
    D6 -->|"deudas + waivers"| P6_3
    P4 -->|"diff del ciclo"| P6_1
    P6_2 -->|"enmienda pendiente"| P1
    P2_3 -->|"matriz cubierto·cubrible·conflicto"| D2
    P6_2 -->|"notificación de pausa"| E2
    P2_1 -->|"reglas extraídas"| P2_2
    D9 -->|"resolución aplicada"| P2_3
    E2 -->|"resolución firmada"| D9
    D5 -->|"respaldo de claims"| P6_1
    P6_2 -->|"veredicto"| P6_3
    P6_3 -->|"veredicto VERDE·ROJO·PAUSA"| D6

    classDef proc fill:#EFF6FF,stroke:#3B82F6,stroke-width:1.5px
    classDef store fill:#F0FDF4,stroke:#10B981,stroke-width:1.5px
    classDef ent fill:#FFF7ED,stroke:#F59E0B,stroke-width:1.5px
    class P1,P2_1,P2_2,P2_3,P4,P6_1,P6_2,P6_3,P8 proc;
    class D1,D2,D3,D5,D6,D9 store;
    class E1,E2 ent;

---

# Archivo: 03_Documentacion_Vistas/mermaid/nivel3.mmd

%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart TB
    C1[("C1 — tabla de contexto")]
    C2[("C2 — caché de herramientas")]
    C3[("C3 — caché de testeo")]
    P4_1["Constructor (Arquitecto)"]
    P4_2["Constructor ejecutor"]
    P4_3["Revisor adversarial"]
    P5["Evidencia y anclaje"]
    P6["Gate determinista"]
    P6_1["Cotejo"]
    d_modulos[("modulos")]
    d_multimedia_usb_fuentes[("fuentes_multimedia_usb")]
    entrada_del_ciclo(["entrada del ciclo"])
    p_modulos["modulos"]
    p_multimedia_usb_fuentes["fuentes_multimedia_usb"]

    p_multimedia_usb_fuentes -->|"F-MULTIMEDIA_USB-FUENTES"| d_multimedia_usb_fuentes
    p_modulos -->|"F-MULTIMEDIA_USB-modulos"| d_modulos
    P4_1 -->|"búsquedas + consulta exacta"| C1
    P4_2 -->|"cambios de código"| P6
    P4_3 -->|"claims + artefactos"| P5
    entrada_del_ciclo -->|"consigna"| P4_1
    C1 -->|"contexto absorbido"| P4_2
    P4_2 -->|"diagnósticos nuevos"| C2
    P4_2 -->|"diseño del test"| P4_3
    P4_3 -->|"objeciones + disenso"| P6_1
    C2 -->|"qué ya corrió"| P4_1
    P4_2 -->|"registra impacto del test"| C3
    C3 -->|"selección de qué re-ejecutar"| P4_2
    P6 -->|"veredicto del turno"| P4_1

    classDef proc fill:#EFF6FF,stroke:#3B82F6,stroke-width:1.5px
    classDef store fill:#F0FDF4,stroke:#10B981,stroke-width:1.5px
    classDef ent fill:#FFF7ED,stroke:#F59E0B,stroke-width:1.5px
    class P4_1,P4_2,P4_3,P5,P6,P6_1,p_modulos,p_multimedia_usb_fuentes proc;
    class C1,C2,C3,d_modulos,d_multimedia_usb_fuentes store;
    class entrada_del_ciclo ent;

---

# Archivo: 03_Documentacion_Vistas/mermaid/nivel4_gobernanza.mmd

%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart TB
%% Gobernanza — nivel 4 (V8 ADR-064)

---

# Archivo: 03_Documentacion_Vistas/mermaid/nivel5_linaje.mmd

%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart TB
%% Linaje — nivel 5 (V8 ADR-064)

---
