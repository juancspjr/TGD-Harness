> Firmada: 0d1ff09a1650915b112ad987
# AGENTS.md · Taller TGD · tarjeta de arranque (60 segundos)

> Firmada por bloques: invariante (ley) · derivado (vista BD,
> regenerada en C2) · dominio (schema). ADR-072 · RI-8.

<!-- BLOQUE_INVARIANTE_BEGIN · sha256:<ancla> · enmienda:ADR-072 -->
# Ley del taller TGD — lo que no cambia sin enmienda

## Las 9 prohibiciones

1. SQL directo sobre tablas gobernadas — todo por `tgd_amend.py`.
2. Fabricar el artefacto que un check busca.
3. Amnistiar un ROJO.
4. Ruta absoluta de máquina en entregables.
5. Reintento ciego ×3 del mismo code+spec.
6. `null` como VERDE.
7. VERDE sin denominador.
8. Normalizar un score fuera de rango para que pase.
9. **Llamar «entrega» a una copia en el filesystem del sandbox.**
   Entrega = recibo externo verificable: identificador de archivo
   devuelto por la plataforma de subida o ruta de descarga
   visible, con sha256. Sin recibo → NO_VERIFICADO, jamás VERDE;
   un campo `subida` escrito por el propio agente es evidencia
   autorreferencial → ROJO ENTREGA_AUTOCERTIFICADA (ADR-050 §3).
   `upload/` y `download/` son resguardo interno, no entrega.

## Las 7 puertas (G0–G6)

G0 medir → G1 sandbox² → G2 plan → G3 implementar POR LA PUERTA
(tgd_preflight → tgd_amend --expect-hash) → G4 re-verificar →
G5 aborto-leído-como-spec → G6 certeza. Tres cotas de dependencia
por tarea: superior/inferior/horizontal. Escalera de 3 intentos.
Taxonomía ROJO D1–D5 (código/ley/medición/límite/entorno).

## Regla de parada (enmienda del Propietario)

ε = 0.02 · JEV con 2 criterios (benigna PRIMERA), piso confidence
0.60; con 3+ criterios → `JEV_SCORE_EJE_NO_BINARIO` (rechazo, jamás
normalización). Oráculo caído → `NO_VERIFICADO` + fallback
determinista: Chao1 `f1=0` AND mutation score 100%.

## RI-8

La tarjeta CONSULTA, no ejecuta.
<!-- BLOQUE_INVARIANTE_END -->

<!-- BLOQUE_DERIVADO_BEGIN · generado:<C2> · gsh:2fbb233be4aed237… -->
# Estado vivo del taller — VISTA, no snapshot

- **GSH**: `2fbb233be4aed237b50631dfa1d9148840bb630879a9e45c3c21e2ca5d2b7b0b`
- **Eslabones**: 2462 (2309 aplicados · 153 abortados leídos
  como spec)
- **Criterios**: 314 (5 superseded) · **Contratos AST**: 148 · **Checks del gate**: 72 · **Disparadores**: 167
- **Deudas abiertas**: 19 · **Tareas pendientes**: 17
- **Cobertura por check**: VERDE_PARCIAL por diseño — el check 54
  examina 66 de ~601 archivos (ventana contratable, ADR-069)
- **Ops observadas en specs aplicadas** (41): absorcion_abrir absorcion_cerrar bindings_upsert capability_declare capability_elements_ref capability_retire capability_rewire capability_upsert capability_ventana contract_sync criteria_evidence_upsert criteria_insert criteria_supersede debt_insert debt_update decision_upsert delivery_insert delivery_update dependency_add dependency_deprecate element_insert entity_retire entity_upsert exception_upsert finding_revision flow_add flow_set journal_checkpoint_append label_deprecate literal_insert meta_set pattern_upsert pattern_usage_log process_drop process_insert spec_proof_link store_insert store_record_upsert store_writer_declare task_link_correct task_upsert
- **Lo que NO existe (medido, no afirmado)**: instalador Windows
  standalone fuera del durable (viaja en `instalador/` + zip
  aparte), endpoint JEV real (región 401/403 — ver
  JEV_CALIBRACION.json), extractores no-Python YA EXISTEN como
  capabilities (json/md/csv stdlib, #499) con contratos en canary
  esperando activación por la puerta.
- Los 5 campos falsos de la tarjeta rancio se corrigen SOLO con la
  regeneración — jamás a mano.
<!-- BLOQUE_DERIVADO_END -->

<!-- BLOQUE_DOMINIO_BEGIN · schema:AGENTS_DOMINIO_V1 -->
# Dominio del taller

- **Nombre**: TGD — gobernanza de datos para talleres auditables
  (SSoT SQLite + motor Python AST + ley por criterios fallables)
- **Lenguajes/frameworks**: Python 3 (stdlib puro) · SQLite
  (WAL) · Markdown de vistas · JSON de specs · PowerShell/sh para
  el instalador
- **Tipos de artefacto**: taller (durable zip) · BD SSoT
  (tgd_core.db) · motor contratado por AST · specs por la puerta
  · paquete de cierre · evidencias de batería · llaves de
  rescate (hex64, canal separado)
- **Criterios propios con runner declarado**:
  - `AGENTS-STALE-C1/C2` → runner: tgd_agents_card.py --check
    stale (GSH y contadores del bloque derivado vs BD)
  - `AGENTS-NUCLEO-C3` → runner: tgd_agents_card.py --check
    nucleo (sha256 del invariante vs ancla ADR-072)
  - `AGENTS-DOMINIO-C4` → runner: tgd_agents_card.py --check
    dominio (schema + runner por criterio)
- **Extractores activos**: CAP:EXTRACTOR_CSV_STDLIB, CAP:EXTRACTOR_JSON_STDLIB, CAP:EXTRACTOR_MARKDOWN_STDLIB
  (97 contratos Python; json/md/csv en canary)
<!-- BLOQUE_DOMINIO_END -->

## Comandos (todos ejecutados o marcados NO_VERIFICADO)

- `python3 -B 01_Motor_SSoT/tgd_validate.py | tail -3` — raíz y GSH
- `python3 -B 01_Motor_SSoT/tgd_deps.py <nodo|archivo>` — dependencias SUPERIORES/INFERIORES/HORIZONTALES **antes** de escribir la spec (SUPERIORES va entero en impacto.nodos, ADR-031)
- `python3 -B 01_Motor_SSoT/tgd_encoding_check.py` — encoding del arbol (UTF-16/mojibake) **antes** de afirmar un verificado por texto
- `python3 -B 01_Motor_SSoT/tgd_proceso.py <archivos>` — checklist obligatoria del proceso (**antes** de afirmar un cambio listo)
- `python3 -B 01_Motor_SSoT/tgd_preflight.py <spec.json>` — preflight
- `python3 -B 01_Motor_SSoT/tgd_amend.py <spec.json> --expect-hash <GSH>` — enmienda
- `python3 -B 06_Herramientas_Auditor/tgd_cierre_sesion.py --fase <F> --resguardo upload/` — cierre (C2 regenera el bloque derivado)
- `python3 -B 06_Herramientas_Auditor/tgd_agents_card.py --generar` — regenerar esta tarjeta (bloque derivado)

> Fuente de verdad: la BD (`02_Base_Datos/tgd_core.db`), el motor
> (`01_Motor_SSoT/`) y el MANIFEST ancla. sha256 del bloque
> invariante: `a8db680bddc78f20b1b1d95e4502e7f81a1fea90f3b1152213216772223cfdd1` (ssot_meta AGENTS_NUCLEO_ANCLA,
> ADR-072 — cambiar el bloque sin enmienda = ROJO
> AGENTS_NUCLEO_DRIFT).
