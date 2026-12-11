# Dataset · hipótesis, diagnóstico y plan adaptativo atómico

Fecha: 2026-12-11 · Origen: evaluación externa del corpus (mensaje del
Propietario) + `DATASET_EVAL.md` + `DATASET_PORT.md`.
Método: cada afirmación de la evaluación se formula como **hipótesis
falsable H-DS-n** con predicado, métrica y prueba. Ninguna se gobierna
sin sandbox en copia; ninguna se declara verde sin denominador.
Toda escritura en `taller\` por la puerta (preflight → amend
`--expect-hash`), un slice por verificación, replanificando entre
slices si una hipótesis cae (plan adaptativo, no megapack).

## F0 · Diagnóstico exhaustivo (medido hoy, BD viva)

GSH vivo: `7ec1f0830054c3bc…` (#2183 aplicado; #2184 = abort registrado
de `DECISION_INMUTABLE` — el intento de renombrado directo).
`tgd_validate.py --sin-diario`: **ROJO 68/72**, 4 defectos:
`INTEGRIDAD-DECISION` (LAW_CONFLICT: `ADR-HQ-MOLDE-SYNC-BATOPT9` y
`…BATOPT10` accepted con idéntico dominio+título),
`H01` (vista `TGD_07_SSoT_DB.md` ≠ regenerada),
`NEW-02` + `SPEC-ANCLA` (manifiesto ≠ firmado).
Causa única leída: el abort #2184 entró en la BD **después** de la
última regeneración/firma de #2183 → vistas y anclas viejas (H01/NEW-02/
SPEC-ANCLA), más el conflicto de título abierto (INTEGRIDAD).
Ninguna cifra de dataset es reproducible hasta cerrar esto (F1) y
congelar un checkpoint sobre GSH en VERDE (F2).

Corpus vivo (SQL ro + `tgd_dataset_health.py` + `--benchmark`):

| Métrica | Evaluación externa | Hoy (medido) |
|---|---|---|
| Changesets | 2178 (2027 apl., 151 ab.) | **2184 (2032 apl., 152 ab.)** |
| Specs JSON válido | 2014/2014 | **2020/2020** |
| `battery_proof` estructurado | 31% | **641/2020 = 31,7%** (con `log_sha256`: 532) |
| `agente_id` vacío | 2158/2178 (99,1%) | **2162/2184 (99,0%)**; últimos 100: **98 vacíos** |
| Impacto | 47.073 filas / 638 cs | **47.648 filas / 643 cs** |
| Razonamiento | 2145 pasos / 525 hallazgos | **2145 / 525** (findings totales 2522) |
| Duplicados exactos reasoning | (270 alegados) | **exceso exacto = 40** (definición estricta) |
| JEV recibos | 81 | **81** (1 modelo servido) |
| JEV legacy sin score | 7 APROBADO | **7/11 APROBADO con score NULL** (+2 CUARENTENA) |
| `defect_log` | parado 02-12, 3638×400 | **76801 filas, últ. 2026-12-02 23:47:57, 3638 truncadas** |
| Specs únicas por sha | 1984 (29 dup.) | **1991/2020 (29 dup. excluidas en export)** |
| Benchmark (split temporal) | — | n_test=399: mayoría acc 0,9424 **FV=23 (5,76%)**; heurística sin-proof acc 0,3083 **FV=9 (2,26%)** |

Hallazgo nuevo de F0: el abort #2184 quedó con `agente_id` **NULL**
aun con `TGD_AGENTE_ID` en el entorno del tooling — la ruta de abort
del amend no hereda la atribución que sí hereda el commit (#2182/#2183
sí llevan `agente-hq62@fase62`). H-DS-04 debe cubrir también aborts.

## Hipótesis (predicado · métrica · prueba · estado F0)

- **H-DS-01 Ejemplos, no fuentes.** Existe 1 fila por spec única con
  entrada (spec + contexto mínimo: criterios y contratos tocados),
  salida (estado), provenance y split temporal; ejemplos == únicas.
  Prueba: export en copia, `ejemplos==unicas`, `test>0`.
  Estado: **CONFIRMADA en D3 (#2181)** — re-verificar en F2/F3 sobre
  el checkpoint congelado.
- **H-DS-02 Descontaminación fiable.** El detector por codepoints
  cubre `C:\\Users\…`, `C:\Users\…`, `C:/Users/…` y la forma truncada
  `C:\\Users:`; el export **aborta** si queda alguna ruta.
  Métrica: `rutas_post_redaccion==0` y conteo estable entre dos
  exports seguidos (la discrepancia v2/v3 debe desaparecer).
  Estado: **CONFIRMADA en D3** (7 redactadas, post=0, asertado).
- **H-DS-03 Benchmark honesto.** Split temporal por orden de
  changeset (nunca aleatorio); métrica principal = falsos verdes.
  Estado: **CONFIRMADA** (líneas base arriba; accuracy alta con
  FV=23 queda declarada inaceptable como criterio único).
- **H-DS-04 Identidad en origen.** Todo changeset nuevo —aplicado
  **y abortado**— nace con `agente_id`. Métrica: vacíos en
  últimos100 → 0. Estado: **PARCIAL/REFUTADA para aborts** (#2184
  NULL). Slice propio: heredar `TGD_AGENTE_ID` en la ruta de abort.
- **H-DS-05 Salud como puerta sin retroactividad.** P43 exige lo
  nuevo solo desde un corte declarado (agente no vacío en motor,
  zonas horarias aguas abajo); lo histórico se reporta, no se
  amnistía ni se fabrica. Estado: **pendiente (F5)**.
- **H-DS-06 Benchmarks derivados** (uno por slice, baseline sin
  modelo + métrica por tarea): (a) adjudicación spec→salida/código;
  (b) predicción de impacto (oro: 47.648 filas); (c) solape entre
  dos trabajos (depende de H-DS-09 o proxy por huellas declarado);
  (d) extracción de forma de patrón (oro índice-hash, árbitro);
  (e) siguiente paso de razonamiento (oro: 2145 pasos).
  Estado: (a) **base medida**; (b)(d)(e) **constructores por hacer**;
  (c) **bloqueada por H-DS-09**.
- **H-DS-07 DatasetPort.** Núcleo puro (registro de versiones, split,
  constructor por tarea, dedup) + adaptadores (JSONL hoy; Postgres
  solo si volumen lo exige); procedencia por etiqueta declarada
  (puerta/batería/juez/plantado). Estado: **diseño en
  `DATASET_PORT.md`; núcleo aún dentro de `tgd_dataset_health.py`**
  (extracción a `tgd_dataset_core.py` = slice F6b si crece).
- **H-DS-08 Federado por hijo.** Cada hijo exporta con el mismo
  manifiesto (su GSH); el padre compone; split por proyecto posible.
  Estado: **NO_MEDIDO en hijo real** (orden: no encender); medible
  solo en genesis temporal (molde ya lleva módulo + P43).
- **H-DS-09 Ocupación firmada.** La spec podrá declarar
  `ocupacion{actor, lane, conjunto, vence_ts}`; preflight rechaza
  solape duro vigente (mismo nodo, lanes distintas) con código
  propio; persiste fuera del GSH. Prueba: caso batería declara A,
  declara B solapada → rechazo; B disjunta → pasa.
  Estado: **diseño cerrado, sin implementar (F6, varios sub-slices:
  campo → persistencia → chequeo → caso)**.
- **H-DS-10 Etiquetas venenosas excluidas.** Las 7 filas JEV
  APROBADO sin score se excluyen/marcam inválidas en todo export
  (conteo en manifiesto); jamás cuentan como positivo.
  Estado: **CONFIRMADA la existencia (7/11); exclusión en export =
  slice F4c** (hoy `evaluaciones_jev.jsonl` las incluye crudas).
- **H-DS-11 Desbalance visible.** Todo benchmark reporta por clase
  (FV y falsos rojos) además de accuracy; ningún umbral acepta
  accuracy con FV alto. Estado: **CONFIRMADA como regla** en
  `benchmark_base()`; extender a cada benchmark de H-DS-06.

Rechazos explícitos (no se reabren sin evidencia nueva): split
aleatorio (los duplicados fugan), rellenar `agente_id`/timestamps
históricos (fabricaría atribución), entrenar modelo antes de tener
líneas base gobernadas, precisión como métrica principal.

## Plan adaptativo por fases (cada fase = slices atómicos por puerta)

- **F1 Cierre del ciclo abierto.** (i) `regen.py` re-ancla vistas/
  manifiesto tras el abort #2184 → quedan 71/72. (ii) Slice
  sustitución: decisión nueva aceptada con título único que
  supersede a `ADR-HQ-MOLDE-SYNC-BATOPT10` + retiro de la vieja
  (mismo contenido, `superseded`, `replaced_by`) — las decisiones
  son inmutables: no se renombra, se sustituye. Sandbox en copia
  antes; validate VERDE 72/72 después.
- **F2 Checkpoint congelado.** Export fresco `DATASET_vN` sobre el
  GSH en VERDE (manifiesto con sha por archivo, split, post=0).
- **F3 Re-verificación D3 en vivo.** Re-export a dir de prueba:
  ejemplos==únicas, post=0 estable, `--benchmark` fresco; P43.
- **F4 Benchmarks derivados** (orden: b impacto → a adjudicación
  refinada por clase → d patrón → e razonamiento → c solape tras
  F6) + **F4c exclusión JEV sin score** en el export.
- **F5 Salud como puerta** desde corte declarado (agente en motor,
  `TGD_AGENTE_ID` también en aborts) extendiendo P43.
- **F6 Ocupación firmada** (sub-slices: campo en spec →
  persistencia en `ssot_meta` → chequeo en preflight → caso de
  batería ±). Si el chequeo en preflight resultara invasivo, se
  degrada a aviso en tarjeta + registro, declarado como degradación.
- **F7 Frontend.** Auditoría Dataset muestra también benchmark y
  salud-puerta (agente %, battery_proof %, JEV excluidos) desde
  `/api/dataset`; slice separado (el núcleo ya expone los campos).
- **F8 Molde.** Re-sync del núcleo + genesis en temporal (72/72);
  el hijo real **no** se enciende sin orden expresa.
- **F9 Recertificación.** Batería FINAL completa en el GSH nuevo,
  artefactos en orden (batería → validate/faro → regen), commit +
  push por conversor SHA-256 verificado.

## Ledger de slices (se completa al ejecutar)

| Fase | Slice | Changeset | Veredicto |
|---|---|---|---|
| F0 | Diagnóstico exhaustivo (validate 68/72, corpus SQL, benchmark) | — (solo lectura) | HECHO: causa única = abort #2184 post-regen + LAW_CONFLICT |
| F1 | regen post-abort → 71/72; sustitución BATOPT10→10B (sandbox snapshot: solo INTEGRIDAD VERDE) | #2185 | HECHO: validate 72/72 VERDE, GSH `e55b66aa…` |
| F2 | Checkpoint `DATASET_v4` sobre GSH cerrado | — (estado/) | HECHO: 1992 únicas, ejemplos=1992, split 1593/399, redactadas=8, post=0 |
| F3 | Doble export de prueba + benchmark fresco | — (estado/) | HECHO: `specs.jsonl` byte-idéntico entre exports (sha `6e0ed994…`); FV 23/399 (5,76%) y 9/399 (2,26%) |
| F7 | Benchmark + salud-puerta en Auditoría (`/api/dataset` + vista) | #2186 (UI4) | HECHO: vivo tras reinicio; últimos100 agente vacío 98→96 |
| F8 | Molde11 (overlay 2 frontend, genesis REAL12 72/72) | #2187 | HECHO: validate VERDE GSH `f70f13d9…`; hijo real no encendido |
| F9 | Batería FINAL19 | — | HECHO: 105/105, pared 1048,2s, log sha `d4c1b26d…` |
| F4/F5/F6 | Benchmarks derivados + exclusión JEV + salud-puerta + ocupación firmada | — | PENDIENTE (slices siguientes, en ese orden) |
