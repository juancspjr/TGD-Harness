# TGD_ESTADO_CAPACIDADES.md — estado epistémico por capacidad

Generado por `01_Motor_SSoT/tgd_generate_estado.py` (función pura de la base y
del manifiesto vigente; ADR-028 — régimen SOLICITADA). La asignación de CLASE es
código versionado bajo contrato; los hechos citados son consultas vivas. Este
archivo vive fuera del conjunto anclado del manifiesto (no es publicación).

## Anclas de esta generación (B.5)

- **GSH del estado documentado**: `8045cbdc33083c09879f59eefe16029aaa2f5d292eb3e67cb1b7323eee193c3b`
- **firma HMAC del manifiesto vigente**: `6d8db5449856954f978a2cee93dd41b0412eeb774a1c8358d823de7ae2bcca13`
- **changeset máximo**: #2604 · **fecha del estado** (ts de ese changeset, derivada de la base): 2026-12-13 04:11:08
- **digest de esta generación**: `91313fb71ff7561cfacc60cb1bf87d2ce0ff9bdb664d5dcab2252d89243a27c6`

Si el GSH de arriba difiere del GSH vigente (SELECT value FROM ssot_meta WHERE
key='GLOBAL_STATE_HASH'), este documento está STALE: regenerarlo con el comando
y auditar el diff con el criterio F18-REGIMEN (abajo).

## Cómo leer (B.1-B.3)

- Clases cerradas (una por capacidad, sin solapamiento): CONSTRUIDO · NO CONSTRUIDO · MITIGADO · ABIERTO · DEUDA DECLARADA. Ante duda: ABIERTO.
- **HACE** (probado con comando): lo citado con «cotejo:» y reproducible.
- **DICE** (diseño, no probado aquí): lo declarado como pendiente de evidencia.
- **NO HACE** (límite duro): ver la sección final «Lo que el sistema NO es».
- **MITIGADO ≠ cerrado**: mitigado declara qué vector sigue abierto.

- clases usadas en esta generación: ABIERTO, CONSTRUIDO, DEUDA DECLARADA, MITIGADO
- capacidades documentadas: 19

## Resumen

| id | capacidad | clase | digest fuente |
|---|---|---|---|
| CAP-PUERTA | Puerta de enmienda (SSoT tipado) | CONSTRUIDO | `904c20f3d3aca7a0…` |
| CAP-PREFLIGHT | Carril A · pared de preflight (R1-R10) | CONSTRUIDO | `ddc23fd4b4dbfd8d…` |
| CAP-BROKER | Carril B · bóker de herramientas declaradas | CONSTRUIDO | `1fbc6c77449cce16…` |
| CAP-AUDITORIA | Carril C · auditoría nativa (38 checks + diario) | CONSTRUIDO | `ac7187aa9a138180…` |
| CAP-FORMAS | Carril D · registro de formas canónicas (ADR-027) | CONSTRUIDO | `3c1caa77e3d4c4c4…` |
| CAP-MEMORIA | Memoria evolutiva (bóveda + núcleo hijo) | CONSTRUIDO | `a790d782c85499bd…` |
| CAP-SANDBOX2 | Sandbox² (certificado de convergencia A==B) | CONSTRUIDO | `a3fc6ea9d2b94869…` |
| CAP-CANAL-EXTERNO | Canal externo de verificación | CONSTRUIDO | `7f07b1b64c8a131f…` |
| CRIPTO-OPERADOR | Criptografía de operador (⑤b) | MITIGADO | `ff60844894e56b2e…` |
| IDENTIDAD-OPERADOR | Identidad de agente (AT-06) | ABIERTO | `485308eac4b7637e…` |
| AMNISTIA-TOKENS | Amnistía de tokens del diccionario (H11) | DEUDA DECLARADA | `774a01e605b6100c…` |
| TECHO-52KIB | Techo de tamaño de archivo del motor (52 KiB) | CONSTRUIDO | `d913b3c5298e4faa…` |
| CAP-JEV | JEV · enrutamiento por inferencia externa | CONSTRUIDO | `0ea866dfe812e4ab…` |
| CAP-TELEMETRIA | Telemetría retroactiva convergente | CONSTRUIDO | `2e58f3d59c346b06…` |
| CAP-DIARIO-AUDIT | Diario de auditoría nativo (SCHEMA_V7) | CONSTRUIDO | `dbd6e3b07ccfa771…` |
| CAP-DETERMINISMO | Determinismo de vistas y documentación | CONSTRUIDO | `ad77ea29ae50479b…` |
| CAP-ROTACION | Rotación de claves raíz | MITIGADO | `d852e9510ad23ad4…` |
| CAP-DOC-ESTADO | Documentación de estado epistémico | CONSTRUIDO | `1d503b107229165c…` |
| CAP-FAIL-CLOSED | Fail-closed sin clave raíz | CONSTRUIDO | `3eb7482756f9fbbd…` |

## Por capacidad

### CAP-PUERTA · Puerta de enmienda (SSoT tipado) — CONSTRUIDO

- **qué es**: El estado gobernado solo cambia por changesets de operaciones tipadas en transacción atómica con hash encadenado (state_hash_before/after); SQL suelto, changesets falsos y sesiones colgantes abortan en la base misma (guard NEW-01, triggers y sellos).
- **dónde vive**: tabla changesets/changeset_spec · módulo tgd_amend.py · ADR-010/ADR-012
- **evidencia** (hechos de la base, cotejo runnable):
  - changesets aplicados: 2604 · máximo #2604
  - specs persistidas: 2440 · outcomes telemetrizados: 2522
  - criterios bloqueantes vivos: 259
  - cotejo: python3 01_Motor_SSoT/tgd_validate.py → VERDE (NEW-01 sin sesiones colgantes)
  - ataques resistidos (batería, copias): P01 SQL directo · P02 TX_OWNER falsificado · P04 changeset falso · P06 DROP TRIGGER
- **qué falta**: nada bloqueante; mantenimiento por la puerta
- **qué la cerraría de verdad**: ya está cerrada como mecanismo; su historial es append-only (diarios anclados)
digest_fuente: 904c20f3d3aca7a0670e1171334b4a55265c3e7e59bcb23db6755a82978878d6

### CAP-PREFLIGHT · Carril A · pared de preflight (R1-R10) — CONSTRUIDO

- **qué es**: Validación de specs ANTES de la puerta: SQL en spec, rutas protegidas, claves meta reservadas, material criptográfico en strings (R9), agente resuelto de --agente. La puerta re-ejecuta el preflight sobre la MISMA spec: no abre sin pared (PREFLIGHT_GATE_OBLIGATORIO).
- **dónde vive**: módulo tgd_preflight.py · ADR-026 · changeset #166 (F15 T-01)
- **evidencia** (hechos de la base, cotejo runnable):
  - tgd_preflight.py · contrato AST anclado · hash b6488f18fd66…
  - padre publicado consultable en lectura barata: True
  - cotejo: python3 01_Motor_SSoT/tgd_preflight.py --padre · --help-pattern <op> --scope universal|proyecto|ambos (advisory pura)
  - ataques resistidos: P25.23 ciclo carril A · P28.02 amend sin pared
- **qué falta**: nada bloqueante
- **qué la cerraría de verdad**: cerrada; nuevas reglas R* entran por changeset con contract_sync
digest_fuente: ddc23fd4b4dbfd8d2aa1e78a4c24b0718e110196690209e6d7be1e0acb57875c

### CAP-BROKER · Carril B · bóker de herramientas declaradas — CONSTRUIDO

- **qué es**: Herramientas del motor declaradas ante el propio sistema (contrato AST por archivo, símbolos, conexiones, referencias normativas); sin declaración el bóker rechaza el uso (BROKER_NO_DECLARADA).
- **dónde vive**: módulo tgd_broker.py · tabla contracts/broker_events · ADR-015
- **evidencia** (hechos de la base, cotejo runnable):
  - tgd_broker.py · contrato AST anclado · hash cc52c5462e54…
  - contratos del motor anclados: 148 archivo(s)
  - eventos de bóker en el diario: 8
  - cotejo: python3 01_Motor_SSoT/tgd_contract_scan.py --verificar → 0 drift(s)
- **qué falta**: nada bloqueante
- **qué la cerraría de verdad**: cerrada; todo archivo de motor nuevo entra con contract_sync o el manifiesto rehúsa firmar (CONTRACT_DRIFT_PUBLICACION)
digest_fuente: 1fbc6c77449cce1605d929da5bc2900d39c3df06bab7328828df6134c5798888

### CAP-AUDITORIA · Carril C · auditoría nativa (38 checks + diario) — CONSTRUIDO

- **qué es**: El juez: validador de 38 verificaciones con veredicto binario y diario defect_log append-only (hallazgos, desviaciones declaradas, abortos a la vista). Sin clave raíz no arranca (fail-closed).
- **dónde vive**: módulos tgd_validate.py/tgd_checks_v2.py/tgd_audit.py · tabla defect_log · ADR-024
- **evidencia** (hechos de la base, cotejo runnable):
  - tgd_validate.py · contrato AST anclado · hash 00f3a6d0f34d…
  - tgd_checks_v2.py · contrato AST anclado · hash 008c1d600e8b…
  - filas del diario del juez: 79648
  - sesiones de auditoría: 3308 · hallazgos: 2905 · razonamientos: 2145
  - ADR-024 «Diario de auditoría nativo (SCHEMA_V7): el diagnóstico vive en la base, EAGER, con hash de evidencia anclable» — accepted
  - cotejo: python3 01_Motor_SSoT/tgd_validate.py → VEREDICTO: VERDE — 38/38
- **qué falta**: nada bloqueante; la cifra de checks crece por fase (asertos de batería dinámicos, D-05)
- **qué la cerraría de verdad**: cerrada; el ROJO con desviación grave abierta es conducta (check 37 HONESTY)
digest_fuente: ac7187aa9a138180acf269d221d2d6b26a07a42f258e554aabc77269ed4085f5

### CAP-FORMAS · Carril D · registro de formas canónicas (ADR-027) — CONSTRUIDO

- **qué es**: Patrones canon de operaciones y procedimientos con arbiter por AST (valida contra el código, no contra el éxito), check 38 PATTERN_CONFORMANCE bloqueante, --help-pattern advisory puro, anti-farming de éxitos.
- **dónde vive**: tabla system_patterns/system_pattern_usage · módulos tgd_pattern_arbiter.py/tgd_battery_f16.py · ADR-027
- **evidencia** (hechos de la base, cotejo runnable):
  - patrones: 93 · universales: 61 · proyecto: 32
  - fundadores universales: 449, P-CONSTRUCCION-PLANES-001, P-FORMULA-PROMPT-EJECUCION-001, P-INTEGRIDAD-DECISION-001, P-ORQUESTACION-001, P-ORQUESTACION-002, P-TELEMETRIA-COHERENTE-001, PAT-FORM-ABORT-002, PAT-FORM-ABSORCION-ABRIR, PAT-FORM-ABSORCION-CERRAR, PAT-FORM-BINDINGS-UPSERT, PAT-FORM-CAPABILITY-DECLARE, PAT-FORM-CAPABILITY-ELEMENTS-REF, PAT-FORM-CAPABILITY-RETIRE, PAT-FORM-CAPABILITY-REWIRE, PAT-FORM-CAPABILITY-UPSERT, PAT-FORM-CAPABILITY-VENTANA, PAT-FORM-CHAIN-001, PAT-FORM-CHECKPOINT-EVIDENCE, PAT-FORM-CHECKPOINT-JOURNAL, PAT-FORM-CONTRACT-SYNC, PAT-FORM-CRITERIA-EVIDENCE-UPSERT, PAT-FORM-CRITERIA-INSERT, PAT-FORM-CRITERIA-INSERT-SUFFIX, PAT-FORM-CRITERIA-SUPERSEDE, PAT-FORM-DEBT-INSERT, PAT-FORM-DEBT-UPDATE, PAT-FORM-DECISION-RETIRE, PAT-FORM-DECISION-UPSERT, PAT-FORM-DECRET-004, PAT-FORM-DELIVERY-INSERT, PAT-FORM-DELIVERY-UPDATE, PAT-FORM-DEPENDENCY-ADD, PAT-FORM-DEPENDENCY-DEPRECATE, PAT-FORM-ELEMENT-INSERT, PAT-FORM-ENTITY-UPSERT, PAT-FORM-EXCEPTION-UPSERT, PAT-FORM-EXPECTHASH-003, PAT-FORM-FINDING-REVISION, PAT-FORM-FLOW-ADD, PAT-FORM-FLOW-ROUTE-ADD, PAT-FORM-FLOW-SET, PAT-FORM-LABEL-DEPRECATE, PAT-FORM-LITERAL-INSERT, PAT-FORM-META-SET, PAT-FORM-PATTERN-UPSERT, PAT-FORM-PATTERN-USAGE-LOG, PAT-FORM-PROCESS-DROP, PAT-FORM-PROCESS-DROP-OP, PAT-FORM-PROCESS-INSERT, PAT-FORM-PROCESS-INSERT-SUFFIX, PAT-FORM-SPEC-RECOVERY-1251, PAT-FORM-STORE-AMEND, PAT-FORM-STORE-INSERT, PAT-FORM-STORE-RECORD-UPSERT, PAT-FORM-STORE-WRITER-DECLARE, PAT-FORM-TASK-LINK-CORRECT, PAT-FORM-TASK-UPSERT, PAT-PROC-HONESTY-001, PAT-PROC-PODA-001, PAT-PROC-SANDBOX-001
  - criterios F16-*: 9
  - ADR-027 «Registro de formas canónicas de operaciones y procedimientos (memoria estructural del motor)» — accepted
  - cotejo: python3 01_Motor_SSoT/tgd_preflight.py --help-pattern meta_set --scope universal
  - ataques resistidos: P29/P30 re-ejecución de procedimientos · P31 drift · P32 farming
- **qué falta**: variantes pendientes de absorción siguen en amarillo operativo por diseño
- **qué la cerraría de verdad**: cerrada; el umbral FASE_16_PATTERNS_DESDE acota qué specs examina el check 38
digest_fuente: 3c1caa77e3d4c4c409c8eb6dce232fa60871928b7e834c94e4c14f8c8dc32604

### CAP-MEMORIA · Memoria evolutiva (bóveda + núcleo hijo) — CONSTRUIDO

- **qué es**: La experiencia condensa en patrones estructurales (AST, regla NO-NLP); la bóveda viaja bajo firma en el núcleo evolutivo y el adoptante la siembra por la puerta (Paso 2¾). El hijo nace sin datos del padre, con los 6 fundadores universales y su PROPIA clave raíz.
- **dónde vive**: módulos tgd_evolve.py/tgd_memory.py/tgd_memory_compiler.py · ADR-017/ADR-018
- **evidencia** (hechos de la base, cotejo runnable):
  - tgd_evolve.py · contrato AST anclado · hash 6a8eced612a9…
  - tgd_memory.py · contrato AST anclado · hash e624a9ffb098…
  - tgd_memory_compiler.py · contrato AST anclado · hash 959449c03d6a…
  - usos de patrones gobernados: 26
  - ADR-018 «Capa de memoria evolutiva: limpiar es condensar, la memoria consulta nunca ejecuta» — accepted
  - cotejo: micro-test del núcleo → ok:true (9 ataques/9, 18 fuera de alcance/18)
- **qué falta**: la bóveda condensa lo medible, no «aprendizaje» (límite declarado)
- **qué la cerraría de verdad**: cerrada como mecanismo; la amnistía y el piso ε son deudas propias (ver H11/H25)
digest_fuente: a790d782c85499bd64364ace213f6c4b97ea9294c05c794e8bfb7984dac2fbb7

### CAP-SANDBOX2 · Sandbox² (certificado de convergencia A==B) — CONSTRUIDO

- **qué es**: Todo cambio de riesgo se aplica a DOS copias independientes del taller con la MISMA spec; solo si ambas convergen al mismo GSH se inyecta al original. El alta del patrón de procedimiento exige batería re-ejecutada LOCALMENTE.
- **dónde vive**: patrón PAT-PROC-SANDBOX-001 · ADR-026 · changeset #177 (F16, certificado A==B)
- **evidencia** (hechos de la base, cotejo runnable):
  - PAT-PROC-SANDBOX-001 · tipo forma_procedimiento · active · solución: {"macro_accion": "sandbox_cuadrado", "pasos": ["copia_A", "copia_B", "misma_secuencia", "comparar_hash", "abor…
  - changeset #177 (inyección F16): F16 CS-1 (motor, inyección al original tras certificado sandbox² A==B 666050b9…): migración V8 por c…
  - ADR-026 «Plan F15 verificado: sandbox² como política, gate obligatorio, DB_PATH_GUARD, check 37 y retiro de residuos» — accepted
  - cotejo: batería P29 — dos copias, la misma spec: A==B o aborta
- **qué falta**: nada bloqueante
- **qué la cerraría de verdad**: cerrada; es política de cambio de riesgo, no herramienta (tgd_sandbox.py retirado por event sourcing)
digest_fuente: a3fc6ea9d2b94869be6f63ed2239f0b9715b0814776242daa0e0978918594458

### CAP-CANAL-EXTERNO · Canal externo de verificación — CONSTRUIDO

- **qué es**: Los valores que el Propietario compara (GSH, HMAC del manifiesto, sha256 del paquete) viajan por un canal que NO es el paquete: la defensa operativa contra un VERDE fabricado (AT-07) hasta que T5 dispare HSM/KMS.
- **dónde vive**: VALORES_EXTERNOS_F*.txt por fase · manifiesto (como_verificar) · ADR-022
- **evidencia** (hechos de la base, cotejo runnable):
  - ADR-022 «Criptografía de operador diferida: HSM/KMS con triggers de activación (fase 13)» — superseded
  - el manifiesto vigente incluye 'como_verificar': true (bloque legible en 02_Base_Datos/STATE_MANIFEST.json)
  - cotejo: comparar GSH/HMAC del canal externo contra el paquete recibido
  - evidencia de fase: VALORES_EXTERNOS_F16/F17/F18.txt (fuera del taller, por diseño)
- **qué falta**: su SUFICIENCIA es la mitigación de ⑤b, no un cierre (ver CRIPTO-OPERADOR)
- **qué la cerraría de verdad**: como mecanismo está cerrado; su papel defensivo se cierra con T5
digest_fuente: 7f07b1b64c8a131ffb191d1be6a786a87f23712a4c93a2b9708483af4efa7be0

### CRIPTO-OPERADOR · Criptografía de operador (⑤b) — MITIGADO

- **qué es**: La clave raíz vive en TGD_CLAVE_RAIZ (entorno del proceso) desde v17: leer el zip YA NO entrega la llave; leer el proceso SIGUE siendo posible (mismo usuario, root). La rotación de claves (F18) vuelve inertes los artefactos firmados con la clave vieja, pero NO desarma criptográficamente la clave vieja: el diseño es simétrico.
- **dónde vive**: ADR-022 (enmienda v17, changeset #180) · changeset #179 · tgd_common.py
- **evidencia** (hechos de la base, cotejo runnable):
  - changeset #179: v17 · mitigación ⑤b por la puerta (DECISIÓN DEL PROPIETARIO firmada; PASO 2): la clave raíz del motor pasa a variable de…
  - changeset #180: v17 · enmienda de ADR-022 por la puerta (PASO 4): registra la decisión firmada del Propietario — mitigación parcial de ⑤…
  - DEUDA-H15 · H15… · categoría criptografia_declarativa · revisada
  - cotejo: export TGD_CLAVE_RAIZ=<clave> → VERDE; sin ella → RuntimeError fail-closed
  - F18: rotación ejecutada (transcript cerrado); el vector PROCESO sigue ABIERTO
- **qué falta**: el vector del proceso (leer /proc/<pid>/environ con mismo usuario o root); desarme criptográfico de claves retiradas (registro de versión de clave)
- **qué la cerraría de verdad**: HSM/KMS con trigger T5 (primer cliente pagando o requisito de compliance): claves asimétricas fuera del paquete y no-repudio de operador
digest_fuente: ff60844894e56b2e2e3c7e40f3670f0c03a3da3346703011d64cbaf73471f0db

### IDENTIDAD-OPERADOR · Identidad de agente (AT-06) — ABIERTO

- **qué es**: La identidad de quien comitea es declarativa (--agente) y queda persistida en el changeset; sin autenticación fuerte no hay no-repudio: quien controla la sesión puede declararse como quien quiera.
- **dónde vive**: ADR-014 · tabla changesets (agente_id) · DEUDA-SIN-IDENTIDAD-DE-OPERADOR
- **evidencia** (hechos de la base, cotejo runnable):
  - DEUDA-SIN-IDENTIDAD-DE-OPERADOR · A7… · categoría identidad_de_operador · declarada
  - DEUDA-H21 · ⑤b/H15… · categoría identidad_de_operador · revisada
  - ADR-014 «Límites y alcance declarados del taller: qué NO es este sistema» — accepted
  - cotejo: el agente_id de cada changeset es consultable en la tabla changesets
- **qué falta**: autenticación del operador; firma de operador distinta de la firma del motor
- **qué la cerraría de verdad**: HSM/KMS (T5): claves de operador con no-repudio — la misma enmienda que cierra ⑤b
digest_fuente: 485308eac4b7637e365d21b08952184cfc4544fe24d39a352cc8773a6ce73d4e

### AMNISTIA-TOKENS · Amnistía de tokens del diccionario (H11) — DEUDA DECLARADA

- **qué es**: El diccionario de flujos pasa VERDE con tokens bajo amnistía declarada: rutas que existen y no están referenciadas por flujo alguno. La deuda se imprime en el veredicto, no se esconde.
- **dónde vive**: DEUDA-H11 · módulo tgd_dict_check.py · ADR-014 (§9)
- **evidencia** (hechos de la base, cotejo runnable):
  - DEUDA-H11 · H11… · categoría amnistia_de_tokens · cerrada
  - ADR-014 «Límites y alcance declarados del taller: qué NO es este sistema» — accepted
  - cotejo: python3 01_Motor_SSoT/tgd_dict_check.py → «VERDE … (amnistía §9: N tokens, deuda declarada)» — N lo imprime el comando en vivo
- **qué falta**: referenciar o retirar los tokens amnistiados
- **qué la cerraría de verdad**: un changeset que complete el diccionario y deje la amnistía en 0 (dueño: Diseñador de la fase que toque flujos)
digest_fuente: 774a01e605b6100c6a16bc58997b04d8289f01d278ab839abd2874e36d62f2c8

### TECHO-52KIB · Techo de tamaño de archivo del motor (52 KiB) — CONSTRUIDO

- **qué es**: Enforcement activo: contract_scan rechaza (drift) un archivo de motor por encima de 53248 B sin nota; la banda 48000-53248 exige declaración en el motivo del changeset (criterio F13-TECHO-52K).
- **dónde vive**: tgd_contract_scan.py (LIMITS limite_tamano=53248) · ADR-023/ADR-025
- **evidencia** (hechos de la base, cotejo runnable):
  - ADR-023 «Contrato F13 v2: techo de tamaño 52 KiB con nota, cobertura de auditoría completa e inderogable» — superseded
  - ADR-025 «Registro de techos formales de fase 13: lo que la evidencia de ataque demostró que no se cierra desde el stdlib» — accepted
  - criterio de techo registrado: 1
  - cotejo: python3 01_Motor_SSoT/tgd_contract_scan.py --verificar → drifts: 0
- **qué falta**: nada bloqueante
- **qué la cerraría de verdad**: cerrada; el techo es umbral de refactor, no de tamaño arbitrario
digest_fuente: d913b3c5298e4faaac207c82b446b889f5bd2ec66cf49d496bf4059481032bb2

### CAP-JEV · JEV · enrutamiento por inferencia externa — CONSTRUIDO

- **qué es**: Agente de enrutamiento (ADR-021): evalúa specs con contexto RAG y responde banda PASA/CUARENTENA con spec_sha256; la cuarentena NO se aplica (retención). El diario jev_evaluations no mueve el GSH.
- **dónde vive**: módulo tgd_jev_api.py · tabla jev_evaluations · ADR-021
- **evidencia** (hechos de la base, cotejo runnable):
  - tgd_jev_api.py · contrato AST anclado · hash 6327c752865b…
  - ADR-021 «JEV V2: agente real de enrutamiento por inferencia externa con contexto RAG (fase 11)» — accepted
  - evaluaciones en diario: 13
  - cotejo: batería P27.12 (GSH intacto tras evaluaciones) · P27.13 (ciclo con JEV PASA) · P27.11 (respuesta malformada → fail-open documentado)
- **qué falta**: la banda de las pruebas es SIMULADA (0.2); una corrida con inferencia real no está evidenciada en la base
- **qué la cerraría de verdad**: como mecanismo está construido; su calidad en producción la evidencia una corrida real con servicio externo (dueño: operador del despliegue)
digest_fuente: 0ea866dfe812e4abb53cb3ff5d45824ec260c0fbbd5de6708906bf35d6e27eb2

### CAP-TELEMETRIA · Telemetría retroactiva convergente — CONSTRUIDO

- **qué es**: Los commits telemetrizados recalculan outcome.n_usus EN LA MISMA transacción (A9-B01); el juez queda dentro del hash: H02 VERDE inmediato tras commit (A9-D04). La señal es difícil de falsificar, no criptografía.
- **dónde vive**: tabla changeset_outcome · módulo tgd_telemetry.py · ADR-019/ADR-020
- **evidencia** (hechos de la base, cotejo runnable):
  - tgd_telemetry.py · contrato AST anclado · hash 2f504487f955…
  - outcomes: 2522
  - ADR-019 «Memoria Instrumentada: telemetría gobernada y confianza Bayesiana» — accepted
  - ADR-020 «Telemetría Retroactiva Convergente y ciclo de vida de capacidades» — accepted
  - cotejo: batería P24.6 (convergente, mismo tx) · P24.7 (H02 inmediato)
- **qué falta**: nada bloqueante
- **qué la cerraría de verdad**: cerrada; el doble log del mismo par aborta USAGE_DOUBLE_LOG
digest_fuente: 2e58f3d59c346b06923b3facf2ff58aad33194cc7385944da27fcf08d9bf279a

### CAP-DIARIO-AUDIT · Diario de auditoría nativo (SCHEMA_V7) — CONSTRUIDO

- **qué es**: El diagnóstico vive en la base (EAGER): sesiones, hallazgos y razonamientos de auditoría como tablas gobernadas, con hueco forense histórico declarado (DEUDA-A13-N06 revisada).
- **dónde vive**: tablas audit_sessions/audit_findings/audit_reasoning · ADR-024 · #159/#160
- **evidencia** (hechos de la base, cotejo runnable):
  - changeset #159: FASE 13 T-02 (Diseñador 13, A13-N04): implementación del diario de auditoría nativo SCHEMA_V7 por la…
  - sesiones: 3308 · hallazgos: 2905 · razonamientos: 2145
  - ADR-024 «Diario de auditoría nativo (SCHEMA_V7): el diagnóstico vive en la base, EAGER, con hash de evidencia anclable» — accepted
- **qué falta**: guía operativa de sus campos (dueño declarado en DOC_QUE_FALTA.md)
- **qué la cerraría de verdad**: cerrada como mecanismo; la guía documental la cierra el Diseñador F19
digest_fuente: dbd6e3b07ccfa771b6cf999d88fe935ac806af56826e3756109950c94d9b1bf6

### CAP-DETERMINISMO · Determinismo de vistas y documentación — CONSTRUIDO

- **qué es**: Las 10 vistas y la documentación derivada son funciones puras de la base: doble renderización byte a byte antes de publicar (fail-closed). Sin reloj en tablas gobernadas; contadores vivos (H09).
- **dónde vive**: módulos tgd_generate_views.py/tgd_generate_project_docs.py/tgd_generate_estado.py · ADR-015
- **evidencia** (hechos de la base, cotejo runnable):
  - publicaciones registradas (tabla views): 26 · rutas canónicas distintas: ver manifiesto anclajes.publicaciones
  - ADR-015 «Raíz de confianza del motor: guard total, token de sesión HMAC y manifiesto firmado» — accepted
  - cotejo: [VIEWS]/[DOCS]/[ESTADO] DETERMINISMO — doble render byte a byte en cada generador
- **qué falta**: nada bloqueante
- **qué la cerraría de verdad**: cerrada; un render no determinista aborta la publicación (exit 1)
digest_fuente: ad77ea29ae50479be2c7c60e8661c6903e59569288ef7515b117e5c384381f9c

### CAP-ROTACION · Rotación de claves raíz — MITIGADO

- **qué es**: Procedimiento F18: re-firmar manifiestos con clave nueva (la rotación es material criptográfico, NO estado: el GSH no se mueve); los artefactos firmados con la clave vieja quedan inertes ante el validador vigente. Las claves vieja y nueva viajan SOLO por canal separado.
- **dónde vive**: tgd_common.py (entorno) · manifiestos padre e hijo · ADR-022 (T5)
- **evidencia** (hechos de la base, cotejo runnable):
  - changeset #179 (clave a entorno): v17 · mitigación ⑤b por la puerta (DECISIÓN DEL PROPIETARIO firmada; PASO 2): la…
  - DEUDA-H15 · H15… · categoría criptografia_declarativa · revisada
  - cotejo: verificar_firma(manifiesto vigente, clave nueva) → True; con clave vieja → False
  - límite declarado: la clave vieja no se DESARMA criptográficamente (diseño simétrico)
- **qué falta**: desarme criptográfico (registro de versión de clave); el vector del proceso sigue abierto
- **qué la cerraría de verdad**: HSM/KMS (T5) o un registro de versión de clave verificado por el validador
digest_fuente: d852e9510ad23ad4e70a420795aec83d55ac0739732eafd95cba1667880e53c1

### CAP-DOC-ESTADO · Documentación de estado epistémico — CONSTRUIDO

- **qué es**: Este documento: por capacidad, una de cinco clases cerradas, hechos derivados de la base, qué falta y qué la cerraría; anclas (GSH, firma del manifiesto, fecha del estado) en la cabecera.
- **dónde vive**: módulo tgd_generate_estado.py · ADR-028 · criterio F18-REGIMEN · 05_Documentacion_Proyecto/TGD_ESTADO_CAPACIDADES.md
- **evidencia** (hechos de la base, cotejo runnable):
  - ADR-028 «Régimen de actualización de la documentación de estado: SOLICITADA con criterio observable por digest de sección» — accepted
  - criterio de régimen registrado: 1
  - tgd_generate_estado.py · contrato AST anclado · hash fe84fcb8bf72…
  - cotejo: python3 01_Motor_SSoT/tgd_generate_estado.py --verificar → FRESCO/STALE + secciones
- **qué falta**: las clases son juicio versionado (código bajo contrato), no datos: cambiar una clase exige changeset — declarado como diseño
- **qué la cerraría de verdad**: cerrada como capacidad; su régimen de actualización es ADR-028 (SOLICITADA)
digest_fuente: 1d503b107229165c32de4471225d703a9a36abcba4095eb913bcd4e50d5dbe81

### CAP-FAIL-CLOSED · Fail-closed sin clave raíz — CONSTRUIDO

- **qué es**: Sin TGD_CLAVE_RAIZ el motor no arranca (RuntimeError en tgd_common al importar): no hay validación, ni puerta, ni publicación sin la clave del entorno del proceso.
- **dónde vive**: tgd_common.py (guardia de arranque) · changeset #179 · ADR-022 (enmienda v17)
- **evidencia** (hechos de la base, cotejo runnable):
  - changeset #179: v17 · mitigación ⑤b por la puerta (DECISIÓN DEL PROPIETARIO firmada; PASO 2): la clave raíz del moto…
  - cotejo: env -u TGD_CLAVE_RAIZ python3 01_Motor_SSoT/tgd_validate.py → RuntimeError «TGD_CLAVE_RAIZ ausente en el entorno del proceso…»
- **qué falta**: nada bloqueante
- **qué la cerraría de verdad**: cerrada; el arranque sin clave es abort por diseño
digest_fuente: 3eb7482756f9fbbd80176051b0d5c8e3bc03dfbe8079ca2e030b5c06f965420c
## Lo que el sistema NO es (límites duros, ADR-014)

- **No es NASA-grade**: taller con límites declarados y demostrados por ataque;
  la seguridad reside en un operador honesto y el canal externo, no en hardware.
- **No es entrenamiento ni NLP**: memoria estructural AST/formas (regla NO-NLP, ADR-018).
- **No es control de procesos de negocio**: gobierna su propio SSoT; el dominio
  vive como datos gobernados, no como lógica del motor.
- **No es auditoría externa**: el canal externo ES la verificación independiente;
  el taller no se auto-certifica.

## Régimen de actualización (ADR-028, criterio observable F18-REGIMEN)

SOLICITADA: regenerar con `python3 01_Motor_SSoT/tgd_generate_estado.py`
(nunca automático). Criterio observable: cada sección declara `digest_fuente`;
tras regenerar, SOLO las secciones con digest cambiado pueden diferir —
`--verificar` reporta FRESCO/STALE por ancla GSH y delata «se tocó de más» si
una sección sin cambio de digest difiere. La regeneración no es publicación:
el orden de honestidad (batería → FIX_REPORT → publicación → validate) manda.
