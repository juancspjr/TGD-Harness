# PROYECTO TGD_ADR027 — Expediente del dominio

### Documentación de proyecto generada automáticamente por el motor · estado al cierre: eslabón #182 · 2026-11-06 23:42:28

> **Este documento no se escribe a mano.** Lo genera el comando del motor `tgd_generate_project_docs.py` leyendo la base real `tgd_core.db` de este paquete: la decisión, los criterios, el grafo, los registros, el mayor del almacén de movimientos (aritmética recalculada en código) y cada fila de la bitácora salen de consultas. Si la base no lo dice, el expediente no lo afirma. El generador no conoce el dominio: lo DESCUBRE desde la decisión `ADR-027` (cero whitelists, ADR-012).
>
> GLOBAL_STATE_HASH: `8ca90de8f92878cbc01db0d6…` · cadena de transacciones: **182 eslabones** · sin cortes.
>
> Integridad: el sha256 de este archivo puede cotejarse tras regenerarlo (determinismo comprobado al publicar: render doble, byte a byte).

## 1. Qué es este proyecto

Un dominio de negocio administrado con el método del taller: **primero la decisión, después el dato**. La política (Registro de formas canónicas de operaciones y procedimientos (memoria estructural del motor)) se declaró ANTES de operar, el dominio se fundó POR LA PUERTA como changespec tipada, y desde entonces opera con evidencia viva en la base: 2 proceso(s) autorizado(s), 1 almacén(es), 4 registro(s) de operación, 4 intento(s) bloqueado(s) en preflight, 0 bloqueo(s) del bóker y 7 transacción(es) del dominio en la cadena (6 con `COMMIT VERDE`). No es un guion ensayado: cada cifra de este expediente es una consulta sobre la base.

## 2. La decisión que gobierna el dominio

**ADR-027 — Registro de formas canónicas de operaciones y procedimientos (memoria estructural del motor)** · estado: **accepted** · fecha: 2026-11-06 · dominio: arquitectura

> DECISIÓN DEL PROPIETARIO (fase 16; estado draft — propuesta redactada, NO aceptada: el dominio cerrado de la tabla de decisiones no tiene 'proposed'; su término es 'draft'. Redactada sobre las propuestas R1–R4 aceptadas y la auditoría de cuarta ronda, con las correcciones N7-1 y N7-2 incorporadas al texto). Nada de esta decisión se ejecuta hasta su aceptación: el check 38 no se activa, ningún fundador se inserta, la migración V8 no corre y el umbral no se fija.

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

Criterios verificables registrados (biblioteca ADR-006):

| Código | Severidad | Criterio | Cotejo por script |
|---|---|---|---|
| F16-ARBITER | bloqueante | el arbiter de patrones valida contra el código, no contra el éxito: extrae por AST la forma que op_<name> lee (sintaxis de acceso, no semántica), acepta o rechaza cada pattern_proposal con motivo textual, y el Propietario audita cada aceptación con provenance en audit_findings | verificar que cada aceptación cita la forma extraída del código local (hash_codigo del módulo) y que cada rechazo deja motivo textual en la propuesta |
| F16-BUDGET | bloqueante | el ADR declara las holguras reales medidas contra el techo 53248 B (ADR-025): checks_v2 +2.709 B, la puerta de enmienda +4.909 B con 30/30 exports (hook inline, no función nueva), y el remedio de división de módulo F13 si algo no cabe | medir el tamaño de cada módulo tocado contra 53248 B y los exports contra el techo de 30 (F13); el remedio citado debe ser un precedente real de división |
| F16-CONFORMANCE | bloqueante | check 38 PATTERN_CONFORMANCE (bloqueante): veredicto binario con tres códigos ROJO (PATTERN_STRUCTURAL_DIVERGENCE, PATTERN_VARIANTE_PENDIENTE, PATTERN_DRIFT_STALE) y grandfathering — examina solo ops de changesets con id mayor que FASE_16_PATTERNS_DESDE (clave del ssot_meta del propio proyecto, fijada al changeset que instale la aceptación) | correr el validador post-umbral: el check existe, devuelve solo VERDE/ROJO con los tres códigos estructurados y no examina eslabones previos al umbral |
| F16-FOUNDERS | bloqueante | los 6 fundadores citan ref_decision existente y accepted (ADR-027 para A–D; ADR-026 §1/§4 para los procedimientos) y evidencia verificable en el canal (ids de changesets o logs con sha citado en origen.ref); el sandbox cita los logs de certificación, no los changesets de aplicación | join de los fundadores contra decisions por ref_decision (estado accepted) y verificación de cada origen.ref: id presente en la cadena o sha del log del canal |
| F16-HELP-PATTERN | bloqueante | --help-pattern <op> --scope universal/proyecto/ambos (default ambos): consulta advisory pura — cambia la salida, jamás el veredicto; en el mismo JSON de respuesta, sección patrones_pre con los patron_id que casan la spec consultada | ejecutar la consulta con y sin patrones cargados y verificar que el veredicto no cambia y que la sección patrones_pre aparece con la bandera de consulta |
| F16-METRIC | bloqueante | el archivo del canal VALORES_EXTERNOS_F16.txt declara iteraciones_hasta_primer_commit por op_type (abortos estructurales del diario clasificados por op, antes vs. después del umbral F16): sin esta métrica la hipótesis central no es falsable | verificar que el archivo declara la métrica por op_type y que su conteo re-deriva del diario de abortos |
| F16-NO-FARM | bloqueante | success_count incrementa a lo sumo una vez por (patrón, changeset); pattern_usage registra n_ops por uso y la confianza pondera por n_ops (extensión del Bayes de ADR-019): un changeset con ops triviales conformes no fabrica éxitos múltiples | agrupar el diario de uso por (patron_id, changeset) y contar incrementos de success_count mayores que 1: esperado 0 |
| F16-PROC-ARBITER | bloqueante | un pattern_type='procedure' solo se acepta con prueba de batería que re-ejecute el procedimiento y verifique sus postcondiciones (SANDBOX-001: A y B con el mismo hash o aborta; HONESTY-001: orden batería→FIX_REPORT→publicación verificado en el diario); sin prueba, el alta del procedimiento aborta | re-ejecutar el procedimiento en sandbox² (dos copias) y verificar las postcondiciones declaradas: convergencia de hash y orden en el diario |
| F16-RULES-EXEC | bloqueante | toda semantic_rule de un patrón activo declara {regla, cotejo} donde cotejo es una expresión ejecutable (SQL o regex con sintaxis declarada); una regla sin cotejo rechaza el alta del patrón (fail-closed); la regla 'descripcion auditable' de la R1 sin definición operativa queda retirada | recorrer los patrones activos, parsear semantic_rules y ejecutar cada cotejo contra la fila (regex sobre campos o SQL vivo); reglas sin cotejo: esperado 0 |

## 3. El mapa del dominio (grafo declarado, dibujado desde las aristas)

```
ADR-027 — Registro de formas canónicas de operaciones y procedimientos (memoria estructural del motor) (accepted, 2026-11-06)
├── deriva → ADR-018
├── deriva → ADR-019
├── deriva → ADR-026
│   ├── autoriza → P6 — Gate determinista · rol: Auditor de Dominio
│   └── autoriza → P8 — Juez independiente · rol: Auditor de Dominio (identidad distinta del constructor)
│       ├── valida → D6 — Registro de veredictos y deudas · escritor único: P6.3 · sqlite-wal
│       └── deriva → PDR-002
│           └── autoriza → P6 — Gate determinista · rol: Auditor de Dominio
├── deriva → D3
├── autoriza → P6 — Gate determinista · rol: Auditor de Dominio
├── autoriza → P8 — Juez independiente · rol: Auditor de Dominio (identidad distinta del constructor)
└── autoriza → tgd_validate.py
```

Procesos autorizados por la decisión:

| Id | Proceso | Rol | Descripción |
|---|---|---|---|
| P6 | Gate determinista | Auditor de Dominio | Coteja todo contra los documentos vigentes; emite VERDE, ROJO o PAUSA; bloquea desvíos y ejecuciones no autorizadas. (H12: P6 acumula 9 vecinos por flujos activos, sobre el límite de 8 del propio sistema; deuda DEUDA-H12 declarada con plazo de refactor del gate en subprocesos.) |
| P8 | Juez independiente | Auditor de Dominio (identidad distinta del constructor) | Firma el acta del ciclo tras verificar que el veredicto del gate está respaldado por la evidencia citada. Es identidad distinta del constructor (P4.x) y del propio gate (P6): quien calcula no firma. Su firma es la última palabra del veredicto (AUTHOR_EQUALS_JUDGE). |

Almacenes del dominio (escritor único declarado y verificado contra el grafo):

| Id | Almacén | Escritor único | Tecnología | Coherencia grafo |
|---|---|---|---|---|
| D6 | Registro de veredictos y deudas | P6.3 | sqlite-wal | ✓ flujo activo coincide |

Escritores declarados por almacén (ADR-013):

| Almacén | Escritor | Registro | Motivo |
|---|---|---|---|
| D6 | P6 | veredicto | Nivel 1: flujo 'veredicto VERDE·ROJO·PAUSA' (P6 → D6) — escritor legítimo declarado (H08) |
| D6 | P6.3 | * | Escritor primario: registro del veredicto y deudas del ciclo (H08/ADR-013) |
| D6 | P8 | acta | Acta firmada por el juez (P8 → D6, niveles 1 y 2, corrección F07) — segundo escritor legítimo declarado (H08) |

Flujos del dominio:

| Nivel | Origen | Destino | Etiqueta | Carga (átomos) | Estado |
|---|---|---|---|---|---|
| 1 | D8 | P6 | consulta del índice | { indice_evidencia } | active |
| 1 | P4 | P6 | cambios de código + contexto | diff + { entrada_contexto } | active |
| 1 | D5 | P6 | respaldo | { entrada_evidencia } | active |
| 1 | D1 | P6 | criterios a cotejar | { criterio_verificable } | active |
| 1 | P6 | D6 | veredicto VERDE·ROJO·PAUSA | veredicto + { defecto } | active |
| 1 | D6 | P7 | deudas | { deuda } | active |
| 2 | P6.3 | D6 | acta firmada por el juez | acta | deprecated |
| 2 | D6 | P6.3 | deudas + waivers | { deuda } + { waiver } | active |
| 3 | P4.3 | P6 | objeciones + disenso | { objecion } | deprecated |
| 3 | P4.2 | P6 | cambios de código | diff | active |
| 3 | P6 | P4.1 | veredicto del turno | veredicto + { defecto } | active |
| 1 | P6 | P8 | acta sin firmar | acta | active |
| 1 | P8 | D6 | acta firmada por el juez | acta | active |
| 2 | P8 | D6 | acta firmada por el juez | acta | active |
| 2 | P6.3 | P8 | acta sin firmar | acta | active |
| 1 | P6 | E2 | notificación de pausa | codigo_defecto + severidad + id_registro | active |
| 2 | P6.3 | D6 | veredicto VERDE·ROJO·PAUSA | veredicto + { defecto } | active |

## 4. El mayor del almacén de movimientos y los registros (aritmética en código)

Sin almacén de movimientos con patrón resta/saldo en el dominio.

Registros de operación:

| Registro | Almacén | Contenido (registro real de la base) |
|---|---|---|
| acta | D6 | id_acta + ciclo + veredicto + { defecto } + { deuda } + { waiver } + raiz_firmada + { entrada_evidencia } + firma_juez + ( disenso ) |
| defecto | D6 | codigo_defecto + severidad + evidencia |
| deuda | D6 | codigo_defecto + dueño + remediacion + plazo + firma |
| waiver | D6 | alcance + caducidad + firma_humana |

## 5. Bitácora de operación y ataque (línea de tiempo desde los diarios)

Todo intento — bueno o malo — quedó escrito para siempre (event sourcing; prohibido el DELETE físico):

| # | Fecha y hora | Diario | Agente | Código / veredicto | Detalle |
|---|---|---|---|---|---|
| 1 | 2026-11-03 01:59:14 | transacción (la puerta) | — | #23 aplicado | Fase 4 — remediación estructural de las 11 incongruencias del informe de auditoría fase 3: (1) romper el ciclo PDR-011↔ADR-012 del grafo de impacto; (2) declarar los pseudo-nodos TGD y 'entrada del ciclo' como entidades del SSoT (fin de las whitelists hardcodeadas); (3) conectar los huérfanos E1 y ARQ-JEFE al grafo; (4) reconectar el escritor primario de D6 (P6.3, flujo de veredicto nivel 2 que faltaba frente al cardinal nivel 1); (5) actualizar deudas (H15 revisada con HMAC declarativo, N03 cerrada, H12 con cotejo por proceso). Aplicada con el motor ADR-015: token TX_OWNER nonce:HMAC, guard total y sello de procedencia. |
| 2 | 2026-11-04 02:49:34 | transacción (la puerta) | — | #95 aplicado | Fase 9 · changeset #95 · ENMIENDA ADR-020 «Telemetría Retroactiva Convergente y ciclo de vida de capacidades» (ADR-012: la enmienda ANTES que el código). Enmienda ADR-019 §2c/§2d con las tres reglas del PLAN_MAESTRO_V9 §3.95: (1.1) retroactivo convergente — todo log retroactivo contra changeset cerrado recalcula outcome.n_usus EN LA MISMA TRANSACCIÓN, sin inventar denominador pre-V4 (fail-closed, DEUDA-H24); (1.2) juez dentro del hash — el cierre de telemetría del camino de COMMIT corre ANTES de fijar h1 (eslabón con hash provisional ajustado en la misma tx); (1.3) veredicto retroactivo — el retroactivo contra abortado lee el veredicto_final del outcome, el estado del diario es fallback. Además: §2 ranking bayesiano vivo en --pre (A9-D05), §3 manifiesto rehusa con drift (A9-D07), §4 capability_retire con arista de retiro 'afecta' documentada (A9-D08). Criterio USO_RETROACTIVO_CONVERGENTE con cotejo P24.6; dependencias ADR-020 -autoriza-> P6.3 y ADR-020 -autoriza-> D6 (extremos declarados: H06/H07 verdes). Sin código de motor en este changeset: no lleva contract_sync. |
| 3 | 2026-11-05 03:41:59 | preflight (carril A) | desconocido:z@x | PREFLIGHT_SQL_EN_SPEC | SQL (DML/DDL) en un valor string de la spec — las operaciones son tipadas y emiten SQL parametrizado internamente; una spec con SQL crudo es o un error de formato o un intento de evasión |
| 4 | 2026-11-05 06:29:50 | preflight (carril A) | desconocido:z@x | PREFLIGHT_RUTA_PROTEGIDA | la spec referencia 'tgd_amend.py' (motor/estado/material criptográfico) — esos archivos no se tocan por spec: el motor solo cambia por contract_sync y la base por la puerta |
| 5 | 2026-11-05 06:29:56 | preflight (carril A) | desconocido:z@x | PREFLIGHT_RUTA_PROTEGIDA | la spec referencia 'tgd_amend.py' (motor/estado/material criptográfico) — esos archivos no se tocan por spec: el motor solo cambia por contract_sync y la base por la puerta |
| 6 | 2026-11-05 08:15:00 | transacción (la puerta) | — | #152 aplicado | MICROTEST FUNDACIÓN AGNÓSTICA v11.2 (complementario al changeset #151): el veredicto consciente del contexto, corrido sobre el núcleo semilla, cazó una regresión REAL de su propia fundación: la spec tomaba prestada la arista D6 -deriva-> ADR-MT-F11, y D6 es un almacén del dominio del TALLER que la semilla no tiene (H06 DEP_ENDPOINT_UNDECLARED en bases sin dominio sembrado). Corrección: la fundación declara su propio nodo de evidencia (entidad MT-ACTA-EVID, acta con evidencia append-only) y la arista nace MT-ACTA-EVID -deriva-> ADR-MT-F11 — ambos extremos los declara la propia spec, de modo que la fundación del micro-test es válida en CUALQUIER base (semilla, parcial u onboardeada) sin tomar prestado el dominio del paquete origen. En el taller onboardeado el efecto es idéntico: H06 sigue VERDE (extremos declarados). Re-anclaje de contratos (contract_sync) porque tgd_microtest_f11.py cambió tras el #151. |
| 7 | 2026-11-06 01:36:40 | preflight (carril A) | disenador-13@fase13 | PREFLIGHT_SQL_EN_SPEC | SQL (DML/DDL) en un valor string de la spec — las operaciones son tipadas y emiten SQL parametrizado internamente; una spec con SQL crudo es o un error de formato o un intento de evasión |
| 8 | 2026-11-06 19:13:58 | transacción (la puerta) | — | #175 aplicado | F16 · ADR-027 (draft: propuesta no aceptada) por la puerta: registro de formas canónicas de operaciones y procedimientos — 1 decisión + 9 criterios F16 + 7 aristas; incorpora las correcciones N7-1 y N7-2 de la auditoría de cuarta ronda |
| 9 | 2026-11-06 20:26:32 | transacción (la puerta) | — | #176 aplicado | F16 FASE 0 · aceptación del ADR-027 (draft→accepted) por la puerta: el Propietario aprueba con la condición de demostración E1-E4 en sandbox² antes de inyectar; enmienda de taxonomía a ADR-018 (forma_operacion/forma_procedimiento) y umbral de grandfathering FASE_16_PATTERNS_DESDE=changeset #176 (C3 del propio ADR) |
| 10 | 2026-11-06 21:34:59 | transacción (la puerta) | — | #177 aplicado | F16 CS-1 (motor, inyección al original tras certificado sandbox² A==B 666050b9…): migración V8 por changeset (11 columnas de forma en system_patterns + diarios pattern_proposals/pattern_absorptions bajo guard total 87→93 + índice único patron_id D-01) y contratos del motor F16 re-anclados (arbiter, help-pattern, hook post-commit, check 38, N6a/N6b, batería P29-P32) — ADR-027 §1/§8/§10/§11 aplicado por la puerta |
| 11 | 2026-11-06 21:35:01 | transacción (la puerta) | — | #178 aplicado | F16 CS-2 (datos): los 6 fundadores del registro de formas por la puerta en su PROPIO changeset (ADR-027 §9) — 4 operaciones (CHAIN-001, ABORT-002, EXPECTHASH-003, DECRET-004; forma extraída del código, ref ADR-027 accepted) + 2 procedimientos (SANDBOX-001, HONESTY-001; verdad por ejecución con battery_proof P29/P30, ref ADR-026 accepted, evidencia: logs de certificación F15 citados con sha) — scope=universal en los 6 (lo motor-derivable viaja con cada hijo, N3) |

## 6. Los changesets que levantaron el proyecto

| # | Fecha y hora | Cambios | Estado | Motivo (extracto) |
|---|---|---|---|---|
| 23 | 2026-11-03 01:59:14 | 8 | aplicado | Fase 4 — remediación estructural de las 11 incongruencias del informe de auditoría fase 3: (1) romper el ciclo |
| 95 | 2026-11-04 02:49:34 | 3 | aplicado | Fase 9 · changeset #95 · ENMIENDA ADR-020 «Telemetría Retroactiva Convergente y ciclo de vida de capacidades» |
| 152 | 2026-11-05 08:15:00 | 2 | aplicado | MICROTEST FUNDACIÓN AGNÓSTICA v11.2 (complementario al changeset #151): el veredicto consciente del contexto, |
| 175 | 2026-11-06 19:13:58 | 3 | aplicado | F16 · ADR-027 (draft: propuesta no aceptada) por la puerta: registro de formas canónicas de operaciones y proc |
| 176 | 2026-11-06 20:26:32 | 3 | aplicado | F16 FASE 0 · aceptación del ADR-027 (draft→accepted) por la puerta: el Propietario aprueba con la condición de |
| 177 | 2026-11-06 21:34:59 | 1 | aplicado | F16 CS-1 (motor, inyección al original tras certificado sandbox² A==B 666050b9…): migración V8 por changeset ( |
| 178 | 2026-11-06 21:35:01 | 1 | aplicado | F16 CS-2 (datos): los 6 fundadores del registro de formas por la puerta en su PROPIO changeset (ADR-027 §9) — |

La cadena completa del paquete tiene **182 eslabones** (aplicados y abortados, sin cortes); los abortos documentados son parte del método: la puerta es fail-closed y el diario enseña. Las salidas estructuradas (`changeset_outcome`) de estas transacciones:

| Changeset | Veredicto final | Fecha y hora |
|---|---|---|
| 95 | COMMIT_VERDE | 2026-11-04T02:49:34Z |
| 152 | COMMIT_VERDE | 2026-11-05T08:15:00Z |
| 175 | COMMIT_VERDE | 2026-11-06T19:13:58Z |
| 176 | COMMIT_VERDE | 2026-11-06T20:26:32Z |
| 177 | COMMIT_VERDE | 2026-11-06T21:34:59Z |
| 178 | COMMIT_VERDE | 2026-11-06T21:35:01Z |

## 7. Cómo se levanta y cómo se verifica (sin instalar nada)

```bash
cd <raíz_del_paquete>   # el directorio que contiene 01_Motor_SSoT/
python3 01_Motor_SSoT/tgd_validate.py     # → VEREDICTO: VERDE, exit 0
python3 01_Motor_SSoT/tgd_dict_check.py   # → VEREDICTO: VERDE (diccionario)
python3 01_Motor_SSoT/tgd_generate_project_docs.py \
        --decision ADR-027 --slug TGD_ADR027   # regenera ESTA documentación
```

El paso a paso completo —con los veredictos registrados en la evidencia y las consultas SQL con sus conteos esperados— está en `VERIFICACION_TGD_ADR027.md` (también generado por el motor).

## 8. Características probadas (cada afirmación respaldada por filas de la base)

- **Fail-closed en preflight:** 4 intento(s) rechazado(s) con código estable, fila persistida en `preflight_rejects` (cero daño).
- **Escritor único por almacén:** declarado en `stores.writer` + `store_writers` y cotejado contra el grafo (arista `afecta` o flujo activo: quién escribe qué coincide con quién alcanza qué).
- **Event sourcing íntegro:** 182 eslabones en la cadena de transacciones, sin cortes; nada se borra ni se edita.
