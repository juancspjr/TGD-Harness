# PROYECTO GATE_ADVERSARIAL — Expediente del dominio

### Documentación de proyecto generada automáticamente por el motor · estado al cierre: eslabón #154 · 2026-11-05 08:18:39

> **Este documento no se escribe a mano.** Lo genera el comando del motor `tgd_generate_project_docs.py` leyendo la base real `tgd_core.db` de este paquete: la decisión, los criterios, el grafo, los registros, el mayor del almacén de movimientos (aritmética recalculada en código) y cada fila de la bitácora salen de consultas. Si la base no lo dice, el expediente no lo afirma. El generador no conoce el dominio: lo DESCUBRE desde la decisión `PDR-002` (cero whitelists, ADR-012).
>
> GLOBAL_STATE_HASH: `f9f1975fccdf54ef511391f6…` · cadena de transacciones: **154 eslabones** · sin cortes.
>
> Integridad: el sha256 de este archivo puede cotejarse tras regenerarlo (determinismo comprobado al publicar: render doble, byte a byte).

## 1. Qué es este proyecto

Un dominio de negocio administrado con el método del taller: **primero la decisión, después el dato**. La política (Equilibrio adversarial: cinco roles, juez y asesores) se declaró ANTES de operar, el dominio se fundó POR LA PUERTA como changespec tipada, y desde entonces opera con evidencia viva en la base: 1 proceso(s) autorizado(s), 1 almacén(es), 4 registro(s) de operación, 3 intento(s) bloqueado(s) en preflight, 0 bloqueo(s) del bóker y 3 transacción(es) del dominio en la cadena (2 con `COMMIT VERDE`). No es un guion ensayado: cada cifra de este expediente es una consulta sobre la base.

## 2. La decisión que gobierna el dominio

**PDR-002 — Equilibrio adversarial: cinco roles, juez y asesores** · estado: **accepted** · fecha: 2026-11-02 · dominio: proceso

> Cinco roles operativos con mandatos incompatibles (Constructor, Hacker, Auditor de Dominio, Auditor IA, Admin) y dos figuras de custodia: el juez independiente, distinto de quien construyó o ejecutó, y los asesores no votantes. El disenso se registra en el acta, no se borra.

Criterios verificables registrados (biblioteca ADR-006):

| Código | Severidad | Criterio | Cotejo por script |
|---|---|---|---|
| ADVISOR_VOTED | bloqueante | ningún asesor emite decisión vinculante | revisar las decisiones del ciclo contra la lista de asesores |
| AUTHOR_EQUALS_JUDGE | bloqueante | quien construye jamás firma el veredicto del mismo artefacto | cruzar el autor del artefacto contra el firmante del acta |
| DISSENT_MISSING | bloqueante | todo disenso queda registrado en el acta | contrastar las objeciones adversariales contra el contenido del acta |
| GATE_BLIND_TO_OBJECTIONS | bloqueante | ningún veredicto se emite sin las objeciones del revisor adversarial evaluadas | cruzar las objeciones registradas del ciclo contra el conjunto de entradas del cotejo P6.1 |
| ROLE_SIMULATED | bloqueante | cada rol es ejercido por una identidad distinta con hash propio | verificar identidades y firmas de los turnos del ciclo |

Átomos del diccionario matemático del dominio (ref PDR-002):

| Átomo | Formato de dominio | Regla |
|---|---|---|
| objecion | hallazgo adversarial + evidencia | el disenso se registra en el acta, no se borra |
| rol_agente | [constructor · hacker · auditor_dominio · auditor_ia · admin] | cinco roles adversariales con mandato propio |

## 3. El mapa del dominio (grafo declarado, dibujado desde las aristas)

```
PDR-002 — Equilibrio adversarial: cinco roles, juez y asesores (accepted, 2026-11-02)
└── autoriza → P6 — Gate determinista · rol: Auditor de Dominio
```

Procesos autorizados por la decisión:

| Id | Proceso | Rol | Descripción |
|---|---|---|---|
| P6 | Gate determinista | Auditor de Dominio | Coteja todo contra los documentos vigentes; emite VERDE, ROJO o PAUSA; bloquea desvíos y ejecuciones no autorizadas. (H12: P6 acumula 9 vecinos por flujos activos, sobre el límite de 8 del propio sistema; deuda DEUDA-H12 declarada con plazo de refactor del gate en subprocesos.) |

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

## 6. Los changesets que levantaron el proyecto

| # | Fecha y hora | Cambios | Estado | Motivo (extracto) |
|---|---|---|---|---|
| 23 | 2026-11-03 01:59:14 | 8 | aplicado | Fase 4 — remediación estructural de las 11 incongruencias del informe de auditoría fase 3: (1) romper el ciclo |
| 95 | 2026-11-04 02:49:34 | 3 | aplicado | Fase 9 · changeset #95 · ENMIENDA ADR-020 «Telemetría Retroactiva Convergente y ciclo de vida de capacidades» |
| 152 | 2026-11-05 08:15:00 | 2 | aplicado | MICROTEST FUNDACIÓN AGNÓSTICA v11.2 (complementario al changeset #151): el veredicto consciente del contexto, |

La cadena completa del paquete tiene **154 eslabones** (aplicados y abortados, sin cortes); los abortos documentados son parte del método: la puerta es fail-closed y el diario enseña. Las salidas estructuradas (`changeset_outcome`) de estas transacciones:

| Changeset | Veredicto final | Fecha y hora |
|---|---|---|
| 95 | COMMIT_VERDE | 2026-11-04T02:49:34Z |
| 152 | COMMIT_VERDE | 2026-11-05T08:15:00Z |

## 7. Cómo se levanta y cómo se verifica (sin instalar nada)

```bash
cd <raíz_del_paquete>   # el directorio que contiene 01_Motor_SSoT/
python3 01_Motor_SSoT/tgd_validate.py     # → VEREDICTO: VERDE, exit 0
python3 01_Motor_SSoT/tgd_dict_check.py   # → VEREDICTO: VERDE (diccionario)
python3 01_Motor_SSoT/tgd_generate_project_docs.py \
        --decision PDR-002 --slug GATE_ADVERSARIAL \
        --evidencia 04_Evidencia_Correcciones/herencia_agnostica/logs_demo   # regenera ESTA documentación
```

El paso a paso completo —con los veredictos registrados en la evidencia y las consultas SQL con sus conteos esperados— está en `VERIFICACION_GATE_ADVERSARIAL.md` (también generado por el motor).

## 8. Características probadas (cada afirmación respaldada por filas de la base)

- **Se levanta:** validador en VERDE — «VEREDICTO: VERDE — 35/35 verificaciones conformes, 0 defecto(s) bloqueante(s)» registrado en la evidencia (2 corrida(s)).
- **Fail-closed en preflight:** 3 intento(s) rechazado(s) con código estable, fila persistida en `preflight_rejects` (cero daño).
- **Escritor único por almacén:** declarado en `stores.writer` + `store_writers` y cotejado contra el grafo (arista `afecta` o flujo activo: quién escribe qué coincide con quién alcanza qué).
- **Event sourcing íntegro:** 154 eslabones en la cadena de transacciones, sin cortes; nada se borra ni se edita.
- **Diccionario matemático propio:** átomos `objecion`, `rol_agente` con formato y regla declarados (ref PDR-002).
