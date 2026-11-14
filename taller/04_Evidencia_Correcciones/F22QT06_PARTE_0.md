# F22-Q-T06 · PARTE 0 — el gate del patrón P-CONSTRUCCION-PLANES-001 (Nivel 3)

> **P-CONSTRUCCION-PLANES-001 es LEY** (ADR-046, system_patterns id 94, active,
> severidad alta, scope universal). Este documento es el cumplimiento de **I1**
> ("Parte 0 con tabla verificación→consecuencia ANTES del plan; el plan nace
> de lo medido"). Nada de lo que sigue se ha aplicado todavía: primero esta
> tabla, después sandbox², después la puerta.

## Contexto de esta fase (t0)

El entorno se recicló tras F22-N-T01; el taller en disco quedó en un estado
intermedio huérfano (288 changesets, firma de sesión reciclada). Se restauró
desde el paquete del Propietario `F22NT01_PROYECTO_COMPLETO.zip`
(`01_TALLER_REAL/taller_v13`, verificado por validate con la clave raíz por
canal separado): **baseline GSH `da9df6400ba5aaba…`, 310 changesets, gate
48/48 VERDE ×1** (medido en t7_restore). La restauración NO usó la puerta:
copió el estado publicado por el Propietario (mismo criterio que el restore
de F22-Q-T04, registrado como desviación en su FIX_REPORT).

## 1 · Qué es exigible HOY (medido, 0 mutaciones)

| # | Medida | Valor medido | Qué demuestra |
|---|--------|--------------|---------------|
| M1 | Changesets aplicados post-230 anclados a tarea (`tasks.changeset_id`) | 73 aplicados · 15 con tarea · **58 sin ancla** | la "prueba de cierre por changeset" del pliego NO existe como exigencia — nadie la hace cumplir |
| M2 | Hallazgos `Parte 0` en `audit_findings` | **1** (F22QT05-T11, como T.11) | la práctica I1 existe desde Q-T05 narrada en FIX_REPORTs; el gate no la ve |
| M3 | Hallazgos T.11/T.12 por fase Q | T.11/T.12 × {Q-T04 re-aplicación, Q-T05}; **Q-T06 (diferida) solo T.11** | el check 45 exige T.11/T.12 por fase — el idioma ya existe |
| M4 | Sobre de la spec (`SOBRE_CERRADO`, R3) | {spec_version, motivo, expect_hash, operations, contract_sync, impacto} | la declaración de Parte 0 NO cabe en la spec: vive en el vínculo findings↔fase (idioma M3) |
| M5 | Vínculo findings→changesets | col. `comando` cita changesets (1 caso) | el eslabón prueba es **task.changeset_id**, no el finding |
| M6 | Pliego `tasks.F22-Q-T06` | "check que rechace specs de plan sin Parte 0 o sin prueba de cierre por changeset — Nivel 3 (renumeración 48+)" · criterio: "ROJO ante spec de plan sin Parte 0 y VERDE con ella (negativa demostrada)" | el 48 ya lo tomó N-T01 (PARED-PUERTA); este check es el **49** |

Lectura de la medida: el patrón es LEY con 2 niveles instalados (práctica
narrada Q-T04/Q-T05 + bóveda system_patterns N-T01→Q-T05) y el Nivel 3
(gate) **no existe**: una fase nueva puede aplicar changesets al real sin
Parte 0 medible, sin cerrar sus changesets con tareas y — en el caso de
fases que no son "de diagnóstico" para el check 45 — sin T.11/T.12. El
gate actual es ciego al incumplimiento de la LEY.

## 2 · Capacidad afectada y cómo la valida el gate nuevo

- **Capacidad**: "construcción de planes" — la promesa de ADR-046 de que
  toda fase que aplique changesets al real nace de lo medido (Parte 0),
  cierra cada eslabón (prueba por changeset) y declara sus no-medibles
  (T.11/T.12). Hoy es promesa; el check la vuelve exigible.
- **Check 49 · GATE-PLAN** (familia C07 práctica→gate, ADR-039; vive en
  `tgd_diagnostic_check.py` por el límite F13, precedente 45-48): para toda
  fase post-umbral (311) con changesets aplicados al real, exige en
  `audit_findings` ≥1 hallazgo `Parte 0 · <fase>` (qué midió antes de
  planear) y, por cada changeset aplicado de esa fase, una tarea
  completada/declarada que lo ancle (`tasks.changeset_id`) — más
  re-verificación T.11/T.12 (ya cubiertas por 45 para fases Q; el 49 las
  extiende a cualquier fase que aplique).
- **Negativa (I6, del criterio del pliego)**: sandbox² — fase sintética con
  changeset y SIN hallazgo Parte 0 → check 49 **ROJO nombrando la fase**;
  con el hallazgo insertado → **VERDE**. Y mutación inversa: quitar el
  ancla de tarea de un changeset → ROJO nombrando el changeset.

## 3 · Plan de corrección (SOLO tras aprobar este Parte 0)

1. **Sesión de auditoría viva** (idioma fase 13): hallazgos de la medición
   M1-M6 (Parte 0 de esta fase, registrado como `Parte 0 · F22-Q-T06` +
   T.11/T.12 de la fase) — la fase come de su propio dogfood.
2. **tgd_diagnostic_check.py** — `check_gate_plan` (**49**): umbral 311;
   fases = las que tienen changesets aplicados post-umbral (derivado del
   propio changeset `motivo`, sin tabla nueva); exige Parte 0 y ancla por
   changeset; ROJO nombra fase/changeset exactos.
3. **tgd_validate.py** — registro del check 49 en `CHECKS` (límite F13
   respetado: una línea de registro, precedentes 45-48).
4. **Spec por la puerta (I3)**: ADR-048 (accepted: el gate de la LEY) +
   `pattern_usage_log` P-CONSTRUCCION-PLANES-001 + `task_upsert` F22-Q-T06
   → completada + `meta_set` sello + FIX_REPORT_F22QT06.json + docs
   regeneradas + manifiesto re-firmado (I8).
5. **Corrida única (I4)** sobre el real tras sandbox² A==B (I2).

## 4 · Verificación→consecuencia (la tabla que exige I1)

| Verificación | Cómo se mide | Consecuencia si falla |
|---|---|---|
| El 49 nace ROJO ante fase sin Parte 0 | sandbox²: fase sintética sin hallazgo → ROJO nombra la fase | check ciego → no aplicar |
| El 49 nace VERDE con Parte 0 | insertado el hallazgo → VERDE | negativa incompleta → no aplicar |
| El 49 exige ancla por changeset | quitar `tasks.changeset_id` en sandbox² → ROJO nombra el changeset | exigencia muerta → no aplicar |
| Umbral protege lo existente | 20 changesets post-288 NO exigibles retroactivamente; exigencia desde #311 | regresión de historia → no aplicar |
| Gate sube 48→49 sin romper los 48 | `tgd_validate.py` ×2 → VERDE 49/49 | regresión → no aplicar |
| Sandbox² == real | GSH sandbox² tras corrida única == GSH real | A≠B → no aplicar |
| Sin fuga de clave | barrido del ZIP: 0 apariciones nuevas (la pre-existente F22-C declarada) | fuga nueva → no publicar |

## 5 · Riesgos y mitigación (declarados antes de tocar)

- **Derivar la fase del `motivo` es texto**: el changeset ya declara su fase
  en el motivo (formato `F22-…-Txx (…)`); el check la extrae por patrón
  `F\d2[-\w]*` del propio changeset y solo exige sobre fases post-umbral.
  Si un motivo no casa el patrón, el changeset se agrupa bajo "SIN-FASE" y
  es ROJO (fail-closed: un changeset sin fase rastreable no cierra).
- **Un changeset, varias fases hermanas**: el ancla exige que la tarea que
  cierra el changeset pertenezca a la MISMA fase declarada por el motivo
  (coherencia task.fase == fase del changeset); si difiere, ROJO nombra
  ambos.
- **F13**: el check vive en `tgd_diagnostic_check.py` (267→~340 líneas);
  `tgd_validate.py` solo gana el registro (línea única, precedente 45-48).

## 6 · T.11 / T.12 (declaradas ANTES de aplicar — el check 49 las exige)

- **T.11 (qué NO se midió)**: no se mide si la Parte 0 histórica (Q-T04,
  Q-T05, N-T01) fue VERDADERAMENTE ejecutada antes de planear — solo que
  existe el hallazgo/documento; el gate lee declaraciones, no ejecuta el
  pasado. No se mide tampoco la calidad del contenido del Parte 0 (una fila
  con texto vacío cumple el mínimo estructural).
- **T.12 (qué cambiaría la conclusión)**: si el umbral se moviera a <311
  (exigencia retroactiva), el gate sería ROJO hoy (58 changesets sin ancla
  post-230; 6 sin ancla post-288) — la conclusión "el taller está conforme"
  depende del umbral 311 declarado en este Parte 0 y anclado en el check.
