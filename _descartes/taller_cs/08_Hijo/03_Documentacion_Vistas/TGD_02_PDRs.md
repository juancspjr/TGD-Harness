# TGD — Registros de Decisión de Proceso y Producto (PDRs)

> Vista generada automáticamente desde `tgd_core.db` (ADR-010: SSoT). Prohibido editar a mano: la vista se regenera.
>
> GLOBAL_STATE_HASH: `a53f14a9d59e9e0d633f6ee5d5df7349eb016234f1686c114ec975d9659d3c19` · 14 registros · 0 criterios verificables

## Índice

| Registro | Decisión | Estado | Criterios |
|---|---|---|---|
| ADR-055 | La llave del hijo nace en la máquina del adoptante | accepted | 0 |
| ADR-060 | Ciclo de 7 puertas con registro exigible | accepted | 0 |
| ADR-063 | Checks del ciclo y certeza exigibles por el gate | accepted | 0 |
| ADR-102 | Adopción de la memoria evolutiva heredada (bóveda 30 patrones) | accepted | 0 |
| ADR-104 | V3-D1 (F5): la zona ciega histórica queda aceptada como límite permanente | accepted | 0 |
| ADR-105 | V3-D2 (F5): los dos diarios de auditoría declarados consultables | accepted | 0 |
| ADR-106 | V3-D3/D4 (F5): 12 propuestas de patrón aceptadas y deudas por fichas | accepted | 0 |
| ADR-110 | Los 8 Refuerzos R1-R8 del Propietario (ley de arranque) | accepted | 0 |
| ADR-1100 | Los 8 Refuerzos del Propietario: ley de la instalación V3 | accepted | 0 |
| ADR-1101 | Capacidades por declaración-probación-naturalización (carril B) | accepted | 0 |
| ADR-1102 | La ley se demuestra EN VIVO al instalar (no como anexo) | accepted | 0 |
| PDR-005 | Procedencia del motor (PDR-005) | accepted | 0 |
| PDR-009 | Procedencia del motor (PDR-009) | accepted | 0 |
| PDR-011 | Procedencia del motor (PDR-011) | accepted | 0 |

## ADR-055 — La llave del hijo nace en la máquina del adoptante

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** La clave raíz del núcleo nace en INSTALAR.sh con 256 bits criptográficos y NO viaja en ningún zip: sin ella el motor no arranca (fail-closed). Se materializa como ADR-103 en la semilla heredada.

## ADR-060 — Ciclo de 7 puertas con registro exigible

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** proceso

**Decisión.** Cada tarea recorre G0..G6 con >=4 filas en audit_reasoning (CRIT-060-1/2).

## ADR-063 — Checks del ciclo y certeza exigibles por el gate

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** proceso

**Decisión.** CICLO-7-PUERTAS y CERTEZA-SIN-NULL viajan en el validate del motor V8 (CRIT-063-1).

## ADR-102 — Adopción de la memoria evolutiva heredada (bóveda 30 patrones)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Este hijo adopta la memoria evolutiva heredada del motor de gobernanza: siembra de los 30 patrones de la bóveda por tgd_memory --semilla con autorización de ESTA decisión; la memoria consulta, nunca ejecuta (RI-8). Posteriormente se completarán los 42 del padre por la puerta (pattern_upsert) con procedencia declarada.

## ADR-104 — V3-D1 (F5): la zona ciega histórica queda aceptada como límite permanente

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** La zona ciega histórica (catorce marcadores de época huérfanos) queda aceptada como límite permanente (PDR-042): no se fabrica historial; lo sellado por el hash global en cada cierre queda sellado.

## ADR-105 — V3-D2 (F5): los dos diarios de auditoría declarados consultables

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Los dos diarios de auditoría pura quedan declarados consultables con sus dos capabilities lógicas (PDR-043/PDR-044): se consultan, no se mutan.

## ADR-106 — V3-D3/D4 (F5): 12 propuestas de patrón aceptadas y deudas por fichas

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Las 12 propuestas de patrón acumuladas del árbitro fueron aceptadas contra el código local (PAT-FORM-CHAIN-001 diverge 8×: la variante es real, no ruido) — memoria de aprendizaje encendida; las deudas dictaminadas se aplican por lote de fichas, cada una en su propia changespec (S0-S6).

## ADR-110 — Los 8 Refuerzos R1-R8 del Propietario (ley de arranque)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Ley de arranque del núcleo V3: al arrancar, el core coteja su huella (R1), su entorno (R2), su stack (R3), su aislamiento (R4), la autorización de cambio (R5), el sandbox como evidencia (R6), el blast radius (R7) y el manual del agente (R8). Se materializa como ADR-1100/1101/1102 en la ley V3.

## ADR-1100 — Los 8 Refuerzos del Propietario: ley de la instalación V3

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** R1 Auto-integridad: al arrancar, el core coteja la huella SHA-256 de su propio código contra el baseline sellado en REFUERZOS_ANCLA al instalar; si difiere, se APAGA con MOTOR_CORRUPTO — no hay modo tolerante. R2 Entorno stdlib-only: el intérprete del juez no lleva paquetes externos (tree_sitter etc.); si los hay, se apaga con ENTORNO_CONTAMINADO. R3 Declaración de stack: el core conoce el stack del adoptante (STACK_DECLARED); una operación que asuma otro stack se rechaza con STACK_INCONSISTENTE. R4 Aislamiento de absorción: las herramientas de absorción (rayox, tree-sitter) corren en venv propio; el core solo recibe JSON de resultado; si importa algo del proyecto, aborta con ABSORCION_FUERA_VENV. R5 Autorización de cambio de motor: cambiar UNA línea del motor exige MOTOR_CHANGE_AUTHORIZED en el entorno — variable que SOLO el Propietario puede poner; sin ella, MOTOR_CHANGE_UNAUTHORIZED. R6 Sandbox mide, no aprueba: el JSON del sandbox es evidencia para el Propietario, no llave de aplicación; la autoaprobación se rechaza con SANDBOX_NO_AUTOAPRUEBA. R7 Blast radius calculado: el impacto de un cambio lo calcula el core contra el grafo real (1-hop + transitivo); omitirlo o mentirlo es IMPACTO_INCOMPLETO. R8 Manual del agente: el agente opera con MANUAL_AGENTE.md (los tres planos: Core / Proyecto / Absorción) y acusa lectura; sin él, MANUAL_NO_LEIDO.

## ADR-1101 — Capacidades por declaración-probación-naturalización (carril B)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Nada está permitido por defecto: toda extensión (skill/MCP/plugin/clone) entra por capability_declare ante el broker zero-trust con contrato operativo (comandos permitidos, recursos, destructivo, reconstrucción, entorno); probación en sandbox (red solo si el contrato la declara; base, motor y material criptográfico son ruta excluida SIEMPRE); naturalización con decisión accepted del Nivel 1; uso con token temporal monouso. Todo bloqueo y toda ejecución dejan fila en broker_events: la auditoría de quién ejecutó qué es una query.

## ADR-1102 — La ley se demuestra EN VIVO al instalar (no como anexo)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** El instalador V3 demuestra los refuerzos ANTES del alta: sella el baseline R1, siembra esta ley por la puerta, y PRUEBA el sistema en vivo — spec ilegal RECHAZADA y persistida en el dataset de intentos peligrosos (negativa cazada), spec legal APLICADA por la puerta (positiva), arranque R1-R8 VERDE. Sin esas pruebas la instalación NO se declara completa y el activador ABORTA (fail-closed). El PDF de T20 queda como respaldo documental; la ley vive en la instalación.

## PDR-005 — Procedencia del motor (PDR-005)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Diario de entregables del taller. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## PDR-009 — Procedencia del motor (PDR-009)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Baterías f11c del motor. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## PDR-011 — Procedencia del motor (PDR-011)

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Flujo de impacto y adaptación de enmiendas. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

