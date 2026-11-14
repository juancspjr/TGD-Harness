# TGD — Registros de Decisión de Arquitectura (ADRs)

> Vista generada automáticamente desde `tgd_core.db` (ADR-010: SSoT). Prohibido editar a mano: la vista se regenera.
>
> GLOBAL_STATE_HASH: `a53f14a9d59e9e0d633f6ee5d5df7349eb016234f1686c114ec975d9659d3c19` · 38 registros · 4 criterios verificables

## Índice

| Registro | Decisión | Estado | Criterios |
|---|---|---|---|
| ADR-000 | SSoT de gobernanza (raíz) | accepted | 0 |
| ADR-001 | Procedencia del motor (ADR-001) | accepted | 0 |
| ADR-002 | Procedencia del motor (ADR-002) | accepted | 0 |
| ADR-003 | Procedencia del motor (ADR-003) | accepted | 0 |
| ADR-004 | Procedencia del motor (ADR-004) | accepted | 0 |
| ADR-006 | Ref de contrato del nucleo (ADR-006) | accepted | 0 |
| ADR-009 | Ref de contrato del nucleo (ADR-009) | accepted | 0 |
| ADR-010 | Procedencia del motor (ADR-010) | accepted | 0 |
| ADR-011 | Procedencia del motor (ADR-011) | accepted | 0 |
| ADR-012 | Procedencia del motor (ADR-012) | accepted | 0 |
| ADR-013 | Procedencia del motor (ADR-013) | accepted | 0 |
| ADR-014 | Procedencia del motor (ADR-014) | accepted | 0 |
| ADR-015 | Procedencia del motor (ADR-015) | accepted | 0 |
| ADR-016 | Procedencia del motor (ADR-016) | accepted | 0 |
| ADR-017 | Procedencia del motor (ADR-017) | accepted | 0 |
| ADR-018 | Procedencia del motor (ADR-018) | accepted | 0 |
| ADR-019 | Procedencia del motor (ADR-019) | accepted | 0 |
| ADR-020 | Procedencia del motor (ADR-020) | accepted | 0 |
| ADR-021 | Procedencia del motor (ADR-021) | accepted | 0 |
| ADR-024 | Procedencia del motor (ADR-024) | accepted | 0 |
| ADR-026 | Procedencia del motor (ADR-026) | accepted | 0 |
| ADR-027 | Procedencia del motor (ADR-027) | accepted | 0 |
| ADR-028 | Procedencia del motor (ADR-028) | accepted | 0 |
| ADR-033 | Procedencia del motor (ADR-033) | accepted | 0 |
| ADR-037 | Procedencia del motor (ADR-037) | accepted | 0 |
| ADR-038 | Procedencia del motor (ADR-038) | accepted | 0 |
| ADR-039 | Procedencia del motor (ADR-039) | accepted | 0 |
| ADR-043 | Procedencia del motor (ADR-043) | accepted | 0 |
| ADR-046 | Procedencia del motor (ADR-046) | accepted | 0 |
| ADR-047 | Procedencia del motor (ADR-047) | accepted | 0 |
| ADR-048 | Procedencia del motor (ADR-048) | accepted | 0 |
| ADR-051 | Procedencia del motor (ADR-051) | accepted | 0 |
| ADR-066 | Hash AST del árbitro y proof ligado al estado | accepted | 0 |
| ADR-100 | Sistema agnóstico de decisiones gobernado por TGD | accepted | 1 |
| ADR-101 | Red de conexiones y navegación del agente | accepted | 1 |
| ADR-103 | ADR-055 (V3-P3/F3): la llave del hijo nace en la máquina del adoptante | accepted | 0 |
| ADR-107 | Nodos operativos del sistema agnóstico (gate, juez, grafo, evidencia) | accepted | 1 |
| ADR-108 | Límites de contrato y fan-out máximo (F13) | accepted | 1 |

## ADR-000 — SSoT de gobernanza (raíz)

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** arquitectura

**Decisión.** Raíz citada por contratos del motor (tgd_seed_data y otros la referencian como ref_nivel1 primera).

## ADR-001 — Procedencia del motor (ADR-001)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Registro de decisiones con id estable. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-002 — Procedencia del motor (ADR-002)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Sin números a mano: cada cifra declarada se recalcula desde la base. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-003 — Procedencia del motor (ADR-003)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Contratos generados automáticamente por AST (tgd_contract_scan). — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-004 — Procedencia del motor (ADR-004)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Grafo sin huérfanos (GRAPH_ORPHAN): todo nodo declarado conectado. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-006 — Ref de contrato del nucleo (ADR-006)

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** arquitectura

**Decisión.** Siembra V8: la semilla V7 no incluía esta decisión que los contratos del nucleo citan (H06: extremos declarados).

## ADR-009 — Ref de contrato del nucleo (ADR-009)

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** arquitectura

**Decisión.** Siembra V8: la semilla V7 no incluía esta decisión que los contratos del nucleo citan (H06: extremos declarados).

## ADR-010 — Procedencia del motor (ADR-010)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** SSoT relacional: la base es la única fuente de verdad. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-011 — Procedencia del motor (ADR-011)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Gate de absorción de herramientas externas. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-012 — Procedencia del motor (ADR-012)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Operador de enmienda (tgd_amend) como única puerta. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-013 — Procedencia del motor (ADR-013)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Escritores declarados en store_writers. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-014 — Procedencia del motor (ADR-014)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Límites y raíz de confianza del motor. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-015 — Procedencia del motor (ADR-015)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Guard total + token TX_OWNER + sello application_id. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-016 — Procedencia del motor (ADR-016)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Onboarding por Skill (fase F). — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-017 — Procedencia del motor (ADR-017)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** SCHEMA_V3 y bindings de dominio. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-018 — Procedencia del motor (ADR-018)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Memoria evolutiva (system_patterns + bóveda). — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-019 — Procedencia del motor (ADR-019)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Telemetría de uso de patrones. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-020 — Procedencia del motor (ADR-020)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Vistas deterministas regenerables del SSoT. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-021 — Procedencia del motor (ADR-021)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Diario de auditoría (audit_sessions/findings/reasoning). — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-024 — Procedencia del motor (ADR-024)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Provenance en audit_findings. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-026 — Procedencia del motor (ADR-026)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Pared preflight (D13P) antes de la puerta. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-027 — Procedencia del motor (ADR-027)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Árbitro de patrones de forma (F16). — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-028 — Procedencia del motor (ADR-028)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Contratos del vaciador evolutivo NEW-E. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-033 — Procedencia del motor (ADR-033)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Auto-derivación del grafo de criterios y módulos. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-037 — Procedencia del motor (ADR-037)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Enum v9 de tipo_arista 'usa' y su re-derivación. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-038 — Procedencia del motor (ADR-038)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Observabilidad: deliverables, derivaciones, conteos. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-039 — Procedencia del motor (ADR-039)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Ancla de diarios y CONNECTIONS_INDEX. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-043 — Procedencia del motor (ADR-043)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Bóker de permisos zero trust (carril B). — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-046 — Procedencia del motor (ADR-046)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Gate de planes Parte 0 + FIX_REPORT. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-047 — Procedencia del motor (ADR-047)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Pared-puerta conformes (formas declaradas). — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-048 — Procedencia del motor (ADR-048)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Eslabones anclados a tareas completadas. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-051 — Procedencia del motor (ADR-051)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Adversarialidad del motor como ley (battery_proof). — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## ADR-066 — Hash AST del árbitro y proof ligado al estado

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** arquitectura

**Decisión.** Contratos con AST hash; battery_proof.gsh ligado al changeset (CRIT-066-1/2).

## ADR-100 — Sistema agnóstico de decisiones gobernado por TGD

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** La fuente única de verdad de este proyecto es relacional y agnística de dominio: todo cambio pasa por la puerta (carril A) o por el bóker declarado (carril B); el motor TGD es stack-agnóstico y el dominio del adoptante se declara en decisiones y bindings, nunca se re-implementa en el árbol del motor.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRI-GATE` | Toda objeción del Propietario se resuelve con evidencia del SSoT o se declara deuda | bloqueante | cotejo del registro de objeciones contra evidencia DECLARADA |

## ADR-101 — Red de conexiones y navegación del agente

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** El agente navega el sistema por la red de conexiones declaradas (productor→consumidores→alimenta_gate, CONNECTIONS_INDEX) y el grafo de derivaciones; activa procesos paralelos en sandbox ANTES de cualquier riesgo que dañe los principios del core. SLA de conflictos humanos: 72 horas con fallback de escalado a la cola humana — el flujo decae, no el sistema; un conflicto sin respuesta jamás congela el proyecto.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRI-SLA` | SLA de conflictos humanos: 72 horas con fallback de escalado — el flujo decae, no el sistema | bloqueante | conteo de conflictos abiertos > 72h sobre la cola humana |

## ADR-103 — ADR-055 (V3-P3/F3): la llave del hijo nace en la máquina del adoptante

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** La llave raíz del hijo nace en la máquina del adoptante al instalar (secrets.token_hex(32)); el instalador dual (sh/ps1) no transporta claves; la activación re-sella el manifiesto. Los tests de ejecución del propio gate son efímeros: se regeneran por ciclo en sandbox (no son código de producto) y el gate se prueba con un doble en memoria — el caso base del testeador. Medido en V3-F3: hijo VERDE 51/51 ×2 con GSH determinista, invariante a la clave que firma.

## ADR-107 — Nodos operativos del sistema agnóstico (gate, juez, grafo, evidencia)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** El sistema agnóstico declara sus nodos operativos: grafo de derivaciones sincronizado (GRAPH_SYNC_STALE: ante la duda corren TODOS los tests), evidencia estable fuente única de reconstrucción, gate de absorción (todo MCP con capacidad pasa por el Gate de Absorción: la skill entra por protocolo, el MCP por la puerta trasera está prohibido), y despliegue donde el registro inicial de skills y decisiones se llena en N0/N1 antes de encender el gate.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRI-FAIL` | Fail-closed: divergencia grafo↔SSoT aborta la publicación; ante la duda corren TODOS los tests | bloqueante | diff grafo derivado vs aristas vivas en el changeset |

## ADR-108 — Límites de contrato y fan-out máximo (F13)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** arquitectura

**Decisión.** Los contratos del motor respetan el límite F13 (48 KB por módulo) y declaran fan-out máximo con criterio verificable: un archivo no puede arrastrar medio proyecto sin que el cotejo lo note.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRI-FAN` | Fan-out de un nodo ≤ límite declarado; exceso → refactor por división (precedente F13) | bloqueante | conteo de aristas por nodo vs límite del criterio |

