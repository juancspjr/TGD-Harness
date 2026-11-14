# ADR-073 (borrador, NO aplicado) · Zona ciega pre-#156 declarada

## Contexto medido
- Changesets totales: 521; con spec persistida: 361; SIN spec: 160.
- Ventana exacta sin spec: changeset #1 a #155 (la persistencia de specs nace en #156).
- Reinsertar esas specs seria RECONSTRUIR evidencia, no recuperarla (prohibicion 2: fabricar el artefacto que un check busca).

## Decision propuesta
Aceptar la zona ciega #1..#155 como TECHO PERMANENTE con ventana declarada y motivo, bajo grandfathering medido (ADR-025/ADR-027 §3). No se reinserta nada. Todo changeset desde #156 viaja con spec anclada (SPEC-ANCLA).

## Candidatos priorizados (evidencia en CANDIDATOS_V_NEXT.json)
[
 {
  "hallazgo": "DEUDA-V8-HISTORIA-NULL",
  "prioridad": "media",
  "prueba": "migración por la puerta con enmienda de historial y límite de umbral"
 },
 {
  "hallazgo": "DEUDA-V82-AVISOS-H7 (88 avisos)",
  "prioridad": "media",
  "prueba": "plan por clase: resolver por domain_bindings en los 3 flujos de semilla"
 },
 {
  "hallazgo": "CRITERIO-VACUO CRIT-066-1",
  "prioridad": "alta",
  "prueba": "re-cotejo fallable + negativa armada en la próxima spec"
 },
 {
  "hallazgo": "CRITERIO-VACUO CRIT-066-2",
  "prioridad": "alta",
  "prueba": "re-cotejo fallable + negativa armada en la próxima spec"
 },
 {
  "hallazgo": "CRITERIO-VACUO CRIT-067-1",
  "prioridad": "alta",
  "prueba": "re-cotejo fallable + negativa armada en la próxima spec"
 },
 {
  "hallazgo": "HASH-AST-311-313-315",
  "prioridad": "baja",
  "prueba": "correr el scan en 3.11/3.13/3.15 y comparar hash_codigo"
 }
]
