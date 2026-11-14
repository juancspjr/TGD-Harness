# PROYECTO F22QT05_BOVEDA — Expediente del dominio

### Documentación de proyecto generada automáticamente por el motor · estado al cierre: eslabón #304 · 2026-11-08 04:28:19

> **Este documento no se escribe a mano.** Lo genera el comando del motor `tgd_generate_project_docs.py` leyendo la base real `tgd_core.db` de este paquete: la decisión, los criterios, el grafo, los registros, el mayor del almacén de movimientos (aritmética recalculada en código) y cada fila de la bitácora salen de consultas. Si la base no lo dice, el expediente no lo afirma. El generador no conoce el dominio: lo DESCUBRE desde la decisión `ADR-046` (cero whitelists, ADR-012).
>
> GLOBAL_STATE_HASH: `3a560d3b477700ae98ddc258…` · cadena de transacciones: **304 eslabones** · sin cortes.
>
> Integridad: el sha256 de este archivo puede cotejarse tras regenerarlo (determinismo comprobado al publicar: render doble, byte a byte).

## 1. Qué es este proyecto

Un dominio de negocio administrado con el método del taller: **primero la decisión, después el dato**. La política (Bóveda del patrón P-CONSTRUCCION-PLANES — Nivel 2 de instalación (con hotfix del check 46)) se declaró ANTES de operar, el dominio se fundó POR LA PUERTA como changespec tipada, y desde entonces opera con evidencia viva en la base: 1 proceso(s) autorizado(s), 0 almacén(es), 0 registro(s) de operación, 0 intento(s) bloqueado(s) en preflight, 0 bloqueo(s) del bóker y 1 transacción(es) del dominio en la cadena (1 con `COMMIT VERDE`). No es un guion ensayado: cada cifra de este expediente es una consulta sobre la base.

## 2. La decisión que gobierna el dominio

**ADR-046 — Bóveda del patrón P-CONSTRUCCION-PLANES — Nivel 2 de instalación (con hotfix del check 46)** · estado: **accepted** · fecha: 2026-11-08 · dominio: proceso

> El patrón con el que esta línea de fases construye planes (Parte 0 verificación→consecuencia, sandbox² A==B, puerta, corrida única, 0 retiradas, negativas, T.11/T.12, FIX_REPORT antes de publicar) pasa de práctica narrada a MEMORIA GOBERNADA: system_patterns con invariantes I1-I8 y Anexo de Evidencia verificable (battery_proof). En la misma decisión: el check 46 FIX-REPORTED se corrige para registrar por GLOB todo FIX_REPORT_*.json (la lista fija dejaba ciego el gate ante reportes nuevos — medido). El Nivel 3 (gate que rechace specs de plan sin Parte 0, check 48) es F22-Q-T06.

## 3. El mapa del dominio (grafo declarado, dibujado desde las aristas)

```
ADR-046 — Bóveda del patrón P-CONSTRUCCION-PLANES — Nivel 2 de instalación (con hotfix del check 46) (accepted, 2026-11-08)
├── deriva → ADR-043
├── deriva → CRIT:ROLE_SIMULATED
├── autoriza → ORQ-FLUJO-SECUENCIAL
└── autoriza → P4.3 — Revisor adversarial · rol: Hacker / Revisor
    ├── afecta → P6.1
    │   ├── valida → D1
    │   └── valida → D3
    └── deriva → PDR-002
```

Procesos autorizados por la decisión:

| Id | Proceso | Rol | Descripción |
|---|---|---|---|
| P4.3 | Revisor adversarial | Hacker / Revisor | Absorbe el contexto acumulado, revisa la ejecución y el diseño, objeta con evidencia; su disenso se registra en el acta. |

Almacenes del dominio (escritor único declarado y verificado contra el grafo):

| Id | Almacén | Escritor único | Tecnología | Coherencia grafo |
|---|---|---|---|---|

Flujos del dominio:

| Nivel | Origen | Destino | Etiqueta | Carga (átomos) | Estado |
|---|---|---|---|---|---|
| 2 | D3 | P6.1 | contratos | { contrato_archivo } | active |
| 2 | P4 | P6.1 | diff del ciclo | diff | active |
| 2 | D1 | P6.1 | criterios vigentes | { criterio_verificable } | active |
| 2 | D5 | P6.1 | respaldo de claims | { entrada_evidencia } | active |
| 2 | P6.1 | P6.2 | defectos con código | { defecto } | active |
| 3 | P4.2 | P4.3 | diseño del test | { criterio_verificable } | active |
| 3 | P4.3 | P6 | objeciones + disenso | { objecion } | deprecated |
| 3 | P4.3 | P5 | claims + artefactos | { claim + artefacto + sha256_hex } | active |
| 3 | P4.3 | P6.1 | objeciones + disenso | { objecion } | active |

## 4. El mayor del almacén de movimientos y los registros (aritmética en código)

Sin almacén de movimientos con patrón resta/saldo en el dominio.

Las changespecs del dominio (las declaraciones, tal como viajan con el proyecto):

| Archivo | Motivo declarado |
|---|---|
| spec_qt05_02_boveda_patron.json | F22-Q-T05 (T02, taller real (aplicación aprobada)): BÓVEDA del patrón P-CONSTRUCCION-PLANES (Nivel 2 de instalación): AD |
| spec_qt05_03_gobernanza.json | F22-Q-T05 (T03, taller real (aplicación aprobada)): cierre de la gobernanza de la fase — T01 (hotfix) y T02 (bóveda) com |

## 5. Bitácora de operación y ataque (línea de tiempo desde los diarios)

Todo intento — bueno o malo — quedó escrito para siempre (event sourcing; prohibido el DELETE físico):

| # | Fecha y hora | Diario | Agente | Código / veredicto | Detalle |
|---|---|---|---|---|---|
| 1 | 2026-11-08 04:28:19 | transacción (la puerta) | — | #303 aplicado | F22-Q-T05 (T02, taller real (aplicación aprobada)): BÓVEDA del patrón P-CONSTRUCCION-PLANES (Nivel 2 de instalación): ADR-046 lo autoriza como accepted y pattern_upsert lo registra en system_patterns con los invariantes I1-I8 en su forma canónica, Anexo de Evidencia como battery_proof (log bajo 04_Evidencia_Correcciones) y fuente_verificada con changeset real. Nivel 3 (gate, check 48) queda para F22-Q-T06. |

## 6. Los changesets que levantaron el proyecto

| # | Fecha y hora | Cambios | Estado | Motivo (extracto) |
|---|---|---|---|---|
| 303 | 2026-11-08 04:28:19 | 3 | aplicado | F22-Q-T05 (T02, taller real (aplicación aprobada)): BÓVEDA del patrón P-CONSTRUCCION-PLANES (Nivel 2 de instal |

La cadena completa del paquete tiene **304 eslabones** (aplicados y abortados, sin cortes); los abortos documentados son parte del método: la puerta es fail-closed y el diario enseña. Las salidas estructuradas (`changeset_outcome`) de estas transacciones:

| Changeset | Veredicto final | Fecha y hora |
|---|---|---|
| 303 | COMMIT_VERDE | 2026-11-08T04:28:19Z |

## 7. Cómo se levanta y cómo se verifica (sin instalar nada)

```bash
cd <raíz_del_paquete>   # el directorio que contiene 01_Motor_SSoT/
python3 01_Motor_SSoT/tgd_validate.py     # → VEREDICTO: VERDE, exit 0
python3 01_Motor_SSoT/tgd_dict_check.py   # → VEREDICTO: VERDE (diccionario)
python3 01_Motor_SSoT/tgd_generate_project_docs.py \
        --decision ADR-046 --slug F22QT05_BOVEDA \
        --specs ../../../../../../tmp/f22qt05/specs_real_b   # regenera ESTA documentación
```

El paso a paso completo —con los veredictos registrados en la evidencia y las consultas SQL con sus conteos esperados— está en `VERIFICACION_F22QT05_BOVEDA.md` (también generado por el motor).

## 8. Características probadas (cada afirmación respaldada por filas de la base)

- **Event sourcing íntegro:** 304 eslabones en la cadena de transacciones, sin cortes; nada se borra ni se edita.
