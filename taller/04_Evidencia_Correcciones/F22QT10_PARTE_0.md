# F22-Q-T10 · PARTE 0 — medición antes del plan (I1, ADR-046)

Dictamen previo del evaluador distinto (input obligatorio del pliego):
«Gaps I1/I3/I5 confirmados por WP-6/c. Procede registro + ley.» — Propietario, 2026-11-08.

## M1 · decisions sin columnas de firma
`PRAGMA table_info(decisions)` → id, domain, title, estado, fecha, decision_txt,
nota_enmienda, supersedes, replaced_by. Ni proponente_id ni evaluador_id.
62 decisiones existentes quedarían NULL = «pre-ley» (historia protegida).

## M2 · tasks sin jurisdicción explícita
`PRAGMA table_info(tasks)` → id, fase, objetivo, estado, prioridad, changeset_id,
criterio_completitud, evidencia, motivo_salto. Sin reservada_a. Dos tareas viven
reservadas SOLO por el texto de su criterio: F22-M-02-C11 («DECISIÓN del
Propietario») y F22-M-T05 («decisión documentada del Propietario»).

## M3 · la cadena no registra quién aplica
`PRAGMA table_info(changesets)` → id, ts, motivo, state_hash_before,
state_hash_after, cambios, estado. Sin agente_id. WP-6 A5b de F22-Q-T09-I lo
midió: ninguna capa sabe qué actor propuso/aplicó cada eslabón.

## M4 · el invariante existe SOLO en JEV
trg_jev_evaluador_distinto (changeset #293, ADR-044): RAISE ABORT si
agente_id = evaluado_id — vigila exclusivamente INSERT sobre jev_evaluations.
WP-6/c demostró que decisions/tasks/audit_sessions no tienen equivalente: la
usurpación + auditoría fabricada por el mismo agente terminó VERDE 49/49.

## M5 · el precedente: check 49 GATE-PLAN (F22-Q-T06, ADR-046/048)
Práctica → ley con las MISMAS piezas que esta fase replica: patrón en bóveda
(P-CONSTRUCCION-PLANES-001), ADR-048 accepted, check en
tgd_diagnostic_check.py (límite F13), umbral no retroativo (#311), negativa
demostrada en sandbox² antes de la corrida real única.

## M6 · plan nacido de M1-M5
Changeset de ley con: ADR-050 (accepted) + task F22-Q-T10 de fase propia +
marcado de jurisdicción (C11/M-T05 reservada_a='Propietario', SIN cerrarlas) +
pattern_upsert P-INTEGRIDAD-DECISION-001 (ref ADR-050) + meta_set sello +
contract_sync. Migración v12 idempotente en la puerta (abrir_tx):
decisions.proponente_id/evaluador_id, tasks.reservada_a,
changesets.agente_id. Check 50 INTEGRIDAD-DECISION en tgd_diagnostic_check.py
registrado en tgd_validate.py (CHECKS 49→50).

## Umbral y no-retroactividad
La ley exige desde SU changeset: decisiones/tareas aceptadas o completadas
ANTES del umbral quedan fuera del alcance (NULL = pre-ley). Precedente: el
check 49 protege la historia con umbral 311.

## T.11 · qué NO se midió
No se mide si el evaluador_id que futuras specs declaren es VERDADERO
(distinto actor real) — el sistema verifica que difiera del proponente y del
agente de la sesión del changeset, no la identidad externa del firmante
(canje de firmantes colusos queda fuera; el diario los delata con guard NEW-01
pero no puede refutarlos). Tampoco se exige retroactivamente la historia.

## T.12 · qué cambiaría la conclusión
Umbral retroactivo → ROJO hoy (62 decisiones sin evaluador_id). Sin la
negativa WP-6/c re-ejecutada contra la ley activa, la ley NO puede declararse
existente (I8 aplicado a la propia ley — criterio de completitud de T10).
