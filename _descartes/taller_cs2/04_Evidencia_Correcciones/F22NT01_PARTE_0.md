# F22-N-T01 · PARTE 0 — Tabla de verificación I1 y plan de corrección de H2

> **P-CONSTRUCCION-PLANES-001 es LEY** (ADR-046, system_patterns id 94, active,
> severidad alta, scope universal). Este documento es el cumplimiento de **I1**
> ("Parte 0 con tabla verificación→consecuencia ANTES del plan; el plan nace de
> lo medido"). Nada de lo que sigue se ha aplicado todavía: primero esta tabla,
> después sandbox², después la puerta.

## 1 · El bug H2, medido

H2 = discrepancia entre la **pared** (preflight R6/R7, `tgd_preflight.py`) y la
**puerta** (ops de `tgd_amend.py` / `tgd_telemetry.py`): la pared valida
**presencia de claves** por operación (derivadas por AST de la fuente de la
puerta — `_claves_por_operacion()`, línea 143 de `tgd_preflight.py`), pero
**jamás valida el TIPO del valor**. La puerta itera payloads como **listas de
dicts** (`debts`, `criteria`, `entities`, `elements`, `literals`, `patrones`,
`tareas`, `edges`). Consecuencia medida (t1, sandbox², GSH 3a560d3b…):

| # | Sonda | Pared | Puerta | Código estable |
|---|-------|-------|--------|----------------|
| A1 | `debt_insert` con `debts` = dict | APROBADO | TypeError `string indices must be integers` | NO |
| A2 | `entity_upsert` con `entities` = dict | APROBADO | TypeError ídem | NO |
| A3 | `criteria_insert` con `criteria` = dict | APROBADO | TypeError ídem | NO |
| B1 | `criteria_insert` con `suffix` (sin `criteria`) | **RECHAZADO** `PREFLIGHT_OP_CLAVES_CERRADAS` | ruta legítima (línea 68 `tgd_amend.py`) | — |
| B2 | `process_insert` con `suffix` (sin `level/name/description`) | **RECHAZADO** `PREFLIGHT_OP_CLAVES_CERRADAS` | ruta legítima (línea 82) | — |
| C1 | `debt_insert` canónico (lista) | APROBADO | COMMIT | SÍ |

Lectura de la medida:
- **Dirección A (dict pasa la pared)**: el agente recibe un traceback de
  `TypeError` (Python crudo) en vez de un rechazo pedagógico con `code`
  estable — la promesa del contrato §2.3 ("el LLM no necesita buscar nada")
  se rompe para toda malformación de tipo. Además el traceback expone código
  interno de la puerta (superficie de filtración para un atacante que tantea
  la forma de las ops).
- **Dirección B (la pared es más estrecha que la puerta)**: las rutas de
  enmienda `suffix` (`criteria_insert`/`process_insert`, la antigua
  `criteria_amend` fusionada) son **imposibles de usar por spec**: la pared
  exige claves que esa rama no lee, y como la puerta re-ejecuta la pared
  (PREFLIGHT_GATE_OBLIGATORIO), no existe bypass. Ruta de enmienda muerta.
- **C**: la forma canónica funciona — el sistema no está roto para lo
  existente; H2 es un **hardening de la triada** (pared→puerta→gate), no una
  emergencia.

## 2 · Capacidad afectada y cómo la valida el gate

- **Capacidad**: "especificación por contrato" — la promesa de que una spec
  malformada recibe rechazo tipado en la **pared**, ANTES de gastar una
  transacción y sin exponer código interno. Esta capacidad la cumple hoy R6/R7
  para claves fantasma; H2 extiende lo mismo a **formas** (tipos).
- **Check que lo valida**: el criterio de completitud de la propia tarea en
  `tasks` (id `F22-N-T01`) exige "**declaración cerrada de formas por op +
  check de conformidad + VERDE ×2**". La declaración de formas por op será
  parte del código de la pared (derivada, no copiada: la fuente única es la
  puerta — mismo principio del AST actual); el **check de conformidad** será
  el check **48** del validate: parejas (pared, puerta) coherentes por op —
  cierre la familia de la matriz C07 práctica→gate (ADR-039) y del patrón
  P-CONSTRUCCION-PLANES-001 (canonical_shape {requeridos, opcionales} ya lo
  modela a nivel de patrón).
- **Prueba (I6, negativas)**: re-ejecutar las 5 sondas del diagnóstico en el
  sandbox² corregido: A1–A3 deben pasar a **RECHAZADO tipificado** en la pared
  (código `PREFLIGHT_OP_FORMA_INVALIDA`), B1–B2 a **APROBADO+COMMIT** (la
  ruta suffix queda viva), C1 sigue VERDE. Gate 47/47 → **48/48** (check 48
  nace activo).

## 3 · Plan de corrección (lo que se hará SOLO tras aprobar este Parte 0)

1. **tgd_preflight.py** — nueva regla R6b tras R6/R7 en `validar_spec`:
   `FORMAS_POR_OP` (dict de listas-de-payload esperadas por op, con nombre de
   campo) se deriva de la MISMA fuente (AST sobre `tgd_amend.py`:
   `for x in op["<campo>"]` en cuerpo no condicional = lista esperada), y las
   rutas `suffix` hacen el campo opcional si el AST lo ve leído en la rama.
   Rechazo `PREFLIGHT_OP_FORMA_INVALIDA` con detalle pedagógico (campo,
   tipo recibido, tipo esperado). Nada de validación de tipos genérica: solo
   lista-vs-no-lista en los campos que la puerta itera (respeto al overfit:
   la pared solo conoce lo que la puerta declara).
2. **tgd_diagnostic_check.py** — `check_pared_puerta_conformes` (**48**):
   re-deriva `OPERACIONES_VALIDAS` y `FORMAS_POR_OP` del AST de la puerta y
   las coteja contra lo que la pared declaró al importar (drift pared↔puerta
   = ROJO con la op divergente nombrada). Cierra el hueco estructural: si
   alguien añade una op a la puerta y olvida la pared, el gate lo nombra.
3. **Spec por la puerta** (I3): ADR-047 (hardening H2, accepted) +
   `pattern_usage_log` P-CONSTRUCCION-PLANES-001 + `task_upsert` transición
   F22-N-T01 `saltada_con_declaracion` → `completada` + FIX_REPORT_F22N.json
   en la raíz + docs regeneradas + manifiesto re-firmado (I8).
4. **Corrida única** (I4) sobre el real tras sandbox² A==B (I2) completo.

## 4 · Verificación→consecuencia (la tabla que exige I1)

| Verificación | Cómo se mide | Consecuencia si falla |
|---|---|---|
| La pared rechaza dict donde espera lista | Sondas A1–A3 → `PREFLIGHT_OP_FORMA_INVALIDA`, sin traceback Python | H2 dirección A NO resuelto → no aplicar |
| La pared acepta la ruta suffix | Sondas B1–B2 → APROBADO + COMMIT por la puerta | H2 dirección B NO resuelto → no aplicar |
| El control canónico no regresa | Sonda C1 → APROBADO + COMMIT | Regresión → no aplicar |
| Gate sube 47→48 sin romper los 47 | `tgd_validate.py` ×2 → VERDE 48/48 | Regresión de checks → no aplicar |
| Pared y puerta sin drift | Check 48 VERDE + negativa (mutar sandbox: quitar una op de la pared → ROJO nombrando la op) | Check ciego → no aplicar |
| Sandbox² == real tras corrección | GSH literal idéntico tras corrida única | A≠B → no aplicar |
| Sin fuga de clave | Barrido del ZIP + blobs del bundle: 0 apariciones nuevas (la pre-existente F22-C declarada) | Fuga nueva → no publicar |

## 5 · Riesgos y mitigación (declarados antes de tocar)

- **Deriva por AST más frágil**: la detección de "campo iterado como lista"
  por AST puede perder formas exóticas (comprensiones). Mitigación: la
  negativa del check 48 (mutación de la pared en sandbox) + la lista de ops
  cubiertas queda declarada en el FIX_REPORT.
- **La pared más permisiva (B) amplía superficie**: aceptar `suffix` sin las
  claves canónicas solo vale porque la puerta lo procesa; el detalle del
  rechazo de forma seguirá nombrando las dos rutas válidas por op.
- **Check 48 y el límite F13**: vive en `tgd_diagnostic_check.py` como 45–47
  (precedente tgd_obs.py/tgd_tasks_check.py), sin tocar el tope de
  `tgd_validate.py`.
