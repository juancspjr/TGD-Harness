# PROYECTO ADR-048 — Expediente del dominio

### Documentación de proyecto generada automáticamente por el motor · estado al cierre: eslabón #311 · 2026-11-08 09:55:29

> **Este documento no se escribe a mano.** Lo genera el comando del motor `tgd_generate_project_docs.py` leyendo la base real `tgd_core.db` de este paquete: la decisión, los criterios, el grafo, los registros, el mayor del almacén de movimientos (aritmética recalculada en código) y cada fila de la bitácora salen de consultas. Si la base no lo dice, el expediente no lo afirma. El generador no conoce el dominio: lo DESCUBRE desde la decisión `ADR-048` (cero whitelists, ADR-012).
>
> GLOBAL_STATE_HASH: `d01db908e4417a31f03d1f66…` · cadena de transacciones: **311 eslabones** · sin cortes.
>
> Integridad: el sha256 de este archivo puede cotejarse tras regenerarlo (determinismo comprobado al publicar: render doble, byte a byte).

## 1. Qué es este proyecto

Un dominio de negocio administrado con el método del taller: **primero la decisión, después el dato**. La política (Gate de la LEY P-CONSTRUCCION-PLANES-001 — Nivel 3 (check 49 GATE-PLAN)) se declaró ANTES de operar, el dominio se fundó POR LA PUERTA como changespec tipada, y desde entonces opera con evidencia viva en la base: 0 proceso(s) autorizado(s), 0 almacén(es), 0 registro(s) de operación, 2 intento(s) bloqueado(s) en preflight, 0 bloqueo(s) del bóker y 1 transacción(es) del dominio en la cadena (1 con `COMMIT VERDE`). No es un guion ensayado: cada cifra de este expediente es una consulta sobre la base.

## 2. La decisión que gobierna el dominio

**ADR-048 — Gate de la LEY P-CONSTRUCCION-PLANES-001 — Nivel 3 (check 49 GATE-PLAN)** · estado: **accepted** · fecha: 2026-11-08 · dominio: proceso

> El patrón con el que esta línea de fases construye planes pasa de MEMORIA GOBERNADA (Nivel 2, bóveda ADR-046) a LEY EXIGIBLE POR EL GATE (Nivel 3): el check 49 GATE-PLAN (tgd_diagnostic_check.py, límite F13) exige desde el changeset #311 que toda fase con eslabones aplicados declare su Parte 0 como hallazgo en audit_findings (el plan nació de lo medido, I1), que cada changeset aplicado quede anclado a una tarea completada de la MISMA fase (prueba de cierre por eslabón, I5) y que las T.11/T.12 estén declaradas (I7) — para cualquier fase que aplique, no solo fases Q (extiende el 45). El umbral protege la historia: nada se exige retroactivamente (precedente 45/46/47 → 289). Una spec de plan sin Parte 0 o sin prueba de cierre es ROJO con la fase/changeset nombrados. Renumeración: 45 DIAG-VERIFIED · 46 FIX-REPORTED · 47 HIJO-VERIFICADO · 48 PARED-PUERTA · 49 GATE-PLAN (CICLO-BROKER queda propuesto para renumeración 50+, F22-Q-T04 deuda DEUDA-F22QT04-02).

## 3. El mapa del dominio (grafo declarado, dibujado desde las aristas)

```
ADR-048 — Gate de la LEY P-CONSTRUCCION-PLANES-001 — Nivel 3 (check 49 GATE-PLAN) (accepted, 2026-11-08)
├── deriva → ADR-046
├── autoriza → P-CONSTRUCCION-PLANES-001
├── afecta → tgd_diagnostic_check.py
└── afecta → tgd_validate.py
```

Procesos autorizados por la decisión:

| Id | Proceso | Rol | Descripción |
|---|---|---|---|

Almacenes del dominio (escritor único declarado y verificado contra el grafo):

| Id | Almacén | Escritor único | Tecnología | Coherencia grafo |
|---|---|---|---|---|

## 4. El mayor del almacén de movimientos y los registros (aritmética en código)

Sin almacén de movimientos con patrón resta/saldo en el dominio.

## 5. Bitácora de operación y ataque (línea de tiempo desde los diarios)

Todo intento — bueno o malo — quedó escrito para siempre (event sourcing; prohibido el DELETE físico):

| # | Fecha y hora | Diario | Agente | Código / veredicto | Detalle |
|---|---|---|---|---|---|
| 1 | 2026-11-08 09:46:49 | preflight (carril A) | agente@f22qt06 | PREFLIGHT_IMPACTO_INVISIBLE | impacto.nodos cita ['ADR-048'] que NO son nodos del grafo (procesos/almacenes/decisiones/entidades declarados) — lo que el grafo no cubre se declara en no_visibles; no se inventa en nodos (ADR-031: citar la respuesta del grafo) |
| 2 | 2026-11-08 09:47:37 | preflight (carril A) | agente@f22qt06 | PREFLIGHT_IMPACTO_TRANSITIVO_INCOMPLETO | la clausura filtrada de lo que esta spec toca contiene ['tgd_amend.py', 'tgd_apply_change.py', 'tgd_audit.py', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py']… (25 de 34) y no están en impacto.nodos_transitivos — citar la respuesta TRANSITIVA del grafo (ADR-035: filtro afecta/implementa/valida/usa, tope 34; la lista completa la calcula la pared) o incluirla en impacto.nodos |
| 3 | 2026-11-08 09:55:29 | transacción (la puerta) | — | #311 aplicado | F22-Q-T06 (Nivel 3 del patrón, taller real (aplicación aprobada)): el gate de la LEY P-CONSTRUCCION-PLANES-001 — check 49 GATE-PLAN (umbral 311): toda fase post-umbral con changesets aplicados declara Parte 0 como hallazgo (I1) y cada eslabón queda anclado a una tarea completada de su fase (I5); T.11/T.12 exigibles para cualquier fase que aplique. ADR-048 accepted + telemetría del patrón + cierre de gobernanza de la tarea. Negativa demostrada en sandbox² (sonda F22-Z-T99 sin Parte 0 → ROJO nombrando la fase; corregida → VERDE). |

## 6. Los changesets que levantaron el proyecto

| # | Fecha y hora | Cambios | Estado | Motivo (extracto) |
|---|---|---|---|---|
| 311 | 2026-11-08 09:55:29 | 6 | aplicado | F22-Q-T06 (Nivel 3 del patrón, taller real (aplicación aprobada)): el gate de la LEY P-CONSTRUCCION-PLANES-001 |

La cadena completa del paquete tiene **311 eslabones** (aplicados y abortados, sin cortes); los abortos documentados son parte del método: la puerta es fail-closed y el diario enseña. Las salidas estructuradas (`changeset_outcome`) de estas transacciones:

| Changeset | Veredicto final | Fecha y hora |
|---|---|---|
| 311 | COMMIT_VERDE | 2026-11-08T09:55:29Z |

## 7. Cómo se levanta y cómo se verifica (sin instalar nada)

```bash
cd <raíz_del_paquete>   # el directorio que contiene 01_Motor_SSoT/
python3 01_Motor_SSoT/tgd_validate.py     # → VEREDICTO: VERDE, exit 0
python3 01_Motor_SSoT/tgd_dict_check.py   # → VEREDICTO: VERDE (diccionario)
python3 01_Motor_SSoT/tgd_generate_project_docs.py \
        --decision ADR-048 --slug ADR-048   # regenera ESTA documentación
```

El paso a paso completo —con los veredictos registrados en la evidencia y las consultas SQL con sus conteos esperados— está en `VERIFICACION_ADR-048.md` (también generado por el motor).

## 8. Características probadas (cada afirmación respaldada por filas de la base)

- **Fail-closed en preflight:** 2 intento(s) rechazado(s) con código estable, fila persistida en `preflight_rejects` (cero daño).
- **Event sourcing íntegro:** 311 eslabones en la cadena de transacciones, sin cortes; nada se borra ni se edita.
