# PROYECTO F22QT04_ORQUESTACION — Expediente del dominio

### Documentación de proyecto generada automáticamente por el motor · estado al cierre: eslabón #301 · 2026-11-08 03:15:47

> **Este documento no se escribe a mano.** Lo genera el comando del motor `tgd_generate_project_docs.py` leyendo la base real `tgd_core.db` de este paquete: la decisión, los criterios, el grafo, los registros, el mayor del almacén de movimientos (aritmética recalculada en código) y cada fila de la bitácora salen de consultas. Si la base no lo dice, el expediente no lo afirma. El generador no conoce el dominio: lo DESCUBRE desde la decisión `ADR-043` (cero whitelists, ADR-012).
>
> GLOBAL_STATE_HASH: `a2dabf1cd9b0cd9a5c0036f9…` · cadena de transacciones: **301 eslabones** · sin cortes.
>
> Integridad: el sha256 de este archivo puede cotejarse tras regenerarlo (determinismo comprobado al publicar: render doble, byte a byte).

## 1. Qué es este proyecto

Un dominio de negocio administrado con el método del taller: **primero la decisión, después el dato**. La política (Orquestación secuencial 3-5 roles × 2 pasadas sobre el broker (recuperación de PDR-001)) se declaró ANTES de operar, el dominio se fundó POR LA PUERTA como changespec tipada, y desde entonces opera con evidencia viva en la base: 2 proceso(s) autorizado(s), 3 almacén(es), 3 registro(s) de operación, 0 intento(s) bloqueado(s) en preflight, 0 bloqueo(s) del bóker y 4 transacción(es) del dominio en la cadena (4 con `COMMIT VERDE`). No es un guion ensayado: cada cifra de este expediente es una consulta sobre la base.

## 2. La decisión que gobierna el dominio

**ADR-043 — Orquestación secuencial 3-5 roles × 2 pasadas sobre el broker (recuperación de PDR-001)** · estado: **accepted** · fecha: 2026-11-08 · dominio: proceso

> El flujo secuencial de subagentes de la semilla (PDR-001) se materializa sobre broker_events: cada rol pasa por el carril B con --agente <rol>:<instancia>; el JSON acumulado NO se almacena como blob: se ENCADENA (id_padre) y se reconstruye con CTE recursiva. Pasada 1: producción secuencial por rol (3 fijo: constructor-arquitecto, constructor-ejecutor, revisor-adversarial; 5 con auditor_dominio+auditor_ia en contexto adversarial). Pasada 2: evaluación de suficiencia por un actor DISTINTO de los productores (JEV o rol evaluador externo — invariante ADR-044). 'Secuencial 2 pasadas > 8 paralelo' es observación n pequeño del Propietario: se RE-MIDE (canarios), no se codifica como hecho.

## 3. El mapa del dominio (grafo declarado, dibujado desde las aristas)

```
ADR-043 — Orquestación secuencial 3-5 roles × 2 pasadas sobre el broker (recuperación de PDR-001) (accepted, 2026-11-08)
├── autoriza → ORQ-FLUJO-SECUENCIAL
├── autoriza → P4.1 — Constructor (Arquitecto) · rol: Constructor
│   ├── implementa → D4/C1 — Tabla de contexto · escritor único: P4.1 · sqlite-wal
│   │   └── deriva → D4
│   └── implementa → P4.2 — Constructor ejecutor · rol: Constructor
│       ├── implementa → D4/C2 — Caché de herramientas · escritor único: P4.2 · sqlite-wal
│       │   └── deriva → D4
│       ├── implementa → D4/C3 — Caché de testeo · escritor único: P4.2 · sqlite-wal
│       │   └── deriva → D4
│       └── implementa → P4.3
└── autoriza → P4.2 — Constructor ejecutor · rol: Constructor
```

Procesos autorizados por la decisión:

| Id | Proceso | Rol | Descripción |
|---|---|---|---|
| P4.1 | Constructor (Arquitecto) | Constructor | Ejecuta búsquedas y diagnósticos, deposita resultados con la consulta exacta; diseña el test y lo entrega al ejecutor. |
| P4.2 | Constructor ejecutor | Constructor | Lee la tabla de contexto, solo ejecuta lo genuinamente nuevo, corre el test diseñado y registra su impacto. |

Almacenes del dominio (escritor único declarado y verificado contra el grafo):

| Id | Almacén | Escritor único | Tecnología | Coherencia grafo |
|---|---|---|---|---|
| D4/C1 | Tabla de contexto | P4.1 | sqlite-wal | ✓ flujo activo coincide |
| D4/C2 | Caché de herramientas | P4.2 | sqlite-wal | ✓ flujo activo coincide |
| D4/C3 | Caché de testeo | P4.2 | sqlite-wal | ✓ flujo activo coincide |

Escritores declarados por almacén (ADR-013):

| Almacén | Escritor | Registro | Motivo |
|---|---|---|---|
| D4/C1 | P4.1 | * | Escritor primario: tabla de contexto (búsquedas + consulta exacta, nivel 3) |
| D4/C2 | P4.2 | * | Escritor primario: caché de herramientas (diagnósticos nuevos, nivel 3) |
| D4/C3 | P4.2 | * | Escritor primario: caché de testeo (registra impacto del test, nivel 3) |

Flujos del dominio:

| Nivel | Origen | Destino | Etiqueta | Carga (átomos) | Estado |
|---|---|---|---|---|---|
| 3 | entrada del ciclo | P4.1 | consigna | { registro_decision } + { rc } + diff | active |
| 3 | P4.1 | D4/C1 | búsquedas + consulta exacta | { entrada_contexto } | active |
| 3 | D4/C1 | P4.2 | contexto absorbido | { entrada_contexto } | active |
| 3 | P4.2 | D4/C2 | diagnósticos nuevos | { entrada_herramientas } | active |
| 3 | D4/C2 | P4.1 | qué ya corrió | { clave_caché } | active |
| 3 | P4.2 | P4.3 | diseño del test | { criterio_verificable } | active |
| 3 | P4.2 | D4/C3 | registra impacto del test | { entrada_testeo } | active |
| 3 | D4/C3 | P4.2 | selección de qué re-ejecutar | { entrada_testeo · estado_test = [ probation · active ] } | active |
| 3 | P4.2 | P6 | cambios de código | diff | active |
| 3 | P6 | P4.1 | veredicto del turno | veredicto + { defecto } | active |

## 4. El mayor del almacén de movimientos y los registros (aritmética en código)

Sin almacén de movimientos con patrón resta/saldo en el dominio.

Registros de operación:

| Registro | Almacén | Contenido (registro real de la base) |
|---|---|---|
| entrada_contexto | D4/C1 | id_entrada + rol_agente + turno + consulta_exacta + resultado + fecha_iso |
| entrada_herramientas | D4/C2 | clave_caché + herramienta + { parametro } + salida + fecha_iso + bandera_obsoleta |
| entrada_testeo | D4/C3 | id_test + { archivo_afectado } + ultima_ejecucion_vigente + estado_test |

Las changespecs del dominio (las declaraciones, tal como viajan con el proyecto):

| Archivo | Motivo declarado |
|---|---|
| impacto_spec_QT04_07_REAL_REAL_sync.json |  |
| impacto_spec_QT04_09_REAL_REAL_sync.json |  |
| impacto_spec_qt04_01_transicion_p1_REAL.json |  |
| impacto_spec_qt04_02_adr_orq_REAL.json |  |
| impacto_spec_qt04_08_entrega_skill_REAL.json |  |
| impacto_spec_qt04_09_checks_REAL.json |  |
| impacto_spec_qt04_10_patrones_hijo_REAL.json |  |
| impacto_spec_qt04_12_gobernanza_REAL.json |  |
| spec_qt04_01_transicion_p1_REAL.json | F22-Q-T04 (Q-T04-01, REAL, aprobado): transición GATE_TAREAS_FASE — las 4 p1 previas (C04 canal externo, H2 pared, H5 te |
| spec_qt04_02_adr_orq_REAL.json | F22-Q-T04 (Q-T04-02, REAL): ADR-043 recupera la orquestación secuencial DECLARADA EN LA SEMILLA (PDR-001 accepted + P4.1 |
| spec_qt04_08_entrega_skill_REAL.json | F22-Q-T04 (Q-T04-08, REAL): la skill del entorno entra al carril B como herramienta declarada (capability_declare, patró |
| spec_qt04_12_gobernanza_REAL.json | F22-Q-T04 (Q-T04-12, REAL): cierre de la gobernanza de la aplicación — tareas de la secuencia con changeset_id anclado; |

## 5. Bitácora de operación y ataque (línea de tiempo desde los diarios)

Todo intento — bueno o malo — quedó escrito para siempre (event sourcing; prohibido el DELETE físico):

| # | Fecha y hora | Diario | Agente | Código / veredicto | Detalle |
|---|---|---|---|---|---|
| 1 | 2026-11-04 03:10:12 | transacción (la puerta) | — | #103 aplicado | Fase 9 · changeset #103 · FIX A9-D06: ENMIENDA a ADR-014 — nuevo límite declarado ⑤f. Las cachés C1/C2/C3 del ADR-007 (tabla de contexto D4/C1, caché de herramientas D4/C2, caché de testeo D4/C3) son ALMACENES DEL MODELO del taller (el proceso con agentes P4.1/P4.2), no características del motor: el Buscador reprocesa la bóveda en cada consulta POR DISEÑO (determinismo y simplicidad — la BD tiene 23 tablas y NINGUNA de caché; --pre/--explica releen y re-casan los patrones en cada invocación; ningún script del motor implementa lectura/escritura de caché). Ninguna promesa de caché de consultas aplica al motor ejecutable; implementar una caché C2 real con invalidación por GSH queda como posibilidad futura (es feature, no reparación — NO se implementa en esta fase). Es verdad documentada donde antes había ambigüedad: los checks F02/DFD-1 validan la DECLARACIÓN del átomo clave_caché, no un comportamiento en runtime, y el Propietario no debe creer que el Buscador cachea. La enmienda inserta ⑤f entre ⑤c y (6) conservando el resto del texto de ADR-014 intacto. Además, una línea en la SKILL (sección «Qué NO incluye») declarando el límite para el onboarding. Cambio DOCUMENTAL: no hay código de motor en este changeset (no lleva contract_sync); la SKILL viaja bajo el ancla de evidencia estable y se absorbe con el republish. Autoriza: ADR-020 (changeset #95, §4 extiende ADR-014). |
| 2 | 2026-11-08 03:15:42 | transacción (la puerta) | — | #290 aplicado | F22-Q-T04 (Q-T04-02, REAL): ADR-043 recupera la orquestación secuencial DECLARADA EN LA SEMILLA (PDR-001 accepted + P4.1→P4.3 encadena + criterio ROLE_SIMULATED) sobre el carril B: 3-5 roles × 2 pasadas, JSON acumulativo encadenado por id_padre (event sourcing, sin blobs). ADR-044 fija evaluador≠evaluado (trigger en Q-T04-05). Entidad ORQ-FLUJO-SECUENCIAL conecta el protocolo al proceso P4 del grafo. ADR-045 autoriza el blindaje de ciclos (Q-T04-04) como NEW-01. |
| 3 | 2026-11-08 03:15:42 | transacción (la puerta) | — | #291 aplicado | F22-Q-T04 03 (REAL): ALTER aditivo broker_events +actor_tipo/+rol/+pasada/+id_padre — orquestación secuencial ADR-043 (id_padre encadena el JSON acumulativo) |
| 4 | 2026-11-08 03:15:44 | transacción (la puerta) | — | #294 aplicado | F22-Q-T04 06 (REAL): simulación orquestación 4 roles × 2 pasadas con JSON acumulativo encadenado por id_padre (ADR-043) — pasada 2 evaluador distinto (ADR-044) |

## 6. Los changesets que levantaron el proyecto

| # | Fecha y hora | Cambios | Estado | Motivo (extracto) |
|---|---|---|---|---|
| 103 | 2026-11-04 03:10:12 | 1 | aplicado | Fase 9 · changeset #103 · FIX A9-D06: ENMIENDA a ADR-014 — nuevo límite declarado ⑤f. Las cachés C1/C2/C3 del |
| 290 | 2026-11-08 03:15:42 | 6 | aplicado | F22-Q-T04 (Q-T04-02, REAL): ADR-043 recupera la orquestación secuencial DECLARADA EN LA SEMILLA (PDR-001 accep |
| 291 | 2026-11-08 03:15:42 | 4 | aplicado | F22-Q-T04 03 (REAL): ALTER aditivo broker_events +actor_tipo/+rol/+pasada/+id_padre — orquestación secuencial |
| 294 | 2026-11-08 03:15:44 | 5 | aplicado | F22-Q-T04 06 (REAL): simulación orquestación 4 roles × 2 pasadas con JSON acumulativo encadenado por id_padre |

La cadena completa del paquete tiene **301 eslabones** (aplicados y abortados, sin cortes); los abortos documentados son parte del método: la puerta es fail-closed y el diario enseña. Las salidas estructuradas (`changeset_outcome`) de estas transacciones:

| Changeset | Veredicto final | Fecha y hora |
|---|---|---|
| 103 | COMMIT_VERDE | 2026-11-04T03:10:12Z |
| 290 | COMMIT_VERDE | 2026-11-08T03:15:42Z |
| 291 | COMMIT_VERDE | 2026-11-08T03:15:42Z |
| 294 | COMMIT_VERDE | 2026-11-08T03:15:44Z |

## 7. Cómo se levanta y cómo se verifica (sin instalar nada)

```bash
cd <raíz_del_paquete>   # el directorio que contiene 01_Motor_SSoT/
python3 01_Motor_SSoT/tgd_validate.py     # → VEREDICTO: VERDE, exit 0
python3 01_Motor_SSoT/tgd_dict_check.py   # → VEREDICTO: VERDE (diccionario)
python3 01_Motor_SSoT/tgd_generate_project_docs.py \
        --decision ADR-043 --slug F22QT04_ORQUESTACION \
        --specs ../../../../../../tmp/f22qt04r/specs   # regenera ESTA documentación
```

El paso a paso completo —con los veredictos registrados en la evidencia y las consultas SQL con sus conteos esperados— está en `VERIFICACION_F22QT04_ORQUESTACION.md` (también generado por el motor).

## 8. Características probadas (cada afirmación respaldada por filas de la base)

- **Operaciones reales registradas:** 3 registro(s) en `store_records` y 4/4 transacciones del dominio con `COMMIT_VERDE` en `changeset_outcome`.
- **Escritor único por almacén:** declarado en `stores.writer` + `store_writers` y cotejado contra el grafo (arista `afecta` o flujo activo: quién escribe qué coincide con quién alcanza qué).
- **Event sourcing íntegro:** 301 eslabones en la cadena de transacciones, sin cortes; nada se borra ni se edita.
