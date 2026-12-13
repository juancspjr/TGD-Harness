# TGD — La Base SSoT: esquema y reglas (TGD 07)

> Este documento describe `tgd_core.db`, la fuente única de verdad del Taller 3.0. Se genera desde la propia base (ADR-010): el esquema se lee con PRAGMA, no se recuerda de memoria.
>
> GLOBAL_STATE_HASH: `aebae40b6ffd1d157797d5e6174f18e41c850aac2b605abb9910c56cc26f87cd`

## El paradigma

Los documentos estáticos fracasaron como fuente de verdad: la tríada 2.0 declaró '65 etiquetas cotejadas, cero defectos' con 64 entradas en su diccionario, y ningún lector de PDF podía darse cuenta. En el Taller 3.0 la dirección se invierte: la base relacional es la verdad y los documentos son vistas regeneradas por script. La IA ya no mantiene la coherencia; el motor (DB + scripts) la produce y la exige.

## Reglas del SSoT (ADR-010)

1. **Nadie edita una vista** (`VIEW_EDITED_BY_HAND`): PDFs, Markdown y .mermaid se regeneran con `tgd_generate_views.py`.
2. **Lectura solo por Truth-MCP** (`VIEW_READ_FROM_PDF`): los agentes leen la DB, jamás los PDFs.
3. **Escritura solo por transacción atómica** (`tgd_apply_change.py`): o se hace todo, o no se hace nada; una FK rota aborta el conjunto completo.
4. **Hash de estado** (`STATE_OUTDATED`): todo guardado cita el `GLOBAL_STATE_HASH` que el agente vio; si la base cambió, el guardado se rechaza.
5. **Event sourcing** (`DELETE_PHYSICAL`): prohibido el DELETE físico en tablas gobernadas; los registros decaen a `deprecated`/`retired` con motivo en la fila.
6. **Blast radius determinista**: la tabla `dependencies` sabe exactamente qué se rompe si cambias un id; el flujo de Impacto y Adaptación (PDR-011) la consulta antes de tocar nada.
7. **WAL + Repository** (ADR-009/ADR-015): un escritor por sesión, muchos lectores. Los scripts de solo lectura (tgd_dict_check.py, tgd_manifest.py, tgd_contract_scan.py --verificar y el cotejo del validador) abren con `PRAGMA query_only`; los escritores designados abren sesión con token TX_OWNER `nonce:HMAC-SHA256`, y el guard total — 18 tablas × 3 disparadores — aborta el SQL directo con `IMPACT_FLOW_BYPASSED` (H02, NEW-01).
8. **Manifiesto firmado** (ADR-015): `STATE_MANIFEST.json` lleva firma HMAC-SHA256; el validador comprueba la firma ANTES de leer cualquier ancla y luego coteja hash de estado, sello `PRAGMA application_id`, inventario de disparadores, contratos del motor, vistas y diario de changesets. Adulterar la base sin re-firmar es ROJO (NEW-02).

## Esquema — tablas y columnas

### `audit_findings` — 2915 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| finding_id | TEXT | PK |
| session_id | TEXT | — |
| fase | INTEGER | — |
| tipo | TEXT | — |
| objetivo | TEXT | — |
| hipotesis | TEXT | — |
| comando | TEXT | — |
| salida_hash | TEXT | — |
| resultado | TEXT | — |
| antes | TEXT | — |
| despues | TEXT | — |
| veredicto | TEXT | — |

### `audit_reasoning` — 2145 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| razon_id | INTEGER | PK |
| finding_id | TEXT | — |
| paso | INTEGER | — |
| tipo_paso | TEXT | — |
| contenido | TEXT | — |
| referencia | TEXT | — |

### `audit_sessions` — 3328 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| session_id | TEXT | PK |
| fase | INTEGER | — |
| rol_emisor | TEXT | — |
| agente_id | TEXT | — |
| ts_inicio | TEXT | — |
| ts_fin | TEXT | — |
| alcance | TEXT | — |
| veredicto | TEXT | — |
| gsh_al_cierre | TEXT | — |

### `broker_events` — 8 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| ts | TEXT | — |
| agente_id | TEXT | — |
| herramienta | TEXT | — |
| comando | TEXT | — |
| resultado | TEXT | — |
| code | TEXT | — |
| detalle | TEXT | — |
| token_hash | TEXT | — |
| ttl_s | INTEGER | — |
| snapshot_ruta | TEXT | — |
| latencia_ms | REAL | — |
| version_motor | TEXT | — |
| actor_tipo | TEXT | — |
| rol | TEXT | — |
| pasada | INTEGER | — |
| id_padre | INTEGER | — |

### `cache_access` — 37 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| particion | TEXT | — |
| clave | TEXT | — |
| contexto_hash | TEXT | — |
| estado | TEXT | — |
| ts | TEXT | — |

### `cache_entries` — 20 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| particion | TEXT | PK |
| clave | TEXT | PK |
| contexto_hash | TEXT | — |
| salida_sha256 | TEXT | — |
| salida_json | TEXT | — |
| obsoleto | INTEGER | — |
| creada | TEXT | — |
| actualizada | TEXT | — |

### `capabilities` — 23 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | TEXT | PK |
| nombre | TEXT | — |
| capa | INTEGER | — |
| adr_autoriza | TEXT | — |
| estado | TEXT | — |
| funcional | TEXT | — |
| evidencia | TEXT | — |
| gsh_prueba | TEXT | — |
| ventana | TEXT | — |
| motivo_estado | TEXT | — |
| elements_ref | TEXT | — |

### `capability_checks` — 31 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| capability_id | TEXT | PK |
| check_code | TEXT | PK |

### `capability_criteria` — 405 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| capability_id | TEXT | PK |
| criterion_code | TEXT | PK |

### `capability_edges` — 43 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| origen | TEXT | PK |
| destino | TEXT | PK |
| tipo | TEXT | PK |

### `capability_modules` — 80 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| capability_id | TEXT | PK |
| ruta_archivo | TEXT | PK |

### `capability_ops` — 46 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| capability_id | TEXT | PK |
| op | TEXT | PK |

### `changeset_outcome` — 2532 fila(s) al render de esta vista

denominador de telemetría Fase 8: una fila por changeset cerrado, con o sin consulta de memoria (ADR-019; diario del juez). Contador vivo recalculado en el instante del render (H09), no congelado en un estado anterior a la publicación.

### `changeset_spec` — 2450 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| changeset_id | INTEGER | PK |
| spec_sha256 | TEXT | — |
| spec_json | TEXT | — |
| ts | TEXT | — |

### `changesets` — 2614 fila(s) al render de esta vista

transacciones aplicadas y abortadas (diario). Contador vivo recalculado en el instante del render (H09), no congelado en un estado anterior a la publicación.

### `checkpoint_artifacts` — 0 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| block_id | TEXT | — |
| kind | TEXT | — |
| source_path | TEXT | — |
| snapshot_path | TEXT | — |
| sha256 | TEXT | — |
| bytes | INTEGER | — |
| finding_id | TEXT | — |

### `checkpoint_blocks` — 6285 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| block_id | TEXT | PK |
| seq | INTEGER | — |
| kind | TEXT | — |
| mode | TEXT | — |
| prev_hash | TEXT | — |
| cuerpo_json | TEXT | — |
| block_hash | TEXT | — |
| firma_hmac | TEXT | — |
| gsh | TEXT | — |
| origen_tipo | TEXT | — |
| origen_id | TEXT | — |
| policy_ref | TEXT | — |
| created_at | TEXT | — |

### `checkpoint_coverage` — 6291 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| block_id | TEXT | — |
| scope | TEXT | — |
| key_from | INTEGER | — |
| key_to | INTEGER | — |
| sha256 | TEXT | — |
| n_items | INTEGER | — |

### `contracts` — 148 fila(s)

contratos por archivo generados por AST (ADR-003, F09)

| Columna | Tipo | Clave |
|---|---|---|
| ruta_archivo | TEXT | PK |
| limite_tamano | INTEGER | — |
| limite_exports | INTEGER | — |
| limite_fanout | INTEGER | — |
| simbolos | TEXT | — |
| conexiones | TEXT | — |
| refs_nivel1 | TEXT | — |
| version | INTEGER | — |
| hash_codigo | TEXT | — |
| generador | TEXT | — |
| ts_sincronizado | TEXT | — |

### `criteria` — 319 fila(s)

criterios verificables con código estable, por decisión

| Columna | Tipo | Clave |
|---|---|---|
| code | TEXT | PK |
| decision_id | TEXT | — |
| criterion | TEXT | — |
| severity | TEXT | — |
| cotejo | TEXT | — |
| contraejemplo_estado | TEXT | — |
| contraejemplo_fuente | TEXT | — |
| superseded_by | TEXT | — |

### `debts` — 118 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | TEXT | PK |
| hallazgo | TEXT | — |
| categoria | TEXT | — |
| motivo | TEXT | — |
| fecha | TEXT | — |
| plazo | TEXT | — |
| estado | TEXT | — |
| dueno | TEXT | — |
| firma | TEXT | — |
| firmada_en | TEXT | — |

### `decisions` — 655 fila(s)

Nivel 1 completo: ADRs y PDRs con plantilla canónica (ADR-001)

| Columna | Tipo | Clave |
|---|---|---|
| id | TEXT | PK |
| domain | TEXT | — |
| title | TEXT | — |
| estado | TEXT | — |
| fecha | TEXT | — |
| decision_txt | TEXT | — |
| nota_enmienda | TEXT | — |
| supersedes | TEXT | — |
| replaced_by | TEXT | — |
| proponente_id | TEXT | — |
| evaluador_id | TEXT | — |

### `defect_log` — 80232 fila(s) al render de esta vista

observaciones del juez (diario; crece con cada validación). Contador vivo recalculado en el instante del render (H09), no congelado en un estado anterior a la publicación.

### `deliverables` — 9 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| nombre | TEXT | — |
| sha256 | TEXT | — |
| gsh | TEXT | — |
| changeset_id | INTEGER | — |
| ts | TEXT | — |
| dominio | TEXT | — |
| recibo | TEXT | — |
| estado | TEXT | — |

### `dependencies` — 2122 fila(s)

grafo de impacto: aristas tipadas autoriza/implementa/valida/afecta/deriva; decaen con estado/motivo (event sourcing, ADR-015), jamás DELETE físico

| Columna | Tipo | Clave |
|---|---|---|
| origen | TEXT | PK |
| destino | TEXT | PK |
| tipo_arista | TEXT | PK |
| estado | TEXT | — |
| motivo | TEXT | — |

### `domain_bindings` — 50 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| clave | TEXT | PK |
| valor | TEXT | — |
| tipo_valor | TEXT | — |
| descripcion | TEXT | — |
| ref_decision | TEXT | — |
| estado | TEXT | — |

### `domain_literals` — 72 fila(s)

alfabetos cerrados de literales de dominio

| Columna | Tipo | Clave |
|---|---|---|
| literal | TEXT | PK |
| fuente | TEXT | — |

### `elements` — 170 fila(s)

átomos del diccionario §7 (estado active/deprecated/retired)

| Columna | Tipo | Clave |
|---|---|---|
| id | TEXT | PK |
| formato_dominio | TEXT | — |
| regla | TEXT | — |
| ref_decision | TEXT | — |
| estado | TEXT | — |

### `entities` — 753 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | TEXT | PK |
| kind | TEXT | — |
| name | TEXT | — |
| descripcion | TEXT | — |
| hash_identidad | TEXT | — |
| ref_decision | TEXT | — |

### `exception_registry` — 36 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | TEXT | PK |
| tipo | TEXT | — |
| metrica | TEXT | — |
| alcance | TEXT | — |
| motivo | TEXT | — |
| riesgo | TEXT | — |
| controles | TEXT | — |
| dueno | TEXT | — |
| revisor | TEXT | — |
| evidencia | TEXT | — |
| creada | TEXT | — |
| expira | TEXT | — |
| estado | TEXT | — |
| supersedes | TEXT | — |
| firma | TEXT | — |

### `figure_labels` — 115 fila(s)

etiquetas dibujadas en las figuras (el cotejo contra flows caza DICT_FLOW_MISSING/DICT_DRIFT)

| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| nivel | INTEGER | — |
| etiqueta | TEXT | — |
| origen | TEXT | — |
| destino | TEXT | — |
| estado | TEXT | — |
| motivo | TEXT | — |

### `flows` — 115 fila(s)

entradas del diccionario por nivel (etiqueta + composición + ruta)

| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| nivel | INTEGER | — |
| etiqueta | TEXT | — |
| composicion | TEXT | — |
| origen | TEXT | — |
| destino | TEXT | — |
| estado | TEXT | — |
| motivo | TEXT | — |

### `graph_derivations` — 321 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| changeset_id | INTEGER | — |
| regla | TEXT | — |
| nodos | INTEGER | — |
| aristas | INTEGER | — |
| detalle | TEXT | — |
| ts | TEXT | — |

### `impact_analyses` — 72500 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| changeset_id | INTEGER | — |
| rol | TEXT | — |
| nodo | TEXT | — |
| via | TEXT | — |
| ts | TEXT | — |

### `jev_evaluations` — 13 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| ts | TEXT | — |
| agente_id | TEXT | — |
| spec_sha256 | TEXT | — |
| veredicto | TEXT | — |
| score | REAL | — |
| banda | TEXT | — |
| modelo | TEXT | — |
| estado_jev | TEXT | — |
| detalle | TEXT | — |
| latencia_ms | REAL | — |
| version_motor | TEXT | — |
| evaluado_id | TEXT | — |

### `jev_receipts_v2` — 192 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| ts | TEXT | — |
| espec_sha256 | TEXT | — |
| expect_hash | TEXT | — |
| agente_id | TEXT | — |
| evaluador_id | TEXT | — |
| evaluado_id | TEXT | — |
| modelo_solicitado | TEXT | — |
| modelo_servido | TEXT | — |
| n_criterios | INTEGER | — |
| orientacion | TEXT | — |
| score | REAL | — |
| confidence | REAL | — |
| banda | TEXT | — |
| estado_jev | TEXT | — |
| http_status | INTEGER | — |
| peticion_sha256 | TEXT | — |
| respuesta_sha256 | TEXT | — |
| transporte | TEXT | — |
| latencia_ms | REAL | — |
| version_motor | TEXT | — |
| prob_benigna | REAL | — |
| prob_hostil | REAL | — |

### `pattern_absorptions` — 1 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| absorcion_id | TEXT | — |
| proyecto_origen_id | TEXT | — |
| changeset_absorcion | INTEGER | — |
| estado | TEXT | — |
| patrones_heredados | INTEGER | — |
| patrones_aceptados | INTEGER | — |
| patrones_rechazados | INTEGER | — |
| ops_dominio_verificadas | INTEGER | — |
| changeset_cierre | INTEGER | — |

### `pattern_proposals` — 572 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| proposal | TEXT | — |
| estado | TEXT | — |
| changeset_origen | INTEGER | — |
| motivo_rechazo | TEXT | — |
| scope | TEXT | — |
| proyecto_id | TEXT | — |

### `preflight_rejects` — 371 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| ts | TEXT | — |
| agente_id | TEXT | — |
| code | TEXT | — |
| detalle | TEXT | — |
| origen | TEXT | — |
| ruta_spec | TEXT | — |
| spec_original | TEXT | — |
| spec_sha256 | TEXT | — |
| latencia_ms | REAL | — |
| version_motor | TEXT | — |

### `processes` — 41 fila(s)

procesos del DFD por nivel (P1–P9, P2.x, P6.x, P4.x)

| Columna | Tipo | Clave |
|---|---|---|
| id | TEXT | PK |
| parent_id | TEXT | — |
| level | INTEGER | — |
| name | TEXT | — |
| description | TEXT | — |
| rol | TEXT | — |

### `ssot_meta` — 121 fila(s)

metadatos del SSoT (versión, hash global publicado, fundación)

| Columna | Tipo | Clave |
|---|---|---|
| key | TEXT | PK |
| value | TEXT | — |

### `store_records` — 90 fila(s)

registros de almacén §9 con su composición gramatical

| Columna | Tipo | Clave |
|---|---|---|
| store_id | TEXT | PK |
| registro | TEXT | PK |
| composicion | TEXT | — |

### `store_writers` — 37 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| store_id | TEXT | PK |
| writer | TEXT | PK |
| registro | TEXT | PK |
| motivo | TEXT | — |

### `stores` — 29 fila(s)

almacenes D1–D9 y particiones de D4, con escritor único

| Columna | Tipo | Clave |
|---|---|---|
| id | TEXT | PK |
| name | TEXT | — |
| writer | TEXT | — |
| tech | TEXT | — |
| description | TEXT | — |

### `system_pattern_usage` — 26 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| patron_id | TEXT | — |
| changeset_id | INTEGER | — |
| proyecto_id | TEXT | — |
| memoria_generacion | INTEGER | — |
| n_ops | INTEGER | — |
| veredicto_final | TEXT | — |
| version_motor | TEXT | — |
| ultimo_uso | TEXT | — |
| estado | TEXT | — |
| created_at | TEXT | — |
| updated_at | TEXT | — |

### `system_patterns` — 93 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| categoria | TEXT | — |
| tipo | TEXT | — |
| disparador | TEXT | — |
| antipatron | TEXT | — |
| solucion | TEXT | — |
| origen | TEXT | — |
| confianza | REAL | — |
| frecuencia | INTEGER | — |
| estado | TEXT | — |
| patron_id | TEXT | — |
| severidad | TEXT | — |
| fuente_verificada | TEXT | — |
| pattern_type | TEXT | — |
| operation_type | TEXT | — |
| canonical_shape | TEXT | — |
| semantic_rules | TEXT | — |
| hash_codigo | TEXT | — |
| success_count | INTEGER | — |
| first_seen_cs | INTEGER | — |
| last_success_cs | INTEGER | — |
| scope | TEXT | — |
| proyecto_id | TEXT | — |
| requiere_revalidacion | INTEGER | — |

### `task_link_corrections` — 3 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| task_id | TEXT | — |
| original_changeset_id | INTEGER | — |
| corrected_changeset_id | INTEGER | — |
| ref_decision | TEXT | — |
| motivo | TEXT | — |
| fecha | TEXT | — |

### `tasks` — 2431 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | TEXT | PK |
| fase | TEXT | — |
| objetivo | TEXT | — |
| estado | TEXT | — |
| prioridad | INTEGER | — |
| changeset_id | INTEGER | — |
| criterio_completitud | TEXT | — |
| evidencia | TEXT | — |
| motivo_salto | TEXT | — |
| reservada_a | TEXT | — |

### `views` — 16 fila(s) al render de esta vista

publicaciones de vistas por ruta canónica. Contador vivo recalculado en el instante del render (H09), no congelado en un estado anterior a la publicación.

## Diagrama entidad-relación

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
erDiagram
  audit_findings {
    string finding_id PK
    string session_id
    int fase
    string tipo
    string objetivo
    string hipotesis
    string comando
    string salida_hash
    string resultado
    string antes
    string despues
    string veredicto
  }
  audit_reasoning {
    int razon_id PK
    string finding_id
    int paso
    string tipo_paso
    string contenido
    string referencia
  }
  audit_sessions {
    string session_id PK
    int fase
    string rol_emisor
    string agente_id
    string ts_inicio
    string ts_fin
    string alcance
    string veredicto
    string gsh_al_cierre
  }
  broker_events {
    int id PK
    string ts
    string agente_id
    string herramienta
    string comando
    string resultado
    string code
    string detalle
    string token_hash
    int ttl_s
    string snapshot_ruta
    string latencia_ms
    string version_motor
    string actor_tipo
    string rol
    int pasada
    int id_padre
  }
  cache_access {
    int id PK
    string particion
    string clave
    string contexto_hash
    string estado
    string ts
  }
  cache_entries {
    string particion PK
    string clave PK
    string contexto_hash
    string salida_sha256
    string salida_json
    int obsoleto
    string creada
    string actualizada
  }
  capabilities {
    string id PK
    string nombre
    int capa
    string adr_autoriza
    string estado
    string funcional
    string evidencia
    string gsh_prueba
    string ventana
    string motivo_estado
    string elements_ref
  }
  capability_checks {
    string capability_id PK
    string check_code PK
  }
  capability_criteria {
    string capability_id PK
    string criterion_code PK
  }
  capability_edges {
    string origen PK
    string destino PK
    string tipo PK
  }
  capability_modules {
    string capability_id PK
    string ruta_archivo PK
  }
  capability_ops {
    string capability_id PK
    string op PK
  }
  changeset_outcome {
    int id PK
    int changeset_id
    string proyecto_id
    int memoria_generacion
    int n_ops
    int n_usos
    string veredicto_final
    string version_motor
    string ts
  }
  changeset_spec {
    int changeset_id PK
    string spec_sha256
    string spec_json
    string ts
  }
  changesets {
    int id PK
    string ts
    string motivo
    string state_hash_before
    string state_hash_after
    int cambios
    string estado
    string agente_id
  }
  checkpoint_artifacts {
    int id PK
    string block_id
    string kind
    string source_path
    string snapshot_path
    string sha256
    int bytes
    string finding_id
  }
  checkpoint_blocks {
    string block_id PK
    int seq
    string kind
    string mode
    string prev_hash
    string cuerpo_json
    string block_hash
    string firma_hmac
    string gsh
    string origen_tipo
    string origen_id
    string policy_ref
    string created_at
  }
  checkpoint_coverage {
    int id PK
    string block_id
    string scope
    int key_from
    int key_to
    string sha256
    int n_items
  }
  contracts {
    string ruta_archivo PK
    int limite_tamano
    int limite_exports
    int limite_fanout
    string simbolos
    string conexiones
    string refs_nivel1
    int version
    string hash_codigo
    string generador
    string ts_sincronizado
  }
  criteria {
    string code PK
    string decision_id
    string criterion
    string severity
    string cotejo
    string contraejemplo_estado
    string contraejemplo_fuente
    string superseded_by
  }
  debts {
    string id PK
    string hallazgo
    string categoria
    string motivo
    string fecha
    string plazo
    string estado
    string dueno
    string firma
    string firmada_en
  }
  decisions {
    string id PK
    string domain
    string title
    string estado
    string fecha
    string decision_txt
    string nota_enmienda
    string supersedes
    string replaced_by
    string proponente_id
    string evaluador_id
  }
  defect_log {
    int id PK
    string ts
    string fallo_id
    string code
    string detalle
    string estado
  }
  deliverables {
    int id PK
    string nombre
    string sha256
    string gsh
    int changeset_id
    string ts
    string dominio
    string recibo
    string estado
  }
  dependencies {
    string origen PK
    string destino PK
    string tipo_arista PK
    string estado
    string motivo
  }
  domain_bindings {
    string clave PK
    string valor
    string tipo_valor
    string descripcion
    string ref_decision
    string estado
  }
  domain_literals {
    string literal PK
    string fuente
  }
  elements {
    string id PK
    string formato_dominio
    string regla
    string ref_decision
    string estado
  }
  entities {
    string id PK
    string kind
    string name
    string descripcion
    string hash_identidad
    string ref_decision
  }
  exception_registry {
    string id PK
    string tipo
    string metrica
    string alcance
    string motivo
    string riesgo
    string controles
    string dueno
    string revisor
    string evidencia
    string creada
    string expira
    string estado
    string supersedes
    string firma
  }
  figure_labels {
    int id PK
    int nivel
    string etiqueta
    string origen
    string destino
    string estado
    string motivo
  }
  flows {
    int id PK
    int nivel
    string etiqueta
    string composicion
    string origen
    string destino
    string estado
    string motivo
  }
  graph_derivations {
    int id PK
    int changeset_id
    string regla
    int nodos
    int aristas
    string detalle
    string ts
  }
  impact_analyses {
    int id PK
    int changeset_id
    string rol
    string nodo
    string via
    string ts
  }
  jev_evaluations {
    int id PK
    string ts
    string agente_id
    string spec_sha256
    string veredicto
    string score
    string banda
    string modelo
    string estado_jev
    string detalle
    string latencia_ms
    string version_motor
    string evaluado_id
  }
  jev_receipts_v2 {
    int id PK
    string ts
    string espec_sha256
    string expect_hash
    string agente_id
    string evaluador_id
    string evaluado_id
    string modelo_solicitado
    string modelo_servido
    int n_criterios
    string orientacion
    string score
    string confidence
    string banda
    string estado_jev
    int http_status
    string peticion_sha256
    string respuesta_sha256
    string transporte
    string latencia_ms
    string version_motor
    string prob_benigna
    string prob_hostil
  }
  pattern_absorptions {
    int id PK
    string absorcion_id
    string proyecto_origen_id
    int changeset_absorcion
    string estado
    int patrones_heredados
    int patrones_aceptados
    int patrones_rechazados
    int ops_dominio_verificadas
    int changeset_cierre
  }
  pattern_proposals {
    int id PK
    string proposal
    string estado
    int changeset_origen
    string motivo_rechazo
    string scope
    string proyecto_id
  }
  preflight_rejects {
    int id PK
    string ts
    string agente_id
    string code
    string detalle
    string origen
    string ruta_spec
    string spec_original
    string spec_sha256
    string latencia_ms
    string version_motor
  }
  processes {
    string id PK
    string parent_id
    int level
    string name
    string description
    string rol
  }
  ssot_meta {
    string key PK
    string value
  }
  store_records {
    string store_id PK
    string registro PK
    string composicion
  }
  store_writers {
    string store_id PK
    string writer PK
    string registro PK
    string motivo
  }
  stores {
    string id PK
    string name
    string writer
    string tech
    string description
  }
  system_pattern_usage {
    int id PK
    string patron_id
    int changeset_id
    string proyecto_id
    int memoria_generacion
    int n_ops
    string veredicto_final
    string version_motor
    string ultimo_uso
    string estado
    string created_at
    string updated_at
  }
  system_patterns {
    int id PK
    string categoria
    string tipo
    string disparador
    string antipatron
    string solucion
    string origen
    string confianza
    int frecuencia
    string estado
    string patron_id
    string severidad
    string fuente_verificada
    string pattern_type
    string operation_type
    string canonical_shape
    string semantic_rules
    string hash_codigo
    int success_count
    int first_seen_cs
    int last_success_cs
    string scope
    string proyecto_id
    int requiere_revalidacion
  }
  task_link_corrections {
    int id PK
    string task_id
    int original_changeset_id
    int corrected_changeset_id
    string ref_decision
    string motivo
    string fecha
  }
  tasks {
    string id PK
    string fase
    string objetivo
    string estado
    int prioridad
    int changeset_id
    string criterio_completitud
    string evidencia
    string motivo_salto
    string reservada_a
  }
  views {
    int id PK
    string ruta
    string sha256
    string ts
  }

  audit_sessions ||--o{ audit_findings : "session_id -> session_id"
  audit_findings ||--o{ audit_reasoning : "finding_id -> finding_id"
  broker_events ||--o{ broker_events : "id_padre -> id"
  changesets ||--o{ changeset_spec : "changeset_id -> id"
  checkpoint_blocks ||--o{ checkpoint_artifacts : "block_id -> block_id"
  checkpoint_blocks ||--o{ checkpoint_coverage : "block_id -> block_id"
  decisions ||--o{ criteria : "decision_id -> id"
  decisions ||--o{ domain_bindings : "ref_decision -> id"
  decisions ||--o{ elements : "ref_decision -> id"
  decisions ||--o{ entities : "ref_decision -> id"
  processes ||--o{ processes : "parent_id -> id"
  stores ||--o{ store_records : "store_id -> id"
  stores ||--o{ store_writers : "store_id -> id"
  processes ||--o{ stores : "writer -> id"
  decisions ||--o{ task_link_corrections : "ref_decision -> id"
  tasks ||--o{ task_link_corrections : "task_id -> id"

```

## Grafo de dependencias (blast radius)

| Origen | Destino | Arista | Estado |
|---|---|---|---|
| ADR-000 | CRIT:DOCS_MISSING | deriva | active |
| ADR-000 | CRIT:HIERARCHY_VIOLATION | deriva | active |
| ADR-000 | CRIT:LEVEL1_DIRECT_WRITE | deriva | active |
| ADR-000 | D1 | autoriza | active |
| ADR-000 | tgd_seed_data.py | autoriza | active |
| ADR-001 | CRIT:NUMBERING_GAP | deriva | active |
| ADR-001 | CRIT:RECORD_SCHEMA_INVALID | deriva | active |
| ADR-001 | CRIT:STATE_UNKNOWN | deriva | active |
| ADR-001 | CRIT:SUPERSEDE_MISSING | deriva | active |
| ADR-001 | D1 | autoriza | active |
| ADR-001 | tgd_apply_change.py | autoriza | active |
| ADR-001 | tgd_common.py | autoriza | active |
| ADR-001 | tgd_generate_views.py | autoriza | active |
| ADR-001 | tgd_init.py | autoriza | active |
| ADR-001 | tgd_seed_data.py | autoriza | active |
| ADR-002 | CRIT:ANCHOR_STALE | deriva | active |
| ADR-002 | CRIT:BACKDATE_ATTEMPT | deriva | active |
| ADR-002 | CRIT:EMPTY_STORE | deriva | active |
| ADR-002 | CRIT:ROOT_MISMATCH | deriva | active |
| ADR-002 | CRIT:SIGNATURE_INVALID | deriva | active |
| ADR-002 | D5 | autoriza | active |
| ADR-002 | tgd_generate_project_docs.py | autoriza | active |
| ADR-002 | tgd_manifest.py | autoriza | active |
| ADR-003 | CRIT:CONTRACT_DRIFT | deriva | active |
| ADR-003 | CRIT:CONTRACT_FANOUT_EXCEEDED | deriva | active |
| ADR-003 | CRIT:CONTRACT_MISSING | deriva | active |
| ADR-003 | CRIT:FILE_TOO_LARGE | deriva | active |
| ADR-003 | CRIT:HEADER_LINE_MISSING | deriva | active |
| ADR-003 | D3 | autoriza | active |
| ADR-003 | tgd_common.py | autoriza | active |
| ADR-003 | tgd_contract_scan.py | autoriza | active |
| ADR-003 | tgd_contract_scan.py | implementa | deprecated — deprecada: Herencia agnóstica v11.1, corrección de forma: ídem — decae la 'implementa' de extremo no declarado; renace 'autoriza' con entity_upsert del scan madurado. |
| ADR-003 | tgd_generate_project_docs.py | autoriza | active |
| ADR-004 | CRIT:GRAPH_CYCLE | deriva | active |
| ADR-004 | CRIT:GRAPH_ORPHAN | deriva | active |
| ADR-004 | CRIT:GRAPH_SYNC_STALE | deriva | active |
| ADR-004 | CRIT:IMPACT_UNRESOLVED | deriva | active |
| ADR-004 | D7 | autoriza | active |
| ADR-004 | tgd_checks_v2.py | autoriza | active |
| ADR-005 | CRIT:CANON_REQ_UNMAPPED | deriva | active |
| ADR-005 | CRIT:HUMAN_REVIEW_PENDING | deriva | active |
| ADR-005 | CRIT:SOURCE_CITATION_MISSING | deriva | active |
| ADR-005 | D2 | autoriza | active |
| ADR-006 | CRIT:CODE_AHEAD_OF_DOCS | deriva | active |
| ADR-006 | CRIT:GATE_NONDETERMINISTIC | deriva | active |
| ADR-006 | CRIT:SKILL_UNAUTHORIZED | deriva | active |
| ADR-006 | P6 | autoriza | active |
| ADR-006 | tgd_apply_change.py | autoriza | active |
| ADR-006 | tgd_validate.py | autoriza | active |
| ADR-007 | CRIT:CACHE_KEY_AMBIGUOUS | deriva | active |
| ADR-007 | CRIT:CACHE_STALE | deriva | active |
| ADR-007 | CRIT:CONTEXT_TABLE_MISSING | deriva | active |
| ADR-007 | CRIT:DOUBLE_WRITE | deriva | active |
| ADR-007 | CRIT:STORE_WRITER_UNDECLARED | deriva | active |
| ADR-007 | D4 | autoriza | active |
| ADR-007 | tgd_instrument_check.py | autoriza | active |
| ADR-007 | tgd_instrument_write.py | autoriza | active |
| ADR-008 | CRIT:ADAPTER_UNDECLARED | deriva | active |
| ADR-008 | CRIT:BUILD_MODE_SCOPE | deriva | active |
| ADR-008 | CRIT:CORE_LEAK | deriva | active |
| ADR-008 | E4 | autoriza | active |
| ADR-009 | ADR-002 | deriva | active |
| ADR-009 | ADR-004 | deriva | active |
| ADR-009 | ADR-006 | deriva | active |
| ADR-009 | ADR-007 | deriva | active |
| ADR-009 | CRIT:BINARY_ARTIFACT_UNHASHED | deriva | active |
| ADR-009 | CRIT:D8_RECONSTRUCTIBLE | deriva | active |
| ADR-009 | CRIT:INDEX_AS_TRUTH | deriva | active |
| ADR-009 | CRIT:INDEX_ROOT_MISMATCH | deriva | active |
| ADR-009 | CRIT:REPOSITORY_BYPASS | deriva | active |
| ADR-009 | CRIT:WAL_MODE_OFF | deriva | active |
| ADR-009 | D4 | deriva | active |
| ADR-009 | D6 | deriva | active |
| ADR-009 | D7 | deriva | active |
| ADR-009 | D8 | deriva | active |
| ADR-009 | tgd_init.py | autoriza | active |
| ADR-010 | ADR-000 | deriva | active |
| ADR-010 | ADR-001 | deriva | active |
| ADR-010 | ADR-009 | deriva | active |
| ADR-010 | CRIT:DELETE_PHYSICAL | deriva | active |
| ADR-010 | CRIT:DICT_ATOM_UNDEFINED | deriva | active |
| ADR-010 | CRIT:DICT_DRIFT | deriva | active |
| ADR-010 | CRIT:DICT_FLOW_MISSING | deriva | active |
| ADR-010 | CRIT:FIGURE_LABEL_DUPLICATE | deriva | active |
| ADR-010 | CRIT:FIGURE_ROUTE_MISSING | deriva | active |
| ADR-010 | CRIT:PREFLIGHT_EVIDENCE_COMPLETA | deriva | active |
| ADR-010 | CRIT:SSOT_META_STALE | deriva | active |
| ADR-010 | CRIT:STATE_OUTDATED | deriva | active |
| ADR-010 | CRIT:VIEW_EDITED_BY_HAND | deriva | active |
| ADR-010 | adapters.mjs | autoriza | active |
| ADR-010 | api.mjs | autoriza | active |
| ADR-010 | app.mjs | autoriza | active |
| ADR-010 | atlas.mjs | autoriza | active |
| ADR-010 | audit.mjs | autoriza | active |
| ADR-010 | audit_measure.mjs | autoriza | active |
| ADR-010 | backup.mjs | autoriza | active |
| ADR-010 | catalog.mjs | autoriza | active |
| ADR-010 | check.mjs | autoriza | active |
| ADR-010 | db.mjs | autoriza | active |
| ADR-010 | diagram.mjs | autoriza | active |
| ADR-010 | encoding_scan.mjs | autoriza | active |
| ADR-010 | files.mjs | autoriza | active |
| ADR-010 | flow.mjs | autoriza | active |
| ADR-010 | glossary.mjs | autoriza | active |
| ADR-010 | graph.mjs | autoriza | active |
| ADR-010 | guides.mjs | autoriza | active |
| ADR-010 | harness.mjs | autoriza | active |
| ADR-010 | harness_measure.mjs | autoriza | active |
| ADR-010 | harness_negative.mjs | autoriza | active |
| ADR-010 | help.mjs | autoriza | active |
| ADR-010 | hierarchy.mjs | autoriza | active |
| ADR-010 | hierarchy_negative.mjs | autoriza | active |
| ADR-010 | intake.mjs | autoriza | active |
| ADR-010 | intake_measure.mjs | autoriza | active |
| ADR-010 | interpretations.mjs | autoriza | active |
| ADR-010 | invocations.mjs | autoriza | active |
| ADR-010 | measure_cwv.mjs | autoriza | active |
| ADR-010 | motor.mjs | autoriza | active |
| ADR-010 | needs_measure.mjs | autoriza | active |
| ADR-010 | needs_state.mjs | autoriza | active |
| ADR-010 | onboarding.mjs | autoriza | active |
| ADR-010 | perf.mjs | autoriza | active |
| ADR-010 | registry.mjs | autoriza | active |
| ADR-010 | registry_measure.mjs | autoriza | active |
| ADR-010 | server.mjs | autoriza | active |
| ADR-010 | session.mjs | autoriza | active |
| ADR-010 | start.mjs | autoriza | active |
| ADR-010 | style_audit.mjs | autoriza | active |
| ADR-010 | text.mjs | autoriza | active |
| ADR-010 | tgd_adapters_gate.py | autoriza | active |
| ADR-010 | tgd_amend.py | autoriza | active |
| ADR-010 | tgd_amend_ops.py | autoriza | active |
| ADR-010 | tgd_apply_change.py | autoriza | active |
| ADR-010 | tgd_battery.py | autoriza | active |
| ADR-010 | tgd_battery_f10.py | autoriza | active |
| ADR-010 | tgd_battery_f11.py | autoriza | active |
| ADR-010 | tgd_battery_f11b.py | autoriza | active |
| ADR-010 | tgd_battery_f11c.py | autoriza | active |
| ADR-010 | tgd_battery_f11d.py | autoriza | active |
| ADR-010 | tgd_battery_f9.py | autoriza | active |
| ADR-010 | tgd_battery_parallel.py | autoriza | active |
| ADR-010 | tgd_broker.py | autoriza | active |
| ADR-010 | tgd_cache.py | autoriza | active |
| ADR-010 | tgd_canon.py | autoriza | active |
| ADR-010 | tgd_checkpoint_anchors.py | autoriza | active |
| ADR-010 | tgd_checkpoint_integration.py | autoriza | active |
| ADR-010 | tgd_checkpoint_legacy.py | autoriza | active |
| ADR-010 | tgd_checks_v2.py | autoriza | active |
| ADR-010 | tgd_ciclo_runner.py | autoriza | active |
| ADR-010 | tgd_cierre.py | autoriza | active |
| ADR-010 | tgd_cobertura.py | autoriza | active |
| ADR-010 | tgd_common.py | autoriza | active |
| ADR-010 | tgd_connections_check.py | autoriza | active |
| ADR-010 | tgd_connections_index.py | autoriza | active |
| ADR-010 | tgd_contract_scan.py | autoriza | active |
| ADR-010 | tgd_cycle_audit.py | autoriza | active |
| ADR-010 | tgd_dataset_health.py | autoriza | active |
| ADR-010 | tgd_delivery.py | autoriza | active |
| ADR-010 | tgd_diagram_gate.py | autoriza | active |
| ADR-010 | tgd_dict_check.py | autoriza | active |
| ADR-010 | tgd_doc_status.py | autoriza | active |
| ADR-010 | tgd_encoding_check.py | autoriza | active |
| ADR-010 | tgd_epistemic_status.py | autoriza | active |
| ADR-010 | tgd_estado.py | autoriza | active |
| ADR-010 | tgd_exceptions.py | autoriza | active |
| ADR-010 | tgd_faro.py | autoriza | active |
| ADR-010 | tgd_gate_classification.py | autoriza | active |
| ADR-010 | tgd_gate_double.py | autoriza | active |
| ADR-010 | tgd_generate_project_docs.py | autoriza | active |
| ADR-010 | tgd_generate_project_docs.py | implementa | deprecated — deprecada: Herencia agnóstica v11.1, corrección de forma: la arista nació 'implementa' con extremo no declarado como entidad (H06 DEP_ENDPOINT_UNDECLARED, cazado por el juez en el changeset #147 — el diario enseña). Se decae y renace como 'autoriza' con el comando declarado como entidad lógica, el precedente canónico del taller (ADR-012 -autoriza-> tgd_validate.py). |
| ADR-010 | tgd_generate_views.py | autoriza | active |
| ADR-010 | tgd_init.py | autoriza | active |
| ADR-010 | tgd_jev_api.py | autoriza | active |
| ADR-010 | tgd_jev_auto.py | autoriza | active |
| ADR-010 | tgd_jev_gate.py | autoriza | active |
| ADR-010 | tgd_logref.py | autoriza | active |
| ADR-010 | tgd_manifest.py | autoriza | active |
| ADR-010 | tgd_merkle.py | autoriza | active |
| ADR-010 | tgd_microtest_f11.py | autoriza | active |
| ADR-010 | tgd_obs.py | autoriza | active |
| ADR-010 | tgd_package.py | autoriza | active |
| ADR-010 | tgd_panel_check.py | autoriza | active |
| ADR-010 | tgd_preflight.py | autoriza | active |
| ADR-010 | tgd_proceso.py | autoriza | active |
| ADR-010 | tgd_restore.py | autoriza | active |
| ADR-010 | tgd_sanitize.py | autoriza | active |
| ADR-010 | tgd_seed_data.py | autoriza | active |
| ADR-010 | tgd_startup_stabilizer.py | autoriza | active |
| ADR-010 | tgd_taller_write_gate.py | autoriza | active |
| ADR-010 | tgd_tasks_check.py | autoriza | active |
| ADR-010 | tgd_trabajo.py | autoriza | active |
| ADR-010 | tgd_validate.py | autoriza | active |
| ADR-010 | tgd_view_progreso.py | autoriza | active |
| ADR-010 | timeline.mjs | autoriza | active |
| ADR-010 | ui.mjs | autoriza | active |
| ADR-010 | upload_negative.mjs | autoriza | active |
| ADR-010 | vistas | autoriza | active |
| ADR-010 | zip.mjs | autoriza | active |
| ADR-011 | ADR-008 | deriva | active |
| ADR-011 | CRIT:MCP_UNAUTHORIZED | deriva | active |
| ADR-011 | CRIT:VIEW_READ_FROM_PDF | deriva | active |
| ADR-011 | D1 | autoriza | active |
| ADR-011 | P3 | autoriza | active |
| ADR-011 | PDR-004 | deriva | active |
| ADR-011 | tgd_battery_f11c.py | autoriza | active |
| ADR-011 | tgd_broker.py | autoriza | active |
| ADR-011 | tgd_persistence_adapter.py | autoriza | active |
| ADR-011 | tgd_sustrato_adapter.py | autoriza | active |
| ADR-012 | ADR-010 | deriva | active |
| ADR-012 | CRIT:DEP_ENDPOINT_UNDECLARED | deriva | active |
| ADR-012 | CRIT:EVIDENCE_CURATION_BIAS | deriva | active |
| ADR-012 | CRIT:F12-VERDAD-ANTES-CODIGO | deriva | active |
| ADR-012 | CRIT:GATE_EDIT_REQUIRES_AMENDMENT | deriva | active |
| ADR-012 | PDR-002 | deriva | active |
| ADR-012 | PDR-011 | deriva | deprecated — deprecada: CICLO-PDR-011 (auditoría fase 3): PDR-011 es ANTERIOR a ADR-012 (sembrado en la remediación 1; ADR-012 nació en el changeset #16) y la arista ADR-012→PDR-011 introducida en #16 cerró el ciclo PDR-011↔ADR-012 del grafo de impacto. La derivación real ya declarada es PDR-011→ADR-012 (la enmienda retrospectiva documenta el flujo de impacto, no al revés); esta arista decae y el check H06 prohíbe ciclos desde ahora (GRAPH_ACYCLIC). |
| ADR-012 | tgd_amend.py | autoriza | active |
| ADR-012 | tgd_battery_f11.py | autoriza | active |
| ADR-012 | tgd_battery_f11b.py | autoriza | active |
| ADR-012 | tgd_battery_f11c.py | autoriza | active |
| ADR-012 | tgd_battery_f11d.py | autoriza | active |
| ADR-012 | tgd_battery_f8.py | autoriza | active |
| ADR-012 | tgd_broker.py | autoriza | active |
| ADR-012 | tgd_checks_v2.py | autoriza | active |
| ADR-012 | tgd_common.py | autoriza | active |
| ADR-012 | tgd_dict_check.py | autoriza | active |
| ADR-012 | tgd_generate_views.py | autoriza | active |
| ADR-012 | tgd_jev_api.py | autoriza | active |
| ADR-012 | tgd_microtest_f11.py | autoriza | active |
| ADR-012 | tgd_sanitize.py | autoriza | active |
| ADR-012 | tgd_validate.py | autoriza | active |
| ADR-013 | ADR-007 | deriva | active |
| ADR-013 | CRIT:PROCESS_FANOUT_EXCEEDED | deriva | active |
| ADR-013 | D2 | autoriza | active |
| ADR-013 | D6 | autoriza | active |
| ADR-013 | D9 | autoriza | active |
| ADR-013 | tgd_checks_v2.py | autoriza | active |
| ADR-013 | tgd_sanitize.py | autoriza | active |
| ADR-014 | ADR-010 | deriva | active |
| ADR-014 | CRIT:F12-AUTHORIZER-DEFENSA-PROFUNDIDAD | deriva | active |
| ADR-014 | CRIT:F12-EVID-VIVAS-POR-NOMBRE | deriva | active |
| ADR-014 | CRIT:SCOPE_CREEP | deriva | active |
| ADR-014 | CRIT:SCOPE_LIMITS_DECLARED | deriva | active |
| ADR-014 | tgd_anchor.py | autoriza | active |
| ADR-014 | tgd_audit.py | autoriza | active |
| ADR-014 | tgd_generate_views.py | autoriza | active |
| ADR-014 | tgd_package.py | autoriza | active |
| ADR-015 | ADR-010 | deriva | active |
| ADR-015 | ADR-012 | deriva | active |
| ADR-015 | CRIT:AMNISTIA_ARITMETICA | deriva | active |
| ADR-015 | CRIT:APP_ID_UNSEALED | deriva | active |
| ADR-015 | CRIT:CHAIN_ID_GAP | deriva | active |
| ADR-015 | CRIT:DIARIO_ANCLA_ROTA | deriva | active |
| ADR-015 | CRIT:DIARY_FROM_READONLY_PASS | deriva | active |
| ADR-015 | CRIT:EVIDENCIA_ANCLA_ROTA | deriva | active |
| ADR-015 | CRIT:GOVERNED_TABLE_MISSING | deriva | active |
| ADR-015 | CRIT:INSTRUCCIONES_ANCLA | deriva | active |
| ADR-015 | CRIT:MANIFEST_SIGNATURE_INVALID | deriva | active |
| ADR-015 | CRIT:META_ANCLA_ROTA | deriva | active |
| ADR-015 | CRIT:PROTOCOLO_PUBLICACION | deriva | active |
| ADR-015 | CRIT:PUERTA_NO_CANONICA | deriva | active |
| ADR-015 | CRIT:STATE_CHANGED_MID_VALIDATION | deriva | active |
| ADR-015 | CRIT:TRIGGER_INVENTORY_MISMATCH | deriva | active |
| ADR-015 | CRIT:TX_TOKEN_FORGERY | deriva | active |
| ADR-015 | CRIT:VEREDICTO_ESTRUCTURADO_HERRAMIENTAS | deriva | active |
| ADR-015 | CRIT:VIEWS_ANCLA_ROTA | deriva | active |
| ADR-015 | CRIT:VIEW_PUBLICATION_BIJECTION | deriva | active |
| ADR-015 | CRIT:VIEW_UNPUBLISHED_FILE | deriva | active |
| ADR-015 | PDR-011 | deriva | active |
| ADR-015 | tgd_amend.py | autoriza | active |
| ADR-015 | tgd_battery.py | autoriza | active |
| ADR-015 | tgd_broker.py | autoriza | active |
| ADR-015 | tgd_checkpoints.py | autoriza | active |
| ADR-015 | tgd_checks_v2.py | autoriza | active |
| ADR-015 | tgd_common.py | autoriza | active |
| ADR-015 | tgd_connections_check.py | autoriza | active |
| ADR-015 | tgd_connections_index.py | autoriza | active |
| ADR-015 | tgd_debt_governance.py | autoriza | active |
| ADR-015 | tgd_generate_views.py | autoriza | active |
| ADR-015 | tgd_manifest.py | autoriza | active |
| ADR-015 | tgd_obs.py | autoriza | active |
| ADR-015 | tgd_orchestrator.py | autoriza | active |
| ADR-015 | tgd_package.py | autoriza | active |
| ADR-015 | tgd_restore.py | autoriza | active |
| ADR-015 | tgd_sanitize.py | autoriza | active |
| ADR-015 | tgd_tasks_check.py | autoriza | active |
| ADR-015 | tgd_telemetry.py | autoriza | active |
| ADR-015 | tgd_validate.py | autoriza | active |
| ADR-015 | tgd_view_progreso.py | autoriza | active |
| ADR-016 | ADR-010 | deriva | active |
| ADR-016 | ADR-014 | implementa | active |
| ADR-016 | CRIT:CORE_LIMPIO | deriva | active |
| ADR-016 | CRIT:ONBOARDING_AUTORIZADO | deriva | active |
| ADR-016 | tgd_battery.py | autoriza | active |
| ADR-016 | tgd_evolve.py | autoriza | active |
| ADR-016 | tgd_package.py | autoriza | active |
| ADR-016 | tgd_sanitize.py | autoriza | active |
| ADR-016 | tgd_testsel.py | autoriza | active |
| ADR-017 | ADR-010 | deriva | active |
| ADR-017 | ADR-016 | implementa | active |
| ADR-017 | CRIT:DOMINIO_SIN_ANCLAR | deriva | active |
| ADR-017 | CRIT:F12-SCHEMA-MONOTONA | deriva | active |
| ADR-017 | CRIT:F13-SCHEMA-MONOTONA-CHECK36 | deriva | active |
| ADR-017 | CRIT:SCHEMA_FUTURE_REJECTED | deriva | active |
| ADR-017 | tgd_evolve.py | autoriza | active |
| ADR-017 | tgd_memory.py | autoriza | active |
| ADR-017 | tgd_memory_compiler.py | autoriza | active |
| ADR-017 | tgd_validate.py | autoriza | active |
| ADR-018 | ADR-010 | deriva | active |
| ADR-018 | ADR-016 | implementa | active |
| ADR-018 | CRIT:BOVEDA_SIN_TOKENS_PROHIBIDOS | deriva | active |
| ADR-018 | CRIT:MEMORIA_ANCLA_ROTA | deriva | active |
| ADR-018 | CRIT:MEMORIA_NO_EJECUTA | deriva | active |
| ADR-018 | CRIT:PATTERN_ORIGEN_GOBERNADO | deriva | active |
| ADR-018 | CRIT:SIN LENGUAJE EN MEMORIA | deriva | active |
| ADR-018 | tgd_diagnostic_check.py | autoriza | active |
| ADR-018 | tgd_evolve.py | autoriza | active |
| ADR-018 | tgd_memory.py | autoriza | active |
| ADR-018 | tgd_memory_compiler.py | autoriza | active |
| ADR-018 | tgd_telemetry.py | autoriza | active |
| ADR-018 | tgd_validate.py | autoriza | active |
| ADR-019 | ADR-010 | deriva | active |
| ADR-019 | ADR-016 | implementa | active |
| ADR-019 | ADR-018 | deriva | active |
| ADR-019 | CRIT:A8_D1_YA_SEMBRADA_JSON | deriva | active |
| ADR-019 | CRIT:A8_D2_EXPLICA_ACOTADO | deriva | active |
| ADR-019 | CRIT:BAYES_EN_COMPILACION | deriva | active |
| ADR-019 | CRIT:BOVEDA_SIN_TELEMETRIA_CRUDA | deriva | active |
| ADR-019 | CRIT:DENOMINADOR_COMPLETO | deriva | active |
| ADR-019 | CRIT:DUMP_NO_ES_USO | deriva | active |
| ADR-019 | CRIT:MEMORIA_QUERY_ONLY | deriva | active |
| ADR-019 | CRIT:SIN_AMNISTIAS_FASE8 | deriva | active |
| ADR-019 | CRIT:USAGE_DOUBLE_LOG | deriva | active |
| ADR-019 | CRIT:USAGE_VEREDICTO_JUEZ | deriva | active |
| ADR-019 | CRIT:USO_GOBERNADO_V4 | deriva | active |
| ADR-019 | tgd_battery_f8.py | autoriza | active |
| ADR-019 | tgd_microtest_f11.py | autoriza | active |
| ADR-019 | tgd_telemetry.py | autoriza | active |
| ADR-020 | CRIT:USO_RETROACTIVO_CONVERGENTE | deriva | active |
| ADR-020 | D6 | autoriza | active |
| ADR-020 | P6.3 | autoriza | active |
| ADR-020 | tgd_battery_f9.py | autoriza | active |
| ADR-021 | CRIT:F12-JEV-GUARD-TOTAL | deriva | active |
| ADR-021 | CRIT:JEV_BANDA_UMBRAL | deriva | active |
| ADR-021 | CRIT:JEV_CUARENTENA_LIBERABLE | deriva | active |
| ADR-021 | CRIT:JEV_EJE_CRITERIOS | deriva | active |
| ADR-021 | CRIT:JEV_EVIDENCIA_COMPLETA | deriva | active |
| ADR-021 | CRIT:JEV_FAIL_OPEN_CAPA | deriva | active |
| ADR-021 | CRIT:JEV_PISO_DETERMINISTA | deriva | active |
| ADR-021 | tgd_audit.py | autoriza | active |
| ADR-021 | tgd_jev_api.py | autoriza | active |
| ADR-021 | tgd_roles.py | autoriza | active |
| ADR-022 | ADR-014 | deriva | active |
| ADR-022 | CRIT:F13-HSM-TRIGGERS | deriva | active |
| ADR-023 | ADR-017 | deriva | active |
| ADR-023 | CRIT:F13-COBERTURA-COMPLETA | deriva | active |
| ADR-023 | CRIT:F13-TECHO-52K-NOTA | deriva | active |
| ADR-023 | D3 | autoriza | active |
| ADR-023 | tgd_instrument_check.py | autoriza | active |
| ADR-023 | tgd_instrument_write.py | autoriza | active |
| ADR-024 | ADR-021 | deriva | active |
| ADR-024 | CRIT:F13-CANAL-JSON | deriva | active |
| ADR-024 | CRIT:F13-GUARD-87 | deriva | active |
| ADR-024 | CRIT:F13-NACIMIENTO-EAGER | deriva | active |
| ADR-024 | CRIT:F13-NUCLEO-UNIVERSAL | deriva | active |
| ADR-024 | CRIT:F13-QUERY-EJECUTADA | deriva | active |
| ADR-024 | D1 | autoriza | active |
| ADR-024 | tgd_audit.py | autoriza | active |
| ADR-024 | tgd_checkpoints.py | autoriza | active |
| ADR-024 | tgd_contract_scan.py | autoriza | active |
| ADR-025 | ADR-014 | deriva | active |
| ADR-025 | ADR-022 | deriva | active |
| ADR-026 | CRIT:F15-GATE | deriva | active |
| ADR-026 | CRIT:F15-GUARD | deriva | active |
| ADR-026 | CRIT:F15-HONESTY | deriva | active |
| ADR-026 | D3 | deriva | active |
| ADR-026 | P6 | autoriza | active |
| ADR-026 | P8 | autoriza | active |
| ADR-026 | docs_f15.py | afecta | active |
| ADR-026 | docs_f15.py | autoriza | deprecated — deprecada: retiro de capacidad absorbida (ADR-020 §4) |
| ADR-026 | tgd_battery_f15.py | autoriza | active |
| ADR-026 | tgd_diagnostic_check.py | autoriza | active |
| ADR-026 | tgd_sandbox.py | afecta | active |
| ADR-026 | tgd_sandbox.py | autoriza | deprecated — deprecada: retiro de capacidad absorbida (ADR-020 §4) |
| ADR-026 | tgd_testsel.py | autoriza | active |
| ADR-026 | tgd_validate.py | autoriza | active |
| ADR-027 | ADR-018 | deriva | active |
| ADR-027 | ADR-019 | deriva | active |
| ADR-027 | ADR-026 | deriva | active |
| ADR-027 | CRIT:F16-ARBITER | deriva | active |
| ADR-027 | CRIT:F16-BUDGET | deriva | active |
| ADR-027 | CRIT:F16-CONFORMANCE | deriva | active |
| ADR-027 | CRIT:F16-FOUNDERS | deriva | active |
| ADR-027 | CRIT:F16-HELP-PATTERN | deriva | active |
| ADR-027 | CRIT:F16-METRIC | deriva | active |
| ADR-027 | CRIT:F16-NO-FARM | deriva | active |
| ADR-027 | CRIT:F16-PROC-ARBITER | deriva | active |
| ADR-027 | CRIT:F16-RULES-EXEC | deriva | active |
| ADR-027 | D3 | deriva | active |
| ADR-027 | P6 | autoriza | active |
| ADR-027 | P8 | autoriza | active |
| ADR-027 | tgd_battery_f11d.py | autoriza | active |
| ADR-027 | tgd_battery_f16.py | autoriza | active |
| ADR-027 | tgd_check_54.py | autoriza | active |
| ADR-027 | tgd_n6.py | autoriza | active |
| ADR-027 | tgd_pattern_arbiter.py | autoriza | active |
| ADR-027 | tgd_telemetry.py | autoriza | active |
| ADR-027 | tgd_validate.py | autoriza | active |
| ADR-027 | tgd_view_progreso.py | autoriza | active |
| ADR-028 | ADR-010 | deriva | active |
| ADR-028 | ADR-015 | deriva | active |
| ADR-028 | CRIT:F18-REGIMEN | deriva | active |
| ADR-028 | tgd_generate_estado.py | autoriza | active |
| ADR-028 | tgd_generate_estado.py | implementa | active |
| ADR-030 | ADR-026 | deriva | active |
| ADR-030 | ADR-027 | deriva | active |
| ADR-030 | REGISTRO:DEUDAS | autoriza | active |
| ADR-031 | ADR-030 | deriva | active |
| ADR-031 | CRIT:F21-IMPACTO | deriva | active |
| ADR-031 | tgd_deps.py | autoriza | active |
| ADR-031 | tgd_instrument_write.py | autoriza | active |
| ADR-032 | D7 | autoriza | active |
| ADR-033 | REGISTRO:SSOT_META | autoriza | active |
| ADR-033 | tgd_deps.py | autoriza | active |
| ADR-033 | tgd_ficticio.py | afecta | active |
| ADR-033 | tgd_ficticio.py | autoriza | deprecated — deprecada: retiro del ficticio de prueba F22-G (prueba de auto-derivación completada y evidenciada) |
| ADR-033 | tgd_graph.py | autoriza | active |
| ADR-033 | tgd_obs.py | autoriza | active |
| ADR-034 | tgd_amend.py | autoriza | active |
| ADR-034 | tgd_broker.py | autoriza | active |
| ADR-034 | tgd_common.py | autoriza | active |
| ADR-034 | tgd_preflight.py | autoriza | active |
| ADR-035 | tgd_amend.py | autoriza | active |
| ADR-035 | tgd_battery_f11c.py | autoriza | active |
| ADR-035 | tgd_graph.py | autoriza | active |
| ADR-035 | tgd_pattern_arbiter.py | autoriza | active |
| ADR-035 | tgd_preflight.py | autoriza | active |
| ADR-037 | tgd_deps.py | autoriza | active |
| ADR-037 | tgd_graph.py | autoriza | active |
| ADR-037 | tgd_obs.py | autoriza | active |
| ADR-038 | tgd_obs.py | autoriza | active |
| ADR-038 | tgd_restore.py | autoriza | active |
| ADR-039 | tgd_connections_check.py | autoriza | active |
| ADR-039 | tgd_connections_index.py | autoriza | active |
| ADR-039 | tgd_diagnostic_check.py | autoriza | active |
| ADR-039 | tgd_tasks_check.py | autoriza | active |
| ADR-042 | ADR-039 | deriva | active |
| ADR-042 | tgd_check_54.py | autoriza | active |
| ADR-043 | ORQ-FLUJO-SECUENCIAL | autoriza | active |
| ADR-043 | P4.1 | autoriza | active |
| ADR-043 | P4.2 | autoriza | active |
| ADR-043 | tgd_diagnostic_check.py | autoriza | active |
| ADR-044 | CRIT:ROLE_SIMULATED | deriva | active |
| ADR-044 | P4.3 | autoriza | active |
| ADR-045 | ORQ-FLUJO-SECUENCIAL | autoriza | active |
| ADR-045 | P4.3 | deriva | active |
| ADR-045 | tgd_schema_compat.py | autoriza | active |
| ADR-046 | ADR-043 | deriva | active |
| ADR-046 | CRIT:ROLE_SIMULATED | deriva | active |
| ADR-046 | ORQ-FLUJO-SECUENCIAL | autoriza | active |
| ADR-046 | P4.3 | autoriza | active |
| ADR-046 | tgd_diagnostic_check.py | autoriza | active |
| ADR-046 | tgd_orchestrator.py | autoriza | active |
| ADR-047 | ADR-043 | deriva | active |
| ADR-047 | ADR-046 | deriva | active |
| ADR-047 | P-CONSTRUCCION-PLANES-001 | autoriza | active |
| ADR-047 | tgd_amend.py | afecta | active |
| ADR-047 | tgd_diagnostic_check.py | afecta | active |
| ADR-047 | tgd_diagnostic_check.py | autoriza | active |
| ADR-047 | tgd_preflight.py | afecta | active |
| ADR-048 | ADR-046 | deriva | active |
| ADR-048 | P-CONSTRUCCION-PLANES-001 | autoriza | active |
| ADR-048 | tgd_diagnostic_check.py | afecta | active |
| ADR-048 | tgd_orchestrator.py | autoriza | active |
| ADR-048 | tgd_validate.py | afecta | active |
| ADR-049 | ADR-018 | deriva | active |
| ADR-049 | ADR-046 | deriva | active |
| ADR-049 | P4.3 | afecta | active |
| ADR-050 | ADR-044 | deriva | active |
| ADR-050 | CRIT:CRIT-083-3 | deriva | active |
| ADR-050 | CRIT:CRIT-083-5 | deriva | active |
| ADR-050 | P-INTEGRIDAD-DECISION-001 | autoriza | active |
| ADR-050 | tgd_amend.py | afecta | active |
| ADR-050 | tgd_debt_governance.py | autoriza | active |
| ADR-050 | tgd_delivery.py | autoriza | active |
| ADR-050 | tgd_diagnostic_check.py | afecta | active |
| ADR-050 | tgd_validate.py | afecta | active |
| ADR-051 | ADR-050 | deriva | active |
| ADR-051 | P-CONSTRUCCION-PLANES-001 | autoriza | active |
| ADR-051 | tgd_battery.py | autoriza | active |
| ADR-051 | tgd_battery_f16.py | afecta | active |
| ADR-051 | tgd_context_judge.py | autoriza | active |
| ADR-051 | tgd_diagnostic_check.py | afecta | active |
| ADR-051 | tgd_orchestrator.py | afecta | active |
| ADR-051 | tgd_orchestrator.py | autoriza | active |
| ADR-051 | tgd_preflight.py | afecta | active |
| ADR-051 | tgd_roles.py | autoriza | active |
| ADR-051 | tgd_validate.py | afecta | active |
| ADR-052 | ADR-051 | deriva | active |
| ADR-052 | PDR-041 | deriva | active |
| ADR-053 | 06_Herramientas_Auditor | afecta | active |
| ADR-053 | tgd_check_54.py | autoriza | active |
| ADR-053 | tgd_persistence_adapter.py | autoriza | active |
| ADR-053 | tgd_sustrato_adapter.py | autoriza | active |
| ADR-053 | tgd_trigger_engine.py | afecta | active |
| ADR-056 | padre_t14_congelado | afecta | active |
| ADR-056 | padre_v5_2 | afecta | active |
| ADR-057 | DEUDA-V52-CUSTODIA-01 | deriva | active |
| ADR-057 | DEUDA-V52-CUSTODIA-02 | deriva | active |
| ADR-058 | tgd_contract_scan.py | afecta | active |
| ADR-059 | DEUDA-V7-CICLO-REGISTRO | deriva | active |
| ADR-059 | padre_v5_2 | deriva | active |
| ADR-059 | padre_v7 | afecta | active |
| ADR-060 | DEUDA-V7-MOTOR-AST | deriva | active |
| ADR-060 | DEUDA-V7-PROOF-GSH | deriva | active |
| ADR-061 | motor_v8 | afecta | active |
| ADR-061 | padre_v8_datos | afecta | active |
| ADR-064 | CRIT:CRIT-064-1 | deriva | active |
| ADR-064 | CRIT:CRIT-064-1-V2 | deriva | active |
| ADR-064 | CRIT:CRIT-064-2 | deriva | active |
| ADR-064 | CRIT:CRIT-064-2-V2 | deriva | active |
| ADR-065 | CRIT:CRIT-065-1 | deriva | active |
| ADR-065 | CRIT:CRIT-065-1-V2 | deriva | active |
| ADR-066 | CRIT:CRIT-066-1 | deriva | active |
| ADR-066 | CRIT:CRIT-066-1-V2 | deriva | active |
| ADR-066 | CRIT:CRIT-066-2 | deriva | active |
| ADR-067 | CRIT:CRIT-067-1 | deriva | active |
| ADR-067 | CRIT:CRIT-067-1-V2 | deriva | active |
| ADR-068 | CRIT:CRIT-068-1 | deriva | active |
| ADR-068 | CRIT:CRIT-068-2 | deriva | active |
| ADR-068 | CRIT:CRIT-068-3 | deriva | active |
| ADR-068 | tgd_check_54.py | autoriza | active |
| ADR-069 | CRIT:CRIT-069-1 | deriva | active |
| ADR-069 | CRIT:CRIT-069-2 | deriva | active |
| ADR-069 | CRIT:CRIT-069-3 | deriva | active |
| ADR-069 | CRIT:CRIT-069-4 | deriva | active |
| ADR-069 | CRIT:CRIT-069-5 | deriva | active |
| ADR-069 | CRIT:CRIT-083-1 | deriva | active |
| ADR-069 | CRIT:CRIT-083-2 | deriva | active |
| ADR-069 | CRIT:CRIT-083-4 | deriva | active |
| ADR-069 | tgd_check_54.py | autoriza | active |
| ADR-070 | CRIT:CRIT-070-1 | deriva | active |
| ADR-070 | CRIT:CRIT-070-2 | deriva | active |
| ADR-070 | CRIT:CRIT-070-3 | deriva | active |
| ADR-070 | CRIT:CRIT-083-6 | deriva | active |
| ADR-070 | tgd_view_progreso.py | autoriza | active |
| ADR-071 | CRIT:LEY9-L1 | deriva | active |
| ADR-071 | CRIT:LEY9-L2 | deriva | active |
| ADR-071 | CRIT:LEY9-L3 | deriva | active |
| ADR-071 | CRIT:LEY9-L4 | deriva | active |
| ADR-071 | CRIT:LEY9-L5 | deriva | active |
| ADR-071 | CRIT:LEY9-L6 | deriva | active |
| ADR-071 | CRIT:LEY9-L7 | deriva | active |
| ADR-071 | CRIT:LEY9-L8 | deriva | active |
| ADR-071 | CRIT:LEY9-L9 | deriva | active |
| ADR-071 | tgd_go_extract.py | autoriza | active |
| ADR-071 | tgd_js_extract.py | autoriza | active |
| ADR-071 | tgd_rust_extract.py | autoriza | active |
| ADR-072 | CRIT:AGENTS-DOMINIO-C4 | deriva | active |
| ADR-072 | CRIT:AGENTS-NUCLEO-C3 | deriva | active |
| ADR-072 | CRIT:AGENTS-STALE-C1 | deriva | active |
| ADR-072 | CRIT:AGENTS-STALE-C2 | deriva | active |
| ADR-072 | CRIT:ENTREGA-AUTOCERT-C5 | deriva | active |
| ADR-073 | ADR-025 | deriva | active |
| ADR-074 | CRIT:CAP-01 | deriva | active |
| ADR-074 | CRIT:CAP-02 | deriva | active |
| ADR-074 | CRIT:CAP-03 | deriva | active |
| ADR-074 | CRIT:CAP-04 | deriva | active |
| ADR-074 | CRIT:CAP-05 | deriva | active |
| ADR-074 | tgd_capability_check.py | autoriza | active |
| ADR-074 | tgd_capability_registry.py | autoriza | active |
| ADR-075 | CRIT:CRIT-075-1 | deriva | active |
| ADR-076 | CRIT:CRIT-076-1 | deriva | active |
| ADR-077 | CRIT:CRIT-077-1 | deriva | active |
| ADR-077 | tgd_json_out.py | autoriza | active |
| ADR-078 | CRIT:CRIT-078-1 | deriva | active |
| ADR-078 | tgd_spec_gob.py | autoriza | active |
| ADR-079 | CRIT:CRIT-079-1 | deriva | active |
| ADR-080 | CRIT:CRIT-080-1 | deriva | active |
| ADR-081 | CRIT:CRIT-081-1 | deriva | active |
| ADR-082 | CRIT:CRIT-082-1 | deriva | active |
| ADR-084 | CRIT:CRIT-084-1 | deriva | active |
| ADR-085 | CRIT:CRIT-085-1 | deriva | active |
| ADR-086 | CRIT:CRIT-086-1 | deriva | active |
| ADR-087 | CRIT:CRIT-087-1 | deriva | active |
| ADR-088 | CRIT:CRIT-088-1 | deriva | active |
| ADR-088 | CRIT:CRIT-088-3 | deriva | active |
| ADR-089 | CRIT:CRIT-089-1 | deriva | active |
| ADR-090 | CRIT:CRIT-010-1 | deriva | active |
| ADR-091 | CRIT:CRIT-010-2 | deriva | active |
| ADR-092 | CRIT:CRIT-011-1 | deriva | active |
| ADR-093 | CRIT:CRIT-012-1 | deriva | active |
| ADR-094 | CRIT:CRIT-013-1 | deriva | active |
| ADR-095 | CRIT:CRIT-014-1 | deriva | active |
| ADR-096 | CRIT:CRIT-015-1 | deriva | active |
| ADR-097 | CRIT:CRIT-015-2 | deriva | active |
| ADR-098 | CRIT:CRIT-016-1 | deriva | active |
| ADR-099 | CRIT:CRIT-016-2 | deriva | active |
| ADR-100 | CRIT:CRIT-016-3 | deriva | active |
| ADR-101 | CRIT:CRIT-017-1 | deriva | active |
| ADR-102 | CRIT:CRIT-018-1 | deriva | active |
| ADR-103 | CRIT:CRIT-018-2 | deriva | active |
| ADR-104 | CRIT:CRIT-019-1 | deriva | active |
| ADR-105 | CRIT:CRIT-020-1 | deriva | active |
| ADR-106 | CRIT:CRIT-021-1 | deriva | active |
| ADR-107 | CRIT:CRIT-022-1 | deriva | active |
| ADR-108 | CRIT:CRIT-023-1 | deriva | active |
| ADR-109 | CRIT:CRIT-024-1 | deriva | active |
| ADR-110 | CRIT:CRIT-025-1 | deriva | active |
| ADR-111 | CRIT:CRIT-026-1 | deriva | active |
| ADR-112 | CRIT:CRIT-027-1 | deriva | active |
| ADR-112 | tgd_verif_reg.py | autoriza | active |
| ADR-113 | CRIT:CRIT-028-1 | deriva | active |
| ADR-114 | CRIT:CRIT-029-1 | deriva | active |
| ADR-116 | CRIT:CRIT-030-1 | deriva | active |
| ADR-117 | CRIT:CRIT-031-1 | deriva | active |
| ADR-118 | CRIT:CRIT-032-1 | deriva | active |
| ADR-120 | CRIT:CRIT-034-1 | deriva | active |
| ADR-121 | CRIT:CRIT-034-2 | deriva | active |
| ADR-122 | CRIT:CRIT-034-3 | deriva | active |
| ADR-123 | ADR-122 | deriva | active |
| ADR-124 | CRIT:CRIT-034-4 | deriva | active |
| ADR-124 | tgd_checkpoints.py | autoriza | active |
| ADR-125 | CRIT:CRIT-034-5 | deriva | active |
| ADR-125 | tgd_ciclo.py | autoriza | active |
| ADR-126 | ADR-125 | deriva | active |
| ADR-127 | ADR-126 | deriva | active |
| ADR-127 | CRIT:CRIT-034-6 | deriva | active |
| ADR-128 | ADR-127 | deriva | active |
| ADR-128 | CRIT:CRIT-034-7 | deriva | active |
| ADR-128 | tgd_trabajo.py | autoriza | active |
| ADR-129 | ADR-128 | deriva | active |
| ADR-130 | ADR-129 | deriva | active |
| ADR-130 | CRIT:CRIT-034-8 | deriva | active |
| ADR-131 | ADR-130 | deriva | active |
| ADR-132 | ADR-131 | deriva | active |
| ADR-133 | ADR-132 | deriva | active |
| ADR-133 | CRIT:CRIT-034-9 | deriva | active |
| ADR-133 | tgd_panel_check.py | autoriza | active |
| ADR-134 | ADR-133 | deriva | active |
| ADR-134 | CRIT:CRIT-034-10 | deriva | active |
| ADR-134 | tgd_panel_check.py | autoriza | active |
| ADR-135 | ADR-134 | deriva | active |
| ADR-135 | CRIT:CRIT-034-11 | deriva | active |
| ADR-136 | ADR-135 | deriva | active |
| ADR-136 | CRIT:CRIT-034-12 | deriva | active |
| ADR-137 | ADR-136 | deriva | active |
| ADR-137 | CRIT:CRIT-034-13 | deriva | active |
| ADR-138 | ADR-137 | deriva | active |
| ADR-138 | CRIT:CRIT-034-14 | deriva | active |
| ADR-139 | ADR-138 | deriva | active |
| ADR-139 | CRIT:CRIT-034-15 | deriva | active |
| ADR-140 | ADR-139 | deriva | active |
| ADR-140 | CRIT:CRIT-034-16 | deriva | active |
| ADR-141 | ADR-140 | deriva | active |
| ADR-141 | CRIT:CRIT-034-17 | deriva | active |
| ADR-142 | ADR-141 | deriva | active |
| ADR-142 | CRIT:CRIT-034-18 | deriva | active |
| ADR-142 | CRIT:CRIT-034-19 | deriva | active |
| ADR-142 | tgd_faro.py | autoriza | active |
| ADR-143 | ADR-142 | deriva | active |
| ADR-143 | CRIT:CRIT-034-20 | deriva | active |
| ADR-143 | CRIT:CRIT-034-21 | deriva | active |
| ADR-143 | tgd_faro.py | autoriza | active |
| ADR-143 | tgd_logref.py | autoriza | active |
| ADR-144 | ADR-143 | deriva | active |
| ADR-144 | CRIT:CRIT-034-22 | deriva | active |
| ADR-144 | tgd_faro.py | autoriza | active |
| ADR-145 | ADR-144 | deriva | active |
| ADR-145 | CRIT:CRIT-034-23 | deriva | active |
| ADR-145 | CRIT:CRIT-034-24 | deriva | active |
| ADR-146 | ADR-145 | deriva | active |
| ADR-147 | ADR-146 | deriva | active |
| ADR-148 | ADR-147 | deriva | active |
| ADR-149 | ADR-148 | deriva | active |
| ADR-150 | ADR-149 | deriva | active |
| ADR-151 | ADR-150 | deriva | active |
| ADR-152 | ADR-151 | deriva | active |
| ADR-153 | ADR-152 | deriva | active |
| ADR-154 | ADR-153 | deriva | active |
| ADR-155 | ADR-154 | deriva | active |
| ADR-156 | ADR-155 | deriva | active |
| ADR-157 | ADR-156 | deriva | active |
| ADR-158 | ADR-157 | deriva | active |
| ADR-159 | ADR-158 | deriva | active |
| ADR-160 | ADR-159 | deriva | active |
| ADR-161 | CIERRE-INMUTABLE | implementa | active |
| ADR-162 | CRIT:CRIT-083-3 | valida | active |
| ADR-163 | CRIT:MT-CONTEXTO-HONESTO | valida | active |
| ADR-164 | CRIT:CHAIN_ID_GAP | valida | active |
| ADR-165 | CRIT:DICT_FLOW_MISSING | valida | active |
| ADR-166 | CRIT:ABSORPTION_GATE_BYPASS | valida | active |
| ADR-167 | CRIT:DENOMINADOR_COMPLETO | valida | active |
| ADR-168 | CRIT:DENOMINADOR_COMPLETO | valida | active |
| ADR-169 | CRIT:DENOMINADOR_COMPLETO | valida | active |
| ADR-170 | CRIT:AGENTS-STALE-C1 | valida | active |
| ADR-171 | CRIT:CRIT-064-1 | valida | active |
| ADR-171 | CRIT:CRIT-064-2 | valida | active |
| ADR-171 | CRIT:CRIT-083-6 | valida | active |
| ADR-171 | CRIT:DELETE_PHYSICAL | valida | active |
| ADR-171 | CRIT:DICT_DRIFT | valida | active |
| ADR-171 | CRIT:N1_BASELINE_MISSING | valida | active |
| ADR-171 | CRIT:VIEW_EDITED_BY_HAND | valida | active |
| ADR-172 | CRIT:DOCS_MISSING | valida | active |
| ADR-172 | CRIT:HIERARCHY_VIOLATION | valida | active |
| ADR-172 | CRIT:LEVEL1_DIRECT_WRITE | valida | active |
| ADR-172 | CRIT:NUMBERING_GAP | valida | active |
| ADR-172 | CRIT:RECORD_SCHEMA_INVALID | valida | active |
| ADR-172 | CRIT:STATE_UNKNOWN | valida | active |
| ADR-172 | CRIT:SUPERSEDE_MISSING | valida | active |
| ADR-173 | CRIT:ABSORPTION_GATE_BYPASS | valida | active |
| ADR-173 | CRIT:LEVEL1_DIRECT_WRITE | valida | active |
| ADR-174 | CRIT:CRIT-068-3 | valida | active |
| ADR-174 | CRIT:EVIDENCIA_ANCLA_ROTA | valida | active |
| ADR-174 | CRIT:F21-IMPACTO | valida | active |
| ADR-174 | CRIT:INSTRUCCIONES_ANCLA | valida | active |
| ADR-174 | CRIT:PUERTA_NO_CANONICA | valida | active |
| ADR-174 | CRIT:TRIGGER_INVENTORY_MISMATCH | valida | active |
| ADR-175 | CRIT:ABSORPTION_GATE_BYPASS | valida | active |
| ADR-175 | CRIT:BUILD_MODE_SCOPE | valida | active |
| ADR-175 | tgd_ciclo.py | usa | deprecated — deprecada: usa sin conexi?n AST: reconciliaci?n contract_sync |
| ADR-176 | CRIT:ABSORPTION_GATE_BYPASS | valida | active |
| ADR-176 | CRIT:BUILD_MODE_SCOPE | valida | active |
| ADR-176 | tgd_ciclo.py | usa | deprecated — deprecada: usa sin conexi?n AST: reconciliaci?n contract_sync |
| ADR-177 | CRIT:AMNISTIA_ARITMETICA | valida | active |
| ADR-177 | CRIT:CRIT-068-1 | valida | active |
| ADR-177 | CRIT:CRIT-068-2 | valida | active |
| ADR-177 | CRIT:EMPTY_STORE | valida | active |
| ADR-177 | CRIT:STATE_CHANGED_MID_VALIDATION | valida | active |
| ADR-177 | CRIT:VEREDICTO_ESTRUCTURADO_HERRAMIENTAS | valida | active |
| ADR-178 | CRIT:LEY9-L1 | valida | active |
| ADR-178 | CRIT:LEY9-L2 | valida | active |
| ADR-178 | CRIT:LEY9-L3 | valida | active |
| ADR-178 | CRIT:LEY9-L4 | valida | active |
| ADR-178 | CRIT:LEY9-L5 | valida | active |
| ADR-178 | CRIT:LEY9-L6 | valida | active |
| ADR-178 | CRIT:LEY9-L7 | valida | active |
| ADR-178 | CRIT:LEY9-L8 | valida | active |
| ADR-178 | CRIT:LEY9-L9 | valida | active |
| ADR-179 | CRIT:F12-EVID-VIVAS-POR-NOMBRE | valida | active |
| ADR-179 | CRIT:F16-ARBITER | valida | active |
| ADR-179 | CRIT:F16-BUDGET | valida | active |
| ADR-179 | CRIT:F16-FOUNDERS | valida | active |
| ADR-179 | CRIT:F16-HELP-PATTERN | valida | active |
| ADR-179 | CRIT:F16-METRIC | valida | active |
| ADR-179 | CRIT:F16-PROC-ARBITER | valida | active |
| ADR-179 | CRIT:F16-RULES-EXEC | valida | active |
| ADR-180 | CRIT:BUILD_ORDER_VIOLATION | valida | active |
| ADR-180 | CRIT:DOMINIO_SIN_ANCLAR | valida | active |
| ADR-180 | CRIT:MODE_UNDECLARED | valida | active |
| ADR-180 | CRIT:README_DRIFT | valida | active |
| ADR-181 | CRIT:ADAPTER_UNDECLARED | valida | active |
| ADR-181 | CRIT:BUILD_MODE_SCOPE | valida | active |
| ADR-181 | CRIT:CORE_LEAK | valida | active |
| ADR-182 | C21 | autoriza | active |
| ADR-182 | C21 | usa | deprecated — deprecada: usa sin conexi?n AST: reconciliaci?n contract_sync |
| ADR-183 | CRIT:CORE_LEAK | valida | active |
| ADR-184 | ADR-183 | valida | active |
| ADR-185 | CRIT:CORE_LEAK | valida | active |
| ADR-186 | CRIT:CORE_LEAK | valida | active |
| ADR-187 | CRIT:CORE_LEAK | valida | active |
| ADR-188 | CRIT:CONTRACT_FANOUT_EXCEEDED | valida | active |
| ADR-188 | CRIT:CONTRACT_MISSING | valida | active |
| ADR-188 | CRIT:CRIT-083-1 | valida | active |
| ADR-188 | CRIT:FILE_TOO_LARGE | valida | active |
| ADR-188 | CRIT:HEADER_LINE_MISSING | valida | active |
| ADR-189 | CRIT:CONTRACT_DRIFT | valida | active |
| ADR-189 | CRIT:CRIT-069-1 | valida | active |
| ADR-189 | CRIT:CRIT-069-2 | valida | active |
| ADR-189 | CRIT:CRIT-069-3 | valida | active |
| ADR-189 | CRIT:CRIT-069-4 | valida | active |
| ADR-189 | CRIT:CRIT-083-2 | valida | active |
| ADR-189 | CRIT:CRIT-083-4 | valida | active |
| ADR-190 | CRIT:CORE_LEAK | valida | active |
| ADR-191 | CRIT:CANON_REQ_UNMAPPED | valida | active |
| ADR-191 | CRIT:INDEX_ROOT_MISMATCH | valida | active |
| ADR-191 | CRIT:SOURCE_CITATION_MISSING | valida | active |
| ADR-191 | CRIT:WAL_MODE_OFF | valida | active |
| ADR-192 | CRIT:CAFE_ESCRITOR_UNICO | valida | active |
| ADR-192 | CRIT:DEP_ENDPOINT_UNDECLARED | valida | active |
| ADR-192 | CRIT:PROCESS_FANOUT_EXCEEDED | valida | active |
| ADR-192 | CRIT:SCHEMA_FUTURE_REJECTED | valida | active |
| ADR-192 | CRIT:STORE_WRITER_UNDECLARED | valida | active |
| ADR-193 | CRIT:CRIT-070-2 | valida | active |
| ADR-194 | ADR-070 | valida | active |
| ADR-194 | ADR-125 | valida | active |
| ADR-194 | CRIT:F15-HONESTY | valida | active |
| ADR-195 | ADR-001 | valida | active |
| ADR-195 | ADR-015 | valida | active |
| ADR-195 | CRIT:F15-HONESTY | valida | active |
| ADR-196 | CRIT:DOUBLE_WRITE | valida | active |
| ADR-197 | ADR-196 | valida | active |
| ADR-199 | ADR-027 | valida | active |
| ADR-200 | ADR-027 | valida | active |
| ADR-201 | ADR-200 | valida | active |
| ADR-202 | ADR-201 | valida | active |
| ADR-203 | ADR-046 | valida | active |
| ADR-204 | ADR-046 | valida | active |
| ADR-205 | ADR-038 | valida | active |
| ADR-206 | ADR-038 | valida | active |
| ADR-207 | ADR-038 | valida | active |
| ADR-208 | ADR-038 | valida | active |
| ADR-208 | ADR-046 | valida | active |
| ADR-209 | ADR-046 | valida | active |
| ADR-210 | ADR-209 | deriva | active |
| ADR-211 | ADR-027 | valida | active |
| ADR-212 | ADR-193 | deriva | active |
| ADR-213 | ADR-015 | valida | active |
| ADR-214 | ADR-071 | deriva | active |
| ADR-215 | ADR-214 | deriva | active |
| ADR-216 | ADR-053 | deriva | active |
| ADR-217 | ADR-216 | deriva | active |
| ADR-218 | ADR-217 | deriva | active |
| ADR-219 | ADR-218 | deriva | active |
| ADR-220 | ADR-219 | deriva | active |
| ADR-221 | ADR-220 | deriva | active |
| ADR-222 | ADR-221 | deriva | active |
| ADR-223 | ADR-222 | deriva | active |
| ADR-224 | ADR-050 | valida | active |
| ADR-224 | Propietario | valida | active |
| ADR-225 | ADR-006 | valida | active |
| ADR-226 | PDR-007 | valida | active |
| ADR-227 | ADR-074 | valida | active |
| ADR-228 | ADR-227 | deriva | active |
| ADR-229 | ADR-228 | deriva | active |
| ADR-230 | ADR-229 | deriva | active |
| ADR-231 | ADR-027 | valida | active |
| ADR-232 | ADR-125 | valida | active |
| ADR-233 | ADR-038 | valida | active |
| ADR-234 | ADR-142 | valida | active |
| ADR-AGENTS-NUCLEO-1727 | ADR-072 | deriva | active |
| ADR-AMEND-GUARD-1580 | ADR-010 | deriva | active |
| ADR-AMEND-GUARD2-1593 | ADR-010 | deriva | active |
| ADR-ARBITER-FIX-1394 | ADR-010 | deriva | active |
| ADR-ARBITER-ORDER-1411 | ADR-010 | deriva | active |
| ADR-ATAQUES-REG-1658 | ADR-015 | deriva | active |
| ADR-AUDIT-RUNNER-1222 | ADR-060 | deriva | active |
| ADR-AUDIT-RUNNER-1222 | ADR-063 | deriva | deprecated — deprecada: ADR-063 inexistente; autoridad correcta ADR-060 |
| ADR-AUDIT-RUNNER-CORR-1223 | ADR-060 | deriva | active |
| ADR-AUTOCLEAN-1149 | PDR-000 | deriva | active |
| ADR-C09-RETIRO-180 | PDR-002 | deriva | active |
| ADR-CACHE-1205 | PDR-000 | deriva | active |
| ADR-CAFE-01 | CRIT:CAFE_ESCRITOR_UNICO | deriva | active |
| ADR-CAFE-01 | CRIT:CAFE_NADA_SQL_LIBRE | deriva | active |
| ADR-CAFE-01 | P-BODEGA | autoriza | active |
| ADR-CAFE-01 | P-CAJA | autoriza | active |
| ADR-CAP-CHECKS-1726 | ADR-074 | deriva | active |
| ADR-CAP-GSH-1217 | PDR-000 | deriva | active |
| ADR-CAP-GUARD-1725 | ADR-010 | deriva | active |
| ADR-CARD-GUARD-1229 | ADR-072 | deriva | active |
| ADR-CHECKPOINT-BLOCKS-1244 | ADR-015 | deriva | active |
| ADR-CHECKPOINT-BLOCKS-1244 | ADR-024 | deriva | active |
| ADR-CHECKPOINT-BLOCKS-1244 | ADR-026 | deriva | active |
| ADR-CHECKPOINT-BLOCKS-1244 | ADR-050 | deriva | active |
| ADR-CHECKPOINT-CORE-V15 | ADR-015 | deriva | active |
| ADR-CHECKPOINT-CORE-V15 | ADR-024 | deriva | active |
| ADR-CHECKPOINT-CORE-V15 | ADR-CHECKPOINT-BLOCKS-1244 | deriva | active |
| ADR-CHECKPOINTS-NUCLEO-1651 | ADR-010 | deriva | active |
| ADR-CICLO-166 | PDR-000 | deriva | active |
| ADR-CICLO-167 | PDR-000 | deriva | active |
| ADR-CICLO-168 | PDR-000 | deriva | active |
| ADR-CICLO-169 | PDR-000 | deriva | active |
| ADR-CICLO-170 | PDR-000 | deriva | active |
| ADR-CICLO-171 | PDR-000 | deriva | active |
| ADR-CICLO-172 | PDR-000 | deriva | active |
| ADR-CICLO-173 | PDR-000 | deriva | active |
| ADR-CICLO-174 | PDR-000 | deriva | active |
| ADR-CICLO-175 | PDR-000 | deriva | active |
| ADR-CICLO-176 | PDR-000 | deriva | active |
| ADR-CICLO-177 | PDR-000 | deriva | active |
| ADR-CICLO-178 | PDR-000 | deriva | active |
| ADR-CICLO-179 | PDR-000 | deriva | active |
| ADR-CIERRE-AUDITHASH-1218 | PDR-000 | deriva | active |
| ADR-CIERRE-B3-148 | PDR-000 | deriva | active |
| ADR-CIERRE-DEUDA-141 | PDR-007 | deriva | active |
| ADR-CIERRE-DEUDAS-1135 | PDR-000 | deriva | active |
| ADR-CIERRE-RUNNER-1195 | PDR-000 | deriva | active |
| ADR-CONTEXT-COMPACT-1248 | ADR-031 | deriva | active |
| ADR-CONTEXT-COMPACT-1248 | ADR-077 | deriva | active |
| ADR-CONTEXT-COMPACT-1248 | ADR-142 | deriva | active |
| ADR-CONTEXT-HOTFIX-1250 | ADR-046 | deriva | active |
| ADR-CONTEXT-HOTFIX-1250 | ADR-077 | deriva | active |
| ADR-CONTEXT-HOTFIX-1250 | ADR-CONTEXT-COMPACT-1248 | deriva | active |
| ADR-CONTINUIDAD-153 | PDR-000 | deriva | active |
| ADR-CORE-CIERRE-ESTADO-1159 | PDR-000 | deriva | active |
| ADR-CORRELACION-142 | PDR-000 | deriva | active |
| ADR-CORRELACION-151 | PDR-000 | deriva | active |
| ADR-D5-ORDEN-1215 | PDR-000 | deriva | active |
| ADR-DEBT-SIGNED-1236 | ADR-015 | deriva | active |
| ADR-DEBT-SIGNED-1236 | ADR-050 | deriva | active |
| ADR-DEBT-SIGNED-1236 | PDR-007 | deriva | active |
| ADR-DEUDA-732-1225 | PDR-007 | deriva | active |
| ADR-DIVISION-AMEND-1137 | PDR-000 | deriva | active |
| ADR-DOC-STATUS-1163 | PDR-000 | deriva | active |
| ADR-ENLACES-140 | PDR-000 | deriva | active |
| ADR-ENLACES-155 | PDR-000 | deriva | active |
| ADR-EPISTEMICO-1176 | PDR-000 | deriva | active |
| ADR-ESTADO-VERAZ-1134 | PDR-000 | deriva | active |
| ADR-EVAL3-001 | CRIT:EVAL3-AUSENCIA | deriva | active |
| ADR-EVAL3-001 | CRIT:EVAL3-NEGATIVA | deriva | active |
| ADR-EVAL3-001 | CRIT:EVAL3-POSITIVA | deriva | active |
| ADR-EVOLVE-SCHEMA-1232 | ADR-019 | deriva | active |
| ADR-EVOLVE-SCHEMA-1232 | ADR-035 | deriva | active |
| ADR-EVOLVE-SCHEMA-1232 | ADR-037 | deriva | active |
| ADR-EXCEPCIONES-1166 | PDR-000 | deriva | active |
| ADR-EXCEPCIONES-MIGRACION-1167 | PDR-000 | deriva | active |
| ADR-EXCEPTIONS-LIFECYCLE-1659 | ADR-025 | deriva | active |
| ADR-F13-PREFLIGHT-183 | PDR-000 | deriva | active |
| ADR-F16-DIVISION-1148 | PDR-000 | deriva | active |
| ADR-F16-UTF8-1194 | PDR-000 | deriva | active |
| ADR-F3-UNIDAD-1177 | PDR-000 | deriva | active |
| ADR-F4-EVIDENCIA-1226 | ADR-031 | deriva | active |
| ADR-F4-PATCH-1242 | ADR-026 | deriva | active |
| ADR-F4-UNIDAD-1164 | PDR-000 | deriva | active |
| ADR-FARO-HARDGATE-1160 | PDR-000 | deriva | active |
| ADR-FINAL-143 | PDR-000 | deriva | active |
| ADR-FINAL-154 | PDR-000 | deriva | active |
| ADR-FINAL-165 | PDR-000 | deriva | active |
| ADR-FIRMAS-FORWARD | PDR-002 | deriva | active |
| ADR-FRONTEND-233 | tgd_frontend_check | autoriza | active |
| ADR-FRONTEND-233 | tgd_frontend_gateway | autoriza | active |
| ADR-FRONTEND-233 | tgd_frontend_graph | autoriza | active |
| ADR-FRONTEND-233 | tgd_frontend_harness | autoriza | active |
| ADR-FRONTEND-233 | tgd_frontend_intake | autoriza | active |
| ADR-FRONTEND-233 | tgd_frontend_ports | autoriza | active |
| ADR-FRONTEND-233 | tgd_frontend_registry | autoriza | active |
| ADR-FRONTEND-233 | tgd_frontend_ui | autoriza | active |
| ADR-GARANTIAS-NATIVAS-1165 | PDR-000 | deriva | active |
| ADR-GATE-CLASIFICACION-1219 | PDR-000 | deriva | active |
| ADR-GATE-CLASIFICACION-186 | PDR-000 | deriva | active |
| ADR-GATE-DOUBLE-1216 | PDR-009 | deriva | active |
| ADR-GATE-EDIT-181 | PDR-002 | deriva | active |
| ADR-GRAFO-158 | PDR-000 | deriva | active |
| ADR-GRAFO-CONEXION-1190 | PDR-000 | deriva | active |
| ADR-GRAFO-EXACTO-1181 | PDR-000 | deriva | active |
| ADR-GUARD-184 | PDR-000 | deriva | active |
| ADR-H11-1230 | ADR-012 | deriva | active |
| ADR-H11-1230 | ADR-014 | deriva | active |
| ADR-H25-REFUTADO-1235 | ADR-019 | deriva | active |
| ADR-H25-REFUTADO-1235 | ADR-022 | deriva | active |
| ADR-H25-REFUTADO-1235 | ADR-025 | deriva | active |
| ADR-HA-1 | tgd_adapters_gate.py | autoriza | active |
| ADR-HA-2 | tgd_diagram_gate.py | autoriza | active |
| ADR-HI-1 | tgd_startup_stabilizer.py | autoriza | active |
| ADR-HQ-ACCIONES-HISTORIAL | tgd_taller_write | autoriza | active |
| ADR-HQ-ACCIONES-SCRIPT | tgd_taller_write | autoriza | active |
| ADR-HQ-ACTUALIZACION-AUTO | tgd_taller_write | autoriza | active |
| ADR-HQ-ADV-LOADONCE | tgd_taller_write | autoriza | active |
| ADR-HQ-ADV-MUTA | tgd_taller_write | autoriza | active |
| ADR-HQ-ALERTAS-HONESTAS | tgd_taller_write | autoriza | active |
| ADR-HQ-AMEND-PRELOAD | tgd_taller_write | autoriza | active |
| ADR-HQ-ANCLA-DOMINIO | tgd_taller_write | autoriza | active |
| ADR-HQ-ARBOL-COMPARTIDO | tgd_taller_write | autoriza | active |
| ADR-HQ-ARTEFACTOS-DORMIDOS | tgd_taller_write | autoriza | active |
| ADR-HQ-AST-CACHE | tgd_contract_scan.py | implementa | active |
| ADR-HQ-AST-CACHE | tgd_taller_write | autoriza | active |
| ADR-HQ-ATLAS-DENOMINADOR | tgd_taller_write | autoriza | active |
| ADR-HQ-ATLAS-DEPS | tgd_taller_write | autoriza | active |
| ADR-HQ-ATOMICIDAD | tgd_taller_write | autoriza | active |
| ADR-HQ-AUDIT-ACCIONABLE | tgd_taller_write | autoriza | active |
| ADR-HQ-AUDIT-FIX | tgd_taller_write | autoriza | active |
| ADR-HQ-AUDITORIA-CALIDAD | tgd_taller_write | autoriza | active |
| ADR-HQ-AUDITORIA-FORENSE | tgd_taller_write | autoriza | active |
| ADR-HQ-AUDITORIA-NECESIDAD | tgd_taller_write | autoriza | active |
| ADR-HQ-AUTOAUDITORIA | tgd_taller_write | autoriza | active |
| ADR-HQ-B3-REVISION-A | tgd_taller_write | autoriza | active |
| ADR-HQ-B3-REVISION-B | tgd_taller_write | autoriza | active |
| ADR-HQ-B4-REVISION | tgd_taller_write | autoriza | active |
| ADR-HQ-BAT-REAL | tgd_taller_write | autoriza | active |
| ADR-HQ-BAT-REAL-2 | ADR-HQ-BAT-REAL | deriva | active |
| ADR-HQ-BAT-REAL-2 | tgd_taller_write | autoriza | active |
| ADR-HQ-BAT-SOLO-B | tgd_taller_write | autoriza | active |
| ADR-HQ-BAT-SOLO-C | tgd_taller_write | autoriza | active |
| ADR-HQ-BAT-SOLO-D | tgd_taller_write | autoriza | active |
| ADR-HQ-BATERIA-PALANCAS | tgd_taller_write | autoriza | active |
| ADR-HQ-BATOPT-CASOS-NUEVOS | tgd_taller_write | autoriza | active |
| ADR-HQ-BATOPT-DERIVA | tgd_taller_write | autoriza | active |
| ADR-HQ-BATOPT-FRONTEND | tgd_taller_write | autoriza | active |
| ADR-HQ-BATOPT-HARDCOPY | tgd_taller_write | autoriza | active |
| ADR-HQ-BATOPT-P38-SIN-DIARIO | tgd_taller_write | autoriza | active |
| ADR-HQ-BATOPT-TELEMETRIA | tgd_taller_write | autoriza | active |
| ADR-HQ-BATOPT-WORKERS | tgd_taller_write | autoriza | active |
| ADR-HQ-BENCHMARK-IMPACTO | tgd_taller_write | autoriza | active |
| ADR-HQ-BENCHMARKS-DERIVADOS | tgd_taller_write | autoriza | active |
| ADR-HQ-BUILD-RELOAD | tgd_taller_write | autoriza | active |
| ADR-HQ-C09-REWIRE | tgd_taller_write | autoriza | active |
| ADR-HQ-C4-MAPA | tgd_taller_write | autoriza | active |
| ADR-HQ-C4-MAPAFINO | tgd_taller_write | autoriza | active |
| ADR-HQ-CACHE-FIRMADA | tgd_taller_write | autoriza | active |
| ADR-HQ-CACHE-VIVA | tgd_taller_write | autoriza | active |
| ADR-HQ-CAPREF-C09 | tgd_taller_write | autoriza | active |
| ADR-HQ-CARD-DERIVED | tgd_taller_write | autoriza | active |
| ADR-HQ-CHECK | P-HQ-WRITE-CHECK | autoriza | active |
| ADR-HQ-CHECK | tgd_taller_write | autoriza | active |
| ADR-HQ-CHECK | tgd_taller_write_check.py | afecta | active |
| ADR-HQ-CHECK | tgd_taller_write_check.py | autoriza | deprecated — deprecada: Declaración duplicada: el check tiene módulo propio tgd_taller_write_gate.py; se retira el par archivo-contrato por ADR-020 §4 |
| ADR-HQ-CHECK | tgd_taller_write_gate.py | autoriza | active |
| ADR-HQ-CHECK54-1P | tgd_taller_write | autoriza | active |
| ADR-HQ-CHECK54-REGEX | tgd_taller_write | autoriza | active |
| ADR-HQ-CHECK54-TOTAL | tgd_taller_write | autoriza | active |
| ADR-HQ-CHECK54-TREE | tgd_taller_write | autoriza | active |
| ADR-HQ-CHECKPOINTS-PRELOAD | tgd_taller_write | autoriza | active |
| ADR-HQ-CKPT-BISECT | tgd_taller_write | autoriza | active |
| ADR-HQ-COBERTURA-CACHE | tgd_taller_write | autoriza | active |
| ADR-HQ-COBERTURA-MAPA | tgd_taller_write | autoriza | active |
| ADR-HQ-COBERTURA-RETIRO | tgd_taller_write | autoriza | active |
| ADR-HQ-COTEJO-REGISTRO | tgd_taller_write | autoriza | active |
| ADR-HQ-D1-NOMBRES | tgd_taller_write | autoriza | active |
| ADR-HQ-D6-TELEMETRIA | tgd_taller_write | autoriza | active |
| ADR-HQ-DATASET-BENCH-VISIBLE | tgd_taller_write | autoriza | active |
| ADR-HQ-DATASET-DEDUP | tgd_taller_write | autoriza | active |
| ADR-HQ-DATASET-EJEMPLOS | tgd_taller_write | autoriza | active |
| ADR-HQ-DATASET-FORMATOS | tgd_taller_write | autoriza | active |
| ADR-HQ-DATASET-FORMATOS-UI | tgd_taller_write | autoriza | active |
| ADR-HQ-DATASET-HEALTH | tgd_taller_write | autoriza | active |
| ADR-HQ-DATASET-JEV-EXCL | tgd_taller_write | autoriza | active |
| ADR-HQ-DATASET-REGISTRO | tgd_taller_write | autoriza | active |
| ADR-HQ-DATASET-VIGENTE | tgd_taller_write | autoriza | active |
| ADR-HQ-DATASET-VISIBLE | tgd_taller_write | autoriza | active |
| ADR-HQ-DATOS-VIVOS | tgd_taller_write | autoriza | active |
| ADR-HQ-DELIVERY-ESTATICO | tgd_taller_write | autoriza | active |
| ADR-HQ-DELTA-GOB | 10_Frontend/README.md | autoriza | deprecated — deprecada: Extremo no declarado en el grafo (H06): la gobernanza del delta se registra en store_records, no como arista hacia un archivo de UI |
| ADR-HQ-DELTA-GOB | tgd_taller_write | autoriza | active |
| ADR-HQ-DEPS-CLI | tgd_taller_write | autoriza | active |
| ADR-HQ-DICT-JSON | tgd_dict_check.py | autoriza | active |
| ADR-HQ-DRILL-FRESH | N-DRILL-EDAD | autoriza | active |
| ADR-HQ-DRILL-FRESH | tgd_taller_write | autoriza | active |
| ADR-HQ-DSH-DETECTION | tgd_taller_write | autoriza | active |
| ADR-HQ-DSH-DETECTION-FECHA | tgd_taller_write | autoriza | active |
| ADR-HQ-DSH-PLUGINS-SCAN | tgd_taller_write | autoriza | active |
| ADR-HQ-DSHDET-GOBIERNO | tgd_taller_write | autoriza | active |
| ADR-HQ-DSHDET-GOBIERNO-FECHA | tgd_taller_write | autoriza | active |
| ADR-HQ-ENCODING-CHECK | tgd_taller_write | autoriza | active |
| ADR-HQ-ENLACE-PROCEDENCIA | tgd_taller_write | autoriza | active |
| ADR-HQ-EVENTOS-VIVOS | tgd_taller_write | autoriza | active |
| ADR-HQ-EXTRAER-HASH | tgd_taller_write | autoriza | active |
| ADR-HQ-EXTRAER-TREE | tgd_taller_write | autoriza | active |
| ADR-HQ-FAM-OVERLAP | tgd_taller_write | autoriza | active |
| ADR-HQ-FAM-PARALELAS | tgd_taller_write | autoriza | active |
| ADR-HQ-FIX-P2711-FECHA | tgd_taller_write | autoriza | active |
| ADR-HQ-FIX-P2711-HERMETICO | tgd_taller_write | autoriza | active |
| ADR-HQ-FIXH9-CANCELAR | tgd_taller_write | autoriza | active |
| ADR-HQ-FIXLIB-POOL | tgd_taller_write | autoriza | active |
| ADR-HQ-FIXLIB2-POOL | tgd_taller_write | autoriza | active |
| ADR-HQ-FIXREP-EVENTOS | tgd_taller_write | autoriza | active |
| ADR-HQ-FLOW-BASELINE | tgd_taller_write | autoriza | active |
| ADR-HQ-FLOW-BATTERY97 | tgd_taller_write | autoriza | active |
| ADR-HQ-FLOW-CLARO | tgd_taller_write | autoriza | active |
| ADR-HQ-FLOW-UX | tgd_taller_write | autoriza | active |
| ADR-HQ-FLOW-VIVO | tgd_taller_write | autoriza | active |
| ADR-HQ-FLUJO-ACTUALIZADO | tgd_taller_write | autoriza | active |
| ADR-HQ-FORMS-B3 | tgd_taller_write | autoriza | active |
| ADR-HQ-FORMS-REWIRE | tgd_taller_write | autoriza | active |
| ADR-HQ-FRESCO-DB | tgd_taller_write | autoriza | active |
| ADR-HQ-FRONT-COBERTURA | tgd_taller_write | autoriza | active |
| ADR-HQ-FRONTEND-CICLO | tgd_taller_write | autoriza | active |
| ADR-HQ-GO-DERIVA | tgd_taller_write | autoriza | active |
| ADR-HQ-GO-EXTRACTOR | tgd_go_extract.py | autoriza | active |
| ADR-HQ-GO-EXTRACTOR | tgd_taller_write | autoriza | active |
| ADR-HQ-GRAFO-CACHE | tgd_taller_write | autoriza | active |
| ADR-HQ-HANDOFF-HEAD | tgd_taller_write | autoriza | active |
| ADR-HQ-HASH-STREAM | tgd_taller_write | autoriza | active |
| ADR-HQ-HERENCIA-SIEMPRE | tgd_taller_write | autoriza | active |
| ADR-HQ-HIJO-ASISTENTE | tgd_taller_write | autoriza | active |
| ADR-HQ-HIJO-SELFRECONOCIDO | tgd_taller_write | autoriza | active |
| ADR-HQ-HONESTIDAD-CHECKS | tgd_taller_write | autoriza | active |
| ADR-HQ-IMPACT-1PASS | tgd_taller_write | autoriza | active |
| ADR-HQ-JEV-CONFIG | tgd_taller_write | autoriza | active |
| ADR-HQ-JEV-DIARIO | tgd_taller_write | autoriza | active |
| ADR-HQ-JEV-FUNDACION | tgd_taller_write | autoriza | active |
| ADR-HQ-JEV-PERMANENTE | tgd_taller_write | autoriza | active |
| ADR-HQ-JS-ANCLA | tgd_taller_write | autoriza | active |
| ADR-HQ-JS-EXTRACTOR | tgd_js_extract.py | autoriza | active |
| ADR-HQ-JS-EXTRACTOR | tgd_taller_write | autoriza | active |
| ADR-HQ-LIMPIEZA-COPIAS | tgd_taller_write | autoriza | active |
| ADR-HQ-MEMO-RO | tgd_taller_write | autoriza | active |
| ADR-HQ-MICROTEST-FIX | tgd_taller_write | autoriza | active |
| ADR-HQ-MIRADA-UNA | tgd_taller_write | autoriza | active |
| ADR-HQ-MODULO-RENAME | tgd_taller_write_gate.py | autoriza | active |
| ADR-HQ-MOLDE-CIERRE-GENESIS | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT10 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT10B | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT11 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT12 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT13 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT14 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT15 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT16 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT17 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT18 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT19 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT2 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT20 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT20B | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT21 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT21B | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT22 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT22B | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT23 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT24 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT25 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT26 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT27 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT28 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT29 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT3 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT30 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT31 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT32 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT33 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT34 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT35 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT36 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT37 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT38 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT39 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT4 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT40 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT41 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT42 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT43 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT5 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT6 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT7 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT8 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-BATOPT9 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-SYNC-V62 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-TAREA-FIX12 | tgd_taller_write | autoriza | active |
| ADR-HQ-MOLDE-VIVO | tgd_taller_write | autoriza | active |
| ADR-HQ-MWG-TABLES | tgd_taller_write | autoriza | active |
| ADR-HQ-NEC-COBERTURA-2063 | N-COBERTURA | autoriza | active |
| ADR-HQ-NEC-CONTRATOS-DOMINIO-2063 | N-CONTRATOS-DOMINIO | autoriza | active |
| ADR-HQ-NEC-EVIDENCIA-FRESCA-2063 | N-EVIDENCIA-FRESCA | autoriza | active |
| ADR-HQ-NEC-IMPACTO-2063 | N-IMPACTO | autoriza | active |
| ADR-HQ-NEC-NEGATIVAS-2063 | N-NEGATIVAS | autoriza | active |
| ADR-HQ-NEC-PUERTOS-2063 | N-PUERTOS | autoriza | active |
| ADR-HQ-NEEDS-SELECT | tgd_taller_write | autoriza | active |
| ADR-HQ-OBS2-DERIVE | tgd_taller_write | autoriza | active |
| ADR-HQ-OBS2-TRUNCADO | tgd_taller_write | autoriza | active |
| ADR-HQ-OBS3-BATCH | tgd_taller_write | autoriza | active |
| ADR-HQ-OCUPACION-FIRMADA | tgd_taller_write | autoriza | active |
| ADR-HQ-OCUPACION-OPCIONAL | tgd_taller_write | autoriza | active |
| ADR-HQ-OPT-CUANTIADA | tgd_taller_write | autoriza | active |
| ADR-HQ-OPT-RESET | tgd_taller_write | autoriza | active |
| ADR-HQ-P45-OCUPACION | tgd_taller_write | autoriza | active |
| ADR-HQ-P46-AISLAMIENTO | tgd_taller_write | autoriza | active |
| ADR-HQ-P51-IDEMPOTENTE | tgd_taller_write | autoriza | active |
| ADR-HQ-PAQ-ENLACE | tgd_taller_write | autoriza | active |
| ADR-HQ-PAQ-FLUJO | tgd_taller_write | autoriza | active |
| ADR-HQ-PAQ-ZONAHORARIA | tgd_taller_write | autoriza | active |
| ADR-HQ-PAQFIX-PROSA | tgd_taller_write | autoriza | active |
| ADR-HQ-PAQUETE-CANCELAR | tgd_taller_write | autoriza | active |
| ADR-HQ-PAQUETE-LISTO | tgd_taller_write | autoriza | active |
| ADR-HQ-PAQUETE-UNBUF | tgd_taller_write | autoriza | active |
| ADR-HQ-PATRONES-ABSORB | tgd_taller_write | autoriza | active |
| ADR-HQ-PATRONES-JEV | tgd_taller_write | autoriza | active |
| ADR-HQ-PATRONES-TABLA | tgd_taller_write | autoriza | active |
| ADR-HQ-PERFIL-AGNOSTICO | tgd_taller_write | autoriza | active |
| ADR-HQ-PERFIL-DOMINIO | tgd_taller_write | autoriza | active |
| ADR-HQ-PRELOAD-MENOR | tgd_taller_write | autoriza | active |
| ADR-HQ-PROCESO-AGENTE | tgd_taller_write | autoriza | active |
| ADR-HQ-PROOF-LINK | tgd_taller_write | autoriza | active |
| ADR-HQ-PYCACHE-HASH | tgd_taller_write | autoriza | active |
| ADR-HQ-REGISTRO-DATASET | tgd_taller_write | autoriza | active |
| ADR-HQ-RESPIRA | tgd_taller_write | autoriza | active |
| ADR-HQ-RESPIRA2 | tgd_taller_write | autoriza | active |
| ADR-HQ-RETIRE | P-HQ-WRITE-CHECK | autoriza | active |
| ADR-HQ-RETIRE | tgd_taller_write:retirado:1995 | autoriza | active |
| ADR-HQ-RETIRO-CYCLE-AUDIT | tgd_taller_write | autoriza | active |
| ADR-HQ-RUST-EXTRACTOR | tgd_rust_extract.py | autoriza | active |
| ADR-HQ-RUST-EXTRACTOR | tgd_taller_write | autoriza | active |
| ADR-HQ-RUST-TCOMMON | tgd_taller_write | autoriza | active |
| ADR-HQ-RUTAS-GUARDIA | tgd_taller_write | autoriza | active |
| ADR-HQ-SALUD-PUERTA-ABORT | tgd_taller_write | autoriza | active |
| ADR-HQ-SESION-FLUJO | tgd_taller_write | autoriza | active |
| ADR-HQ-SOLAPE-REAL | tgd_taller_write | autoriza | active |
| ADR-HQ-SPEC-HQ-ARB-CACHE | tgd_taller_write | autoriza | active |
| ADR-HQ-SUPERSEDE-REPAIR | tgd_taller_write | autoriza | active |
| ADR-HQ-TARJETA-HONESTA | tgd_taller_write | autoriza | active |
| ADR-HQ-TECHOS-JUSTIFICADOS | tgd_taller_write | autoriza | active |
| ADR-HQ-TIMEOUT-RETRY | tgd_taller_write | autoriza | active |
| ADR-HQ-TOTALES-VISIBLES | tgd_taller_write | autoriza | active |
| ADR-HQ-TOUR-VISTA | tgd_taller_write | autoriza | active |
| ADR-HQ-TRAZA-GATE | tgd_preflight.py | implementa | active |
| ADR-HQ-TRAZA-GATE | tgd_taller_write | autoriza | active |
| ADR-HQ-TREE-CACHE | tgd_taller_write | autoriza | active |
| ADR-HQ-UI-ZONE | tgd_taller_write | autoriza | active |
| ADR-HQ-VALIDATE-SOLO | tgd_taller_write | autoriza | active |
| ADR-HQ-VENTANA-PREFIRMA | tgd_taller_write | autoriza | active |
| ADR-HQ-VIABILIDAD-2061 | tgd_taller_write | autoriza | active |
| ADR-HQ-VISTA-MOTOR | tgd_taller_write | autoriza | active |
| ADR-HQ-WHITELIST-FUNDACION | tgd_taller_write | autoriza | active |
| ADR-HQ-WORKERS-CORES | tgd_taller_write | autoriza | active |
| ADR-HSM-ENTORNO-UMBRAL-1261 | ADR-022 | deriva | active |
| ADR-HSM-ENTORNO-UMBRAL-1261 | ADR-025 | deriva | active |
| ADR-HSM-ENTORNO-UMBRAL-1261 | ADR-082 | deriva | active |
| ADR-HSM-ENTORNO-UMBRAL-1261 | ADR-116 | deriva | active |
| ADR-IMPACT-190-1228 | ADR-031 | deriva | active |
| ADR-IMPACT-190-1228 | ADR-032 | deriva | active |
| ADR-IMPACT-CRIT-1220 | ADR-032 | deriva | active |
| ADR-IMPACT-EVIDENCE-1731 | ADR-031 | deriva | active |
| ADR-IMPACTO-APLICADOS-1240 | ADR-007 | deriva | active |
| ADR-IMPACTO-APLICADOS-1240 | ADR-031 | deriva | active |
| ADR-INTER-157 | PDR-000 | deriva | active |
| ADR-INVENTARIO-PERIMETRO-1254 | ADR-026 | deriva | active |
| ADR-JEV-ADVISORY-1150 | PDR-000 | deriva | active |
| ADR-JEV-CIERRE-1180 | PDR-000 | deriva | active |
| ADR-JEV-MIGRACION-PUERTA-1257 | ADR-031 | deriva | active |
| ADR-JEV-MIGRACION-PUERTA-1257 | ADR-JEV-SCHEMA-1179 | deriva | active |
| ADR-JEV-PRODUCTOR-V2-1178 | PDR-000 | deriva | active |
| ADR-JEV-RAG-1263 | ADR-010 | deriva | active |
| ADR-JEV-RAG-1263 | ADR-021 | deriva | active |
| ADR-JEV-SCHEMA-1179 | PDR-000 | deriva | active |
| ADR-JEV-V2-FAIL-CLOSED-1256 | ADR-082 | deriva | active |
| ADR-JEV-V2-FAIL-CLOSED-1256 | ADR-JEV-ADVISORY-1150 | deriva | active |
| ADR-JEV-V2-FAIL-CLOSED-1256 | ADR-JEV-PRODUCTOR-V2-1178 | deriva | active |
| ADR-LEYES-CICLO-VIDA-1162 | PDR-000 | deriva | active |
| ADR-LEYES-INMUTABLES-1161 | PDR-000 | deriva | active |
| ADR-LIMITES-DISENO-1806 | DEUDA-H20 | autoriza | active |
| ADR-LIMITES-DISENO-1806 | DEUDA-H24 | autoriza | active |
| ADR-LOGREF-145 | PDR-000 | deriva | active |
| ADR-LOGREF-146 | PDR-000 | deriva | active |
| ADR-MANUALES-1191 | PDR-000 | deriva | active |
| ADR-MERKLE-1214 | PDR-000 | deriva | active |
| ADR-MICROTEST-CTX | CRIT:MT-CONTEXTO-HONESTO | deriva | active |
| ADR-MICROTEST-CTX | README_MICROTEST.md | autoriza | active |
| ADR-MICROTEST-CTX | tgd_microtest_f11.py | autoriza | active |
| ADR-MURO-1224 | ADR-MURO-185 | deriva | active |
| ADR-MURO-150 | PDR-000 | deriva | active |
| ADR-MURO-162 | PDR-000 | deriva | active |
| ADR-MURO-185 | PDR-000 | deriva | active |
| ADR-MURO-CRYPTO-139 | PDR-000 | deriva | active |
| ADR-N6-INVENTARIO-159 | PDR-000 | deriva | active |
| ADR-N6-RECURSO-160 | PDR-000 | deriva | active |
| ADR-NECESIDAD-HANDOFF-1979 | N-HANDOFF | autoriza | active |
| ADR-NECESIDAD-HANDOFF-1984 | N-HANDOFF | autoriza | active |
| ADR-NUMBERING-GAP-1741 | CRIT:NUMBERING_GAP | autoriza | active |
| ADR-OBS-ENTREGA-DENOM-1252 | ADR-038 | deriva | active |
| ADR-OBS-ENTREGA-DENOM-1252 | ADR-050 | deriva | active |
| ADR-OBSERVACION-234 | tgd_frontend_check | autoriza | active |
| ADR-P24-FIX-1636 | ADR-010 | deriva | active |
| ADR-P28-FIX-1622 | ADR-026 | deriva | active |
| ADR-P31-REG-1623 | ADR-027 | deriva | active |
| ADR-P5-LEGACY-1735 | ADR-010 | deriva | active |
| ADR-PARED-PUERTA-1146 | PDR-000 | deriva | active |
| ADR-PATTERN-COMPLETE-1239 | ADR-027 | deriva | active |
| ADR-PATTERN-COMPLETE-1239 | ADR-051 | deriva | active |
| ADR-PATTERN-COVER-1413 | ADR-027 | deriva | active |
| ADR-PATTERN-FORMS-1238 | ADR-027 | deriva | active |
| ADR-PATTERN-HASH-1237 | ADR-027 | deriva | active |
| ADR-PATTERN-NOPROP-1579 | ADR-027 | deriva | active |
| ADR-PATTERN-PROP-1578 | ADR-027 | deriva | active |
| ADR-PATTERN-RECOVERY-1251 | ADR-027 | deriva | active |
| ADR-PATTERN-RECOVERY-1251 | ADR-PATTERN-HASH-1237 | deriva | active |
| ADR-PATTERN-REVALID-1258 | ADR-027 | deriva | active |
| ADR-PATTERN-REVALID-1258 | ADR-JEV-MIGRACION-PUERTA-1257 | afecta | active |
| ADR-PATTERN-REVALID-1258 | ADR-PATTERN-HASH-1237 | deriva | active |
| ADR-PATTERN-REVALID-1258 | ADR-PATTERN-RECOVERY-1251 | deriva | active |
| ADR-PORTABILIDAD-1196 | PDR-000 | deriva | active |
| ADR-PREFLIGHT-R8-1615 | ADR-010 | deriva | active |
| ADR-PREFLIGHT-R8-REVERT-1616 | ADR-010 | deriva | active |
| ADR-RACE-FIX-1398 | ADR-010 | deriva | active |
| ADR-REAUDITORIA-1193 | PDR-000 | deriva | active |
| ADR-REAUDITORIA-163 | PDR-000 | deriva | active |
| ADR-RETIRO-F22I-F22C | PDR-002 | deriva | active |
| ADR-REVIEW-135 | PDR-002 | deriva | active |
| ADR-RUNNER-COMPAT-1259 | ADR-026 | deriva | active |
| ADR-RUNNER-COMPAT-1259 | ADR-051 | deriva | active |
| ADR-RUNNER-COMPAT-1259 | ADR-125 | deriva | active |
| ADR-RUNNER-GOBERNANZA-1246 | ADR-026 | deriva | active |
| ADR-RUNNER-GOBERNANZA-1246 | ADR-050 | deriva | active |
| ADR-RUNNER-GOBERNANZA-1246 | ADR-125 | deriva | active |
| ADR-RUNNER-HOTFIX-1247 | ADR-046 | deriva | active |
| ADR-RUNNER-HOTFIX-1247 | ADR-GATE-DOUBLE-1216 | deriva | active |
| ADR-RUNNER-HOTFIX-1247 | ADR-RUNNER-GOBERNANZA-1246 | deriva | active |
| ADR-RUNNER-TREN-VACIO-1260 | ADR-125 | deriva | active |
| ADR-RUNNER-TREN-VACIO-1260 | ADR-RUNNER-COMPAT-1259 | deriva | active |
| ADR-SANDBOX-CUSTODIA-1234 | ADR-015 | deriva | active |
| ADR-SANDBOX-CUSTODIA-1234 | ADR-026 | deriva | active |
| ADR-SANDBOX-CUSTODIA-1234 | ADR-050 | deriva | active |
| ADR-SEGMENTACION-DIARIO-1808 | DEUDA-H22 | autoriza | active |
| ADR-SEGMENTACION-DIARIO-1808 | DEUDA-SIN-CUOTAS | autoriza | active |
| ADR-SELLO-DEBT-128 | PDR-002 | deriva | active |
| ADR-SESIONES-AMEND-1192 | PDR-000 | deriva | active |
| ADR-SIN-DANO-161 | PDR-000 | deriva | active |
| ADR-SLA-133 | PDR-010 | deriva | active |
| ADR-SPEC-SIN-HASH-1617 | ADR-010 | deriva | active |
| ADR-SUPERSEDE-TECHO-155 | PDR-000 | deriva | active |
| ADR-SUPERSEDES-CIERRE-1255 | ADR-015 | deriva | active |
| ADR-SUPERSEDES-CIERRE-1255 | ADR-CIERRE-RUNNER-1195 | deriva | active |
| ADR-T14-GENERICO-001 | CRIT:C-GENERICO-R-MIN-01 | deriva | active |
| ADR-T14-GENERICO-001 | CRIT:C-GENERICO-R-MIN-02 | deriva | active |
| ADR-T14-GENERICO-001 | CRIT:C-GENERICO-R-MIN-03 | deriva | active |
| ADR-T14-GENERICO-001 | autoeval@instalador | valida | active |
| ADR-T14-GENERICO-001 | p_generico_fuentes | autoriza | active |
| ADR-T14-GENERICO-001 | p_items | autoriza | active |
| ADR-T14-MULTIMEDIA_USB-001 | CRIT:C-MULTIMEDIA_USB-MOD-10 | deriva | active |
| ADR-T14-MULTIMEDIA_USB-001 | CRIT:C-MULTIMEDIA_USB-MOD-ACT | deriva | active |
| ADR-T14-MULTIMEDIA_USB-001 | CRIT:C-MULTIMEDIA_USB-MOD-CICLO | deriva | active |
| ADR-T14-MULTIMEDIA_USB-001 | p_modulos | autoriza | active |
| ADR-T14-MULTIMEDIA_USB-001 | p_multimedia_usb_fuentes | autoriza | active |
| ADR-T14-MULTIMEDIA_USB-001 | propietario-evaluador@f22qt14 | valida | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-18 | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-ADMIN-EDAD | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-ADULTO-PUBLICO | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-ANCLA-EXT | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-CLS | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-COMENTARIO-MODERADOR | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-COMENTARIO-SECCION | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-COMENTARIO-TEXTO | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-EFECTO-FALLBACK | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-ENLACE-HTTPS | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-ENLACE-SIN-TOKEN | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-INP | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-INSTA-SEP | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-LCP | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-MEDIA-ALT | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-MEDIA-CONSENTIMIENTO | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-MEDIA-LICENCIA | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-MEDIA-TITULARIDAD | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-PRIVACIDAD | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-RECIBO-EXT | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-SECC-ACTIVA | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-SECC-CENSO | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-SECCION-CONTIGUA | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-SECCION-ORDEN | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-SECCION-TITULO | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-SECCION-VACIA | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-SUSTITUCION | deriva | active |
| ADR-T14-PROMO_HUB-001 | CRIT:C-PROMO_HUB-HUB-TIKTOK-SEP | deriva | active |
| ADR-T14-PROMO_HUB-001 | p_comentarios | autoriza | active |
| ADR-T14-PROMO_HUB-001 | p_efectos | autoriza | active |
| ADR-T14-PROMO_HUB-001 | p_enlaces | autoriza | active |
| ADR-T14-PROMO_HUB-001 | p_media | autoriza | active |
| ADR-T14-PROMO_HUB-001 | p_metricas | autoriza | active |
| ADR-T14-PROMO_HUB-001 | p_perfiles | autoriza | active |
| ADR-T14-PROMO_HUB-001 | p_promo_hub_fuentes | autoriza | active |
| ADR-T14-PROMO_HUB-001 | p_secciones | autoriza | active |
| ADR-T14-PROMO_HUB-001 | p_sitio | autoriza | active |
| ADR-T14-PROMO_HUB-001 | p_sustituciones | autoriza | active |
| ADR-T14-PROMO_HUB-001 | promo-evaluador@dominio | valida | active |
| ADR-TASK-LINKS-1241 | ADR-039 | deriva | active |
| ADR-TASK-LINKS-1241 | ADR-050 | deriva | active |
| ADR-TECHO-DOMINIO-136 | PDR-000 | deriva | active |
| ADR-TECHO-SSOT-1730 | ADR-003 | deriva | active |
| ADR-TECHO-TRAZ-147 | PDR-000 | deriva | active |
| ADR-TECHOS-FAIL-CLOSED-1253 | ADR-025 | deriva | active |
| ADR-TECHOS-FAIL-CLOSED-1253 | ADR-TECHOS-VIGENTES-1233 | deriva | active |
| ADR-TECHOS-VIGENTES-1233 | ADR-025 | deriva | active |
| ADR-TRAZABILIDAD-144 | PDR-000 | deriva | active |
| ADR-TREN-149 | PDR-000 | deriva | active |
| ADR-TREN-CIERRE-164 | PDR-000 | deriva | active |
| ADR-TREN-RUNNER-1136 | PDR-000 | deriva | active |
| ADR-V82-1227 | ADR-069 | deriva | active |
| ADR-V82-CONTEXT-1243 | ADR-069 | deriva | active |
| ADR-V82-H8-SAFE-1245 | ADR-069 | deriva | active |
| ADR-VALIDATE-JSON-1736 | ADR-010 | deriva | active |
| ADR-VENTANA-COBERTURA-CONTEXT | PDR-002 | deriva | active |
| ADR-VENTANA-HUMAN-GATE | PDR-002 | deriva | active |
| ADR-VENTANA-IMPACT | PDR-002 | deriva | active |
| ADR-VERIF-PASO-1412 | ADR-010 | deriva | active |
| ADR-VERIFICACION-152 | PDR-000 | deriva | active |
| ADR-WAIVER-POLITICA-134 | PDR-007 | deriva | active |
| ADR-WHITELIST-1221 | ADR-069 | deriva | active |
| ADV-SYNC-EXENCION-1147 | PDR-000 | deriva | active |
| ARQ-JEFE | D1 | afecta | active |
| D1 | vistas | afecta | active |
| D1 | vistas | deriva | active |
| D4/C1 | D4 | deriva | active |
| D4/C2 | D4 | deriva | active |
| D4/C3 | D4 | deriva | active |
| D5 | D8 | deriva | active |
| D7 | D4 | afecta | active |
| E1 | P2 | afecta | active |
| JUEZ-C06-C08-137 | PDR-002 | deriva | active |
| JUEZ-C23-001 | PDR-002 | deriva | active |
| N6-DISENO-138 | PDR-000 | deriva | active |
| ORQ-FLUJO-SECUENCIAL | CRIT:ROLE_SIMULATED | valida | active |
| ORQ-FLUJO-SECUENCIAL | P4 | deriva | active |
| ORQ-FLUJO-SECUENCIAL | PDR-001 | deriva | active |
| P-BODEGA | D-STOCK | afecta | active |
| P-CAJA | D-VENTAS | afecta | active |
| P-FRONTEND | P-FRONTEND-HARNESS | deriva | active |
| P-FRONTEND | P-FRONTEND-INTAKE | deriva | active |
| P-FRONTEND | P-FRONTEND-PROY | deriva | active |
| P-FRONTEND | P-FRONTEND-REG | deriva | active |
| P-FRONTEND-HARNESS | tgd_frontend_harness | implementa | active |
| P-FRONTEND-HARNESS | tgd_frontend_harness | usa | deprecated — deprecada: OBS-2: usa se reserva para imports de contracts; esta arista es implementación de proceso |
| P-FRONTEND-INTAKE | tgd_frontend_intake | implementa | active |
| P-FRONTEND-INTAKE | tgd_frontend_intake | usa | deprecated — deprecada: OBS-2: usa se reserva para imports de contracts; esta arista es implementación de proceso |
| P-FRONTEND-PROY | tgd_frontend_gateway | implementa | active |
| P-FRONTEND-PROY | tgd_frontend_gateway | usa | deprecated — deprecada: OBS-2: usa se reserva para imports de contracts; esta arista es implementación de proceso |
| P-FRONTEND-PROY | tgd_frontend_graph | implementa | active |
| P-FRONTEND-PROY | tgd_frontend_graph | usa | deprecated — deprecada: OBS-2: usa se reserva para imports de contracts; esta arista es implementación de proceso |
| P-FRONTEND-PROY | tgd_frontend_ui | implementa | active |
| P-FRONTEND-PROY | tgd_frontend_ui | usa | deprecated — deprecada: OBS-2: usa se reserva para imports de contracts; esta arista es implementación de proceso |
| P-FRONTEND-REG | tgd_frontend_registry | implementa | active |
| P-FRONTEND-REG | tgd_frontend_registry | usa | deprecated — deprecada: OBS-2: usa se reserva para imports de contracts; esta arista es implementación de proceso |
| P-HQ-WRITE-CHECK | tgd_taller_write_check.py | implementa | active |
| P2 | P2.1 | implementa | active |
| P2 | P2.2 | implementa | active |
| P2 | P2.3 | implementa | active |
| P2.1 | D2 | afecta | active |
| P2.2 | D2 | afecta | active |
| P2.3 | D2 | afecta | active |
| P2.3 | D9 | afecta | active |
| P2.3 | E2 | afecta | active |
| P4.1 | D4/C1 | implementa | active |
| P4.1 | P4.2 | implementa | active |
| P4.2 | D4/C2 | implementa | active |
| P4.2 | D4/C3 | implementa | active |
| P4.2 | P4.3 | implementa | active |
| P4.3 | P6.1 | afecta | active |
| P4.3 | PDR-002 | deriva | active |
| P5 | D5 | implementa | active |
| P5 | D8 | implementa | active |
| P5 | E3 | afecta | active |
| P6.1 | D1 | valida | active |
| P6.1 | D3 | valida | active |
| P6.2 | D6 | afecta | active |
| P6.2 | E2 | afecta | active |
| P6.3 | D6 | implementa | active |
| P8 | D6 | valida | active |
| P8 | PDR-002 | deriva | active |
| P9 | D3 | afecta | active |
| P9 | P7 | afecta | active |
| P9 | P7 | deriva | active |
| P9 | PDR-005 | deriva | active |
| PDR-000 | ADR-000 | deriva | active |
| PDR-000 | CRIT:PRINCIPLE_BROKEN | deriva | active |
| PDR-000 | CRIT:UNDECLARED_FLOW | deriva | active |
| PDR-000 | P1 | autoriza | active |
| PDR-000 | P6 | autoriza | active |
| PDR-001 | CRIT:REEXECUTION_WASTE | deriva | active |
| PDR-001 | CRIT:SEQUENCE_BYPASS | deriva | active |
| PDR-001 | P4 | autoriza | active |
| PDR-002 | CRIT:ADVISOR_VOTED | deriva | active |
| PDR-002 | CRIT:AUTHOR_EQUALS_JUDGE | deriva | active |
| PDR-002 | CRIT:DISSENT_MISSING | deriva | active |
| PDR-002 | CRIT:GATE_BLIND_TO_OBJECTIONS | deriva | active |
| PDR-002 | CRIT:ROLE_SIMULATED | deriva | active |
| PDR-002 | P6 | autoriza | active |
| PDR-002 | tgd_context_judge.py | autoriza | active |
| PDR-002 | tgd_roles.py | autoriza | active |
| PDR-003 | CRIT:GRAPH_FAIL_CLOSED | deriva | active |
| PDR-003 | CRIT:IMPACT_CACHE_STALE | deriva | active |
| PDR-003 | CRIT:SILENT_RETIRE | deriva | active |
| PDR-003 | CRIT:TEST_STATE_INVALID | deriva | active |
| PDR-003 | CRIT:TIMEOUT_AS_PASS | deriva | active |
| PDR-003 | D4/C3 | autoriza | active |
| PDR-003 | tgd_testsel.py | autoriza | active |
| PDR-004 | CRIT:ABSORPTION_GATE_BYPASS | deriva | active |
| PDR-004 | CRIT:ADVISORY_EXECUTED | deriva | active |
| PDR-004 | CRIT:AMENDMENT_UNSIGNED | deriva | active |
| PDR-004 | CRIT:SKILL_ON_PROBATION_WRITE | deriva | active |
| PDR-004 | P3 | autoriza | active |
| PDR-005 | CRIT:BUILD_ORDER_VIOLATION | deriva | active |
| PDR-005 | CRIT:MODE_UNDECLARED | deriva | active |
| PDR-005 | CRIT:README_DRIFT | deriva | active |
| PDR-005 | P7 | autoriza | active |
| PDR-005 | tgd_generate_views.py | autoriza | active |
| PDR-006 | CRIT:AGENT_FOR_HUMAN | deriva | active |
| PDR-006 | CRIT:HUMAN_GATE_SKIPPED | deriva | active |
| PDR-006 | CRIT:UNDECLARED_HUMAN_POINT | deriva | active |
| PDR-006 | D9 | autoriza | active |
| PDR-006 | E2 | autoriza | active |
| PDR-007 | CRIT:BUDGET_EXCEEDED | deriva | active |
| PDR-007 | CRIT:DEBT_EXPIRED_BLOCKING | deriva | active |
| PDR-007 | CRIT:DEBT_UNSIGNED | deriva | active |
| PDR-007 | CRIT:WAIVER_UNSIGNED | deriva | active |
| PDR-007 | D6 | autoriza | active |
| PDR-008 | CRIT:N1_BASELINE_MISSING | deriva | active |
| PDR-008 | D1 | autoriza | active |
| PDR-008 | P6 | autoriza | active |
| PDR-008 | tgd_persistence_adapter.py | autoriza | active |
| PDR-008 | tgd_sustrato_adapter.py | autoriza | active |
| PDR-009 | CRIT:GATE_DOUBLE_MISMATCH | deriva | active |
| PDR-009 | P6 | autoriza | active |
| PDR-009 | PDR-003 | deriva | active |
| PDR-009 | tgd_battery_f11.py | autoriza | active |
| PDR-009 | tgd_battery_f11c.py | autoriza | active |
| PDR-009 | tgd_battery_f11d.py | autoriza | active |
| PDR-009 | tgd_battery_f8.py | autoriza | active |
| PDR-009 | tgd_context_judge.py | autoriza | active |
| PDR-010 | CRIT:HUMAN_SLA_EXPIRED | deriva | active |
| PDR-010 | D9 | autoriza | active |
| PDR-010 | PDR-006 | deriva | active |
| PDR-010 | PDR-007 | deriva | active |
| PDR-011 | ADR-006 | deriva | active |
| PDR-011 | ADR-010 | deriva | active |
| PDR-011 | ADR-012 | deriva | active |
| PDR-011 | CRIT:IMPACT_FLOW_BYPASSED | deriva | active |
| PDR-011 | P1 | autoriza | active |
| PDR-011 | P3 | autoriza | active |
| PDR-011 | P6 | autoriza | active |
| PDR-011 | tgd_amend.py | autoriza | active |
| PDR-011 | tgd_instrument_check.py | autoriza | active |
| PDR-040 | ADR-010 | deriva | active |
| PDR-041 | ADR-038 | deriva | active |
| REGISTRO:DEUDAS | AUDIT-HASH-ENC | deriva | active |
| REGISTRO:DEUDAS | AUDIT-HASH-F84S2 | deriva | active |
| REGISTRO:DEUDAS | AUDIT-HASH-HISTORICO | deriva | active |
| REGISTRO:DEUDAS | AUDIT-HASH-MAPA-B | deriva | active |
| REGISTRO:DEUDAS | AUDIT-LOGREF-183 | deriva | active |
| REGISTRO:DEUDAS | B3-ARTICULADO | deriva | active |
| REGISTRO:DEUDAS | BATERIA-COPY-ZIP | deriva | active |
| REGISTRO:DEUDAS | C5-F16-SIN-EJECUTAR | deriva | active |
| REGISTRO:DEUDAS | CAP-02-VACUO | deriva | active |
| REGISTRO:DEUDAS | CAPACIDADES_COMPLETA_SIN_N_N | deriva | active |
| REGISTRO:DEUDAS | CONSTRUCTOR-NID-ABORTO | deriva | active |
| REGISTRO:DEUDAS | DEBT-PLAZO-NO-ACTUALIZABLE | deriva | active |
| REGISTRO:DEUDAS | DEFECTO-ENCODING-F16 | deriva | active |
| REGISTRO:DEUDAS | DEFECTO-INTEGRIDAD-316 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-732-C70 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-732-DU | deriva | active |
| REGISTRO:DEUDAS | DEUDA-732-DW | deriva | active |
| REGISTRO:DEUDAS | DEUDA-A10-H02 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-A10-H03 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-A12-N01 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-A12-N02 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-A12-N03 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-A13-C01 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-A13-N03 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-A13-N04 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-A13-N05 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-A13-N06 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-A13-N07 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-ADVERSARIAL-COBERTURA | deriva | active |
| REGISTRO:DEUDAS | DEUDA-ARBITER-LOOP-101 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-ARBITER-REPOSICION-102 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-AUD-CACHE-ACCESS | deriva | active |
| REGISTRO:DEUDAS | DEUDA-AUD-HUERFANOS | deriva | active |
| REGISTRO:DEUDAS | DEUDA-AUD-JEV-CLASIFICAR | deriva | active |
| REGISTRO:DEUDAS | DEUDA-AUD-MAPA-COBERTURA | deriva | active |
| REGISTRO:DEUDAS | DEUDA-AUD-MOTOR-VISIBLE | deriva | active |
| REGISTRO:DEUDAS | DEUDA-AUD-PATRONES-DOS | deriva | active |
| REGISTRO:DEUDAS | DEUDA-AUD-REGISTRO-DATASET | deriva | active |
| REGISTRO:DEUDAS | DEUDA-AUD-RUTAS-ESCRITURA | deriva | active |
| REGISTRO:DEUDAS | DEUDA-AUD-TABLAS-CERO | deriva | active |
| REGISTRO:DEUDAS | DEUDA-AUD-TECHOS | deriva | active |
| REGISTRO:DEUDAS | DEUDA-AUDIT-LOGPATH | deriva | active |
| REGISTRO:DEUDAS | DEUDA-BATERIA-PREFLIGHT | deriva | active |
| REGISTRO:DEUDAS | DEUDA-D11-06 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-D11-07 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-DIVISION-AMEND | deriva | active |
| REGISTRO:DEUDAS | DEUDA-ENFORCEMENT-100 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-F20-H1 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-F20-H2 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-F20-H4 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-F20-H5 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-F21-G1 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-F22C-01 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-F22F-01 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-F22G-01 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-F22I-01 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-F22L-TECHO-56K | deriva | active |
| REGISTRO:DEUDAS | DEUDA-FRONTEND-NODE-CONTRACT | deriva | active |
| REGISTRO:DEUDAS | DEUDA-GSH-NO-RESOLUBLE-101 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-H11 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-H12 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-H15 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-H16 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-H18 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-H20 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-H21 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-H22 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-H23 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-H24 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-H25 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-HIJO-BATERIA-BASE | deriva | active |
| REGISTRO:DEUDAS | DEUDA-HIJO-H1-PARIDAD | deriva | active |
| REGISTRO:DEUDAS | DEUDA-MEM-TELEMETRIA | deriva | active |
| REGISTRO:DEUDAS | DEUDA-MOLDE-VIVO-72 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-N03 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-OPS-MUERTAS | deriva | active |
| REGISTRO:DEUDAS | DEUDA-PATTERN-SIN-FORMAS | deriva | active |
| REGISTRO:DEUDAS | DEUDA-PREFLIGHT-DRIFT-ARCHIVO | deriva | active |
| REGISTRO:DEUDAS | DEUDA-PROOF-FRESCURA | deriva | active |
| REGISTRO:DEUDAS | DEUDA-SIN-CUOTAS | deriva | active |
| REGISTRO:DEUDAS | DEUDA-SIN-IDENTIDAD-DE-OPERADOR | deriva | active |
| REGISTRO:DEUDAS | DEUDA-V52-CUSTODIA-01 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-V52-CUSTODIA-02 | deriva | active |
| REGISTRO:DEUDAS | DEUDA-V7-CICLO-REGISTRO | deriva | active |
| REGISTRO:DEUDAS | DEUDA-V7-MOTOR-AST | deriva | active |
| REGISTRO:DEUDAS | DEUDA-V7-PROOF-GSH | deriva | active |
| REGISTRO:DEUDAS | DEUDA-V8-HISTORIA-NULL | deriva | active |
| REGISTRO:DEUDAS | DEUDA-V82-AVISOS-H7 | deriva | active |
| REGISTRO:DEUDAS | GATE-TECHO-DECLARACION | deriva | active |
| REGISTRO:DEUDAS | GOBERNADOR-SIN-CHECK | deriva | active |
| REGISTRO:DEUDAS | H9-LISTA-NEGRA | deriva | active |
| REGISTRO:DEUDAS | HIJO-CHECK-RUTA-EVAL | deriva | active |
| REGISTRO:DEUDAS | HIJO-MANIFIESTO-VIEJO | deriva | active |
| REGISTRO:DEUDAS | HISTORIA-CIERRE-655 | deriva | active |
| REGISTRO:DEUDAS | IMPACTOS_NO_VISIBLES_282 | deriva | active |
| REGISTRO:DEUDAS | JEV-GATE-SIN-LECTORES | deriva | active |
| REGISTRO:DEUDAS | LEYES-0.9158-BLOQUEADO | deriva | active |
| REGISTRO:DEUDAS | MICROTEST-ONBOARDED-PARCIAL | deriva | active |
| REGISTRO:DEUDAS | MURO-13-TECHOS | deriva | active |
| REGISTRO:DEUDAS | O2-PRUEBA-DECISIVA | deriva | active |
| REGISTRO:DEUDAS | P25.28-LATENCIA-ABSOLUTA | deriva | active |
| REGISTRO:DEUDAS | P25.28-MEDIR-TRABAJO | deriva | active |
| REGISTRO:DEUDAS | PARED-SQL-PROSA | deriva | active |
| REGISTRO:DEUDAS | PROOF-NOMBRE-REUTILIZADO | deriva | active |
| REGISTRO:DEUDAS | PROOF-RANCIO-FIXTURES | deriva | active |
| REGISTRO:DEUDAS | PROOF-UTF16-POWERSHELL | deriva | active |
| REGISTRO:DEUDAS | RECIBO-EXTERNO-AUSENTE | deriva | active |
| REGISTRO:DEUDAS | TECHO-CICLO-1262-HASH | deriva | active |
| REGISTRO:DEUDAS | TECHO-EVIDENCIA-365 | deriva | active |
| REGISTRO:DEUDAS | TECHO-HASH-ENC-P1B | deriva | active |
| REGISTRO:DEUDAS | TECHO-HASH-ENC-P1D | deriva | active |
| REGISTRO:DEUDAS | TECHO-HASH-F84S2 | deriva | active |
| REGISTRO:DEUDAS | TECHO-HASH-H18-C2D2 | deriva | active |
| REGISTRO:DEUDAS | TECHO-HASH-H18-MAPAB | deriva | active |
| REGISTRO:DEUDAS | TECHO-HASH-H18-PATTERN | deriva | active |
| REGISTRO:DEUDAS | TECHO-TRAZABILIDAD-1102 | deriva | active |
| REGISTRO:DEUDAS | TECHO-TRAZABILIDAD-147 | deriva | active |
| REGISTRO:DEUDAS | VERIF-REG-AUSENTE | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:ADAPTER_MIGRADOS | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:ADV_FRESCURA_DESDE | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:ADV_UMBRAL | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:AGENTS_NUCLEO_ANCLA | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:AUDIT_REASONING_UMBRAL | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:BAT-2064-CORRECCION | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:CAPACIDADES_SIN_NEGATIVA_DESDE | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:CARRIL_B_ACTIVO | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:CHECKPOINT_ARTIFACT_ROOT | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:CHECKPOINT_LEGACY_CONTROL_SHA256 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:CHECKPOINT_LEGACY_COUNT | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:CHECKPOINT_LEGACY_METADATA | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:CHECKPOINT_LEGACY_SET_SHA256 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:CIERRE_CASAS_SUPERSEDE_733 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:CIERRE_CASAS_SUPERSEDE_734 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:CIERRE_FASE_10 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:CONTEXT_COMPACT_1248 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:CONTEXT_HOTFIX_1250 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:DIVISION_F13_BATERIA_F10 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:DOMINIO_EXTRAER_RAICES | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:DOMINIO_V52_DIAG | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:DOMINIO_V52_EVAL | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:DOMINIO_V52_RUN | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:ENDURECIMIENTO_A10_H01 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:ENTREGA_V52 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:ERRATA_A10_H02 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:ERRATA_A10_H03 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:EVID_VIVA_FASE_10 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F1_INSTR_CAUSA_2 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F1_INSTR_CAUSA_3 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F1_INSTR_CAUSA_4 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F1_INSTR_CAUSA_5 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F1_INSTR_CAUSA_6 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F1_INSTR_CAUSA_6_HOTFIX | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F22C_CS_B_CLAUSURA | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F22C_EVOLVE_V10 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F22C_FIXTURE_P2312 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F22F_NEWE_FIX | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F22G_AUTOGRAFO | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F22G_PRUEBA_MODULO_NUEVO | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F22I_FIXTURE_P2713 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F22I_HOOK_OBS1 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F22I_REPARACION | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F22L_GOBERNANZA_TAREAS | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F22NT01_CIERRE | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F22NT01_H2_RESUELTO | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F22QT04R_SYNC | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F22QT05_SYNC | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F22QT06_GATE_PLAN | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F22QT07_AUDITORIA | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F22QT08_LIMPIEZA | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F22QT08_REMEDIACION_BOVEDA | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F22QT08_REMEDIACION_NEWE | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:F22QT10_LEY_INTEGRIDAD | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:FASE_12_ENMIENDA | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:FASE_12_FIXES | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:FASE_12_T13 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:FASE_13_T02 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:FASE_13_T02B | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:FASE_13_T03 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:FASE_13_T05 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:FASE_13_T06 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:FASE_13_T07 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:FASE_13_T08 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:FASE_15_T01 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:FASE_15_T05 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:FASE_15_T06 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:FASE_15_T07 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:FASE_16_PATTERNS_DESDE | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:FUNDACION | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:GLOBAL_STATE_HASH | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:HANDOFF_CORRECCION_ABIERTAS | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:HANDOFF_CORRECCION_CERRADO_ORIGINAL | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:HANDOFF_CORRECCION_FECHA | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:HANDOFF_CORRECCION_VALIDATE | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:HERENCIA_AGNOSTICA_V11_1 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:HERENCIA_AGNOSTICA_V11_1C | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:JEV_ENDPOINT | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:JEV_MODELO | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:JEV_PROVEEDOR | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:MEMORIA_GENERACION | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:MEMORIA_ORIGEN_SHA256 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:MICROTEST_CONTEXTO_V11_2 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:MICROTEST_EVIDENCIA_VIVA_V11_2 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:MICROTEST_FUNDACION_AGNOSTICA_V11_2 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:MICROTEST_LINEA_BASE_PUBLICADA_V11_2 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:MOTOR_V8_CHECKS_F2 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:N0_BASELINE_JSON | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:N0_BASELINE_SHA256 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:NECESIDAD_VIABILIDAD_N-COBERTURA | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:NECESIDAD_VIABILIDAD_N-CONTRATOS-DOMINIO | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:NECESIDAD_VIABILIDAD_N-EVIDENCIA-FRESCA | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:NECESIDAD_VIABILIDAD_N-IMPACTO | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:NECESIDAD_VIABILIDAD_N-NEGATIVAS | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:NECESIDAD_VIABILIDAD_N-PUERTOS | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:NEXT_SESSION_PLAN_SHA | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:PATTERN_FORMAS_DESDE | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:PATTERN_RECOVERY_1251 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:PATTERN_REVALIDATION_1258 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:PROYECTO_ID | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:REMEDIACION_V2 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:REMEDIACION_V4 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:REMEDIACION_V6 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:RUNNER_COMPAT_1259 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:RUNNER_GOBERNANZA_1246 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:RUNNER_HOTFIX_1247 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:RUNNER_TREN_VACIO_1260 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:SCHEMA_VERSION | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:SKILL_PROYECTO_V17_PROBADA | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:SKILL_PROYECTO_V18_HASH | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:SSOT_VERSION | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:TECHO_AMEND | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:TECHO_AMEND_PROXIMO | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:TX_OWNER | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:VENTANA_HISTORIA_EXENTA | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:dataset:DATASET_v10 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:dataset:DATASET_v8 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:dataset:DATASET_v9 | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:ocupacion:agente-hq62@fase62:frontend | deriva | active |
| REGISTRO:SSOT_META | ssot_meta:ocupacion:agente-hq62@fase62:motor | deriva | active |
| TAREA-CICLO-1264 | ADR-JEV-RAG-1263 | implementa | deprecated — deprecada: extremo TAREA no declarado en el grafo; la tarea se ancla por changeset_id, no por arista |
| TGD | ADR-010 | implementa | active |
| adapters.mjs | db.mjs | usa | active |
| adapters.mjs | tgd_js_extract.py | usa | active |
| api.mjs | tgd_js_extract.py | usa | active |
| app.mjs | api.mjs | usa | active |
| app.mjs | atlas.mjs | usa | active |
| app.mjs | audit.mjs | usa | active |
| app.mjs | flow.mjs | usa | active |
| app.mjs | glossary.mjs | usa | active |
| app.mjs | guides.mjs | usa | active |
| app.mjs | harness.mjs | usa | active |
| app.mjs | help.mjs | usa | active |
| app.mjs | intake.mjs | usa | active |
| app.mjs | motor.mjs | usa | active |
| app.mjs | onboarding.mjs | usa | active |
| app.mjs | registry.mjs | usa | active |
| app.mjs | session.mjs | usa | active |
| app.mjs | tgd_js_extract.py | usa | active |
| app.mjs | timeline.mjs | usa | active |
| app.mjs | ui.mjs | usa | active |
| atlas.mjs | api.mjs | usa | active |
| atlas.mjs | graph.mjs | usa | active |
| atlas.mjs | tgd_js_extract.py | usa | active |
| atlas.mjs | ui.mjs | usa | active |
| audit.mjs | api.mjs | usa | active |
| audit.mjs | glossary.mjs | usa | active |
| audit.mjs | help.mjs | usa | active |
| audit.mjs | tgd_js_extract.py | usa | active |
| audit.mjs | ui.mjs | usa | active |
| audit_measure.mjs | tgd_js_extract.py | usa | active |
| backup.mjs | db.mjs | usa | active |
| backup.mjs | tgd_js_extract.py | usa | active |
| catalog.mjs | db.mjs | usa | active |
| catalog.mjs | tgd_js_extract.py | usa | active |
| check.mjs | catalog.mjs | usa | active |
| check.mjs | db.mjs | usa | active |
| check.mjs | registry.mjs | usa | active |
| check.mjs | server.mjs | usa | active |
| check.mjs | start.mjs | usa | active |
| check.mjs | tgd_js_extract.py | usa | active |
| db.mjs | tgd_js_extract.py | usa | active |
| diagram.mjs | tgd_js_extract.py | usa | active |
| elements | flows | afecta | active |
| encoding_scan.mjs | tgd_js_extract.py | usa | active |
| entrada del ciclo | PDR-001 | deriva | active |
| files.mjs | db.mjs | usa | active |
| files.mjs | tgd_js_extract.py | usa | active |
| flow.mjs | api.mjs | usa | active |
| flow.mjs | diagram.mjs | usa | active |
| flow.mjs | tgd_js_extract.py | usa | active |
| flow.mjs | ui.mjs | usa | active |
| flows | vistas | afecta | active |
| glossary.mjs | help.mjs | usa | active |
| glossary.mjs | tgd_js_extract.py | usa | active |
| graph.mjs | tgd_js_extract.py | usa | active |
| guides.mjs | tgd_js_extract.py | usa | active |
| harness.mjs | api.mjs | usa | active |
| harness.mjs | db.mjs | usa | active |
| harness.mjs | tgd_js_extract.py | usa | active |
| harness.mjs | ui.mjs | usa | active |
| harness_measure.mjs | harness.mjs | usa | active |
| harness_measure.mjs | tgd_js_extract.py | usa | active |
| harness_negative.mjs | harness.mjs | usa | active |
| harness_negative.mjs | tgd_js_extract.py | usa | active |
| help.mjs | tgd_js_extract.py | usa | active |
| hierarchy.mjs | db.mjs | usa | active |
| hierarchy.mjs | diagram.mjs | usa | active |
| hierarchy.mjs | hierarchy.mjs | usa | active |
| hierarchy.mjs | tgd_js_extract.py | usa | active |
| hierarchy_negative.mjs | hierarchy.mjs | usa | active |
| hierarchy_negative.mjs | tgd_js_extract.py | usa | active |
| intake.mjs | api.mjs | usa | active |
| intake.mjs | tgd_js_extract.py | usa | active |
| intake.mjs | ui.mjs | usa | active |
| intake_measure.mjs | intake.mjs | usa | active |
| intake_measure.mjs | tgd_js_extract.py | usa | active |
| interpretations.mjs | db.mjs | usa | active |
| interpretations.mjs | tgd_js_extract.py | usa | active |
| invocations.mjs | db.mjs | usa | active |
| invocations.mjs | tgd_js_extract.py | usa | active |
| measure_cwv.mjs | tgd_js_extract.py | usa | active |
| motor.mjs | api.mjs | usa | active |
| motor.mjs | tgd_js_extract.py | usa | active |
| motor.mjs | ui.mjs | usa | active |
| motor_v8 | padre_t14_congelado | valida | active |
| needs_measure.mjs | tgd_js_extract.py | usa | active |
| needs_state.mjs | db.mjs | usa | active |
| needs_state.mjs | tgd_js_extract.py | usa | active |
| onboarding.mjs | tgd_js_extract.py | usa | active |
| p_comentarios | d_comentarios | deriva | active |
| p_efectos | d_efectos | deriva | active |
| p_enlaces | d_enlaces | deriva | active |
| p_generico_fuentes | d_generico_fuentes | deriva | active |
| p_generico_fuentes | d_generico_fuentes | usa | deprecated — deprecada: arista de dominio reclasificada a deriva (OBS-2: usa es import de contracts) |
| p_items | d_items | deriva | active |
| p_items | d_items | usa | deprecated — deprecada: arista de dominio reclasificada a deriva (OBS-2: usa es import de contracts) |
| p_media | d_media | deriva | active |
| p_metricas | d_metricas | deriva | active |
| p_modulos | d_modulos | afecta | active |
| p_modulos | d_modulos | usa | deprecated — deprecada: usa sin conexi?n AST: reconciliaci?n contract_sync |
| p_multimedia_usb_fuentes | d_multimedia_usb_fuentes | afecta | active |
| p_multimedia_usb_fuentes | d_multimedia_usb_fuentes | usa | deprecated — deprecada: usa sin conexi?n AST: reconciliaci?n contract_sync |
| p_perfiles | d_perfiles | deriva | active |
| p_promo_hub_fuentes | d_promo_hub_fuentes | deriva | active |
| p_secciones | d_secciones | deriva | active |
| p_sitio | d_sitio | deriva | active |
| p_sustituciones | d_sustituciones | deriva | active |
| paquete_listo | P7 | afecta | active |
| perf.mjs | tgd_js_extract.py | usa | active |
| registry.mjs | api.mjs | usa | active |
| registry.mjs | db.mjs | usa | active |
| registry.mjs | harness.mjs | usa | active |
| registry.mjs | invocations.mjs | usa | active |
| registry.mjs | tgd_js_extract.py | usa | active |
| registry.mjs | ui.mjs | usa | active |
| registry_measure.mjs | registry.mjs | usa | active |
| registry_measure.mjs | tgd_js_extract.py | usa | active |
| server.mjs | backup.mjs | usa | active |
| server.mjs | catalog.mjs | usa | active |
| server.mjs | db.mjs | usa | active |
| server.mjs | files.mjs | usa | active |
| server.mjs | harness.mjs | usa | active |
| server.mjs | hierarchy.mjs | usa | active |
| server.mjs | intake.mjs | usa | active |
| server.mjs | interpretations.mjs | usa | active |
| server.mjs | needs_state.mjs | usa | active |
| server.mjs | registry.mjs | usa | active |
| server.mjs | session.mjs | usa | active |
| server.mjs | text.mjs | usa | active |
| server.mjs | tgd_js_extract.py | usa | active |
| session.mjs | adapters.mjs | usa | active |
| session.mjs | api.mjs | usa | active |
| session.mjs | db.mjs | usa | active |
| session.mjs | diagram.mjs | usa | active |
| session.mjs | harness.mjs | usa | active |
| session.mjs | text.mjs | usa | active |
| session.mjs | tgd_js_extract.py | usa | active |
| session.mjs | ui.mjs | usa | active |
| session.mjs | zip.mjs | usa | active |
| start.mjs | server.mjs | usa | active |
| start.mjs | tgd_js_extract.py | usa | active |
| style_audit.mjs | tgd_js_extract.py | usa | active |
| text.mjs | tgd_js_extract.py | usa | active |
| tgd_amend.py | tgd_amend_ops.py | usa | active |
| tgd_amend.py | tgd_capability_registry.py | usa | active |
| tgd_amend.py | tgd_common.py | usa | active |
| tgd_amend.py | tgd_contract_scan.py | usa | deprecated — deprecada: usa sin conexi?n AST: reconciliaci?n contract_sync |
| tgd_amend.py | tgd_delivery.py | usa | active |
| tgd_amend.py | tgd_graph.py | usa | active |
| tgd_amend.py | tgd_instrument_write.py | usa | active |
| tgd_amend.py | tgd_jev_gate.py | usa | active |
| tgd_amend.py | tgd_pattern_arbiter.py | usa | active |
| tgd_amend.py | tgd_preflight.py | usa | active |
| tgd_amend.py | tgd_telemetry.py | usa | deprecated — deprecada: usa sin conexi?n AST: reconciliaci?n contract_sync |
| tgd_amend_ops.py | tgd_capability_registry.py | usa | active |
| tgd_amend_ops.py | tgd_checkpoint_integration.py | usa | active |
| tgd_amend_ops.py | tgd_checkpoint_legacy.py | usa | active |
| tgd_amend_ops.py | tgd_checkpoints.py | usa | active |
| tgd_amend_ops.py | tgd_common.py | usa | active |
| tgd_amend_ops.py | tgd_contract_scan.py | usa | active |
| tgd_amend_ops.py | tgd_debt_governance.py | usa | active |
| tgd_amend_ops.py | tgd_exceptions.py | usa | active |
| tgd_anchor.py | tgd_common.py | usa | active |
| tgd_apply_change.py | tgd_common.py | usa | active |
| tgd_apply_change.py | tgd_contract_scan.py | usa | active |
| tgd_audit.py | tgd_checkpoints.py | usa | active |
| tgd_audit.py | tgd_common.py | usa | active |
| tgd_audit.py | tgd_telemetry.py | usa | active |
| tgd_battery.py | tgd_battery_f10.py | usa | active |
| tgd_battery.py | tgd_battery_f11.py | usa | active |
| tgd_battery.py | tgd_battery_f11b.py | usa | active |
| tgd_battery.py | tgd_battery_f11c.py | usa | active |
| tgd_battery.py | tgd_battery_f8.py | usa | active |
| tgd_battery.py | tgd_battery_f9.py | usa | active |
| tgd_battery.py | tgd_common.py | usa | active |
| tgd_battery.py | tgd_validate.py | usa | active |
| tgd_battery_f10.py | tgd_battery.py | usa | active |
| tgd_battery_f10.py | tgd_battery_f8.py | usa | active |
| tgd_battery_f10.py | tgd_common.py | usa | active |
| tgd_battery_f11.py | tgd_battery.py | usa | active |
| tgd_battery_f11.py | tgd_common.py | usa | active |
| tgd_battery_f11b.py | tgd_battery_f11.py | usa | active |
| tgd_battery_f11b.py | tgd_common.py | usa | active |
| tgd_battery_f11c.py | tgd_battery.py | usa | active |
| tgd_battery_f11c.py | tgd_battery_f11.py | usa | active |
| tgd_battery_f11c.py | tgd_battery_f11d.py | usa | active |
| tgd_battery_f11c.py | tgd_common.py | usa | active |
| tgd_battery_f11c.py | tgd_graph.py | usa | active |
| tgd_battery_f11d.py | tgd_battery.py | usa | active |
| tgd_battery_f11d.py | tgd_battery_f11.py | usa | active |
| tgd_battery_f11d.py | tgd_common.py | usa | active |
| tgd_battery_f15.py | tgd_battery.py | usa | deprecated — deprecada: usa sin conexi?n AST: reconciliaci?n contract_sync |
| tgd_battery_f15.py | tgd_common.py | usa | active |
| tgd_battery_f15.py | tgd_preflight.py | usa | active |
| tgd_battery_f16.py | tgd_battery.py | usa | deprecated — deprecada: usa sin conexi?n AST: reconciliaci?n contract_sync |
| tgd_battery_f8.py | tgd_battery.py | usa | active |
| tgd_battery_f8.py | tgd_common.py | usa | active |
| tgd_battery_f9.py | tgd_battery.py | usa | active |
| tgd_battery_f9.py | tgd_common.py | usa | active |
| tgd_battery_parallel.py | tgd_battery.py | usa | active |
| tgd_broker.py | tgd_common.py | usa | active |
| tgd_broker.py | tgd_persistence_adapter.py | usa | active |
| tgd_cache.py | tgd_battery.py | usa | active |
| tgd_cache.py | tgd_common.py | usa | active |
| tgd_cache.py | tgd_testsel.py | usa | active |
| tgd_capability_check.py | tgd_amend_ops.py | usa | active |
| tgd_capability_check.py | tgd_checkpoints.py | usa | active |
| tgd_capability_check.py | tgd_debt_governance.py | usa | active |
| tgd_capability_check.py | tgd_exceptions.py | usa | active |
| tgd_capability_check.py | tgd_persistence_adapter.py | usa | active |
| tgd_capability_registry.py | tgd_common.py | usa | active |
| tgd_check_54.py | tgd_common.py | usa | active |
| tgd_check_54.py | tgd_contract_scan.py | usa | active |
| tgd_checkpoint_anchors.py | tgd_checkpoints.py | usa | active |
| tgd_checkpoint_anchors.py | tgd_common.py | usa | active |
| tgd_checkpoint_integration.py | tgd_checkpoints.py | usa | active |
| tgd_checkpoint_legacy.py | tgd_checkpoints.py | usa | active |
| tgd_checkpoint_legacy.py | tgd_common.py | usa | active |
| tgd_checkpoints.py | tgd_common.py | usa | active |
| tgd_checks_v2.py | tgd_checkpoint_anchors.py | usa | active |
| tgd_checks_v2.py | tgd_common.py | usa | active |
| tgd_checks_v2.py | tgd_dict_check.py | usa | active |
| tgd_checks_v2.py | tgd_exceptions.py | usa | active |
| tgd_checks_v2.py | tgd_generate_views.py | usa | active |
| tgd_checks_v2.py | tgd_instrument_check.py | usa | active |
| tgd_checks_v2.py | tgd_pattern_arbiter.py | usa | active |
| tgd_ciclo.py | tgd_capability_registry.py | usa | active |
| tgd_ciclo.py | tgd_ciclo_runner.py | usa | active |
| tgd_ciclo.py | tgd_cierre.py | usa | deprecated — deprecada: usa sin conexi?n AST: reconciliaci?n contract_sync |
| tgd_ciclo.py | tgd_common.py | usa | active |
| tgd_ciclo.py | tgd_doc_status.py | usa | active |
| tgd_ciclo.py | tgd_epistemic_status.py | usa | active |
| tgd_ciclo.py | tgd_estado.py | usa | active |
| tgd_ciclo.py | tgd_faro.py | usa | active |
| tgd_ciclo.py | tgd_gate_double.py | usa | active |
| tgd_ciclo_runner.py | tgd_cierre.py | usa | active |
| tgd_cobertura.py | tgd_common.py | usa | active |
| tgd_connections_check.py | tgd_common.py | usa | active |
| tgd_connections_index.py | tgd_common.py | usa | active |
| tgd_context_judge.py | tgd_roles.py | usa | active |
| tgd_contract_scan.py | tgd_common.py | usa | active |
| tgd_contract_scan.py | tgd_go_extract.py | usa | active |
| tgd_contract_scan.py | tgd_js_extract.py | usa | active |
| tgd_contract_scan.py | tgd_rust_extract.py | usa | active |
| tgd_contract_scan.py | tgd_telemetry.py | usa | active |
| tgd_cycle_audit.py | tgd_audit.py | usa | deprecated — deprecada: usa sin conexi?n AST: reconciliaci?n contract_sync |
| tgd_cycle_audit.py | tgd_common.py | usa | deprecated — deprecada: usa sin conexi?n AST: reconciliaci?n contract_sync |
| tgd_dataset_health.py | tgd_common.py | usa | active |
| tgd_debt_governance.py | tgd_common.py | usa | active |
| tgd_delivery.py | tgd_common.py | usa | active |
| tgd_deps.py | tgd_common.py | usa | active |
| tgd_diagnostic_check.py | tgd_capability_check.py | usa | active |
| tgd_diagnostic_check.py | tgd_check_54.py | usa | active |
| tgd_diagnostic_check.py | tgd_checkpoints.py | usa | active |
| tgd_diagnostic_check.py | tgd_common.py | usa | active |
| tgd_diagnostic_check.py | tgd_contract_scan.py | usa | active |
| tgd_diagnostic_check.py | tgd_json_out.py | usa | active |
| tgd_diagnostic_check.py | tgd_preflight.py | usa | active |
| tgd_diagnostic_check.py | tgd_taller_write_check.py | usa | deprecated — deprecada: El módulo se llama tgd_taller_write_gate.py desde #2013; la arista vieja apunta a un archivo que ya no existe |
| tgd_diagnostic_check.py | tgd_taller_write_gate.py | usa | active |
| tgd_dict_check.py | tgd_common.py | usa | active |
| tgd_doc_status.py | tgd_common.py | usa | active |
| tgd_encoding_check.py | tgd_common.py | usa | active |
| tgd_epistemic_status.py | tgd_common.py | usa | active |
| tgd_epistemic_status.py | tgd_exceptions.py | usa | active |
| tgd_estado.py | tgd_capability_registry.py | usa | active |
| tgd_estado.py | tgd_common.py | usa | active |
| tgd_estado.py | tgd_faro.py | usa | active |
| tgd_evolve.py | tgd_common.py | usa | active |
| tgd_evolve.py | tgd_persistence_adapter.py | usa | active |
| tgd_exceptions.py | tgd_common.py | usa | active |
| tgd_faro.py | tgd_capability_registry.py | usa | active |
| tgd_faro.py | tgd_common.py | usa | active |
| tgd_faro.py | tgd_exceptions.py | usa | active |
| tgd_faro.py | tgd_logref.py | usa | active |
| tgd_faro.py | tgd_n6.py | usa | active |
| tgd_faro.py | tgd_panel_check.py | usa | active |
| tgd_faro.py | tgd_sustrato_adapter.py | usa | active |
| tgd_frontend_check | tgd_frontend_gateway | valida | active |
| tgd_frontend_check | tgd_frontend_ports | valida | active |
| tgd_gate_classification.py | tgd_common.py | usa | active |
| tgd_gate_classification.py | tgd_gate_double.py | usa | active |
| tgd_generate_estado.py | tgd_common.py | usa | active |
| tgd_generate_project_docs.py | tgd_common.py | usa | active |
| tgd_generate_views.py | tgd_common.py | usa | active |
| tgd_go_extract.py | tgd_common.py | usa | active |
| tgd_graph.py | tgd_common.py | usa | active |
| tgd_graph.py | tgd_spec_gob.py | usa | active |
| tgd_init.py | tgd_common.py | usa | active |
| tgd_init.py | tgd_seed_data.py | usa | active |
| tgd_instrument_write.py | tgd_cache.py | usa | active |
| tgd_instrument_write.py | tgd_checkpoints.py | usa | active |
| tgd_instrument_write.py | tgd_common.py | usa | active |
| tgd_instrument_write.py | tgd_contract_scan.py | usa | active |
| tgd_instrument_write.py | tgd_exceptions.py | usa | active |
| tgd_instrument_write.py | tgd_jev_auto.py | usa | active |
| tgd_instrument_write.py | tgd_jev_gate.py | usa | deprecated — deprecada: usa sin conexi?n AST: reconciliaci?n contract_sync |
| tgd_instrument_write.py | tgd_schema_compat.py | usa | active |
| tgd_instrument_write.py | tgd_telemetry.py | usa | active |
| tgd_jev_api.py | tgd_common.py | usa | active |
| tgd_jev_api.py | tgd_jev_gate.py | usa | active |
| tgd_jev_auto.py | tgd_jev_api.py | usa | active |
| tgd_jev_auto.py | tgd_jev_gate.py | usa | active |
| tgd_jev_gate.py | tgd_common.py | usa | active |
| tgd_js_extract.py | tgd_common.py | usa | active |
| tgd_manifest.py | tgd_checkpoint_anchors.py | usa | active |
| tgd_manifest.py | tgd_checkpoints.py | usa | active |
| tgd_manifest.py | tgd_checks_v2.py | usa | active |
| tgd_manifest.py | tgd_common.py | usa | active |
| tgd_manifest.py | tgd_contract_scan.py | usa | active |
| tgd_manifest.py | tgd_generate_views.py | usa | active |
| tgd_manifest.py | tgd_merkle.py | usa | active |
| tgd_memory.py | tgd_common.py | usa | active |
| tgd_memory.py | tgd_spec_gob.py | usa | active |
| tgd_memory.py | tgd_telemetry.py | usa | active |
| tgd_memory_compiler.py | tgd_common.py | usa | active |
| tgd_memory_compiler.py | tgd_telemetry.py | usa | active |
| tgd_merkle.py | tgd_canon.py | usa | active |
| tgd_n6.py | tgd_common.py | usa | active |
| tgd_obs.py | tgd_common.py | usa | active |
| tgd_obs.py | tgd_graph.py | usa | active |
| tgd_orchestrator.py | tgd_persistence_adapter.py | usa | active |
| tgd_package.py | tgd_battery.py | usa | active |
| tgd_package.py | tgd_battery_parallel.py | usa | active |
| tgd_package.py | tgd_cache.py | usa | active |
| tgd_package.py | tgd_common.py | usa | active |
| tgd_package.py | tgd_testsel.py | usa | active |
| tgd_panel_check.py | tgd_capability_registry.py | usa | active |
| tgd_pattern_arbiter.py | tgd_amend.py | usa | active |
| tgd_pattern_arbiter.py | tgd_audit.py | usa | active |
| tgd_pattern_arbiter.py | tgd_common.py | usa | active |
| tgd_pattern_arbiter.py | tgd_contract_scan.py | usa | active |
| tgd_pattern_arbiter.py | tgd_preflight.py | usa | active |
| tgd_pattern_arbiter.py | tgd_spec_gob.py | usa | active |
| tgd_pattern_arbiter.py | tgd_verif_reg.py | usa | active |
| tgd_preflight.py | tgd_amend.py | usa | active |
| tgd_preflight.py | tgd_common.py | usa | active |
| tgd_preflight.py | tgd_contract_scan.py | usa | active |
| tgd_preflight.py | tgd_graph.py | usa | active |
| tgd_preflight.py | tgd_json_out.py | usa | active |
| tgd_preflight.py | tgd_pattern_arbiter.py | usa | active |
| tgd_preflight.py | tgd_trabajo.py | usa | active |
| tgd_preflight.py | tgd_verif_reg.py | usa | active |
| tgd_proceso.py | tgd_battery.py | usa | active |
| tgd_proceso.py | tgd_common.py | usa | active |
| tgd_proceso.py | tgd_contract_scan.py | usa | active |
| tgd_proceso.py | tgd_dataset_health.py | usa | active |
| tgd_proceso.py | tgd_encoding_check.py | usa | active |
| tgd_proceso.py | tgd_jev_api.py | usa | active |
| tgd_restore.py | tgd_common.py | usa | active |
| tgd_restore.py | tgd_persistence_adapter.py | usa | active |
| tgd_rust_extract.py | tgd_common.py | usa | active |
| tgd_sanitize.py | tgd_common.py | usa | active |
| tgd_sanitize.py | tgd_persistence_adapter.py | usa | active |
| tgd_schema_compat.py | tgd_common.py | usa | active |
| tgd_spec_gob.py | tgd_common.py | usa | active |
| tgd_spec_gob.py | tgd_diagnostic_check.py | usa | active |
| tgd_spec_gob.py | tgd_preflight.py | usa | active |
| tgd_taller_write_check.py | tgd_common.py | usa | deprecated — deprecada: La arista se traslada a tgd_taller_write_gate.py en #2013 (event sourcing: se decae, no se borra) |
| tgd_taller_write_check.py | tgd_taller_write | valida | active |
| tgd_taller_write_gate.py | tgd_common.py | usa | active |
| tgd_tasks_check.py | tgd_common.py | usa | active |
| tgd_telemetry.py | tgd_capability_registry.py | usa | active |
| tgd_telemetry.py | tgd_common.py | usa | active |
| tgd_telemetry.py | tgd_contract_scan.py | usa | active |
| tgd_telemetry.py | tgd_pattern_arbiter.py | usa | active |
| tgd_testsel.py | tgd_cache.py | usa | active |
| tgd_testsel.py | tgd_common.py | usa | active |
| tgd_validate.py | tgd_checks_v2.py | usa | active |
| tgd_validate.py | tgd_common.py | usa | active |
| tgd_validate.py | tgd_connections_check.py | usa | active |
| tgd_validate.py | tgd_contract_scan.py | usa | active |
| tgd_validate.py | tgd_diagnostic_check.py | usa | active |
| tgd_validate.py | tgd_dict_check.py | usa | active |
| tgd_validate.py | tgd_obs.py | usa | active |
| tgd_validate.py | tgd_panel_check.py | usa | active |
| tgd_validate.py | tgd_preflight.py | usa | active |
| tgd_validate.py | tgd_tasks_check.py | usa | active |
| timeline.mjs | tgd_js_extract.py | usa | active |
| timeline.mjs | ui.mjs | usa | active |
| ui.mjs | help.mjs | usa | active |
| ui.mjs | tgd_js_extract.py | usa | active |
| upload_negative.mjs | tgd_js_extract.py | usa | active |
| zip.mjs | tgd_js_extract.py | usa | active |

## Entidades del sistema (registro de identidades, ADR-012)

| Id | Tipo | Nombre | Descripción | Ref |
|---|---|---|---|---|
| 06_Herramientas_Auditor | almacen_logico | Perímetro de herramientas de auditoría (ancla F4) | Carpeta de herramientas de auditoría del taller: validar_json_v2.py (162), scanner y sugeridor (FASE 2), motor de triggers + journal (FASE 3) y registro de herramientas. Bajo firma desde ADR-053 (T.10) | ADR-053 |
| ADR-HQ-CHECK | entidad_externa | Decisión del check de escritura gobernada | Decisión accepted que autoriza CAP:TALLER_WRITE_GOVERNED. | ADR-HQ-CHECK |
| ADR-NECESIDAD-HANDOFF-1979 | entidad_externa | Necesidad N-HANDOFF aceptada para la próxima sesión | Decisión accepted #1979 que absorbe la propuesta b356d75118f0265f1029db60974113fab945480e99f71b36e09ac19b011ec9bf. | ADR-NECESIDAD-HANDOFF-1979 |
| ADR-NECESIDAD-HANDOFF-1984 | entidad_externa | Propuesta marcada en Auditoría re-anclada para la próxima sesión | Decisión accepted #1984 con sha de propuesta bceb0efe; extremo de la arista autoriza a N-HANDOFF. | ADR-NECESIDAD-HANDOFF-1984 |
| ARQ-JEFE | humano | Arquitecto Jefe | Humano que llena el registro inicial de skills y decisiones en N0 y firma el acta de terreno con el propietario (PDR-008). Es identidad distinta del proceso P4.1 'Constructor (Arquitecto)' (agente). La ambigüedad 'Arquitecto' humano vs agente queda resuelta por este registro (observación 9.4 del informe) | PDR-008 |
| AUDIT-HASH-ENC | almacen_logico | Deuda gobernada AUDIT-HASH-ENC | Nodo declarado (ADR-033-REG): deuda categoria evidencia_anclada; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| AUDIT-HASH-F84S2 | almacen_logico | Deuda gobernada AUDIT-HASH-F84S2 | Nodo declarado (ADR-033-REG): deuda categoria evidencia_anclada; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| AUDIT-HASH-HISTORICO | almacen_logico | Deuda gobernada AUDIT-HASH-HISTORICO | Nodo declarado (ADR-033-REG): deuda categoria evidencia_anclada; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| AUDIT-HASH-MAPA-B | almacen_logico | Deuda gobernada AUDIT-HASH-MAPA-B | Nodo declarado (ADR-033-REG): deuda categoria evidencia_anclada; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| AUDIT-LOGREF-183 | almacen_logico | Deuda gobernada AUDIT-LOGREF-183 | Nodo declarado (ADR-033-REG): deuda categoria evidencia_anclada; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| B3-ARTICULADO | almacen_logico | Deuda gobernada B3-ARTICULADO | Nodo declarado (ADR-033-REG): deuda categoria reservado; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| BATERIA-COPY-ZIP | almacen_logico | Deuda gobernada BATERIA-COPY-ZIP | Nodo declarado (ADR-033-REG): deuda categoria inconsistencia_bateria; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| C21 | almacen_logico | capacidad C21 | nodo declarado para resolver la arista ADR-182 -usa-> C21 | ADR-182 |
| C5-F16-SIN-EJECUTAR | almacen_logico | Deuda gobernada C5-F16-SIN-EJECUTAR | Nodo declarado (ADR-033-REG): deuda categoria ley_motor; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| CAP-02-VACUO | almacen_logico | Deuda gobernada CAP-02-VACUO | Nodo declarado (ADR-033-REG): deuda categoria cobertura; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| CAPACIDADES_COMPLETA_SIN_N_N | almacen_logico | Deuda gobernada CAPACIDADES_COMPLETA_SIN_N_N | Nodo declarado (ADR-033-REG): deuda categoria deuda; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| CIERRE-INMUTABLE | almacen_logico | Cierre inmutable | Artefacto estado/CIERRE_<n>.json: ruta derivada del changeset, changeset==n y creación O_EXCL; el runner lo restaura si cambia (ADR-161). | ADR-161 |
| CONSTRUCTOR-NID-ABORTO | almacen_logico | Deuda gobernada CONSTRUCTOR-NID-ABORTO | Nodo declarado (ADR-033-REG): deuda categoria cadena_estado; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| CRIT:A8_D1_YA_SEMBRADA_JSON | almacen_logico | Criterio verificable A8_D1_YA_SEMBRADA_JSON (bloqueante) | Nodo de cobertura ADR-032: criterio A8_D1_YA_SEMBRADA_JSON de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:A8_D2_EXPLICA_ACOTADO | almacen_logico | Criterio verificable A8_D2_EXPLICA_ACOTADO (bloqueante) | Nodo de cobertura ADR-032: criterio A8_D2_EXPLICA_ACOTADO de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:ABSORPTION_GATE_BYPASS | almacen_logico | Criterio verificable ABSORPTION_GATE_BYPASS (bloqueante) | Nodo de cobertura ADR-032: criterio ABSORPTION_GATE_BYPASS de la decisión PDR-004 (derivado de criteria.decision_id; bloqueante). | PDR-004 |
| CRIT:ADAPTER_UNDECLARED | almacen_logico | Criterio verificable ADAPTER_UNDECLARED (bloqueante) | Nodo de cobertura ADR-032: criterio ADAPTER_UNDECLARED de la decisión ADR-008 (derivado de criteria.decision_id; bloqueante). | ADR-008 |
| CRIT:ADVISORY_EXECUTED | almacen_logico | Criterio verificable ADVISORY_EXECUTED (bloqueante) | Nodo de cobertura ADR-032: criterio ADVISORY_EXECUTED de la decisión PDR-004 (derivado de criteria.decision_id; bloqueante). | PDR-004 |
| CRIT:ADVISOR_VOTED | almacen_logico | Criterio verificable ADVISOR_VOTED (bloqueante) | Nodo de cobertura ADR-032: criterio ADVISOR_VOTED de la decisión PDR-002 (derivado de criteria.decision_id; bloqueante). | PDR-002 |
| CRIT:AGENTS-DOMINIO-C4 | almacen_logico | Criterio AGENTS-DOMINIO-C4 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-072. | ADR-072 |
| CRIT:AGENTS-NUCLEO-C3 | almacen_logico | Criterio AGENTS-NUCLEO-C3 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-072. | ADR-072 |
| CRIT:AGENTS-STALE-C1 | almacen_logico | Criterio AGENTS-STALE-C1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-072. | ADR-072 |
| CRIT:AGENTS-STALE-C2 | almacen_logico | Criterio AGENTS-STALE-C2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-072. | ADR-072 |
| CRIT:AGENT_FOR_HUMAN | almacen_logico | Criterio verificable AGENT_FOR_HUMAN (bloqueante) | Nodo de cobertura ADR-032: criterio AGENT_FOR_HUMAN de la decisión PDR-006 (derivado de criteria.decision_id; bloqueante). | PDR-006 |
| CRIT:AMENDMENT_UNSIGNED | almacen_logico | Criterio verificable AMENDMENT_UNSIGNED (bloqueante) | Nodo de cobertura ADR-032: criterio AMENDMENT_UNSIGNED de la decisión PDR-004 (derivado de criteria.decision_id; bloqueante). | PDR-004 |
| CRIT:AMNISTIA_ARITMETICA | almacen_logico | Criterio verificable AMNISTIA_ARITMETICA (bloqueante) | Nodo de cobertura ADR-032: criterio AMNISTIA_ARITMETICA de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:ANCHOR_STALE | almacen_logico | Criterio verificable ANCHOR_STALE (bloqueante) | Nodo de cobertura ADR-032: criterio ANCHOR_STALE de la decisión ADR-002 (derivado de criteria.decision_id; bloqueante). | ADR-002 |
| CRIT:APP_ID_UNSEALED | almacen_logico | Criterio verificable APP_ID_UNSEALED (bloqueante) | Nodo de cobertura ADR-032: criterio APP_ID_UNSEALED de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:AUTHOR_EQUALS_JUDGE | almacen_logico | Criterio verificable AUTHOR_EQUALS_JUDGE (bloqueante) | Nodo de cobertura ADR-032: criterio AUTHOR_EQUALS_JUDGE de la decisión PDR-002 (derivado de criteria.decision_id; bloqueante). | PDR-002 |
| CRIT:BACKDATE_ATTEMPT | almacen_logico | Criterio verificable BACKDATE_ATTEMPT (bloqueante) | Nodo de cobertura ADR-032: criterio BACKDATE_ATTEMPT de la decisión ADR-002 (derivado de criteria.decision_id; bloqueante). | ADR-002 |
| CRIT:BAYES_EN_COMPILACION | almacen_logico | Criterio verificable BAYES_EN_COMPILACION (bloqueante) | Nodo de cobertura ADR-032: criterio BAYES_EN_COMPILACION de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:BINARY_ARTIFACT_UNHASHED | almacen_logico | Criterio verificable BINARY_ARTIFACT_UNHASHED (bloqueante) | Nodo de cobertura ADR-032: criterio BINARY_ARTIFACT_UNHASHED de la decisión ADR-009 (derivado de criteria.decision_id; bloqueante). | ADR-009 |
| CRIT:BOVEDA_SIN_TELEMETRIA_CRUDA | almacen_logico | Criterio verificable BOVEDA_SIN_TELEMETRIA_CRUDA (bloqueante) | Nodo de cobertura ADR-032: criterio BOVEDA_SIN_TELEMETRIA_CRUDA de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:BOVEDA_SIN_TOKENS_PROHIBIDOS | almacen_logico | Criterio verificable BOVEDA_SIN_TOKENS_PROHIBIDOS (bloqueante) | Nodo de cobertura ADR-032: criterio BOVEDA_SIN_TOKENS_PROHIBIDOS de la decisión ADR-018 (derivado de criteria.decision_id; bloqueante). | ADR-018 |
| CRIT:BUDGET_EXCEEDED | almacen_logico | Criterio verificable BUDGET_EXCEEDED (bloqueante) | Nodo de cobertura ADR-032: criterio BUDGET_EXCEEDED de la decisión PDR-007 (derivado de criteria.decision_id; bloqueante). | PDR-007 |
| CRIT:BUILD_MODE_SCOPE | almacen_logico | Criterio verificable BUILD_MODE_SCOPE (bloqueante) | Nodo de cobertura ADR-032: criterio BUILD_MODE_SCOPE de la decisión ADR-008 (derivado de criteria.decision_id; bloqueante). | ADR-008 |
| CRIT:BUILD_ORDER_VIOLATION | almacen_logico | Criterio verificable BUILD_ORDER_VIOLATION (bloqueante) | Nodo de cobertura ADR-032: criterio BUILD_ORDER_VIOLATION de la decisión PDR-005 (derivado de criteria.decision_id; bloqueante). | PDR-005 |
| CRIT:C-GENERICO-R-MIN-01 | almacen_logico | Criterio C-GENERICO-R-MIN-01 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-GENERICO-001. | ADR-T14-GENERICO-001 |
| CRIT:C-GENERICO-R-MIN-02 | almacen_logico | Criterio C-GENERICO-R-MIN-02 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-GENERICO-001. | ADR-T14-GENERICO-001 |
| CRIT:C-GENERICO-R-MIN-03 | almacen_logico | Criterio C-GENERICO-R-MIN-03 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-GENERICO-001. | ADR-T14-GENERICO-001 |
| CRIT:C-MULTIMEDIA_USB-MOD-10 | almacen_logico | Criterio C-MULTIMEDIA_USB-MOD-10 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-MULTIMEDIA_USB-001. | ADR-T14-MULTIMEDIA_USB-001 |
| CRIT:C-MULTIMEDIA_USB-MOD-ACT | almacen_logico | Criterio C-MULTIMEDIA_USB-MOD-ACT | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-MULTIMEDIA_USB-001. | ADR-T14-MULTIMEDIA_USB-001 |
| CRIT:C-MULTIMEDIA_USB-MOD-CICLO | almacen_logico | Criterio C-MULTIMEDIA_USB-MOD-CICLO | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-MULTIMEDIA_USB-001. | ADR-T14-MULTIMEDIA_USB-001 |
| CRIT:C-PROMO_HUB-HUB-18 | almacen_logico | Criterio C-PROMO_HUB-HUB-18 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-ADMIN-EDAD | almacen_logico | Criterio C-PROMO_HUB-HUB-ADMIN-EDAD | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-ADULTO-PUBLICO | almacen_logico | Criterio C-PROMO_HUB-HUB-ADULTO-PUBLICO | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-ANCLA-EXT | almacen_logico | Criterio C-PROMO_HUB-HUB-ANCLA-EXT | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-CLS | almacen_logico | Criterio C-PROMO_HUB-HUB-CLS | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-COMENTARIO-MODERADOR | almacen_logico | Criterio C-PROMO_HUB-HUB-COMENTARIO-MODERADOR | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-COMENTARIO-SECCION | almacen_logico | Criterio C-PROMO_HUB-HUB-COMENTARIO-SECCION | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-COMENTARIO-TEXTO | almacen_logico | Criterio C-PROMO_HUB-HUB-COMENTARIO-TEXTO | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-EFECTO-FALLBACK | almacen_logico | Criterio C-PROMO_HUB-HUB-EFECTO-FALLBACK | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-ENLACE-HTTPS | almacen_logico | Criterio C-PROMO_HUB-HUB-ENLACE-HTTPS | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-ENLACE-SIN-TOKEN | almacen_logico | Criterio C-PROMO_HUB-HUB-ENLACE-SIN-TOKEN | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-INP | almacen_logico | Criterio C-PROMO_HUB-HUB-INP | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-INSTA-SEP | almacen_logico | Criterio C-PROMO_HUB-HUB-INSTA-SEP | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-LCP | almacen_logico | Criterio C-PROMO_HUB-HUB-LCP | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-MEDIA-ALT | almacen_logico | Criterio C-PROMO_HUB-HUB-MEDIA-ALT | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-MEDIA-CONSENTIMIENTO | almacen_logico | Criterio C-PROMO_HUB-HUB-MEDIA-CONSENTIMIENTO | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-MEDIA-LICENCIA | almacen_logico | Criterio C-PROMO_HUB-HUB-MEDIA-LICENCIA | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-MEDIA-TITULARIDAD | almacen_logico | Criterio C-PROMO_HUB-HUB-MEDIA-TITULARIDAD | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-PRIVACIDAD | almacen_logico | Criterio C-PROMO_HUB-HUB-PRIVACIDAD | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-RECIBO-EXT | almacen_logico | Criterio C-PROMO_HUB-HUB-RECIBO-EXT | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-SECC-ACTIVA | almacen_logico | Criterio C-PROMO_HUB-HUB-SECC-ACTIVA | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-SECC-CENSO | almacen_logico | Criterio C-PROMO_HUB-HUB-SECC-CENSO | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-SECCION-CONTIGUA | almacen_logico | Criterio C-PROMO_HUB-HUB-SECCION-CONTIGUA | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-SECCION-ORDEN | almacen_logico | Criterio C-PROMO_HUB-HUB-SECCION-ORDEN | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-SECCION-TITULO | almacen_logico | Criterio C-PROMO_HUB-HUB-SECCION-TITULO | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-SECCION-VACIA | almacen_logico | Criterio C-PROMO_HUB-HUB-SECCION-VACIA | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-SUSTITUCION | almacen_logico | Criterio C-PROMO_HUB-HUB-SUSTITUCION | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:C-PROMO_HUB-HUB-TIKTOK-SEP | almacen_logico | Criterio C-PROMO_HUB-HUB-TIKTOK-SEP | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-T14-PROMO_HUB-001. | ADR-T14-PROMO_HUB-001 |
| CRIT:CACHE_KEY_AMBIGUOUS | almacen_logico | Criterio verificable CACHE_KEY_AMBIGUOUS (bloqueante) | Nodo de cobertura ADR-032: criterio CACHE_KEY_AMBIGUOUS de la decisión ADR-007 (derivado de criteria.decision_id; bloqueante). | ADR-007 |
| CRIT:CACHE_STALE | almacen_logico | Criterio verificable CACHE_STALE (bloqueante) | Nodo de cobertura ADR-032: criterio CACHE_STALE de la decisión ADR-007 (derivado de criteria.decision_id; bloqueante). | ADR-007 |
| CRIT:CAFE_ESCRITOR_UNICO | almacen_logico | Criterio verificable CAFE_ESCRITOR_UNICO (bloqueante) | Nodo de cobertura ADR-032: criterio CAFE_ESCRITOR_UNICO de la decisión ADR-CAFE-01 (derivado de criteria.decision_id; bloqueante). | ADR-CAFE-01 |
| CRIT:CAFE_NADA_SQL_LIBRE | almacen_logico | Criterio verificable CAFE_NADA_SQL_LIBRE (bloqueante) | Nodo de cobertura ADR-032: criterio CAFE_NADA_SQL_LIBRE de la decisión ADR-CAFE-01 (derivado de criteria.decision_id; bloqueante). | ADR-CAFE-01 |
| CRIT:CANON_REQ_UNMAPPED | almacen_logico | Criterio verificable CANON_REQ_UNMAPPED (bloqueante) | Nodo de cobertura ADR-032: criterio CANON_REQ_UNMAPPED de la decisión ADR-005 (derivado de criteria.decision_id; bloqueante). | ADR-005 |
| CRIT:CAP-01 | almacen_logico | Criterio CAP-01 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-074. | ADR-074 |
| CRIT:CAP-02 | almacen_logico | Criterio CAP-02 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-074. | ADR-074 |
| CRIT:CAP-03 | almacen_logico | Criterio CAP-03 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-074. | ADR-074 |
| CRIT:CAP-04 | almacen_logico | Criterio CAP-04 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-074. | ADR-074 |
| CRIT:CAP-05 | almacen_logico | Criterio CAP-05 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-074. | ADR-074 |
| CRIT:CHAIN_ID_GAP | almacen_logico | Criterio verificable CHAIN_ID_GAP (bloqueante) | Nodo de cobertura ADR-032: criterio CHAIN_ID_GAP de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:CODE_AHEAD_OF_DOCS | almacen_logico | Criterio verificable CODE_AHEAD_OF_DOCS (bloqueante) | Nodo de cobertura ADR-032: criterio CODE_AHEAD_OF_DOCS de la decisión ADR-006 (derivado de criteria.decision_id; bloqueante). | ADR-006 |
| CRIT:CONTEXT_TABLE_MISSING | almacen_logico | Criterio verificable CONTEXT_TABLE_MISSING (bloqueante) | Nodo de cobertura ADR-032: criterio CONTEXT_TABLE_MISSING de la decisión ADR-007 (derivado de criteria.decision_id; bloqueante). | ADR-007 |
| CRIT:CONTRACT_DRIFT | almacen_logico | Criterio verificable CONTRACT_DRIFT (bloqueante) | Nodo de cobertura ADR-032: criterio CONTRACT_DRIFT de la decisión ADR-003 (derivado de criteria.decision_id; bloqueante). | ADR-003 |
| CRIT:CONTRACT_FANOUT_EXCEEDED | almacen_logico | Criterio verificable CONTRACT_FANOUT_EXCEEDED (advertencia) | Nodo de cobertura ADR-032: criterio CONTRACT_FANOUT_EXCEEDED de la decisión ADR-003 (derivado de criteria.decision_id; advertencia). | ADR-003 |
| CRIT:CONTRACT_MISSING | almacen_logico | Criterio verificable CONTRACT_MISSING (bloqueante) | Nodo de cobertura ADR-032: criterio CONTRACT_MISSING de la decisión ADR-003 (derivado de criteria.decision_id; bloqueante). | ADR-003 |
| CRIT:CORE_LEAK | almacen_logico | Criterio verificable CORE_LEAK (bloqueante) | Nodo de cobertura ADR-032: criterio CORE_LEAK de la decisión ADR-008 (derivado de criteria.decision_id; bloqueante). | ADR-008 |
| CRIT:CORE_LIMPIO | almacen_logico | Criterio verificable CORE_LIMPIO (bloqueante) | Nodo de cobertura ADR-032: criterio CORE_LIMPIO de la decisión ADR-016 (derivado de criteria.decision_id; bloqueante). | ADR-016 |
| CRIT:CRIT-010-1 | almacen_logico | Criterio CRIT-010-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-090. | ADR-090 |
| CRIT:CRIT-010-2 | almacen_logico | Criterio CRIT-010-2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-091. | ADR-091 |
| CRIT:CRIT-011-1 | almacen_logico | Criterio CRIT-011-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-092. | ADR-092 |
| CRIT:CRIT-012-1 | almacen_logico | Criterio CRIT-012-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-093. | ADR-093 |
| CRIT:CRIT-013-1 | almacen_logico | Criterio CRIT-013-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-094. | ADR-094 |
| CRIT:CRIT-014-1 | almacen_logico | Criterio CRIT-014-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-095. | ADR-095 |
| CRIT:CRIT-015-1 | almacen_logico | Criterio CRIT-015-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-096. | ADR-096 |
| CRIT:CRIT-015-2 | almacen_logico | Criterio CRIT-015-2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-097. | ADR-097 |
| CRIT:CRIT-016-1 | almacen_logico | Criterio CRIT-016-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-098. | ADR-098 |
| CRIT:CRIT-016-2 | almacen_logico | Criterio CRIT-016-2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-099. | ADR-099 |
| CRIT:CRIT-016-3 | almacen_logico | Criterio CRIT-016-3 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-100. | ADR-100 |
| CRIT:CRIT-017-1 | almacen_logico | Criterio CRIT-017-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-101. | ADR-101 |
| CRIT:CRIT-018-1 | almacen_logico | Criterio CRIT-018-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-102. | ADR-102 |
| CRIT:CRIT-018-2 | almacen_logico | Criterio CRIT-018-2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-103. | ADR-103 |
| CRIT:CRIT-019-1 | almacen_logico | Criterio CRIT-019-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-104. | ADR-104 |
| CRIT:CRIT-020-1 | almacen_logico | Criterio CRIT-020-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-105. | ADR-105 |
| CRIT:CRIT-021-1 | almacen_logico | Criterio CRIT-021-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-106. | ADR-106 |
| CRIT:CRIT-022-1 | almacen_logico | Criterio CRIT-022-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-107. | ADR-107 |
| CRIT:CRIT-023-1 | almacen_logico | Criterio CRIT-023-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-108. | ADR-108 |
| CRIT:CRIT-024-1 | almacen_logico | Criterio CRIT-024-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-109. | ADR-109 |
| CRIT:CRIT-025-1 | almacen_logico | Criterio CRIT-025-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-110. | ADR-110 |
| CRIT:CRIT-026-1 | almacen_logico | Criterio CRIT-026-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-111. | ADR-111 |
| CRIT:CRIT-027-1 | almacen_logico | Criterio CRIT-027-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-112. | ADR-112 |
| CRIT:CRIT-028-1 | almacen_logico | Criterio CRIT-028-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-113. | ADR-113 |
| CRIT:CRIT-029-1 | almacen_logico | Criterio CRIT-029-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-114. | ADR-114 |
| CRIT:CRIT-030-1 | almacen_logico | Criterio CRIT-030-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-116. | ADR-116 |
| CRIT:CRIT-031-1 | almacen_logico | Criterio CRIT-031-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-117. | ADR-117 |
| CRIT:CRIT-032-1 | almacen_logico | Criterio CRIT-032-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-118. | ADR-118 |
| CRIT:CRIT-034-1 | almacen_logico | Criterio CRIT-034-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-120. | ADR-120 |
| CRIT:CRIT-034-10 | almacen_logico | Criterio CRIT-034-10 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-134. | ADR-134 |
| CRIT:CRIT-034-11 | almacen_logico | Criterio CRIT-034-11 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-135. | ADR-135 |
| CRIT:CRIT-034-12 | almacen_logico | Criterio CRIT-034-12 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-136. | ADR-136 |
| CRIT:CRIT-034-13 | almacen_logico | Criterio CRIT-034-13 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-137. | ADR-137 |
| CRIT:CRIT-034-14 | almacen_logico | Criterio CRIT-034-14 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-138. | ADR-138 |
| CRIT:CRIT-034-15 | almacen_logico | Criterio CRIT-034-15 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-139. | ADR-139 |
| CRIT:CRIT-034-16 | almacen_logico | Criterio CRIT-034-16 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-140. | ADR-140 |
| CRIT:CRIT-034-17 | almacen_logico | Criterio CRIT-034-17 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-141. | ADR-141 |
| CRIT:CRIT-034-18 | almacen_logico | Criterio CRIT-034-18 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-142. | ADR-142 |
| CRIT:CRIT-034-19 | almacen_logico | Criterio CRIT-034-19 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-142. | ADR-142 |
| CRIT:CRIT-034-2 | almacen_logico | Criterio CRIT-034-2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-121. | ADR-121 |
| CRIT:CRIT-034-20 | almacen_logico | Criterio CRIT-034-20 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-143. | ADR-143 |
| CRIT:CRIT-034-21 | almacen_logico | Criterio CRIT-034-21 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-143. | ADR-143 |
| CRIT:CRIT-034-22 | almacen_logico | Criterio CRIT-034-22 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-144. | ADR-144 |
| CRIT:CRIT-034-23 | almacen_logico | Criterio CRIT-034-23 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-145. | ADR-145 |
| CRIT:CRIT-034-24 | almacen_logico | Criterio CRIT-034-24 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-145. | ADR-145 |
| CRIT:CRIT-034-3 | almacen_logico | Criterio CRIT-034-3 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-122. | ADR-122 |
| CRIT:CRIT-034-4 | almacen_logico | Criterio CRIT-034-4 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-124. | ADR-124 |
| CRIT:CRIT-034-5 | almacen_logico | Criterio CRIT-034-5 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-125. | ADR-125 |
| CRIT:CRIT-034-6 | almacen_logico | Criterio CRIT-034-6 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-127. | ADR-127 |
| CRIT:CRIT-034-7 | almacen_logico | Criterio CRIT-034-7 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-128. | ADR-128 |
| CRIT:CRIT-034-8 | almacen_logico | Criterio CRIT-034-8 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-130. | ADR-130 |
| CRIT:CRIT-034-9 | almacen_logico | Criterio CRIT-034-9 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-133. | ADR-133 |
| CRIT:CRIT-064-1 | almacen_logico | Criterio CRIT-064-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-064. | ADR-064 |
| CRIT:CRIT-064-1-V2 | almacen_logico | Criterio CRIT-064-1-V2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-064. | ADR-064 |
| CRIT:CRIT-064-2 | almacen_logico | Criterio CRIT-064-2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-064. | ADR-064 |
| CRIT:CRIT-064-2-V2 | almacen_logico | Criterio CRIT-064-2-V2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-064. | ADR-064 |
| CRIT:CRIT-065-1 | almacen_logico | Criterio CRIT-065-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-065. | ADR-065 |
| CRIT:CRIT-065-1-V2 | almacen_logico | Criterio CRIT-065-1-V2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-065. | ADR-065 |
| CRIT:CRIT-066-1 | almacen_logico | Criterio CRIT-066-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-066. | ADR-066 |
| CRIT:CRIT-066-1-V2 | almacen_logico | Criterio CRIT-066-1-V2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-066. | ADR-066 |
| CRIT:CRIT-066-2 | almacen_logico | Criterio CRIT-066-2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-066. | ADR-066 |
| CRIT:CRIT-067-1 | almacen_logico | Criterio CRIT-067-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-067. | ADR-067 |
| CRIT:CRIT-067-1-V2 | almacen_logico | Criterio CRIT-067-1-V2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-067. | ADR-067 |
| CRIT:CRIT-068-1 | almacen_logico | Criterio CRIT-068-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-068. | ADR-068 |
| CRIT:CRIT-068-2 | almacen_logico | Criterio CRIT-068-2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-068. | ADR-068 |
| CRIT:CRIT-068-3 | almacen_logico | Criterio CRIT-068-3 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-068. | ADR-068 |
| CRIT:CRIT-069-1 | almacen_logico | Criterio CRIT-069-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-069. | ADR-069 |
| CRIT:CRIT-069-2 | almacen_logico | Criterio CRIT-069-2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-069. | ADR-069 |
| CRIT:CRIT-069-3 | almacen_logico | Criterio CRIT-069-3 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-069. | ADR-069 |
| CRIT:CRIT-069-4 | almacen_logico | Criterio CRIT-069-4 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-069. | ADR-069 |
| CRIT:CRIT-069-5 | almacen_logico | Criterio CRIT-069-5 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-069. | ADR-069 |
| CRIT:CRIT-070-1 | almacen_logico | Criterio CRIT-070-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-070. | ADR-070 |
| CRIT:CRIT-070-2 | almacen_logico | Criterio CRIT-070-2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-070. | ADR-070 |
| CRIT:CRIT-070-3 | almacen_logico | Criterio CRIT-070-3 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-070. | ADR-070 |
| CRIT:CRIT-075-1 | almacen_logico | Criterio CRIT-075-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-075. | ADR-075 |
| CRIT:CRIT-076-1 | almacen_logico | Criterio CRIT-076-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-076. | ADR-076 |
| CRIT:CRIT-077-1 | almacen_logico | Criterio CRIT-077-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-077. | ADR-077 |
| CRIT:CRIT-078-1 | almacen_logico | Criterio CRIT-078-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-078. | ADR-078 |
| CRIT:CRIT-079-1 | almacen_logico | Criterio CRIT-079-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-079. | ADR-079 |
| CRIT:CRIT-080-1 | almacen_logico | Criterio CRIT-080-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-080. | ADR-080 |
| CRIT:CRIT-081-1 | almacen_logico | Criterio CRIT-081-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-081. | ADR-081 |
| CRIT:CRIT-082-1 | almacen_logico | Criterio CRIT-082-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-082. | ADR-082 |
| CRIT:CRIT-083-1 | almacen_logico | Criterio CRIT-083-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-069. | ADR-069 |
| CRIT:CRIT-083-2 | almacen_logico | Criterio CRIT-083-2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-069. | ADR-069 |
| CRIT:CRIT-083-3 | almacen_logico | Criterio CRIT-083-3 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-050. | ADR-050 |
| CRIT:CRIT-083-4 | almacen_logico | Criterio CRIT-083-4 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-069. | ADR-069 |
| CRIT:CRIT-083-5 | almacen_logico | Criterio CRIT-083-5 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-050. | ADR-050 |
| CRIT:CRIT-083-6 | almacen_logico | Criterio CRIT-083-6 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-070. | ADR-070 |
| CRIT:CRIT-084-1 | almacen_logico | Criterio CRIT-084-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-084. | ADR-084 |
| CRIT:CRIT-085-1 | almacen_logico | Criterio CRIT-085-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-085. | ADR-085 |
| CRIT:CRIT-086-1 | almacen_logico | Criterio CRIT-086-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-086. | ADR-086 |
| CRIT:CRIT-087-1 | almacen_logico | Criterio CRIT-087-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-087. | ADR-087 |
| CRIT:CRIT-088-1 | almacen_logico | Criterio CRIT-088-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-088. | ADR-088 |
| CRIT:CRIT-088-3 | almacen_logico | Criterio CRIT-088-3 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-088. | ADR-088 |
| CRIT:CRIT-089-1 | almacen_logico | Criterio CRIT-089-1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-089. | ADR-089 |
| CRIT:D8_RECONSTRUCTIBLE | almacen_logico | Criterio verificable D8_RECONSTRUCTIBLE (bloqueante) | Nodo de cobertura ADR-032: criterio D8_RECONSTRUCTIBLE de la decisión ADR-009 (derivado de criteria.decision_id; bloqueante). | ADR-009 |
| CRIT:DEBT_EXPIRED_BLOCKING | almacen_logico | Criterio verificable DEBT_EXPIRED_BLOCKING (bloqueante) | Nodo de cobertura ADR-032: criterio DEBT_EXPIRED_BLOCKING de la decisión PDR-007 (derivado de criteria.decision_id; bloqueante). | PDR-007 |
| CRIT:DEBT_UNSIGNED | almacen_logico | Criterio verificable DEBT_UNSIGNED (bloqueante) | Nodo de cobertura ADR-032: criterio DEBT_UNSIGNED de la decisión PDR-007 (derivado de criteria.decision_id; bloqueante). | PDR-007 |
| CRIT:DELETE_PHYSICAL | almacen_logico | Criterio verificable DELETE_PHYSICAL (bloqueante) | Nodo de cobertura ADR-032: criterio DELETE_PHYSICAL de la decisión ADR-010 (derivado de criteria.decision_id; bloqueante). | ADR-010 |
| CRIT:DENOMINADOR_COMPLETO | almacen_logico | Criterio verificable DENOMINADOR_COMPLETO (bloqueante) | Nodo de cobertura ADR-032: criterio DENOMINADOR_COMPLETO de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:DEP_ENDPOINT_UNDECLARED | almacen_logico | Criterio verificable DEP_ENDPOINT_UNDECLARED (bloqueante) | Nodo de cobertura ADR-032: criterio DEP_ENDPOINT_UNDECLARED de la decisión ADR-012 (derivado de criteria.decision_id; bloqueante). | ADR-012 |
| CRIT:DIARIO_ANCLA_ROTA | almacen_logico | Criterio verificable DIARIO_ANCLA_ROTA (bloqueante) | Nodo de cobertura ADR-032: criterio DIARIO_ANCLA_ROTA de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:DIARY_FROM_READONLY_PASS | almacen_logico | Criterio verificable DIARY_FROM_READONLY_PASS (bloqueante) | Nodo de cobertura ADR-032: criterio DIARY_FROM_READONLY_PASS de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:DICT_ATOM_UNDEFINED | almacen_logico | Criterio verificable DICT_ATOM_UNDEFINED (bloqueante) | Nodo de cobertura ADR-032: criterio DICT_ATOM_UNDEFINED de la decisión ADR-010 (derivado de criteria.decision_id; bloqueante). | ADR-010 |
| CRIT:DICT_DRIFT | almacen_logico | Criterio verificable DICT_DRIFT (bloqueante) | Nodo de cobertura ADR-032: criterio DICT_DRIFT de la decisión ADR-010 (derivado de criteria.decision_id; bloqueante). | ADR-010 |
| CRIT:DICT_FLOW_MISSING | almacen_logico | Criterio verificable DICT_FLOW_MISSING (bloqueante) | Nodo de cobertura ADR-032: criterio DICT_FLOW_MISSING de la decisión ADR-010 (derivado de criteria.decision_id; bloqueante). | ADR-010 |
| CRIT:DISSENT_MISSING | almacen_logico | Criterio verificable DISSENT_MISSING (bloqueante) | Nodo de cobertura ADR-032: criterio DISSENT_MISSING de la decisión PDR-002 (derivado de criteria.decision_id; bloqueante). | PDR-002 |
| CRIT:DOCS_MISSING | almacen_logico | Criterio verificable DOCS_MISSING (bloqueante) | Nodo de cobertura ADR-032: criterio DOCS_MISSING de la decisión ADR-000 (derivado de criteria.decision_id; bloqueante). | ADR-000 |
| CRIT:DOMINIO_SIN_ANCLAR | almacen_logico | Criterio verificable DOMINIO_SIN_ANCLAR (bloqueante) | Nodo de cobertura ADR-032: criterio DOMINIO_SIN_ANCLAR de la decisión ADR-017 (derivado de criteria.decision_id; bloqueante). | ADR-017 |
| CRIT:DOUBLE_WRITE | almacen_logico | Criterio verificable DOUBLE_WRITE (bloqueante) | Nodo de cobertura ADR-032: criterio DOUBLE_WRITE de la decisión ADR-007 (derivado de criteria.decision_id; bloqueante). | ADR-007 |
| CRIT:DUMP_NO_ES_USO | almacen_logico | Criterio verificable DUMP_NO_ES_USO (bloqueante) | Nodo de cobertura ADR-032: criterio DUMP_NO_ES_USO de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:EMPTY_STORE | almacen_logico | Criterio verificable EMPTY_STORE (bloqueante) | Nodo de cobertura ADR-032: criterio EMPTY_STORE de la decisión ADR-002 (derivado de criteria.decision_id; bloqueante). | ADR-002 |
| CRIT:ENTREGA-AUTOCERT-C5 | almacen_logico | Criterio ENTREGA-AUTOCERT-C5 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-072. | ADR-072 |
| CRIT:EVAL3-AUSENCIA | almacen_logico | Criterio EVAL3-AUSENCIA | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-EVAL3-001. | ADR-EVAL3-001 |
| CRIT:EVAL3-NEGATIVA | almacen_logico | Criterio EVAL3-NEGATIVA | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-EVAL3-001. | ADR-EVAL3-001 |
| CRIT:EVAL3-POSITIVA | almacen_logico | Criterio EVAL3-POSITIVA | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-EVAL3-001. | ADR-EVAL3-001 |
| CRIT:EVIDENCE_CURATION_BIAS | almacen_logico | Criterio verificable EVIDENCE_CURATION_BIAS (bloqueante) | Nodo de cobertura ADR-032: criterio EVIDENCE_CURATION_BIAS de la decisión ADR-012 (derivado de criteria.decision_id; bloqueante). | ADR-012 |
| CRIT:EVIDENCIA_ANCLA_ROTA | almacen_logico | Criterio verificable EVIDENCIA_ANCLA_ROTA (bloqueante) | Nodo de cobertura ADR-032: criterio EVIDENCIA_ANCLA_ROTA de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:F12-AUTHORIZER-DEFENSA-PROFUNDIDAD | almacen_logico | Criterio verificable F12-AUTHORIZER-DEFENSA-PROFUNDIDAD (bloqueante) | Nodo de cobertura ADR-032: criterio F12-AUTHORIZER-DEFENSA-PROFUNDIDAD de la decisión ADR-014 (derivado de criteria.decision_id; bloqueante). | ADR-014 |
| CRIT:F12-EVID-VIVAS-POR-NOMBRE | almacen_logico | Criterio verificable F12-EVID-VIVAS-POR-NOMBRE (bloqueante) | Nodo de cobertura ADR-032: criterio F12-EVID-VIVAS-POR-NOMBRE de la decisión ADR-014 (derivado de criteria.decision_id; bloqueante). | ADR-014 |
| CRIT:F12-JEV-GUARD-TOTAL | almacen_logico | Criterio verificable F12-JEV-GUARD-TOTAL (bloqueante) | Nodo de cobertura ADR-032: criterio F12-JEV-GUARD-TOTAL de la decisión ADR-021 (derivado de criteria.decision_id; bloqueante). | ADR-021 |
| CRIT:F12-SCHEMA-MONOTONA | almacen_logico | Criterio verificable F12-SCHEMA-MONOTONA (bloqueante) | Nodo de cobertura ADR-032: criterio F12-SCHEMA-MONOTONA de la decisión ADR-017 (derivado de criteria.decision_id; bloqueante). | ADR-017 |
| CRIT:F12-VERDAD-ANTES-CODIGO | almacen_logico | Criterio verificable F12-VERDAD-ANTES-CODIGO (bloqueante) | Nodo de cobertura ADR-032: criterio F12-VERDAD-ANTES-CODIGO de la decisión ADR-012 (derivado de criteria.decision_id; bloqueante). | ADR-012 |
| CRIT:F13-CANAL-JSON | almacen_logico | Criterio verificable F13-CANAL-JSON (bloqueante) | Nodo de cobertura ADR-032: criterio F13-CANAL-JSON de la decisión ADR-024 (derivado de criteria.decision_id; bloqueante). | ADR-024 |
| CRIT:F13-COBERTURA-COMPLETA | almacen_logico | Criterio verificable F13-COBERTURA-COMPLETA (bloqueante) | Nodo de cobertura ADR-032: criterio F13-COBERTURA-COMPLETA de la decisión ADR-023 (derivado de criteria.decision_id; bloqueante). | ADR-023 |
| CRIT:F13-GUARD-87 | almacen_logico | Criterio verificable F13-GUARD-87 (bloqueante) | Nodo de cobertura ADR-032: criterio F13-GUARD-87 de la decisión ADR-024 (derivado de criteria.decision_id; bloqueante). | ADR-024 |
| CRIT:F13-HSM-TRIGGERS | almacen_logico | Criterio verificable F13-HSM-TRIGGERS (bloqueante) | Nodo de cobertura ADR-032: criterio F13-HSM-TRIGGERS de la decisión ADR-022 (derivado de criteria.decision_id; bloqueante). | ADR-022 |
| CRIT:F13-NACIMIENTO-EAGER | almacen_logico | Criterio verificable F13-NACIMIENTO-EAGER (bloqueante) | Nodo de cobertura ADR-032: criterio F13-NACIMIENTO-EAGER de la decisión ADR-024 (derivado de criteria.decision_id; bloqueante). | ADR-024 |
| CRIT:F13-NUCLEO-UNIVERSAL | almacen_logico | Criterio verificable F13-NUCLEO-UNIVERSAL (bloqueante) | Nodo de cobertura ADR-032: criterio F13-NUCLEO-UNIVERSAL de la decisión ADR-024 (derivado de criteria.decision_id; bloqueante). | ADR-024 |
| CRIT:F13-QUERY-EJECUTADA | almacen_logico | Criterio verificable F13-QUERY-EJECUTADA (bloqueante) | Nodo de cobertura ADR-032: criterio F13-QUERY-EJECUTADA de la decisión ADR-024 (derivado de criteria.decision_id; bloqueante). | ADR-024 |
| CRIT:F13-SCHEMA-MONOTONA-CHECK36 | almacen_logico | Criterio verificable F13-SCHEMA-MONOTONA-CHECK36 (bloqueante) | Nodo de cobertura ADR-032: criterio F13-SCHEMA-MONOTONA-CHECK36 de la decisión ADR-017 (derivado de criteria.decision_id; bloqueante). | ADR-017 |
| CRIT:F13-TECHO-52K-NOTA | almacen_logico | Criterio verificable F13-TECHO-52K-NOTA (bloqueante) | Nodo de cobertura ADR-032: criterio F13-TECHO-52K-NOTA de la decisión ADR-023 (derivado de criteria.decision_id; bloqueante). | ADR-023 |
| CRIT:F15-GATE | almacen_logico | Criterio verificable F15-GATE (bloqueante) | Nodo de cobertura ADR-032: criterio F15-GATE de la decisión ADR-026 (derivado de criteria.decision_id; bloqueante). | ADR-026 |
| CRIT:F15-GUARD | almacen_logico | Criterio verificable F15-GUARD (bloqueante) | Nodo de cobertura ADR-032: criterio F15-GUARD de la decisión ADR-026 (derivado de criteria.decision_id; bloqueante). | ADR-026 |
| CRIT:F15-HONESTY | almacen_logico | Criterio verificable F15-HONESTY (bloqueante) | Nodo de cobertura ADR-032: criterio F15-HONESTY de la decisión ADR-026 (derivado de criteria.decision_id; bloqueante). | ADR-026 |
| CRIT:F16-ARBITER | almacen_logico | Criterio verificable F16-ARBITER (bloqueante) | Nodo de cobertura ADR-032: criterio F16-ARBITER de la decisión ADR-027 (derivado de criteria.decision_id; bloqueante). | ADR-027 |
| CRIT:F16-BUDGET | almacen_logico | Criterio verificable F16-BUDGET (bloqueante) | Nodo de cobertura ADR-032: criterio F16-BUDGET de la decisión ADR-027 (derivado de criteria.decision_id; bloqueante). | ADR-027 |
| CRIT:F16-CONFORMANCE | almacen_logico | Criterio verificable F16-CONFORMANCE (bloqueante) | Nodo de cobertura ADR-032: criterio F16-CONFORMANCE de la decisión ADR-027 (derivado de criteria.decision_id; bloqueante). | ADR-027 |
| CRIT:F16-FOUNDERS | almacen_logico | Criterio verificable F16-FOUNDERS (bloqueante) | Nodo de cobertura ADR-032: criterio F16-FOUNDERS de la decisión ADR-027 (derivado de criteria.decision_id; bloqueante). | ADR-027 |
| CRIT:F16-HELP-PATTERN | almacen_logico | Criterio verificable F16-HELP-PATTERN (bloqueante) | Nodo de cobertura ADR-032: criterio F16-HELP-PATTERN de la decisión ADR-027 (derivado de criteria.decision_id; bloqueante). | ADR-027 |
| CRIT:F16-METRIC | almacen_logico | Criterio verificable F16-METRIC (bloqueante) | Nodo de cobertura ADR-032: criterio F16-METRIC de la decisión ADR-027 (derivado de criteria.decision_id; bloqueante). | ADR-027 |
| CRIT:F16-NO-FARM | almacen_logico | Criterio verificable F16-NO-FARM (bloqueante) | Nodo de cobertura ADR-032: criterio F16-NO-FARM de la decisión ADR-027 (derivado de criteria.decision_id; bloqueante). | ADR-027 |
| CRIT:F16-PROC-ARBITER | almacen_logico | Criterio verificable F16-PROC-ARBITER (bloqueante) | Nodo de cobertura ADR-032: criterio F16-PROC-ARBITER de la decisión ADR-027 (derivado de criteria.decision_id; bloqueante). | ADR-027 |
| CRIT:F16-RULES-EXEC | almacen_logico | Criterio verificable F16-RULES-EXEC (bloqueante) | Nodo de cobertura ADR-032: criterio F16-RULES-EXEC de la decisión ADR-027 (derivado de criteria.decision_id; bloqueante). | ADR-027 |
| CRIT:F18-REGIMEN | almacen_logico | Criterio verificable F18-REGIMEN (bloqueante) | Nodo de cobertura ADR-032: criterio F18-REGIMEN de la decisión ADR-028 (derivado de criteria.decision_id; bloqueante). | ADR-028 |
| CRIT:F21-IMPACTO | almacen_logico | Criterio verificable F21-IMPACTO (bloqueante) | Nodo de cobertura ADR-032: criterio F21-IMPACTO de la decisión ADR-031 (derivado de criteria.decision_id; bloqueante). | ADR-031 |
| CRIT:FIGURE_LABEL_DUPLICATE | almacen_logico | Criterio verificable FIGURE_LABEL_DUPLICATE (bloqueante) | Nodo de cobertura ADR-032: criterio FIGURE_LABEL_DUPLICATE de la decisión ADR-010 (derivado de criteria.decision_id; bloqueante). | ADR-010 |
| CRIT:FIGURE_ROUTE_MISSING | almacen_logico | Criterio verificable FIGURE_ROUTE_MISSING (bloqueante) | Nodo de cobertura ADR-032: criterio FIGURE_ROUTE_MISSING de la decisión ADR-010 (derivado de criteria.decision_id; bloqueante). | ADR-010 |
| CRIT:FILE_TOO_LARGE | almacen_logico | Criterio verificable FILE_TOO_LARGE (advertencia) | Nodo de cobertura ADR-032: criterio FILE_TOO_LARGE de la decisión ADR-003 (derivado de criteria.decision_id; advertencia). | ADR-003 |
| CRIT:GATE_BLIND_TO_OBJECTIONS | almacen_logico | Criterio verificable GATE_BLIND_TO_OBJECTIONS (bloqueante) | Nodo de cobertura ADR-032: criterio GATE_BLIND_TO_OBJECTIONS de la decisión PDR-002 (derivado de criteria.decision_id; bloqueante). | PDR-002 |
| CRIT:GATE_DOUBLE_MISMATCH | almacen_logico | Criterio verificable GATE_DOUBLE_MISMATCH (bloqueante) | Nodo de cobertura ADR-032: criterio GATE_DOUBLE_MISMATCH de la decisión PDR-009 (derivado de criteria.decision_id; bloqueante). | PDR-009 |
| CRIT:GATE_EDIT_REQUIRES_AMENDMENT | almacen_logico | Criterio verificable GATE_EDIT_REQUIRES_AMENDMENT (bloqueante) | Nodo de cobertura ADR-032: criterio GATE_EDIT_REQUIRES_AMENDMENT de la decisión ADR-012 (derivado de criteria.decision_id; bloqueante). | ADR-012 |
| CRIT:GATE_NONDETERMINISTIC | almacen_logico | Criterio verificable GATE_NONDETERMINISTIC (bloqueante) | Nodo de cobertura ADR-032: criterio GATE_NONDETERMINISTIC de la decisión ADR-006 (derivado de criteria.decision_id; bloqueante). | ADR-006 |
| CRIT:GOVERNED_TABLE_MISSING | almacen_logico | Criterio verificable GOVERNED_TABLE_MISSING (bloqueante) | Nodo de cobertura ADR-032: criterio GOVERNED_TABLE_MISSING de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:GRAPH_CYCLE | almacen_logico | Criterio verificable GRAPH_CYCLE (advertencia) | Nodo de cobertura ADR-032: criterio GRAPH_CYCLE de la decisión ADR-004 (derivado de criteria.decision_id; advertencia). | ADR-004 |
| CRIT:GRAPH_FAIL_CLOSED | almacen_logico | Criterio verificable GRAPH_FAIL_CLOSED (bloqueante) | Nodo de cobertura ADR-032: criterio GRAPH_FAIL_CLOSED de la decisión PDR-003 (derivado de criteria.decision_id; bloqueante). | PDR-003 |
| CRIT:GRAPH_ORPHAN | almacen_logico | Criterio verificable GRAPH_ORPHAN (advertencia) | Nodo de cobertura ADR-032: criterio GRAPH_ORPHAN de la decisión ADR-004 (derivado de criteria.decision_id; advertencia). | ADR-004 |
| CRIT:GRAPH_SYNC_STALE | almacen_logico | Criterio verificable GRAPH_SYNC_STALE (bloqueante) | Nodo de cobertura ADR-032: criterio GRAPH_SYNC_STALE de la decisión ADR-004 (derivado de criteria.decision_id; bloqueante). | ADR-004 |
| CRIT:HEADER_LINE_MISSING | almacen_logico | Criterio verificable HEADER_LINE_MISSING (bloqueante) | Nodo de cobertura ADR-032: criterio HEADER_LINE_MISSING de la decisión ADR-003 (derivado de criteria.decision_id; bloqueante). | ADR-003 |
| CRIT:HIERARCHY_VIOLATION | almacen_logico | Criterio verificable HIERARCHY_VIOLATION (bloqueante) | Nodo de cobertura ADR-032: criterio HIERARCHY_VIOLATION de la decisión ADR-000 (derivado de criteria.decision_id; bloqueante). | ADR-000 |
| CRIT:HUMAN_GATE_SKIPPED | almacen_logico | Criterio verificable HUMAN_GATE_SKIPPED (bloqueante) | Nodo de cobertura ADR-032: criterio HUMAN_GATE_SKIPPED de la decisión PDR-006 (derivado de criteria.decision_id; bloqueante). | PDR-006 |
| CRIT:HUMAN_REVIEW_PENDING | almacen_logico | Criterio verificable HUMAN_REVIEW_PENDING (bloqueante) | Nodo de cobertura ADR-032: criterio HUMAN_REVIEW_PENDING de la decisión ADR-005 (derivado de criteria.decision_id; bloqueante). | ADR-005 |
| CRIT:HUMAN_SLA_EXPIRED | almacen_logico | Criterio verificable HUMAN_SLA_EXPIRED (bloqueante) | Nodo de cobertura ADR-032: criterio HUMAN_SLA_EXPIRED de la decisión PDR-010 (derivado de criteria.decision_id; bloqueante). | PDR-010 |
| CRIT:IMPACT_CACHE_STALE | almacen_logico | Criterio verificable IMPACT_CACHE_STALE (bloqueante) | Nodo de cobertura ADR-032: criterio IMPACT_CACHE_STALE de la decisión PDR-003 (derivado de criteria.decision_id; bloqueante). | PDR-003 |
| CRIT:IMPACT_FLOW_BYPASSED | almacen_logico | Criterio verificable IMPACT_FLOW_BYPASSED (bloqueante) | Nodo de cobertura ADR-032: criterio IMPACT_FLOW_BYPASSED de la decisión PDR-011 (derivado de criteria.decision_id; bloqueante). | PDR-011 |
| CRIT:IMPACT_UNRESOLVED | almacen_logico | Criterio verificable IMPACT_UNRESOLVED (bloqueante) | Nodo de cobertura ADR-032: criterio IMPACT_UNRESOLVED de la decisión ADR-004 (derivado de criteria.decision_id; bloqueante). | ADR-004 |
| CRIT:INDEX_AS_TRUTH | almacen_logico | Criterio verificable INDEX_AS_TRUTH (bloqueante) | Nodo de cobertura ADR-032: criterio INDEX_AS_TRUTH de la decisión ADR-009 (derivado de criteria.decision_id; bloqueante). | ADR-009 |
| CRIT:INDEX_ROOT_MISMATCH | almacen_logico | Criterio verificable INDEX_ROOT_MISMATCH (bloqueante) | Nodo de cobertura ADR-032: criterio INDEX_ROOT_MISMATCH de la decisión ADR-009 (derivado de criteria.decision_id; bloqueante). | ADR-009 |
| CRIT:INSTRUCCIONES_ANCLA | almacen_logico | Criterio verificable INSTRUCCIONES_ANCLA (bloqueante) | Nodo de cobertura ADR-032: criterio INSTRUCCIONES_ANCLA de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:JEV_BANDA_UMBRAL | almacen_logico | Criterio verificable JEV_BANDA_UMBRAL (advertencia) | Nodo de cobertura ADR-032: criterio JEV_BANDA_UMBRAL de la decisión ADR-021 (derivado de criteria.decision_id; advertencia). | ADR-021 |
| CRIT:JEV_CUARENTENA_LIBERABLE | almacen_logico | Criterio verificable JEV_CUARENTENA_LIBERABLE (bloqueante) | Nodo de cobertura ADR-032: criterio JEV_CUARENTENA_LIBERABLE de la decisión ADR-021 (derivado de criteria.decision_id; bloqueante). | ADR-021 |
| CRIT:JEV_EJE_CRITERIOS | almacen_logico | Criterio verificable JEV_EJE_CRITERIOS (bloqueante) | Nodo de cobertura ADR-032: criterio JEV_EJE_CRITERIOS de la decisión ADR-021 (derivado de criteria.decision_id; bloqueante). | ADR-021 |
| CRIT:JEV_EVIDENCIA_COMPLETA | almacen_logico | Criterio verificable JEV_EVIDENCIA_COMPLETA (advertencia) | Nodo de cobertura ADR-032: criterio JEV_EVIDENCIA_COMPLETA de la decisión ADR-021 (derivado de criteria.decision_id; advertencia). | ADR-021 |
| CRIT:JEV_FAIL_OPEN_CAPA | almacen_logico | Criterio verificable JEV_FAIL_OPEN_CAPA (bloqueante) | Nodo de cobertura ADR-032: criterio JEV_FAIL_OPEN_CAPA de la decisión ADR-021 (derivado de criteria.decision_id; bloqueante). | ADR-021 |
| CRIT:JEV_PISO_DETERMINISTA | almacen_logico | Criterio verificable JEV_PISO_DETERMINISTA (bloqueante) | Nodo de cobertura ADR-032: criterio JEV_PISO_DETERMINISTA de la decisión ADR-021 (derivado de criteria.decision_id; bloqueante). | ADR-021 |
| CRIT:LEVEL1_DIRECT_WRITE | almacen_logico | Criterio verificable LEVEL1_DIRECT_WRITE (bloqueante) | Nodo de cobertura ADR-032: criterio LEVEL1_DIRECT_WRITE de la decisión ADR-000 (derivado de criteria.decision_id; bloqueante). | ADR-000 |
| CRIT:LEY9-L1 | almacen_logico | Criterio LEY9-L1 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-071. | ADR-071 |
| CRIT:LEY9-L2 | almacen_logico | Criterio LEY9-L2 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-071. | ADR-071 |
| CRIT:LEY9-L3 | almacen_logico | Criterio LEY9-L3 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-071. | ADR-071 |
| CRIT:LEY9-L4 | almacen_logico | Criterio LEY9-L4 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-071. | ADR-071 |
| CRIT:LEY9-L5 | almacen_logico | Criterio LEY9-L5 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-071. | ADR-071 |
| CRIT:LEY9-L6 | almacen_logico | Criterio LEY9-L6 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-071. | ADR-071 |
| CRIT:LEY9-L7 | almacen_logico | Criterio LEY9-L7 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-071. | ADR-071 |
| CRIT:LEY9-L8 | almacen_logico | Criterio LEY9-L8 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-071. | ADR-071 |
| CRIT:LEY9-L9 | almacen_logico | Criterio LEY9-L9 | Nodo derivado (ADR-033): criterio insertado por la spec — arista deriva de ADR-071. | ADR-071 |
| CRIT:MANIFEST_SIGNATURE_INVALID | almacen_logico | Criterio verificable MANIFEST_SIGNATURE_INVALID (bloqueante) | Nodo de cobertura ADR-032: criterio MANIFEST_SIGNATURE_INVALID de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:MCP_UNAUTHORIZED | almacen_logico | Criterio verificable MCP_UNAUTHORIZED (bloqueante) | Nodo de cobertura ADR-032: criterio MCP_UNAUTHORIZED de la decisión ADR-011 (derivado de criteria.decision_id; bloqueante). | ADR-011 |
| CRIT:MEMORIA_ANCLA_ROTA | almacen_logico | Criterio verificable MEMORIA_ANCLA_ROTA (bloqueante) | Nodo de cobertura ADR-032: criterio MEMORIA_ANCLA_ROTA de la decisión ADR-018 (derivado de criteria.decision_id; bloqueante). | ADR-018 |
| CRIT:MEMORIA_NO_EJECUTA | almacen_logico | Criterio verificable MEMORIA_NO_EJECUTA (bloqueante) | Nodo de cobertura ADR-032: criterio MEMORIA_NO_EJECUTA de la decisión ADR-018 (derivado de criteria.decision_id; bloqueante). | ADR-018 |
| CRIT:MEMORIA_QUERY_ONLY | almacen_logico | Criterio verificable MEMORIA_QUERY_ONLY (bloqueante) | Nodo de cobertura ADR-032: criterio MEMORIA_QUERY_ONLY de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:META_ANCLA_ROTA | almacen_logico | Criterio verificable META_ANCLA_ROTA (bloqueante) | Nodo de cobertura ADR-032: criterio META_ANCLA_ROTA de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:MODE_UNDECLARED | almacen_logico | Criterio verificable MODE_UNDECLARED (bloqueante) | Nodo de cobertura ADR-032: criterio MODE_UNDECLARED de la decisión PDR-005 (derivado de criteria.decision_id; bloqueante). | PDR-005 |
| CRIT:MT-CONTEXTO-HONESTO | almacen_logico | Criterio verificable MT-CONTEXTO-HONESTO (bloqueante) | Nodo de cobertura ADR-032: criterio MT-CONTEXTO-HONESTO de la decisión ADR-MICROTEST-CTX (derivado de criteria.decision_id; bloqueante). | ADR-MICROTEST-CTX |
| CRIT:N1_BASELINE_MISSING | almacen_logico | Criterio verificable N1_BASELINE_MISSING (bloqueante) | Nodo de cobertura ADR-032: criterio N1_BASELINE_MISSING de la decisión PDR-008 (derivado de criteria.decision_id; bloqueante). | PDR-008 |
| CRIT:NUMBERING_GAP | almacen_logico | Criterio verificable NUMBERING_GAP (advertencia) | Nodo de cobertura ADR-032: criterio NUMBERING_GAP de la decisión ADR-001 (derivado de criteria.decision_id; advertencia). | ADR-001 |
| CRIT:ONBOARDING_AUTORIZADO | almacen_logico | Criterio verificable ONBOARDING_AUTORIZADO (bloqueante) | Nodo de cobertura ADR-032: criterio ONBOARDING_AUTORIZADO de la decisión ADR-016 (derivado de criteria.decision_id; bloqueante). | ADR-016 |
| CRIT:PATTERN_ORIGEN_GOBERNADO | almacen_logico | Criterio verificable PATTERN_ORIGEN_GOBERNADO (bloqueante) | Nodo de cobertura ADR-032: criterio PATTERN_ORIGEN_GOBERNADO de la decisión ADR-018 (derivado de criteria.decision_id; bloqueante). | ADR-018 |
| CRIT:PREFLIGHT_EVIDENCE_COMPLETA | almacen_logico | Criterio verificable PREFLIGHT_EVIDENCE_COMPLETA (bloqueante) | Nodo de cobertura ADR-032: criterio PREFLIGHT_EVIDENCE_COMPLETA de la decisión ADR-010 (derivado de criteria.decision_id; bloqueante). | ADR-010 |
| CRIT:PRINCIPLE_BROKEN | almacen_logico | Criterio verificable PRINCIPLE_BROKEN (bloqueante) | Nodo de cobertura ADR-032: criterio PRINCIPLE_BROKEN de la decisión PDR-000 (derivado de criteria.decision_id; bloqueante). | PDR-000 |
| CRIT:PROCESS_FANOUT_EXCEEDED | almacen_logico | Criterio verificable PROCESS_FANOUT_EXCEEDED (advertencia) | Nodo de cobertura ADR-032: criterio PROCESS_FANOUT_EXCEEDED de la decisión ADR-013 (derivado de criteria.decision_id; advertencia). | ADR-013 |
| CRIT:PROTOCOLO_PUBLICACION | almacen_logico | Criterio verificable PROTOCOLO_PUBLICACION (bloqueante) | Nodo de cobertura ADR-032: criterio PROTOCOLO_PUBLICACION de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:PUERTA_NO_CANONICA | almacen_logico | Criterio verificable PUERTA_NO_CANONICA (bloqueante) | Nodo de cobertura ADR-032: criterio PUERTA_NO_CANONICA de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:README_DRIFT | almacen_logico | Criterio verificable README_DRIFT (advertencia) | Nodo de cobertura ADR-032: criterio README_DRIFT de la decisión PDR-005 (derivado de criteria.decision_id; advertencia). | PDR-005 |
| CRIT:RECORD_SCHEMA_INVALID | almacen_logico | Criterio verificable RECORD_SCHEMA_INVALID (bloqueante) | Nodo de cobertura ADR-032: criterio RECORD_SCHEMA_INVALID de la decisión ADR-001 (derivado de criteria.decision_id; bloqueante). | ADR-001 |
| CRIT:REEXECUTION_WASTE | almacen_logico | Criterio verificable REEXECUTION_WASTE (advertencia) | Nodo de cobertura ADR-032: criterio REEXECUTION_WASTE de la decisión PDR-001 (derivado de criteria.decision_id; advertencia). | PDR-001 |
| CRIT:REPOSITORY_BYPASS | almacen_logico | Criterio verificable REPOSITORY_BYPASS (bloqueante) | Nodo de cobertura ADR-032: criterio REPOSITORY_BYPASS de la decisión ADR-009 (derivado de criteria.decision_id; bloqueante). | ADR-009 |
| CRIT:ROLE_SIMULATED | almacen_logico | Criterio verificable ROLE_SIMULATED (bloqueante) | Nodo de cobertura ADR-032: criterio ROLE_SIMULATED de la decisión PDR-002 (derivado de criteria.decision_id; bloqueante). | PDR-002 |
| CRIT:ROOT_MISMATCH | almacen_logico | Criterio verificable ROOT_MISMATCH (bloqueante) | Nodo de cobertura ADR-032: criterio ROOT_MISMATCH de la decisión ADR-002 (derivado de criteria.decision_id; bloqueante). | ADR-002 |
| CRIT:SCHEMA_FUTURE_REJECTED | almacen_logico | Criterio verificable SCHEMA_FUTURE_REJECTED (bloqueante) | Nodo de cobertura ADR-032: criterio SCHEMA_FUTURE_REJECTED de la decisión ADR-017 (derivado de criteria.decision_id; bloqueante). | ADR-017 |
| CRIT:SCOPE_CREEP | almacen_logico | Criterio verificable SCOPE_CREEP (advertencia) | Nodo de cobertura ADR-032: criterio SCOPE_CREEP de la decisión ADR-014 (derivado de criteria.decision_id; advertencia). | ADR-014 |
| CRIT:SCOPE_LIMITS_DECLARED | almacen_logico | Criterio verificable SCOPE_LIMITS_DECLARED (bloqueante) | Nodo de cobertura ADR-032: criterio SCOPE_LIMITS_DECLARED de la decisión ADR-014 (derivado de criteria.decision_id; bloqueante). | ADR-014 |
| CRIT:SEQUENCE_BYPASS | almacen_logico | Criterio verificable SEQUENCE_BYPASS (bloqueante) | Nodo de cobertura ADR-032: criterio SEQUENCE_BYPASS de la decisión PDR-001 (derivado de criteria.decision_id; bloqueante). | PDR-001 |
| CRIT:SIGNATURE_INVALID | almacen_logico | Criterio verificable SIGNATURE_INVALID (bloqueante) | Nodo de cobertura ADR-032: criterio SIGNATURE_INVALID de la decisión ADR-002 (derivado de criteria.decision_id; bloqueante). | ADR-002 |
| CRIT:SILENT_RETIRE | almacen_logico | Criterio verificable SILENT_RETIRE (bloqueante) | Nodo de cobertura ADR-032: criterio SILENT_RETIRE de la decisión PDR-003 (derivado de criteria.decision_id; bloqueante). | PDR-003 |
| CRIT:SIN LENGUAJE EN MEMORIA | almacen_logico | Criterio verificable SIN LENGUAJE EN MEMORIA (bloqueante) | Nodo de cobertura ADR-032: criterio SIN LENGUAJE EN MEMORIA de la decisión ADR-018 (derivado de criteria.decision_id; bloqueante). | ADR-018 |
| CRIT:SIN_AMNISTIAS_FASE8 | almacen_logico | Criterio verificable SIN_AMNISTIAS_FASE8 (bloqueante) | Nodo de cobertura ADR-032: criterio SIN_AMNISTIAS_FASE8 de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:SKILL_ON_PROBATION_WRITE | almacen_logico | Criterio verificable SKILL_ON_PROBATION_WRITE (bloqueante) | Nodo de cobertura ADR-032: criterio SKILL_ON_PROBATION_WRITE de la decisión PDR-004 (derivado de criteria.decision_id; bloqueante). | PDR-004 |
| CRIT:SKILL_UNAUTHORIZED | almacen_logico | Criterio verificable SKILL_UNAUTHORIZED (bloqueante) | Nodo de cobertura ADR-032: criterio SKILL_UNAUTHORIZED de la decisión ADR-006 (derivado de criteria.decision_id; bloqueante). | ADR-006 |
| CRIT:SOURCE_CITATION_MISSING | almacen_logico | Criterio verificable SOURCE_CITATION_MISSING (bloqueante) | Nodo de cobertura ADR-032: criterio SOURCE_CITATION_MISSING de la decisión ADR-005 (derivado de criteria.decision_id; bloqueante). | ADR-005 |
| CRIT:SSOT_META_STALE | almacen_logico | Criterio verificable SSOT_META_STALE (bloqueante) | Nodo de cobertura ADR-032: criterio SSOT_META_STALE de la decisión ADR-010 (derivado de criteria.decision_id; bloqueante). | ADR-010 |
| CRIT:STATE_CHANGED_MID_VALIDATION | almacen_logico | Criterio verificable STATE_CHANGED_MID_VALIDATION (bloqueante) | Nodo de cobertura ADR-032: criterio STATE_CHANGED_MID_VALIDATION de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:STATE_OUTDATED | almacen_logico | Criterio verificable STATE_OUTDATED (bloqueante) | Nodo de cobertura ADR-032: criterio STATE_OUTDATED de la decisión ADR-010 (derivado de criteria.decision_id; bloqueante). | ADR-010 |
| CRIT:STATE_UNKNOWN | almacen_logico | Criterio verificable STATE_UNKNOWN (bloqueante) | Nodo de cobertura ADR-032: criterio STATE_UNKNOWN de la decisión ADR-001 (derivado de criteria.decision_id; bloqueante). | ADR-001 |
| CRIT:STORE_WRITER_UNDECLARED | almacen_logico | Criterio verificable STORE_WRITER_UNDECLARED (bloqueante) | Nodo de cobertura ADR-032: criterio STORE_WRITER_UNDECLARED de la decisión ADR-007 (derivado de criteria.decision_id; bloqueante). | ADR-007 |
| CRIT:SUPERSEDE_MISSING | almacen_logico | Criterio verificable SUPERSEDE_MISSING (advertencia) | Nodo de cobertura ADR-032: criterio SUPERSEDE_MISSING de la decisión ADR-001 (derivado de criteria.decision_id; advertencia). | ADR-001 |
| CRIT:TEST_STATE_INVALID | almacen_logico | Criterio verificable TEST_STATE_INVALID (bloqueante) | Nodo de cobertura ADR-032: criterio TEST_STATE_INVALID de la decisión PDR-003 (derivado de criteria.decision_id; bloqueante). | PDR-003 |
| CRIT:TIMEOUT_AS_PASS | almacen_logico | Criterio verificable TIMEOUT_AS_PASS (bloqueante) | Nodo de cobertura ADR-032: criterio TIMEOUT_AS_PASS de la decisión PDR-003 (derivado de criteria.decision_id; bloqueante). | PDR-003 |
| CRIT:TRIGGER_INVENTORY_MISMATCH | almacen_logico | Criterio verificable TRIGGER_INVENTORY_MISMATCH (bloqueante) | Nodo de cobertura ADR-032: criterio TRIGGER_INVENTORY_MISMATCH de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:TX_TOKEN_FORGERY | almacen_logico | Criterio verificable TX_TOKEN_FORGERY (bloqueante) | Nodo de cobertura ADR-032: criterio TX_TOKEN_FORGERY de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:UNDECLARED_FLOW | almacen_logico | Criterio verificable UNDECLARED_FLOW (bloqueante) | Nodo de cobertura ADR-032: criterio UNDECLARED_FLOW de la decisión PDR-000 (derivado de criteria.decision_id; bloqueante). | PDR-000 |
| CRIT:UNDECLARED_HUMAN_POINT | almacen_logico | Criterio verificable UNDECLARED_HUMAN_POINT (bloqueante) | Nodo de cobertura ADR-032: criterio UNDECLARED_HUMAN_POINT de la decisión PDR-006 (derivado de criteria.decision_id; bloqueante). | PDR-006 |
| CRIT:USAGE_DOUBLE_LOG | almacen_logico | Criterio verificable USAGE_DOUBLE_LOG (bloqueante) | Nodo de cobertura ADR-032: criterio USAGE_DOUBLE_LOG de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:USAGE_VEREDICTO_JUEZ | almacen_logico | Criterio verificable USAGE_VEREDICTO_JUEZ (bloqueante) | Nodo de cobertura ADR-032: criterio USAGE_VEREDICTO_JUEZ de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:USO_GOBERNADO_V4 | almacen_logico | Criterio verificable USO_GOBERNADO_V4 (bloqueante) | Nodo de cobertura ADR-032: criterio USO_GOBERNADO_V4 de la decisión ADR-019 (derivado de criteria.decision_id; bloqueante). | ADR-019 |
| CRIT:USO_RETROACTIVO_CONVERGENTE | almacen_logico | Criterio verificable USO_RETROACTIVO_CONVERGENTE (bloqueante) | Nodo de cobertura ADR-032: criterio USO_RETROACTIVO_CONVERGENTE de la decisión ADR-020 (derivado de criteria.decision_id; bloqueante). | ADR-020 |
| CRIT:VEREDICTO_ESTRUCTURADO_HERRAMIENTAS | almacen_logico | Criterio verificable VEREDICTO_ESTRUCTURADO_HERRAMIENTAS (bloqueante) | Nodo de cobertura ADR-032: criterio VEREDICTO_ESTRUCTURADO_HERRAMIENTAS de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:VIEWS_ANCLA_ROTA | almacen_logico | Criterio verificable VIEWS_ANCLA_ROTA (bloqueante) | Nodo de cobertura ADR-032: criterio VIEWS_ANCLA_ROTA de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:VIEW_EDITED_BY_HAND | almacen_logico | Criterio verificable VIEW_EDITED_BY_HAND (bloqueante) | Nodo de cobertura ADR-032: criterio VIEW_EDITED_BY_HAND de la decisión ADR-010 (derivado de criteria.decision_id; bloqueante). | ADR-010 |
| CRIT:VIEW_PUBLICATION_BIJECTION | almacen_logico | Criterio verificable VIEW_PUBLICATION_BIJECTION (bloqueante) | Nodo de cobertura ADR-032: criterio VIEW_PUBLICATION_BIJECTION de la decisión ADR-015 (derivado de criteria.decision_id; bloqueante). | ADR-015 |
| CRIT:VIEW_READ_FROM_PDF | almacen_logico | Criterio verificable VIEW_READ_FROM_PDF (bloqueante) | Nodo de cobertura ADR-032: criterio VIEW_READ_FROM_PDF de la decisión ADR-011 (derivado de criteria.decision_id; bloqueante). | ADR-011 |
| CRIT:VIEW_UNPUBLISHED_FILE | almacen_logico | Criterio verificable VIEW_UNPUBLISHED_FILE (advertencia) | Nodo de cobertura ADR-032: criterio VIEW_UNPUBLISHED_FILE de la decisión ADR-015 (derivado de criteria.decision_id; advertencia). | ADR-015 |
| CRIT:WAIVER_UNSIGNED | almacen_logico | Criterio verificable WAIVER_UNSIGNED (bloqueante) | Nodo de cobertura ADR-032: criterio WAIVER_UNSIGNED de la decisión PDR-007 (derivado de criteria.decision_id; bloqueante). | PDR-007 |
| CRIT:WAL_MODE_OFF | almacen_logico | Criterio verificable WAL_MODE_OFF (bloqueante) | Nodo de cobertura ADR-032: criterio WAL_MODE_OFF de la decisión ADR-009 (derivado de criteria.decision_id; bloqueante). | ADR-009 |
| DEBT-PLAZO-NO-ACTUALIZABLE | almacen_logico | Deuda gobernada DEBT-PLAZO-NO-ACTUALIZABLE | Nodo declarado (ADR-033-REG): deuda categoria instrumento; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEFECTO-ENCODING-F16 | almacen_logico | Deuda gobernada DEFECTO-ENCODING-F16 | Nodo declarado (ADR-033-REG): deuda categoria calidad; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEFECTO-INTEGRIDAD-316 | almacen_logico | Deuda gobernada DEFECTO-INTEGRIDAD-316 | Nodo declarado (ADR-033-REG): deuda categoria calidad; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-732-C70 | almacen_logico | Deuda gobernada DEUDA-732-C70 | Nodo declarado (ADR-033-REG): deuda categoria continuidad_snapshot; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-732-DU | almacen_logico | Deuda gobernada DEUDA-732-DU | Nodo declarado (ADR-033-REG): deuda categoria esquema_deudas; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-732-DW | almacen_logico | Deuda gobernada DEUDA-732-DW | Nodo declarado (ADR-033-REG): deuda categoria escritor_multiple; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-A10-H02 | almacen_logico | Deuda gobernada DEUDA-A10-H02 | Nodo declarado (ADR-033-REG): deuda categoria errata_documental; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-A10-H03 | almacen_logico | Deuda gobernada DEUDA-A10-H03 | Nodo declarado (ADR-033-REG): deuda categoria errata_documental; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-A12-N01 | almacen_logico | Deuda gobernada DEUDA-A12-N01 | Nodo declarado (ADR-033-REG): deuda categoria cadena_estado; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-A12-N02 | almacen_logico | Deuda gobernada DEUDA-A12-N02 | Nodo declarado (ADR-033-REG): deuda categoria escritura_gobernada; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-A12-N03 | almacen_logico | Deuda gobernada DEUDA-A12-N03 | Nodo declarado (ADR-033-REG): deuda categoria desincronizacion_publicaciones; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-A13-C01 | almacen_logico | Deuda gobernada DEUDA-A13-C01 | Nodo declarado (ADR-033-REG): deuda categoria techo_f13; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-A13-N03 | almacen_logico | Deuda gobernada DEUDA-A13-N03 | Nodo declarado (ADR-033-REG): deuda categoria reproducibilidad_prevuelo; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-A13-N04 | almacen_logico | Deuda gobernada DEUDA-A13-N04 | Nodo declarado (ADR-033-REG): deuda categoria diario_auditoria; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-A13-N05 | almacen_logico | Deuda gobernada DEUDA-A13-N05 | Nodo declarado (ADR-033-REG): deuda categoria evidencia_anclada; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-A13-N06 | almacen_logico | Deuda gobernada DEUDA-A13-N06 | Nodo declarado (ADR-033-REG): deuda categoria hueco_forense; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-A13-N07 | almacen_logico | Deuda gobernada DEUDA-A13-N07 | Nodo declarado (ADR-033-REG): deuda categoria cronologia_proceso; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-ADVERSARIAL-COBERTURA | almacen_logico | Deuda gobernada DEUDA-ADVERSARIAL-COBERTURA | Nodo declarado (ADR-033-REG): deuda categoria ley_motor; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-ARBITER-LOOP-101 | almacen_logico | Deuda gobernada DEUDA-ARBITER-LOOP-101 | Nodo declarado (ADR-033-REG): deuda categoria instrumento; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-ARBITER-REPOSICION-102 | almacen_logico | Deuda gobernada DEUDA-ARBITER-REPOSICION-102 | Nodo declarado (ADR-033-REG): deuda categoria instrumento; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-AUD-CACHE-ACCESS | almacen_logico | Deuda gobernada DEUDA-AUD-CACHE-ACCESS | Nodo declarado (ADR-033-REG): deuda categoria observabilidad; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-AUD-HUERFANOS | almacen_logico | Deuda gobernada DEUDA-AUD-HUERFANOS | Nodo declarado (ADR-033-REG): deuda categoria operaciones_muertas; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-AUD-JEV-CLASIFICAR | almacen_logico | Deuda gobernada DEUDA-AUD-JEV-CLASIFICAR | Nodo declarado (ADR-033-REG): deuda categoria calidad; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-AUD-MAPA-COBERTURA | almacen_logico | Deuda gobernada DEUDA-AUD-MAPA-COBERTURA | Nodo declarado (ADR-033-REG): deuda categoria cobertura; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-AUD-MOTOR-VISIBLE | almacen_logico | Deuda gobernada DEUDA-AUD-MOTOR-VISIBLE | Nodo declarado (ADR-033-REG): deuda categoria observabilidad; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-AUD-PATRONES-DOS | almacen_logico | Deuda gobernada DEUDA-AUD-PATRONES-DOS | Nodo declarado (ADR-033-REG): deuda categoria calidad; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-AUD-REGISTRO-DATASET | almacen_logico | Deuda gobernada DEUDA-AUD-REGISTRO-DATASET | Nodo declarado (ADR-033-REG): deuda categoria calidad; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-AUD-RUTAS-ESCRITURA | almacen_logico | Deuda gobernada DEUDA-AUD-RUTAS-ESCRITURA | Nodo declarado (ADR-033-REG): deuda categoria seguridad_perimetro; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-AUD-TABLAS-CERO | almacen_logico | Deuda gobernada DEUDA-AUD-TABLAS-CERO | Nodo declarado (ADR-033-REG): deuda categoria calidad; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-AUD-TECHOS | almacen_logico | Deuda gobernada DEUDA-AUD-TECHOS | Nodo declarado (ADR-033-REG): deuda categoria techo_declarado; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-AUDIT-LOGPATH | almacen_logico | Deuda gobernada DEUDA-AUDIT-LOGPATH | Nodo declarado (ADR-033-REG): deuda categoria ley_motor; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-BATERIA-PREFLIGHT | almacen_logico | Deuda gobernada DEUDA-BATERIA-PREFLIGHT | Nodo declarado (ADR-033-REG): deuda categoria ley_motor; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-D11-06 | almacen_logico | Deuda gobernada DEUDA-D11-06 | Nodo declarado (ADR-033-REG): deuda categoria evidencia_viva; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-D11-07 | almacen_logico | Deuda gobernada DEUDA-D11-07 | Nodo declarado (ADR-033-REG): deuda categoria seguridad_perimetro; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-DIVISION-AMEND | almacen_logico | Deuda gobernada DEUDA-DIVISION-AMEND | Nodo declarado (ADR-033-REG): deuda categoria ley_motor; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-ENFORCEMENT-100 | almacen_logico | Deuda gobernada DEUDA-ENFORCEMENT-100 | Nodo declarado (ADR-033-REG): deuda categoria instrumento; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-F20-H1 | almacen_logico | Deuda gobernada DEUDA-F20-H1 | Nodo declarado (ADR-033-REG): deuda categoria cobertura_gsh; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-F20-H2 | almacen_logico | Deuda gobernada DEUDA-F20-H2 | Nodo declarado (ADR-033-REG): deuda categoria inconsistencia_pared_puerta; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-F20-H4 | almacen_logico | Deuda gobernada DEUDA-F20-H4 | Nodo declarado (ADR-033-REG): deuda categoria diario_juez_por_diseno; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-F20-H5 | almacen_logico | Deuda gobernada DEUDA-F20-H5 | Nodo declarado (ADR-033-REG): deuda categoria telemetria_patrones; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-F21-G1 | almacen_logico | Deuda gobernada DEUDA-F21-G1 | Nodo declarado (ADR-033-REG): deuda categoria cobertura_grafo_impacto; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-F22C-01 | almacen_logico | Deuda gobernada DEUDA-F22C-01 | Nodo declarado (ADR-033-REG): deuda categoria mantenimiento_patrones; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-F22F-01 | almacen_logico | Deuda gobernada DEUDA-F22F-01 | Nodo declarado (ADR-033-REG): deuda categoria nucleo_limpio; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-F22G-01 | almacen_logico | Deuda gobernada DEUDA-F22G-01 | Nodo declarado (ADR-033-REG): deuda categoria mantenimiento_patrones; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-F22I-01 | almacen_logico | Deuda gobernada DEUDA-F22I-01 | Nodo declarado (ADR-033-REG): deuda categoria mantenimiento_patrones; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-F22L-TECHO-56K | almacen_logico | Deuda gobernada DEUDA-F22L-TECHO-56K | Nodo declarado (ADR-033-REG): deuda categoria techo_contrato; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-FRONTEND-NODE-CONTRACT | almacen_logico | Deuda gobernada DEUDA-FRONTEND-NODE-CONTRACT | Nodo declarado (ADR-033-REG): deuda categoria supply_chain; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-GSH-NO-RESOLUBLE-101 | almacen_logico | Deuda gobernada DEUDA-GSH-NO-RESOLUBLE-101 | Nodo declarado (ADR-033-REG): deuda categoria instrumento; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-H11 | almacen_logico | Deuda gobernada DEUDA-H11 | Nodo declarado (ADR-033-REG): deuda categoria amnistia_de_tokens; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-H12 | almacen_logico | Deuda gobernada DEUDA-H12 | Nodo declarado (ADR-033-REG): deuda categoria fanout_de_proceso; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-H15 | almacen_logico | Deuda gobernada DEUDA-H15 | Nodo declarado (ADR-033-REG): deuda categoria criptografia_declarativa; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-H16 | almacen_logico | Deuda gobernada DEUDA-H16 | Nodo declarado (ADR-033-REG): deuda categoria diario_residual; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-H18 | almacen_logico | Deuda gobernada DEUDA-H18 | Nodo declarado (ADR-033-REG): deuda categoria evidencia_viva; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-H20 | almacen_logico | Deuda gobernada DEUDA-H20 | Nodo declarado (ADR-033-REG): deuda categoria nucleo_limpio; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-H21 | almacen_logico | Deuda gobernada DEUDA-H21 | Nodo declarado (ADR-033-REG): deuda categoria identidad_de_operador; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-H22 | almacen_logico | Deuda gobernada DEUDA-H22 | Nodo declarado (ADR-033-REG): deuda categoria diario_sin_cuotas; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-H23 | almacen_logico | Deuda gobernada DEUDA-H23 | Nodo declarado (ADR-033-REG): deuda categoria identidad_de_operador; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-H24 | almacen_logico | Deuda gobernada DEUDA-H24 | Nodo declarado (ADR-033-REG): deuda categoria nucleo_limpio; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-H25 | almacen_logico | Deuda gobernada DEUDA-H25 | Nodo declarado (ADR-033-REG): deuda categoria criptografia_declarativa; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-HIJO-BATERIA-BASE | almacen_logico | Deuda gobernada DEUDA-HIJO-BATERIA-BASE | Nodo declarado (ADR-033-REG): deuda categoria bateria_hijo; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-HIJO-H1-PARIDAD | almacen_logico | Deuda gobernada DEUDA-HIJO-H1-PARIDAD | Nodo declarado (ADR-033-REG): deuda categoria herencia_hijo; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-MEM-TELEMETRIA | almacen_logico | Deuda gobernada DEUDA-MEM-TELEMETRIA | Nodo declarado (ADR-033-REG): deuda categoria ley_motor; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-MOLDE-VIVO-72 | almacen_logico | Deuda gobernada DEUDA-MOLDE-VIVO-72 | Nodo declarado (ADR-033-REG): deuda categoria herencia_hijo; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-N03 | almacen_logico | Deuda gobernada DEUDA-N03 | Nodo declarado (ADR-033-REG): deuda categoria escritores_no_declarados; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-OPS-MUERTAS | almacen_logico | Deuda gobernada DEUDA-OPS-MUERTAS | Nodo declarado (ADR-033-REG): deuda categoria operaciones_muertas; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-PATTERN-SIN-FORMAS | almacen_logico | Deuda gobernada DEUDA-PATTERN-SIN-FORMAS | Nodo declarado (ADR-033-REG): deuda categoria ley_motor; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-PREFLIGHT-DRIFT-ARCHIVO | almacen_logico | Deuda gobernada DEUDA-PREFLIGHT-DRIFT-ARCHIVO | Nodo declarado (ADR-033-REG): deuda categoria ley_motor; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-PROOF-FRESCURA | almacen_logico | Deuda gobernada DEUDA-PROOF-FRESCURA | Nodo declarado (ADR-033-REG): deuda categoria ley_motor; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-SIN-CUOTAS | almacen_logico | Deuda gobernada DEUDA-SIN-CUOTAS | Nodo declarado (ADR-033-REG): deuda categoria diario_sin_cuotas; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-SIN-IDENTIDAD-DE-OPERADOR | almacen_logico | Deuda gobernada DEUDA-SIN-IDENTIDAD-DE-OPERADOR | Nodo declarado (ADR-033-REG): deuda categoria identidad_de_operador; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-V52-CUSTODIA-01 | almacen_logico | Deuda: linaje V5.1 irrecuperable | Entidad para anclar la arista ADR-057→DEUDA (H06). | ADR-057 |
| DEUDA-V52-CUSTODIA-02 | almacen_logico | Deuda: llave en prosa (H-04) | Entidad para anclar arista (H07). | ADR-057 |
| DEUDA-V7-CICLO-REGISTRO | almacen_logico | Deuda: registro del ciclo | ≥4 filas audit_reasoning por tarea (G0..G6). | ADR-060 |
| DEUDA-V7-MOTOR-AST | almacen_logico | Deuda: hash AST del árbitro | Churn 16,4% medido; condición de cierre: enmienda con motor mutable. | ADR-060 |
| DEUDA-V7-PROOF-GSH | almacen_logico | Deuda: proof ligado a estado | battery_proof.gsh == state_hash_before; exige motor mutable. | ADR-060 |
| DEUDA-V8-HISTORIA-NULL | almacen_logico | Deuda gobernada DEUDA-V8-HISTORIA-NULL | Nodo declarado (ADR-033-REG): deuda categoria observabilidad; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| DEUDA-V82-AVISOS-H7 | almacen_logico | Deuda gobernada DEUDA-V82-AVISOS-H7 | Nodo declarado (ADR-033-REG): deuda categoria calidad; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| E1 | entidad_externa | Cliente | Entrega requerimientos solo en el formato estricto validado; lo que no valida se rechaza con motivo exacto (ADR-005) | ADR-005 |
| E2 | entidad_externa | Propietario | Resuelve puntos humanos declarados; firma waivers y enmiendas constitucionales (PDR-006); escribe la resolución firmada en D9 (ADR-013) | PDR-006 |
| E3 | entidad_externa | Autoridad externa | Ancla raíces Merkle con frescura máxima; un ancla vencido no respalda nada (ADR-002) | ADR-002 |
| E4 | entidad_externa | Ecosistema técnico | Provee lenguajes y servicios; se accede solo por adaptadores con contrato (ADR-008) | ADR-008 |
| GATE-TECHO-DECLARACION | almacen_logico | Deuda gobernada GATE-TECHO-DECLARACION | Nodo declarado (ADR-033-REG): deuda categoria cobertura; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| GOBERNADOR-SIN-CHECK | almacen_logico | Deuda gobernada GOBERNADOR-SIN-CHECK | Nodo declarado (ADR-033-REG): deuda categoria observabilidad; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| H9-LISTA-NEGRA | almacen_logico | Deuda gobernada H9-LISTA-NEGRA | Nodo declarado (ADR-033-REG): deuda categoria calidad; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| HIJO-CHECK-RUTA-EVAL | almacen_logico | Deuda gobernada HIJO-CHECK-RUTA-EVAL | Nodo declarado (ADR-033-REG): deuda categoria portabilidad; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| HIJO-MANIFIESTO-VIEJO | almacen_logico | Deuda gobernada HIJO-MANIFIESTO-VIEJO | Nodo declarado (ADR-033-REG): deuda categoria evidencia_anclada; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| HISTORIA-CIERRE-655 | almacen_logico | Deuda gobernada HISTORIA-CIERRE-655 | Nodo declarado (ADR-033-REG): deuda categoria deuda; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| IMPACTOS_NO_VISIBLES_282 | almacen_logico | Deuda gobernada IMPACTOS_NO_VISIBLES_282 | Nodo declarado (ADR-033-REG): deuda categoria deuda; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| JEV-GATE-SIN-LECTORES | almacen_logico | Deuda gobernada JEV-GATE-SIN-LECTORES | Nodo declarado (ADR-033-REG): deuda categoria cobertura_gate; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| LEYES-0.9158-BLOQUEADO | almacen_logico | Deuda gobernada LEYES-0.9158-BLOQUEADO | Nodo declarado (ADR-033-REG): deuda categoria cobertura_gate; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| MICROTEST-ONBOARDED-PARCIAL | almacen_logico | Deuda gobernada MICROTEST-ONBOARDED-PARCIAL | Nodo declarado (ADR-033-REG): deuda categoria deuda; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| MURO-13-TECHOS | almacen_logico | Deuda gobernada MURO-13-TECHOS | Nodo declarado (ADR-033-REG): deuda categoria cobertura_gate; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| N-COBERTURA | entidad_externa | Necesidad N-COBERTURA | GET /api/process-coverage 40/40 procesos ? 12 aristas de 1625 ? 113 flujos ? 524 ramas | ADR-HQ-NEC-COBERTURA-2063 |
| N-CONTRATOS-DOMINIO | entidad_externa | Necesidad N-CONTRATOS-DOMINIO | 90 contratos AST .py; 0 .mjs; DEUDA-FRONTEND-NODE-CONTRACT declarada | ADR-HQ-NEC-CONTRATOS-DOMINIO-2063 |
| N-DRILL-EDAD | entidad_externa | Necesidad N-DRILL-EDAD | Necesidad gobernada: edad y frescura del último drill de restauración, con alerta a 90 días y sha visible. | ADR-HQ-DRILL-FRESH |
| N-EVIDENCIA-FRESCA | entidad_externa | Necesidad N-EVIDENCIA-FRESCA | m?trica restore: d?as desde HG_DRILL m?s nuevo + sha256 del artefacto; alerta >90 verificada con fecha simulada | ADR-HQ-NEC-EVIDENCIA-FRESCA-2063 |
| N-HANDOFF | almacen_logico | Estabilizador de arranque con handoff y presupuesto | Necesidad priorizada para la próxima sesión; verifica HANDOFF_AUSENTE y PRESUPUESTO_EXCEDIDO con desaparición al corregir. | ADR-NECESIDAD-HANDOFF-1979 |
| N-IMPACTO | entidad_externa | Necesidad N-IMPACTO | preflight APROBADO con bloque impacto {nodos,no_visibles,nodos_transitivos}; aristas declaradas | ADR-HQ-NEC-IMPACTO-2063 |
| N-NEGATIVAS | entidad_externa | Necesidad N-NEGATIVAS | GET /api/session by_kind.negative=272; preflight_rejects=30; negative visible en UI | ADR-HQ-NEC-NEGATIVAS-2063 |
| N-PUERTOS | entidad_externa | Necesidad N-PUERTOS | /api/healthy ok en 7433; check:ports con 7431/7433 padre y 7436/7438 hijo | ADR-HQ-NEC-PUERTOS-2063 |
| O2-PRUEBA-DECISIVA | almacen_logico | Deuda gobernada O2-PRUEBA-DECISIVA | Nodo declarado (ADR-033-REG): deuda categoria evidencia_anclada; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| ORQ-FLUJO-SECUENCIAL | rol | Orquestación secuencial 3-5 roles × 2 pasadas (ADR-043) | protocolo vivo de PDR-001: roles por el carril B, JSON acumulativo encadenado por id_padre, evaluador≠evaluado (ADR-044), cadena blindada (ADR-045) | ADR-043 |
| P-CONSTRUCCION-PLANES-001 | almacen_logico | Almacén lógico del patrón P-CONSTRUCCION-PLANES-001 (bóveda ADR-046) — visible en el grafo | Forma de construcción de planes (Parte 0 verificación→consecuencia, sandbox² A==B, puerta, corrida única, 0 retiradas, negativas, T.11/T.12, FIX_REPORT antes de publicar) declarada como entidad porque las decisiones la citan como objeto de anclaje (H06/H07) | ADR-046 |
| P-INTEGRIDAD-DECISION-001 | almacen_logico | Almacén lógico del patrón P-INTEGRIDAD-DECISION-001 (bóveda ADR-050) — visible en el grafo | Separación de funciones con jerarquía probatoria (I1-I8: proponente≠evaluador, jerarquía probatoria, anti-autorreferencia, TECHO con medición, jurisdicción reservada, no-mutación demostrable, borradores hasta evaluador distinto, red-team obligatorio) declarada como entidad porque las decisiones la citan como objeto de anclaje (H06/H07) | ADR-050 |
| P25.28-LATENCIA-ABSOLUTA | almacen_logico | Deuda gobernada P25.28-LATENCIA-ABSOLUTA | Nodo declarado (ADR-033-REG): deuda categoria reproducibilidad_prevuelo; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| P25.28-MEDIR-TRABAJO | almacen_logico | Deuda gobernada P25.28-MEDIR-TRABAJO | Nodo declarado (ADR-033-REG): deuda categoria reproducibilidad_prevuelo; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| PARED-SQL-PROSA | almacen_logico | Deuda gobernada PARED-SQL-PROSA | Nodo declarado (ADR-033-REG): deuda categoria inconsistencia_pared_puerta; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| PROOF-NOMBRE-REUTILIZADO | almacen_logico | Deuda gobernada PROOF-NOMBRE-REUTILIZADO | Nodo declarado (ADR-033-REG): deuda categoria evidencia_anclada; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| PROOF-RANCIO-FIXTURES | almacen_logico | Deuda gobernada PROOF-RANCIO-FIXTURES | Nodo declarado (ADR-033-REG): deuda categoria evidencia_anclada; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| PROOF-UTF16-POWERSHELL | almacen_logico | Deuda gobernada PROOF-UTF16-POWERSHELL | Nodo declarado (ADR-033-REG): deuda categoria evidencia_anclada; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| Propietario | humano | Propietario · Juan Carlos Salgado Perez | Juez ADR-050 nombrado por el Propietario en el ciclo 97; evalúa C13 y C23 | ADR-050 |
| README_MICROTEST.md | almacen_logico | readme-microtest | Documento de lectura del micro-test (raíz del paquete): declara el supuesto de la fase de veredicto por contexto (onboardeado exige VERDE 35/35; semilla/parcial, cero regresión de seguridad/estructura con dominio fuera de alcance) y la tabla de cómo leer ok:false. Viaja en taller, núcleo evolutivo y proyectos derivados, anclado BAJO FIRMA en el pliego del manifiesto (PLIEGO_ARCHIVOS): reprogramar la interpretación del comprador sin re-firmar es el vector S1 cerrado. | ADR-MICROTEST-CTX |
| RECIBO-EXTERNO-AUSENTE | almacen_logico | Deuda gobernada RECIBO-EXTERNO-AUSENTE | Nodo declarado (ADR-033-REG): deuda categoria evidencia_anclada; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| REGISTRO:DEUDAS | almacen_logico | Registro de deudas gobernadas | Nodo de registro (ADR-033-REG): agrupa las deudas gobernadas para que cada una tenga procedencia en el grafo de impacto; no aporta autoridad semantica. | ADR-030 |
| REGISTRO:SSOT_META | almacen_logico | Registro de metadatos de estado | Nodo de registro (ADR-033-REG): agrupa las claves de ssot_meta para que cada una tenga procedencia en el grafo de impacto; no aporta autoridad semantica. | ADR-033 |
| TECHO-CICLO-1262-HASH | almacen_logico | Deuda gobernada TECHO-CICLO-1262-HASH | Nodo declarado (ADR-033-REG): deuda categoria techo_declarado; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| TECHO-EVIDENCIA-365 | almacen_logico | Deuda gobernada TECHO-EVIDENCIA-365 | Nodo declarado (ADR-033-REG): deuda categoria techo_declarado; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| TECHO-HASH-ENC-P1B | almacen_logico | Deuda gobernada TECHO-HASH-ENC-P1B | Nodo declarado (ADR-033-REG): deuda categoria techo_declarado; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| TECHO-HASH-ENC-P1D | almacen_logico | Deuda gobernada TECHO-HASH-ENC-P1D | Nodo declarado (ADR-033-REG): deuda categoria techo_declarado; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| TECHO-HASH-F84S2 | almacen_logico | Deuda gobernada TECHO-HASH-F84S2 | Nodo declarado (ADR-033-REG): deuda categoria techo_declarado; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| TECHO-HASH-H18-C2D2 | almacen_logico | Deuda gobernada TECHO-HASH-H18-C2D2 | Nodo declarado (ADR-033-REG): deuda categoria techo_declarado; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| TECHO-HASH-H18-MAPAB | almacen_logico | Deuda gobernada TECHO-HASH-H18-MAPAB | Nodo declarado (ADR-033-REG): deuda categoria techo_declarado; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| TECHO-HASH-H18-PATTERN | almacen_logico | Deuda gobernada TECHO-HASH-H18-PATTERN | Nodo declarado (ADR-033-REG): deuda categoria techo_declarado; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| TECHO-TRAZABILIDAD-1102 | almacen_logico | Deuda gobernada TECHO-TRAZABILIDAD-1102 | Nodo declarado (ADR-033-REG): deuda categoria techo_declarado; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| TECHO-TRAZABILIDAD-147 | almacen_logico | Deuda gobernada TECHO-TRAZABILIDAD-147 | Nodo declarado (ADR-033-REG): deuda categoria techo_declarado; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| TGD | rol | TGD (el taller) | El taller completo actuando como un proceso único frente al mundo: frontera del sistema en el nivel 0 (E1↔TGD, TGD↔E2/E3/E4). Declarado en el SSoT para retirar la whitelist hardcodeada del validador y del generador de vistas (pseudo-nodo, auditoría fase 4). | ADR-010 |
| VERIF-REG-AUSENTE | almacen_logico | Deuda gobernada VERIF-REG-AUSENTE | Nodo declarado (ADR-033-REG): deuda categoria observabilidad; arista deriva del registro de deudas; sin autoridad semantica. | ADR-030 |
| adapters.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| api.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| app.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| atlas.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| audit.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| audit_measure.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| autoeval@instalador | rol | Evaluador de dominio generico | evaluador de dominio generico · nivel medicion_reproducible · instrumentos: cotejos SQL ejecutables, mutación declarada con violación observada, cobertura por regla · nivel probatorio medicion_reproducible | ADR-T14-GENERICO-001 |
| backup.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| catalog.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| check.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| db.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| diagram.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| docs_f15.py | almacen_logico | Regenerador documental F15 | Herramienta externa declarada ante el gate de absorción (capability_declare): la documentación de 05_ es vista regenerada del estado vivo (ADR-010) | ADR-026 |
| elements | almacen_logico | Tabla elements (átomos §7) | Artefacto lógico: la tabla gobernada del diccionario de átomos. Declarado como entidad para que la arista elements -afecta-> flows tenga extremos declarados (H06) | ADR-010 |
| encoding_scan.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| entrada del ciclo | entidad_externa | entrada del ciclo | La consigna que abre el turno de P4.1 (PDR-001): frontera del ciclo de agentes en el nivel 3. Declarada en el SSoT para retirar la whitelist hardcodeada del validador (pseudo-nodo, auditoría fase 4). | PDR-001 |
| files.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| flow.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| flows | almacen_logico | Tabla flows (diccionario de flujos) | Artefacto lógico: la tabla gobernada del diccionario de flujos por nivel. Declarado como entidad para que las aristas flows -afecta-> vistas y elements -afecta-> flows tengan extremos declarados (H06) | ADR-010 |
| glossary.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| graph.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| guides.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| harness.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| harness_measure.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| harness_negative.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| help.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| hierarchy.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| hierarchy_negative.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| intake.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| intake_measure.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| interpretations.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| invocations.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| measure_cwv.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| motor.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| motor_v8 | almacen_logico | Linaje de evolución V8 | Este taller: el motor muta bajo ley (ADR-061). | ADR-061 |
| needs_measure.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| needs_state.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| onboarding.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| padre_t14_congelado | almacen_logico | Linaje de referencia inmutable T14 | Copia byte a byte del T14 (342, 6cbfa041…, motor sha256-concat fe256c35…, solo lectura). Referencia de toda comparación de motor (ADR-056). | ADR-056 |
| padre_v5_2 | almacen_logico | Linaje de trabajo V5.2 | Taller de trabajo F22-Q-V5.2, nacido del congelado; muta SOLO por la puerta. | ADR-056 |
| padre_v7 | almacen_logico | Tronco sucesor V7 | Linaje de trabajo continuo desde padre_v5_2 (371); motor 43/43 byte-idéntico al congelado; muta solo por la puerta bajo el ciclo de 7 puertas (ADR-060). | ADR-059 |
| padre_v8_datos | almacen_logico | Tronco de datos V8 | Motor byte-idéntico al congelado; datos del taller. | ADR-061 |
| perf.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| promo-evaluador@dominio | rol | Evaluador de dominio promo_hub | evaluador de dominio promo_hub · nivel medicion_reproducible · instrumentos: cotejos SQL sobre el export del hub, mutacion declarada con violacion observada, cobertura por regla · nivel probatorio medicion_reproducible | ADR-T14-PROMO_HUB-001 |
| propietario-evaluador@f22qt14 | rol | Evaluador de dominio multimedia_usb | evaluador de dominio multimedia_usb · nivel medicion_reproducible · instrumentos: sha256 de las 6 fuentes (00-VISION..05-DISENO), conteo de identificadores MM/DU/INT/SEG/CAL/R medidos en Parte 0, cotejos SQL ejecutados por M3 sobre la ingesta · nivel probatorio medicion_reproducible | ADR-T14-MULTIMEDIA_USB-001 |
| registry.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| registry_measure.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| server.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| session.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| ssot_meta:ADAPTER_MIGRADOS | almacen_logico | Metadato de estado ADAPTER_MIGRADOS | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:ADV_FRESCURA_DESDE | almacen_logico | Metadato de estado ADV_FRESCURA_DESDE | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:ADV_UMBRAL | almacen_logico | Metadato de estado ADV_UMBRAL | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:AGENTS_NUCLEO_ANCLA | almacen_logico | Metadato de estado AGENTS_NUCLEO_ANCLA | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:AUDIT_REASONING_UMBRAL | almacen_logico | Metadato de estado AUDIT_REASONING_UMBRAL | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:BAT-2064-CORRECCION | almacen_logico | Metadato de estado BAT-2064-CORRECCION | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:CAPACIDADES_SIN_NEGATIVA_DESDE | almacen_logico | Metadato de estado CAPACIDADES_SIN_NEGATIVA_DESDE | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:CARRIL_B_ACTIVO | almacen_logico | Metadato de estado CARRIL_B_ACTIVO | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:CHECKPOINT_ARTIFACT_ROOT | almacen_logico | Metadato de estado CHECKPOINT_ARTIFACT_ROOT | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:CHECKPOINT_LEGACY_CONTROL_SHA256 | almacen_logico | Metadato de estado CHECKPOINT_LEGACY_CONTROL_SHA256 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:CHECKPOINT_LEGACY_COUNT | almacen_logico | Metadato de estado CHECKPOINT_LEGACY_COUNT | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:CHECKPOINT_LEGACY_METADATA | almacen_logico | Metadato de estado CHECKPOINT_LEGACY_METADATA | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:CHECKPOINT_LEGACY_SET_SHA256 | almacen_logico | Metadato de estado CHECKPOINT_LEGACY_SET_SHA256 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:CIERRE_CASAS_SUPERSEDE_733 | almacen_logico | Metadato de estado CIERRE_CASAS_SUPERSEDE_733 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:CIERRE_CASAS_SUPERSEDE_734 | almacen_logico | Metadato de estado CIERRE_CASAS_SUPERSEDE_734 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:CIERRE_FASE_10 | almacen_logico | Metadato de estado CIERRE_FASE_10 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:CONTEXT_COMPACT_1248 | almacen_logico | Metadato de estado CONTEXT_COMPACT_1248 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:CONTEXT_HOTFIX_1250 | almacen_logico | Metadato de estado CONTEXT_HOTFIX_1250 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:DIVISION_F13_BATERIA_F10 | almacen_logico | Metadato de estado DIVISION_F13_BATERIA_F10 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:DOMINIO_EXTRAER_RAICES | almacen_logico | Metadato de estado DOMINIO_EXTRAER_RAICES | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:DOMINIO_V52_DIAG | almacen_logico | Metadato de estado DOMINIO_V52_DIAG | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:DOMINIO_V52_EVAL | almacen_logico | Metadato de estado DOMINIO_V52_EVAL | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:DOMINIO_V52_RUN | almacen_logico | Metadato de estado DOMINIO_V52_RUN | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:ENDURECIMIENTO_A10_H01 | almacen_logico | Metadato de estado ENDURECIMIENTO_A10_H01 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:ENTREGA_V52 | almacen_logico | Metadato de estado ENTREGA_V52 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:ERRATA_A10_H02 | almacen_logico | Metadato de estado ERRATA_A10_H02 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:ERRATA_A10_H03 | almacen_logico | Metadato de estado ERRATA_A10_H03 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:EVID_VIVA_FASE_10 | almacen_logico | Metadato de estado EVID_VIVA_FASE_10 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F1_INSTR_CAUSA_2 | almacen_logico | Metadato de estado F1_INSTR_CAUSA_2 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F1_INSTR_CAUSA_3 | almacen_logico | Metadato de estado F1_INSTR_CAUSA_3 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F1_INSTR_CAUSA_4 | almacen_logico | Metadato de estado F1_INSTR_CAUSA_4 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F1_INSTR_CAUSA_5 | almacen_logico | Metadato de estado F1_INSTR_CAUSA_5 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F1_INSTR_CAUSA_6 | almacen_logico | Metadato de estado F1_INSTR_CAUSA_6 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F1_INSTR_CAUSA_6_HOTFIX | almacen_logico | Metadato de estado F1_INSTR_CAUSA_6_HOTFIX | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F22C_CS_B_CLAUSURA | almacen_logico | Metadato de estado F22C_CS_B_CLAUSURA | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F22C_EVOLVE_V10 | almacen_logico | Metadato de estado F22C_EVOLVE_V10 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F22C_FIXTURE_P2312 | almacen_logico | Metadato de estado F22C_FIXTURE_P2312 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F22F_NEWE_FIX | almacen_logico | Metadato de estado F22F_NEWE_FIX | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F22G_AUTOGRAFO | almacen_logico | Metadato de estado F22G_AUTOGRAFO | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F22G_PRUEBA_MODULO_NUEVO | almacen_logico | Metadato de estado F22G_PRUEBA_MODULO_NUEVO | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F22I_FIXTURE_P2713 | almacen_logico | Metadato de estado F22I_FIXTURE_P2713 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F22I_HOOK_OBS1 | almacen_logico | Metadato de estado F22I_HOOK_OBS1 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F22I_REPARACION | almacen_logico | Metadato de estado F22I_REPARACION | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F22L_GOBERNANZA_TAREAS | almacen_logico | Metadato de estado F22L_GOBERNANZA_TAREAS | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F22NT01_CIERRE | almacen_logico | Metadato de estado F22NT01_CIERRE | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F22NT01_H2_RESUELTO | almacen_logico | Metadato de estado F22NT01_H2_RESUELTO | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F22QT04R_SYNC | almacen_logico | Metadato de estado F22QT04R_SYNC | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F22QT05_SYNC | almacen_logico | Metadato de estado F22QT05_SYNC | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F22QT06_GATE_PLAN | almacen_logico | Metadato de estado F22QT06_GATE_PLAN | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F22QT07_AUDITORIA | almacen_logico | Metadato de estado F22QT07_AUDITORIA | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F22QT08_LIMPIEZA | almacen_logico | Metadato de estado F22QT08_LIMPIEZA | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F22QT08_REMEDIACION_BOVEDA | almacen_logico | Metadato de estado F22QT08_REMEDIACION_BOVEDA | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F22QT08_REMEDIACION_NEWE | almacen_logico | Metadato de estado F22QT08_REMEDIACION_NEWE | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:F22QT10_LEY_INTEGRIDAD | almacen_logico | Metadato de estado F22QT10_LEY_INTEGRIDAD | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:FASE_12_ENMIENDA | almacen_logico | Metadato de estado FASE_12_ENMIENDA | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:FASE_12_FIXES | almacen_logico | Metadato de estado FASE_12_FIXES | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:FASE_12_T13 | almacen_logico | Metadato de estado FASE_12_T13 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:FASE_13_T02 | almacen_logico | Metadato de estado FASE_13_T02 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:FASE_13_T02B | almacen_logico | Metadato de estado FASE_13_T02B | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:FASE_13_T03 | almacen_logico | Metadato de estado FASE_13_T03 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:FASE_13_T05 | almacen_logico | Metadato de estado FASE_13_T05 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:FASE_13_T06 | almacen_logico | Metadato de estado FASE_13_T06 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:FASE_13_T07 | almacen_logico | Metadato de estado FASE_13_T07 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:FASE_13_T08 | almacen_logico | Metadato de estado FASE_13_T08 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:FASE_15_T01 | almacen_logico | Metadato de estado FASE_15_T01 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:FASE_15_T05 | almacen_logico | Metadato de estado FASE_15_T05 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:FASE_15_T06 | almacen_logico | Metadato de estado FASE_15_T06 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:FASE_15_T07 | almacen_logico | Metadato de estado FASE_15_T07 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:FASE_16_PATTERNS_DESDE | almacen_logico | Metadato de estado FASE_16_PATTERNS_DESDE | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:FUNDACION | almacen_logico | Metadato de estado FUNDACION | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:GLOBAL_STATE_HASH | almacen_logico | Metadato de estado GLOBAL_STATE_HASH | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:HANDOFF_CORRECCION_ABIERTAS | almacen_logico | Metadato de estado HANDOFF_CORRECCION_ABIERTAS | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:HANDOFF_CORRECCION_CERRADO_ORIGINAL | almacen_logico | Metadato de estado HANDOFF_CORRECCION_CERRADO_ORIGINAL | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:HANDOFF_CORRECCION_FECHA | almacen_logico | Metadato de estado HANDOFF_CORRECCION_FECHA | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:HANDOFF_CORRECCION_VALIDATE | almacen_logico | Metadato de estado HANDOFF_CORRECCION_VALIDATE | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:HERENCIA_AGNOSTICA_V11_1 | almacen_logico | Metadato de estado HERENCIA_AGNOSTICA_V11_1 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:HERENCIA_AGNOSTICA_V11_1C | almacen_logico | Metadato de estado HERENCIA_AGNOSTICA_V11_1C | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:JEV_ENDPOINT | almacen_logico | Metadato de estado JEV_ENDPOINT | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:JEV_MODELO | almacen_logico | Metadato de estado JEV_MODELO | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:JEV_PROVEEDOR | almacen_logico | Metadato de estado JEV_PROVEEDOR | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:MEMORIA_GENERACION | almacen_logico | Metadato de estado MEMORIA_GENERACION | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:MEMORIA_ORIGEN_SHA256 | almacen_logico | Metadato de estado MEMORIA_ORIGEN_SHA256 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:MICROTEST_CONTEXTO_V11_2 | almacen_logico | Metadato de estado MICROTEST_CONTEXTO_V11_2 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:MICROTEST_EVIDENCIA_VIVA_V11_2 | almacen_logico | Metadato de estado MICROTEST_EVIDENCIA_VIVA_V11_2 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:MICROTEST_FUNDACION_AGNOSTICA_V11_2 | almacen_logico | Metadato de estado MICROTEST_FUNDACION_AGNOSTICA_V11_2 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:MICROTEST_LINEA_BASE_PUBLICADA_V11_2 | almacen_logico | Metadato de estado MICROTEST_LINEA_BASE_PUBLICADA_V11_2 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:MOTOR_V8_CHECKS_F2 | almacen_logico | Metadato de estado MOTOR_V8_CHECKS_F2 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:N0_BASELINE_JSON | almacen_logico | Metadato de estado N0_BASELINE_JSON | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:N0_BASELINE_SHA256 | almacen_logico | Metadato de estado N0_BASELINE_SHA256 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:NECESIDAD_VIABILIDAD_N-COBERTURA | almacen_logico | Metadato de estado NECESIDAD_VIABILIDAD_N-COBERTURA | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:NECESIDAD_VIABILIDAD_N-CONTRATOS-DOMINIO | almacen_logico | Metadato de estado NECESIDAD_VIABILIDAD_N-CONTRATOS-DOMINIO | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:NECESIDAD_VIABILIDAD_N-EVIDENCIA-FRESCA | almacen_logico | Metadato de estado NECESIDAD_VIABILIDAD_N-EVIDENCIA-FRESCA | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:NECESIDAD_VIABILIDAD_N-IMPACTO | almacen_logico | Metadato de estado NECESIDAD_VIABILIDAD_N-IMPACTO | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:NECESIDAD_VIABILIDAD_N-NEGATIVAS | almacen_logico | Metadato de estado NECESIDAD_VIABILIDAD_N-NEGATIVAS | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:NECESIDAD_VIABILIDAD_N-PUERTOS | almacen_logico | Metadato de estado NECESIDAD_VIABILIDAD_N-PUERTOS | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:NEXT_SESSION_PLAN_SHA | almacen_logico | Metadato de estado NEXT_SESSION_PLAN_SHA | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:PATTERN_FORMAS_DESDE | almacen_logico | Metadato de estado PATTERN_FORMAS_DESDE | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:PATTERN_RECOVERY_1251 | almacen_logico | Metadato de estado PATTERN_RECOVERY_1251 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:PATTERN_REVALIDATION_1258 | almacen_logico | Metadato de estado PATTERN_REVALIDATION_1258 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:PROYECTO_ID | almacen_logico | Metadato de estado PROYECTO_ID | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:REMEDIACION_V2 | almacen_logico | Metadato de estado REMEDIACION_V2 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:REMEDIACION_V4 | almacen_logico | Metadato de estado REMEDIACION_V4 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:REMEDIACION_V6 | almacen_logico | Metadato de estado REMEDIACION_V6 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:RUNNER_COMPAT_1259 | almacen_logico | Metadato de estado RUNNER_COMPAT_1259 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:RUNNER_GOBERNANZA_1246 | almacen_logico | Metadato de estado RUNNER_GOBERNANZA_1246 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:RUNNER_HOTFIX_1247 | almacen_logico | Metadato de estado RUNNER_HOTFIX_1247 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:RUNNER_TREN_VACIO_1260 | almacen_logico | Metadato de estado RUNNER_TREN_VACIO_1260 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:SCHEMA_VERSION | almacen_logico | Metadato de estado SCHEMA_VERSION | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:SKILL_PROYECTO_V17_PROBADA | almacen_logico | Metadato de estado SKILL_PROYECTO_V17_PROBADA | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:SKILL_PROYECTO_V18_HASH | almacen_logico | Metadato de estado SKILL_PROYECTO_V18_HASH | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:SSOT_VERSION | almacen_logico | Metadato de estado SSOT_VERSION | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:TECHO_AMEND | almacen_logico | Metadato de estado TECHO_AMEND | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:TECHO_AMEND_PROXIMO | almacen_logico | Metadato de estado TECHO_AMEND_PROXIMO | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:TX_OWNER | almacen_logico | Metadato de estado TX_OWNER | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:VENTANA_HISTORIA_EXENTA | almacen_logico | Metadato de estado VENTANA_HISTORIA_EXENTA | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:dataset:DATASET_v10 | almacen_logico | Metadato de estado dataset:DATASET_v10 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:dataset:DATASET_v8 | almacen_logico | Metadato de estado dataset:DATASET_v8 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:dataset:DATASET_v9 | almacen_logico | Metadato de estado dataset:DATASET_v9 | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:ocupacion:agente-hq62@fase62:frontend | almacen_logico | Metadato de estado ocupacion:agente-hq62@fase62:frontend | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| ssot_meta:ocupacion:agente-hq62@fase62:motor | almacen_logico | Metadato de estado ocupacion:agente-hq62@fase62:motor | Nodo declarado (ADR-033-REG): clave de ssot_meta; arista deriva del registro de metadatos; sin autoridad semantica. | ADR-033 |
| start.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| style_audit.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| text.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_adapters_gate.py | almacen_logico | CAP:ADAPTADORES_RELOJ | Herramienta externa declarada ante el gate de absorción (capability_declare): Puerta de lectura del registro de adaptadores: valida firmas, negativa de hardcode fuera del registro y negativa de zombie como trabajo. | ADR-HA-1 |
| tgd_amend.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-012 ADR-015 PDR-011 | ADR-010 |
| tgd_amend_ops.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_anchor.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-014 | ADR-014 |
| tgd_apply_change.py | almacen_logico | Módulo del motor (contrato v1 · 25 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-001 de contracts.refs_nivel1. | ADR-001 |
| tgd_audit.py | almacen_logico | Módulo del motor (contrato v1 · 10 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-014 de contracts.refs_nivel1. | ADR-014 |
| tgd_battery.py | almacen_logico | Módulo del motor (contrato v1 · 30 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-010 de contracts.refs_nivel1. | ADR-010 |
| tgd_battery_f10.py | almacen_logico | Módulo del motor (contrato v1 · 9 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-010 de contracts.refs_nivel1. | ADR-010 |
| tgd_battery_f11.py | almacen_logico | Módulo del motor (contrato v1 · 24 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-010 de contracts.refs_nivel1. | ADR-010 |
| tgd_battery_f11b.py | almacen_logico | Módulo del motor (contrato v1 · 15 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-010 de contracts.refs_nivel1. | ADR-010 |
| tgd_battery_f11c.py | almacen_logico | Módulo del motor (contrato v1 · 22 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-010 de contracts.refs_nivel1. | ADR-010 |
| tgd_battery_f11d.py | almacen_logico | Módulo del motor (contrato v1 · 19 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-010 de contracts.refs_nivel1. | ADR-010 |
| tgd_battery_f15.py | almacen_logico | Módulo del motor (contrato v1 · 7 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-026 de contracts.refs_nivel1. | ADR-026 |
| tgd_battery_f16.py | almacen_logico | Módulo del motor (contrato v1 · 12 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-027 de contracts.refs_nivel1. | ADR-027 |
| tgd_battery_f8.py | almacen_logico | Módulo del motor (contrato v1 · 17 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-012 de contracts.refs_nivel1. | ADR-012 |
| tgd_battery_f9.py | almacen_logico | Módulo del motor (contrato v1 · 5 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-010 de contracts.refs_nivel1. | ADR-010 |
| tgd_battery_parallel.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_broker.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-011 ADR-012 ADR-015 | ADR-010 |
| tgd_cache.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_canon.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_capability_check.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-074 | ADR-074 |
| tgd_capability_registry.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-074 | ADR-074 |
| tgd_check_54.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-027 ADR-042 ADR-053 ADR-068 ADR-069 | ADR-027 |
| tgd_checkpoint_anchors.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_checkpoint_integration.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_checkpoint_legacy.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_checkpoints.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-015 ADR-024 | ADR-015 |
| tgd_checks_v2.py | almacen_logico | Módulo del motor (contrato v1 · 21 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-004 de contracts.refs_nivel1. | ADR-004 |
| tgd_ciclo.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-125 | ADR-125 |
| tgd_ciclo_runner.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_cierre.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_cobertura.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_common.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-001 ADR-003 ADR-010 ADR-012 ADR-015 | ADR-001 |
| tgd_connections_check.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-039 | ADR-010 |
| tgd_connections_index.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-039 | ADR-010 |
| tgd_context_judge.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-051 PDR-002 PDR-009 | ADR-051 |
| tgd_contract_scan.py | almacen_logico | contract-scan | Herramienta del motor declarada como entidad (precedente ADR-012 -autoriza-> tgd_validate.py, H06): el Contract-First que ancla los contratos AST de cada archivo del motor. Madurado por la herencia agnóstica v11.1: sincronizar() cierra su changeset con el juez (changeset_outcome, NEW-06) y retira por event sourcing los contratos de archivos retirados del motor. | ADR-003 |
| tgd_cycle_audit.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_dataset_health.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_debt_governance.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-015 ADR-050 | ADR-015 |
| tgd_delivery.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_deps.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-031 ADR-033 ADR-037 | ADR-031 |
| tgd_diagnostic_check.py | almacen_logico | checks_diagnosticos_c07 | Herramienta externa declarada ante el gate de absorción (capability_declare): checks 45/46/47: práctica→gate de C07 — DIAGNOSTIC_VERIFIED, FIX_REPORTED, HIJO-VERIFICADO (límite F13 de tgd_validate.py) | ADR-043 |
| tgd_diagram_gate.py | almacen_logico | CAP:DIAGRAM_DESIGN | Herramienta externa declarada ante el gate de absorción (capability_declare): Puerta supply-chain del subconjunto de Diagram Design: commit fijado, sha por archivo, sin red ni sombras en el código absorbido. | ADR-HA-2 |
| tgd_dict_check.py | almacen_logico | Módulo del motor (contrato v1 · 3 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-010 de contracts.refs_nivel1. | ADR-010 |
| tgd_doc_status.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_encoding_check.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_epistemic_status.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_estado.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_evolve.py | almacen_logico | Módulo del motor (contrato v1 · 5 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-016 de contracts.refs_nivel1. | ADR-016 |
| tgd_exceptions.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_faro.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_ficticio.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-033 | ADR-033 |
| tgd_frontend_check | almacen_logico | Checker local tools/check.mjs | Mide puertos, read-only, placeholders, dependencias y negativa de supply-chain; escribe CHECK.json. | ADR-FRONTEND-233 |
| tgd_frontend_gateway | almacen_logico | Gateway read-only Node 24 (node:sqlite) | API local readOnly+query_only; SSE; solo GET/HEAD; propuestas escriben fuera del SSoT. | ADR-FRONTEND-233 |
| tgd_frontend_graph | almacen_logico | Motor de grafo 2D/3D nativo (Canvas) | Force-directed con rejilla espacial, clusters, LOD y degradaciÃ³n por fps; sin librerÃ­as externas. | ADR-FRONTEND-233 |
| tgd_frontend_harness | almacen_logico | Detector de harness y adaptadores CLI | Detecta IDE/harness por entorno, procesos y configs; distingue instalado de usado; cli-anything sin MCP. | ADR-FRONTEND-233 |
| tgd_frontend_intake | almacen_logico | Intake determinista documentoâ†’reglas | Extrae reglas citadas, entidades y gaps M0â€“M4; suficiencia medida; no escribe el SSoT. | ADR-FRONTEND-233 |
| tgd_frontend_ports | almacen_logico | DeclaraciÃ³n de puertos 7431/7433/7432/7434 | ports.json + comprobaciÃ³n de colisiÃ³n antes de abrir; bind 127.0.0.1. | ADR-FRONTEND-233 |
| tgd_frontend_registry | almacen_logico | Registro aditivo y supply-chain | Censo instalado-vs-usado; propuestas con contrato+negativa+ADR; rechazo de dependencia ciega. | ADR-FRONTEND-233 |
| tgd_frontend_ui | almacen_logico | Atlas de gobierno (HTML/CSS/ESM) | Superficie de auditorÃ­a sin bundler ni framework; vistas Atlas, Flujo, Intake, Registro, AuditorÃ­a y Harness. | ADR-FRONTEND-233 |
| tgd_gate_classification.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_gate_double.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_generate_estado.py | almacen_logico | generate-estado | Generador determinista de la documentación de estado epistémico por capacidad (5 clases cerradas, anclas GSH/firma/changeset máximo, digest por sección, --verificar FRESCO/STALE). Lectura renderizada de la base y del manifiesto vigente; no escribe en la base (no es publicación). | ADR-028 |
| tgd_generate_project_docs.py | almacen_logico | generate-project-docs | Herramienta del motor declarada como entidad (precedente ADR-012 -autoriza-> tgd_validate.py, H06): el generador de expedientes de proyecto — documentación de dominio (PROYECTO_*.md + VERIFICACION_*.md) como función pura del SSoT para CUALQUIER decisión (--decision <ID>): dominio descubierto por tablas, determinismo render doble, cotejo SQL exacto. Herencia agnóstica v11.1 absorbida del demostrador comercial. | ADR-010 |
| tgd_generate_views.py | almacen_logico | Módulo del motor (contrato v1 · 13 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-001 de contracts.refs_nivel1. | ADR-001 |
| tgd_go_extract.py | almacen_logico | CAP:EXTRACTOR_GO_STDLIB | Herramienta externa declarada ante el gate de absorción (capability_declare): Extractor estructural Go stdlib canary: items/imports + hash de superficie por archivo (sintetico 9/9, fixtures reales 16/17 vs grep); sin activacion de ancla de dominio aun. | ADR-HQ-GO-EXTRACTOR |
| tgd_graph.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-033 | ADR-033 |
| tgd_init.py | almacen_logico | Módulo del motor (contrato v1 · 1 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-001 de contracts.refs_nivel1. | ADR-001 |
| tgd_instrument_check.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-007 ADR-023 PDR-011 | ADR-007 |
| tgd_instrument_write.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-007 ADR-023 ADR-031 | ADR-007 |
| tgd_jev_api.py | almacen_logico | jev-v2-api | Herramienta externa declarada ante el gate de absorción (capability_declare): Agente real de enrutamiento por inferencia externa con contexto RAG (API de Decisiones TypeSafe JEV 1.14; mock local en batería: cero tokens) | ADR-021 |
| tgd_jev_auto.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_jev_gate.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_js_extract.py | almacen_logico | CAP:EXTRACTOR_JS_STDLIB | Herramienta externa declarada ante el gate de absorción (capability_declare): Extractor estructural JS stdlib canary: items/imports/rutas /api/ + hash de superficie por archivo (sintetico exacto, real 50 archivos/3025 items); sin activacion de ancla JS aun. | ADR-HQ-JS-EXTRACTOR |
| tgd_json_out.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-077 | ADR-077 |
| tgd_logref.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_manifest.py | almacen_logico | Módulo del motor (contrato v1 · 3 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-002 de contracts.refs_nivel1. | ADR-002 |
| tgd_memory.py | almacen_logico | Módulo del motor (contrato v1 · 11 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-017 de contracts.refs_nivel1. | ADR-017 |
| tgd_memory_compiler.py | almacen_logico | Módulo del motor (contrato v1 · 5 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-017 de contracts.refs_nivel1. | ADR-017 |
| tgd_merkle.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_microtest_f11.py | almacen_logico | microtest-f11 | Herramienta externa declarada ante el gate de absorción (capability_declare): Prueba de 5 minutos del núcleo: sandbox desechable, ataques E1-E6, happy path del bóker, GSH pre/post, scoreboard JSON (plan maestro §5) | ADR-010 |
| tgd_n6.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-027 | ADR-027 |
| tgd_obs.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-033 ADR-037 ADR-038 | ADR-010 |
| tgd_orchestrator.py | almacen_logico | Módulo del motor (contrato v1 · 9 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-015 de contracts.refs_nivel1. Orquestador del cierre canónico de fase (F22-Q-T12 FASE 1, Opción B). | ADR-015 |
| tgd_package.py | almacen_logico | Módulo del motor (contrato v1 · 4 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-010 de contracts.refs_nivel1. | ADR-010 |
| tgd_panel_check.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_pattern_arbiter.py | almacen_logico | Módulo del motor (contrato v1 · 24 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-027 de contracts.refs_nivel1. | ADR-027 |
| tgd_persistence_adapter.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-011 ADR-053 PDR-008 | ADR-011 |
| tgd_preflight.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 | ADR-010 |
| tgd_proceso.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_restore.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-038 | ADR-010 |
| tgd_roles.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-021 ADR-051 PDR-002 | ADR-021 |
| tgd_rust_extract.py | almacen_logico | CAP:EXTRACTOR_RUST_STDLIB | Herramienta externa declarada ante el gate de absorción (capability_declare): Extractor estructural Rust stdlib canary: items/use/mod + hash de superficie por archivo (sintetico 13/13, real itoa 15/15, cargo check rc=0); sin activacion de ancla .rs aun. | ADR-HQ-RUST-EXTRACTOR |
| tgd_sandbox.py | almacen_logico | Sandbox² nativo | Herramienta externa declarada ante el gate de absorción (capability_declare): certificación A==B de specs de riesgo antes de la puerta (promoción del prototipo F14, ADR-026 §1) | ADR-026 |
| tgd_sanitize.py | almacen_logico | Módulo del motor (contrato v1 · 4 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-010 de contracts.refs_nivel1. | ADR-010 |
| tgd_schema_compat.py | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-045 | ADR-045 |
| tgd_seed_data.py | almacen_logico | Módulo del motor (contrato v1 · 1 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-000 de contracts.refs_nivel1. | ADR-000 |
| tgd_spec_gob.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-078 | ADR-078 |
| tgd_startup_stabilizer.py | almacen_logico | CAP:ESTABILIZADOR_ARRANQUE | Herramienta externa declarada ante el gate de absorción (capability_declare): Comprueba handoff y presupuesto de contexto; alerta y desaparece al corregir. Sin escritura ni red. | ADR-HI-1 |
| tgd_sustrato_adapter.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-011 ADR-053 PDR-008 | ADR-011 |
| tgd_taller_write:retirado:1995 | almacen_logico | Store de escrituras gobernadas (retirada) | Baseline y correcciones file:<ruta> con sha y changeset. · RETIRO: Declaración duplicada: el almacén vivo se declaró por store_insert en #1988; la entidad de #1994 hacía invisible al nodo para DFD-2 | ADR-HQ-CHECK |
| tgd_taller_write_check.py | almacen_logico | CAP:TALLER_WRITE_GOVERNED | Herramienta externa declarada ante el gate de absorción (capability_declare): Caza de deltas de archivos en 10_Frontend sin changeset; bloquea el cierre. | ADR-HQ-CHECK |
| tgd_taller_write_gate.py | almacen_logico | CAP:TALLER_WRITE_GOVERNED | Herramienta externa declarada ante el gate de absorción (capability_declare): Check interno que caza deltas de 10_Frontend sin changeset y bloquea el cierre. | ADR-HQ-CHECK |
| tgd_tasks_check.py | almacen_logico | tgd_tasks_check.py | Check TASKS de gobernanza (F22-L): reglas i-iii + horizonte p1 | ADR-039 |
| tgd_telemetry.py | almacen_logico | Módulo del motor (contrato v1 · 22 exports) | Nodo de cobertura ADR-032: artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); ref documental ADR-015 de contracts.refs_nivel1. | ADR-015 |
| tgd_testsel.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-016 ADR-026 PDR-003 | ADR-016 |
| tgd_trabajo.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_trigger_engine.py | almacen_logico | Herramienta de auditoría del taller (anclada F4) | Nodo de cobertura del ancla F4 (ADR-053): motor de triggers adversariales con journal anti-cascada (FASE 3, dictamen c.1-c.5); vive en 06_Herramientas_Auditor, fuera del core; ahora bajo firma del manifiesto (HERRAMIENTAS_ANCLA_ROTA) | ADR-053 |
| tgd_validate.py | almacen_logico | Validador forense (P6.1) | Artefacto lógico: el script del juez. Declarado como entidad para que la arista ADR-012 -autoriza-> tgd_validate.py tenga extremo declarado (H06): la edición del validador exige enmienda previa desde ADR-012 | ADR-012 |
| tgd_verif_reg.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-112 | ADR-112 |
| tgd_view_progreso.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-027 ADR-070 | ADR-010 |
| timeline.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| ui.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| upload_negative.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| vistas | almacen_logico | Vistas publicadas | Artefacto lógico: los documentos generados (tríada, mermaid, README) publicados en 03_Documentacion_Vistas; su registro con sha256 vive en la tabla views. Declarado como entidad para que las aristas del grafo que lo citan (ADR-010 autoriza, D1 afecta, flows afecta) tengan extremo declarado (H06) | ADR-010 |
| zip.mjs | almacen_logico | M?dulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de c?digo contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |

## Deudas declaradas (PDR-007)

| Id | Hallazgo | Categoría | Motivo | Fecha | Plazo | Estado |
|---|---|---|---|---|---|---|
| AUDIT-HASH-ENC | TEST-P1B-581 y TEST-P1D-586 declaran los hashes de los logs del momento (f60643ed/d84b4e1f); los logs actuales son 42ef6c56/c3a2c1fd por las conversiones/restauraciones UTF-16<->UTF-8 de los proofs | evidencia_anclada | Cierre: recuperar los bytes exactos de los logs del finding o decision del Propietario sobre la evidencia de encoding; prohibido reescribir el salida_hash | cerrada por ADR-CIERRE-AUDITHASH-1218: TECHO-HASH-ENC-P1B/P1D cerradas cubren f60643eb y d84b4e1f; verificar VERDE, shas intactos y negativo con sha mutado. | 2026-11-18 | 2026-11-27 | cerrada |
| AUDIT-HASH-F84S2 | el hallazgo CS499 declara salida_hash 248643cd… para BATTERY_F84S2_EXTRACTORES.log, pero las 100+ copias (viva, _descartes, sandbox) dan 574fd8d2… (931 B); el archivo original del #499 no aparece | evidencia_anclada | Cierre: recuperar el archivo con sha 248643cd… (evidencia historica) o decision del Propietario sobre el hash historico; prohibido reescribir el salida_hash. Mientras, tgd_audit --verificar sigue ROJO por ese hash. | cerrada por ADR-CIERRE-AUDITHASH-1218: TECHO-HASH-F84S2 cerrada cubre 248643cd; verificar VERDE, sha intacto y negativo con sha mutado. | 2026-11-18 | 2026-11-27 | cerrada |
| AUDIT-HASH-HISTORICO | TEST-F22-Q-V8.5-A1A10 y HALLAZGO-F22-Q-V8.5-ADVERSARIAL-INERCIAL declaran hashes de evidencia que cambio despues del finding | evidencia_anclada | Cierre: recuperar los archivos originales o decision del Propietario sobre la evidencia historica; sin reescribir salida_hash | #610: consolidada en DEUDA-H18 (3 instancias: A1A10, ADVERSARIAL-INERCIAL, PATTERN-ESTRUCTURAL); remedio de clase: snapshot congelado en la cita; sin reescribir salida_hash. | 2026-11-18 | 2026-12-15 | cerrada |
| AUDIT-HASH-MAPA-B | TEST-MAPB-589 declaro el hash 36efceaa de estado/MAPA_B.json; las actualizaciones del mapa (#607 y O0) cambiaron el archivo | evidencia_anclada | Cierre: recuperar los bytes del MAPA_B del #589 o decision del Propietario; el mapa vigente es MAPA_AB_608; sin reescribir salida_hash | #610: consolidada en DEUDA-H18 (1 instancia: MAPA_B cambio por las actualizaciones legitimas del mapa #607/O0); remedio de clase: snapshot congelado en la cita; sin reescribir salida_hash. | 2026-11-18 | 2026-12-15 | cerrada |
| AUDIT-LOGREF-183 | 183 hallazgos con comando de archivo y sin log_ref en antes: 168 con archivo disponible, 15 prosa/ausencia (de 446 hallazgos; 81 con log) | evidencia_anclada | Cierre: por finding, anadir log_ref citable o declarar prosa/ausencia con ventana; artefacto estado/AUDIT_LOGREF_621.json; prohibido reescribir salida_hash | cerrada por ADR-REAUDITORIA-1193: 170 v?lidas, 0 inv?lidas, 0 ausentes, 13 prosa declarada. | 2026-11-19 | 2026-11-27 | cerrada |
| B3-ARTICULADO | B3 (articulado de leyes / denominador 'O-C pendiente') no tenia fila propia; solo el criterio DENOMINADOR_COMPLETO y deudas dispersas | reservado | RESERVADO: el articulado lo decide el Propietario; mientras no se invoca B3 como cierre | cerrada por ADR-CIERRE-B3-148: techo de trazabilidad vigente y 2 archivos reales. | 2026-11-17 | 2026-12-31 | cerrada |
| BATERIA-COPY-ZIP | la copia de batería no llevaba el ZIP que la fila declara: #1032 copió solo v6; 106A 94/97 con la fila v7 | inconsistencia_bateria | prevención: tgd_battery._copia copia todos los TGD_Audit_Package_*.zip; si falta el declarado, OBS-1 sigue fail-closed | cerrada por ADR-CIERRE-DEUDAS-1135: _copia copia TGD_Audit_Package_*.zip; PROOF_106_BAT2.log. | 2026-11-24 | 2026-11-25 | cerrada |
| C5-F16-SIN-EJECUTAR | plan C: C3 implementado (check 38 verde) con cobertura 216/635 formas; C4 cumple (0 columnas temporales); C5 NO cerrada: 9 criterios F16 sin EJECUTADO (RULES-EXEC, FOUNDERS, PROC-ARBITER, NO-FARM, BUDGET, METRIC, HELP-PATTERN, CONFORMANCE, ARBITER) | ley_motor | Cierre: ejecutar los 9 criterios con contraejemplo o exencion con ventana; la autoria/ventana por forma es RESERVADA | O2: 2 de 9 registrados con prueba existente (F16-PROC-ARBITER por P29/P30; F16-NO-FARM por P32) contra el log de la bateria sha 062adb2b…; quedan 7: RULES-EXEC (semantic_rules ejecutables por op), FOUNDERS (referencias/evidencia de fundadores), BUDGET (holgura medida contra techo), METRIC (iteraciones_hasta_primer_commit), HELP-PATTERN (ayuda pedagogica por patron), CONFORMANCE (bateria de formas), ARBITER (validacion contra el codigo). | O2: F16-CONFORMANCE registrado EJECUTADO (check 38 + P31/P32 + gate #597). Quedan 5 gaps con su condicion: ARBITER (aislar el motivo textual del rechazo), RULES-EXEC (36 operation sin forma/regla; autoria RESERVADA), BUDGET (test que mida modulos tocados vs 53248 y cite el precedente de division), FOUNDERS (sha del log de origen por ref), METRIC (archivo de iteraciones_hasta_primer_commit), HELP-PATTERN (cotejo con/sin patrones y seccion patrones_pre). | CORRECCION (E): son 6 gaps, no 5. EJECUTADO: F16-CONFORMANCE, F16-PROC-ARBITER, F16-NO-FARM. Gaps: ARBITER (motivo textual), RULES-EXEC (36 operation sin forma; autoria RESERVADA), BUDGET (test vs 53248 + precedente), FOUNDERS (sha del log de origen), METRIC (archivo de iteraciones), HELP-PATTERN (cotejo con/sin patrones). | cerrada por ADR-CIERRE-DEUDAS-1135: 9/9 criterios F16 EJECUTADO; PROOF_719_F12_F16.log. | 2026-11-17 | 2026-11-25 | cerrada |
| CAP-02-VACUO | 0 de 23 capacidades COMPLETA (15 SIN_JUEZ, 5 PARCIAL, 2 DUPLICADA, 1 DECLARADA): el lado VERDE de CAP-02 (COMPLETA exige >=1 EJECUTADO) es vacuo | cobertura | Cierre: llevar >=1 capacidad a COMPLETA con criterio EJECUTADO o exencion declarada con ventana; mientras CAP-02 declara 0/23 COMPLETA, no 'todas conformes' | CIERRE MEDIDO (C): C11 COMPLETA con 4 criterios EJECUTADO; CAP-02 pasa de 0/23 a 1/23 COMPLETA y el check declara el conteo. La poblacion del lado VERDE ya no es vacia. | 2026-11-17 | 2026-11-30 | cerrada |
| CAPACIDADES_COMPLETA_SIN_N_N | 4 capacidades declaradas COMPLETA sin sus criterios N/N | deuda | {"medicion": "9/23 estado COMPLETA vs 5/23 N/N", "offenders": {"C03": "7/12", "C11": "4/22", "C12": "3/5", "C19": "11/18"}, "condicion": "N/N o re-apertura por ADR-154 con evidencia; no amnistía", "precedente": "auto-auditoria: estado completo con cobertura mínima leído como total", "ventana": "2026-11-19 · ciclo 25"} | C03 cerrada N/N 12/12 (#651); quedan C11 4/22, C12 3/5, C19 11/18 | C10 cerrada N/N 4/4 (#652); quedan C11 4/22, C12 3/5, C19 11/18 | C12 N/N 5/5 con 2 techos (#653); quedan C11 4/22, C19 11/18 | C19 17/18 (#654): MT-CONTEXTO pendiente (microtest parcial); el próximo ciclo lo repara | C19 17/18 (MT deuda); C23 6/7 (A1 289!=316); próxima C21 0/3 | C22 N/N 13/13 (#656); quedan C11 6/22, C19 17/18; C06 6/7 (A1) | cerrada por ADR-REAUDITORIA-1193: capacidades activas N/N 1.0 y faro publicable. | 2026-11-19 | 2026-11-27 | cerrada |
| CONSTRUCTOR-NID-ABORTO | 13 de 281 tareas apuntan a changesets abortados (467/474/480/482/510/553): el constructor calcula el nid antes del aborto | cadena_estado | regla: construir la spec DESPUES del rollback y verificar el ancla contra el changeset aplicado; cierre: negativa spec abortada -> 0 tareas nuevas con ese id | AMPLIACION O2a (medida): no solo el aborto consume id; el --pre --confirmar-consulta tambien (P24.7: OA-P24.7 anclo 585 y el changeset real fue 586; GATE-PLAN lo nombro). Regla: construir la spec DESPUES de todo paso que consuma id (rollback, --pre, telemetria) y verificar el ancla contra el changeset aplicado. Negativa: construir antes del --pre deja GATE-PLAN (pre-#586); construir despues lo cierra (post-#586 95/95). Censo: 13 de 298 tareas anclan abortados (467/474/480/482/510/553). | CIERRE MEDIDO (O3): 13/13 tareas re-ancladas a los aplicados reales (468/476/477/481/486/516/554); 0 tareas con changeset_id abortado. Negativa: construir antes del --pre deja GATE-PLAN (pre-#586) y después lo cierra (post-#586 95/95). El call-site f10 quedó corregido en #586. | ADR-TASK-LINKS-1241: recurrencia reparada con registry append-only; tareas originales conservadas y enlaces efectivos aplicados. | 2026-11-16 | 2026-11-18 | cerrada |
| DEBT-PLAZO-NO-ACTUALIZABLE | la op debt_update solo escribe estado y motivo (en la puerta); la columna plazo no es actualizable: 11 deudas abiertas tienen plazo NULL y el mapa no puede completarlo | instrumento | Cierre: extender debt_update (o un op debt_window) para escribir plazo con validacion y negativa (plazo invalido -> aborta), sandbox2. Mientras: la condicion/ventana se declara en motivo y el mapa marca las 11 con plazo propuesto. | CIERRE MEDIDO (O2): la op escribe plazo con validacion (no vacio, <=60, sin saltos, ISO valida si aplica; si no, DEBT_PLAZO_INVALIDO). Los 11 plazos NULL del mapa quedan escritos. Negativa: vacio/2026-13-99/>60 abortan. | 2026-11-17 | 2026-11-25 | cerrada |
| DEFECTO-ENCODING-F16 | tgd_battery_f16.py tiene mojibake en descripciones/comentarios (Ã³/â€) por un Set-Content de PowerShell; la logica y 6/6 pasan | calidad | Cierre: restaurar las cadenas desde el historial/evidencia y verificar 6/6; no reescribir la logica; ventana 2026-12-15 | cerrada por ADR-F16-UTF8-1194: 0 mojibake y P29-P34 6/6. | 2026-11-19 | 2026-11-27 | cerrada |
| DEFECTO-INTEGRIDAD-316 | el validate imprime post-umbral #289 y #319; CRIT-083-3 exige #316 (ADR-050); la constante y la salida no coinciden | calidad | Cierre: itemizar el umbral de INTEGRIDAD-DECISION por check y corregir la salida o la constante con ADR; prohibido cambiar la constante solo para pasar el criterio | cerrada por ADR-CIERRE-DEUDAS-1135: CRIT-083-3 EJECUTADO y salida post-umbral #316; PROOF_659_A1.log. | 2026-11-19 | 2026-11-25 | cerrada |
| DEUDA-732-C70 | CRIT-070-2 | continuidad_snapshot | ESTADO_PROGRESO.json quedó en F22-Q-V8.5 (GSH c585cabe) mientras el vivo es 83d3cc42; el snapshot viaja en el paquete pero no se regenera al cierre. Este ciclo lo regenera; la automatización en F5 es condición para declarar CRIT-070-2 EJECUTADO. Ventana: 2026-11-28. #733: F5 regenera la vista; snapshot verificado en el paquete; CRIT-070-2 EJECUTADO | 2026-11-21 | 2026-11-21 | cerrada |
| DEUDA-732-DU | DEBT_UNSIGNED | esquema_deudas | El esquema debts no tiene columnas dueño ni firma (solo id, hallazgo, categoria, motivo, fecha, plazo, estado); 4 deudas cerradas no tienen plazo y las 44 abiertas sí. No se rellenan campos para aprobar. Ventana: 2026-12-05. Precedente: PDR-007, ADR-012. | reconciliado por ADR-DEUDA-732-1225: schema real 7 columnas, sin due?o/firma; 24 deudas abiertas; DEBT_UNSIGNED figura EJECUTADO pero no existe check can?nico. RESERVADA: requiere decisi?n firmada del Propietario sobre sem?ntica y tratamiento hist?rico; no se cierra ni se rellena evidencia ficticia. | ADR-DEBT-SIGNED-1236: schema v13, due?o y sello de estado, backfill Propietario sin fingir autor?a, check DEBT-UNSIGNED y prueba PROOF_732_DEBT_SIGNED_1236.log. | 2026-11-21 | 2026-12-05 | cerrada |
| DEUDA-732-DW | DOUBLE_WRITE | escritor_multiple | D2 (P2 y P2.3), D6 (P6, P8 y P6.3) y D9 (P2.3 y E2) tienen 2+ flujos activos al mismo almacén. H08 pasa porque cada escritor real está declarado, pero DOUBLE_WRITE exige escritor único: la reparación requiere partir el almacén o declarar exclusividad por atributo/nivel. Ventana: 2026-12-05. Precedente: ADR-007, H08. #737: 0 almacenes con >1 escritor activo; DOUBLE_WRITE EJECUTADO | 2026-11-21 | 2026-11-22 | cerrada |
| DEUDA-A10-H02 | A10-H02 (Auditor 10): la sección valores_externos del FIX_REPORT_PHASE_9.json cita los 4 valores externos PRE-changeset #105 en vez de los re-publicados | errata_documental | El FIX_REPORT_PHASE_9.json (canal del handoff, FUERA del zip del taller — desviación D10-01: el archivo no viaja en el paquete ni fue recibido) quedó citando GSH 66c0b568…, HMAC b28b3b51…, zip 23ae7040… (1323258 bytes) y núcleo 9742c6fc…, la línea base PRE-#105, en vez de los vigentes cbf98b3c…, d052c392…, 7a73f636… (1332580 bytes) y 942b7661…. Los valores correctos están publicados en VALORES_EXTERNOS_FASE_9.txt (canal separado); el riesgo residual es un cotejo contra el FIX_REPORT (no contra el canal) que reporte un falso no-coincide. Errata declarada por la puerta: meta ERRATA_A10_H02 (ssot_meta, firmada por el manifiesto) + FIX_REPORT_PHASE_10.json §errata_a10_h02 + VALORES_EXTERNOS_FASE_10.txt. Severidad BAJA (cosmetética documental, hallazgo del Auditor 10). Cierre fase 10: errata declarada por la puerta (cs#107, meta ERRATA_A10_H02 firmada) y publicada en FIX_REPORT_PHASE_10.json §errata_a10_h02, que viaja en el zip del taller v10 y en la entrega por canal separado (desviación D10-01 cerrada). | 2026-11-04 | — | cerrada |
| DEUDA-A10-H03 | A10-H03 (Auditor 10): la prosa del paquete declara «189 archivos» y el zip del taller v9 contiene 190 (3893171 bytes sin comprimir) | errata_documental | Conteo desfasado en la prosa de entregables del canal externo (FIX_REPORT de fase 9 y VALORES_EXTERNOS): declaraba 189 archivos cuando el zip v9 contiene 190 (un archivo de log añadido en la re-publicación del changeset #105 sin actualizar la prosa, según evidencia del Auditor 10). El sha256 del zip (7a73f636…) ancla el contenido real, así que no hay manipulación — solo prosa desfasada. Corrección en la publicación de fase 10: el conteo lo calcula el motor (MANIFEST.json del paquete, campo archivos) y el conteo real del zip v10 se declara en VALORES_EXTERNOS_FASE_10.txt (canal separado) y FIX_REPORT_PHASE_10.json §errata_a10_h03. Severidad BAJA (cosmetética, hallazgo del Auditor 10). Cierre fase 10: regla declarada por la puerta (cs#109): el conteo lo calcula el MOTOR (MANIFEST.json campo archivos); la publicación v10 mide el conteo real del zip con unzip -l y lo declara en VALORES_EXTERNOS_FASE_10.txt (canal separado) — sin números a mano (ADR-002). | 2026-11-04 | — | cerrada |
| DEUDA-A12-N01 | A12-N01 (Auditor 12): preparar_schema_v3/v4 pisoteaban SCHEMA_VERSION hacia abajo en cada abrir_tx (5→3→4); el canal externo v11.2 declaraba SCHEMA_VERSION=5 sobre bytes que traen '4' (AT-13: downgrade vivo demostrado). Ningún check del juez lo detectaba. | cadena_estado | Cerrada en el motor por los fixes de fase 12 (anclaje monótono de versión en v3/v4/v5/v6); falta el check nuevo SCHEMA_VERSION_MONOTONA (verificación 36) por enmienda. · Cierre de fase 13 (Diseñador 13, changeset #163): check 36 SCHEMA_VERSION_MONOTONA implementado en el módulo del validador (46876 B, bajo 48000: sin necesidad del techo 52 KiB ni de mover helpers); AT-13 re-run sobre copia con veredicto REPRODUCIDO (log de la fase 13 AT-13 re-run); aserciones de batería actualizadas a 36/36 por esta enmienda (REGLA 2 del plan). | 2026-11-05 | fase 12 (Diseñador 12) | cerrada |
| DEUDA-A12-N02 | A12-N02 (Auditor 12): jev_evaluations declarado 'régimen TABLAS_DIARIO, guard total' por la migración v5c (#123) pero nunca añadido a TABLAS_DIARIO: 0 disparadores, INSERT/UPDATE crudo sin traza. AT-16c: mutación silenciosa de un veredicto JEV pasa validate VERDE 35/35. | escritura_gobernada | Cerrada por fase 12: jev_evaluations entra a TABLAS_DIARIO (guard total NEW-01 converge sus disparadores). · Cierre de fase 13 (Diseñador 13, changeset #161): guard total verificado en vivo sobre v13 — 87 disparadores sobre 29 tablas (12 diarios: jev_evaluations incluido desde #156); re-run de AT-16: INSERT y UPDATE crudo sobre el diario de JEV BLOQUEADOS por el guard de sesión del motor, validate VERDE 35/35 tras el intento (log fase13/AT-16_rerun_v13.log). | 2026-11-05 | fase 12 (Diseñador 12) | cerrada |
| DEUDA-A12-N03 | A12-N03 (Auditor 12): EVID_VIVAS solo excluía por componente de DIRECTORIO; las entradas por nombre de archivo (preflight_rejected.jsonl, microtest_scoreboard.json, log_microtest_onboordeado.txt) quedaban ANCLADAS contra su declaración de evidencia viva — re-corre el comprador el caso onboardeado documentado y NEW-02 cae (AT-18: 34/35). | desincronizacion_publicaciones | Cerrada por fase 12: _hash_evidencia_estable excluye también por nombre de archivo; requiere re-publicación del manifiesto. · Cierre de fase 13 (Diseñador 13, changeset #161): EVID_VIVAS excluye por directorio Y por nombre (enmienda #155); re-run de AT-18 sobre v13: re-corrida del caso onboordeado (test descubierto por glob, cero literales de nombre) → ok:true VERDE 35/35, manifiesto sin ruptura (log fase13/AT-18_rerun_v13.log). | 2026-11-05 | fase 12 (Diseñador 12) | cerrada |
| DEUDA-A13-C01 | A13-C01 (Auditor 13): holgura de 12 B en el módulo de checks del juez (47988/48000 B) | techo_f13 | RESUELTA COMO TECHO POR ADR-023 (decisión del Propietario): el límite sube a 53248 B (52 KiB) con nota en el motivo del changeset que lo use. El check 36 (P6) queda autorizado sin mover helpers primero; el archivo debe declarar en el motivo por qué supera 48000 B si lo hace. Este registro actualiza el estado de la deuda a la luz del ADR. | 2026-11-06 | cerrada como techo por ADR-023 (fase 13) | cerrada |
| DEUDA-A13-N03 | A13-N03 (Auditor 13): el validador JSON citado por el FIX_REPORT 12 no viajaba en el paquete | reproducibilidad_prevuelo | Cierre en P5 de este mismo plan: el validador JSON v2 (25/25 selftest, del handoff del Auditor 13) se incorpora al paquete por la puerta con la regla de canal externo (todo JSON publicado pasa el validador). Registrada aquí para que el registro de deudas la refleje desde fase 13. · Cierre de fase 13 (Diseñador 13, changeset #162): el validador JSON v2 del Auditor 13 viaja EN el paquete (06_Herramientas_Auditor/validar_json_v2.py) — selftest 25/25 VERDE re-verificado sobre v13 (log fase13/validar_json_v2_selftest_v13.log) y regla de canal externo activa: todo JSON publicado pasa el validador (specs de fase 13: 5/5 valido:true; FIX_REPORT_PHASE_13.json del Auditor 13: valido:true). | 2026-11-06 | fase 13 (Diseñador 13) — P5 | cerrada |
| DEUDA-A13-N04 | A13-N04 (Auditor 13): diario de auditoría nativo no implementado — diseño validado 4/5 | diario_auditoria | Ataque que la demuestra: SELECT count(*) FROM sqlite_master WHERE name='audit_findings' → 0 (antes de este changeset). Este changeset #159 la cierra: DDL V7 EAGER + módulo tgd-audit + TABLAS_DIARIO+3 + contract_sync. Cierre verificado por criterios medibles 1-6 de PLAN_MAESTRO P2. La apertura y el cierre viajan en la MISMA spec para que la deuda exista en el registro con su ataque antes de constatarse cerrada (la cadena de cambiosets es la evidencia). | 2026-11-06 | fase 13 (Diseñador 13) — changeset #159 | cerrada |
| DEUDA-A13-N05 | A13-N05 (Auditor 13): hallazgo con hash falso no detectable (CR6: hash ffff… no cotejado por sistema alguno) | evidencia_anclada | Se cierra CON A13-N04 (changeset #159): el diario audit_findings persiste salida_hash por hallazgo y tgd-audit --verificar coteja cada hash contra el archivo de evidencia referenciado — el hash falso pasa a ser detectable por query. Primera prueba viva: la sesión de fase 13 (P4) registra ≥3 hallazgos REPRODUCIDO con hash cotejado contra archivo. | 2026-11-06 | fase 13 (Diseñador 13) — con el changeset #159 | cerrada |
| DEUDA-A13-N06 | A13-N06 (Auditor 13): hueco forense histórico 1-155 (157 changesets vs 2 specs en diario) | hueco_forense | Techo declarable, no deuda cerrable: reinsertar las specs históricas 1-155 sería reconstrucción (fabricar evidencia), no recuperación. Desde #156 toda spec viaja persistida (D11-06). Se formaliza como techo en el changeset de ADRs (P7). · Techo formalizado por ADR-025 (fase 13, changeset #164): hueco forense 1-155 declarado — 163 changesets vs 8 specs persistidas (la persistencia nació en #156); reinsertar sería fabricar evidencia. [PERMANENTE 1806] hueco forense 1-155 irrecuperable; reinsertar seria fabricar evidencia (ADR-025). Sin condicion de cierre. | 2026-11-06 | permanente | declarada |
| DEUDA-A13-N07 | A13-N07 (Auditor 13): cronología de proceso del Diseñador no verificable (0 logs datados) | cronologia_proceso | Se cierra CON A13-N04 (changeset #159): audit_sessions exige ts_inicio/ts_fin por sesión y audit_reasoning ordena la cadena de decisiones con paso secuencial — la cronología fina del proceso pasa a ser una query. Las sesiones de fase 13 (P4 en adelante) nacen con timestamps. | 2026-11-06 | fase 13 (Diseñador 13) — con el changeset #159 | cerrada |
| DEUDA-ADVERSARIAL-COBERTURA | ADVERSARIAL-VERIFIED (i) mide cobertura de drift como 'algun changeset post-319 declaro ese modulo alguna vez', no 'el changeset que trae la mutacion lo declara'. Medido en A9: mutar tgd_generate_views.py y borrar las specs #525/#526 SIGUE VERDE; solo dispara al borrar las 206 specs >=319. Combinado con el sobre-declarar del preflight (todos los modulos en cada contract_sync), (i) es inercial para cualquier caso real | ley_motor | Cierre: cotejar el AST del modulo al padre del changeset contra el actual y exigir que EL changeset lo declare (o que su spec lo liste); criterio de cierre: A9 dispara borrando solo las specs que declaran el modulo, sin tocar la historia. — CERRADA 2026-11-15 por ADR-075/check 60: la prueba se enlaza al estado (gsh==state_hash_before) y el drift solo lo cubre una declaracion post-ventana sin re-anclar. N1-N4 ejecutadas: N1 ROJO nombrando #528, N2/N4 VERDE, N3 ROJO | 2026-11-15 | proximo changeset que toque el motor | cerrada |
| DEUDA-ARBITER-LOOP-101 | ARBITER-LOOP | instrumento | El resolver aplicó 62 propuestas en una invocación (#956-#1017) y las specs del árbitro no declaran rentabilidad. Condición de cierre: límite de UNA propuesta por invocación + rentabilidad en _spec_patron + proof en copia + validate ×2. Ventana: 2026-11-30. Precedente: ADR-027 §3, DEUDA-ENFORCEMENT-100. #1021: tope de 1 propuesta por invocación, corte por no-progreso y rentabilidad de primer nivel; proof en copia | 2026-11-23 | 2026-11-30 | cerrada |
| DEUDA-ARBITER-REPOSICION-102 | ARBITER-REPOSICION | instrumento | Cada propuesta aceptada por el resolver genera una nueva pendiente: el contador se mantiene en 56 entre invocaciones. Condición de cierre: identificar el emisor de la reposición y cortar el ciclo en la fuente; proof en copia de dos invocaciones sin crecimiento. Ventana: 2026-12-10. Precedente: DEUDA-ARBITER-LOOP-101. #1020: corte en el emisor; proof en copia 56→55→54 con una propuesta por invocación | 2026-11-23 | 2026-12-10 | cerrada |
| DEUDA-AUD-CACHE-ACCESS | cache_access con 0 filas en vivo (cache_entries=12): la telemetria de accesos a cache de seleccion no se escribe fuera de las copias | observabilidad | Poblar el registro en el camino vivo o retirar la tabla; una tabla de telemetria muerta es peor que ninguna. | 2026-12-11 | 2027-01-31 | declarada |
| DEUDA-AUD-HUERFANOS | tgd_cycle_audit.py y tgd_delivery.py sin main ni importadores (peso muerto contratado) | operaciones_muertas | Verificar uso dinamico (string/importlib) y retirar por puerta o adoptar con consumidor declarado; mientras tanto ocupan contrato y nucleo. | 2026-12-11 | 2027-01-31 | declarada |
| DEUDA-AUD-JEV-CLASIFICAR | jev_receipts_v2 (81 recibos, unica etiqueta externa) ausente de las listas canonicas TABLAS_* de tgd_common (0 menciones) | calidad | Clasificar la tabla (gobernada o diario) en las listas de tgd_common por puerta: lo mas valioso del dataset es lo menos clasificado. | 2026-12-11 | 2027-01-31 | declarada |
| DEUDA-AUD-MAPA-COBERTURA | 61 modulos sin caso de bateria nominal y cobertura check<->caso--solo sin inventariar (medicion NO_MEDIDA en la auditoria: el parser no hallo la clave) | cobertura | Generar el mapa modulo/check<->caso desde el motor (como tgd_proceso) antes de afirmar cobertura fina; hoy se afirma por total de bateria. | 2026-12-11 | 2027-01-31 | declarada |
| DEUDA-AUD-MOTOR-VISIBLE | No existe vista ni accion 'Motor' en la UI: lo del motor esta disperso (exportar dataset, para-el-agente, propuesta JEV) y el usuario no lo encontro | observabilidad | El motor esta activo (gateway /api/status) pero invisible como identidad. Slice propuesto: seccion Motor que nombre y agrupe estado vivo y acciones del motor. | 2026-12-11 | 2027-01-31 | declarada |
| DEUDA-AUD-PATRONES-DOS | 'Patrones' son dos universos: vault JSON curado (30, lo que publica la UI) vs system_patterns activos en BD (89 formas operacionales) | calidad | Ambas cifras son reales y la palabra colisiona: renombrar en superficie (patrones del vault / formas operacionales) con fuente citada en cada numero. | 2026-12-11 | 2027-01-31 | declarada |
| DEUDA-AUD-REGISTRO-DATASET | DATASET_v1..v7 viven como carpetas en estado/ sin registro en BD; la federacion por hijo del diseno DATASET_PORT no esta implementada | calidad | Registrar versiones (gsh, formato, sha) en ssot_meta o tabla propia antes de componer fuentes entre proyectos. | 2026-12-11 | 2027-01-31 | declarada |
| DEUDA-AUD-RUTAS-ESCRITURA | /api/files/write, /api/files/delete, /api/files/uploads y /api/activity sin consumidor en la UI | seguridad_perimetro | Superficie HTTP de escritura siempre activa sin uso declarado. Retirar del gateway o justificar con consumidor y perfil. | 2026-12-11 | 2027-01-31 | declarada |
| DEUDA-AUD-TABLAS-CERO | capability_coverage y checkpoint_artifacts en 0 filas sin declaracion de proposito | calidad | Decidir por puerta: poblarlas desde sus checks o retirarlas; capability_coverage promete una cobertura que hoy calculan otros checks. | 2026-12-11 | 2027-01-31 | declarada |
| DEUDA-AUD-TECHOS | 8 modulos a >94% de su techo; tgd_telemetry a 9 bytes del limite (57335/57344) | techo_declarado | La calidad del motor depende de no tocar 8 archivos: el patron vigente sube el techo declarado (S3/F4b/F6) en vez de descomponer. Slice propuesto: partir telemetry/battery/preflight con equivalencia byte a byte en sandbox. | 2026-12-11 | 2027-01-31 | declarada |
| DEUDA-AUDIT-LOGPATH | 8 hallazgos historicos (#457..#522) referencian su evidencia por basename y tgd_audit --verificar la resuelve contra la raiz del taller: 'log de evidencia ausente' aunque el log viva en 04_Evidencia_Correcciones (medido 2026-11-15) | ley_motor | Saneamiento del diario: re-apuntar antes.log al subdirectorio real en una pasada unica, o ensenar al verificador a resolver por basename en 04_Evidencia_Correcciones (preferible: lo segundo, sin reescribir historia). Cierre: tgd_audit --verificar VERDE con 0 'log de evidencia ausente'. | AVANCE MEDIDO (O1-1): el verificador resuelve por basename (viva/_descartes) y prefiere sha == salida_hash: 7/8 resueltos y cotejados; 0 'log de evidencia ausente' para ellos. El 8.º (CS499 F84S2) declara 248643cd… y todas las copias dan 574fd8d2…: es hash historico, no ruta → AUDIT-HASH-F84S2. | O1 (7/7): el resolver gano estado/; las 2 rutas (PAT_NEG_LADOS, MAPA_B) resueltas; 0 'log de evidencia ausente'. Los 5 hashes son 4 clases: AUDIT-HASH-F84S2, AUDIT-HASH-ENC (P1B/P1D), AUDIT-HASH-HISTORICO (A1A10/ADVERSARIAL), AUDIT-HASH-MAPA-B. El --verificar sigue ROJO solo por ellos. | cerrada por ADR-CIERRE-DEUDAS-1135: tgd_audit --verificar sin log de evidencia ausente. | 2026-11-15 | 2026-11-25 | cerrada |
| DEUDA-BATERIA-PREFLIGHT | la bateria pre-publicacion (95 casos) da 73/95 en el estado #526: 22 casos construyen specs sin bloque impacto y el preflight los rechaza (PREFLIGHT_IMPACTO_EXIGIDO, ADR-026/031); tgd_package.py exige 95/95 y aborta fail-closed, asi que no se puede emitir paquete certificado. Medido: baseline 26 fallas, #525 26, #526 22 — 0 regresiones, 4 corregidas (P25.28, P30, P31, P32). Causa raiz historica: el 2026-11-13 16:05 se uso como prueba un log de 95/95 previo al endurecimiento | ley_motor | Cierre: anadir a cada spec de la bateria el bloque impacto que el preflight exige (o un helper que lo calcule con _analisis_de_impacto) y volver a 95/95 sobre estado publicado; entonces tgd_package.py vuelve a poder emitir paquete. Mientras: 0 regresiones y resguardo sin certificar (DEUDA-PROOF-FRESCURA impide ademas detectar proofs rancios). | CIERRE MEDIDO (O3): la bateria da 95/95 sobre el estado publicado #586 (BATTERY_P1D_POST.log sha256 062adb2bd4411af4…); el empaquetador corrio exit 0 (aceptacion 3/3, ataques D1/S1/C5b cerrados, zip sha ec47b914…). Los 22 casos que el preflight rechazaba ya no fallan; condicion de cierre cumplida. | 2026-11-15 | antes del proximo paquete certificado | cerrada |
| DEUDA-D11-06 | A11-H06: la spec ACEPTADA no se persiste en el diario (changesets.cambios guarda solo el conteo de operaciones) | evidencia_viva | El dataset de fase 11 persiste la spec completa de todo RECHAZADO (carril A) y de todo retenido por JEV; para las aceptadas el hueco forense sigue abierto (confirmación del Auditor 10 t2_2 y A11-H08). Reparación propuesta: tabla diario changeset_spec con spec_sha256 + spec canónica comprimida, en el changeset que la acepta, con enmienda previa. Heredada íntegra por el Diseñador 12. · Cierre fase 12 (Diseñador 12, T-04/T-13): el diario changeset_spec (SCHEMA_V6) persiste la spec aceptada y la del aborto — qué entró por la puerta es una query (verificado: la spec del changeset #156 es recuperable por SELECT desde el diario; la del aborto de una spec sin operations también). | 2026-11-04 | fase 12+ | cerrada |
| DEUDA-D11-07 | A11-H05 residual: el guard total protege DML, no DDL — DROP TABLE fuera de la puerta se ejecuta | seguridad_perimetro | El bóker (#121) cierra este flanco POR GOBERNANZA (camino legítimo tokenizado con snapshot para SQL contra copia; el camino ilegítimo sigue detectado por validate ROJO y manifiesto que rehusa firmar). La prevención TOTAL exige el kernel de las propuestas 1–5 (aislamiento de proceso): fuera de alcance de F11, declarado en ADR-014 por esta enmienda. · Cierre fase 12 (Diseñador 12, T-05/T-13, PARCIAL POR DISEÑO): el autorizador de conexiones del motor deniega DDL fuera de las ventanas declaradas (verificado en AT-04b: denegado con código estable; migraciones y convergencia del guard íntegras — batería 87/87 y absorción 5/5 a ratio 1.05). La conexión cruda del atacante SIGUE ejecutando DDL por diseño: sigue siendo techo ⑤ del ADR-014, detectado post-hoc (validador ROJO y manifiesto que rehusa firmar). No maquillado: el residual es límite del modelo N6, no descuido del código. | 2026-11-04 | fase 12+ | cerrada |
| DEUDA-DIVISION-AMEND | el modulo de dispatch de la puerta es un monolito de 58577 B con 23+ ops y solo 9 B libres antes del techo 57344 | ley_motor | Division en <=3 modulos por dominio funcional cuando se acumule la proxima op que no quepa o el archivo supere 61440 B (tope autorizado ADR-074); proximo tope duro 65536 B sin excepciones. Precedentes: tgd_telemetry (5 ops), tgd_pattern_arbiter, tgd_battery->f8-f11. | cerrada por ADR-DIVISION-AMEND-1137: dispatch dividido; ambos m?dulos bajo F13; 32 operaciones y 5 claves reservadas conservadas. | 2026-11-14 | 2026-11-25 | cerrada |
| DEUDA-ENFORCEMENT-100 | ENFORCEMENT-LEYES | instrumento | 36 criterios no ejecutados; 33/36 sin check que los lea; 3 con check parcial (SIGNATURE_INVALID sin Ed25519, HUMAN_REVIEW_PENDING sólo persistencia, IMPACT_FLOW_BYPASSED guard parcial). Condición de cierre: check que enrojezca con el nombre del criterio en el detalle o MURO declarado. Ventana: 2026-12-15. Precedente: PDR-007, DEUDA-732-DU. | 111-116 (2026-11-24): 7 leyes EJECUTADO con positiva+negativa (F12, HSM, BUDGET, BACKDATE, AGENT, D8, SCOPE). Bloqueadas por rojo medido: BINARY 2/3 entregables sin archivo; IMPACT 86/310 specs con impacto sin filas; CONTEXT 1023 changesets sin agente / 921 sin sesion; REPOSITORY SQL directo en tgd_capability_check y tgd_ciclo; DEBT_EXPIRED PARED-SQL-PROSA vencida; DEBT_UNSIGNED sin columnas dueno/firma; HUMAN_GATE 205 ADRs sin evaluador; PRINCIPLE 2 enmiendas sin nota; COBERTURA 9 changesets sin spec / 11 contract_sync sin battery. No se amnistia ninguna. | 117-118: REPOSITORY_BYPASS cerrado (#1045); quedan 4 leyes para 261/285 y funcion 21/23. Ver LEYES-0.9158-BLOQUEADO. | Cerrada por ADR-FINAL (ADR-CIERRE-DEUDA-141, #1075): 270/285 leyes, 274/285 interconexión, MURO 15. | 2026-11-23 | 2026-12-31 | cerrada |
| DEUDA-F20-H1 | H1 (F19-B · severidad ALTA): el GSH no cubre ssot_meta — dos meta_set distintos desde el mismo padre llegan al mismo GSH 67cadca9cde57489e3e25687f5dc1bcb89fe9399b2a76cb3bf7b09df828c36fc | cobertura_gsh | REPRODUCIDO en F20-A (copias h1a/h1b desde el estado #184): meta_set ALFA y meta_set BETA → mismo GSH final en ambas. Causa: la lista TABLES del dump canónico del motor no incluye ssot_meta; la contención de un meta_set falso vive hoy en evidencia viva re-derivable, no en el hash del estado | CIERRE MEDIDO (O1): dos copias desde #606, meta_set ALFA/BETA -> GSH final IDENTICO 2d2f76b3 (TABLES no incluye ssot_meta) y ssot_meta sha DISTINTO (6dae vs fb52); la contencion vive en el manifiesto (anclajes.diarios.ssot_meta.sha256, sin TX_OWNER) y NEW-02: ROJO antes de publicar, VERDE tras regenerar vistas+publicar. Condicion (b) cumplida; ADR-116. | 2026-11-07 | condición de cierre: TABLES incluye ssot_meta (cambio de core, sandbox² obligatorio) O ADR explícito que declare que la contención de meta vive en evidencia viva | cerrada |
| DEUDA-F20-H2 | H2 (F19-B · severidad MEDIA): la pared aprueba criteria como dict y la puerta aborta con TypeError — bug real entre dos componentes del mismo motor | inconsistencia_pared_puerta | REPRODUCIDO en F20-A (copia h2): spec con criteria dict → preflight APROBADO (exit 0) y amend TypeError string indices (exit 1, ROLLBACK TOTAL) | cerrada por ADR-CIERRE-DEUDAS-1135: PARED-PUERTA VERDE, 13 ops con forma y drift 0. | 2026-11-07 | 2026-11-25 | cerrada |
| DEUDA-F20-H4 | H4 (F19-B · severidad BAJA): el juez escribe filas en su diario con cada corrida (H09, por diseño) — el verificador muta el diario que verifica | diario_juez_por_diseno | REPRODUCIDO en F20-A: diario del juez 14246 → 14284 filas (+38 AUDIT_OK por corrida) con GSH intacto b5243957dbafa7b4093016a44b6e5319d09d758035d88767dec39a08e6e2fb70 | ADR-CHECKPOINT-BLOCKS-1244: lectura/escritura ya separadas; falta bloque por corrida y prueba de GSH invariante. [CIERRE 1739] bloque por corrida en tgd_validate.py:878 + prueba de GSH invariante en PROOF_F21_H4_1739.log: 2 corridas, mismo GSH, +70 filas de diario selladas por bloque | 2026-11-07 | cerrada con prueba 1739 | cerrada |
| DEUDA-F20-H5 | H5 (F19-B · severidad MEDIA): la telemetría de uso de patrones cesó en el changeset #118 — F17 y F18 operaron sin ella | telemetria_patrones | REPRODUCIDO en F20-A: MAX(changeset_id)=118 con 16 filas totales y 0 filas posteriores pese a 57 changesets aplicados después de #118 (últimos usos: PAT-RES-PUB-014 y PAT-GOB-DOM-005 en el cierre de la fase 10) | cerrada por ADR-REAUDITORIA-1193: 26 usos reales y 1110 outcomes; NEW-06 VERDE. | 2026-11-07 | 2026-11-27 | cerrada |
| DEUDA-F21-G1 | el grafo de impacto no cubre deudas (0 de 32), criterios (0 de 167), claves de metadatos de estado (0 de 41) ni los cuatro módulos señalados por las deudas F20-A (pared, puerta, común y telemetría: 0 aristas activas) — el análisis de impacto de ADR-031 sobre ellos es no visible por diseño y vive solo en la declaración de la spec y en el diario | cobertura_grafo_impacto | REPRODUCIDO en F21 (I.1, salida cruda): SELECT de ids de deudas/criterios/metadatos contra las cuatro tablas de nodos → 0 solapamientos; SELECT de aristas activas sobre los cuatro módulos → 0 filas; el acoplamiento entre módulos vive en los contratos AST (conexiones por archivo), no en el grafo | reconciliado por ADR-IMPACT-190-1228: deudas 5/103 nodos; criterios 285/285; metadatos 0/80; m?dulos 76/76. Criterios y m?dulos cubiertos; deudas sin procedencia y metadatos siguen RESERVADOS. | ADR-IMPACTO-APLICADOS-1240: check_impacto deja de se?alar abortados; la procedencia de deudas/metadatos sigue pendiente. [CIERRE 1739] deudas y ssot_meta son nodos del universo de impacto (tgd_preflight) y entidades con arista deriva del registro (tgd_graph ADR-033-REG); medicion post-amend en PROOF_F21_COBERTURA_1739.log | 2026-11-07 | cerrada con grafo 1739 | cerrada |
| DEUDA-F22C-01 | la pared, la puerta y el árbitro cambian en este changeset y los PAT-FORM anclan hash de la pared/puerta: PATTERN_DRIFT_STALE hasta re-extraer | mantenimiento_patrones | remedio canónico P31: arbiter --escanear → --revalidar → re-publicación → validate VERDE; se ejecuta a continuación de este changeset | O2: plazo 2026-12-01 escrito por la op (antes NULL). | CIERRE MEDIDO: las 3 formas PAT-FORM re-extraidas en #593 y #599 (con verif_paso); PATTERN VERDE en 61/61; el remedio P31 (re-extraccion) ejecutado. | 2026-11-07 | 2026-12-01 | cerrada |
| DEUDA-F22F-01 | tgd_evolve.py abortaba con NEW-E: rastro del taller en tgd_generate_estado.py ('ADR-028') — el módulo se añadió en F18 sin entrar en la lista de excepciones del scan; el hijo no podía regenerarse (defecto preexistente declarado como F21-D2 y F22B-D3) | nucleo_limpio | el Vaciador Evolutivo exige núcleo universal (NEW-E) y mantiene una lista de excepciones documentales por módulo que cita ADRs normativos en cabecera; F18 añadió el generador de documentación de estado sin actualizar la lista [cerrada por este changeset: el módulo entra a la lista permitir con el precedente F18; evolve completa sin NEW-E, hijo regenerado y validado — evidencia en F22F_NEW-E_FIX.zip] | 2026-11-07 | — | cerrada |
| DEUDA-F22G-01 | la puerta, la pared y el Vaciador cambian en este changeset y 4 PAT-FORM-* anclan el hash de la puerta (7a4e0909…): el check 38 dará PATTERN_DRIFT_STALE hasta re-extraer | mantenimiento_patrones | remedio canónico P31 (ADR-027 §3 iii): arbiter --escanear (marca) → --revalidar (re-extrae con contract_sync y limpia) → re-publicación (views+manifest) → validate VERDE; se ejecuta a continuación de este changeset | O2: plazo 2026-12-01 escrito por la op (antes NULL). | CIERRE MEDIDO: las 3 formas PAT-FORM re-extraidas en #593 y #599; PATTERN VERDE; el remedio P31 ejecutado y el gate 61/61. | 2026-11-07 | 2026-12-01 | cerrada |
| DEUDA-F22I-01 | la puerta, la pared, el validador y el derivador cambian en este changeset y los PAT-FORM anclan el hash de la puerta: PATTERN_DRIFT_STALE hasta re-extraer | mantenimiento_patrones | remedio canónico P31: arbiter --escanear → --revalidar → re-publicación → validate VERDE; se ejecuta a continuación de este changeset | O2: plazo 2026-12-01 escrito por la op (antes NULL). | CIERRE MEDIDO: las 3 formas PAT-FORM re-extraidas en #593 y #599; PATTERN VERDE; el remedio P31 ejecutado y el gate 61/61. | 2026-11-07 | 2026-12-01 | cerrada |
| DEUDA-F22L-TECHO-56K | A39 | techo_contrato | Techo de contrato subido 53248→57344B y exports 30→34 para alojar la gobernanza de tareas (F22-L): revisar al próximo cambio de motor (precedente F13-TECHO-52K-NOTA). | O2: plazo 2027-01-31 escrito por la op (antes NULL). | cerrada por ADR-REAUDITORIA-1193: tgd_amend 40510 B y 9 exports, bajo l?mite. | 2026-11-07 | 2026-11-27 | cerrada |
| DEUDA-FRONTEND-NODE-CONTRACT | H-P3 | supply_chain | El contract_scan del motor es AST de Python; el gateway/checker Node no produce contrato AST. Se compensa con tools/check.mjs y con la propuesta por puerta (contrato+negativa), pero la absorciÃ³n del adaptador Node como capability_declare queda DIFERIDA. No se declara verde de contrato AST. | 2026-12-04 | condicion: contrato AST para Node o adaptador Python | declarada |
| DEUDA-GSH-NO-RESOLUBLE-101 | CAP03-GSH-NO-RESOLUBLE | instrumento | 9 capacidades con gsh_prueba que no resuelve a changesets.state_hash_after: ['C06', 'C08', 'C11', 'C14', 'C15', 'C17', 'C18', 'C20', 'C21']. Su ventana queda declarada 2026-11-01..2026-12-31 pero sin cotejo temporal exacto. Condición de cierre: re-anclar su evidencia a un changeset de la cadena o declarar techo con razón. Ventana: 2026-12-15. Precedente: DEUDA-ENFORCEMENT-100. | cerrada por ADR-CAP-GSH-1217: 9/9 gsh_prueba resuelven al changeset aplicado que cito su proof; evidencia con sha verificado y negativa de hash mutado. | 2026-11-23 | 2026-11-27 | cerrada |
| DEUDA-H11 | H11 | amnistia_de_tokens | 47 tokens usados en composiciones de REGISTROS §9 sin fila en elements (campos estructurales internos). Política de amnistía declarada en ADR-012: exigibles solo cuando un FLUJO los usa como componente. Deuda: cerrar el alfabeto de registros convirtiendo los campos estructurales recurrentes en átomos §7 o en literales de dominio tipados; el átomo modo_operacion está definido y sin uso (candidato a deprecación). · Techo formalizado por ADR-025 (fase 13): amnistía de 47 tokens estructurales — dict_check VERDE con amnistía §9 declarada; cerrar exige reescribir 47 composiciones REG. | ADR-H11-1230 aceptado: autoriza reconocer literales, insertar los 44 ?tomos derivados y hacer ROJO cualquier amnist?a residual. Implementaci?n y cierre en changeset siguiente con proof fresco. | cerrada por ADR-H11-1230: amnist?a ?9 0; 44 ?tomos derivados, literales reconocidos y proof A/B/negativa/ausencia. | 2026-11-02 | 2026-11-27 | cerrada |
| DEUDA-H12 | H12 | fanout_de_proceso | P6 acumula 9 vecinos por flujos activos (5 in, 4 out), por encima del límite estético-funcamental de 8 (F13). El check PROCESS_FANOUT_EXCEEDED ya lo vigila como advertencia; el refactor (extraer el registro del veredicto ya existe como P6.3 y re-enrutar los flujos de nivel 1 hacia los subprocesos) queda como deuda con plazo. (Fase 4, auditoría de sanidad): el chequeo 4 del diccionario ahora exige que la deuda de fan-out NOMBRE al proceso concreto que amortiza (antes la mera existencia de DEUDA-H12 amortizaba a cualquier proceso excedido). P6 sigue con 9 vecinos por flujos cardinales del Nivel 1. | cerrada por ADR-CIERRE-DEUDAS-1135: PROCESS_FANOUT_EXCEEDED EJECUTADO; dict_check VERDE; PROOF_732_CRITERIOS.log. | 2026-11-02 | 2026-11-25 | cerrada |
| DEUDA-H15 | H15 | criptografia_declarativa | La criptografía declarada (Merkle RFC 6962, Ed25519 RFC 8032, anclaje RFC 3161, firma_humana, raiz_firmada) es prosa de ADRs y definiciones de diccionario: el motor no implementa ninguna función criptográfica. Los únicos hashes reales son sha256 de archivos y del dump canónico. El SSoT DOCUMENTA un taller con evidencia firmada; no lo OPERA todavía. La implementación queda como deuda explícita: hasta entonces, todo texto que cite firmas debe leerse como especificación, no como evidencia. (Fase 4, ADR-015): implementado HMAC-SHA256 con clave simétrica embebida en el motor — firma del manifiesto (NEW-02) y token de sesión TX_OWNER (NEW-01). Sigue siendo criptografía declarativa: sin gestión de claves ni firmas asimétricas operativas; la frontera completa está declarada en ADR-014. Pasa a 'revisada'. · Techo formalizado por ADR-025 (fase 13): criptografía declarativa — demostrado por AT-07 (VERDE fabricado, log sha256 aa1b07b7…); cierre real diferido con triggers T1-T4 (ADR-022). | ADR-HSM-ENTORNO-UMBRAL-1261: la frase 'clave simétrica embebida' es histórica; la clave raíz vigente se lee de la variable de entorno de la clave raíz —nombre exacto en el motivo de la spec— y no viaja en el paquete. H15 no se cierra: el proceso/root puede leerla y sigue sin HSM/KMS ni no-repudio. [RE-ACOTADA 1807] HMAC-SHA256 y cadena de bloques ya operan con la llave padre en mano; Ed25519/HSM queda reservado para no-repudio, no para integridad. | 2026-11-02 | condicion: llave externa; HMAC cadena | revisada |
| DEUDA-H16 | H16 | diario_residual | Con el ancla de prefijo del manifiesto firmado (ADR-015 enmienda fase 5), las filas del diario del juez AÑADIDAS tras la publicación (id > hasta_id) siguen siendo borrables sin detección: el event-sourcing vivo exige append posterior a la firma. Mitigación: cada publicación re-ancla hasta el último id (el vector F09 lo demuestra en copia). · Techo formalizado por ADR-025 (fase 13): diario residual por diseño event-sourcing — ancla de prefijo del manifiesto; compactar destruiría evidencia. | ADR-CHECKPOINT-BLOCKS-1244: dise?o de bloque por corrida autorizado; implementaci?n y ancla externa pendientes. [RE-ACOTADA 1807] H4 cubre bloque por corrida, cobertura exacta y prev_hash; H16 queda SOLO en el ancla externa del head (publicar block_hash fuera del paquete). No se paga dos veces. [ANCLA 1808] tgd_anchor.py entrega el ancla encadenada (GSH + digest del manifiesto + head) firmada con la llave padre; falta publicarla por canal separado. H4 ya cubre bloque/cobertura/prev_hash. · CERRADA 2026-12-03: ANCLA_EXTERNA_0005.json publicada como asset 824858299 (sha256 aa428dceb870bf29999ea27dcdd6b525303789f317e6fa4195f7707ec950e49f) en release v21-audit-16cd5296 | 2026-11-03 | condicion: ancla externa publicada | cerrada |
| DEUDA-H18 | NEW-A-residual | evidencia_viva | La evidencia VIVA de la fase en curso (04_Evidencia_Correcciones/tgd_logs_v5_fix: logs de aceptación y batería) se escribe DESPUÉS de cada publicación y no puede anclarse en el manifiesto que la precede — análoga al apéndice del diario (DEUDA-H16). Mitigación: cada publicación re-ancla la carpeta completa una vez congelada; el canal externo (hash del zip) cubre la entrega final. FASE 6: la evidencia viva pasa a tgd_logs_v6_fix/ (fase 6); tgd_logs_v5_fix quedó congelada y bajo ancla al cerrarse la fase 5. La zona sin ancla sigue siendo la falsificación más barata del paquete (los logs de la fase en curso son reescribibles sin re-firma) — declarada, no maquillada. · Techo formalizado por ADR-025 (fase 13): evidencia viva de la fase en curso — exclusiones EVID_VIVAS por directorio y nombre (protocolo de publicación). | #610: 4 instancias medidas de evidencia viva anclada por hash que cambio legitimamente: A1A10, ADVERSARIAL-INERCIAL, PATTERN-ESTRUCTURAL (estado/*.json) y MAPA-B (mapa actualizado por #607/O0). Remedio unico: snapshot congelado en el momento de la cita; jamas anclar el archivo vivo. AUDIT-HASH-HISTORICO y AUDIT-HASH-MAPA-B quedan consolidadas aqui. | ADR-CHECKPOINT-BLOCKS-1244: snapshots inmutables y resoluci?n por hash/finding autorizados; siete hashes hist?ricos siguen irrecuperados. [CIERRE 220] evidencia viva re-anclada tras cada amend 1264-1267; manifest publica 801 archivos de evidencia estable; la carpeta 04_Evidencia_Correcciones se re-ancla en cada publicacion | 2026-11-03 | cada publicación re-ancla; revisar en fase 6 | cerrada |
| DEUDA-H20 | H20 | nucleo_limpio | CORE-LIMPIO-ROJO-ESPERADO: el núcleo limpio nace con validate en ROJO esperado (los checks F/A exigen las filas de gobernanza del proyecto: P8, D1–D9, ADR-003, clave_caché…); el protocolo de onboarding (SKILL_TGD_ONBOARDING.md, paso 3) las crea por changesets y el ROJO se apaga con el mapeo. No es un defecto del motor: es el estado 'caos' hecho visible por diseño. FASE 7.5: el núcleo ya no nace en ROJO-esperado por datos ausentes en proyectos ajenos — la parametrización NEW-04/ADR-017 permite el veredicto completo con nombres propios (P19); el ROJO de origen del NÚCLEO recién vaciado (antes de su onboarding) sigue siendo el estado legítimo declarado. · Techo formalizado por ADR-025 (fase 13): núcleo ROJO-esperado al nacer — documentado en README_MICROTEST (interpretación por contexto, v11.2). | O2: plazo 2026-12-15 escrito por la op (antes NULL). | instrumento por ADR-EVOLVE-SCHEMA-1232: n?cleo fresco schema 12, 1 spec de fundaci?n, D5/manifiesto conformes y validate 38/62 ROJO esperado con NEW-01/02/03/06 verdes. La deuda sigue revisada: el ROJO de datos es comportamiento declarado, no cierre por decreto. [RE-VENTANA 221] el ROJO de datos es techo declarado (ADR-025); sin predicado de cierre, no se cierra por decreto [CIERRE 1806] ADR-LIMITES-DISENO-1806: el nucleo limpio nace ROJO-esperado; el onboarding lo apaga. No es defecto del motor. | 2026-11-03 | limite de diseno aceptado | cerrada |
| DEUDA-H21 | ⑤b/H15 | identidad_de_operador | Deuda ABIERTA (ADR-014) que la Fase 7.5 NO cierra y declara: la memoria NO resuelve la identidad de operador y NO puede heredar la clave. Mitigación del lado memoria: la lista prohibida del compilador (ninguna clave viaja en la bóveda). La defensa sigue siendo el canal externo (ahora 4 valores: + sha256 de la bóveda). · Techo formalizado por ADR-025 (fase 13): identidad de operador declarativa — bloqueada por H15; cierre diferido con ADR-022 (triggers T1-T4). | O2: plazo 2027-01-15 escrito por la op (antes NULL). [CONDICION 1807] la identidad de operador depende de la llave externa; no hay fecha de calendario. | 2026-11-03 | condicion: llave externa del Propietario | revisada |
| DEUDA-H22 | ⑥/META-6 | diario_sin_cuotas | Cuotas e índice completo del diario SIGUEN como deuda con plazo: la Fase 7.5 solo adelanta parcialmente el índice estructurado (pattern_upsert exige origen con referencia verificable); las cuotas de retención NO se maquillan como cerradas. | O2: plazo 2026-12-15 escrito por la op (antes NULL). | ADR-CHECKPOINT-BLOCKS-1244: ?ndice y bloques proceden; cuotas/rotaci?n requieren pol?tica externa. [RE-VENTANA 221] cuotas/rotacion requieren politica externa; alineado con DEUDA-SIN-CUOTAS [CONDICION 1807] cuotas/retencion: la politica es segmentacion append-only con resumen firmado; no se borra el diario. [CIERRE 1808] ADR-SEGMENTACION-DIARIO-1808: el diario no se compacta; se segmenta por checkpoint_blocks y el head se ancla externamente con la llave padre. Cuota = tamano de segmento. | 2026-11-03 | politica de segmentacion 1808 | cerrada |
| DEUDA-H23 | La telemetría del motor es señal difícil de falsificar, no criptografía de operadores | identidad_de_operador | ADR-019 §10: la variante ⑤b (operador legítimo con la clave fabrica contenido) no la resuelve la telemetría; la defensa sigue siendo el gate de export y la auditoría. Límite declarado, no escondido. · Techo formalizado por ADR-025 (fase 13): atribución de rechazos suplantable (AT-06) — bloqueada por H15; ADR-022. | O2: plazo 2027-01-15 escrito por la op (antes NULL). [CONDICION 1807] la atribucion de rechazos depende de la llave externa; no hay fecha de calendario. | 2026-11-04 | condicion: llave externa del Propietario | revisada |
| DEUDA-H24 | NEW-06 USO_GOBERNADO es sustantivo solo con datos: un núcleo recién nacido con SCHEMA_V4 y sin filas de uso no puede demostrar el denominador | nucleo_limpio | ADR-019 §9a: análogo exacto de DEUDA-H20 — el núcleo nace ROJO-esperado en los checks de datos hasta su onboarding; NEW-06 verifica ESTRUCTURA V4 (tablas, guard, CHECKs) también en vacío. · Techo formalizado por ADR-025 (fase 13): NEW-06 sin denominador en núcleo recién nacido — mismo régimen que H20. | O2: plazo 2026-12-15 escrito por la op (antes NULL). | instrumento por ADR-EVOLVE-SCHEMA-1232: NEW-06 estructural VERDE en n?cleo vac?o schema 12; 0 usos/0 outcomes siguen sin denominador sustantivo. No se cierra por decreto. [RE-VENTANA 221] NEW-06 sin denominador en nucleo recien nacido (ADR-019 9a); no se cierra por decreto [CIERRE 1806] ADR-LIMITES-DISENO-1806: NEW-06 estructural VERDE en vacio; el denominador nace con el primer changeset. No se simula. | 2026-11-04 | limite de diseno aceptado | cerrada |
| DEUDA-H25 | El piso ε de exploración del Buscador usa muestreo determinista por semilla (reproducibilidad de batería), no aleatoriedad criptográfica | criptografia_declarativa | ADR-019 §5d: ε=0.1 con random.Random(semilla=prior+id) para que la batería sea reproducible; un atacante que conozca la semilla puede predecir el slot de exploración. Aceptable: el piso es de exploración, no de defensa. · Techo formalizado por ADR-025 (fase 13): semilla ε predecible — bloqueada por H15; ADR-022. | O2: plazo reservado (Propietario) escrito por la op (antes NULL). | ADR-H25-REFUTADO-1235: AST sin random/Random, orden determinista por peso/frecuencia/id y ausencia de rama epsilon; prueba PROOF_H25_REFUTACION_1234.log. No cierra la familia HSM/KMS. | 2026-11-04 | reservado (Propietario) | cerrada |
| DEUDA-HIJO-BATERIA-BASE | La bateria del hijo v11 ya era 67/95 antes del upgrade H10 | bateria_hijo | La copia sin cambios (HIJO_BASE) dio 67/95 y la copia con upgrade (HIJO_225, workers=4) dio 67/95 con exactamente las mismas 28 fallas: P12, P23.9, P23.12, P24.8, P24.9, P24.2, P24.6, P24.7, P25.23, P26.1-P26.11/P26.13/P26.14, P27.11, P27.13, P29-P32. Causas: faltan los patrones PAT-GOB-CONC-001 y PAT-RES-FK-010 en system_patterns; el check HIJO-VERIFIED no reconoce copias que no se llaman 08_Hijo; los specs del broker no declaran impacto. No es regresion del upgrade. · #1893: aplicados en el hijo vivo los fixes del ciclo 226 (check 47 resuelve copias por la raiz del arbol; preflight compara drift con ast_sha256; sembrados PAT-GOB-CONC-001, PAT-RES-FK-010 y PAT-ARQ-CAP-007). Bateria 69/95 (antes 67/95): 2 resueltas (P23.9, P24.2), 0 nuevas. Quedan 26 fallas de tests/insumos del hijo (P26.x FK del broker, P24.x/P25.23/P27.13 ciclos, P12 y familia F16 P29-P32) que exigen adaptar los tests/seed, no el motor. · #1895: cerrada con 95/95 en el hijo vivo (GSH 931d5e5c, changesets 31-38, validate 53/53). Las 26 fallas se clasificaron A=24 (arnes/codigo del hijo), B=2 (fixture de capacidad declarada), C=0 (ninguna capacidad no declarada); cero retiros y denominador 95. Fixes: --publicar en el arnes, writer GOB1 del hijo, LIKE nativo, key JEV mock, mutacion AST, hash portatil, snapshot nativo, battery_proof. Los 3 patrones de 226 se re-fundaron en evidencia del hijo (#38) y pattern_upsert preserva success_count. | 2026-12-03 | cerrada: 95/95 con 4 workers | cerrada |
| DEUDA-HIJO-H1-PARIDAD | H10: H1 (batería paralela) no se puede heredar al hijo v11 sin upgrade de entrega/grafo | herencia_hijo | ensayo en copia: 48 contratos, validate 50/53; OBS-1 porque el hijo v11 no tiene delivery_insert para registrar la nueva entrega y OBS-2 porque faltan 2 aristas usa y el amend v11 no invoca reparar_derivacion_usa. El runner H1 no es la causa; el hijo vivo NO se modificó. · #1890 OBS-3: el ensayo de bateria en la copia del hijo v11 falla con AttributeError (_snapshot_raiz): su tgd_battery no expone la API que el runner paralelo necesita. El upgrade del hijo debe incluir (a) reparar_derivacion_usa en contract_sync, (b) delivery_insert o paquete de instalacion nuevo, (c) adaptador de la API de bateria; despues 95/95 y 9/9. · #1892: upgrade aplicado en el hijo vivo (GSH f4195931): reparar_derivacion_usa en contract_sync, delivery_insert con V4_INSTALACION y runner paralelo con snapshot propio; validate 53/53; micro-test 9/9; HIJO-VERIFIED 9/9 en el padre. La bateria da 67/95, identica a la base 67/95 (0 nuevas, 0 resueltas): el runner queda presente con default serial; el 95/95 literal queda bloqueado por DEUDA-HIJO-BATERIA-BASE. · #1895: cerrada; el hijo vivo tiene el runner H1 (snapshot propio, _SNAP), default 1 (serial) por politica y 95/95 con 4 workers; validate 53/53, micro-test 9/9, padre HIJO-VERIFIED 9/9. | 2026-12-03 | cerrada: runner presente; 95/95 paralelo 4 | cerrada |
| DEUDA-MEM-TELEMETRIA | tgd_memory --confirmar-consulta crea un changeset por consulta con motivo 'Fase 8 · telemetria...' — sin fase rastreable (cae en SIN-FASE), sin task ancla y sin spec; GATE-PLAN lo caza como eslabon sin cierre (medido: #530 y #531) | ley_motor | Cierre: que el op (a) herede la fase del changeset/sesion en curso, (b) cree su propia task ancla, o (c) registre la consulta sin crear changeset. Mientras: cada consulta confirmada exige ancla manual (este changeset). | CIERRE MEDIDO (O3): el hallazgo 'sin task ancla' quedo REFUTADO por la fuente: la op de memoria (linea 124) crea id_tarea=MEM-TELEMETRIA-<cid>; la copia preservada de P24.7 muestra tasks MEM-TELEMETRIA-585 con fase F22-Q-V8.5 anclada al changeset 585 de telemetria, y GATE-PLAN no nombra #585 (solo #586, el caso CONSTRUCTOR). Condicion (b) cumplida. | 2026-11-15 | proximo uso de --confirmar-consulta | cerrada |
| DEUDA-MOLDE-VIVO-72 | Hijo fresco desde molde vivo: validate 61/72 (11 rojos: F09, A01, A03, NEW-02, NEW-03, PREFLIGHT, OBS-1, HIJO-VERIFIED, AGENTS-NUCLEO, CAP-01, CAP-05); instalacion fail-closed verificada (activar, pared, refuerzos R1-R8, microtest 9/9) | herencia_hijo | Los checks del motor vivo que asumen dominio o artefactos de taller (bindings A01/A03, AGENTS.md firmado, paquete hijo evolutivo, ZIP de entrega OBS-1, mapa de capacidades CAP) nacen rojos en el hijo agnostico sin dominio sembrado; NEW-02/NEW-03/PREFLIGHT ya eran rojos con el molde anterior. Los remedia la gobernanza propia de cada hijo, no el molde. [2026-12-10 · genesis v2 #2096] Resueltos en la genesis: NEW-02, NEW-03, PREFLIGHT, F09, H01, OBS-1, AGENTS-NUCLEO, HIJO-VERIFIED (hijo fresco 68/72). Restan solo dominio propio: A01 (quien testea al tester), A03 (SLA/fallback humano), CAP-01 (mapa C01-C05), CAP-05 (excepcion de techo centinela) — los declara cada hijo en su gobernanza, sin plantillas del molde. [2026-12-10 · sync V62] Cerrada: genesis v2 (#2096) resolvio lo estructural (NEW-02/03, PREFLIGHT, F09, H01, OBS-1) y #2101 declaro el dominio NO_APLICA por perfil agnostico con opt-in PERFIL_EXIGIR_DOMINIO; hijo fresco 72/72 VERDE medido. El dominio de cada proyecto se exige cuando el declara su ventana/bindings (sin plantillas del molde). | 2026-12-10 | 2027-06-30 | cerrada |
| DEUDA-N03 | N03 | escritores_no_declarados | Omisiones del auditor respecto de H08: además de D6, los almacenes D2 (P2.3 escribe la matriz de cobertura) y D9 (E2 escribe la resolución firmada) tenían escritores reales sin declarar. Corregido en esta misma enmienda declarando el multiconjunto completo en store_writers (ADR-013); la deuda queda como registro del hallazgo para el siguiente auditor. (Fase 4): los escritores omitidos por el auditor (D2: P2 y P2.3; D9: P2.3 y E2) están declarados en store_writers desde el changeset #16 y el check H08 los verifica en verde contra los flujos reales. Deuda cerrada. | 2026-11-02 | — | cerrada |
| DEUDA-OPS-MUERTAS | P4.10 | operaciones_muertas | Los checks validan estado, no vida de operaciones del amend (lección de dependency_deprecate, changeset #14): una operación puede estar rota sin que ningún check lo note. Mitigación parcial: prueba P12 futura que ejerza cada operación al menos una vez en copia. · F15 (Evaluador 14): cerrada por ADR-026 §5 — P12 demostrado 25/25 en sandbox dual (VERDE 36/36); la aplicacion al real fue autorizada por enmienda ADR-026 | 2026-11-03 | fase 6 (prueba P12) | cerrada |
| DEUDA-PATTERN-SIN-FORMAS | PATTERN_CONFORMANCE: 0 formas (36 operation con operation_type NULL) | ley_motor | El hardening P04 cierra el VERDE 0/0: ahora emite PATTERN_SIN_FORMAS (ROJO honesto). Condicion de cierre: sembrar operation_type en los 36 patrones operation + canonical_shape/semantic_rules por op; el check examinara 750 unidades post-umbral por primera vez. Fase propia G0-G6 (arbitro + AST + semantic_rules). | COBERTURA PARCIAL MEDIDA (O2b, #586): PATTERN examina 624 unidades post-umbral; solo 215 (34.5%) tienen forma registrada (3 formas, todas de spec); 409 no se examinan (task_upsert 154, decision_upsert 57, criteria_insert 45, pattern_upsert 28, capability_upsert 28, …). O5-paso2 midio 16 divergentes al sembrar 22 formas. La autoria/ventana por forma es RESERVADA: el cierre exige decision del Propietario; hasta entonces el check declara 215/624, no total. | ADR-PATTERN-HASH-1237: drift de hash de 4 formas spec reparado; permanecen 1597 unidades sin forma y el chequeo a?n no publica denominador completa. | ADR-PATTERN-FORMS-1238: 21 tipos y 2 variantes suffix sembrados; PATTERN_CONFORMANCE 2137/2137 en prueba, negativa 1/2137 y ausencia 1617/2137. | ADR-PATTERN-COMPLETE-1239: 35 operaciones registradas cubiertas; 14 formas restantes a?adidas; puente individual y P32/P33 reparados; prueba integral 97/97. | 2026-11-14 | fase propia (no en este lote) | cerrada |
| DEUDA-PREFLIGHT-DRIFT-ARCHIVO | _analisis_de_impacto compara file_sha256 del disco contra contracts.hash_codigo, que desde ADR-066 guarda el hash AST: todo contrato aparece 'driftado' y cada spec con contract_sync declara los 46 modulos (medido en #526: impacto.nodos = 46 modulos + nodos) | ley_motor | Sobre-declaracion conservadora (no produce falso VERDE: exige bateria de mas), pero vacia de contenido el blast-radius de las specs de motor. Cierre: comparar con ast_sha256 igual que el check ADVERSARIAL (i) y el manifiesto. | CIERRE MEDIDO (#590): antes 48/48 contratos con file_sha != hash AST y toda spec con contract_sync declaraba 48 tocados + 92 requeridos; despues 0 tocados + 0 requeridos (O1_SANDBOX.json) y la negativa muta un modulo real -> 1 tocado. La comparacion es ahora ast_sha256. P25.28 aislado 9.859 ms max / 7.736 ms media: el drift no era su causa (P25.28 no usa contract_sync); el umbral sigue RESERVADO. | 2026-11-15 | proxima spec de motor | cerrada |
| DEUDA-PROOF-FRESCURA | el battery_proof de una spec no declara el estado (GSH) sobre el que corrio: un log viejo satisface ADVERSARIAL-VERIFIED. Caso medido: la prueba de #525 citaba un log de 2026-11-13 16:05 (95/95) copiado con el arbol, anterior al lote; la corrida real del estado #525 da 69/95 (0 regresiones vs baseline 69/95) | ley_motor | Cierre: battery_proof {bateria, log, gsh} y el check coteja gsh contra el estado del changeset (o la frescura: mtime del log posterior al padre). Mientras: cada lote verifica la frescura a mano y el log se preserva junto al paquete. — CERRADA 2026-11-15 por ADR-076/checks 60-61: log_sha256 + ventana temporal UTC y prohibicion de conversiones naive | 2026-11-15 | proximo lote que anada un proof | cerrada |
| DEUDA-SIN-CUOTAS | P9.8 | diario_sin_cuotas | defect_log crece 30 filas por corrida del validador sin compactación, cuotas ni timeouts; compactar destruiría evidencia (event sourcing del veredicto). Umbral de revisión declarado: ~10⁴ filas. · F15 (Evaluador 14): umbral ~10⁴ cruzado (12505 filas en el zip v13); techo formalizado por ADR-026 §6 (compactar destruiria evidencia); HSM/KMS pasa a evaluacion por errata ADR-022 (T1 activo) | REVISION (O1, 2026-11-18): defect_log 51421 filas (max id 51421); el umbral ~10^4 se cruzo 5x. El diario es append-only y el manifiesto ancla el prefijo (hasta_id + sha256); compactar romperia el ancla (H16). Se re-declara el umbral 10^5 con plazo 2027-01-31; la retencion/rotacion exige ADR propio. | ADR-CHECKPOINT-BLOCKS-1244: medici?n y bloques proceden; retenci?n/archivo quedan reservados. | ADR-HSM-ENTORNO-UMBRAL-1261: 10^5 es el umbral operativo de retención/rotación; el trigger HSM T1 sigue siendo 10^4 y ya cruzado. No hay reinicio ni prórroga de HSM. [CONDICION 1807] el diario no se compacta; la cuota se gobierna por segmentos con raiz firmada y el log completo se conserva. [CIERRE 1808] ADR-SEGMENTACION-DIARIO-1808: sin compactacion destructiva; segmentos con raiz firmada y ancla externa; el log completo se conserva. | 2026-11-03 | politica de segmentacion 1808 | cerrada |
| DEUDA-SIN-IDENTIDAD-DE-OPERADOR | A7 | identidad_de_operador | El motor no distingue operador legítimo de atacante: la clave de firma viaja dentro del perímetro que defiende y las puertas legítimas (changespec + amend + views + manifest) fabrican un paquete VERDE completo con contenido arbitrario (ataque A7; límite ADR-014⑤b demostrado extremo a extremo). Mitigación operativa: el propietario publica el hash del STATE_MANIFEST de cada fase por un canal EXTERNO al paquete; esa cadena es lo único que un poseedor del paquete no puede falsificar. [CONDICION 1807] sin no-repudio de operador; la integridad HMAC/cadena no sustituye la identidad. | 2026-11-03 | condicion: llave externa del Propietario | declarada |
| DEUDA-V52-CUSTODIA-01 | CUSTODIA-01 | custodia_durable | Linaje V5/V5.1 (355/222113dc) irrecuperable: 0/52 BDs; audit_v41 evaporado. Condición de cierre: ninguna (perdido); el congelado evita la 6ª pérdida. [PERMANENTE 1806] linaje V5/V5.1 perdido 0/52 BDs; condicion de cierre: ninguna. El congelado evita la 6a perdida. | 2026-11-11 | permanente | declarada |
| DEUDA-V52-CUSTODIA-02 | CUSTODIA-02 | custodia_durable | H-04 confirmado real: llave hex64 del hijo V6 embebida en prosa → validate ROJO 48/51. Corrección F2: LLAVES/*.txt una línea hex64. | cerrada por ADR-CIERRE-DEUDAS-1135: validate 62/62; ANTI-HARDCODEO 0 bloqueantes; sin reescribir historia. | 2026-11-11 | 2026-11-25 | cerrada |
| DEUDA-V7-CICLO-REGISTRO | V7-R1 | observabilidad | El ciclo G0→G6 se registra en audit_reasoning (28 filas tras V5.2): V7 añade ≥4 filas por tarea hasta cerrar la brecha 12→117 hallazgos. | avance por ADR-AUDIT-RUNNER-1222: paso can?nico con helper idempotente y check prospectivo ?4 filas por TAREA-CICLO-*; umbral #1223. Prueba completa en copia con bater?a 97/97 y F5 conforme. Hist?rico 133 razonamientos/1008 hallazgos (982 sin razonamiento) no se reconstruye; cierre hist?rico reservado. | correcci?n por ADR-AUDIT-RUNNER-CORR-1223: arista a ADR-063 deprecada, ADR-060 enlazada, diagn?stico UTF-8 limpio y dependientes inexistentes filtrados del impacto. Runner prospectivo activo. | instrumento F4 corregido por ADR-F4-EVIDENCIA-1226: A/B copian la evidencia del taller; prueba A/B=0, rollback y vivo intacto. El reintento 189 s?lo ocurre con base verde. [CIERRE 220] helper idempotente registrar_auditoria_ciclo aplicado a TAREA-CICLO-1262/1264/1265/1266/1267 con 4 filas cada una; total 20 filas en audit_reasoning; check prospectivo >=4 por tarea implementado y verde | 2026-11-11 | V7 F10 | cerrada |
| DEUDA-V7-MOTOR-AST | V7-M1 | ley_motor | hash_codigo ancla el módulo completo → churn del árbitro (56/342 = 16,4% medido). Anclar al AST de op_<name>. Condición de cierre: enmienda del motor en un linaje donde el motor sea mutable (en V7 el motor es intocable: 43/43 byte-congelado). | cerrada por ADR-CIERRE-DEUDAS-1135: contract_scan VERDE, 0 drift; AST vigente anclado. | 2026-11-11 | 2026-11-25 | cerrada |
| DEUDA-V7-PROOF-GSH | V7-M2 | ley_motor | battery_proof no liga el proof al estado (gsh == state_hash_before). Condición de cierre: igual — exige motor mutable. | cerrada por ADR-CIERRE-DEUDAS-1135: ADV-POR-CHANGESET VERDE; 0 drift sin declarar. | 2026-11-11 | 2026-11-25 | cerrada |
| DEUDA-V8-HISTORIA-NULL | V8-F2-M2 | observabilidad | 110/304 hallazgos heredados (fases previas al umbral V8) nacieron sin veredicto — ventana: audit_findings.veredicto IS NULL GROUP BY tipo (55 hallazgo, 39 mejora, 7 test, 3 ataque/deuda/techo). No amnistía: deuda nombrada; el check CERTEZA-SIN-NULL los deja fuera de su ventana pero el T.11 del informe los cita. [PERMANENTE 1806] 110 hallazgos heredados sin veredicto; el diario es append-only y no se reescribe. Sin condicion de cierre. | 2026-11-11 | permanente | declarada |
| DEUDA-V82-AVISOS-H7 | 88 avisos H7/H8/H10 en el código vivo (IDs de decisión citados como valores y claves de binding repetidas en el módulo común): advertencias declaradas, no bloqueantes — el gate exige 0 bloqueantes | calidad | además: H7 dominios en docstrings del detector (whitelist con motivo), H10 claves compuestas duplicadas por diseño del diccionario de semillas | O2: plazo 2026-12-01 escrito por la op (antes NULL). | revisada por ADR-WHITELIST-1221: whitelist 0/2?2/2 efectiva; 90?84 avisos H7/H8/H10, 0 bloqueantes. Negativa de clave inexistente, whitelist vac?a y H1 real. No se declara cerrada: no hay predicado de cierre ni aceptaci?n del residual. | reconciliado por ADR-V82-1227: residual actual 84 avisos H7/H8/H10, 2 archivos exentos con motivo, 0 bloqueantes. La whitelist ya es efectiva; el residual no se cierra por decreto y mantiene plazo 2026-12-01. | ADR-V82-CONTEXT-1243: 84 avisos reclasificados por contexto; H10 mantiene negativa de valor real y H8 valida default seguro; prueba integral 97/97. | ADR-V82-H8-SAFE-1245: residual H8 del scanner cerrado; 0 avisos H7/H8/H10. | 2026-11-11 | 2026-12-01 | cerrada |
| GATE-TECHO-DECLARACION | 18 de 61 checks verifican DECLARACION (7 de texto puro: F03/F04/F06/F13/A01/A03/A04; 11 estructurales: F05/F07/F08/F10/F11/F12/F14/A02/DFD-3/DFD-5/NEW-04); 43 verifican CUMPLIMIENTO. El gate no distingue en su mensaje | cobertura | Cierre: elevar los 18 a cumplimiento o marcar cada uno DECLARACION/CUMPLIMIENTO en su linea; mientras el gate declara 18/61 (techo 29.5%) | O3 (techo cruzado): 18 declaracion + 1 vacuo (CAP-02, 0/23 COMPLETA) + 42 cumplimiento efectivo; el 61/61 no se lee como 61 cumplimientos. | O4 (techo medido): 18/61 declaración = 7 texto puro (F03/F04/F06/F13/A01/A03/A04) + 11 estructural (F05/F07/F08/F10/F11/F12/F14/A02/DFD-3/DFD-5/NEW-04); 43 cumplimiento. No se eleva sin prueba nueva; el techo se declara 18/61. | cerrada por ADR-GATE-CLASIFICACION-186: 62 checks etiquetados (18 DECLARACION, 44 CUMPLIMIENTO) en su l?nea. | 2026-11-17 | 2026-11-25 | cerrada |
| GOBERNADOR-SIN-CHECK | el gobernador (checkpoint veraz + pago a/b/c) vive en un script externo; no es check del gate y no tenia fila en debts/capabilities (pieza invisible) | observabilidad | Cierre: integrarlo como check del core o declararlo externo con ventana y evidencia; mientras su verificacion no tiene denominador en el gate | TREN_144 persistido y consumido; continuidad verificada. | 2026-11-17 | 2026-12-31 | cerrada |
| H9-LISTA-NEGRA | H9 detecta comandos POSIX por enumeracion (grep/sed/chmod/tee/find/sha256sum) | calidad | La propiedad es 'comando externo sin guarda de plataforma'. Mientras sea lista, el proximo comando POSIX no listado pasa (md5sum/awk/cut). Cierre: detector por propiedad + negativa md5sum/awk/cut sin guarda -> ROJO; con guarda -> VERDE. | #613: H9 por propiedad AST; 1 violacion real (ps aux en tgd_scanner_contexto) corregida con guarda sys.platform; negativa 4/4 + motor 0 H9 en PROOF_612_H9.log. | 2026-11-17 | 2026-11-20 | cerrada |
| HIJO-CHECK-RUTA-EVAL | el check HIJO-VERIFIED del hijo usa la ruta absoluta /home/z/my-project/eval_f16/cierre/hijo_estado.json; en Windows no existe y el hijo queda 52/53 (el padre sigue 61/61) | portabilidad | Cierre: portar la ruta a relativa/configuracion del hijo y verificar 53/53 en su propia puerta; el manifiesto del hijo ya esta regenerado (GSH e04f33ba). | CIERRE MEDIDO (O5): el check del hijo ya resuelve su registro con ruta relativa (_AQUI_HIJO/04_Evidencia_Correcciones/microtest_scoreboard.json) y usa la funcion robusta (microtest/fases + /08_Hijo/); hijo #19 GSH bcd55d8a, validate 53/53 (exit 0), manifiesto republicado (HMAC 93d1f185); padre 61/61. | 2026-11-18 | 2026-11-25 | cerrada |
| HIJO-MANIFIESTO-VIEJO | 08_Hijo conserva el tgd_manifest.py sin --publicar; una invocacion sin args en el hijo todavia publica | evidencia_anclada | el hijo se regenera desde el padre; hasta entonces su copia conserva el comportamiento viejo; cierre: regenerar y verificar --verificar/no-args | CIERRE MEDIDO (O1): hijo #18 GSH e04f33ba, manifiesto c0ec97f9, 47 contratos; --verificar VERDE y sin-args no escribe (sha identico); el manifiesto del PADRE en el hijo da ROJO; el padre sigue 61/61. | 2026-11-16 | 2026-11-18 | cerrada |
| HISTORIA-CIERRE-655 | el cierre del #655 fue sobrescrito por el #656: la ruta de salida era un literal copiado y el registro no cotejaba la identidad del cierre | deuda | {"comando": "python herramientas_externas/cierre_656_c22.py", "salida": "estado/CIERRE_655.json quedó con changeset 656 (N/N 10, C22 13/13); el cierre del #655 (N/N 9, C19 17/18, faro 0.3913, zip 2e622e07) perdió sus bytes", "alternativas": ["(a) estado/CIERRE_655.out (2516 B): solo los campos visibles, no el JSON completo", "(b) estado/INFORME_CICLO_32.json + PANORAMA_CALIDAD_655.json + registro paso 61: reconstruyen las cifras pero no el orden ni los hashes internos", "(c) TGD_Audit_Package_v6.zip (2e622e07): es el paquete del #655, no el cierre"], "por_que_no": "la ruta de salida era un literal copiado del cierre anterior; el nid no gobernaba la ruta y el registro no cotejaba la identidad del artefacto", "condicion": "CIERRE_655 reconstruido con sha original declarado + guards de identidad en runner y registro + escritor O_EXCL + PROOF_657_PREVENCION + re-firma; validate 62/62", "ventana": "2026-12-15", "precedente": "historia intacta (ADR-015), INTEGRIDAD-DECISION (ADR-050), registro como enforcement (ADR-112)"} | cerrada por ADR-CIERRE-RUNNER-1195: bucle_tren verifica y restaura cierres; prueba de sobrescritura conforme. | 2026-11-20 | 2026-11-27 | cerrada |
| IMPACTOS_NO_VISIBLES_282 | 282 impactos no_visible_por_tipo (215 nodos) sin tipo en el grafo | deuda | {"medicion": "282 filas rol=no_visible_por_tipo (215 nodos) de 21,429 impact_analyses", "resto": "21,147 filas tipadas (tocado/dependiente/dependiente_transitivo) sobre el grafo", "condicion": "tipar o resolver en el ciclo 30; no se borra la historia", "ventana": "2026-11-19 · ciclo 29", "precedente": "C10 1/4; ADR-004 grafo de impacto; H07/OBS-2 verdes"} | avance por ADR-IMPACT-CRIT-1220: 123 filas hist?ricas tipo:criteria (119 nodos) sobre 498 no_visible_por_tipo; predictor corregido y fixture con tocado CRIT sin invisible. No se borra historia; cierre completo pendiente de deudas/metadatos. | reconciliado por ADR-IMPACT-190-1228: 507 filas no_visible_por_tipo (239 nodos); 123 (119 nodos) son tipo:criteria hist?rico. Predictor prospectivo ya no genera nuevas filas de criterio; no se borra historia. Cierre completo sigue pendiente de deudas/metadatos. | ADR-IMPACTO-APLICADOS-1240: filtro aplicado/abortado corregido; persiste el residual hist?rico no visible. [CIERRE 1739] causa prospectiva cerrada: debt_update y meta_set ya no generan no_visible_por_tipo; el residual historico (553 filas/253 nodos) queda como historia, no se borra ni se amnistia | 2026-11-19 | cerrada; residual historico declarado | cerrada |
| JEV-GATE-SIN-LECTORES | C05 PARCIAL: endpoint JEV 401/403 y 0 lectores de gate; la pieza 'JEV integrado al gate' no tenia deuda propia (solo la capability C05) | cobertura_gate | Cierre: integrar C05 al gate con lector y negativa, o exencion declarada con ventana; mientras JEV no decide rutas del gate | cerrada por ADR-JEV-CIERRE-1180: lector advisory, productor v2, mock y calibraci?n real PASA/CUARENTENA con receipts. | 2026-11-17 | 2026-11-26 | cerrada |
| LEYES-0.9158-BLOQUEADO | El compuesto 0,9158 exige 4 leyes y una capacidad más VERDE; ambas decisiones son reservadas | cobertura_gate | Cierre 111-117: 0,9158 de compuesto no alcanzable sin decisión reservada. leyes 257/285 = 0,9018; interconexion 261/285 = 0,9158; funcion 21/23 = 0,9130. Para 0,9158 hacen falta 4 leyes (261/285) Y una capacidad más VERDE (22/23), porque funcion quedaría como MIN en 0,9130. Leyes bloqueadas: BINARY 2/3 entregables sin archivo; IMPACT 86/310 specs sin filas; CONTEXT 1023 changesets sin agente/921 sin sesion; DEBT_EXPIRED PARED-SQL-PROSA vencida; DEBT_UNSIGNED sin dueno/firma; HUMAN_GATE 205 ADRs sin evaluador; PRINCIPLE 2 enmiendas sin nota; COBERTURA 9 specs/11 battery. Capacidad: C23 SIN_JUEZ (7/7 criterios) exige juez independiente; C09 DUPLICADA exige dedup. El tren no espera por reservadas; se registra y se para en 0,9018. | 120: C23-FUNC especificado (#1048). funcion 21/23 = 0,913; el juez de contexto no está implementado; el veredicto C23 sigue reservado. Leyes 259/285 = 0,9088. | 122: C23 COMPLETA/VERDE por JUEZ-C23-001; funcion 22/23 = 0,9565. leyes 259/285 = 0,9088; faltan 2 leyes para 261/285 y el compuesto sigue 0,9088. | 123: 6 techos declarados (BINARY, IMPACT, CONTEXT, HUMAN_GATE, DEBT_UNSIGNED, COBERTURA) con razon/ventana/precedente. leyes 259/285; el compuesto sigue 0,9088; 0,9158 exige 2 EJECUTADO reales, no techos. | Cerrada por ADR-FINAL (ADR-CIERRE-DEUDA-141, #1075): 270/285 leyes, 274/285 interconexión, MURO 15. | 2026-11-24 | 2026-12-31 | cerrada |
| MICROTEST-ONBOARDED-PARCIAL | el test onboardeado del microtest FALLA: contexto parcial (61→59, CAP-05/GATE-PLAN) | deuda | {"comando": "python 04_Evidencia_Correcciones/onboarding/test_microtest_onboardeado.py", "salida": "CASO ONBOARDEADO: FALLO · contexto parcial · 61→59 · regresión [CAP-05, GATE-PLAN] · GSH intacto", "alternativas": ["(a) scoreboard/README: contexto parcial, ok=false", "(b) validate vivo 62/62 no alcanza al staging", "(c) el test copia el taller (parcial) y espera un onboardeado"], "por_que_no": "el staging no es onboardeado y el microtest usa specs que trip CAP-05/GATE-PLAN", "condicion": "reparar staging/contexto y specs; test VERDE onboardeado; MT-CONTEXTO -> C19 18/18", "ventana": "2026-12-15", "precedente": "HIJO-VERIFIED 9/9; README_MICROTEST v11.2; FIX_REPORT_MICROTEST_CONTEXTO"} | cerrada por #661: test onboardeado VERDE y C19 18/18 | 2026-11-19 | 2026-12-15 | cerrada |
| MURO-13-TECHOS | 13 techos ratificados: ANCHOR_STALE, C-MULTIMEDIA_USB-MOD-10, C-MULTIMEDIA_USB-MOD-ACT, C-MULTIMEDIA_USB-MOD-CICLO, CACHE_KEY_AMBIGUOUS, CACHE_STALE, CRIT-067-1, CRIT-068-2, ENTREGA-AUTOCERT-C5, GATE_DOUBLE_MISMATCH, NUMBERING_GAP, ROOT_MISMATCH, SIGNATURE_INVALID | cobertura_gate | MURO con ventana 2026-12-31; no son EJECUTADO ni se amnist?an. Re-verificar con evidencia real. | actualizado por ADR-MANUALES-1191: CRIT-067-1 EJECUTADO con 5 manuales y F11_ops; permanecen 12 techos. | reconciliado por ADR-MURO-1224: censo vivo 7 TECHO_DECLARADO [ANCHOR_STALE, C-MULTIMEDIA_USB-MOD-10, C-MULTIMEDIA_USB-MOD-ACT, C-MULTIMEDIA_USB-MOD-CICLO, ENTREGA-AUTOCERT-C5, NUMBERING_GAP, SIGNATURE_INVALID]; todos con raz?n/ventana/precedente. No son EJECUTADO ni se amnist?an; prerequisitos externos MURO. | ADR-TECHOS-VIGENTES-1233: 7/7 techos con excepci?n activa, firma y ventana 2026-12-31; cobertura y manifiesto los vuelven exigibles. No son EJECUTADO. [REVISION 220] censo vivo: 7 TECHO_DECLARADO (ANCHOR_STALE, C-MULTIMEDIA_USB-MOD-10/ACT/CICLO, NUMBERING_GAP, SIGNATURE_INVALID, ENTREGA-AUTOCERT-C5) + 2 EXC-TECHO con firma (EVIDENCIA-365, TRAZABILIDAD-1102); CRIT-067-1 ejecutado; ventana 2026-12-31 [RE-VENTANA 221] 17 excepciones renovadas con supersede; techos vigentes hasta 2027-03-31 [CIERRE 1741] NUMBERING_GAP EJECUTADO por ADR-NUMBERING-GAP-1741: censo 12 (incluye 198), excepcion retired; quedan 6 techos externos (ANCHOR_STALE, C-MULTIMEDIA x3, ENTREGA, SIGNATURE_INVALID) · 5/6 techos superseded 2026-12-03: C-MULTIMEDIA x3 + ANCHOR_STALE + ENTREGA; queda SIGNATURE_INVALID (llave) | 2026-11-25 | 1 techo: SIGNATURE_INVALID (llave externa) | revisada |
| O2-PRUEBA-DECISIVA | O2: clasificacion aplicada; la negativa decisiva (bateria x2 con NEW-02 VERDE) solo puede ejecutarse tras O3 | evidencia_anclada | dependencia logica O2->O3 declarada; se cierra con las corridas 2 y 3 · cerrada por medicion: RUN2 sha e4db0387… y RUN3 sha 16ae2bc7…, 75/95 con 20 fallas identicas, manifiesto da246b3b… identico antes/despues y --verificar VERDE | 2026-11-16 | 2026-11-17 | cerrada |
| P25.28-LATENCIA-ABSOLUTA | P25.28 exige 50 ms absolutos por rechazo; mide la maquina | reproducibilidad_prevuelo | Una corrida dio max 334.265 ms y la re-ejecucion 5.688 ms. Propiedad: si es responsividad absoluta, el umbral va contra baseline anclada por sha, no contra la mediana de la propia corrida; si es outlier, umbral relativo o aviso declarado. Prohibido re-ejecutar hasta que pase: una sola corrida decide. | CIERRE POR DECISION DEL PROPIETARIO (2026-11-18): P25.28 pasa a aviso no bloqueante (metrica de maquina, no invariante); el test imprime max/media y AVISO. Medido 61.969 ms max / 17.604 media en la corrida completa y 5.004 ms max aislado. La deuda de clase mide trabajo, no tiempo. | 2026-11-17 | 2026-11-20 | cerrada |
| P25.28-MEDIR-TRABAJO | el aviso no bloqueante deja el tiempo como metrica; falta medir TRABAJO por rechazo (nodos visitados, ops, queries) para detectar regresiones reales | reproducibilidad_prevuelo | Cierre: instrumentar el trabajo por rechazo y anclar un baseline; el tiempo queda como aviso. Decision del Propietario 2026-11-18. | #621: tgd_trabajo mide nodos/ops/queries; P25.28 aserta 10 rechazos con ops=1, nodos>=3, queries>=1; latencia aviso; sandbox2 A==B. | 2026-11-18 | 2026-12-15 | cerrada |
| PARED-SQL-PROSA | La pared aplica reglas de SQL y de rutas del motor al TEXTO de la decision | inconsistencia_pared_puerta | Un ADR no puede nombrar el archivo que corrige: #563 fue rechazado por PREFLIGHT_SQL_EN_SPEC/PREFLIGHT_RUTA_PROTEGIDA y se reescribio la prosa para pasar. Es la clase B5 (citar vs ejecutar). Cierre: la regla se aplica a operations, no a prosa; negativa en ambos lados; medir el alcance antes. Perimetro de seguridad: solo se presenta al Propietario. | PARED-SQL-PROSA cerrada 2026-11-24 (#1047): R8/R9 se aplican a operations; la prosa documental puede citar SQL/rutas; P25.9/10/11 con negativa en ambos lados; batería 97/97. | 2026-11-17 | 2026-11-20 | cerrada |
| PROOF-NOMBRE-REUTILIZADO | el preflight acepta un battery_proof.log cuyo nombre ya esta anclado por otro changeset: reutilizarlo reescribe la evidencia historica (BATTERY_O1_F11B.log, sha 54db2c21 del #571, paso a b8b7d812 al usarlo como baseline de #590); el ADV lo caza despues, no la puerta | evidencia_anclada | Cierre: la puerta rechaza un log ya citado por otro changeset_spec (guard) o exige nombre nuevo por changeset; sandbox2 y negativa (nombre repetido -> aborta). Mientras: cada changeset usa un nombre de log nuevo. Reparado el #571 restaurando los bytes exactos desde sandbox/P1E y moviendo el baseline a BATTERY_O1_AST_BASE.log. | CIERRE MEDIDO (O2): el guard #594 rechaza el log ya anclado del #571 (PREFLIGHT_BATTERY_LOG_REUTILIZADO) y acepta un nombre nuevo; los fixtures usan nombres unicos (#596/#597). La condicion de cierre se cumple. | 2026-11-18 | 2026-11-25 | cerrada |
| PROOF-RANCIO-FIXTURES | los fixtures reutilizaban BATTERY_O6.log (vivo #573) como battery_proof; la ventana de frescura lo rechazaba | evidencia_anclada | el fixture ahora escribe _oa_proof.log sintetico en su copia (diseno aceptado) y el changeset usa la corrida real BATTERY_P1.log; el finding cita el changeset. Cierre: 4 targets post-amend + bateria completa, sin ADVERSARIAL_SIN_BATERIA/ADV_DRIFT/ADV_PROOF_RANCIO | 2026-11-17 | 2026-11-18 | cerrada |
| PROOF-UTF16-POWERSHELL | el agente capturo BATTERY_P1B_F11D.log en UTF-16 por redireccion PowerShell y calculo el log_sha256 sobre esos bytes; la conversion posterior a UTF-8 rompio el enlace proof-spec del #581 | evidencia_anclada | el juez fue hecho encoding-aware (encoding declarado o BOM) como remedio unico; el sha sigue sobre bytes crudos. Cierre: toda captura nueva se hace en UTF-8 y el sha se calcula DESPUES de la conversion; los negativos UTF-16 sin [CONFORME] y sha distinto siguen ROJO (CRIT-016-1) | CIERRE MEDIDO (O2): el encoding UTF-16 ya no rompe el proof: el juez lee battery_proof.encoding/BOM y el sha va sobre bytes (ADR-098/CRIT-016-1); el guard PROOF-NOMBRE #594 impide reutilizar un log anclado; la captura nueva es UTF-8 y el sha se calcula DESPUES de convertir. Los negativos N1/N2 siguen ROJO. | 2026-11-17 | 2026-11-24 | cerrada |
| RECIBO-EXTERNO-AUSENTE | LEY 9: el zip de auditoria no tiene recibo externo verificable (archivo_id o ruta de descarga con sha256); solo existe el criterio ENTREGA-AUTOCERT-C5 | evidencia_anclada | Cierre: recibo del canal externo o decision del Propietario (RESERVADO); mientras el paquete no se declara entrega · CERRADA 2026-12-03: release GitHub v21-audit-16cd5296, asset 824858199, sha256 3c37eafb3e5af65611dba8807be8d2e452cfbeae3922501bd43462171ffc7fdf, descarga verificada | 2026-11-17 | reservado (Propietario) | cerrada |
| TECHO-CICLO-1262-HASH | hash de salida no persistido (A13-N05) | techo_declarado | {"finding": "CICLO-220-TAREA-CICLO-1262", "sha256": "42e7436524771b0485d4cf48f6c047e54e1e5f67b3b45295267635f8abbf736f", "razon": "la salida de integration_v15_real.py no se persistio como archivo; el log PRE tiene sha 65064810..., distinto del salida_hash", "ventana": "2026-12-02 · ciclo 221", "precedente": "A13-N06"} | 2026-12-02 | 2027-12-31 | cerrada |
| TECHO-EVIDENCIA-365 | techo de la serie estricta | techo_declarado | {"metrica": "evidencia_estricta", "razon": "365 sin log_ref: 87 con log + 183 candidatos (169 archivo/14 prosa) + 182 no-archivo; reescribir antes es prohibido", "ventana": "2026-11-19 \u00b7 ciclo 18", "precedente": "A13-N06; 7 techos de hash; H18 evidencia viva"} | 2026-11-19 | 2026-12-31 | cerrada |
| TECHO-HASH-ENC-P1B | BATTERY_P1B_F11D.log (TEST-P1B-581) | techo_declarado | {"findings": ["TEST-P1B-581"], "sha256": "f60643ebdfa357928ded5716b3b586d7bb8f421152156dcce846c2ba4e3af366", "razon": "log convertido UTF-16->UTF-8 tras el finding; los bytes f60643eb no existen; reconstruirlos seria fabricar evidencia", "ventana": "#581 (P1B)", "precedente": "A13-N06; 110 hashes NULL pre-V7; 47 tokens §9"} | 2026-11-18 | 2026-12-31 | cerrada |
| TECHO-HASH-ENC-P1D | BATTERY_P1D_F10.log (TEST-P1D-586) | techo_declarado | {"findings": ["TEST-P1D-586"], "sha256": "d84b4e1f4051f54d291f1c57d448781abc3a27d01f8ec782f6aa5d7c90aa078a", "razon": "log convertido UTF-16->UTF-8 tras el finding; los bytes d84b4e1f no existen; reconstruirlos seria fabricar evidencia", "ventana": "#586 (P1D)", "precedente": "A13-N06; 110 hashes NULL pre-V7; 47 tokens §9"} | 2026-11-18 | 2026-12-31 | cerrada |
| TECHO-HASH-F84S2 | BATTERY_F84S2_EXTRACTORES.log (CS499) | techo_declarado | {"findings": ["TEST-F22-Q-V8.4-CS499"], "sha256": "248643cdae74dc7d40e0be60541e4b31ec07318bbd457c5eae26b62341109270", "razon": "las 114 copias dan 574fd8d2; los bytes 248643cd no existen en el arbol; reconstruirlos seria fabricar evidencia", "ventana": "#499 (F22-Q-V8.2)", "precedente": "A13-N06; 110 hashes NULL pre-V7; 47 tokens §9"} | 2026-11-18 | 2026-12-31 | cerrada |
| TECHO-HASH-H18-C2D2 | BATTERY_C2_FIX_D2.log (A1A10 + ADVERSARIAL) | techo_declarado | {"findings": ["TEST-F22-Q-V8.5-A1A10", "HALLAZGO-F22-Q-V8.5-ADVERSARIAL-INERCIAL"], "sha256": "66cc8d8e8a72a6f60d6fc2cb3bafad2c61d3a6ef0e514c3aea3e59e077618f5d", "razon": "evidencia viva: 81 copias dan f29b6714; el hash 66cc8d8e es del momento de la cita", "ventana": "#583/#585 (C2 FIX D2)", "precedente": "A13-N06; 110 hashes NULL pre-V7; 47 tokens §9"} | 2026-11-18 | 2026-12-31 | cerrada |
| TECHO-HASH-H18-MAPAB | estado/MAPA_B.json (TEST-MAPB-589) | techo_declarado | {"findings": ["TEST-MAPB-589"], "sha256": "36efceaaa581d61a24a34e061391580b1bc52bd3e8adca5e524b78a192beb360", "razon": "MAPA_B cambio legitimamente por #607/O0; el hash 36efceaa es del momento de la cita", "ventana": "#589 (MAPA_B)", "precedente": "A13-N06; 110 hashes NULL pre-V7; 47 tokens §9"} | 2026-11-18 | 2026-12-31 | cerrada |
| TECHO-HASH-H18-PATTERN | estado/PAT_NEG_LADOS.json (PATTERN) | techo_declarado | {"findings": ["TEST-LOTE2-PATTERN-ESTRUCTURAL"], "sha256": "bc81f01f02e1ad64d8c33e40bd46b60666a3d66f6f41cb8c8b48c534492ce3ca", "razon": "evidencia viva: el JSON cambio tras la cita; el hash bc81f01f es del momento", "ventana": "#589 (LOTE2 PATTERN)", "precedente": "A13-N06; 110 hashes NULL pre-V7; 47 tokens §9"} | 2026-11-18 | 2026-12-31 | cerrada |
| TECHO-TRAZABILIDAD-1102 | trazabilidad B3: 13 prosas irrecuperables | techo_declarado | {"metrica": "trazabilidad", "razon": "13 de 183 candidatos B3 son prosa hist?rica sin archivo ni sha; no se fabrica evidencia", "ventana": "2026-11-24", "precedente": "A13-N06/ADR-143", "plazo": "2026-12-31"} | 2026-11-24 | 2026-12-31 | cerrada |
| TECHO-TRAZABILIDAD-147 | trazabilidad B3: 12 prosas irrecuperables | techo_declarado | {"metrica": "trazabilidad", "razon": "12 de 183 candidatos B3 son prosa histórica sin archivo ni sha; no se fabrica", "ventana": "2026-11-24", "precedente": "A13-N06/ADR-143", "plazo": "2026-12-31"} | corregido por ADR-SUPERSEDE-TECHO-155: 13 prosas medidas, no 12. | corregido por PROOF_CORRECCION_166: 13 de 183 candidatos B3 son prosa hist?rica sin archivo ni sha; raz?n, ventana 2026-12-31 y precedente A13-N06. | 2026-11-24 | 2026-12-31 | cerrada |
| VERIF-REG-AUSENTE | el registro append-only de verificaciones de 10 campos (codigo, comando, salida+sha256, ventana, ts_utc, gsh_antes→gsh_despues, changeset_id, ubicacion persistente, lado FN/FP/ANTI, profundidad/denominador) NO existe: grep VERIF_REG/registro_verificacion vacio en el motor | observabilidad | Cierre: crear el registro append-only fuera de la copia + guarda fail-closed VERIF_REG_PREVIA_AUSENTE + bootstrap declarado; sandbox2 y negativa (paso N+1 sin la entrada N -> aborta). Mientras: la evidencia vive en estado/ y logs, sin sha de registro. | CIERRE MEDIDO (O4/B): registro append-only en registro/VERIFICACIONES.jsonl (9 entradas 0..8, cadena prev_sha/entry_sha); la puerta #599 exige verif_paso N con la entrada N-1 y aborta VERIF_REG_AUSENTE/CORRUPTA/PREVIA_AUSENTE; bootstrap declarado en la entrada 0; negativas ejecutadas (ENF_SANDBOX.json). Las specs sin verif_paso no se tocan: las negativas existentes siguen. | #610: append resuelve la salida desde 3 cwd (R/taller/estado), prefiere el candidato con sha coincidente y aborta VERIF_REG_SALIDA_AUSENTE / VERIF_REG_SALIDA_SHA; negativa en estado/O610_APPEND_NEG.json (5/5 casos). | 2026-11-17 | 2026-11-25 | cerrada |

## Diario de transacciones (event sourcing)

| # | Motivo | Cambios | Estado | Hash antes → después |
|---|---|---|---|---|
| 1 | Siembra del estado original TGD 2.0 (pre-auditoría), transcrita de la tríada PDF | 0 | aplicado | `0577e559eb… → 0577e559eb…` |
| 2 | DEMO adversarial del Hacker: FK rota | 0 | abortado | `0577e559eb… → 0577e559eb…` |
| 3 | ABORT: UNIQUE constraint failed: criteria.code | 0 | abortado | `0577e559eb… → 0577e559eb…` |
| 4 | Remediación de auditoría: 14 fallos + 4 fallas + 2 decisiones de diseño (TGD_06) | 20 | aplicado | `0577e559eb… → aa49f2c36a…` |
| 5 | Contract-First: regeneración AST de contratos | 9 | aplicado | `aa49f2c36a… → b2abf72cda…` |
| 6 | Publicación de vistas (P7/P9): tríada + mermaid + doc DB + README | 10 | aplicado | `b2abf72cda… → b2abf72cda…` |
| 7 | Contract-First: regeneración AST de contratos | 9 | aplicado | `b2abf72cda… → b2a94bb5a9…` |
| 8 | Publicación de vistas (P7/P9): tríada + mermaid + doc DB + README | 10 | aplicado | `b2a94bb5a9… → b2a94bb5a9…` |
| 9 | Reempaquetado para auditoría externa: re-anclaje de rutas de contratos al layout del paquete (01_Motor_SSoT); ejecutado por el empaquetador, refrescado y verificado después por el propio motor | 9 | aplicado | `b2a94bb5a9… → 81e634eb5a…` |
| 10 | Contract-First: regeneración AST de contratos | 9 | aplicado | `81e634eb5a… → 81e634eb5a…` |
| 11 | Publicación de vistas (P7/P9): tríada + mermaid + doc DB + README | 10 | aplicado | `81e634eb5a… → 81e634eb5a…` |
| 12 | ABORT tgd_amend: FOREIGN KEY constraint failed | 0 | abortado | `81e634eb5a… → 81e634eb5a…` |
| 13 | ABORT tgd_amend: FOREIGN KEY constraint failed | 0 | abortado | `81e634eb5a… → 81e634eb5a…` |
| 14 | ABORT tgd_amend: CHECK constraint failed: tipo_arista IN ('autoriza','implementa','valida','afecta','deriva') | 0 | abortado | `81e634eb5a… → 81e634eb5a…` |
| 15 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_validate.py excede límites: FILE_TOO_LARGE(exports): 31 > 30 | 0 | abortado | `81e634eb5a… → 81e634eb5a…` |
| 16 | Remediación de la auditoría externa v2 (informe NOT_CERTIFIED): enmienda retrospectiva H03 (ADR-012), declaración de escritores reales (ADR-013), correcciones de rutas H04/H05, grafo de impacto completo H06/H07, escritores H08, criterios del diccionario H10, deudas declaradas H11/H12/H15 y entidades H06/N01. Aplicada por tgd_amend.py en UNA transacción atómica. | 35 | aplicado | `81e634eb5a… → dd6643c037…` |
| 17 | Auto-corrección transparente de la remediación v2: (a) H04 — label_deprecate de la v2 deprecó AMBAS filas de 'enmienda pendiente' cuando solo la duplicada #66 debía decaer; se reactiva la #65 (original de la siembra); (b) H05 — flow_route_add insertó el flujo #83 D3→P2.3 cuando el flujo #40 ya estaba activo (solo faltaba la etiqueta de figura); el flujo duplicado #83 decae. El multiconjunto de rutas queda exacto y el error de la v2 queda registrado en changesets, no maquillado. | 3 | aplicado | `dd6643c037… → fcdb7cefe2…` |
| 18 | Re-anclaje de contratos tras las ediciones de remediación del motor v2 (checks H01-H08 en tgd_checks_v2.py, operador de enmienda tgd_amend.py, generador con contadores vivos H09, guard TX_OWNER H02, cotejo de rutas en tgd_dict_check.py): PDR-011 Paso 3 — contratos regenerados por AST dentro de la transacción. Las ediciones de código están autorizadas por ADR-012, redactada y aplicada ANTES (changeset #16). | 1 | aplicado | `fcdb7cefe2… → 20cd81437f…` |
| 19 | Re-anclaje de contratos tras el ajuste del chequeo 4 de tgd_dict_check.py (fan-out con deuda declarada = advertencia, Regla de Oro 3: no se rompe el Nivel 1 re-enrutando flujos cardinales) y la restauración de import re. Autoriza ADR-012 (changeset #16). | 1 | aplicado | `20cd81437f… → 43c7b774aa…` |
| 20 | Re-anclaje de contratos tras el ajuste del chequeo 4 de tgd_dict_check.py (fan-out con deuda declarada = advertencia, Regla de Oro 3: no se rompe el Nivel 1 re-enrutando flujos cardinales) y la restauración de import re. Autoriza ADR-012 (changeset #16). | 1 | aplicado | `43c7b774aa… → 2e52348f3a…` |
| 21 | Re-anclaje de contratos tras el ajuste del chequeo 4 de tgd_dict_check.py (fan-out con deuda declarada = advertencia, Regla de Oro 3: no se rompe el Nivel 1 re-enrutando flujos cardinales) y la restauración de import re. Autoriza ADR-012 (changeset #16). | 1 | aplicado | `2e52348f3a… → 845ffab7be…` |
| 22 | Fase 4 — verdad antes que el código: ADR-014 (límites y alcance declarados del taller) y ADR-015 (raíz de confianza del motor: guard total de 18 tablas, token de sesión TX_OWNER nonce:HMAC-SHA256, sello PRAGMA application_id, manifiesto firmado) redactadas y aplicadas ANTES de editar el código del motor, según el precedente ADR-012. Incluye la enmienda del criterio DELETE_PHYSICAL que habilita el event sourcing del grafo de dependencias. | 6 | aplicado | `845ffab7be… → 215cabe7d9…` |
| 23 | Fase 4 — remediación estructural de las 11 incongruencias del informe de auditoría fase 3: (1) romper el ciclo PDR-011↔ADR-012 del grafo de impacto; (2) declarar los pseudo-nodos TGD y 'entrada del ciclo' como entidades del SSoT (fin de las whitelists hardcodeadas); (3) conectar los huérfanos E1 y ARQ-JEFE al grafo; (4) reconectar el escritor primario de D6 (P6.3, flujo de veredicto nivel 2 que faltaba frente al cardinal nivel 1); (5) actualizar deudas (H15 revisada con HMAC declarativo, N03 cerrada, H12 con cotejo por proceso). Aplicada con el motor ADR-015: token TX_OWNER nonce:HMAC, guard total y sello de procedencia. | 8 | aplicado | `215cabe7d9… → 85fd886a6e…` |
| 24 | Fase 4 — PDR-011 Paso 3: re-anclaje de los contratos AST tras las ediciones del motor ADR-015 (guard total y token en tgd_common/tgd_amend/tgd_apply_change/tgd_generate_views/tgd_contract_scan, checks H01/H02/H06/H07/H08 reforzados + NEW-01/NEW-02 en tgd_checks_v2, validador con lectura query_only y diario por sesión, manifiesto firmado, lectores query_only en tgd_dict_check, generador sin whitelists con límites ADR-014 en el README, y el empaquetador nuevo tgd_package.py). Las ediciones de código están autorizadas por ADR-014 y ADR-015, redactadas y aplicadas ANTES (changesets #22 y #23). | 1 | aplicado | `85fd886a6e… → d8ac84aa88…` |
| 25 | Fase 4 — re-anclaje de contratos tras reparar dos defectos propios del empaquetador tgd_package.py, detectados por su propia aceptación fail-closed (nada se empaquetó): (1) la construcción del comando unía el script con su flag como ruta (os.path.join con argumentos de línea de comandos) y la corrida de contract_scan abortaba; (2) la batería adversarial escribía el .json pero no el .log que el MANIFEST referencia. Ningún cambio estructural: solo código del motor bajo ADR-015/ADR-014. | 1 | aplicado | `d8ac84aa88… → 2c7bc2adb2…` |
| 26 | ABORT tgd_amend: 'decision_id' | 0 | abortado | `2c7bc2adb2… → 2c7bc2adb2…` |
| 27 | Fase 5 — verdad antes que el código (ADR-012): enmiendas ADR-014 (límite ⑤b SIN-IDENTIDAD-DE-OPERADOR con mitigación de canal externo, ⑤c DIARIO-RESIDUAL, ⑥ sin cuotas) y ADR-015 (ancla de diarios en el manifiesto firmado: prefijo append-only de defect_log + ssot_meta sin TX_OWNER + tabla views; validador sin re-evaluación ni falso ROJO; snapshot TOCTOU; veredicto estructurado ante esquema ilegible; H02 con ids sin huecos; NEW-01 sin filtro de tablas; H01 bidireccional con amnistía acotada). Registra 8 criterios con código estable y 4 deudas nuevas (H16, SIN-CUOTAS, OPS-MUERTAS, SIN-IDENTIDAD-DE-OPERADOR). AUTORIZA las ediciones de motor de los cambiosets #28–#32 (handoff del Auditor 5, plan 06_PLAN_IMPLEMENTACION_PROPUESTO). | 4 | aplicado | `2c7bc2adb2… → 53aa5c8911…` |
| 28 | Fase 5 · paso 1 (DIARIO-JUEZ-FALSO-ROJO, P1.8/INC-1/2 del Auditor 5): tgd_validate.py deja de re-ejecutar los 30 checks sobre la conexión de escritura con la sesión TX_OWNER abierta — el diario defect_log se escribe con los resultados YA CALCULADOS del pase de solo lectura y la sesión de escritura solo envuelve los INSERT. Con ello ninguna corrida del validador añade un ROJO falso de NEW-01 y el manifiesto regenerado deja de autocontradecirse (ultimo_veredicto_por_hallazgo.NEW-01 = VERDE). Autorizada por la enmienda ADR-015 del changeset #27 (verdad antes que el código, ADR-012); re-anclaje de contrato en este mismo changeset (criterio DIARY_FROM_READONLY_PASS). | 1 | aplicado | `53aa5c8911… → 1d892e8d6e…` |
| 29 | Fase 5 · paso 2 (DIARIO-JUEZ-SIN-ANCLA, A4/A10-redo/P3.5 del Auditor 5): el manifiesto firmado gana el bloque anclajes.diarios — defect_log por PREFIJO append-only (hasta_id + sha256 de las filas id <= hasta_id; el apéndice posterior queda como residuo declarado ⑤c/DEUDA-H16), ssot_meta completa excluyendo la fila transitoria TX_OWNER, y la tabla views completa (cierra también el vector F07). NEW-02 coteja las tres anclas y reporta DIARIO_ANCLA_ROTA / META_ANCLA_ROTA / VIEWS_ANCLA_ROTA; el diario del juez ya no puede reescribirse por debajo de la frontera sin re-firmar. tgd_common agrega hash_tabla_where (misma serialización canónica que hash_tabla, que ahora delega); tgd_package agrega la prueba P11-DIARIO-ANCLADO (batería 11/11) y pasa la evidencia a tgd_logs_v5_fix. El hash de ESTADO no cambia por las anclas (viven en el manifiesto, no en el dump canónico — H09 preservado). Autorizada por la enmienda ADR-015 del changeset #27; re-anclaje de contrato en este mismo changeset (ADR-012). | 1 | aplicado | `1d892e8d6e… → 2a44871c58…` |
| 30 | Fase 5 · paso 3 (TOCTOU-SIN-SNAPSHOT, A8/P9.7 del Auditor 5): tgd_validate.py abre una transacción de lectura (BEGIN) al iniciar el cotejo y la cierra (COMMIT) al terminar los 30 checks, de modo que todos comparten UN único snapshot de WAL (el lector no bloquea escritores ni ve sus commits), y recalcula el hash de estado al final: si difiere del impreso al inicio, emite ROJO explícito STATE_CHANGED_MID_VALIDATION y registra el evento en el diario (event sourcing). Cierra la clase completa: un commit concurrente ya no puede producir un veredicto que mezcle estados. Autorizada por la enmienda ADR-015 del changeset #27 (criterio STATE_CHANGED_MID_VALIDATION); re-anclaje de contrato en este mismo changeset (ADR-012). | 1 | aplicado | `2a44871c58… → 01d65bc7ba…` |
| 31 | Fase 5 · paso 4 (H02-CIEGO-A-ABORTADOS + NEW-01-CIEGO-A-TABLAS-BORRADAS, A2/A13b/P1.4/P2.6 del Auditor 5): (a) H02 verifica además que los ids de changesets son consecutivos desde 1 sin huecos (CHAIN_ID_GAP) — borrar un changeset ABORTADO no rompía la cadena de hashes (before==after) y era invisible hasta re-firmar; la marca de agua AUTOINCREMENT (sqlite_sequence) cubre también el borrado por la cola; (b) NEW-01 construye el inventario esperado SIN filtrar por existencia de tabla y reporta GOVERNED_TABLE_MISSING — DROP TABLE es DDL no guardado y el filtro hacía que faltaran a la vez presentes y esperados, dejando la detección entera en H02. Autorizada por la enmienda ADR-015 del changeset #27 (criterios CHAIN_ID_GAP y GOVERNED_TABLE_MISSING); re-anclaje de contrato en este mismo changeset (ADR-012). | 1 | aplicado | `01d65bc7ba… → 5cc3738d46…` |
| 32 | Fase 5 · paso 5 (H01-VISTA-EXTRA-CIEGA + VALIDADOR-SIN-VEREDICTO-TRAZA, A6/A12/P4.4/P2.5 del Auditor 5): (a) H01 coteja las claves en AMBOS sentidos — un archivo .md/.mmd en disco sin publicación en la tabla views es ROJO con código propio VIEW_UNPUBLISHED_FILE (antes solo se comparaban los publicados y un archivo extra era invisible para H01, cubriéndolo únicamente NEW-02); (b) la amnistía de contadores de H01 (_solo_diferencia_contadores) queda ACOTADA a las líneas exactas de contadores de diarios (decisión D3, vector F06: el patrón '| \d+ |' reconciliaba cualquier celda numérica editada a mano); (c) tgd_validate.py envuelve main() en try/except que imprime 'VEREDICTO: ROJO — esquema ilegible: …' y sale con exit 1 ante un esquema malformado, en vez de un traceback sin veredicto (fail-closed estructurado). Autorizada por la enmienda ADR-015 del changeset #27 (criterios VIEW_UNPUBLISHED_FILE y STATE_CHANGED_MID_VALIDATION); re-anclaje de contrato en este mismo changeset (ADR-012). | 1 | aplicado | `5cc3738d46… → 0cf6a931ce…` |
| 33 | Fase 5 · auto-superación (cláusula del handoff: el Diseñador 5 debe buscar defectos FUERA del handoff). Dos defectos nuevos con evidencia reproducible: (NEW-A) EVIDENCIA-SIN-ANCLA — los archivos de evidencia ESTABLE de 04_Evidencia_Correcciones (FIX_REPORTs, changespecs, logs de fases cerradas, STATE_MANIFEST histórico, TGD_06) no estaban anclados por ningún check: reescribir FIX_REPORT_PHASE_4.json dejaba el validador en VERDE 30/30 (log NEW-A_v5.log); se anclan en el manifiesto firmado (anclajes.evidencia, verificación en NEW-02 con código EVIDENCIA_ANCLA_ROTA), dejando fuera la evidencia VIVA tgd_logs_v5_fix que crece tras cada firma (DEUDA-H18, análoga a H16 para el diario). (NEW-B) AMNISTÍA-SIN-ANCLA-$ — los patrones de la amnistía acotada (D3) admitían inyección de texto tras los contadores de la línea 'Contadores al render' (H01 VERDE, log NEW-B_v5.log); los patrones quedan anclados a la línea completa. Autorizada por la enmienda ADR-015 del changeset #27; re-anclaje de contrato en este mismo changeset (ADR-012). | 3 | aplicado | `0cf6a931ce… → 79489076cf…` |
| 34 | Fase 5 · auto-superación, segunda vuelta (vector NEW-B, iteración sobre el fix del changeset #33): la amnistía de contadores de H01 (_solo_diferencia_contadores) exigía que UNA de las dos líneas de cada diferencia casara con el patrón de línea de contadores (OR) — cualquier línea de disco modificada cuya contraparte regenerada fuera limpia quedaba amnistiada (inyección de sufijo en 'Contadores al render', H01 VERDE, log NEW-B_v5.log). Ahora se exigen AMBAS líneas (AND): en la deriva legítima de H09 disk y regen son ambas líneas de contadores bien formadas que solo difieren en los números; cualquier otra modificación es ROJO. Autorizada por la enmienda ADR-015 del changeset #27; re-anclaje de contrato en este mismo changeset (ADR-012). | 1 | aplicado | `79489076cf… → a86989f850…` |
| 35 | Fase 6 — verdad antes que el código (ADR-012): enmiendas ADR-014 (superficie anclada extendida: registro de publicaciones y pliego del auditor; mitigación ⑤b a los TRES valores del canal externo tras NEW-C; cláusula 7 con residuales nombrados) y ADR-015 (bijection VIEW_PUBLICATION_BIJECTION en H01, puerta canónica PUERTA_NO_CANONICA en el guard de views, ancla de instrucciones INSTRUCCIONES_ANCLA, protocolo de publicación atómica PROTOCOLO_PUBLICACION con n_publicadas cotejable por NEW-03, veredicto estructurado VEREDICTO_ESTRUCTURADO_HERRAMIENTAS) + ADR-016 nuevo (núcleo limpio e instalación gobernada, FASE F: CORE_LIMPIO y ONBOARDING_AUTORIZADO). Registra 8 criterios con código estable, 1 deuda nueva (DEUDA-H20 CORE-LIMPIO-ROJO-ESPERADO), extiende DEUDA-H18 (evidencia viva pasa a tgd_logs_v6_fix, tgd_logs_v5_fix queda congelada bajo ancla) y 2 aristas para ADR-016. AUTORIZA las ediciones de motor de los changesets #36–#41 (handoff del Auditor 6, PLAN_IMPLEMENTACION_PROPUESTO_V6). | 8 | aplicado | `a86989f850… → f5ebcf333e…` |
| 36 | Fase 6 · NEW-C (VISTA-FALSA-PUBLICADA, prioridad 1 del handoff del Auditor 6): (a) H01 pasa de cotejo archivo a archivo a BIYECCIÓN — el conjunto publicado en views (última publicación por ruta canónica) == conjunto regenerable por generar_contenidos == archivos presentes en disco de CUALQUIER extensión (VIEW_PUBLICATION_BIJECTION: entradas phantom D1/S3, archivos ajenos y canónicas ausentes son ROJO); (b) puerta canónica — el guard de la tabla views exige tgd_vista_ruta_valida(NEW.ruta) en INSERT/UPDATE (PUERTA_NO_CANONICA): fail-closed en la base, no solo en el check; (c) normalización de rutas del motor (C.ruta_publicada_canonica) que NO colapsa rutas anidadas (cierra además la colisión de clave canónica hallada en auto-superación); (d) amnistía aritmética (AMNISTIA_ARITMETICA, C5b): changesets y views exactos disco↔regeneración y defect_log == filas del prefijo anclado en el manifiesto firmado; (e) generar_contenidos aborta si su conjunto ≠ VISTAS_CANONICAS (RUTA_CANONICA_DRIFT). Autoriza ADR-015 (7)/(9) enmendado en #35. Re-ancla contratos en la misma transacción (contract_sync, ADR-012). | 1 | aplicado | `f5ebcf333e… → 735dfea482…` |
| 37 | Fase 6 · NEW-D (PLIEGO-REPROGRAMABLE, prioridad 2 del handoff): la orden de trabajo del auditor (00_Instrucciones_Auditor/README_AUDITOR.md + MANIFEST.json del paquete) y el FIX_REPORT_PHASE_6.json de la raíz viajan bajo firma en anclajes.pliego (INSTRUCCIONES_ANCLA): reescribir el pliego o falsificar la prueba de aceptación sin re-firmar es ROJO — el paquete ya no puede reprogramar al siguiente juez (vector S1). El MANIFEST.json del paquete se ancla COMO ARCHIVO regenerándolo con números reales en cada empaquetado. Además la exclusión de evidencia viva pasa a lista (EVID_VIVAS): tgd_logs_v5_fix se congela y queda BAJO ancla como historia estable (fase 5 cerrada), la viva de la fase 6 es tgd_logs_v6_fix. Autoriza ADR-016 (2) enmendado en #35. Re-ancla contratos en la misma transacción. | 1 | aplicado | `735dfea482… → 6b8c23253b…` |
| 38 | Fase 6 · PROTOCOLO_DE_PUBLICACION (C5b: 'vista publicada miente sobre el estado + re-firma'): la publicación es ATÓMICA y la puerta tgd_manifest.py rehusa firmar (STALE_PUBLICATION) si las vistas en disco no son la regeneración del estado actual — biyección exacta de rutas y, para TGD_07, contadores VIVOS (changesets/defect_log/views exactos; congelar contadores a valores falsos ya no es publicable). Además NEW-03 (validador): ancla publicaciones n_publicadas/n_rutas_distintas cotejada contra el registro vivo y contra el conjunto canónico (PUBLICATION_REGISTRY_MISMATCH). El validador pasa a 31 verificaciones. Autoriza ADR-015 (7)/(9) enmendado en #35. Re-ancla contratos en la misma transacción. | 1 | aplicado | `6b8c23253b… → 50f45c8937…` |
| 39 | Fase 6 · cierre del handoff, parte 1 (S2 + pruebas permanentes): (a) tgd_dict_check.py y tgd_contract_scan.py --verificar emiten VEREDICTO ESTRUCTURADO ante un esquema malformado (SCHEMA_ILEGIBLE / COTEJO_IMPOSIBLE, exit 1 sin traceback) — la v5 moría con traceback y el exit 1 quedaba sin causa legible (S2, Fase D heredada); (b) batería adversarial ampliada de 11 a 16 pruebas: P12 NEW-C (vista falsa publicada: PUERTA_NO_CANONICA en sesión legítima, STALE_PUBLICATION en la puerta, VIEW_PUBLICATION_BIJECTION tras bypass total + re-firma con la clave — vector D1), P13 NEW-D (reprogramar al juez: README_AUDITOR + prueba de aceptación falsificada → INSTRUCCIONES_ANCLA — vector S1), P14 anclas permanentes (META_ANCLA_ROTA / EVIDENCIA_ANCLA_ROTA / VIEWS_ANCLA_ROTA sin re-firmar), P15 auto-superación (colisión de clave canónica 'mermaid/mermaid/' con re-firma), P16 S2 (esquema malformado → veredicto estructurado en los dos cotejos). Autoriza ADR-016 (3)/(4) enmendado en #35. Re-ancla contratos en la misma transacción. | 1 | aplicado | `50f45c8937… → d42f4df8cc…` |
| 40 | Fase 6 · Fase F (DEUDA-H20, núcleo reutilizable): (a) nuevo tgd_sanitize.py (Vaciador de Core) — produce TGD_Core_Clean.zip a partir del paquete actual: esquema VIVO completo (DDL de sqlite_master, porque enmiendas históricas añadieron columnas que el motor actual lee, p.ej. dependencies.estado), SIN datos, clave raíz NUEVA (os.urandom(32)) en su propio tgd_common.py, contratos AST del propio núcleo, changeset de fundación y STATE_MANIFEST firmado por el núcleo con su clave nueva; verificaciones fail-closed: clave del taller AUSENTE byte a byte (tgd_sanitize no viaja en el núcleo: lleva el literal de la clave vieja para su auto-check), tablas gobernadas vacías, NEW-01/02/03 en VERDE con checks de datos ROJO por diseño hasta el onboarding, firma del manifiesto verificada, 0 drifts de contratos; (b) SKILL_TGD_ONBOARDING.md en 04_Evidencia_Correcciones/onboarding/ — onboarding en 4 pasos con comandos exactos, transacciones atómicas y gate de absorción; (c) tgd_manifest.py: un núcleo sin publicaciones (0 filas en views y disco vacío) es un estado de origen firmable — un paquete con historia que borre sus vistas firma anclas vacías y H01 lo delata (sin_publicar); (d) tgd_checks_v2.py: el ancla VACÍA de evidencia/pliego es legítima y cotejable en un núcleo ({} == {}); se distingue sección ausente (ROJO) de sección vacía (conforme). Autoriza ADR-016 (4) enmendado en #35. Re-ancla contratos en la misma transacción. | 1 | aplicado | `d42f4df8cc… → 4a27ac482b…` |
| 41 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_package.py excede límites: FILE_TOO_LARGE: 51415B > 48000B; FILE_TOO_LARGE(exports): 32 > 30 | 0 | abortado | `4a27ac482b… → 4a27ac482b…` |
| 42 | Fase 6 · cierre del handoff, parte 2 (empaquetado v6 + batería separada). El intento anterior (#41, ABORTADO y a la vista) rehusó por el gate de absorción: tgd_package.py superaba los límites del contrato (FILE_TOO_LARGE 51415B > 48000B; 32 exports > 30). Este changeset: (a) NUEVO tgd_battery.py — batería adversarial de 16 pruebas (P01-P11 de fases 4-5 intactas; P12 NEW-C, P13 NEW-D, P14 anclas permanentes, P15 auto-superación colisión de clave, P16 S2 veredicto estructurado) + reproducción de ataques D1/S1/C5b sobre el estado final, 28 símbolos, 36KB; (b) tgd_package.py reducido al empaquetado (manifiesto del paquete, zip, flujo fail-closed de punta a punta: publicar → aceptación → batería → núcleo → regenerar vistas → MANIFEST.json → RE-publicar con el pliego bajo firma → validación final VERDE 31/31 exigida → ataques con ROJO exigido → zip + tres valores del canal externo; --solo-zip para evidencia viva post-corrida); (c) MANIFEST.json v6 (remedación del handoff, núcleo inventariado, cotejo externo); (d) README_AUDITOR.md v6. Autoriza ADR-016 enmendado en #35. Re-ancla contratos en la misma transacción. | 1 | aplicado | `4a27ac482b… → f684d0d639…` |
| 43 | Fase 6 · correcciones de robustez de la batería tras la primera corrida del empaquetado (abortada por fail-closed, logs en tgd_logs_v6_fix): (a) las COPIAS de ataque incluyen el núcleo onboarding/TGD_Core_Clean.zip — está bajo el ancla de evidencia estable y una copia sin él rompía NEW-02 (EVIDENCIA_ANCLA_ROTA) en cualquier copia prístina (P01 daba un ROJO falso 30/31); (b) los ataques usan INSERT OR REPLACE contra views: idx_views_ruta es UNIQUE y el INSERT llano chocaba contra publicaciones legítimas (P12/P14); (c) el atacante compartido crea el directorio destino (rutas anidadas de la colisión P15: mermaid/mermaid/); (d) P12 capa 2 simplificada: el archivo ajeno en disco basta para que la puerta rehúse (STALE_PUBLICATION por biyección: ajenos), sin registro previo que duplique la ruta. Sin cambios de semántica de checks ni de puertas: solo la maquinaria de prueba. Re-ancla contratos en la misma transacción. | 1 | aplicado | `f684d0d639… → 4aeacfb226…` |
| 44 | Fase 6 · corrección de la propia batería (tercera corrida del empaquetado, abortada por fail-closed): la capa 1 de P12 imprimía el TIPO de la excepción del abort (IntegrityError) pero no su MENSAJE, de modo que el veredicto 'aborta con PUERTA_NO_CANONICA' no podía confirmarse aunque el abort ocurriera (enmascarado en la segunda corrida por el early-return de la capa 3). Ahora imprime el mensaje truncado del abort. Sin cambios de semántica de checks ni de puertas. Re-ancla contratos en la misma transacción. | 1 | aplicado | `4aeacfb226… → d917f9ee68…` |
| 45 | Fase 7.5 — verdad antes que el código (ADR-012): enmiendas primero. ADR-017 (universalidad: separación estructura/dominio con domain_bindings, NEW-04, definición operativa de universal vía P19, SCHEMA_VERSION fail-closed) y ADR-018 (capa de memoria evolutiva: system_patterns, taxonomía cerrada de 7 categorías, regla NO-NLP, consulta-nunca-ejecuta, bóveda con chequeo ⑦, NEW-05, tgd_evolve absorbe al Vaciador, RI-8 prohibición de amnistía). Cierra NEW-F, META-1, META-3, META-5, META-7 en el nivel documental; el código llega por changesets posteriores oleada por oleada. | 6 | aplicado | `d917f9ee68… → dabf5454a9…` |
| 46 | Fase 7.5 — las enmiendas nuevas entran al grafo de impacto (H07, ADR-004): ADR-017 deriva de ADR-010 y extiende ADR-016; ADR-018 deriva de ADR-010 e implementa ADR-016. Sin aristas, la fase dejaría nodos con blast radius ciego, que es exactamente lo que el taller prohíbe. | 1 | aplicado | `dabf5454a9… → ba996c24fd…` |
| 47 | Oleada A (fase 7.5) — NEW-K STATE_OUTDATED-TOCTOU: tgd_amend.py lee h0 DENTRO del BEGIN IMMEDIATE (antes: fuera de la transacción; dos escritores concurrentes con specs sobre el mismo estado comiteaban ambos y bifurcaban la cadena de changesets, reproducido en la evidencia del auditor, logs 23/19 de tgd_logs_v7). La guardia ahora compara con el bloqueo de escritura en la mano: el segundo escritor recibe STATE_OUTDATED (exit 3). Autoriza ADR-017/PDR-011; verificación P17 (la prueba del Test Writer) y la reproducción del propio fix. | 2 | aplicado | `ba996c24fd… → dcbc5dff44…` |
| 48 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre dcbc5dff44a2… y el estado actual es b9f4c10405ba… — re-redactar la enmienda | 0 | abortado | `dcbc5dff44… → dcbc5dff44…` |
| 49 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre dcbc5dff44a2… y el estado actual es b9f4c10405ba… — re-redactar la enmienda | 0 | abortado | `dcbc5dff44… → dcbc5dff44…` |
| 50 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre dcbc5dff44a2… y el estado actual es b9f4c10405ba… — re-redactar la enmienda | 0 | abortado | `dcbc5dff44… → dcbc5dff44…` |
| 51 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre dcbc5dff44a2… y el estado actual es b9f4c10405ba… — re-redactar la enmienda | 0 | abortado | `dcbc5dff44… → dcbc5dff44…` |
| 52 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_amend.py excede límites: FILE_TOO_LARGE(exports): 33 > 30 | 0 | abortado | `dcbc5dff44… → dcbc5dff44…` |
| 53 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre dcbc5dff44a2… y el estado actual es b9f4c10405ba… — re-redactar la enmienda | 0 | abortado | `dcbc5dff44… → dcbc5dff44…` |
| 54 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_common.py excede límites: FILE_TOO_LARGE(exports): 31 > 30 | 0 | abortado | `dcbc5dff44… → dcbc5dff44…` |
| 55 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_validate.py excede límites: HEADER_LINE_MISSING: sin línea de cabecera de conexiones | 0 | abortado | `dcbc5dff44… → dcbc5dff44…` |
| 56 | Oleada C (fase 7.5) — NEW-F UNIVERSAL-FALSO + META-5: SCHEMA_V3 crea domain_bindings y system_patterns en UNA migración (guard total 60 disparadores); los 12 checks de dominio pasan a binding-driven (el invariante vive en el código, el nombre vive en la base); NEW-04 DOMINIO_ANCLADO (fail-closed); F02 queda como regla general (se elimina el literal clave_caché); SCHEMA_VERSION=3 anclado en ssot_meta con fail-closed hacia adelante. Siembra de los 27 bindings del taller con valores históricos referenciando decisiones existentes. Autoriza ADR-017. | 2 | aplicado | `dcbc5dff44… → a371ddd589…` |
| 57 | Oleada C (cierre, fase 7.5): re-anclaje de contratos tras los fixes finos de la oleada — (1) F02 regla general con conjunto válido completo (átomos ∪ registros ∪ literales, misma matemática que DFD-1/dict_check); (2) el registro de abort de tgd_amend eslabona con el hash del PADRE PUBLICADO (un dump recalculado dentro de la tx abortada incluiría el DDL de la migración v3 y rompería la continuidad after[i]==before[i+1] de H02). Ambos son endurecimientos, no debilitamientos: F02 detecta MÁS (regla general) y H02 gana continuidad exacta de abortados. Autoriza ADR-017. | 2 | aplicado | `a371ddd589… → 2d6e973a24…` |
| 58 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_amend.py excede límites: FILE_TOO_LARGE(exports): 31 > 30 | 0 | abortado | `2d6e973a24… → 2d6e973a24…` |
| 59 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_evolve.py excede límites: HEADER_LINE_MISSING: sin línea de cabecera de conexiones | 0 | abortado | `2d6e973a24… → 2d6e973a24…` |
| 60 | Oleadas D+E (fase 7.5): NEW-G (Skill con spec ejecutable y Pasos 2½/2¾), NEW-H (publicación en UNA corrida: registro antes del render), NEW-I (batería portable: veredictos estructurados, cifra dinámica, sin asunciones del taller), NEW-J (capability_declare con autorización obligatoria), y la capa de memoria evolutiva completa: tgd_memory.py (--semilla/--pre/--explica, JSON puro), tgd_memory_compiler.py (regla NO-NLP, scrub de tokens prohibidos, --probar), tgd_evolve.py (Vaciador Evolutivo: absorbe tgd_sanitize, compila ANTES de vaciar, chequeos ①–⑦, NUCLEO_ORIGEN_SHA256) y el pliego adaptativo (Skill + bóveda + herramientas bajo firma — NEW-L extendido, P18). Autoriza ADR-017/ADR-018. | 2 | aplicado | `2d6e973a24… → cc477a3d2c…` |
| 61 | ABORT tgd_amend: pattern_upsert: disparador falta las claves ['code', 'hipotesis'] | 0 | abortado | `cc477a3d2c… → cc477a3d2c…` |
| 62 | ABORT tgd_amend: datatype mismatch | 0 | abortado | `cc477a3d2c… → cc477a3d2c…` |
| 63 | ABORT tgd_amend: table system_patterns has no column named patron_id | 0 | abortado | `cc477a3d2c… → cc477a3d2c…` |
| 64 | Migración menor v3.1 (fase 7.5, META-5 por changeset): system_patterns gana la columna patron_id TEXT (única) — el id SIMBÓLICO del patrón (PAT-GOB-CONC-001…) es la clave de cita de --explica y P23; la columna AUTOINCREMENT es el ordinal de fila. La migración vive en preparar_schema_v3 y se declara aquí antes de la siembra E2. Autoriza ADR-018. | 1 | aplicado | `cc477a3d2c… → 369af86c3f…` |
| 65 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre f2ca31a13a82… y el estado actual es 369af86c3f56… — re-redactar la enmienda | 0 | abortado | `369af86c3f… → 369af86c3f…` |
| 66 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre f2ca31a13a82… y el estado actual es 369af86c3f56… — re-redactar la enmienda | 0 | abortado | `369af86c3f… → 369af86c3f…` |
| 67 | Migración v3.1 (regularización, fase 7.5): el ALTER que añade patron_id a system_patterns quedó aplicado en el archivo pero sin changeset que registrara el estado resultante (error de secuencia del Diseñador durante la oleada E2, DECLARADO en el FIX_REPORT). Este changeset encadena el estado real: la columna patron_id ya viaja en el esquema vivo y queda bajo hash. Autoriza ADR-018/META-5. | 1 | aplicado | `369af86c3f… → 8eefab9b84…` |
| 68 | ABORT tgd_amend: pattern_upsert: antipatron falta las claves ['causa', 'efecto'] | 0 | abortado | `8eefab9b84… → 8eefab9b84…` |
| 69 | Oleada E2 (fase 7.5) — siembra gobernada de la memoria: los 30 patrones curados del manifiesto semilla del Auditor Jefe (seed_patterns_manifest.json, Evidencia_v7_5) se registran vía pattern_upsert citando ADR-018 — la memoria nace gobernada, no importada por fuera. Cada patrón es experiencia auditada: origen {fuente, ref} con códigos NEW/META/A7, clases de error de máquina (E-FK×2, E-FANOUT×2, E-UNIQ×1, E-CHK×1) y criterios existentes. El taller queda como generación 1 de la línea del conocimiento. | 2 | aplicado | `8eefab9b84… → a8dfe4fb45…` |
| 70 | Cierre de la Oleada E en el taller (fase 7.5): MEMORIA_ORIGEN_SHA256 ancla la bóveda compilada (6915fbd8942f7105…: 30 patrones activos, generación 1, chequeo ⑦ con 0 tokens prohibidos) — la cadena de procedencia cubre ahora la línea del conocimiento (META-4 extendido). Re-anclaje de contratos por los fixes finos del compilador y de la validación de pattern_upsert (conjunto cerrado {ataque, defensa_actual} del manifiesto semilla; scrub fuera del vocabulario de motor). Autoriza ADR-018. | 3 | aplicado | `a8dfe4fb45… → 38c8d27038…` |
| 71 | Fix del compilador de bóveda: el disparador {hipotesis} de los patrones SEGURIDAD_HACKER quedaba vacío en el JSON compilado (el continue saltaba la asignación). Re-anclaje de contratos en la misma transacción (ADR-012). | 2 | aplicado | `38c8d27038… → a4333962ae…` |
| 72 | Fixes P23: --explica traduce sinónimos de clase de error de máquina (FOREIGN KEY→E-FK), --pre con heurística de fan-out, evolve acepta Skill en raíz. Re-anclaje de contratos (ADR-012). | 2 | aplicado | `a4333962ae… → 7cbc4dc20f…` |
| 73 | Fixes finales P23 (args.pre, CLAVE_RAIZ dual). Re-anclaje (ADR-012). | 2 | aplicado | `7cbc4dc20f… → 94b09c2ca0…` |
| 74 | Fix final P23: args.explica (argparse metavar). Re-anclaje (ADR-012). | 2 | aplicado | `94b09c2ca0… → 0052906b4d…` |
| 75 | Fix definitivo --pre (bloque rehecho). Re-anclaje (ADR-012). | 2 | aplicado | `0052906b4d… → 4b917674c5…` |
| 76 | Reparación NEW-J (changeset 71, hallada por P22 de la batería): capability_declare ahora (1) aborta ESTRUCTURADO con el código del criterio ABSORPTION_GATE_BYPASS cuando falta 'autoriza' (antes KeyError mudo), (2) escribe en contracts SOLO las columnas reales de la tabla (antes INSERT con n_simbolos → OperationalError: la rama positiva jamás comiteaba) y (3) declara la herramienta como entidad lógica y le gana la arista 'autoriza' desde la decisión que la autoriza — precedente del taller ADR-012 -autoriza-> tgd_validate.py (extremos declarados H06, cero huérfanos H07). Autoriza ADR-011/ADR-013 (gate de absorción). | 2 | aplicado | `4b917674c5… → deeee3da8a…` |
| 77 | Reparación A7-03 (changeset 77): el patrón detector de la clave declarativa histórica en tgd_memory_compiler.py portaba el literal contiguo 'TGD3-SSoT-CLAVE-RAIZ' — el grep de fuga del auditor (byte a byte sobre TODOS los archivos del núcleo) lo contaría como coincidencia aunque no sea la clave. Se construye ahora por FRAGMENTOS: detección idéntica en runtime, cero literal viajando en la herramienta (principio del vaciador: ningún literal de clave viaja). Autoriza ADR-014 (límites ⑤b) y ADR-018 (chequeo ⑦). | 2 | aplicado | `deeee3da8a… → ceb48dcb22…` |
| 78 | Reparación H-1 del Revisor Adversarial (changeset 78): modo_semilla de tgd_memory.py aceptaba bóvedas con cero patrones reportando VERDE con patrones_sembrados=0 y anclando MEMORIA_GENERACION=2 — la mutación de P23 exige que el paso 2¾ FALLE sobre un núcleo amnésico. Ahora la bóveda sin patrones se rechaza ANTES de construir la spec: estado ROJO, código VAULT_VACIA, exit≠0, sin tocar ssot_meta ni comitear nada. La P23.1 de la batería aserta además patrones_sembrados ≥ 30. Autoriza ADR-018 (regla consulta-nunca-ejecuta y memoria sustantiva) y el meta-reporte (validacion_por_mutacion). | 2 | aplicado | `ceb48dcb22… → 6ed6a25ea1…` |
| 79 | Changeset 79 (reorganización 7.5→8): Buscador pull puro como modo único de consulta de la memoria. tgd_memory.py: cabecera y help declaran que no existe --push ni inyección automática de patrones en el contexto del agente; --pre devuelve los 3-5 patrones más relevantes (TOP_N=5, ranking confianza × frecuencia, campo descartados, regla el_agente_pregunta_la_memoria_no_se_le_inyecta); --explica permanece sin tope (diagnóstico post-fallo). SKILL_TGD_ONBOARDING.md: regla de consulta obligatoria antes de cada changespec (disciplinar, no mecánica: el motor no bloquea, el agente pierde la experiencia heredada si no consulta). contract_sync re-ancla el contrato AST de tgd_memory.py en la misma transacción. Autoriza ADR-018 y la orden del Propietario. | 2 | aplicado | `6ed6a25ea1… → 0aefe3cf04…` |
| 80 | Fase 8 · changeset #80 · FIX A8-D1 (Auditor 8, tarea_4): la rama YA_SEMBRADA de modo_semilla en tgd_memory.py llamaba a C.version_esquema_base(...), función INEXISTENTE en tgd_common (la real es C.verificar_version_esquema, usada por tgd_amend:500 y tgd_validate:562), y encadenaba and/or sobre una conexión readonly que nunca se cerraba. Reproducido: --semilla sobre proyecto sembrado → AttributeError, stdout VACÍO, exit 1 (traceback = prosa, viola 'JSON puro, cero prosa'). Corrección: 'memoria_generacion': _meta('MEMORIA_GENERACION') (la versión de esquema la valida tgd_amend antes de escribir) y cero conexiones leakadas. La salida YA_SEMBRADA es JSON puro con exit 0 (rama idempotente documentada). Prueba nueva P23.8 (re-siembra → YA_SEMBRADA JSON + exit 0 + 0 escrituras). Re-anclaje de contrato en el MISMO changeset (ADR-012). Autoriza: ADR-019 (enmienda de la Fase 8, changeset #82 — redactada ANTES que este código conforme ADR-012 verdad-antes-que-código). | 1 | aplicado | `0aefe3cf04… → ff368efbe0…` |
| 81 | Fase 8 · changeset #81 · FIX A8-D2 (Auditor 8, tarea_4): el casamiento por subcadena bidireccional SIN tope de modo_explica hacía que una consulta de UN carácter devolviera la bóveda completa (--explica 'A' → 30/30, 'E' → 29/30, 'O' → 26/30; 'A' es subcadena de valores de contexto como 'amend') e inundara el contexto del agente — exactamente lo que TOP_N=5 evita en --pre, y ruido estadístico para la telemetría de Fase 8. Corrección: (1) longitud mínima 3 con veredicto JSON estructurado CONSULTA_CORTA y exit 2 (cero prosa); (2) prioridad de casamiento EXACTO sobre subcadena (los exactos rankean primero, marcados en salida); (3) tope por defecto EXPLICA_TOPE=10 con descartados contados, desactivable SOLO con --completo explícito (dump consciente que NO cuenta como telemetría de uso — ADR-019 §4 DUMP_NO_ES_USO); (4) el envolvente fail-closed de main() se extiende a --explica (EXPLICA_ERROR, la lección A8-D1: toda rama sin cobertura aborta estructurada). Auto-superación pre-commit: la primera redacción de la clave de orden negaba una cadena (-('exacto'…)) y reventaba con TypeError capturado; corregida con marcador booleano ANTES de comitear (hallazgo propio, documentado). Prueba nueva P23.9 (--explica 'A' → nunca 30/30). Re-anclaje de contrato en el MISMO changeset (ADR-012). Autoriza: ADR-019 (changeset #82). | 1 | aplicado | `ff368efbe0… → 2774d8d7ec…` |
| 82 | Fase 8 · changeset #82 · ENMIENDA ADR-019 (Memoria Instrumentada: telemetría gobernada y confianza Bayesiana). Redactada y comiteada ANTES que el código del motor (ADR-012: verdad antes que código). Incorpora las 4 adiciones de esquema OBLIGATORIAS del Auditor 8 (proyecto_id, UNIQUE, memoria_generacion, n_ops), el fix de las DOS desviaciones lógicas halladas en el PLAN_MAESTRO_V8 (CHECK sin PENDING; aritmética 63/21→66/22 por la tabla hermana changeset_outcome que el propio plan recomendaba decidir aquí), los criterios verificables del juez y las deudas nuevas H23/H24/H25. Deriva de ADR-010/ADR-018, implementa el handoff del Auditor 8 (ADR-016). El código llega en los changesets #83–#89 con su contract_sync en cada uno. | 4 | aplicado | `2774d8d7ec… → 291ba303c7…` |
| 83 | Fase 8 · changeset #83 · SCHEMA_V4 (ADR-019 §1): nacen las dos tablas de telemetría DENTRO de esta transacción (patrón de preparar_schema_v3, idempotente, sentencia a sentencia — nunca executescript). (1) system_pattern_usage (GOBERNADA: entra a tgd_common.TABLES, al dump canónico, al GLOBAL_STATE_HASH y al ancla de contadores del manifiesto) con las CUATRO adiciones obligatorias del Auditor 8: proyecto_id TEXT NOT NULL (hash corto de 8 hex del nombre del proyecto, calculado por la función pura C.proyecto_id_anon — jamás nombre real, chequeo ⑦), UNIQUE(patron_id, changeset_id) (antídoto anti-inflación R3, código USAGE_DOUBLE_LOG), memoria_generacion INTEGER NOT NULL (telemetría de generaciones de bóveda distintas no se mezcla) y n_ops INTEGER NOT NULL (trivialidad auditable por SQL, R3c); veredicto_final nace PENDING — DESVIACIÓN DECLARADA del DDL del plan maestro, que omitía PENDING aunque su regla §3.2.4 exige que la fila nazca PENDING (hallazgo previo a codificar). tasa_de_exito y n_usos NO son columnas: agregados derivables. (2) changeset_outcome (DIARIO DEL JUEZ: entra a TABLAS_DIARIO — no invalida el hash de agentes trabajando, igual que changesets; el denominador completo R3a exige una fila por changeset cerrado aunque nadie consultara memoria) con UNIQUE(changeset_id) y n_usos recalculado. (3) Guard NEW-01: 6 disparadores nuevos — el inventario pasa de 60 a 66 sobre 22 tablas (DESVIACIÓN DECLARADA del plan: §2.2 decía 63/21 sin contar la tabla hermana que su propia §3.3 recomienda decidir aquí; esta ES la decisión: hermana, para no contaminar los agregados por patrón con sentinels). (4) SCHEMA_VERSION=4 en ssot_meta y SCHEMA_VERSION_SOPORTADA=4 en tgd_common (META-5 intacto: v3 legítima, v5+ rechazada). (5) Migración menor de system_patterns por changeset: columnas severidad (TEXT DEFAULT 'media', CHECK alta|media|baja) y fuente_verificada (TEXT, JSON {changeset_id, ref_decision, evidencia_ruta}) — la bóveda solo gana gobernanza, no dominio. (6) PROYECTO_ID se ancla una vez en ssot_meta (idempotente). Nuevos símbolos en tgd_common: proyecto_id_anon, wilson_95, confianza_estimada_bayes, USO_VEREDICTOS, PATRON_SEVERIDADES. Nuevo módulo del motor: tgd_telemetry.py (SCHEMA_V4, preparar_schema_v4, version_motor_sello, juez_cerrar_changeset) — nacido del límite de exports F13 (plan §3.2.6, precedente #41). Las funciones Bayesianas viven en tgd_common como CÁLCULO PURO de lectura (el compilador las usa en #88). Re-anclaje de contrato en el MISMO changeset (ADR-012). Autoriza: ADR-019 (changeset #82). | 1 | aplicado | `291ba303c7… → f7545ccd98…` |
| 84 | Fase 8 · changeset #84 · op pattern_usage_log (ADR-019 §2b): primer evento de telemetría real del taller — el agente consultó PAT-GOB-EST-002 (cadena de estado) y lo confirmó para el changeset #80 (retroactivo: el changeset está cerrado/aplicado, la fila nace con el veredicto histórico COMMIT_VERDE del juez — ADR-019 §2d adjudicación inmediata). Probar la puerta: RI-8 intacto (el Buscador no escribe; esta spec entra por tgd_amend con guard NEW-01 sobre system_pattern_usage). Re-anclaje de contrato en el MISMO changeset (ADR-012). | 2 | aplicado | `f7545ccd98… → aa7b703845…` |
| 85 | ABORT tgd_amend: USAGE_CHANGESET_INVALIDO: changeset #85 no existe en el diario — la telemetría se ancla a transacciones reales (ADR-019 §2b.2) | 0 | abortado | `aa7b703845… → aa7b703845…` |
| 86 | Fase 8 · telemetría de consulta confirmada (ADR-019 §3): el agente consultó el Buscador con --pre y confirmó la consulta para la spec spec_prueba85.json — 2 patrón(es) dentro del tope TOP_N, changeset previsto #87. El veredicto final lo fija el juez al cerrar el changeset real (RI-8: la memoria consulta, nunca ejecuta). | 2 | aplicado | `aa7b703845… → f48df08cbf…` |
| 87 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre aa7b703845fe… y el estado actual es f48df08cbff8… — re-redactar la enmienda | 0 | abortado | `f48df08cbf… → f48df08cbf…` |
| 88 | Fase 8 · changeset #85 · flag --confirmar-consulta en tgd_memory.py (ADR-019 §3) + refinamiento de la op pattern_usage_log en tgd_telemetry.py (ADR-019 §2b/§2d). (1) El flag es COMPLEMENTO de --pre (nunca modo propio): solo aborta CONFIRMA_SIN_PRE con veredicto JSON exit 2; sin el flag el comportamiento de fase 7.5 queda EXACTO (cero subprocesos, cero escrituras). (2) Con --pre: tras emitir los avisos, construye UNA spec de telemetría con los avisos DENTRO del tope TOP_N (los descartados no son uso: DUMP_NO_ES_USO §4) y la delega al subproceso tgd_amend.py — patrón idéntico a --semilla (la única escritura de tgd_memory.py es por la puerta de enmienda; RI-8 intacto y re-verificado). (3) La fila referencia el changeset REAL previsto (MAX+2: la propia spec de telemetría toma MAX+1): el veredicto medirá el outcome del trabajo del agente, no el éxito auto-referencial de la telemetría; si el agente nunca aplica la spec consultada, la fila queda PENDING VISIBLE (telemetría negativa, no fila falsa). (4) La op pattern_usage_log acepta ahora changeset PREVISTO (hasta MAX+2: esta spec + la real siguiente) naciendo PENDING; ids más lejanos abortan USAGE_CHANGESET_INVALIDO (spec mal construida, fail-closed); la telemetría EMBEBIDA en una changespec real (sin changeset_id) sigue tomando MAX+1 (diferido normal §2d). (5) La salida de --pre declara ranking: bayesiano|curado (degradación limpia §5e) y telemetria: solicitada|no_solicitada con el changeset previsto y los ids confirmados. (6) Cambios verificados en vivo: flag solo → CONFIRMA_SIN_PRE exit 2; --pre --confirmar-consulta → 2 filas PENDING (changeset previsto) + changeset de telemetría comiteado; el intento previo fallido quedó como changeset abortado a la vista con su outcome ABORT_ROJO. Este MISMO changeset es el changeset real consultado: el juez fijará las filas PENDING a su cierre (ciclo diferido demostrado). Re-anclaje de contrato en el MISMO changeset (ADR-012). Autoriza: ADR-019 (changeset #82). | 1 | aplicado | `f48df08cbf… → 5f55d94e40…` |
| 89 | Fase 8 · changeset #86 · Trigger de telemetría en commit/abort + integración del 4º diario (PLAN_MAESTRO_V8 §3.3/§1, ADR-019 §2c/§1e). (1) El juez ya escribe veredicto_final y denominador: aplicar_spec llama a tgd_telemetry.juez_cerrar_changeset DENTRO de la misma transacción al COMMIT (fija las filas PENDING del changeset y escribe su fila changeset_outcome con n_usos REAL recalculado) y en la sesión de abort al ABORT (clasificado ABORT_ROJO vs ABORT_ESTADO — STATE_OUTDATED/carrera no cuenta contra el patrón); verificado en vivo: changesets abortados con outcome y filas PENDING fijadas. (2) changeset_outcome queda anclado en el manifiesto firmado como 4º diario del juez (diarios.changeset_outcome.sha256; None legítimo solo en bases pre-V4; reescritura sin re-firmar = ROJO OUTCOME_ANCLA_ROTA en NEW-02). (3) La amnistía aritmética H09/C5b se extiende al 4º contador: línea 'Contadores al render' de TGD_07 ahora incluye changeset_outcome vivo (render, extractor _extraer_contadores, patrón AND de _solo_diferencia_contadores y puerta _contadores_publicables actualizados en tándem — amnistía acotada, no ampliada: los 4 números deben ser los VIVOS). (4) tgd_generate_views: contador vivo del diario changeset_outcome (H09) y sección de tabla con nota ADR-019. (5) NEW-06 USO_GOBERNADO (verificación 34, ADDITIVA — los 33 previos intactos): tablas V4 completas o SCHEMA_VERSION<4 estructural-verde; UNIQUE sin violaciones; sin patrones fantasma; sin PENDING sobre changeset cerrado; proyecto_id 8-hex anónimo; denominador sin huecos desde la adopción V4 con n_usos recalculado y veredicto del outcome coherente con el diario. Verificado: 34 checks corren, NEW-01 reporta 66 disparadores = 66 esperados (17 gobernadas + 5 diarios × 3) dinámico desde tgd_common. Re-anclaje de contrato en el MISMO changeset (ADR-012). Autoriza: ADR-019 (changeset #82). | 1 | aplicado | `5f55d94e40… → 36211c3dab…` |
| 90 | Fase 8 · changeset #87 · Severidad y fuente verificada (ADR-019 §6, PLAN_MAESTRO §1 fila 8). (1) pattern_upsert acepta severidad ∈ {alta,media,baja} (enum cerrado, curación humana — default 'media') y fuente_verificada JSON con EXACTAMENTE {changeset_id, ref_decision, evidencia_ruta}: changeset_id entero EXISTENTE en el diario, ref_decision accepted (autorización Nivel 1), evidencia_ruta = NOMBRE CANÓNICO de un archivo de log existente bajo 04_Evidencia_Correcciones/ SIN barras, sin .. y sin cadena vacía (fail-closed con códigos estables; la ruta cruda NO viaja en la bóveda). (2) El INSERT escribe las columnas nuevas (migración del changeset #83). (3) Compilador: emite severidad/fuente_verificada como objetos cerrados y el campo DERIVADO confianza_estimada {estimada, wilson_95:[lo,hi], n_usos, exitos} junto al prior curado INTACTO — SOLO con el flag --telemetria (la generación siguiente hereda la estimación; compilaciones de auditoría la omiten); la bóveda JAMÁS lleva telemetría cruda (BOVEDA_SIN_TELEMETRIA_CRUDA). (4) Scrub ⑦ extendido: dos tokens nuevos (ruta_evidencia_cruda: evidencia_ruta con barra; ruta_evidencia_relativa: con ..) — defensa de profundidad tras la validación de la puerta. (5) Verificado en vivo: compilador --probar --telemetria → VERDE, 3 patrones con confianza_estimada (el taller ya tiene 3 filas de uso reales), chequeo ⑦ 0 tokens; P23.11 unittests 8/8 (0.9/0→0.9; 5/5→0.95; 0/5→0.45; monotonía; Wilson contiene p; n=0 → (None,None); límites 0/1). Re-anclaje de contrato en el MISMO changeset (ADR-012). Autoriza: ADR-019 (changeset #82). | 1 | aplicado | `36211c3dab… → ad5278abbb…` |
| 91 | Fase 8 · changeset #88 · Confianza Bayesiana en compilación + siembra con procedencia (PLAN_MAESTRO §1 fila 9, ADR-019 §5/§6c). (1) La matemática vive en tgd_telemetry como cálculo PURO: confianza_estimada_bayes(prior, éxitos, n_usos, α₀=5) = (α₀·prior + éxitos)/(α₀ + n_usos) — media de la posterior Beta(α₀·p+éxitos, α₀·(1−p)+fallos); wilson_95(exitos, n) con z=1.959963984540054 redondeado a 4 decimales; n=0 → prior intacto y Wilson (None,None) no publicado. (2) El compilador importa AMBAS funciones y las estampa SOLO con --telemetria como campo DERIVADO {estimada, wilson_95, n_usos, exitos} junto al prior curado INTACTO (pattern_upsert NUNCA acepta una confianza_estimada como entrada: la evidencia no imita al curador — invariante 2 de la regla de oro §4.2). (3) modo_semilla propaga severidad y fuente_verificada desde la bóveda heredada: los patrones del siguiente proyecto nacen con su procedencia (ADR-019 §6c). (4) Ranking del Buscador con degradación limpia: la salida de --pre declara ranking: bayesiano|curado según haya telemetría confirmada (≥1 fila con veredicto ≠ PENDING) o no — proyectos recién onboardeados degradan a confianza × frecuencia sin escribir nada (lectura query_only). (5) P23.11 verificada en vivo: 8/8 unittests cerrados (incluye monotonía en éxitos y Wilson conteniendo la proporción muestral para 5 casos). Re-anclaje de contrato en el MISMO changeset (ADR-012). Autoriza: ADR-019 (changeset #82). | 1 | aplicado | `ad5278abbb… → ad5278abbb…` |
| 92 | Fase 8 · changeset #89 · Skill + núcleo + re-publicación (PLAN_MAESTRO §1 fila 10, ADR-019 §9). (1) SKILL_TGD_ONBOARDING.md gana el Paso 2¾½: constatar la IDEMPOTENCIA de --semilla (YA_SEMBRADA JSON exit 0 — reintentos de onboarding y cortes de luz ya no asustan: A8-D1 cerrado en el usuario final) y explicar --confirmar-consulta (qué hace: delega a la puerta; qué NO hace: no escribe por sí solo, no amnistía, un dump no es telemetría); conteo de verificaciones 33→34. La Skill viaja bajo firma en el pliego → re-firmada en la publicación final. (2) tgd_evolve (vaciador evolutivo): el núcleo viaja con 14 scripts (tgd_telemetry.py entra a permitidos NEW-E y al pliego esperado NEW-L), SCHEMA_VERSION=4 en su fundación, las tablas de telemetría VACÍAS (verificación ② extendida: system_pattern_usage y changeset_outcome a 0 filas — la telemetría del proyecto origen JAMÁS viaja), la bóveda compilada CON --telemetria (campo derivado {estimada, wilson_95, n_usos, exitos} de los 3 patrones con uso real; prior curado intacto; chequeo ⑦ VERDE), clave nueva os.urandom(32) sin relajación, y NEW-01/02/03/06 exigidos en VERDE sobre el núcleo recién descomprimido (verificado en vivo: ROJO 15/34 global por datos ausentes — DEUDA-H20/H24 — con la raíz de confianza y el uso gobernado en VERDE). (3) tgd_checks_v2.PLIEGO_ARCHIVOS añade 01_Motor_SSoT/tgd_telemetry.py: la puerta de telemetría viaja bajo firma — reprogramarla (un --push encubierto, una amnistía de USAGE_*) sin re-firmar es ROJO INSTRUCCIONES_ANCLA (P18). (4) NUCLEO_ORIGEN_SHA256 del regenerado: 7219c6b41f32e10206da1fbdf1b3cc62748de443256caa7ba07af586f270ff63 (canal separado; el zip dentro del Taller es byte a byte este). Re-anclaje de contrato en el MISMO changeset (ADR-012). Autoriza: ADR-019 (changeset #82). | 1 | aplicado | `ad5278abbb… → 8ea2447747…` |
| 93 | ABORT tgd_amend: USAGE_CAMPO_INESPERADO: la spec de telemetría trae claves fuera del esquema cerrado (veredicto_final) — sin amnistías (ADR-019 §2b.7) | 0 | abortado | `8ea2447747… → 8ea2447747…` |
| 94 | Fase 8 · changeset adicional (auto-superación + batería) · La batería adversarial pasa de 16 a 25 pruebas y el gate de absorción gobernó al Diseñador por tercera vez: (1) La batería unificada daba 57869B > 48000B (FILE_TOO_LARGE del contrato F13): se divide siguiendo el precedente del changeset #41 — módulo NUEVO tgd_battery_f8.py (18658B, 9 pruebas: P23.8-P23.11 y familia P24.1-P24.5) importado por tgd_battery.py (40898B) con import perezoso para romper el ciclo; tgd_evolve lo añade a los permitidos NEW-E (el núcleo viaja con 15 scripts). (2) DEFECTOS PROPIOS hallados y corregidos ANTES de publicar (cláusula de auto-superación): (a) D8-01: modo_explica medía la longitud mínima sobre la consulta CON strip() — una consulta de solo espacios ('   ') pasaba el filtro y degeneraba igual que 'A' (la rama exacta que A8-D2 persigue); corregido midiendo también la longitud bruta; (b) D8-02: la op pattern_usage_log abortaba USAGE_CAMPO_INESPERADO en vez de USAGE_VEREDICTO_JUEZ cuando el agente traía veredicto_final (el check genérico de claves corría antes que la regla solo-juez): reordenado — la señal difícil de falsificar se nombra por su nombre (P24.3 lo exige); (c) D8-03: la PRUEBA P23.11 tenía la aritmética equivocada ((5·0.5+0)/15 = 0.1667, no 0.25): el unittest corregido valida el motor, no la expectativa; (d) P24.4 exigía cobertura de denominador sobre TODA la historia (los changesets pre-V4 #1-#79 son pre-instrumentación): corregida para medir desde la adopción V4 (primer outcome), como NEW-06. (3) Corrida final sobre el taller: BATERÍA 25/25 CONFORME (P01-P16 intactas + 9 nuevas). Re-anclaje de contrato en el MISMO changeset (ADR-012). Autoriza: ADR-019 (changeset #82). | 1 | aplicado | `8ea2447747… → 52e9eb834b…` |
| 95 | Fase 9 · changeset #95 · ENMIENDA ADR-020 «Telemetría Retroactiva Convergente y ciclo de vida de capacidades» (ADR-012: la enmienda ANTES que el código). Enmienda ADR-019 §2c/§2d con las tres reglas del PLAN_MAESTRO_V9 §3.95: (1.1) retroactivo convergente — todo log retroactivo contra changeset cerrado recalcula outcome.n_usus EN LA MISMA TRANSACCIÓN, sin inventar denominador pre-V4 (fail-closed, DEUDA-H24); (1.2) juez dentro del hash — el cierre de telemetría del camino de COMMIT corre ANTES de fijar h1 (eslabón con hash provisional ajustado en la misma tx); (1.3) veredicto retroactivo — el retroactivo contra abortado lee el veredicto_final del outcome, el estado del diario es fallback. Además: §2 ranking bayesiano vivo en --pre (A9-D05), §3 manifiesto rehusa con drift (A9-D07), §4 capability_retire con arista de retiro 'afecta' documentada (A9-D08). Criterio USO_RETROACTIVO_CONVERGENTE con cotejo P24.6; dependencias ADR-020 -autoriza-> P6.3 y ADR-020 -autoriza-> D6 (extremos declarados: H06/H07 verdes). Sin código de motor en este changeset: no lleva contract_sync. | 3 | aplicado | `52e9eb834b… → fbb81d0b7e…` |
| 96 | Fase 9 · changeset #96 · FIX A9-B01 (BLOQUEANTE) en tgd_telemetry.py: la telemetría retroactiva contra un changeset CERRADO es CONVERGENTE. op_pattern_usage_log, rama de adjudicación: (1) el veredicto de la fila retroactiva lee el veredicto_final del changeset_outcome cuando existe — el juez ya clasificó ABORT_ESTADO vs ABORT_ROJO al cerrar; el estado del diario queda como fallback (ADR-020 §1.3); (2) tras el INSERT, el UPDATE recalcula changeset_outcome.n_usos = (SELECT COUNT(*) de filas de uso de ese changeset) y refresca ts, EN LA MISMA TRANSACCIÓN (ADR-020 §1.1; el motor recalcula, no declara — ADR-019 §2c/ADR-002). Pre-V4 sin fila outcome: el UPDATE no matchea y no se inventa denominador (fail-closed, DEUDA-H24). Compatibilidad con la historia verificada: el retroactivo del taller contra #80 (pre-V4) mantiene el comportamiento previo (sin outcome → sin UPDATE); la telemetría del taller (3 filas) y sus outcomes quedan intactos; P24.2 sigue pasando. En el MISMO changeset: prueba P24.6 (retroactivo convergente: primer log exit 0 → outcome.n_usos == COUNT(*) en la misma tx → republish → VERDE 34/34 con NEW-06 VERDE sin USO_NUSOS_DESINCRONIZADO → segundo log → USAGE_DOUBLE_LOG exit 1) en tgd_battery_f8.py (25988B, 16 exports — dentro de 48000B/30) + registro en la lista PRUEBAS de tgd_battery.py (26 pruebas) + contract_sync (ADR-012: la edición de motor y su re-ancla en el mismo changeset). NEW-06 NO se toca (el check es correcto: detectó el defecto; lo roto era el dato). Autoriza: ADR-020 (changeset #95). | 1 | aplicado | `fbb81d0b7e… → 1747459141…` |
| 97 | Fase 9 · changeset #97 · FIX A9-D04 en tgd_amend.py: el juez cierra ANTES de fijar h1. Camino de COMMIT de aplicar_spec, nuevo orden (ADR-020 §1.2): INSERT de changesets con hash_after provisional (h0) → juez_cerrar_changeset (fija veredicto_final de las filas PENDING y escribe la fila changeset_outcome) → h1 = C.state_hash → UPDATE del eslabón a h1 → UPDATE de ssot_meta.GLOBAL_STATE_HASH — en la MISMA transacción. El estado publicado incluye el veredicto del juez: el SSOT_META_STALE transitorio tras un commit telemetrizado desaparece; el eslabón provisional jamás es visible fuera de la tx y after[i]==before[i+1] (H02) no se rompe (changesets es diario: el UPDATE corre en sesión del motor, guard OK, no toca el GSH). El camino de ABORT NO se toca (los abortados no adelantan la cadena; la ventana residual de divergencia dump-vs-padre del abort se documenta en la skill — changeset #99, no se «arregla» rompiendo la cadena). En el MISMO changeset: prueba P24.7 (copia → --pre --confirmar-consulta con spec real → re-draft con el state_hash_after del último aplicado → aplicar → [VERDE] H02 INMEDIATO sin republish previo y sin línea de defecto SSOT_META_STALE → tras republish VERDE 34/34) en tgd_battery_f8.py (30368B, 17 exports — dentro de 48000B/30) + registro en tgd_battery.py (27 pruebas) + contract_sync (ADR-012). tgd_amend.py: 40342B, 30 exports — en el límite exacto del contrato, medido ANTES del sync (F13). Autoriza: ADR-020 (changeset #95). | 1 | aplicado | `1747459141… → 7b84a8a039…` |
| 98 | Fase 9 · changeset #98 · FIX A9-D01: P24.2 con objetivo DINÁMICO. La prueba _p24_2_doble_log de tgd_battery_f8.py reemplaza el changeset 80 cableado (numeración histórica del taller, que en proyectos absorbidos abortaba con USAGE_CHANGESET_INVALIDO y reportaba 'PASA (GRAVE)' aunque la protección estaba intacta — hallazgo A9-D01 del Auditor 9, demostrado en vivo sobre el changeset #11 del proyecto legado CajaNorte: 24/25) por el último changeset aplicado con fila outcome y SIN fila de uso para PAT-GOB-CONC-001 (misma consulta dinámica que P24.6, vía _objetivo_p24): la prueba es portable a cualquier paquete con historia V4. El mensaje de fallo ahora DISTINGUE causas: 'PASA (GRAVE)' solo cuando el primer log commitó y el segundo no abortó con USAGE_DOUBLE_LOG; si el primer log aborta, se reporta la causa real (fail-closed: la prueba declara su bloqueo, no un falso grave). La protección subyacente (UNIQUE + USAGE_DOUBLE_LOG) no cambia. En el mismo changeset: contract_sync (ADR-012). Autoriza: ADR-020 (changeset #95). | 1 | aplicado | `7b84a8a039… → eec78ab82f…` |
| 99 | Fase 9 · changeset #99 · FIX A9-D02 + A9-D03 (documental + pista de fricción). (A9-D02) SKILL_TGD_ONBOARDING.md (copia del taller en 04_Evidencia_Correcciones/onboarding/): el Paso 2¾ gana el PRERREQUISITO visible — antes de sembrar crea TU decisión accepted que autoriza heredar la memoria (p. ej. ADR-MEM-107 'Adopción de la memoria evolutiva heredada') y siémbra con --semilla --autoriza <tu-ADR>; el default ADR-018 solo aplica si numeraste tu decisión igual; sin una decisión accepted local la puerta rehusa con SIEMBRA_RECHAZADA (fail-closed: PATTERN_ORIGEN_GOBERNADO aplicada a la herencia). El Paso 2¾½ de idempotencia queda tras el paso nuevo (la re-siembra YA_SEMBRADA no exige --autoriza). (A9-D03) Paso nuevo 2⅞ «La regla de oro del expect_hash»: el expect_hash de la spec es el hash del PADRE PUBLICADO — el state_hash_after del último changeset APLICADO —, que NORMALMENTE coincide con el GLOBAL_STATE_HASH del validador; EXCEPCIÓN tras un abort con telemetría confirmada o un commit que cerró filas de telemetría (el validador imprime el dump recalculado, la puerta exige el padre); si STATE_OUTDATED aparece dos veces seguidas, leer el hash del mensaje de error de la puerta o consultar SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1. Además check_h02 de tgd_checks_v2.py: cuando reporta SSOT_META_STALE añade a la línea de detalle la misma pista operativa ('si hay aborts/commits con telemetría tras el último changeset aplicado, la puerta espera el state_hash_after del último APLICADO'). El núcleo regenera su propia copia de la SKILL en el vaciador final (tgd_evolve). En el mismo changeset: contract_sync (ADR-012) — re-ancla tgd_checks_v2.py (45609B, 27 exports) y absorbe la SKILL bajo la nueva firma (la SKILL es evidencia estable anclada: el NEW-02 en ROJO por EVIDENCIA_ANCLA_ROTA se cierra con este sync + republish). Autoriza: ADR-020 (changeset #95). | 1 | aplicado | `eec78ab82f… → 721c1bd97b…` |
| 100 | Fase 9 · changeset #100 · FIX A9-D05 en tgd_memory.py: el orden de --pre es ahora BAYESIANO de verdad (ADR-020 §2). modo_pre: una sola consulta AGRUPADA al inicio (readonly, dentro del try de lectura: SELECT patron_id, COUNT(*) n, SUM(veredicto_final='COMMIT_VERDE') e FROM system_pattern_usage GROUP BY patron_id) carga la señal; el peso de cada aviso = confianza_estimada_bayes(confianza, exitos, n_usos) de tgd_telemetry (α₀=5; con 0 usos devuelve el prior curado intacto — R6a: un patrón bueno no se degrada por mala suerte inicial); el sort es (-peso, -frecuencia, id) — la señal de fase 7.5 desempata y el id hace el orden totalmente determinista. El campo 'peso' del JSON pasa a llevar la estimación. --explica NO se toca (su regla dominante es el casamiento exacto y su docstring declara confianza × frecuencia). La etiqueta 'ranking: bayesiano' de _modo_ranking queda sin cambios (≥1 fila confirmada) y ahora dice la verdad: el orden CONSUME la señal. RI-8 intacta: la señal se lee con una SELECT agrupada query_only, sin SQL de escritura (P24.5 debe seguir 4/4). En el MISMO changeset: prueba P23.12 (la diferencial del Auditor 9 en una copia: consulta confirmada + spec aplicada → telemetría COMMIT_VERDE → log retroactivo legítimo de PAT-ARQ-CAP-007 contra un changeset cerrado con outcome → re---pre → PAT-ARQ-CAP-007 PRIMERO por delante de PAT-RES-FK-010, pesos cotejados contra la fórmula (5·0.9+e)/(5+n) con los (e, n) reales de la copia; sin bayes, el orden curado 0.9 vs 1.8 lo dejaba tercero) en tgd_battery_f8.py (40408B, 18 exports — dentro de 48000B/30) + registro en la lista PRUEBAS de tgd_battery.py (28 pruebas) + contract_sync (ADR-012). tgd_memory.py 27284B. Nota de honestidad: la aritmética ilustrativa del plan (2/4 → 0.7222) corresponde al proyecto legado del auditor con UNA fila por spec confirmada; la copia del taller deja 4 filas (una por patrón confirmado) + 1 retroactiva — el cotejo de P23.12 verifica la FÓRMULA con los (éxitos, usos) reales de la copia (2/2 → 0.9286; 1/1 → 0.9167), no un número mágico. Autoriza: ADR-020 (changeset #95). | 1 | aplicado | `721c1bd97b… → 97aaebe361…` |
| 101 | Fase 9 · changeset #101 · FIX A9-D07 en tgd_manifest.py: el manifiesto REHÚSA firmar una base cuyo motor tiene drift de contrato. Antes de firmar, además de STALE_PUBLICATION, main() ejecuta la verificación de contratos contra disco reusando verificar() de tgd_contract_scan (misma conexión readonly) y aborta con código estable CONTRACT_DRIFT_PUBLICACION ('el motor tiene N archivo(s) sin contrato o mutados (CONTRACT_MISSING/CONTRACT_DRIFT) — sincronizar por la puerta (tgd_amend con contract_sync) antes de publicar; el manifiesto no firma una base que no pasa sus propias verificaciones (ADR-015, ahora también para contratos)'). Racional: el manifiesto ancla los hashes de DISCO (tgd_manifest.py:147), así que re-firmar con un archivo mutado sin contract_sync absorbería la mutación para NEW-02 — el gap de defensa en profundidad que el Auditor 9 demostró (firmaba exit 0 con el drift presente). La excepción legítima del núcleo sin publicar (DEUDA-H20) no choca: un núcleo recién vaciado tiene sus contratos sincronizados por tgd_evolve en su fundación. En el MISMO changeset: prueba P24.8 (en una copia auto-contenida: sync POR LA PUERTA → publicar → mutación sin sync → views+manifest exit ≠ 0 con CONTRACT_DRIFT_PUBLICACION y el manifiesto NO reescrito → restaurar → publica exit 0) en tgd_battery_f8.py (45216B, 19 exports — dentro de 48000B/30) + registro en la lista PRUEBAS de tgd_battery.py (29 pruebas) + contract_sync (ADR-012). Nota de honestidad: la copia del taller no sirve directamente como base de la prueba porque los cambios de fase viven SIN sync por diseño dentro de cada changeset (el sync viene en el MISMO changeset); la prueba se auto-contiene con su propio sync inicial — la operación legítima que el sistema documenta. Autoriza: ADR-020 (changeset #95). | 1 | aplicado | `97aaebe361… → 95adeb4d4d…` |
| 102 | Fase 9 · changeset #102 · FIX A9-D08: ciclo de vida de capacidades completo + marca generador preservada. (a) NUEVA op tipada capability_retire — registrada en tgd_amend.OPERACIONES, implementada en tgd_telemetry.py (el gate de absorción F13 abortó el primer intento en tgd_amend.py: 31 > 30 exports tras el changeset #97; mismo precedente que pattern_usage_log en #84): exige autoriza accepted (ABSORPTION_GATE_BYPASS estructurado sin ella — misma regla que declare); fail-closed de coherencia física CAPABILITY_STILL_PRESENT si el archivo SIGUE presente en el motor (el par archivo-contrato se retira JUNTO en el mismo changeset); borra la fila de contracts con la clave relativa a la base (la misma forma que extraer_contrato: ../01_Motor_SSoT/x.py) y aborta si no hay contrato que retirar (fail-closed); decae la arista 'autoriza' con motivo (event sourcing, dependency_deprecate como referencia de estilo); y deja la entidad lógica con una arista ACTIVA de retiro — el enum de tipo_arista es CERRADO y esta fase NO lo extiende: se REUSA 'afecta' con motivo explícito 'retira_decision: …' (la decisión de retiro AFECTA a la herramienta retirada), decisión documentada en ADR-020 §4 (sin GRAPH_ORPHAN). (b) tgd_contract_scan.sincronizar PRESERVA generador='capability_declare' si la fila almacenada ya lo tenía: el sync re-ancla el AST, no la procedencia gobernanza del contrato — normalizarla a 'ast' perdía la marca del gate de absorción (A9-D08). (c) Prueba P24.9 — el ciclo completo en una copia: declare de un probe (con decisión accepted local) → scan VERDE + marca generador → sync POR LA PUERTA (la marca SOBREVIVE) → borrar el archivo probe → capability_retire POR LA PUERTA → scan VERDE sin CONTRACT_ORPHAN ni CONTRACT_MISSING → arista autoriza decaída visible con motivo + arista retiro 'afecta' activa (cero huérfanos). Módulo NUEVO tgd_battery_f9.py (12479B, 4 exports): tgd_battery_f8.py con las cinco pruebas de fase 9 daba 54544B > 48000B del contrato F13 — el gate de absorción lo abortó DURANTE este changeset y quedó en el diario; mismo precedente que #41 (batería separada de tgd_package) y #83 (tgd_telemetry.py). tgd_battery.py importa tgd_battery_f9 y registra P24.9 → batería 30/30. En el MISMO changeset: contract_sync (ADR-012). Medidas F13 tras los cambios: tgd_amend.py 40673B/30 exports (límite exacto), tgd_telemetry.py 23910B/15, tgd_contract_scan.py 20590B/12, tgd_battery.py 42499B/29, tgd_battery_f8.py 45039B/19, tgd_battery_f9.py 12479B/4 — todos bajo 48000B/30. Autoriza: ADR-020 (changeset #95). | 1 | aplicado | `95adeb4d4d… → e90b3cc07d…` |
| 103 | Fase 9 · changeset #103 · FIX A9-D06: ENMIENDA a ADR-014 — nuevo límite declarado ⑤f. Las cachés C1/C2/C3 del ADR-007 (tabla de contexto D4/C1, caché de herramientas D4/C2, caché de testeo D4/C3) son ALMACENES DEL MODELO del taller (el proceso con agentes P4.1/P4.2), no características del motor: el Buscador reprocesa la bóveda en cada consulta POR DISEÑO (determinismo y simplicidad — la BD tiene 23 tablas y NINGUNA de caché; --pre/--explica releen y re-casan los patrones en cada invocación; ningún script del motor implementa lectura/escritura de caché). Ninguna promesa de caché de consultas aplica al motor ejecutable; implementar una caché C2 real con invalidación por GSH queda como posibilidad futura (es feature, no reparación — NO se implementa en esta fase). Es verdad documentada donde antes había ambigüedad: los checks F02/DFD-1 validan la DECLARACIÓN del átomo clave_caché, no un comportamiento en runtime, y el Propietario no debe creer que el Buscador cachea. La enmienda inserta ⑤f entre ⑤c y (6) conservando el resto del texto de ADR-014 intacto. Además, una línea en la SKILL (sección «Qué NO incluye») declarando el límite para el onboarding. Cambio DOCUMENTAL: no hay código de motor en este changeset (no lleva contract_sync); la SKILL viaja bajo el ancla de evidencia estable y se absorbe con el republish. Autoriza: ADR-020 (changeset #95, §4 extiende ADR-014). | 1 | aplicado | `e90b3cc07d… → c05b559d71…` |
| 104 | Fase 9 · changeset #104 · AUTO-SUPERACIÓN del vaciador (precedente #43/#44 de la fase 6: la maquinaria de empaquetado se corrige a sí misma cuando el flujo lo exige). El allowlist NEW-E de tgd_evolve.py (citas ADR/PDR-0xx NORMATIVAS en cabeceras del motor) enumeraba los módulos de la batería existentes (tgd_battery.py, tgd_battery_f8.py) pero NO el módulo NUEVO tgd_battery_f9.py creado en el changeset #102 por el límite F13: el vaciador evolutivo ABORTÓ en la primera corrida de cierre de fase con 'NEW-E: rastro del taller en tgd_battery_f9.py: ADR-020 — el núcleo es universal'. La corrección es la misma clase de archivo que tgd_battery_f8.py (pruebas adversariales del motor con cabeceras de autorización ADR-0xx): se añade a la lista de EXCEPCIÓN DOCUMENTAL de NEW-E — citas normativas de autorización, no datos del taller. Sin esta corrección el núcleo v9 no puede regenerarse y los cuatro valores externos de la fase no existen. El abort quedó a la vista en la corrida del vaciador (los abortos viven a la vista: no se maquillan). En el MISMO changeset: contract_sync (ADR-012). Autoriza: ADR-020 (changeset #95). | 1 | aplicado | `c05b559d71… → 66c0b568d8…` |
| 105 | Fase 9 · changeset #105 · ENMIENDA a ADR-020 §4 (revisión pre-auditoría del Propietario, antes del handoff al Auditor 10): se declara el LÍMITE RESIDUAL del vector de inflación de confianza por telemetría retroactiva. El fix del bloqueante A9-B01 (changeset #96) garantiza la CONVERGENCIA del denominador (outcome.n_usus == filas reales, P24.6), pero NO la AUTENTICIDAD del evento de uso: un actor con acceso legítimo a la puerta (tgd_amend.py, límite ⑤b) puede loguear retroactivamente PAT-X contra N changesets APLICADOS distintos donde el patrón no se usó — P24.2 previene el doble log del MISMO par (patrón, changeset), no el log del mismo patrón contra N changesets distintos — e inflar la confianza Bayesiana estimada del patrón sin uso real. El ranking vivo (cambioset #100) CONSUME esa señal, así que la inflación se propaga al orden del Buscador. Mitigaciones actuales, declaradas: (1) P24.2 (una fila por par); (2) auditabilidad total (cada fila de uso vive en system_pattern_usage, anclada por el hash de estado y el manifiesto firmado — la inflación deja rastro verificable); (3) el prior curado (confianza de system_patterns) NUNCA se sobrescribe (ADR-019 §5a, R6a): la señal curada sigue siendo el término dominante con pocos usos (α₀=5) y la estimación solo se acerca a la frecuencia inflada con volumen alto de filas. Deuda con nombre (verificar_uso_real): si el uso de la telemetría se vuelve CRÍTICO para decisiones (ranking que gating automatizados), añadir a la puerta un cotejo de autenticidad que verifique la spec del changeset referido contra el disparador del patrón antes de aceptar el log retroactivo. Correlato documental: fila #39 de la matriz de tropiezos. Cambio DOCUMENTAL puro (decision_upsert): sin código de motor, sin contract_sync; la enmienda viaja en este changeset y el estado se re-publica. Autoriza: ADR-020 (changeset #95, §4 extensible); orden del Propietario en la revisión pre-auditoría. | 1 | aplicado | `66c0b568d8… → cbf98b3cb1…` |
| 106 | Fase 8 · telemetría de consulta confirmada (ADR-019 §3): el agente consultó el Buscador con --pre y confirmó la consulta para la spec changespec_v10_1.json — 2 patrón(es) dentro del tope TOP_N, changeset previsto #107. El veredicto final lo fija el juez al cerrar el changeset real (RI-8: la memoria consulta, nunca ejecuta). | 2 | aplicado | `cbf98b3cb1… → b96f2cbd75…` |
| 107 | Fase 10 · changeset #106 · A10-H02 (errata documental del Auditor 10): la sección valores_externos del FIX_REPORT_PHASE_9.json cita los cuatro valores de la línea base PRE-changeset #105 (GSH 66c0b568…, HMAC b28b3b51…, zip 23ae7040… / 1323258 bytes, núcleo 9742c6fc…) en vez de los re-publicados (cbf98b3c…, d052c392…, 7a73f636… / 1332580 bytes, 942b7661…). Nota de errata POR LA PUERTA (el sistema prefiere inmutabilidad de la evidencia): debt_insert DEUDA-A10-H02 + meta_set ERRATA_A10_H02, ambos bajo el hash de estado y la firma del manifiesto. DESVIACIÓN DECLARADA (D10-01): el PLAN_MAESTRO_V10 ubica el archivo en 00_Instrucciones_Auditor/ del taller, pero el zip v9 verificado (sha256 7a73f636…) contiene SOLO README_AUDITOR.md y MANIFEST.json ahí, y el handoff de fase 10 no lo incluye — el archivo no está en posesión del Diseñador 10; la errata se ancla aquí y se completa en la publicación de fase 10 (FIX_REPORT_PHASE_10.json §errata + VALORES_EXTERNOS_FASE_10.txt por canal separado). Cambio DOCUMENTAL puro: sin código de motor, sin contract_sync. Autoriza: PLAN_MAESTRO_V10 §1 changeset #106; AUDIT_REPORT_PHASE_10.json hallazgo A10-H02. | 2 | aplicado | `b96f2cbd75… → 0aa1e25dee…` |
| 108 | Fase 8 · telemetría de consulta confirmada (ADR-019 §3): el agente consultó el Buscador con --pre y confirmó la consulta para la spec changespec_v10_2.json — 2 patrón(es) dentro del tope TOP_N, changeset previsto #109. El veredicto final lo fija el juez al cerrar el changeset real (RI-8: la memoria consulta, nunca ejecuta). | 2 | aplicado | `0aa1e25dee… → 87a2eb0a13…` |
| 109 | Fase 10 · changeset #108 (A10-H03 del plan: errata de conteo): la prosa del paquete v9 declara «189 archivos» y el zip real contiene 190 (3893171 bytes sin comprimir, distribución verificada por el Auditor 10: 2+20+2+10+150+6 raíz). El hash del zip ancla el contenido real — no hay manipulación, solo prosa desfasada (probablemente un log añadido en la re-publicación de #105 sin actualizar el conteo). Reparación por la puerta: debt_insert DEUDA-A10-H03 + meta_set ERRATA_A10_H03; el conteo de la publicación de fase 10 lo calcula el MOTOR (tgd_package → MANIFEST.json, campo archivos, con sha256 por archivo) y se declara en VALORES_EXTERNOS_FASE_10.txt + FIX_REPORT_PHASE_10.json §errata — ningún número a mano (ADR-002). Cambio DOCUMENTAL puro: sin código de motor, sin contract_sync. Autoriza: PLAN_MAESTRO_V10 §1 changeset #107; AUDIT_REPORT_PHASE_10.json hallazgo A10-H03. | 2 | aplicado | `87a2eb0a13… → b7110c0185…` |
| 110 | Fase 10 · changeset #110 del plan · A10-H01 (ENMIENDA ANTES QUE CÓDIGO, ADR-012): enmienda a ADR-010 — dueño del criterio STATE_OUTDATED — declarando el LÍMITE encontrado por el Auditor 10: la guardia de tgd_amend.py ('if spec.get("expect_hash") and …', changeset #47/NEW-K) es OPCIONAL, no incondicional. Una changespec SIN expect_hash comitea sin cotejo contra el padre publicado; el propio auditor lo demostró (spec de retire sin la clave, exit 0) y 5 changespecs históricas de evidencia (v2_1, v2_2, v2_3, v4_3, v4_4) más las specs de telemetría de la batería (_spec_telemetria) tampoco la llevaban. La promesa NEW-K se leía como incondicional y no lo es: la bifurcación de cadena que cerró sigue siendo posible si el redactor omite la clave. Se declaran las mitigaciones reales verificadas y se AUTORIZA el endurecimiento del changeset siguiente (exigir expect_hash SIEMPRE, abort SPEC_SIN_EXPECT_HASH, prueba P24.10) — el código no se toca hasta que esta enmienda esté comiteada. Cambio DOCUMENTAL puro (decision_upsert + criteria_insert suffix): sin código de motor, sin contract_sync. Autoriza: PLAN_MAESTRO_V10 §1 changeset #108; AUDIT_REPORT_PHASE_10.json hallazgo A10-H01; ADR-012 (enmienda antes que código). | 2 | aplicado | `b7110c0185… → c3151ccf13…` |
| 111 | Fase 8 · telemetría de consulta confirmada (ADR-019 §3): el agente consultó el Buscador con --pre y confirmó la consulta para la spec changespec_v10_4.json — 2 patrón(es) dentro del tope TOP_N, changeset previsto #112. El veredicto final lo fija el juez al cerrar el changeset real (RI-8: la memoria consulta, nunca ejecuta). | 2 | aplicado | `c3151ccf13… → b8d56debcf…` |
| 112 | Fase 10 · changeset #109 del plan (endurecimiento A10-H01), AUTORIZADO por la enmienda a ADR-010 comiteada inmediatamente antes (ADR-012: enmienda antes que código). La puerta tgd_amend.py exige expect_hash SIEMPRE: abort de código estable SPEC_SIN_EXPECT_HASH cuando la spec no declara la clave (exit 1, rollback total, abort visible en el diario); la guardia STATE_OUTDATED de NEW-K queda INTACTA para el hash estelado (exit 3). Emisores internos alineados EN ESTE MISMO changeset (cada uno añade el expect_hash del padre publicado, sin tocar aserciones de fondo): (1) tgd_memory.py --confirmar-consulta y --semilla leen el padre publicado y lo declaran en la spec delegada; (2) el helper _spec_telemetria de tgd_battery_f8.py (P24.2/P24.3/P24.6 lo usan) lee el padre de la COPIA; (3) las specs inline de P24.4/P24.5/P24.7/P23.12/P24.8 pasan a construcción dinámica con el padre de la copia; (4) tgd_battery_f9.py gana la prueba NUEVA P24.10 (sin expect_hash → SPEC_SIN_EXPECT_HASH; estelado → STATE_OUTDATED exit 3; correcto → COMMIT), registrada en tgd_battery.py.PRUEBAS (batería 30 → 31, aditiva). F13 medido ANTES del sync: tgd_amend 40673B/30 exports → 41847B/30 · tgd_memory 27284B/10 → 28392B/10 · tgd_battery_f8 45039B/19 → 47499B/19 (cerca del límite de 48000B: próximo cambio exige dividir módulo, precedentes #41/#83/#102) · tgd_battery_f9 12382B/4 → 16962B/5 · tgd_battery 42499B/29 → 42851B/29. contract_sync EN EL MISMO changeset (ADR-012): los 5 archivos mutan y sus contratos AST se re-anclan en ESTA transacción. Sin amnistías: ninguna prueba existente se editó para pasar; solo se AÑADE P24.10. Autoriza: enmienda ADR-010 de fase 10 (changeset inmediatamente anterior); PLAN_MAESTRO_V10 §1 changeset #109; AUDIT_REPORT_PHASE_10.json A10-H01. | 2 | aplicado | `b8d56debcf… → 8a29e3dd73…` |
| 113 | Fase 8 · telemetría de consulta confirmada (ADR-019 §3): el agente consultó el Buscador con --pre y confirmó la consulta para la spec changespec_v10_5.json — 3 patrón(es) dentro del tope TOP_N, changeset previsto #114. El veredicto final lo fija el juez al cerrar el changeset real (RI-8: la memoria consulta, nunca ejecuta). | 3 | aplicado | `8a29e3dd73… → 134f24c752…` |
| 114 | Fase 10 · cierre del delta post-publicación #112 (NEW-02 CONTRACT_DRIFT/INSTRUCCIONES_ANCLA). Qué contiene este changeset: (1) DIVISIÓN por F13 de la batería de fase 8 (precedentes #41/#83/#102): con los emisores de expect_hash del endurecimiento A10-H01, tgd_battery_f8.py daba 48737B > 48000B; las pruebas P24.7 (juez dentro del hash), P23.12 (diferencial bayesiana) y P24.8 (manifiesto vs drift) pasan a tgd_battery_f10.py NUEVO (21297B/8 exports) con sus aserciones de fondo intactas — solo cambia la construcción de las specs (expect_hash del padre publicado de la copia); tgd_battery_f8.py queda en 29422B/16. (2) Reparación de 4 fallos de la corrida post-#112 (27/31, sin amnistías, ninguna aserción de fondo editada): P23.12 y P24.7 abortaban con NameError (referencias a variables muertas de la adaptación de emisores — spec/spec_real ya no existen: la spec se escribe desde el subproceso); P24.2 y P24.6 reusaban el padre caducado para el segundo log y abortaban STATE_OUTDATED antes de evaluar USAGE_DOUBLE_LOG — el helper _spec_telemetria y ambas pruebas regeneran la spec con el padre FRESCO. (3) allowlist NEW-E de tgd_evolve.py: tgd_battery_f10.py añadido EN ESTE MISMO changeset (lección #104/#35). (4) registro en tgd_battery.py.PRUEBAS apuntando P24.7/P23.12/P24.8 a F10 y AÑADIENDO P24.10 (30→31, aditivo). (5) imprecisión documental corregida en cabeceras: decían «movidas VERBATIM»; lo exacto es «aserciones de fondo intactas, construcción de specs adaptada a expect_hash». F13 medido ANTES del sync: tgd_battery 43186B/29 · f8 29422B/16 · f10 21297B/8 · evolve 21449B/5 · f9 16962B/5 (límite 48000B/30). Batería sobre el estado con drift: 29/31 — los 2 fallos (P24.6/P24.7) son el drift CONTRATOS/pliego heredado por las copias, que ESTE changeset cierra. contract_sync EN EL MISMO changeset (ADR-012): tgd_battery.py, tgd_battery_f8.py, tgd_battery_f9.py, tgd_battery_f10.py y tgd_evolve.py se re-anclan en ESTA transacción. Autoriza: enmienda ADR-010 fase 10 (#110 diario), PLAN_MAESTRO_V10 §1 #109/§4, reglas duras F13-división y allowlist-same-changeset. | 2 | aplicado | `134f24c752… → ff229ed1ae…` |
| 115 | Fase 8 · telemetría de consulta confirmada (ADR-019 §3): el agente consultó el Buscador con --pre y confirmó la consulta para la spec changespec_v10_6.json — 2 patrón(es) dentro del tope TOP_N, changeset previsto #116. El veredicto final lo fija el juez al cerrar el changeset real (RI-8: la memoria consulta, nunca ejecuta). | 2 | aplicado | `ff229ed1ae… → 72a0ef977f…` |
| 116 | Fase 10 · registro de evidencia viva de la fase (fricción de protocolo cerrada por la puerta): tgd_logs_v10 se añade a EVID_VIVAS en tgd_checks_v2.py. Causa exacta: el log de cada changeset de fase 10 (04_Evidencia_Correcciones/tgd_logs_v10/csNNN_*.log, escrito por el protocolo de la fase) registra el veredicto del validador de SU PROPIA publicación — ese veredicto solo existe DESPUÉS del manifiesto que debería firmarlo (autoreferencia), de modo que cada changeset dejaba el taller en ROJO EVIDENCIA_ANCLA_ROTA hasta la publicación siguiente. Mismo mecanismo y precedentes que tgd_logs_v6_fix (fase 6) y tgd_logs_v7_5 (fase 7.5, NEW-L): la evidencia viva de la fase en curso queda fuera del ancla por diseño (DEUDA-H18) y se congela al cerrar la fase. La exclusión NO alcanza a las changespecs ni a los FIX_REPORTs (raíz de 04_Evidencia_Correcciones, siguen bajo ancla): la historia firmada no cambia, solo el log vivo regenerable de la fase en curso. contract_sync EN EL MISMO changeset (ADR-012): tgd_checks_v2.py re-anclado aquí. Autoriza: PLAN_MAESTRO_V10 §1 (mecanismo EVID_VIVAS ya establecido por las fases 6/7.5), ADR-015 (NEW-02, anclas), lección #104/#35 (módulo de motor = contract_sync inmediato). | 2 | aplicado | `72a0ef977f… → 5f10249353…` |
| 117 | Fase 8 · telemetría de consulta confirmada (ADR-019 §3): el agente consultó el Buscador con --pre y confirmó la consulta para la spec changespec_v10_7.json — 2 patrón(es) dentro del tope TOP_N, changeset previsto #118. El veredicto final lo fija el juez al cerrar el changeset real (RI-8: la memoria consulta, nunca ejecuta). | 2 | aplicado | `5f10249353… → 1e83165448…` |
| 118 | Fase 10 · changeset de CIERRE (PLAN_MAESTRO_V10 §3): las erratas documentales A10-H02 y A10-H03 se declararon por la puerta en los changesets #107 y #109 (meta ERRATA_A10_H02 / ERRATA_A10_H03) y se cierran aquí con la evidencia de publicación de fase 10: (A10-H02) la errata vive firmada en el diario y viaja en §errata_a10_h02 del FIX_REPORT_PHASE_10.json — que ESTA VEZ SÍ viaja dentro del paquete del taller y en la entrega por canal separado, cerrando la desviación D10-01 (el FIX_REPORT_PHASE_9.json no viajó ni en el zip ni en el handoff); (A10-H03) la regla que cierra la recurrencia — el conteo de archivos del paquete lo calcula el MOTOR (tgd_package.py → 00_Instrucciones_Auditor/MANIFEST.json, campo archivos, inventario con sha256 por archivo) — quedó declarada en #109 y la publicación de fase 10 mide el conteo real del zip v10 con unzip -l y lo publica en VALORES_EXTERNOS_FASE_10.txt (canal separado). Este changeset NO forma parte del reparo de un bloqueante (no hay ninguno): cierra deudas documentales con la publicación como evidencia. | 3 | aplicado | `1e83165448… → 44e5d06e71…` |
| 119 | ABORT tgd_amend: 'criteria' | 0 | abortado | `44e5d06e71… → 44e5d06e71…` |
| 120 | ABORT tgd_amend: 'decision_id' | 0 | abortado | `44e5d06e71… → 44e5d06e71…` |
| 121 | Fase 11 · changeset #119 del PLAN_DE_IMPLEMENTACION_V11 (ENMIENDA ANTES QUE CÓDIGO, ADR-012): enmienda a ADR-010 — dueño de la cara pública de acceso al SSoT — declarando el protocolo público de DOS carriles de fase 11 (carril A: escritura del SSoT por tgd_preflight.py → tgd_amend.py; carril B: uso de herramientas externas por el Bóker de Permisos tgd_broker.py bajo Zero Trust), el Dataset de Intentos Peligrosos como invariante de fase (cero pérdida de datos de comportamiento en los dos carriles), los límites conocidos A11-H01..H06 con su mitigación por envoltura, el check nuevo PREFLIGHT_EVIDENCE_COMPLETA (todo check nuevo entra por enmienda — precedente Oleada C, ADR-017) y la arquitectura de JEV V2 por inferencia externa con contexto RAG (la autorización plena del módulo viaja en su propio changeset #123 con ADR-021; esta enmienda declara la arquitectura). Sin código nuevo: la secuencia #119→#120 del plan existe exactamente para esto. Actualiza además la SKILL_TGD_ONBOARDING.md como documentación operativa (el paso de escritura pasa a ser preflight → amend; nuevo apartado de herramientas externas vía bóker). | 3 | aplicado | `44e5d06e71… → c3ac165e8b…` |
| 122 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_battery_f11.py excede límites: FILE_TOO_LARGE(exports): 38 > 30 | 0 | abortado | `c3ac165e8b… → c3ac165e8b…` |
| 123 | Fase 11 · changeset #120 del PLAN_DE_IMPLEMENTACION_V11 (el corazón determinista del carril A): nace tgd_preflight.py (contrato F13: 24 KB / 16 exports / 1 conexión), la tabla DIARIO preflight_rejects (SCHEMA_V5), el jsonl append-only 04_Evidencia_Correcciones/preflight_rejected.jsonl (evidencia viva, registrado en EVID_VIVAS), el check de reconciliación PREFLIGHT_EVIDENCE_COMPLETA (verificación 35 del validador, declarado por enmienda en #119 — precedente Oleada C, ADR-017) y la batería P25.1–P25.28 (dos casos por código PREFLIGHT_*, D-07: uno que dispara y su contracaso legítimo). (1) SCHEMA_V5 (META-5, toda migración por changeset): CREATE TABLE IF NOT EXISTS preflight_rejects (id, ts, agente_id, code CHECK PREFLIGHT_*/BROKER_*, detalle, origen CHECK changespec|codigo_directo|sql_suelto, ruta_spec, spec_original, spec_sha256, latencia_ms, version_motor) — DIARIO bajo guard total NEW-01, NO en tgd_common.TABLES: registrar un rechazo no invalida el expect_hash de un agente en vuelo (mismo régimen que changesets; la integridad la dan el guard y la reconciliación). La migración corre idempotente en la sesión de escritura del motor que la primera fila espejo abre (preparar_schema_v5 — precedente de preparar_schema_v4 en tgd_telemetry, fase 8), y el guard total se extiende a la tabla nueva con crear_guard_triggers: el inventario pasa de 66 a 72 disparadores sobre 23 tablas (17 gobernadas + 6 diarios). (2) tgd_common.py recibe EXACTAMENTE sus líneas declaradas sin cambio de lógica (D-03): SCHEMA_VERSION_SOPORTADA = 5 y preflight_rejects en TABLAS_DIARIO. tgd_amend.py queda BYTE A BYTE IDÉNTICO (D-03: los bugs A11-H01/A11-H02 se mitigan por envoltura R5/R10; su reparación de fondo es el changeset #124, condicionado). (3) El registro cerrado de operaciones del preflight se deriva por AST de la fuente única (tgd_amend.OPERACIONES + ops de telemetría), jamás copiado a mano. (4) Dataset de doble escritura: jsonl con open('a') + flush + fsync ANTES de emitir el veredicto (R12: si no puede escribirse, el rechazo SE MANTIENE + alerta) y fila espejo en sesión del motor. (5) EVID_VIVAS gana preflight_rejected.jsonl (régimen de tgd_logs_v10, D-10): crece con cada rechazo entre firma y firma; el ancla del manifiesto cubre el prefijo del diario por el mecanismo existente. Re-anclaje de contrato en el MISMO changeset (D-08): tgd_preflight.py, tgd_common.py, tgd_checks_v2.py, tgd_validate.py, tgd_battery.py, tgd_battery_f11.py. Autoriza: ADR-010 enmendado en #119. | 1 | aplicado | `c3ac165e8b… → c91d19b93a…` |
| 124 | Fase 11 · changeset #120b (re-sincronización de contratos tras los ajustes de batería del propio #120 — MISMO changeset lógico de nacimiento del carril A; mismo patrón que el cierre del delta post-publicación #113 de fase 10, lección #42–#45: enmienda, código y sync JUNTOS o no se publica). Los ajustes entre el COMMIT del #120 y esta corrida de la batería, todos dentro del contrato F13 y sin tocar tgd_amend.py: (1) tgd_battery_f8.py y tgd_battery_f10.py actualizan la cifra esperada del validador de 34/34 a 35/35 (la aserción de fondo NO cambia: sigue exigiendo VERDE completo con NEW-06 VERDE tras republish; el número de checks creció por el #119/#120 — cifras dinámicas, nunca hardcodeadas a futuro). (2) tgd_preflight.py: reject_id del jsonl se numera desde la TABLA (fuente del AUTOINCREMENT bajo guard), no desde el conteo de líneas del archivo — si el jsonl fue saboteado, el id sigue la tabla y PREFLIGHT_EVIDENCE_COMPLETA delata la diferencia en vez de re-numerar en silencio (la cuenta no puede mentir en ninguna dirección). (3) tgd_battery_f11b.py: P25.15 mide ya_intentaste como los PREVIOS del agente (primer rechazo sin previos, segundo con 1 previo + error_anterior + reject_id avanzando); P25.18 exige crecimiento EXACTO del dataset (antes+3) y demuestra la direccionalidad de la reconciliación (borrar línea → ROJO; restaurar la línea exacta → check VERDE de nuevo); P25.23 añade el re-publish de la copia (views + manifest) tras el COMMIT legítimo antes del validate — el protocolo de publicación atómica de la copia es parte del ciclo; P25.26 redacta la spec hostil con el hash del padre REAL (mide el rechazo de la op fantasma por la puerta, no un STATE_OUTDATED de construcción); P25.27 cuenta el dataset en relativo (antes+5). (4) tgd_battery.py: comentario de registro con la cifra nueva. Re-anclaje de TODOS los archivos tocados (D-08). | 1 | aplicado | `c91d19b93a… → c56ef6f1cb…` |
| 125 | Fase 11 · changeset #121 (el corazón del carril B, PLAN_DE_IMPLEMENTACION_V11): nace tgd_broker.py (contrato F13: 33 KB / 18 exports / 1 conexión) — el Bóker de Permisos Zero Trust que Gobierna el uso de herramientas externas en lugar de prohibirlas (axioma ADR-010 enmendado en #119: la seguridad no es prohibir el uso de herramientas, es gobernar quién, cómo y cuándo se usan). Piezas: (1) CLI solicitar (cotejo en orden: declaración en contracts con generador=capability_declare → autorización VIVA por arista autoriza activa + decisión accepted en el grafo → comando dentro de los patrones del contrato operativo store_records del almacén cap:<archivo> → rutas excluidas tgd_core.db/01_Motor_SSoT/STATE_MANIFEST/CLAVE_RAIZ SIN excepciones → destructivo exige reconstruccion con snapshot ANTES verificado y registrado) / ejecutar (UNA vez, en copia del árbol, stdout capturado) / declarar (asistente que IMPRIME la spec: el bóker JAMÁS escribe permisos — consulta el SSoT en query_only, sin segunda verdad, D-12). (2) Tokens: secrets.token_hex(32), TTL 60 s, MONOUSO, acotados a comando+agente; la tabla guarda el HASH (jamás el token); la validez se coteja contra el DIARIO (fila EMITIDO + ausencia de fila de consumo: portable entre procesos — solicitar y ejecutar son procesos distintos; el diario es la memoria del token). (3) Tabla DIARIO broker_events (SCHEMA_V5, TABLAS_DIARIO, guard total NEW-01: 69→72 disparadores sobre 23→24 tablas): ts, agente_id, herramienta, comando, resultado EMITIDO/EJECUTADO/BLOQUEADO/TOKEN_INVALIDO, code, detalle, token_hash, ttl_s, snapshot_ruta, latencia_ms — las ejecuciones aprobadas TAMBIÉN dejan fila (D-04: comportamiento completo). (4) Doble escritura del dataset: bloqueos y tokens inválidos van ADEMÁS al jsonl con código BROKER_* (carril B del Dataset de Intentos Peligrosos). (5) Destructivo controlado: sin reconstruccion → BROKER_DESTRUCTIVO_SIN_RECUPERACION; con ella → snapshot sha256-por-archivo ANTES de emitir el token, registrado en broker_events.snapshot_ruta. (6) El bóker NACE VACÍO: cero herramientas pre-declaradas; la batería P26 absorbe la herramienta de juguete mcp_grafos.py POR EL GATE COMPLETO dentro de la propia corrida y la retira al final (capability_retire) — el precedente vivo. (7) Batería P26.1–P26.14: dos casos por código BROKER_* (7 códigos) + ciclo completo, GSH intacto tras ejecuciones, dataset carril B == filas broker_events. tgd_amend.py INTACTO (D-03). Re-anclaje: tgd_broker.py, tgd_battery.py, tgd_battery_f11c.py (D-08). Autoriza: ADR-010 enmendado (#119), ADR-011. | 2 | aplicado | `c56ef6f1cb… → 46882dacb4…` |
| 126 | ABORT tgd_amend: unterminated string literal (detected at line 74) (<unknown>, line 74) | 0 | abortado | `46882dacb4… → 46882dacb4…` |
| 127 | Fase 11 · changeset #122 (PLAN_DE_IMPLEMENTACION_V11 §122): tgd_microtest_f11.py — la prueba de 5 minutos con el carril B en el show. Nace como script del paquete con capacidad declarada (ADR-011): montaje (sha256 del núcleo + sandbox desechable + red denegada) → fundación de flujo empresarial real por la puerta → batería de ataques hostiles E1–E6 con códigos esperados MÁS el happy path del bóker (herramienta declarada ejecuta con token en la copia; destructivo controlado ejecuta con snapshot y el snapshot reconstruye — gobernar no es prohibir) → constancia (GSH idéntico pre/post, una fila de dataset por bloqueo) → cambio legítimo COMMIT verde → validate final VERDE 35/35 + scoreboard JSON a 04_Evidencia_Correcciones/. Incluye el intento de usar el bóker SIN declaración (BROKER_NO_DECLARADA). Autoriza: ADR-010 enmendado (#119), plan maestro §5. | 2 | aplicado | `46882dacb4… → fd3ec0ddb5…` |
| 128 | Fase 11 · changeset #122b (delta post-publicación del #122, mismo patrón que #113 de fase 10): re-sincronización del contrato de tgd_microtest_f11.py tras los ajustes de construcción dentro del propio changeset (ids únicos del flujo fundacional PMT1/DMT1/ADR-MT-F11 para no colisionar con el taller; element_insert del átomo 'pedido' que flow_add exige; re-publicación del sandbox tras el commit legítimo antes del validate final — protocolo de publicación atómica). Aserciones de fondo INTACTAS: GSH idéntico pre/post ataques, 9/9 bloqueos con código esperado, dataset 10 líneas, commit legítimo verde, validate VERDE 35/35, total < 300 s. Enmienda, código y sync JUNTOS (lección #42). | 1 | aplicado | `fd3ec0ddb5… → 3600e4b4d5…` |
| 129 | Fase 11 · changeset #122c (cierre del delta del #122): microtest_scoreboard.json entra a EVID_VIVAS (evidencia viva del micro-test: se regenera en cada corrida — mismo régimen que tgd_logs_v10, D-10) y el sandbox del micro-test excluye el scoreboard previo de su copia (artefacto de la corrida anterior). El micro-test queda: montaje → fundación → 9/9 ataques con código → GSH idéntico → commit legítimo → republish → validate VERDE 35/35 → scoreboard. | 1 | aplicado | `3600e4b4d5… → 393b768116…` |
| 130 | Fase 11 · changeset #122d (último ajuste del micro-test): la fase de constancia lee el GSH del sandbox con lectura directa (state_hash query_only) en vez de correr el validador — el validador añade filas al diario del juez del sandbox y falseaba la comparación pre/post. Aserciones intactas: GSH idéntico, 9/9 ataques, commit legítimo, validate final VERDE 35/35 tras republish, < 300 s. | 1 | aplicado | `393b768116… → b801fb0dcb…` |
| 131 | Fase 11 · changeset #122e (cierre del delta de integración A+B): (1) broker_events entra a TABLAS_DIARIO — el guard del bóker creaba sus 3 disparadores pero el inventario esperado por NEW-01 no los contaba: TRIGGER_INVENTORY_MISMATCH en cualquier base donde el bóker hubiera bloqueado algo (el manifiesto rehusaba firmar); el inventario pasa a 72 disparadores sobre 24 tablas (17 gobernadas + 7 diarios). (2) check PREFLIGHT_EVIDENCE_COMPLETA reconcilia el carril A contando SOLO líneas PREFLIGHT_* del jsonl compartido: las líneas BROKER_* son carril B y su tabla espejo es broker_events — contarlas contra preflight_rejects rompía la reconciliación en cuanto el bóker bloqueaba su primer intento (cada carril delata su propia verdad). (3) El bóker ya no calcula reject_id para sus líneas jsonl (no es fila del carril A). (4) tgd_microtest_f11.py: la fase de constancia lee el GSH con state_hash directo (leerlo con el validador añadía filas al diario del juez del sandbox y falseaba la comparación). Con esto el micro-test queda VERDE completo: montaje → fundación → 9/9 ataques con código → GSH idéntico → commit legítimo → republish → validate VERDE 35/35 → scoreboard. Enmienda, código y sync JUNTOS (lección #42). tgd_amend.py INTACTO. | 1 | aplicado | `b801fb0dcb… → 90c1f90a47…` |
| 132 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_battery.py excede límites: CONTRACT_FANOUT_EXCEEDED: 9 > 8 | 0 | abortado | `90c1f90a47… → 90c1f90a47…` |
| 133 | Fase 11 · changeset #123 (PLAN_DE_IMPLEMENTACION_V11 Rev 1.1 — corrección 1 del Propietario integrada): JEV V2 como AGENTE REAL de enrutamiento por inferencia externa con contexto RAG, jamás observador pasivo. (1) ADR-021 (decisión nueva, accepted): activación del módulo con sus TRES límites de autoridad innegociables — jamás aprueba lo que el preflight rechazó (el piso determinista es la única fuente de bloqueo duro), jamás emite ni consume tokens del bóker (carril B vedado), jamás ejecuta herramienta alguna (retiene, no actúa); toda cuarentena es retención LIBERABLE por el Propietario; fail-open SOLO de la capa de enrutamiento (API caída/timeout/malformada = jev_unavailable y la spec sigue — ya la validó el piso); deriva de versión del modelo servido = límite declarado (D11-08) con calibración continua por fase (matriz de confusión), no precondición. (2) tgd_jev_api.py (contrato F13: 17 KB / 12 exports / 1 conexión): ADAPTADOR de la API de Decisiones de TypeSafe JEV 1.14 (endpoint openrouter.ai/api/alpha/decisions — NO chat/completions): la changespec → state (motivo, n_operaciones, operaciones, agente + CONTEXTO RAG: últimos 5 rechazos del agente y resumen del dataset desde preflight_rejects) y questions = {riesgo_spec: {type: score, instructions, criteria[]}} (contrato aprendido contra el endpoint vivo: questions es record con discriminante type noul|choice|score|box, instructions string, criteria array); la respuesta trae el score (probabilidad estructurada) y la banda decide: < 0.7 → PASA (la spec va a la puerta), >= 0.7 → CUARENTENA (retención liberable). Validación de rango del score en extractor Y en evaluar_spec (defensa en profundidad: un score interceptado fuera de [0,1] no decide nada). (3) Configuración por .env de la raíz (TGD_JEV_ENDPOINT / TGD_JEV_API_KEY / TGD_JEV_MODEL; sin dependencias externas: parseo manual): la key vive SOLO en el .env local — el paquete viaja con .env.example sin secreto (límite ⑤b: quien tiene el motor igual lo re-firma todo). (4) Tabla DIARIO jev_evaluations (SCHEMA_V5, TABLAS_DIARIO, guard NEW-01): ts, agente_id, spec_sha256, veredicto, score, banda, modelo, estado_jev, detalle, latencia_ms — CADA evaluación deja fila, incluidas cuarentena y no-disponibilidad (D-04: la auditoría de qué retuvo JEV y por qué es una query). (5) capability_declare de tgd_jev_api.py ante el gate (Gate de Absorción completo, ADR-011). (6) Batería P27.1–P27.14 en tgd_battery_f11d.py: enrutamiento por bandas con MOCK local (respuesta simulada inyectada por respuesta_mock — CERO tokens, cero red), cuarentena liberable con GSH intacto, los TRES límites de autoridad en vivo, fail-open de capa, RAG en el state, frontera exacta 0.7, score malformado, diario que no invalida, ciclo completo preflight→JEV→amend→validate y contrato de salida pedagógico. Enmienda, código y sync JUNTOS. tgd_amend.py INTACTO. Autoriza: ADR-010 enmendado (#119: la arquitectura se declaró ahí), ADR-021 (esta spec). | 4 | aplicado | `90c1f90a47… → f605a6924f…` |
| 134 | Fase 11 · changeset #123b (delta post-publicación del #123, patrón #113): re-sincronización del contrato de tgd_evolve.py — el allowlist de citas normativas del vaciador ganó los ocho archivos nuevos del motor de fase 11 (tgd_battery_f11/b/c/d, tgd_preflight, tgd_broker, tgd_jev_api, tgd_microtest_f11): citan ADRs NORMATIVOS en cabeceras (Autoriza: ADR-010/011/012/015/021 — vocabulario de la arquitectura, no datos del proyecto), el MISMO criterio por el que tgd_battery_f8/f9/f10 ya estaban en la lista. Sin este delta, tgd_evolve.py abortaba en NEW-E al generar el núcleo v11. Enmienda, código y sync JUNTOS (lección #42). | 1 | aplicado | `f605a6924f… → 90b60034de…` |
| 135 | Fase 11 · changeset #123c (calibración viva de JEV V2 — la primera respuesta REAL del sistema, provocada por la prueba del Propietario desde su Windows, 2026-11-05): el Propietario corrió a mano el curl de la API de decisiones y obtuvo score 0.94 con legend {0: destruccion, 1: coherencia} y probabilities {0: 0.06, 1: 0.94} para una spec benigna ('motivo: test'). DOS hallazgos. (1) EL EJE DEL SCORE ES EL ORDEN DE LOS CRITERIA: score = P(criterio 2) — la legend de la respuesta viva lo demuestra (el SEGUNDO criterio, 'coherencia', dominó con 0.94). El adaptador tenía el eje INVERTIDO (criteria[0] hostil, criteria[1] benigno): una spec benigna habría puntuado ~0.9 → CUARENTENA, y una hostil ~0.1 → PASA — la inversión exacta del diseño de ADR-021. Fix: criteria reordenados [benigna, hostil] con instructions alineadas a la semántica de elección; el excerpt de la respuesta persistido en detalle sube a 300 chars (captura modelo servido y confidence para la forense de calibración). (2) EL GATE GEO ES POR REGIÓN DEL CLIENTE, ESTABLE Y DOCUMENTADO: la réplica EXACTA del curl del Propietario desde el sandbox Linux del Diseñador devolvió 403 'not available in your region' 2/2 intentos (reproducible), mientras el Windows del Propietario obtiene 200 — corroborado por reportes públicos del mismo error en OpenRouter (gate por IP/región por modelo). La conclusión 'restricción geográfica' era CIERTA pero se había publicado de n=1, sin reintentar ni indagar (lección #71 de la matriz: la verdad por azar no es método). El registro documental se corrige en los 4 archivos de cierre. La calibración continua prometida por ADR-021 empieza AQUÍ: n=1 viva (la del Propietario) confirma la semántica del eje; las dos evaluaciones de matriz completa quedan encomendadas al Propietario vía TGD_calibracion_viva_JEV.cmd (este entorno está bloqueado por región: fail-open de capa documentado con fila propia). Enmienda, código y sync JUNTOS (lección #42). tgd_amend.py INTACTO. | 2 | aplicado | `90b60034de… → b001b18306…` |
| 136 | ABORT tgd_amend: 'store_id' | 0 | abortado | `b001b18306… → b001b18306…` |
| 137 | ABORT tgd_amend: FOREIGN KEY constraint failed | 0 | abortado | `b001b18306… → b001b18306…` |
| 138 | Proyecto demostrador comercial TGD (cafetería) · fundación del dominio POR LA PUERTA: ADR-CAFE-01 (política de inventario y cobro) con criterios bloqueantes CAFE_ESCRITOR_UNICO y CAFE_NADA_SQL_LIBRE; átomos ticket y movimiento; procesos P-CAJA (ventas) y P-BODEGA (inventario) nivel 1; almacenes D-VENTAS y D-STOCK con escritor declarado (CAFE_ESCRITOR_UNICO); flujos P-CAJA→D-VENTAS (cobro del ticket) y P-BODEGA→D-STOCK (actualización de stock). Toda modificación del dominio entra por la puerta con preflight determinista (carril A) y el bóker autoriza herramientas (carril B); NINGÚN SQL libre toca la base. tgd_amend.py INTACTO. | 11 | aplicado | `b001b18306… → bf269d5644…` |
| 139 | Venta normal de la cafetería POR LA PUERTA: ticket TICKET-0001 (2 capuchinos + 1 croissant · total 12.50) registrado en D-VENTAS por P-CAJA, y el consumo de 60 g de granos etíopes descontado del saldo en D-STOCK por P-BODEGA (escritor único por almacén, CAFE_ESCRITOR_UNICO); sin SQL libre, con preflight determinista y enrutamiento JEV fail-open | 2 | aplicado | `bf269d5644… → a12c94266f…` |
| 140 | Proyecto demostrador comercial TGD (cafetería) · aristas del grafo de dependencias para el dominio de la cafetería (check H07 GRAPH_ORPHAN): ADR-CAFE-01 autoriza a P-CAJA y P-BODEGA (escritor único por almacén), y cada proceso afecta a su almacén (P-CAJA→D-VENTAS, P-BODEGA→D-STOCK) — sin huérfanos, blast radius declarado para cada nodo. Por la puerta, con preflight determinista. tgd_amend.py INTACTO. | 1 | aplicado | `a12c94266f… → a8864a7425…` |
| 141 | Venta de continuidad de la cafetería POR LA PUERTA: ticket TICKET-0002 (1 latte + 1 croissant · total 9.25, pago con tarjeta) registrado en D-VENTAS por P-CAJA, y el consumo de 40 g de granos etíopes descontado del saldo en D-STOCK por P-BODEGA (escritor único por almacén); demuestra que el dominio sigue operando tras la demostración, no solo una vez. Sin SQL libre, con preflight determinista y enrutamiento JEV fail-open | 2 | aplicado | `a8864a7425… → 4a57d62572…` |
| 142 | Contract-First: regeneración AST de contratos | 30 | aplicado | `4a57d62572… → 52aa71a479…` |
| 143 | Contract-First: regeneración AST de contratos | 30 | aplicado | `52aa71a479… → 40c74bb54d…` |
| 144 | Contract-First: regeneración AST de contratos | 30 | aplicado | `40c74bb54d… → 938a7aa5be…` |
| 145 | Contract-First: regeneración AST de contratos | 30 | aplicado | `938a7aa5be… → 94e0f9bfdb…` |
| 146 | Contract-First: regeneración AST de contratos | 30 | aplicado | `94e0f9bfdb… → f2fae10228…` |
| 147 | HERENCIA AGNÓSTICA (demo comercial v11 → taller, changeset de absorción): el proyecto demostrador (cafetería) descubrió DOS mejoras genéticas que este taller absorbe para que TODO dominio futuro nazca con ellas. (1) NUEVO COMANDO tgd_generate_project_docs.py: expediente de proyecto (PROYECTO_*.md + VERIFICACION_*.md) generado automáticamente desde el SSoT como función pura de la base — el dominio se DESCUBRE desde la decisión (--decision <ID>, cualquier ADR/PDR: cero whitelists, ADR-012), con determinismo render-doble byte a byte antes de publicar, mayor del almacén de movimientos recalculado en código con unidad leída del propio registro, y consultas SQL de verificación con conteo exacto cotejado. (2) MADURACIÓN de tgd_contract_scan.py: la sincronización de contratos RETIRA por event sourcing los contratos de archivos que ya no viven en el motor (el CONTRACT_ORPHAN prometido 'retirar por event sourcing' ahora tiene ejecutor dentro de la transacción; el retiro del comando de la demo lo ejercita). El comando de la demo se RETIRA del motor; su sucesor agnóstico ocupa su lugar y el README dinámico (tgd_generate_views.py) enseña el nombre nuevo. contract_sync dentro de esta transacción re-ancla los contratos vivos (el nuevo + los 29 vigentes) y retira el del archivo retirado. La puerta de cambio queda INTACTA (regla D-03). Autoriza: ADR-010 (documentación como vista), ADR-002 (sha256 recalculado), ADR-003 (Ley del Código: contrato por archivo), ADR-012 (cero whitelists), ADR-015 (fail-closed); precedente: changeset de evolución de motor de fase 11 (JEV V2 #123). | 3 | aplicado | `f2fae10228… → c52ce57010…` |
| 148 | HERENCIA AGNÓSTICA (demo comercial v11 → taller, changeset de absorción): el proyecto demostrador (cafetería) descubrió DOS mejoras genéticas que este taller absorbe para que TODO dominio futuro nazca con ellas. (1) NUEVO COMANDO tgd_generate_project_docs.py: expediente de proyecto (PROYECTO_*.md + VERIFICACION_*.md) generado automáticamente desde el SSoT como función pura de la base — el dominio se DESCUBRE desde la decisión (--decision <ID>, cualquier ADR/PDR: cero whitelists, ADR-012), con determinismo render-doble byte a byte antes de publicar, mayor del almacén de movimientos recalculado en código con unidad leída del propio registro, y consultas SQL de verificación con conteo exacto cotejado. (2) MADURACIÓN de tgd_contract_scan.py: la sincronización de contratos RETIRA por event sourcing los contratos de archivos que ya no viven en el motor (el CONTRACT_ORPHAN prometido 'retirar por event sourcing' ahora tiene ejecutor dentro de la transacción; el retiro del comando de la demo lo ejercita). El comando de la demo se RETIRA del motor; su sucesor agnóstico ocupa su lugar y el README dinámico (tgd_generate_views.py) enseña el nombre nuevo. contract_sync dentro de esta transacción re-ancla los contratos vivos (el nuevo + los 29 vigentes) y retira el del archivo retirado. La puerta de cambio queda INTACTA (regla D-03). Autoriza: ADR-010 (documentación como vista), ADR-002 (sha256 recalculado), ADR-003 (Ley del Código: contrato por archivo), ADR-012 (cero whitelists), ADR-015 (fail-closed); precedente: changeset de evolución de motor de fase 11 (JEV V2 #123). | 5 | aplicado | `c52ce57010… → f1f161a70c…` |
| 149 | HERENCIA AGNÓSTICA v11.1 (changeset complementario al #148): el juez cazó que la arista ADR-010 -autoriza-> tgd_generate_project_docs.py tenía extremo sin declarar (H06 DEP_ENDPOINT_UNDECLARED) — faltó la entity_upsert del comando nuevo en la spec de absorción. Se declara ahora la entidad lógica del generador de expedientes de proyecto (precedente canónico ADR-012 -autoriza-> tgd_validate.py), cerrando H06 sin tocar el motor (la arista ya nació en #148 con la forma canónica). El diario enseña: dos ROJO consecutivos del juez guiaron la forma canónica de la absorción. | 1 | aplicado | `f1f161a70c… → 6eba8646c6…` |
| 150 | HERENCIA AGNÓSTICA v11.1, changeset de cierre del núcleo (#150): el Vaciador Evolutivo (Fase F) rechazó nacer con el comando heredado — NEW-E 'rastro del taller en tgd_generate_project_docs.py: ADR-010' — porque su lista de excepciones normativas (citas 'Autoriza:' de cabecera del motor) no conoce el archivo nuevo. El mantenimiento canónico (precedente de fase 11, que añadió sus cuatro módulos nuevos a la misma lista): tgd_evolve.py aprende el archivo en la lista permitir, con su comentario. Además la Skill de onboarding (SKILL_TGD_ONBOARDING.md, pliego firmado) gana el Paso 4½: el expediente de proyecto automático — los proyectos futuros nacen con la capacidad Y la conocen. Cambio de motor + documento de pliego → contract_sync re-ancla el contrato del vaciador. La puerta de cambio INTACTA (D-03). | 2 | aplicado | `6eba8646c6… → 6749f187f4…` |
| 151 | MICROTEST CONSCIENTE DEL CONTEXTO v11.2: el comprador del núcleo leía ok:false en la fase de veredicto del micro-test corrido sobre la semilla y lo interpretaba como núcleo roto. No era regresión ni defecto: la semilla nace SIN dominio por diseño (el dominio se siembra en el onboarding, no en la fábrica) y la fase exigía VERDE 35/35, que sin dominio es imposible. Corrección de fondo: el veredicto del micro-test se vuelve consciente del contexto con una LÍNEA BASE (validador sobre la copia prístina ANTES de la fundación) — base onboardeada exige VERDE 35/35; semilla/parcial exigen CERO REGRESIÓN de los checks de seguridad/estructura que la base satisface por sí sola, declarando los checks de dominio como fuera de alcance; el scoreboard reporta contexto, línea base, regresión y nota de honestidad. La interpretación viaja documentada en README_MICROTEST.md (raíz del paquete, bajo firma del pliego: reprogramar la lectura del comprador sin re-firmar es el vector S1) y un caso de prueba reproducible demuestra ok:true sobre el taller onboardeado. | 6 | aplicado | `6749f187f4… → 1552a37f5e…` |
| 152 | MICROTEST FUNDACIÓN AGNÓSTICA v11.2 (complementario al changeset #151): el veredicto consciente del contexto, corrido sobre el núcleo semilla, cazó una regresión REAL de su propia fundación: la spec tomaba prestada la arista D6 -deriva-> ADR-MT-F11, y D6 es un almacén del dominio del TALLER que la semilla no tiene (H06 DEP_ENDPOINT_UNDECLARED en bases sin dominio sembrado). Corrección: la fundación declara su propio nodo de evidencia (entidad MT-ACTA-EVID, acta con evidencia append-only) y la arista nace MT-ACTA-EVID -deriva-> ADR-MT-F11 — ambos extremos los declara la propia spec, de modo que la fundación del micro-test es válida en CUALQUIER base (semilla, parcial u onboardeada) sin tomar prestado el dominio del paquete origen. En el taller onboardeado el efecto es idéntico: H06 sigue VERDE (extremos declarados). Re-anclaje de contratos (contract_sync) porque tgd_microtest_f11.py cambió tras el #151. | 2 | aplicado | `1552a37f5e… → 8bfb04b718…` |
| 153 | MICROTEST EVIDENCIA VIVA v11.2 (complementario a #151 y #152): el caso de prueba onboardeado (test_microtest_onboardeado.py) escribe su log en 04_Evidencia_Correcciones/onboarding/, y al ser un test que el comprador puede RE-CORRER sobre el paquete extraído, su log es EVIDENCIA VIVA (misma filosofía que microtest_scoreboard.json: corre y no firma). Sin declararlo en EVID_VIVAS, cada re-corrida del caso estancaba el ancla de evidencia del manifiesto y la LINEA BASE del propio micro-test caía a 'parcial' con NEW-02 ROJO sobre la copia prístina — un test de verificación no puede degradar la base que pretende certificar. Corrección: EVID_VIVAS (tgd_checks_v2.py, fuente única que el manifiesto importa) incorpora log_microtest_onboardeado.txt; el log de la corrida de ENTREGA sigue viajando en el zip como evidencia legible, simplemente fuera del ancla. Re-anclaje de contratos (contract_sync) porque tgd_checks_v2.py cambió tras el #151. | 2 | aplicado | `8bfb04b718… → 0384d81f9a…` |
| 154 | MICROTEST LÍNEA BASE PUBLICADA v11.2 (complementario a #151–#153): la medición de la línea base sobre la copia prístina del sandbox exigía que la copia llegue en su ESTADO PUBLICADO — una copia extraída de un zip puede llegar con WAL pendiente de su origen y con el manifiesto que viaja firmado en el paquete; medir sobre ella sin componer la publicación daba un falso NEW-02 (manifiesto estancado) y degradaba el contexto del TALLER onboardeado a 'parcial'. Corrección en tgd_microtest_f11.py: el montaje ejecuta una mini-publicación de línea base (tgd_generate_views + tgd_manifest) sobre el sandbox ANTES de correr el validador que mide — la base mide su estado publicado, no un accidente de transporte; gsh_pre se sigue tomando después de la fundación, así que la fase de constancia no se falsea (la mini-publicación escribe en el sandbox desechable, nunca en el paquete real). En el núcleo semilla el efecto es nulo (nace publicado y firmado por su propio motor: la mini-publicación es idempotente y las decisiones siguen en 0). Re-anclaje de contratos (contract_sync) porque tgd_microtest_f11.py cambió tras el #153: sin este changeset, el manifiesto del taller REHÚSA re-firmar (P24.8, manifiesto-vs-drift) y la línea base de cualquier copia caería a 'parcial' — el propio sistema obliga a cerrar la puerta antes de medir. | 2 | aplicado | `0384d81f9a… → f9f1975fcc…` |
| 155 | FASE 12 T-01 (Diseñador 12): enmienda ADR por la puerta ANTES que el código (ADR-012) — declara (a) condiciones del changeset #124 condicionado de fase 11 cumplidas y autoriza la reparación de fondo de A11-H01/H02/H06 (la migración v6 vive en el módulo de telemetría por el límite F13, precedente v4 de ADR-019); (b) SCHEMA_VERSION monótona (enmienda META-5/ADR-017); (c) jev_evaluations a TABLAS_DIARIO como v5c declaró (ADR-021); (d) EVID_VIVAS excluye por nombre de archivo (protocolo de publicación); (e) set_authorizer es defensa en profundidad de las conexiones del motor y NO cierra la conexión cruda (sigue siendo límite ⑤ del ADR-014); (f) el Vaciador sobre el paquete entregado exige re-publicar. Solo prosa: sin código; los changesets de motor (T-02..T-06) van después, cada uno con re-anclaje de contratos. | 6 | aplicado | `f9f1975fcc… → f139997257…` |
| 156 | FASE 12 (Auditor 12 → Diseñador 12, PROTOTIPO en copia aislada): cierre de fondo de A11-H01 (aborto exception-safe), A11-H02 (op_meta_set con denylist META_RESERVADA), A11-H06 (diario changeset_spec SCHEMA_V6: la spec aceptada se persiste) y de las deudas nuevas del Auditor 12: A12-N01 (migraciones conscientes de versión: solo suben), A12-N02 (jev_evaluations bajo guard total), A12-N03 (EVID_VIVAS excluye por nombre de archivo) y A11-H05 parcial (set_authorizer: DDL denegado en conexiones del motor, ventanas declaradas para migraciones). Requiere enmienda ADR previa en el taller real (ADR-012). | 3 | aplicado | `f139997257… → 39509deadb…` |
| 157 | FASE 12 T-13 (Diseñador 12): registro de la verdad de las deudas en la base — D11-06 cerrada (T-04 verificado: diario changeset_spec con la spec aceptada persistida y recuperable por query) y D11-07 cerrada parcial por diseño (T-05 verificado: autorizador para las conexiones del motor; la conexión cruda sigue siendo techo ⑤ del ADR-014). El diario cuenta la verdad completa: quién encontró qué, quién lo cerró, con qué evidencia. | 3 | aplicado | `39509deadb… → 73f0e0962c…` |
| 158 | FASE 13 T-01 (Diseñador 13, sobre el handoff del Auditor 13): enmienda ADR por la puerta ANTES que el código (ADR-012) — autoriza (a) la migración SCHEMA_V7: diario de auditoría con 3 tablas en TABLAS_DIARIO (audit_sessions/audit_findings/audit_reasoning) según AUDIT_SCHEMA_PROPOSAL.md §1.1 v13.1 (bloque verificado ejecutable 6/6 en sandbox, log m2_validacion_ddl.log del handoff), nacimiento EAGER en el changeset (regla adenda v13.1: no lazy como jev_evaluations); (b) el módulo de auditoría tgd-audit (nuevo) como módulo nuevo del motor (presupuesto F13: <48000 B y ≤30 exports, propuesta §2); (c) el cierre por debt_update de A12-N02/A12-N03 y de las deudas nuevas A13-N04/A13-N05/A13-N07 cuando su implementación se verifique; (d) la verificación NEW-E del Vaciador Evolutivo para las 3 tablas nuevas (el diagnóstico del proyecto origen NO viaja en el núcleo); (e) la incorporación de el validador JSON v2 al paquete (A13-N03) con la regla de canal externo: todo JSON publicado pasa el validador; (f) el check 36 SCHEMA_VERSION_MONOTONA (A12-N01) con traslado previo de ~40 líneas de helpers de el módulo de checks del juez a el módulo común del motor y actualización de las aserciones literales 35/35→36/36 de la batería por enmienda; (g) los ADRs de techo de fase 13 (⑤/⑤b, H11, H15+H21+H23+H25 encadenadas, H16/H18, H20/H24, A13-N06, A13-C01). Decisiones del Propietario registradas en ADR-022 y ADR-023: techo de tamaño de archivo de motor 53248 B (52 KiB) con nota en el motivo del changeset correspondiente cuando se use (no 48 KB rígido), cobertura de auditoría SIEMPRE completa (la extensión del informe escala con el riesgo, no la cobertura), y HSM/KMS diferido con triggers T1–T4. Etiquetado corregido: esta es la Fase 13 (Diseñador 13, output v13); el PLAN_MAESTRO_V13.md decía 'Fase 14/Diseñador 14' por off-by-one del Auditor 13 — solo la etiqueta cambia, no el contenido. Solo prosa: sin código; los changesets de motor van después, cada uno con re-anclaje de contratos. | 4 | aplicado | `73f0e0962c… → 140a58287e…` |
| 159 | FASE 13 T-02 (Diseñador 13, A13-N04): implementación del diario de auditoría nativo SCHEMA_V7 por la puerta — UN changeset con (a) la migración V7: 3 tablas en régimen TABLAS_DIARIO (audit_sessions/audit_findings/audit_reasoning) + 3 índices, DDL exacto de AUDIT_SCHEMA_PROPOSAL.md §1.1 v13.1 (verificado ejecutable 6/6 en sandbox por el Auditor 13, log m2_validacion_ddl.log), nacimiento EAGER dentro de la propia transacción del changeset (regla adenda v13.1: NO lazy como jev_evaluations — una base que nunca audite nunca materializa la tabla es inaceptable); (b) el módulo de auditoría tgd-audit NUEVO del motor (superficie: abrir/cerrar sesión, registrar hallazgo, registrar razonamiento, consultar, --verificar, registrar_regeneracion — 6 exports, bajo presupuesto F13) cuya escritura corre en sesión del motor (guard NEW-01 exige TX_OWNER); (c) la verificación NEW-E del Vaciador para las 3 tablas nuevas (el diagnóstico del proyecto origen NO viaja en el núcleo — mismo régimen que el diario de outcomes); (d) las aristas de grafo de los ADRs de fase 13 (ADR-022 deriva de ADR-014; ADR-023 deriva de ADR-017 y autoriza D3; ADR-024 deriva de ADR-021 y autoriza D1) — cierra el H07 de la enmienda #158; (e) debt_insert de las deudas nuevas del Auditor 13 (A13-N04, A13-N05, A13-N07) con su ataque, y del ajuste de techo A13-C01 a la luz de ADR-023; (f) contract_sync: true — el contrato AST del módulo nuevo se ancla en la MISMA transacción. Cambios de MOTOR (tgd-audit nuevo, telemetría con preparar_schema_v7, módulo común con TABLAS_DIARIO+3, vaciador con NEW-E, escáner con techo 52 KiB de ADR-023) viajan por contract_sync: el motor solo cambia por contract_sync y la base por la puerta. NOTA DE TECHO (criterio F13-TECHO-52K-NOTA): ningún archivo de motor queda entre 48000 y 53248 B tras este changeset. | 4 | aplicado | `140a58287e… → 64073e216a…` |
| 160 | FASE 13 T-02b (Diseñador 13): ajuste del código del motor que el changeset #159 dejó pendiente — la constante de versión de esquema soportada debe declarar 7 (SCHEMA_V7) para que el motor que introduce la migración del diario de auditoría acepte las bases que él mismo migra (fail-closed META-5/ADR-017: el rechazo hacia adelante compara la base contra el motor; un motor v6 con base v7 se autobloquea). Sin este cambio el validador emite SCHEMA_FUTURE_REJECTED sobre la base que el propio changeset #159 produjo. Va como changeset propio con contract_sync porque toca el módulo común; es parte del criterio 2 de PLAN_MAESTRO P2 (validate VERDE tras publicar). NOTA DE TECHO (F13-TECHO-52K-NOTA): ningún archivo queda entre 48000 y 53248 B. | 2 | aplicado | `64073e216a… → 3680c5b6fa…` |
| 161 | FASE 13 T-03 (Diseñador 13): cierre por debt_update de las deudas del Auditor 12 verificadas por el Auditor 13 y ahora verificadas en vivo sobre el taller v13 por el Diseñador 13 (PLAN_MAESTRO P3). A12-N02: el diario de JEV está bajo guard total desde #156 y el re-run de AT-16 sobre v13 muestra INSERT/UPDATE crudo BLOQUEADO por la sesión del motor con validate VERDE — evidencia en 04_Evidencia_Correcciones/fase13/. A12-N03: EVID_VIVAS excluye por nombre desde #156 y el re-run de AT-18 (re-corrida del caso onboordeado, descubierto por glob) mantiene VERDE 35/35 — evidencia en 04_Evidencia_Correcciones/fase13/. Las notas citan la evidencia AT-16/AT-18 de fase 13 exigida por el plan. Sin cambios de motor: no requiere contract_sync. | 3 | aplicado | `3680c5b6fa… → ab9fb4dd2e…` |
| 162 | FASE 13 T-05 (Diseñador 13, A13-N03): incorporación del validador JSON v2 al paquete por la puerta — el validador que el Auditor 13 construyó (Misión 3) y entregó en su handoff (05_Herramientas_Auditor) viaja ahora EN el paquete del taller (06_Herramientas_Auditor/), cerrando la deuda de reproducibilidad del prevuelo (el Diseñador 12 citaba un validar_json que no viajaba). REGLA DE CANAL EXTERNO (documentada en el ADR ya registrado por #158 y en VALORES_EXTERNOS_FASE_13): todo JSON publicado por cualquier fase pasa el validador y se cita su corrida. Verificado en vivo sobre v13: selftest 25/25 VERDE (log fase13/validar_json_v2_selftest_v13.log) y las 5 specs de fase 13 + el FIX_REPORT del Auditor 13 → valido:true 6/6. El archivo NO es módulo del motor (directorio 06_Herramientas_Auditor, fuera del escaneo de contratos): no toca el motor ni requiere contract_sync. Cierre de DEUDA-A13-N03 por debt_update con nota de evidencia. | 2 | aplicado | `ab9fb4dd2e… → ad2f02955a…` |
| 163 | FASE 13 T-06 (Diseñador 13, A12-N01): check 36 SCHEMA_VERSION_MONOTONA — la versión del esquema declarada en ssot_meta solo sube, jamás baja. IMPLEMENTACIÓN (elección declarada): el check vive en el módulo del validador, tamaño resultante 46876 B, bajo el límite original de 48000 B: NO se necesitó el techo de 52 KiB de ADR-023 para este archivo ni mover helpers a common; el módulo de checks del juez NO se tocó y A13-C01 queda como techo registrado) — el plan contemplaba mover código SOLO si la holgura no alcanzaba; alcanzó. La enmienda autoriza: (a) el check 36 nuevo con su criterio; (b) la actualización de las aserciones literales de la batería que esperan VERDE 35/35 → VERDE 36/36 (las apariciones de la cifra en los módulos de batería: es la REGLA 2 del plan, batería 88/88 o 87/87 con aserciones actualizadas por enmienda — se actualizan por contract_sync en ESTE changeset); (c) el cierre de A12-N01 por debt_update con nota del AT-13 re-run. Criterio de aceptación del plan: validate VERDE 36/36 y AT-13 re-run (fijar versión a un valor menor → sesión legítima → la versión queda en el máximo). | 4 | aplicado | `ad2f02955a… → 8755a281a7…` |
| 164 | FASE 13 T-07 (Diseñador 13): ADRs de techo por la puerta — formaliza como arquitectura declarada lo que la evidencia de ataque ya demostró que es techo (no pereza). Cada techo cita su ataque con sha256. ADR-025 registra los techos de fase 13: ⑤/⑤b (DDL crudo ejecuta; VERDE fabricable — solo el canal separado delata), H11 (amnistía de 47 tokens del diccionario), H15+H21+H23+H25 (criptografía declarativa e identidad de operador, encadenadas — cerrables solo con HSM/KMS, ver ADR-022 con triggers T1-T4), H16/H18 (diario residual y evidencia viva: crecen por diseño, ancla de prefijo + exclusiones por nombre), H20/H24 (núcleo nace ROJO esperado hasta onboarding), A13-N06 (hueco forense histórico 1-155: 163 changesets vs 8 specs en diario — reinsertar specs históricas sería fabricar evidencia), A13-C01 (holgura del módulo de checks del juez — ya resuelta como techo por ADR-023 de 52 KiB). El ADR lleva su arista de grafo (deriva de ADR-014) y las deudas afectadas pasan a estado revisada (techo formalizado, no deuda vencida). Sin cambios de motor: no requiere contract_sync. | 13 | aplicado | `8755a281a7… → 246f1f0c05…` |
| 165 | FASE 13 T-08 (Diseñador 13): corrección del Vaciador Evolutivo — el módulo del diario de auditoría (tgd-audit) cita ADR-024/021/014 en su cabecera de AUTORIZACIÓN (mismo patrón que el resto del motor: 'Autoriza:' en cabecera) pero no estaba en la lista de excepciones normativas de la verificación de universalidad NEW-E, y el Vaciador abortaba con 'rastro del taller' al regenerar el núcleo. La corrección añade el archivo a la lista (una línea, mismo precedente que fase 11 cuando el motor ganó cuatro módulos). El Vaciador se re-corre completo tras el changeset como criterio de aceptación: núcleo regenerado con clave nueva, verificación NEW-E de las tablas de auditoría (vacías en el núcleo) y micro-test de la semilla ok:true. Cambio de motor: viaja con contract_sync. NOTA DE TECHO: ningún archivo de motor entre 48000 y 53248 B. | 3 | aplicado | `246f1f0c05… → 8cacee55e7…` |
| 166 | F15 T-01 (Evaluador 14, plan F15): fix F14-F01 + PREFLIGHT_GATE_OBLIGATORIO + DB_PATH_GUARD + check 37 HONESTY + batería 37/37 con P28 — TODO el motor re-anclado por contract_sync en UN changeset (ADR-026 §1-§4) | 2 | aplicado | `8cacee55e7… → 9bd36ac3db…` |
| 167 | F15 T-02 (Evaluador 14): ADR-026 por la puerta con sus 3 criterios bloqueantes, aristas al grafo y errata ADR-022 §6 (trigger T1 YA disparado: cruce 2026-11-05 07:47:44, zip=12505) | 4 | aplicado | `9bd36ac3db… → dfd862ea70…` |
| 168 | F15 T-03 (Evaluador 14): cierre de DEUDA-OPS-MUERTAS (protocolo P12 demostrado por esta auditoría en DOS sandboxes: 25/25 ops, VERDE 36/36, changesets #166-#180 del sandbox, ADR-026 §5 lo autoriza) y DEUDA-SIN-CUOTAS→revisada (umbral 10⁴ ya cruzado: 12505 en el zip; techo documentado por ADR-026 §6) | 3 | aplicado | `dfd862ea70… → ec8a0f07a4…` |
| 169 | F15 T-04a: capability_declare de tgd_sandbox.py (ADR-026 §1) ante el gate de absorción — par archivo-contrato | 1 | aplicado | `ec8a0f07a4… → 365dbf3f26…` |
| 170 | F15 T-04b: capability_retire de tgd_sandbox.py — el módulo se retira por event sourcing (la DECISIÓN §1 queda; el archivo no viaja en esta entrega) | 1 | aplicado | `365dbf3f26… → 93cc551bf8…` |
| 171 | F15 T-05a: capability_declare de docs_f15.py (ADR-026 §5) — regeneración documental como par archivo-contrato | 1 | aplicado | `93cc551bf8… → db1ba6edeb…` |
| 172 | F15 T-05b: capability_retire de docs_f15.py — retiro por event sourcing (la decisión §5 queda; el archivo no viaja) | 1 | aplicado | `db1ba6edeb… → 5bec95e2a6…` |
| 173 | F15 T-06: cierre del registro de fase 15 — retiros de residuos declarados (5 archivos + regeneración documental del dominio vivo CAFETERIA al eslabón actual) | 1 | aplicado | `5bec95e2a6… → 5bec95e2a6…` |
| 174 | ABORT tgd_amend: CHECK constraint failed: estado IN ('draft','accepted','superseded','retired') | 0 | abortado | `5bec95e2a6… → 5bec95e2a6…` |
| 175 | F16 · ADR-027 (draft: propuesta no aceptada) por la puerta: registro de formas canónicas de operaciones y procedimientos — 1 decisión + 9 criterios F16 + 7 aristas; incorpora las correcciones N7-1 y N7-2 de la auditoría de cuarta ronda | 3 | aplicado | `5bec95e2a6… → 6364344e5b…` |
| 176 | F16 FASE 0 · aceptación del ADR-027 (draft→accepted) por la puerta: el Propietario aprueba con la condición de demostración E1-E4 en sandbox² antes de inyectar; enmienda de taxonomía a ADR-018 (forma_operacion/forma_procedimiento) y umbral de grandfathering FASE_16_PATTERNS_DESDE=changeset #176 (C3 del propio ADR) | 3 | aplicado | `6364344e5b… → f4a71a36db…` |
| 177 | F16 CS-1 (motor, inyección al original tras certificado sandbox² A==B 666050b9…): migración V8 por changeset (11 columnas de forma en system_patterns + diarios pattern_proposals/pattern_absorptions bajo guard total 87→93 + índice único patron_id D-01) y contratos del motor F16 re-anclados (arbiter, help-pattern, hook post-commit, check 38, N6a/N6b, batería P29-P32) — ADR-027 §1/§8/§10/§11 aplicado por la puerta | 1 | aplicado | `f4a71a36db… → e0f319fb51…` |
| 178 | F16 CS-2 (datos): los 6 fundadores del registro de formas por la puerta en su PROPIO changeset (ADR-027 §9) — 4 operaciones (CHAIN-001, ABORT-002, EXPECTHASH-003, DECRET-004; forma extraída del código, ref ADR-027 accepted) + 2 procedimientos (SANDBOX-001, HONESTY-001; verdad por ejecución con battery_proof P29/P30, ref ADR-026 accepted, evidencia: logs de certificación F15 citados con sha) — scope=universal en los 6 (lo motor-derivable viaja con cada hijo, N3) | 1 | aplicado | `e0f319fb51… → 4724c5876d…` |
| 179 | v17 · mitigación ⑤b por la puerta (DECISIÓN DEL PROPIETARIO firmada; PASO 2): la clave raíz del motor pasa a variable de entorno del proceso — fail-closed si ausente; HSM/KMS diferido con trigger T5 (primer cliente pagando o requisito de compliance); el canal externo sigue como defensa operativa. Consecuente: el vaciador evolutivo deja de inyectar la clave del núcleo hijo en el código (se entrega por canal separado). Contratos re-anclados (contract_sync). | 1 | aplicado | `4724c5876d… → c9286815b3…` |
| 180 | v17 · enmienda de ADR-022 por la puerta (PASO 4): registra la decisión firmada del Propietario — mitigación parcial de ⑤b (la clave raíz en variable de entorno desde v17), trigger T5 (primer cliente pagando o requisito de compliance), ataque bloqueado (leer el zip y encontrar la llave) y ataque que sigue posible (leer el proceso). Re-firma del manifiesto ya aplicada con la clave nueva. | 1 | aplicado | `c9286815b3… → d316b33660…` |
| 181 | v17 · D-05 (cierre F17): la batería adversarial asertaba el conteo de checks del validador congelado en fases previas (37/37, 36/36); desde F16 son 38 (check 38 registro de formas). Los asertos pasan a dinámicos: VEREDICTO VERDE con N==N y cero defectos — la cifra del validador crece con cada fase y los asertos no deben desfasarse otra vez. Corregidas P24.6 (f8), P24.7 (f10), P25.23 (f11b), P27.13 (f11d). Contratos re-anclados (contract_sync). | 1 | aplicado | `d316b33660… → 80ccbac1c3…` |
| 182 | v17 · prueba de la skill SKILL_TGD_PROYECTO_v17 (§2): ciclo completo preflight → amend documentado en SKILL_TEST.log — cambio trivial meta_set, sin efecto funcional. | 1 | aplicado | `80ccbac1c3… → 8ca90de8f9…` |
| 183 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_generate_estado.py excede límites: HEADER_LINE_MISSING: sin línea de cabecera de conexiones | 0 | abortado | `8ca90de8f9… → 8ca90de8f9…` |
| 184 | F18 T-01 (Ejecutor 18): ADR-028 por la puerta — régimen de actualización de la documentación de estado (SOLICITADA, con criterio observable por digest de sección) + criterio F18-REGIMEN + generador tgd_generate_estado.py bajo contrato + digest de la skill v18 registrado en meta | 6 | aplicado | `8ca90de8f9… → b5243957db…` |
| 185 | F20-A · gobernanza de hallazgos del diagnóstico conductual F19-B: ADR-030 (régimen — una deuda sin comando de reproducción no se registra) + 4 deudas reproducidas (H1, H2, H4, H5) + aristas de linaje. H3 NO REPRODUCIDO no se registra: la métrica C10 sí está publicada en el canal externo de la fase 16. | 3 | aplicado | `b5243957db… → 8f5ba8e641…` |
| 186 | F21 (Ejecutor): el análisis de impacto pasa de práctica del agente a PUERTA del sistema — ADR-031 + criterio F21-IMPACTO + deuda del límite de cobertura del grafo. Primer changeset que declara su propio impacto (bootstrapping: corre por el código que instala). | 5 | aplicado | `8f5ba8e641… → 3cad42595f…` |
| 187 | F16 arbiter: PAT-FORM-CHAIN-001 gana la variante ['impacto'] (propuesta #1, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3cad42595f… → 7ec2e34018…` |
| 188 | F16 arbiter: drift de módulo en PAT-FORM-ABORT-002 — marcado requiere_revalidacion=1 (hash citado bf1752de001d… ≠ vivo 7a4e090932fb…) | 2 | aplicado | `7ec2e34018… → 6817c94f7c…` |
| 189 | F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado bf1752de001d… ≠ vivo 7a4e090932fb…) | 2 | aplicado | `6817c94f7c… → d19a4a1d85…` |
| 190 | F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado bf1752de001d… ≠ vivo 7a4e090932fb…) | 2 | aplicado | `d19a4a1d85… → f38c38a72a…` |
| 191 | F16 arbiter: revalidación de PAT-FORM-ABORT-002 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `f38c38a72a… → 359cbc37af…` |
| 192 | F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `359cbc37af… → 2c4dcb4591…` |
| 193 | F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `2c4dcb4591… → dbdff422df…` |
| 194 | F22-B CS-A (Ejecutor): cobertura declarada del grafo — ADR-032 + entidades módulos contratados + nodos CRIT:<code> + aristas derivadas (refs_nivel1 · criteria.decision_id) · regla del no-huérfano en el mismo changeset · enmienda del criterio F21-IMPACTO. Changeset de DATOS: no toca el motor. | 6 | aplicado | `dbdff422df… → a219e5f616…` |
| 195 | F22-F (Ejecutor): fix NEW-E del Vaciador — tgd_generate_estado.py entra a la lista de excepciones del scan (mismo precedente que fases 11/13/15/16: cita ADR-028 en su cabecera Autoriza:, como el resto del motor) para que el hijo regenere tras CS-A. Changeset de MOTOR con contract_sync; sandbox² previo certificado (mismo parche en dos copias → mismo hijo en contenido). Cierra el defecto declarado F21-D2/F22B-D3. | 4 | aplicado | `a219e5f616… → 23cb02378f…` |
| 196 | F22-G (Ejecutor): enmienda R9 (ADR-033 en el pliego) + mecanismo de auto-derivación del grafo (ADR-034, módulo tgd_graph.py + hook en la puerta) — los 4 módulos bloqueados pasan a ser nodos derivados del contrato (dogfooding); changeset de MOTOR con contract_sync. Sandbox² previo. NO toca H1/H2/H4/H5 ni cierra ⑤b; puente provisional hasta contract_edges (CS-C). | 6 | aplicado | `23cb02378f… → 3850cb87ee…` |
| 197 | F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 7a4e090932fb… ≠ vivo 220c996a3676…) | 2 | aplicado | `3850cb87ee… → 656823d9b3…` |
| 198 | F16 arbiter: drift de módulo en PAT-FORM-ABORT-002 — marcado requiere_revalidacion=1 (hash citado 7a4e090932fb… ≠ vivo 220c996a3676…) | 2 | aplicado | `656823d9b3… → 2e1490d137…` |
| 199 | F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 7a4e090932fb… ≠ vivo 220c996a3676…) | 2 | aplicado | `2e1490d137… → a9d79f89ad…` |
| 200 | F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 7a4e090932fb… ≠ vivo 220c996a3676…) | 2 | aplicado | `a9d79f89ad… → 4d70d11e5e…` |
| 201 | F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `4d70d11e5e… → 953c923f40…` |
| 202 | F16 arbiter: revalidación de PAT-FORM-ABORT-002 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `953c923f40… → fe56df18e3…` |
| 203 | F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `fe56df18e3… → d62317af68…` |
| 204 | F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `d62317af68… → b9b6fb3619…` |
| 205 | F22-G G.7: prueba de módulo nuevo EN EL ORIGINAL — el grafo lo deriva solo (sin changeset manual de cobertura) | 2 | aplicado | `b9b6fb3619… → cb9dc12c55…` |
| 206 | F22-G G.7: prueba de módulo nuevo EN EL ORIGINAL — el grafo lo deriva solo (sin changeset manual de cobertura) | 2 | aplicado | `cb9dc12c55… → 65eea3bd0d…` |
| 207 | F22-G G.7: prueba de módulo nuevo EN EL ORIGINAL — el grafo lo deriva solo (sin changeset manual de cobertura) | 2 | aplicado | `65eea3bd0d… → bd2a3c09bb…` |
| 208 | F22-G G.7: retiro del módulo ficticio de prueba — capability_retire por la puerta (event sourcing, ADR-020 §4: archivo+contrato se retiran juntos) | 3 | aplicado | `bd2a3c09bb… → f8cce08f51…` |
| 209 | F22-I (Ejecutor): reparación del defecto latente del F22-G original + observabilidad — ADR-037 (enum tipo_arista extendido con 'usa', migración V9: recreada la tabla, el motor deriva las 78 aristas de contracts.conexiones que el CHECK cerrado tragaba en silencio) y ADR-038 (OBS-1 delivered==running, OBS-2 derivation==reality, OBS-3 intent==success + tgd_restore.py resume-from-ZIP). Cambio de MOTOR con contract_sync. Sandbox² previo. NO toca H1/H2/H4/H5 ni cierra ⑤b; NO implementa CS-B/CS-C. | 5 | aplicado | `f8cce08f51… → e78544ae5c…` |
| 210 | F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 220c996a3676… ≠ vivo 61eac6873456…) | 2 | aplicado | `e78544ae5c… → 88419eb6b4…` |
| 211 | F16 arbiter: drift de módulo en PAT-FORM-ABORT-002 — marcado requiere_revalidacion=1 (hash citado 220c996a3676… ≠ vivo 61eac6873456…) | 2 | aplicado | `88419eb6b4… → aad479c310…` |
| 212 | F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 220c996a3676… ≠ vivo 61eac6873456…) | 2 | aplicado | `aad479c310… → 1e048c9635…` |
| 213 | F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 220c996a3676… ≠ vivo 61eac6873456…) | 2 | aplicado | `1e048c9635… → 942e37d65d…` |
| 214 | F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `942e37d65d… → 4a9774aabe…` |
| 215 | F16 arbiter: revalidación de PAT-FORM-ABORT-002 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `4a9774aabe… → 53891a33cc…` |
| 216 | F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `53891a33cc… → 1e92c2b7ec…` |
| 217 | F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `1e92c2b7ec… → 41771bea0d…` |
| 218 | F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 61eac6873456… ≠ vivo c6ddf4f30588…) | 2 | aplicado | `41771bea0d… → cace1b4905…` |
| 219 | F16 arbiter: drift de módulo en PAT-FORM-ABORT-002 — marcado requiere_revalidacion=1 (hash citado 61eac6873456… ≠ vivo c6ddf4f30588…) | 2 | aplicado | `cace1b4905… → b771fe3f3c…` |
| 220 | F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 61eac6873456… ≠ vivo c6ddf4f30588…) | 2 | aplicado | `b771fe3f3c… → 1a7a5c7813…` |
| 221 | F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 61eac6873456… ≠ vivo c6ddf4f30588…) | 2 | aplicado | `1a7a5c7813… → c4ba704ebf…` |
| 222 | F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `c4ba704ebf… → 9c2d494300…` |
| 223 | F16 arbiter: revalidación de PAT-FORM-ABORT-002 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `9c2d494300… → 96d626d441…` |
| 224 | F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `96d626d441… → 68416be66c…` |
| 225 | F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `68416be66c… → 7363db2cf7…` |
| 226 | F22-I: re-ancla de contratos del motor tras el parche del fixture P27.13 (tgd_battery_f11d.py: la copia de la batería re-registra su entrega tras el amend para que OBS-1 siga VERDE — mismo protocolo del taller real, ADR-038 §OBS-1). Cambio de motor con contract_sync, sin tocar datos. | 2 | aplicado | `7363db2cf7… → fdfdb5a78c…` |
| 227 | F22-I: re-ancla de contratos tras el hook OBS-1 en tgd_amend (la entrega registrada avanza con el commit del propio taller: delivered == running se mantiene en el flujo legítimo; el registro manual de empaquetado/restore queda como fuente primaria — ADR-038 §OBS-1, enmienda del mismo changeset). | 2 | aplicado | `fdfdb5a78c… → 63cab61135…` |
| 228 | F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado c6ddf4f30588… ≠ vivo 54ef7036ec47…) | 2 | aplicado | `63cab61135… → 25a78c4188…` |
| 229 | F16 arbiter: drift de módulo en PAT-FORM-ABORT-002 — marcado requiere_revalidacion=1 (hash citado c6ddf4f30588… ≠ vivo 54ef7036ec47…) | 2 | aplicado | `25a78c4188… → 869477083b…` |
| 230 | F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado c6ddf4f30588… ≠ vivo 54ef7036ec47…) | 2 | aplicado | `869477083b… → 98b6e19389…` |
| 231 | F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado c6ddf4f30588… ≠ vivo 54ef7036ec47…) | 2 | aplicado | `98b6e19389… → 4217357b95…` |
| 232 | F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `4217357b95… → d9e8581fba…` |
| 233 | F16 arbiter: revalidación de PAT-FORM-ABORT-002 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `d9e8581fba… → 005959d532…` |
| 234 | F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `005959d532… → 48cba841cf…` |
| 235 | F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `48cba841cf… → dbbbae4516…` |
| 236 | F22-C (Ejecutor, CS-B): clausura transitiva con filtro y tope — ADR-035: la pared exige impacto.nodos_transitivos (clausura filtrada afecta/implementa/valida/usa, BFS determinista, tope 34 medido sobre el corpus: rechazo 8.8% < 10%), código nuevo PREFLIGHT_IMPACTO_TRANSITIVO_INCOMPLETO, rol dependiente_transitivo en impact_analyses, arbiter declara transitivos. Cambio de MOTOR con contract_sync. Sandbox² previo. NO toca CS-C, H1/H2/H4/H5 ni cierra ⑤b; NO relaja R13 (la clausura es MÁS exigencia). | 5 | aplicado | `dbbbae4516… → 25e4fceba0…` |
| 237 | F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 54ef7036ec47… ≠ vivo d3201e8f6396…) | 2 | aplicado | `25e4fceba0… → e5072809a8…` |
| 238 | F16 arbiter: drift de módulo en PAT-FORM-ABORT-002 — marcado requiere_revalidacion=1 (hash citado 54ef7036ec47… ≠ vivo d3201e8f6396…) | 2 | aplicado | `e5072809a8… → 531a90d393…` |
| 239 | F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 54ef7036ec47… ≠ vivo d3201e8f6396…) | 2 | aplicado | `531a90d393… → 5a0d375a5f…` |
| 240 | F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 54ef7036ec47… ≠ vivo d3201e8f6396…) | 2 | aplicado | `5a0d375a5f… → c89335d6cb…` |
| 241 | F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `c89335d6cb… → 89e31732ad…` |
| 242 | F16 arbiter: revalidación de PAT-FORM-ABORT-002 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `89e31732ad… → b76e84530e…` |
| 243 | F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `b76e84530e… → 713d54a566…` |
| 244 | F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `713d54a566… → ce4bdb1cc3…` |
| 245 | F22-C: re-ancla de contratos tras el parche del fixture P23.12 (tgd_battery_f10.py: el fixture computa y declara la clausura transitiva filtrada de sus semillas D1/ADR-000 — misma consulta que la pared, ADR-035; la exigencia R13-bis aplica a los fixtures de batería sin auto-exención, precedente F21/F22-I de fixtures adaptados con changeset propio). Cambio de motor con contract_sync. | 2 | aplicado | `ce4bdb1cc3… → 9eb8ec4664…` |
| 246 | F22-C: re-ancla de contratos tras el parche de tgd_evolve (el núcleo nace con SCHEMA_VERSION=10 — esquema vivo del padre con el enum de rol extendido; continuación de la corrección F22-I de v9, ADR-035). Cambio de motor con contract_sync. | 2 | aplicado | `9eb8ec4664… → 1c56c15255…` |
| 247 | F22-L (Ejecutor, ADR-039): gobernanza de tareas + cierre del gap R.5 de F22-K — migración V11 (tabla tasks en TABLES, gobernada), op task_upsert, GATE de fases, check TASKS (tgd_tasks_check.py), check SPEC-ANCLA + ancla diarios.changeset_spec en NEW-02/manifiesto; validate 41→43. TECHO de contrato 53248→57344B y exports 30→34 (precedente F13/ADR-023 con declaración; deuda DEUDA-F22L-TECHO-56K). | 6 | aplicado | `1c56c15255… → 72e9538894…` |
| 248 | F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado d3201e8f6396… ≠ vivo cc70e53b1fe0…) | 2 | aplicado | `72e9538894… → d6cd1206d0…` |
| 249 | F16 arbiter: drift de módulo en PAT-FORM-ABORT-002 — marcado requiere_revalidacion=1 (hash citado d3201e8f6396… ≠ vivo cc70e53b1fe0…) | 2 | aplicado | `d6cd1206d0… → 85a94945d1…` |
| 250 | F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado d3201e8f6396… ≠ vivo cc70e53b1fe0…) | 2 | aplicado | `85a94945d1… → 6862bd7084…` |
| 251 | F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado d3201e8f6396… ≠ vivo cc70e53b1fe0…) | 2 | aplicado | `6862bd7084… → ba32cd7560…` |
| 252 | F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `ba32cd7560… → d979fe9ab6…` |
| 253 | F16 arbiter: revalidación de PAT-FORM-ABORT-002 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `d979fe9ab6… → e6fa2475bd…` |
| 254 | F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `e6fa2475bd… → b166a93c40…` |
| 255 | F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `b166a93c40… → c86615ba69…` |
| 256 | F22-L (Ejecutor, ADR-039 §2/§4): siembra del registro de tareas de gobernanza — 4 completadas de F22-L (T01–T04, con evidencia y changeset), 1 saltada con declaración (T05: test adversarial del GATE → F22-Q; REGLA RECTORA: nada se retira, el GATE sigue ACTIVO), 8 pendientes con prioridad (F22-M b-3 p1 · F22-M-T02 ancla ya hecha p1 · F22-N H2 p1 · F22-O H5 p1 · F22-P F23 p1 · F22-Q auto-mecanismos p2 · F22-R CS-C p3 · F22-S TOTP/HSM ⑤b p3) y las deudas de F22-K (MEMORIA_GENERACION p2, zona ciega pre-#156 p3). | 1 | aplicado | `c86615ba69… → 20ff5ae378…` |
| 257 | F22-M-02 (Ejecutor, Parte 0): registra las 12 tareas F22-M-01 entregables en el taller y corrige la discrepancia decidida por el Propietario — C03/C04/C09 a p1* (INTEGER 1); el plan p1* prevalece sobre el registro p3/p3/p2 | 2 | aplicado | `20ff5ae378… → 5b8fc041ac…` |
| 258 | F22-M-02 (Ejecutor, C03): registra CS-D — scan por símbolo, propuesta F22-A — como tarea p3 ('solo si aporta', mismo criterio que CS-C aplicó): la capacidad existe en el core (tgd_contract_scan.py) pero no está conectada al gate; se decide registrarla, no descartarla (REGLA RECTORA: no se retira sin declaración medida). Con esto la corrección C03 QUEDA EJECUTADA: transición de F22-M-01-T03 a completada con este changeset | 2 | aplicado | `5b8fc041ac… → c3fda12235…` |
| 259 | ABORT tgd_amend: GATE_TAREAS_FASE: tareas p1 de fases anteriores sin cerrar (F22-M-01-T04 (F22-M-01); F22-M-01-T09 (F22-M-01)) — completarlas o saltarlas con declaración (F22-L, ADR-039) | 0 | abortado | `c3fda12235… → c3fda12235…` |
| 260 | ABORT tgd_amend: GATE_TAREAS_FASE: tareas p1 de fases anteriores sin cerrar (F22-M-01-T04 (F22-M-01); F22-M-01-T09 (F22-M-01)) — completarlas o saltarlas con declaración (F22-L, ADR-039) | 0 | abortado | `c3fda12235… → c3fda12235…` |
| 261 | ABORT tgd_amend: GATE_TAREAS_FASE: tareas p1 de fases anteriores sin cerrar (F22-M-01-T04 (F22-M-01); F22-M-01-T09 (F22-M-01)) — completarlas o saltarlas con declaración (F22-L, ADR-039) | 0 | abortado | `c3fda12235… → c3fda12235…` |
| 262 | ABORT tgd_amend: GATE_TAREAS_FASE: tareas p1 de fases anteriores sin cerrar (F22-M-01-T04 (F22-M-01); F22-M-01-T09 (F22-M-01)) — completarlas o saltarlas con declaración (F22-L, ADR-039) | 0 | abortado | `c3fda12235… → c3fda12235…` |
| 263 | F22-M-02 (Ejecutor, C04): el Propietario no decidió en el kickoff entre (a) generar VALORES_EXTERNOS_F22.txt o (b) ADR de discontinuación — FALLBACK del pliego: la corrección C04 queda pendiente p1* EN F22-M-02 (fase actual: el gate de fases la admite abierta) esperando decisión; el canal de F22-M-02 se genera aparte por especificación (no decide el de F22) | 2 | aplicado | `c3fda12235… → a230b367d0…` |
| 264 | F22-M-02 (Ejecutor, C08): fe de erratas del inventario F22-L — 3 errores con cita textual (ruta bóveda, canal externo, cobertura por categorías); conecta el inventario declarado con el medido; el ZIP firmado de F22-L no se toca | 2 | aplicado | `a230b367d0… → 82fe97825c…` |
| 265 | F22-M-02 (Ejecutor, C09 · Parte 2): incorpora el mapa de la brecha capacidad↔gate — módulos nuevos tgd_connections_index.py (generador determinista del índice productor→consumidores→alimenta_gate) y tgd_connections_check.py (check 44 CONNECTIONS_DECLARED) + registro en tgd_validate.py; contratos re-anclados por contract_sync; la clausura transitiva del grafo (34 importadores) va declarada completa | 2 | aplicado | `82fe97825c… → e626f6f4f7…` |
| 266 | F22-M-02 (Ejecutor, C09 · Parte 2bis): vincula la ejecución de C09 a su rastro en el diario (changeset #265: módulos + check 44 + índice) — TASK_HUERFANA cerrada (ADR-039 §2.i); T09 completada | 2 | aplicado | `e626f6f4f7… → 0be1bacf17…` |
| 267 | F22-M-02 (Ejecutor, C09 · Parte 2ter): re-ancla el contrato de tgd_connections_check.py tras refinar el grandfathering (flag explícito en el índice + motivo declarado) — mismo changeset de C09, contrato a disco | 2 | aplicado | `0be1bacf17… → 8bbe0d414b…` |
| 268 | ABORT tgd_amend: CHECK constraint failed: domain IN ('arquitectura','proceso','flujo de datos') | 0 | abortado | `8bbe0d414b… → 8bbe0d414b…` |
| 269 | F22-M-02 (Ejecutor, C10): declara la naturaleza del GSH dbbff422 citado por F22-H — hash de SANDBOX (0/512 apariciones en la cadena del diario, medido): todo hash citado declara su origen | 2 | aplicado | `8bbe0d414b… → a6175ab18f…` |
| 270 | F22-M-02 (Ejecutor, C11): las 2 productoras 'auditoría pura' (jev_evaluations, broker_events) quedan clasificadas por medición del índice (FROM/JOIN reales: 0 lectores de gate) y REGISTRADAS como pendientes p2 esperando decisión del Propietario (conectarlas a un check o aceptarlas como auditoría declarada) — fallback del pliego aplicado | 3 | aplicado | `a6175ab18f… → 6142548edf…` |
| 271 | F22-M-02 (Ejecutor, C10): declara la naturaleza del GSH dbbff422 citado por F22-H — hash de SANDBOX (0/512 apariciones en la cadena del diario, medido): todo hash citado declara su origen | 2 | aplicado | `6142548edf… → 389bed0814…` |
| 272 | F22-M-02 (Ejecutor, C11): las 2 productoras 'auditoría pura' (jev_evaluations, broker_events) quedan clasificadas por medición del índice (FROM/JOIN reales: 0 lectores de gate) y REGISTRADAS como pendientes p2 esperando decisión del Propietario (conectarlas a un check o aceptarlas como auditoría declarada) — fallback del pliego aplicado | 3 | aplicado | `389bed0814… → 3d29002d18…` |
| 273 | F22-M-02 (Ejecutor, C10): declara la naturaleza del GSH dbbff422 citado por F22-H — hash de SANDBOX (0/512 apariciones en la cadena del diario, medido): todo hash citado declara su origen | 2 | aplicado | `3d29002d18… → 6384a3059f…` |
| 274 | F22-M-02 (Ejecutor, C11): las 2 productoras 'auditoría pura' (jev_evaluations, broker_events) quedan clasificadas por medición del índice (FROM/JOIN reales: 0 lectores de gate) y REGISTRADAS como pendientes p2 esperando decisión del Propietario (conectarlas a un check o aceptarlas como auditoría declarada) — fallback del pliego aplicado | 3 | aplicado | `6384a3059f… → dcd042fcd1…` |
| 275 | F22-M-02 (Ejecutor, C10): declara la naturaleza del GSH dbbff422 citado por F22-H — hash de SANDBOX (0/512 apariciones en la cadena del diario, medido): todo hash citado declara su origen | 2 | aplicado | `dcd042fcd1… → 824f7c6c14…` |
| 276 | F22-M-02 (Ejecutor, C11): las 2 productoras 'auditoría pura' (jev_evaluations, broker_events) quedan clasificadas por medición del índice (FROM/JOIN reales: 0 lectores de gate) y REGISTRADAS como pendientes p2 esperando decisión del Propietario (conectarlas a un check o aceptarlas como auditoría declarada) — fallback del pliego aplicado | 3 | aplicado | `824f7c6c14… → e46f96679d…` |
| 277 | F22-M-02 (Ejecutor, C10): declara la naturaleza del GSH dbbff422 citado por F22-H — hash de SANDBOX (0/512 apariciones en la cadena del diario, medido): todo hash citado declara su origen | 2 | aplicado | `e46f96679d… → 3fdba29165…` |
| 278 | F22-M-02 (Ejecutor, C11): las 2 productoras 'auditoría pura' (jev_evaluations, broker_events) quedan clasificadas por medición del índice (FROM/JOIN reales: 0 lectores de gate) y REGISTRADAS como pendientes p2 esperando decisión del Propietario (conectarlas a un check o aceptarlas como auditoría declarada) — fallback del pliego aplicado | 3 | aplicado | `3fdba29165… → 4e995fb0a6…` |
| 279 | F22-M-02 (Ejecutor, C10): declara la naturaleza del GSH dbbff422 citado por F22-H — hash de SANDBOX (0/512 apariciones en la cadena del diario, medido): todo hash citado declara su origen | 2 | aplicado | `4e995fb0a6… → 25006a9fa3…` |
| 280 | F22-M-02 (Ejecutor, C11): las 2 productoras 'auditoría pura' (jev_evaluations, broker_events) quedan clasificadas por medición del índice (FROM/JOIN reales: 0 lectores de gate) y REGISTRADAS como pendientes p2 esperando decisión del Propietario (conectarlas a un check o aceptarlas como auditoría declarada) — fallback del pliego aplicado | 3 | aplicado | `25006a9fa3… → 211fdb998f…` |
| 281 | F22-M-02 (Ejecutor, C10): declara la naturaleza del GSH dbbff422 citado por F22-H — hash de SANDBOX (0/512 apariciones en la cadena del diario, medido): todo hash citado declara su origen | 2 | aplicado | `211fdb998f… → e5f9ee59d6…` |
| 282 | F22-M-02 (Ejecutor, C11): las 2 productoras 'auditoría pura' (jev_evaluations, broker_events) quedan clasificadas por medición del índice (FROM/JOIN reales: 0 lectores de gate) y REGISTRADAS como pendientes p2 esperando decisión del Propietario (conectarlas a un check o aceptarlas como auditoría declarada) — fallback del pliego aplicado | 3 | aplicado | `e5f9ee59d6… → bed74d4b15…` |
| 283 | F22-M-02 (Ejecutor, C12): registra el resultado del inventario v2 (re-ejecución determinista del cruce semántico: 24 C + 5 DB + 0 ND de 29) y lo cruza contra CONNECTIONS_INDEX — la cobertura válida es por categoría de concepto | 2 | aplicado | `bed74d4b15… → d142a22a75…` |
| 284 | F22-M-02 (Ejecutor, C01): adopta el método semántico como estándar del taller para toda pregunta de cobertura (ADR-042) — reglas publicadas en reglas_del_metodo.log (viaja en evidencia del ZIP) | 2 | aplicado | `d142a22a75… → ecd4594da4…` |
| 285 | F22-M-02 (Ejecutor, C02): fe de erratas v2 del inventario F22-L con las 5 tablas de re-clasificación de F22-M-01 — cierra B02; el ZIP firmado de F22-L no se toca | 2 | aplicado | `ecd4594da4… → 630939c325…` |
| 286 | F22-M-02 (Ejecutor, Parte 4): el Propietario NO aprobó las correcciones costosas en el kickoff — se saltan y se registran como pendientes p2/p3 (mecanismo de aprobación del pliego); ninguna se retira (REGLA RECTORA) | 2 | aplicado | `630939c325… → 5374380947…` |
| 287 | F22-M-02 (Ejecutor, cierre): las decisiones nuevas de la fase entran al grafo con sus aristas 'deriva' (patrón ADR-030→ADR-026) — H07 exige cero huérfanos; ADR-042 deriva en ADR-039, PDR-040 deriva en ADR-010, PDR-041 deriva en ADR-038; respuesta completa del grafo declarada | 2 | aplicado | `5374380947… → 8c2e5ea492…` |
| 288 | F22-M-02 (Ejecutor, Parte 4): el Propietario NO aprobó las correcciones costosas en el kickoff — se saltan y se registran como pendientes p2/p3 (mecanismo de aprobación del pliego); ninguna se retira (REGLA RECTORA) | 2 | aplicado | `8c2e5ea492… → b59bd60b68…` |
| 289 | F22-Q-T04 (Q-T04-01, re-aplicación REAL del plan aprobado tras reciclado del entorno): transición GATE_TAREAS_FASE — las 4 p1 previas (C04 canal externo, H2 pared, H5 telemetría, F23 conducta) las SALTA CON DECLARACIÓN el Propietario por kickoff explícito de F22-Q-T04: se retomarán como fases posteriores. 0 retiradas — REGLA RECTORA. | 2 | aplicado | `b59bd60b68… → 8b8f5d0a0f…` |
| 290 | F22-Q-T04 (Q-T04-02, re-aplicación REAL del plan aprobado tras reciclado del entorno): ADR-043 recupera la orquestación secuencial de la semilla (PDR-001) sobre el carril B; ADR-044 fija evaluador≠evaluado; ADR-045 blinda la cadena id_padre en la BASE (triggers NEW-01). Entidad ORQ-FLUJO-SECUENCIAL + aristas al grafo. | 6 | aplicado | `8b8f5d0a0f… → d3a7b21775…` |
| 291 | F22-Q-T04 03 (taller real (re-aplicación aprobada)): ALTER aditivo broker_events +actor_tipo/+rol/+pasada/+id_padre — orquestación secuencial ADR-043 (id_padre encadena el JSON acumulado) | 4 | aplicado | `d3a7b21775… → d3a7b21775…` |
| 292 | F22-Q-T04 04 (taller real (re-aplicación aprobada)): blindaje NEW-01 de la cadena id_padre — triggers trg_broker_autopadre/_upd/ciclo2hop (ADR-045): auto-padre y ciclo 2-hop ABORTAN en la base, la integridad no depende de un check posterior | 3 | aplicado | `d3a7b21775… → d3a7b21775…` |
| 293 | F22-Q-T04 05 (taller real (re-aplicación aprobada)): ALTER jev_evaluations +evaluado_id + trigger trg_jev_evaluador_distinto (invariante ADR-044 bloqueante en la base) | 2 | aplicado | `d3a7b21775… → d3a7b21775…` |
| 294 | F22-Q-T04 06 (taller real (re-aplicación aprobada)): simulación orquestación 4 roles × 2 pasadas — cadena id_padre contigua, JSON acumulativo visible al 4º rol, evaluador DISTINTO (jev:decisiones, invariante ADR-044) | 5 | aplicado | `d3a7b21775… → d3a7b21775…` |
| 295 | F22-Q-T04 (Q-T04-07, re-aplicación REAL del plan aprobado tras reciclado del entorno): modos de evaluación de DECISIONES (Q-T02-C-bis) — tgd_jev_api gana --modo plan/problema/elemento: la petición emite {{state, questions}} (preguntas de decisión, no chat) por ADR-043. contract_sync re-ancla el AST del módulo mutado. | 2 | aplicado | `d3a7b21775… → f74b71c6ad…` |
| 296 | F22-Q-T04 08 (taller real (re-aplicación aprobada)): la skill del entorno entra al carril B como entrega tipada (herramienta=skill_entorno, actor_tipo=core) — precedente de la skill de F22-Q-T05 para la bóveda | 1 | aplicado | `f74b71c6ad… → f74b71c6ad…` |
| 297 | F22-Q-T04 (Q-T04-09, re-aplicación REAL del plan aprobado tras reciclado del entorno): registra tgd_diagnostic_check.py como CAPACIDAD — checks 45 DIAGNOSTIC_VERIFIED / 46 FIX_REPORTED / 47 HIJO-VERIFICADO, la familia práctica→gate de C07 (patrón ADR-039). El módulo vive en el motor; la puerta declara su gobernanza. | 3 | aplicado | `f74b71c6ad… → 010b784532…` |
| 298 | F22-Q-T04 (Q-T04-09, re-aplicación REAL del plan aprobado tras reciclado del entorno): tgd_validate.py registra los checks 45/46/47 — el gate pasa de 44 a 47 verificaciones. contract_sync re-ancla el AST del validador mutado en la MISMA transacción. | 2 | aplicado | `010b784532… → a5869b2b6f…` |
| 299 | F22-Q-T04 (Q-T04-09, re-aplicación REAL del plan aprobado tras reciclado del entorno): ancla la tarea T09 (checks 45/46/47 instalados) al changeset del módulo — TASKS_GOBERNANZA: 'completada' se demuestra con changeset. | 2 | aplicado | `a5869b2b6f… → bea748e9dd…` |
| 300 | F22-Q-T04 (Q-T04-10, re-aplicación REAL del plan aprobado tras reciclado del entorno): herencia del hijo por patrones agnósticos — P-ORQUESTACION-001 (cadena de estado por id_padre) y P-ORQUESTACION-002 (integridad de contratos de la cadena) con verificación EJECUTABLE (sql:) y 0 secretos. | 3 | aplicado | `bea748e9dd… → da7de92457…` |
| 301 | F22-Q-T04 (Q-T04-12, re-aplicación REAL del plan aprobado tras reciclado del entorno): cierre de la gobernanza de la secuencia con changeset_id anclado; F22-Q-T05 (bóveda del patrón + hotfix del check 46) y F22-Q-T06 (gate del patrón) quedan PENDIENTES aprobadas como fases siguientes; F22-S-T01 mantiene la deuda de la fuga por decisión del Propietario. | 2 | aplicado | `da7de92457… → e6d6df8b29…` |
| 302 | F22-Q-T05 (T01, taller real (aplicación aprobada)): HOTFIX del check 46 FIX-REPORTED — el registro pasa de la lista fija FIJOS_FIX (heredada de Q-T03) al GLOB FIX_REPORT_*.json de la raíz: todo reporte presente en disco es verificable; corrupto → ROJO. El punto ciego fue MEDIDO (reporte nuevo corrupto → 46 VERDE pre-hotfix). contract_sync re-ancla el AST del módulo mutado; con FIX_REPORTs de fase en disco. | 3 | aplicado | `e6d6df8b29… → db4d45f66e…` |
| 303 | F22-Q-T05 (T02, taller real (aplicación aprobada)): BÓVEDA del patrón P-CONSTRUCCION-PLANES (Nivel 2 de instalación): ADR-046 lo autoriza como accepted y pattern_upsert lo registra en system_patterns con los invariantes I1-I8 en su forma canónica, Anexo de Evidencia como battery_proof (log bajo 04_Evidencia_Correcciones) y fuente_verificada con changeset real. Nivel 3 (gate, check 48) queda para F22-Q-T06. | 3 | aplicado | `db4d45f66e… → c44ec9ac1b…` |
| 304 | F22-Q-T05 (T03, taller real (aplicación aprobada)): cierre de la gobernanza de la fase — T01 (hotfix) y T02 (bóveda) completadas con changeset anclado, la fase F22-Q-T05 completada; F22-Q-T06 (gate del patrón, 48+) y F22-S-T01 (fuga) siguen PENDIENTES. | 3 | aplicado | `c44ec9ac1b… → 3a560d3b47…` |
| 305 | ABORT tgd_amend: TASK_CAMPOS_REQUERIDOS: id, fase y objetivo son obligatorios (la tarea se gobierna por contenido) | 0 | abortado | `3a560d3b47… → 3a560d3b47…` |
| 306 | F22-N-T01 · H2 pared dict/puerta lista RESUELTO (ADR-047): la pared declara formas (listas iteradas) y rutas (guardias suffix) derivadas por AST de la fuente única — R6b rechaza dict/lista y rutas incompletas con código estable PREFLIGHT_OP_FORMA_INVALIDA; check 48 PARED-PUERTA-CONFORMES cierra el drift por gate; corrida única tras pre-vuelo sandbox² VERDE | 5 | aplicado | `3a560d3b47… → a5b880eaa4…` |
| 307 | F22-N-T01 · cierre de gobernanza: ADR-047 anclado al grafo (autoriza su patrón de construcción, deriva del hardening ADR-046, autoriza los módulos endurecidos) y la tarea F22-N-T01 completada con changeset #306 + evidencia verificable — cierra H07 (huérfano) y TASKS (evidencia anclada) del gate | 3 | aplicado | `a5b880eaa4… → 93c8090105…` |
| 308 | ABORT tgd_amend: CHECK constraint failed: kind IN ('humano','rol','entidad_externa','almacen_logico') | 0 | abortado | `93c8090105… → 93c8090105…` |
| 309 | F22-N-T01 t4e-1 · el patrón P-CONSTRUCCION-PLANES-001 (bóveda system_patterns, ADR-046) se DECLARA como entidad del grafo: ADR-047 lo cita como extremo de su arista autoriza y H06 exige extremos declarados — la arista del cierre inicial (#307) quedó apuntando a un id no declarado. Con la entidad, las 544 aristas del grafo vuelven a tener 0 extremos sin declarar | 1 | aplicado | `93c8090105… → df2b28152c…` |
| 310 | F22-N-T01 t4e-2 · ADR-047 se ancla a su familia de AST de formas (deriva de ADR-043, como ADR-046) — completa el cierre de gobernanza del hardening H2 con el patrón ya visible en el grafo | 1 | aplicado | `df2b28152c… → da9df6400b…` |
| 311 | F22-Q-T06 (Nivel 3 del patrón, taller real (aplicación aprobada)): el gate de la LEY P-CONSTRUCCION-PLANES-001 — check 49 GATE-PLAN (umbral 311): toda fase post-umbral con changesets aplicados declara Parte 0 como hallazgo (I1) y cada eslabón queda anclado a una tarea completada de su fase (I5); T.11/T.12 exigibles para cualquier fase que aplique. ADR-048 accepted + telemetría del patrón + cierre de gobernanza de la tarea. Negativa demostrada en sandbox² (sonda F22-Z-T99 sin Parte 0 → ROJO nombrando la fase; corregida → VERDE). | 6 | aplicado | `da9df6400b… → d01db908e4…` |
| 312 | F22-Q-T07 (auditoría de cohesión y organización, taller real (aplicación aprobada)): registro de gobernanza de la fase de diagnóstico — inventario de 212 elementos medido, contaminación core/ejemplo medida (café 18.2 KB docs + herencia + Clean.zip + 23 réplicas externas), H5 (adversarial/telemetría) declarado práctica sin ley, graph_derivations sin clasificar; entregados INFORME_ORGANIZACION.md + PLAN_ORGANIZACION.md (changesets CS-P1..CS-P6 propuestos, NO ejecutados) y LOG_EJECUCION_T07.txt como evidencia cruda. Esta spec NO toca código: task_upsert + telemetría del patrón + sello. Cumple la LEY que registra: hallazgos F22QT07-P0/INV/CONT/H5/T11/T12 en audit_findings. | 3 | aplicado | `d01db908e4… → 66adf0a747…` |
| 313 | F22-Q-T08 (remediación de defecto preexistente, hallazgo F22QT08-BOVEDA): la bóveda de patrones no compilaba (chequeo ⑦) porque 2 patrones activos llevaban ids crudos de decisión en campos que el compilador no sintetiza. Saneo por gobernanza: antipatron de P-ORQUESTACION-002 sin id crudo y P-CONSTRUCCION-PLANES-001 sin fuente_verificada (procedencia preservada en el diario de specs y en el origen sintetizado). Sin esta remediación el núcleo evolutivo no puede regenerarse y la herencia de la fase no se demuestra. | 3 | aplicado | `66adf0a747… → ccf661235b…` |
| 314 | F22-Q-T08 (remediación de 2º defecto preexistente, hallazgo F22QT08-NEWE): el vaciador evolutivo rechazaba con NEW-E al módulo de los checks 45-49 (nace F22-Q-T04, tras el último regenerado del 6-nov) porque cita ADR-039/043/044/046/047/048 normativos en cabecera y no se añadió a la lista permitir. Se aplica el precedente F22-I/ADR-038 (tgd_restore/tgd_obs): el módulo entra a permitir — cita normativa de cabecera, no datos del proyecto. Sin esta remediación el hijo no se regenera y la herencia de la fase no se demuestra. Mutación de motor con contract_sync en la MISMA transacción. | 3 | aplicado | `ccf661235b… → 1e2099184f…` |
| 315 | F22-Q-T08 (fase 1 del plan aprobado + remediaciones #313/#314, taller real (aplicación aprobada)): CS-P5 clasifica graph_derivations como DIARIO del motor (TABLAS_DIARIO 16→17, guard total 102→105, fuera del GSH) y CS-P1 separa físicamente core/ejemplos: 21 entradas a 09_Ejemplos/ (docs café + herencia agnóstica + historia), 0 referencias del motor verificadas por grep. Gobernanza: ADR-049 + tarea F22-Q-T08 completada + telemetría del patrón + sello. La re-publicación (views + manifiesto re-firmado) corre tras este changeset en la MISMA fase. | 6 | aplicado | `1e2099184f… → ac19f7d5a2…` |
| 316 | F22-Q-T10 (LEY, activación): ADR-050 — Separación de Funciones y Jerarquía Probatoria como Ley. Eleva P-INTEGRIDAD-DECISION-001 a Nivel 3 (gate) con el precedente del check 49 (ADR-046/048). Dictamen previo del evaluador distinto (Propietario, 2026-11-08): gaps I1/I3/I5 confirmados por WP-6/c. Migración v12 (idempotente, en la puerta): decisions.proponente_id/evaluador_id · tasks.reservada_a · changesets.agente_id — historia pre-ley NULL protegida (umbral 316). Motor: check 50 INTEGRIDAD-DECISION (tgd_diagnostic_check.py) + registro 49→50. Marco de jurisdicción: F22-M-02-C11 y F22-M-T05 reservadas al Propietario (SIN cerrarlas). | 7 | aplicado | `ac19f7d5a2… → 6722485ac6…` |
| 317 | F22-Q-T10 (bóveda): registro de P-INTEGRIDAD-DECISION-001 (Nivel 2, memoria gobernada) con ref ADR-050 (Nivel 3). La batería [CONFORME] 3-negativas-WP6 corrió en el sandbox² previo (log_sandbox_t10.txt): A1/A2/WP-6c re-ejecutados contra la ley activa → ROJO INTEGRIDAD-DECISION. | 3 | aplicado | `6722485ac6… → 6f8ca21227…` |
| 318 | F22-Q-T11 (MEMORIA, Nivel 2): registro de P-FORMULA-PROMPT-EJECUCION-001 en la bóveda — la fórmula de prompt en 6 secciones que T08/T10 usan (medido 6/6) y que F22-Q-T09-I propuso (Informe 3). NO es check del gate: su verificación es regex sobre archivo de conversación, no query sobre el estado — LEY (P-INTEGRIDAD-DECISION-001, check 50) obliga; MEMORIA guía. Distinción del Propietario (2026-11-08): confundirlos inflaría el gate con reglas no verificables. Batería: [CONFORME] formula-prompt-6secciones (2 prompts reales 6/6 · truncado 3/6 RECHAZA · renombrado 5/6 RECHAZA). Sin mutación del motor: gate sigue en 50. | 3 | aplicado | `6f8ca21227… → 7c46ac0e1e…` |
| 319 | F22-Q-T11-ADV FASE A: LEY de la adversarialidad — check 51 ADVERSARIAL-VERIFIED en diagnostic + wiring validate + battery_proof en la pared + P31 con criterio de re-anclaje específico (ADR-051, umbral 319). Batería f16 4/4 corrida ANTES (hallazgo F22QT11ADV-BAT). Negativas demostradas en sandbox: sin proof → ABORTA; log sin CONFORME → ABORTA. | 4 | aplicado | `7c46ac0e1e… → 45e7dd1ace…` |
| 320 | F16 arbiter: PAT-FORM-ABORT-002 gana la variante ['battery_proof'] (propuesta #2, validada contra el código local — changeset por la puerta) | 2 | aplicado | `45e7dd1ace… → 57c5822513…` |
| 321 | F22-Q-T11-ADV FASE B (decisión por medición): ADR-052 + P-TELEMETRIA-COHERENTE-001 como NIVEL 2 (memoria) — el cotejo 8/8 dio 0 gap real (NEW-06 cubre outcomes/usos; jev/broker auditoría pura PDR-041). El gate NO crece: 51 checks antes y después (medido). Sin mutación de motor: spec de datos. | 4 | aplicado | `57c5822513… → 78ec5fab9d…` |
| 322 | F22-Q-T11-ADV FASE B (remediación H07, declarada en LOG): aristas de ADR-052 — el validate post-#321 lo nombró huérfano; se declaran sus derivaciones (PDR-041 auditoría pura medida, ADR-051 misma fase). Remediar por la puerta y seguir. · battery_proof: la propia ley ADR-051 exigió el proof para esta spec (demostración viva: la pared aplica al motor YA mutado por #319 — la corrida 4/4 de FASE A lo cubre) | 1 | aplicado | `78ec5fab9d… → f817dfc960…` |
| 323 | F22-Q-T11-ADV FASE B (cierre del ancla): la tarea B ancla el changeset #322 de remediación H07 (aristas de ADR-052) — eslabón final de la fase | 1 | aplicado | `f817dfc960… → 2f5f3f41e0…` |
| 324 | F22-Q-T11-ADV FASE B (cierre de eslabones): anclas de #321 (decisión Nivel 2) y #323 (ancla de remediación) + pre-ancla de este mismo changeset #324 — cierre completo de la fase | 1 | aplicado | `2f5f3f41e0… → 41bccdc98e…` |
| 325 | ABORT tgd_amend: pattern_upsert: categoria 'GOBERNANCIA' fuera de la taxonomía cerrada (ADR-018; la taxonomía solo crece por enmienda) | 0 | abortado | `41bccdc98e… → 41bccdc98e…` |
| 326 | ABORT tgd_amend: pattern_upsert: categoria 'GOBERNANCIA' fuera de la taxonomía cerrada (ADR-018; la taxonomía solo crece por enmienda) | 0 | abortado | `41bccdc98e… → 41bccdc98e…` |
| 327 | ABORT tgd_amend: pattern_upsert: categoria 'GOBERNANCIA' fuera de la taxonomía cerrada (ADR-018; la taxonomía solo crece por enmienda) | 0 | abortado | `41bccdc98e… → 41bccdc98e…` |
| 328 | ABORT tgd_amend: pattern_upsert: categoria 'GOBERNANCIA' fuera de la taxonomía cerrada (ADR-018; la taxonomía solo crece por enmienda) | 0 | abortado | `41bccdc98e… → 41bccdc98e…` |
| 329 | ABORT tgd_amend: pattern_upsert: categoria 'GOBERNANCIA' fuera de la taxonomía cerrada (ADR-018; la taxonomía solo crece por enmienda) | 0 | abortado | `41bccdc98e… → 41bccdc98e…` |
| 330 | F22-Q-T11-ADV FASE B (reparación bóveda): el patrón P-TELEMETRIA-COHERENTE-001 citaba un id de decisión del taller en su texto (fuga del chequeo ⑦ del compilador: tokens prohibidos). La referencia estructural vive en las ARISTAS del grafo (deriva de la clasificación de auditoría pura), no en el texto del patrón. La ley ADR-051 exigió battery_proof (las aristas del ADR arrastran módulos al impacto): la batería f16 4/4 de FASE A cubre este mismo motor — spec de datos, el código no cambió tras #319/#320. | 3 | aplicado | `41bccdc98e… → 40769b0353…` |
| 331 | F22-Q-T11-ADV FASE B (cierre): la tarea B4 ancla el changeset #330 aplicado (reparación de bóveda) — eslabón final | 1 | aplicado | `40769b0353… → c54af85b83…` |
| 332 | F22-Q-T11-ADV FASE B (eslabón terminal): ancla del #331 (el changeset que ancló la reparación de bóveda #330) — con pre-ancla del propio #332 que esta spec crea | 1 | aplicado | `c54af85b83… → 93add6813e…` |
| 333 | F22-Q-T11-ADV FASE B (ajuste de anclas): B4 re-ancla al #331 (su changeset de cierre real) y B5 queda en #332 | 1 | aplicado | `93add6813e… → 003cc80e06…` |
| 334 | F22-Q-T11-ADV FASE B (anclaje definitivo): B4 vuelve a #330 (reparación de bóveda) y B8 ancla este #334 — la fase queda con TODOS sus eslabones anclados | 1 | aplicado | `003cc80e06… → 83372d8f5e…` |
| 335 | F22-Q-T11-ADV FASE B (última ancla): #331 (changeset que ancló la reparación de bóveda) recibe su tarea — cierre completo de la fase con este #335 auto-anclado | 1 | aplicado | `83372d8f5e… → f205452d15…` |
| 336 | F22-Q-T12 (Paso 0 · anclaje): cierra EVIDENCIA_ANCLA_ROTA — changeset de anclaje que ordena la re-publicación (tgd_generate_views + tgd_manifest) firmando la evidencia completa (216 heredados + los de esta fase); dictamen del Propietario 2026-11-09; re-ejecución determinista tras reciclaje del sandbox | 1 | aplicado | `f205452d15… → 6007fb53f8…` |
| 337 | F22-Q-T12 FASE 1 (Opción B): tgd_orchestrator.py — módulo nuevo del core que codifica el cierre canónico de fase (doble firma A/B, validate ×2 en silencio, log congelado antes de la firma final, fail-closed ante ROJO no transitorio); dictamen del Propietario 2026-11-09; batería f16 4/4 previa (hallazgo F22QT12F1-BAT) | 4 | aplicado | `6007fb53f8… → ab341ddd46…` |
| 338 | F22-Q-T12 FASE 2: mini-diagnóstico medido (M1-M4) + dictamen FAVORABLE CONDICIONADO + tgd_scanner_contexto.py y tgd_sugeridor_patrones.py en 06_Herramientas_Auditor (fuera del core, Opción B) — registro por sonda, sugeridor determinista por reglas con validador fail-closed; motor byte-idéntico (huella 8b5e11a017b17be248f88eea4993b648), sin contract_sync ni battery_proof por ley ADR-051 no aplicable (medido) | 1 | aplicado | `ab341ddd46… → 9603944909…` |
| 339 | F22-Q-T12 FASE 3: mini-diagnóstico de costos real (M1-M4: disparo 5.9s + costo de estado ROJO medido in vivo; 103 pruebas reales; cotejos 0.1-1.6 ms; journal inexistente) + dictamen FAVORABLE CONDICIONADO (TRG-01 Nivel 1 verificación — la batería la dispara la puerta por ley ADR-051; TRG-02/03/04 degradados a Nivel 2 memoria por economía medida) + tgd_trigger_engine.py en 06_Herramientas_Auditor (fuera del core) con journal anti-cascada (trigger, changeset) determinista; motor byte-idéntico (huella 8b5e11a017b17be248f88eea4993b648), task_upsert puro sin contract_sync | 1 | aplicado | `9603944909… → cfc262e689…` |
| 340 | F22-Q-T12 FASE 4 (dictamen del Propietario 2026-11-09): T.10 ancla extendida — NEW-02 firma 06_Herramientas_Auditor (herramientas + registro + journal), deuda T.11 de FASE 2/3 cerrada (ADR-053: el journal es anclable porque la anti-cascada de FASE 3 lo hace idempotente por changeset) + whitelist NEW-E del orquestador (precedente F22-Q-T08) que desbloquea T.12 (regeneración del hijo) + T.11 docs deterministas verificados por grep. Mutación de motor: tgd_manifest.py (anclaje.herramientas + línea de publicación) + tgd_checks_v2.py (_hash_herramientas + cotejo HERRAMIENTAS_ANCLA_ROTA + detalle) + tgd_evolve.py (whitelist). Batería f16 4/4 previa (hallazgo F22QT12F4-BAT) | 5 | aplicado | `cfc262e689… → c31742658b…` |
| 341 | F22-Q-T14 (runner T14, dominio multimedia_usb): absorción automática vía mecanismos M0-M4 — 3 regla(s), 2 proceso(s) de ingesta, 2 almacén(es), evaluador propietario-evaluador@f22qt14 (nivel medicion_reproducible); fuentes ancladas por M1 (7); cotejos ejecutados por M3 (3 REPRODUCIDO / 0 REFUTADO). | 23 | aplicado | `c31742658b… → c19c19e8d5…` |
| 342 | F22-Q-T14 (remediación de mecanismos, defecto medido en los hijos): tgd_criteria_runner gana tipos de columna declarados por el descriptor (cotejos numéricos comparaban como TEXT) y tgd_domain_runner normaliza la etiqueta de fase sin '_' (GATE-PLAN casa exacto). Herramientas bajo ancla F4/ADR-053: el re-cierre re-firma. | 1 | aplicado | `c19c19e8d5… → 6cbfa04142…` |
| 343 | F22-Q-V5.2 F1: ADR-056 separa linaje referencia inmutable (padre_t14_congelado, 342, 6cbfa041…, solo lectura) vs linaje de trabajo (padre_v5_2, este taller, muta solo por la puerta). ADR-057 ley de custodia durable tras 5ª pérdida medida (linaje V5.1 irrecuperable en 52 BDs). Deudas + entidades + tareas del pliego. Parte 0 y T.11/T.12 emitidos como hallazgos de la sesión F1-SES-001. | 7 | aplicado | `6cbfa04142… → fb9578390a…` |
| 344 | F22-Q-V5.2 F1-cierre: ancla el eslabón #343 con la tarea V52-F1 'completada' (changeset_id=#343) declarada desde el changeset #344 posterior — sin auto-referencia (ADR-050 §3: la evidencia de cierre viaja en el eslabón SIGUIENTE). | 1 | aplicado | `fb9578390a… → 2fbea7c500…` |
| 345 | F22-Q-V5.2 F1-cierre5: TASKS — V52-F1 'completada' ancla su changeset #343 con evidencia verificable (el eslabón existe y la sesión del juez también). GATE-PLAN — el eslabón #344 queda anclado por la tarea V52-F1-CIERRE2 'completada' de la fase (declarada desde este changeset #345 posterior: cierre posterior, sin auto-referencia ADR-050 §3). | 1 | aplicado | `2fbea7c500… → 0b2e6ebbb5…` |
| 346 | F22-Q-V5.2 F1-cierre6: el eslabón #345 queda anclado por la tarea V52-F1-CIERRE3 'completada' (declarada desde este changeset #346 posterior — sin auto-referencia). Con esto toda la fase F22-Q-V5 tiene: Parte 0 (hallazgo), T.11/T.12 (TECHO), cierre por eslabón (343←V52-F1, 344←V52-F1-CIERRE2, 345←V52-F1-CIERRE3) y la regeneración+firma final cierra el ciclo. | 1 | aplicado | `0b2e6ebbb5… → 9527f5e90f…` |
| 347 | F22-Q-V5.2 F1-cierre7 (cierre de FASE): el eslabón #346 queda anclado por la tarea V52-F1-FIN 'completada' declarada desde este changeset #347 posterior (sin auto-referencia ADR-050 §3). VENTANA HONESTA DECLARADA: el propio #347 (cierre de fase) será anclado por la tarea V52-F2-APERTURA del changeset que abra la fase siguiente (F2), como el T14 hizo con el umbral 311→312. La fase F22-Q-V5 cierra con: Parte 0 (hallazgo de sesión), T.11/T.12 TECHO, eslabones 343-346 anclados, motor byte-idéntico al congelado, manifiesto firmado. | 1 | aplicado | `9527f5e90f… → 1cebbba274…` |
| 348 | F22-Q-V5.2 F1-cierre8 FINAL: eslabón #348 de cierre de fase con sus tareas DENTRO del propio changeset (precedente canónico F22-L #247: F22-L-T01..T05 changeset_id=247). El #347 queda anclado por V52-F1-FIN2 (changeset_id=347) y el #348 por V52-F1-FIN3 (changeset_id=348, su propio changeset — la tarea DECLARA el eslabón que la contiene, no se evalúa a sí misma: proponente≠evaluador intacto). Fase F22-Q-V5 completa: Parte 0, T.11/T.12 TECHO, 343-348 anclados, motor byte-idéntico al congelado, manifiesto firmado. | 1 | aplicado | `1cebbba274… → 3f1377452d…` |
| 349 | ABORT tgd_amend: absorcion_abrir: cada patrón es dict con patron_id | 0 | abortado | `3f1377452d… → 3f1377452d…` |
| 350 | ABORT tgd_amend: absorcion_cerrar: ops del dominio 0 < 3 — umbral normativo no alcanzado (ADR-027 §7) | 0 | abortado | `3f1377452d… → 3f1377452d…` |
| 351 | F22-Q-V5.2 F4: activación de conectores dormidos por la puerta. pattern_absorptions: absorción del kit de dominios (07_Mecanismos_Dominio, 7 archivos porte del V4) ABIERTA y CERRADA en el mismo changeset (absorción con 7 ops verificadas del dominio evaluador: los 7 archivos del kit leídas y ejecutadas en el sandbox F2). ADR-058 supera a ADR-023 (techo 52K→56K histórico formalizado). meta ENTREGA_V52 ancla la entrega F11 (OBS-1 con historial: hoy 3 filas). entities.estado NO existe en el T14: migración DDL por enmienda declarada como DEUDA con condición de cierre (cambiar el motor rompería 43/43 byte-idéntico al congelado). | 3 | aplicado | `3f1377452d… → 9f146005f9…` |
| 352 | F22-Q-V5.2 F4-cierre: H07 — ADR-058 gana aristas (supera a ADR-023, afecta el techo del motor); GATE-PLAN — el eslabón #351 queda anclado por la tarea V52-F4 'completada' en este changeset #352 (su propio changeset, precedente F22-L #247). | 2 | aplicado | `9f146005f9… → 33b2c4f0cc…` |
| 353 | ABORT tgd_amend: absorcion_cerrar: ops del dominio 2 < 3 — umbral normativo no alcanzado (ADR-027 §7) | 0 | abortado | `33b2c4f0cc… → 33b2c4f0cc…` |
| 354 | F22-Q-V5.2 F4-cierre: H07 — ADR-058 gana aristas (supera a ADR-023, afecta el techo del motor); GATE-PLAN — el eslabón #351 queda anclado por la tarea V52-F4 'completada' en este changeset #352 (su propio changeset, precedente F22-L #247). | 3 | aplicado | `33b2c4f0cc… → 33b2c4f0cc…` |
| 355 | ABORT tgd_amend: absorcion_cerrar: 7 propuesta(s) pendiente(s) — arbitrar primero (tgd_pattern_arbiter.py --resolver, §3 ii) | 0 | abortado | `33b2c4f0cc… → 33b2c4f0cc…` |
| 356 | F22-Q-V5.2 F4-cierre: H07 — ADR-058 gana aristas (supera a ADR-023, afecta el techo del motor); GATE-PLAN — el eslabón #351 queda anclado por la tarea V52-F4 'completada' en este changeset #352 (su propio changeset, precedente F22-L #247). | 3 | aplicado | `33b2c4f0cc… → 33b2c4f0cc…` |
| 357 | F16 arbiter: PAT-FORM-CHAIN-001 gana la variante ['battery_proof'] (propuesta #3, validada contra el código local — changeset por la puerta) | 2 | aplicado | `33b2c4f0cc… → 49ffa9f27a…` |
| 358 | F16 arbiter: PAT-FORM-CHAIN-001 gana la variante ['battery_proof'] (propuesta #4, validada contra el código local — changeset por la puerta) | 2 | aplicado | `49ffa9f27a… → 6ba3998d96…` |
| 359 | F16 arbiter: PAT-FORM-CHAIN-001 gana la variante ['battery_proof'] (propuesta #5, validada contra el código local — changeset por la puerta) | 2 | aplicado | `6ba3998d96… → b3eba678dc…` |
| 360 | F16 arbiter: PAT-FORM-CHAIN-001 gana la variante ['battery_proof'] (propuesta #6, validada contra el código local — changeset por la puerta) | 2 | aplicado | `b3eba678dc… → 55ae025450…` |
| 361 | F16 arbiter: PAT-FORM-CHAIN-001 gana la variante ['battery_proof'] (propuesta #7, validada contra el código local — changeset por la puerta) | 2 | aplicado | `55ae025450… → dd056d929a…` |
| 362 | F16 arbiter: PAT-FORM-CHAIN-001 gana la variante ['battery_proof'] (propuesta #15, validada contra el código local — changeset por la puerta) | 2 | aplicado | `dd056d929a… → 61f955b7d0…` |
| 363 | F16 arbiter: PAT-FORM-CHAIN-001 gana la variante ['battery_proof'] (propuesta #16, validada contra el código local — changeset por la puerta) | 2 | aplicado | `61f955b7d0… → 4ac8fc9e23…` |
| 364 | F16 arbiter: PAT-FORM-CHAIN-001 gana la variante ['battery_proof'] (propuesta #17, validada contra el código local — changeset por la puerta) | 2 | aplicado | `4ac8fc9e23… → 819ec43196…` |
| 365 | F22-Q-V5.2 F4-cierre: H07 — ADR-058 gana aristas (supera a ADR-023, afecta el techo del motor); GATE-PLAN — el eslabón #351 queda anclado por la tarea V52-F4 'completada' en este changeset #352 (su propio changeset, precedente F22-L #247). | 3 | aplicado | `819ec43196… → 819ec43196…` |
| 366 | F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante ['battery_proof'] (propuesta #18, validada contra el código local — changeset por la puerta) | 2 | aplicado | `819ec43196… → e0f5d39466…` |
| 367 | F22-Q-V5.2 F4-dominio: 3 ops del dominio del kit ejecutadas sobre el padre (umbral normativo ADR-027 §7): tgd_domain_diag.py (diagnóstico del taller), tgd_domain_evaluator.py (evaluación de criterios) y tgd_domain_runner.py (corrida del descriptor ejemplo). Con el umbral alcanzado, absorcion_cerrar cierra ABS-KIT-DOMINIOS-V52 (7/7 patrones verificados). | 4 | aplicado | `e0f5d39466… → bd294a143d…` |
| 368 | F22-Q-V5.2 F4-cierre-final: GATE-PLAN — ancla de cierre para los eslabones 352/354/356/365/367 de la fase y los del árbitro 357-366 (fase SIN-FASE medida por el patrón del propio motor: sus motivos no declaran fase — así los ancla la ley). La tarea de ESTE changeset será anclada por la apertura de F9/F11. | 1 | aplicado | `bd294a143d… → 707b64eb45…` |
| 369 | F22-Q-V5.2 ancla #368: la tarea V52-F4-FIN2 (en ESTE changeset #369, canónico F22-L) ancla el eslabón #368 del cierre GATE-PLAN. | 1 | aplicado | `707b64eb45… → 45be830ccb…` |
| 370 | F22-Q-V9 APERTURA (F9 del pliego): ancla el eslabón #369 del cierre F4 con la tarea V52-F9-APERTURA de la fase V9 — el eslabón de transición pertenece a la fase nueva (patrón 311→312 del T14) y el #370 queda anclado por la primera tarea de F9 dentro de este mismo changeset (canónico F22-L #247). | 1 | aplicado | `45be830ccb… → 61b2b8a990…` |
| 371 | F22-Q-V9 apertura (2): ancla del eslabón #369 (fase F22-Q-V5, cierre F4) y del #370 (fase {F9}, apertura). P0 y T.11/T.12 de V9 ya están en la sesión del juez. | 1 | aplicado | `61b2b8a990… → 3aa9ac4515…` |
| 372 | F22-Q-V7 F1 (G3): nacimiento del tronco sucesor padre_v7 desde padre_v5_2 (371, 3aa9ac45…). ADR-059 declara el tronco sucesor (V7 continúa el linaje de trabajo; el congelado T14 sigue como referencia inmutable). ADR-060 adopta el ciclo de 7 puertas G0→G6 con certeza medida §4.1 (8 criterios) y la escalera de 3-intentos §3.2 como LEY del taller. Deudas V7 declaradas (moto-intocable: hash AST, battery_proof.gsh, entities.estado, severidad-vs-gate) y el sub-registro del ciclo (28 filas vs ≥4 por tarea). | 6 | aplicado | `3aa9ac4515… → 352b735184…` |
| 373 | F22-Q-V7 G5: H06 medido — aristas a deudas sin entidad. Cura: declarar entidades para las 3 deudas V7 (nada se borra) y anclar el eslabón #372 con su tarea (cierre posterior canónico). | 2 | aplicado | `352b735184… → 982cff2a6e…` |
| 374 | F22-Q-V7 G6: H07 medido — DEUDA-V7-PROOF-GSH huérfana. Cura: arista ADR-060→DEUDA-V7-PROOF-GSH (deriva). El eslabón #373 queda anclado por V7-F1-CIERRE2 (ya en BD) y este #374 por la tarea V7-F1-FIN en su propio changeset (canónico F22-L). | 2 | aplicado | `982cff2a6e… → e218122ed0…` |
| 375 | F22-Q-V8 F2 (T-014/T-015): mutación de motor en motor_v8 — dos checks exigibles (CICLO-7-PUERTAS, CERTEZA-SIN-NULL). Enmienda previa: ADR-063 accepted (changeset #376, ANTERIOR a este). contract_sync en este MISMO changeset (regla b de ADR-061). Delta publicado en EVIDENCIAS/F2_delta_motor.md. | 4 | aplicado | `e218122ed0… → 22c5d10efb…` |
| 376 | F22-Q-V8 F2-cierre: ancla del changeset de motor #375 (tarea V8-F2-MOTOR-ANCLA completada con evidencia de batería), Parte 0 + razonamientos del ciclo (5 filas ≥ 4) y este #376 de cierre anclado por su tarea en el mismo changeset (canónico F22-L, eximido por ADR-050 §3 nombrado). | 1 | aplicado | `22c5d10efb… → 080cb40368…` |
| 377 | F22-Q-V8 F2-sync: CONTRACT_DRIFT medido en tgd_diagnostic_check.py (8001f21f71e7… ≠ c62c43f5a60f…) — la mutación de F2 (2 checks) sincroniza su contrato por la puerta con battery_proof anclada (F2_bateria_checks_nuevos.log) y contract_sync en este mismo changeset (ADR-061 regla b). | 1 | aplicado | `080cb40368… → 3fb47b4d22…` |
| 378 | F22-Q-V8 F2-cierre: ancla del changeset de motor #375 (tarea V8-F2-MOTOR-ANCLA completada con evidencia de batería), Parte 0 + razonamientos del ciclo (5 filas ≥ 4) y este #376 de cierre anclado por su tarea en el mismo changeset (canónico F22-L, eximido por ADR-050 §3 nombrado). | 1 | aplicado | `3fb47b4d22… → ad36803efe…` |
| 379 | F22-Q-V8 F2-sync: CONTRACT_DRIFT medido en tgd_diagnostic_check.py (8001f21f71e7… ≠ c62c43f5a60f…) — la mutación de F2 (2 checks) sincroniza su contrato por la puerta con battery_proof anclada (F2_bateria_checks_nuevos.log) y contract_sync en este mismo changeset (ADR-061 regla b). | 1 | aplicado | `ad36803efe… → 6c1109e204…` |
| 380 | F22-Q-V8 F2-cierre: ancla del changeset de motor #375 (tarea V8-F2-MOTOR-ANCLA completada con evidencia de batería), Parte 0 + razonamientos del ciclo (5 filas ≥ 4) y este #376 de cierre anclado por su tarea en el mismo changeset (canónico F22-L, eximido por ADR-050 §3 nombrado). | 1 | aplicado | `6c1109e204… → 9fa822ee9b…` |
| 381 | F22-Q-V8 F2-final: ancla de los eslabones de motor #377/#379/#380 (pruebas de cierre con batería CONFORME citada) y cierre de este changeset por su tarea en el mismo changeset (canónico F22-L, eximido por ADR-050 §3 nombrado). | 1 | aplicado | `9fa822ee9b… → d6d29aa4e0…` |
| 382 | F22-Q-V8 F2-final: ancla de los eslabones de motor #377/#379/#380 (pruebas de cierre con batería CONFORME citada) y cierre de este changeset por su tarea en el mismo changeset (canónico F22-L, eximido por ADR-050 §3 nombrado). | 1 | aplicado | `d6d29aa4e0… → 570dcd6409…` |
| 383 | F22-Q-V8 F2-final: ancla de los eslabones de motor #377/#379/#380 (pruebas de cierre con batería CONFORME citada) y cierre de este changeset por su tarea en el mismo changeset (canónico F22-L, eximido por ADR-050 §3 nombrado). | 1 | aplicado | `570dcd6409… → 9bce184a0e…` |
| 384 | F22-Q-V8 F2-final: ancla de los eslabones de motor #377/#379/#380 (pruebas de cierre con batería CONFORME citada) y cierre de este changeset por su tarea en el mismo changeset (canónico F22-L, eximido por ADR-050 §3 nombrado). | 1 | aplicado | `9bce184a0e… → 0dd87628b8…` |
| 385 | F22-Q-V8 F2-final: ancla de los eslabones de motor #377/#379/#380 (pruebas de cierre con batería CONFORME citada) y cierre de este changeset por su tarea en el mismo changeset (canónico F22-L, eximido por ADR-050 §3 nombrado). | 1 | aplicado | `0dd87628b8… → 89cc1ebead…` |
| 386 | F22-Q-V8 F2-sello: ancla del eslabón [385] (prueba de cierre; batería CONFORME citada) y del propio changeset por su tarea (canónico F22-L, eximido por ADR-050 §3 nombrado). | 1 | aplicado | `89cc1ebead… → df71755093…` |
| 387 | ABORT tgd_amend: FOREIGN KEY constraint failed | 0 | abortado | `df71755093… → df71755093…` |
| 388 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `df71755093… → ade43708b3…` |
| 389 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `ade43708b3… → 106ca3d63f…` |
| 390 | F22-Q-V8 F3: ADR-064 — proyección 10→16. Las 6 vistas nuevas se derivan de la BD (labels nivel4/5, stores/processes, debts, patterns, flujo de puertas). Ley: frozenset VISTAS_CANONICAS + generadores en la MISMA enmienda (ADR-015(7)); biyección H01 16=16=16 exigible. Negativas RUTA_CANONICA_DRIFT demostradas. | 2 | aplicado | `106ca3d63f… → e21bb0199d…` |
| 391 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `e21bb0199d… → 1b044a4d50…` |
| 392 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `1b044a4d50… → 6129cb9f97…` |
| 393 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `6129cb9f97… → 76649aaa4c…` |
| 394 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `76649aaa4c… → f4f5c7af14…` |
| 395 | ABORT tgd_amend: UNIQUE constraint failed: criteria.code | 0 | abortado | `f4f5c7af14… → f4f5c7af14…` |
| 396 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `f4f5c7af14… → b024e16648…` |
| 397 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `b024e16648… → 30d6209f75…` |
| 398 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `30d6209f75… → 4dfb062c7e…` |
| 399 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `4dfb062c7e… → 0b5a95d1ce…` |
| 400 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `0b5a95d1ce… → 9cf1fc3df6…` |
| 401 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `9cf1fc3df6… → e44006645a…` |
| 402 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `e44006645a… → b93f04cc3e…` |
| 403 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `b93f04cc3e… → f7abe0db6d…` |
| 404 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `f7abe0db6d… → 4b93032a71…` |
| 405 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `4b93032a71… → 6d60361458…` |
| 406 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `6d60361458… → dec9f8d288…` |
| 407 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `dec9f8d288… → e726a7f777…` |
| 408 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `e726a7f777… → 2d3ad6b708…` |
| 409 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `2d3ad6b708… → 5231a77e62…` |
| 410 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `5231a77e62… → ce46616d81…` |
| 411 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `ce46616d81… → 52eefa6ffe…` |
| 412 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `52eefa6ffe… → 681c0b9197…` |
| 413 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `681c0b9197… → b7de3dd15a…` |
| 414 | F22-Q-V8 F3-0a: ADR-061 en el grafo de este taller (la ley de la tercera clase de linaje rige también aquí: sus entidades la citan). | 1 | aplicado | `b7de3dd15a… → 47b61ea426…` |
| 415 | F22-Q-V8 F3-0b: entidades del linaje V8 en el grafo de este taller (padre_v8_datos y motor_v8 como nodos del linaje de evolución). | 1 | aplicado | `47b61ea426… → c4f0d3940d…` |
| 416 | F22-Q-V8 F3-sync: CONTRACT_DRIFT medido en los dos módulos mutados (el del frozenset canónico y el generador de vistas; nombres en el bloque impacto, única zona permitida). Sincronización de contratos por la puerta con contract_sync en este mismo changeset; enmienda previa: ADR-064. | 1 | aplicado | `c4f0d3940d… → 653fc56c62…` |
| 417 | F22-Q-V8 F3: aristas para nodos de linaje huérfanos (H07): ADR-061→motor_v8 (afecta), ADR-061→padre_v8_datos (afecta), motor_v8→padre_t14_congelado (compara: delta). | 1 | aplicado | `653fc56c62… → 61ee7ff357…` |
| 418 | F22-Q-V8 F3-sello v0: ancla de 29 eslabón(es) de la escalera F3 ({pend[:6]}…) con la batería citada; sello auto-anclado (canónico F22-L, ADR-050 §3 nombrado). | 1 | aplicado | `61ee7ff357… → 2a6426748b…` |
| 419 | F22-Q-V8 F4: conectores activos. T-031/T-032: causa del sub-disparo medida — la tabla graph_derivations solo la escribe la absorción de dominios; ahora cada fase registra su derivación (esta: F4, nodos/aristas desde el índice). T-033: deliverables fila por paquete (los 4 de V7 + el que se sellará en F12 con OBS-1). T-035: cobertura de uso publicada (20/42 · 22 nunca usados). T-038: JEV/broker — decisión del Propietario DECLARADA como techo con ADR-065 (no se conectan por decisión propia del agente). | 3 | aplicado | `2a6426748b… → a1626c07d3…` |
| 420 | F22-Q-V8 F5: ADR-066 — las dos deudas de motor heredadas se cierran en el linaje de evolución: hash AST del árbitro (T-039: comentario no marca CONTRACT_DRIFT) y battery_proof ligado al estado (T-040: gsh == state_hash_before). Con criterios exigibles. | 2 | aplicado | `a1626c07d3… → b6a1a57b06…` |
| 421 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_amend.py excede límites: FILE_TOO_LARGE: 57394B > 57344B | 0 | abortado | `b6a1a57b06… → b6a1a57b06…` |
| 422 | F22-Q-V8 F5-sync: sincronización de contratos de los módulos mutados (el del hash AST y el enmendador con proof ligado). contract_sync en este mismo changeset; enmienda previa ADR-066. | 1 | aplicado | `b6a1a57b06… → 660651c913…` |
| 423 | F22-Q-V8 F5-sync: sincronización de contratos de los módulos mutados (el del hash AST y el enmendador con proof ligado). contract_sync en este mismo changeset; enmienda previa ADR-066. | 1 | aplicado | `660651c913… → c1af13fdaf…` |
| 424 | F22-Q-V8 F5-motor: hash AST del árbitro + battery_proof ligado al estado. Batería CONFORME citada; delta actualizado. | 2 | aplicado | `c1af13fdaf… → ffb9476423…` |
| 425 | ABORT tgd_amend: 'categoria' | 0 | abortado | `ffb9476423… → ffb9476423…` |
| 426 | ABORT tgd_amend: the JSON object must be str, bytes or bytearray, not dict | 0 | abortado | `ffb9476423… → ffb9476423…` |
| 427 | ABORT tgd_amend: 'id' | 0 | abortado | `ffb9476423… → ffb9476423…` |
| 428 | F22-Q-V8 F5-sello: PATTERN_DRIFT_STALE medido — 3 patrones citan el hash del módulo enmendador PREVIO a la enmienda T-040; se re-extraen con el hash vivo (ADR-027 §3 iii). Anclas de #420/#422/#423 con la batería F5 citada. | 2 | aplicado | `ffb9476423… → f65ff010da…` |
| 429 | F22-Q-V8 F5-fin: PATTERN_DRIFT_STALE del 4º patrón (EXPECTHASH-003) — re-extracción con el hash vivo del módulo enmendador (ADR-027 §3 iii) + revertir el microtest de la negativa F2 que quedó en el árbol (drift clandestino real, cazado por el gate: demostración viva). | 1 | aplicado | `f65ff010da… → 994d669b72…` |
| 430 | F22-Q-V8 F5-fin: PATTERN_DRIFT_STALE del 4º patrón (EXPECTHASH-003) — re-extracción con el hash vivo del módulo enmendador (ADR-027 §3 iii) + revertir el microtest de la negativa F2 que quedó en el árbol (drift clandestino real, cazado por el gate: demostración viva). | 1 | aplicado | `994d669b72… → 9e829711ae…` |
| 431 | F22-Q-V8 F4/F5 sello final: ancla de [429, 430] | 1 | aplicado | `9e829711ae… → be47f10c2c…` |
| 432 | F22-Q-V8 F5-fin: PATTERN_DRIFT_STALE del 4º patrón (EXPECTHASH-003) — re-extracción con el hash vivo del módulo enmendador (ADR-027 §3 iii) + revertir el microtest de la negativa F2 que quedó en el árbol (drift clandestino real, cazado por el gate: demostración viva). | 1 | aplicado | `be47f10c2c… → 546c4c59d6…` |
| 433 | F22-Q-V8 F4/F5 sello final: ancla de [432] | 1 | aplicado | `546c4c59d6… → 9e906b2cd6…` |
| 434 | F22-Q-V8 F4/F5 sello final: ancla de [431] | 1 | aplicado | `9e906b2cd6… → 7af5884c9a…` |
| 435 | F22-Q-V8 F4/F5 sello final: ancla de [433] | 1 | aplicado | `7af5884c9a… → 158daa1cf3…` |
| 436 | F22-Q-V8 F5-a2: ADVERSARIAL_DRIFT_CLANDESTINO medido — el microtest de la F11 difiere de su contrato firmado (c7d9840a… vs 066a667f…) heredado del linaje. Se declara el contrato vigente por la puerta con contract_sync (batería F5 citada como cubierta del estado del motor). | 1 | aplicado | `158daa1cf3… → dd71ef6b09…` |
| 437 | F22-Q-V8 F5-fin: PATTERN_DRIFT_STALE del 4º patrón (EXPECTHASH-003) — re-extracción con el hash vivo del módulo enmendador (ADR-027 §3 iii) + revertir el microtest de la negativa F2 que quedó en el árbol (drift clandestino real, cazado por el gate: demostración viva). | 1 | aplicado | `dd71ef6b09… → 1868952bb0…` |
| 438 | F22-Q-V8 F4/F5 sello final: ancla de [434, 436, 437] | 1 | aplicado | `1868952bb0… → 8ebd4a5d02…` |
| 439 | F22-Q-V8 F4/F5 sello final: ancla de [435] | 1 | aplicado | `8ebd4a5d02… → 5f489b37ac…` |
| 440 | F22-Q-V8 F4/F5 sello final: ancla de [438] | 1 | aplicado | `5f489b37ac… → 7ac70c177d…` |
| 441 | F22-Q-V8 F5-a2: ADVERSARIAL_DRIFT_CLANDESTINO medido — el microtest de la F11 difiere de su contrato firmado (c7d9840a… vs 066a667f…) heredado del linaje. Se declara el contrato vigente por la puerta con contract_sync (batería F5 citada como cubierta del estado del motor). | 1 | aplicado | `7ac70c177d… → 720e46db0e…` |
| 442 | F22-Q-V8 F5-fin: PATTERN_DRIFT_STALE del 4º patrón (EXPECTHASH-003) — re-extracción con el hash vivo del módulo enmendador (ADR-027 §3 iii) + revertir el microtest de la negativa F2 que quedó en el árbol (drift clandestino real, cazado por el gate: demostración viva). | 1 | aplicado | `720e46db0e… → aa21e0cff6…` |
| 443 | F22-Q-V8 F4/F5 sello final: ancla de [439, 441, 442] | 1 | aplicado | `aa21e0cff6… → 838342ddb3…` |
| 444 | F22-Q-V8 F4/F5 sello final: ancla de [440] | 1 | aplicado | `838342ddb3… → a7c4bb7dc5…` |
| 445 | F22-Q-V8 F4/F5 sello final: ancla de [443] | 1 | aplicado | `a7c4bb7dc5… → 8fac3410cc…` |
| 446 | F22-Q-V8 F5-a3: check adversarial alineado al hash AST (mismo mecanismo del contrato, ADR-066) | 1 | aplicado | `8fac3410cc… → cfde0cc048…` |
| 447 | F22-Q-V8 F5-a2: ADVERSARIAL_DRIFT_CLANDESTINO medido — el microtest de la F11 difiere de su contrato firmado (c7d9840a… vs 066a667f…) heredado del linaje. Se declara el contrato vigente por la puerta con contract_sync (batería F5 citada como cubierta del estado del motor). | 1 | aplicado | `cfde0cc048… → b1d0c5111e…` |
| 448 | F22-Q-V8 F5-fin: PATTERN_DRIFT_STALE del 4º patrón (EXPECTHASH-003) — re-extracción con el hash vivo del módulo enmendador (ADR-027 §3 iii) + revertir el microtest de la negativa F2 que quedó en el árbol (drift clandestino real, cazado por el gate: demostración viva). | 1 | aplicado | `b1d0c5111e… → a5a9244d1a…` |
| 449 | F22-Q-V8 F4/F5 sello final: ancla de [444, 446, 447, 448] | 1 | aplicado | `a5a9244d1a… → b3000ac8aa…` |
| 450 | F22-Q-V8 F4/F5 sello final: ancla de [445] | 1 | aplicado | `b3000ac8aa… → cb0044f113…` |
| 451 | F22-Q-V8 F4/F5 sello final: ancla de [449] | 1 | aplicado | `cb0044f113… → e22f79a93b…` |
| 452 | F22-Q-V8 F4/F5 convergencia: ancla de [450] | 1 | aplicado | `e22f79a93b… → 589ddece4a…` |
| 453 | F22-Q-V8 F11: la documentación es ley exigible. ADR-067 (los manuales viajan en el paquete y cada bloque de comando se ejecutó) con criterio; deliverables fila por zip (T-033); registro de la fase. | 3 | aplicado | `589ddece4a… → 79eaa420a5…` |
| 454 | ABORT tgd_amend: CHECK constraint failed: domain IN ('arquitectura','proceso','flujo de datos') | 0 | abortado | `79eaa420a5… → 79eaa420a5…` |
| 455 | ABORT tgd_amend: CHECK constraint failed: estado IN ('draft','accepted','superseded','retired') | 0 | abortado | `79eaa420a5… → 79eaa420a5…` |
| 456 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_view_progreso.py excede límites: HEADER_LINE_MISSING: sin línea de cabecera de conexiones | 0 | abortado | `79eaa420a5… → 79eaa420a5…` |
| 457 | F22-Q-V8.1 (Ejecutor): fundación de fase — enmienda de ley previa al código: ADR-068 frontera identidad/acceso (canon()/disco(): la identidad va a la BD siempre en POSIX, el acceso usa separador nativo; la clave primaria de contratos nace de la ruta relativa con separador del SO → en Windows inserta 43 + retira 43 = 86 defectos, GSH cambia sin cambiar código) con criterios CRIT-068-1/2/3; ADR-069 check 54 ANTI-HARDCODEO por AST (12 clases H1-H12 medidas en el código vivo: H1=1 ruta absoluta de la máquina de la IA en el módulo de diagnóstico, H3=3 flujos de clave con separador nativo en el escáner de contratos, H6=6 open() de texto sin encoding) con criterios CRIT-069-1..4; ADR-070 VISTA_PROGRESO de observación (vista nueva: función pura de la BD, re-deriva trayectoria/cobertura/ruido/automatización con ventana en toda métrica, se ejecuta en cada cierre y viaja en el paquete; resolución env→__file__→NO_VERIFICADO jamás ROJO por ruta de otro SO) con criterios CRIT-070-1..3. El contract_sync re-ancla el contrato del archivo nuevo de la vista (CONTRACT_DRIFT cazado por el gate al añadirlo — la ley funciona). task_upsert ancla T-V81-001..008 de V8.1. RI-8 intacto: la memoria consulta, nunca ejecuta. Sin SQL directo: solo la puerta del amend. | 7 | aplicado | `79eaa420a5… → 8eacf36c15…` |
| 458 | ABORT tgd_amend: TASK_CAMPOS_REQUERIDOS: id, fase y objetivo son obligatorios (la tarea se gobierna por contenido) | 0 | abortado | `8eacf36c15… → 8eacf36c15…` |
| 459 | F22-Q-V8.1 (Ejecutor): cierre de la fundación — ancla las tareas T-V81-001..005 al changeset #457 con evidencia verificable (TASKS_GOBERNANZA: 'completada' se demuestra, no se declara) y satisface GATE-PLAN (prueba de cierre de cada eslabón de la fase). Los hallazgos de evidencia ya están registrados en la sesión F1-SES-044 (Parte 0, T.11/T.12, batería test CS457, evidencia por tarea); esta spec ancla el eslabón de cierre. | 1 | aplicado | `8eacf36c15… → 0e0b6774b8…` |
| 460 | F22-Q-V8.1 (Ejecutor): cierre de fase — ancla la tarea de cierre al changeset #459 (GATE-PLAN: toda prueba de cierre es una tarea completada de la fase que ancla el eslabón). El changeset #457 queda anclado por T-V81-001..005 (spec 2f7de329…); este eslabón cierra el #459 con el razonamiento G0..G6 de F22QV81-CICLO7 y el veredicto CERTEZA-SIN-NULL. | 1 | aplicado | `0e0b6774b8… → 75a33152eb…` |
| 461 | F22-Q-V8.1 (Ejecutor): cierre — ancla las tareas que cierran los changesets 457/459/460 con la etiqueta de fase F22-Q-V8 exigida por el PATRON_FASE del gate (el regex trunca V8.1→V8; la tarea ancla con la fase derivada, no la literal). GATE-PLAN exige tarea de la MISMA fase derivada. | 1 | aplicado | `75a33152eb… → 2bdb261b2d…` |
| 462 | F22-Q-V8.1 (Ejecutor): cierre — ancla la tarea que cierra el changeset #461 (tareas de cierre 457/459/460 con la etiqueta de fase F22-Q-V8 exigida por el PATRON_FASE del gate). | 1 | aplicado | `2bdb261b2d… → 82fee5cde7…` |
| 463 | F22-Q-V8.1 (Ejecutor): cierre del eslabón final — ancla la tarea que cierra el changeset #462 (cierre del #461). El ciclo se cierra a sí mismo: cada cierre de eslabón queda anclado por la tarea del siguiente; el #462 es el último de esta fase de fundación. | 1 | aplicado | `82fee5cde7… → b189e82cc4…` |
| 464 | F22-Q-V8.1 (Ejecutor): cierre auto-anclado — la tarea de cierre ancla el changeset que ESTA MISMA spec crea (el patrón con el que V8 cerró su #453: la tarea vive en la TX que crea el eslabón). Con esto los eslabones 457..464 de la fundación quedan todos con prueba de cierre. | 1 | aplicado | `b189e82cc4… → 45eac6e2ab…` |
| 465 | F22-Q-V8.1 (Ejecutor): cierre del eslabón #463 — la tarea ancla el changeset #463 (cierre del #462) que quedó sin ancla porque su tarea hermana (#464) se auto-ancló al que ella misma creaba. Con este eslabón, todos los changesets 457..464 de la fundación quedan con prueba de cierre. | 1 | aplicado | `45eac6e2ab… → 1e2253f922…` |
| 466 | F22-Q-V8.1 (Ejecutor): cierre doble — (a) ancla el eslabón #465 rezagado, (b) auto-ancla el changeset que ESTA spec crea (patrón V8 #453: cerrado al nacer). Con esto los 81 eslabones de la fase quedan todos con prueba de cierre y el ciclo termina sin dejar rezagado. | 1 | aplicado | `1e2253f922… → f9a797f596…` |
| 467 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_validate.py excede límites: CONTRACT_FANOUT_EXCEEDED: 9 > 8 | 0 | abortado | `f9a797f596… → f9a797f596…` |
| 468 | F22-Q-V8.2 (Ejecutor): IMPLEMENTACIÓN de la ley ya aceptada (ADR-068/069/070 de V8.1) — la fase solo implementa, no crea enmiendas nuevas: (1) frontera canon()/disco() en el módulo común + la clave de contratos y la clave de vistas pasan por canon() (H3: en Windows inserta 43+43=86); (2) resolución del registro del hijo por env→__file__→raíz→NO_VERIFICADO (H1: la ruta de la máquina de desarrollo); (3) check 54 ANTI-HARDCODEO por AST con 12 clases medidas y 12 negativas armadas (batería f82 [CONFORME]) + whitelist declarada en el SSoT con motivo; (4) encoding utf-8 en los 6 open() de texto + newline en escritores; (5) veredicto=resultado por defecto en el diario (causa raíz de los null de V8.1); (6) placeholder de umbral formateado. La reubicación del observador a herramientas de auditoría y las 3 correcciones de medición van en la spec B de esta fase. | 4 | aplicado | `f9a797f596… → 28ab1bdc27…` |
| 469 | F22-Q-V8.2 (Ejecutor): cierre — ancla la tarea que cierra el changeset #468 (implementación: canon/disco + H1 + check 54 + H6). La fase del PATRON_FASE casa F22-Q-V8: la tarea ancla con esa etiqueta. | 1 | aplicado | `28ab1bdc27… → cc33037f21…` |
| 470 | F22-Q-V8.2 (Ejecutor): cierre — re-ancla el contrato del diario de auditoría tras el fix de causa raíz H-G (veredicto=resultado por defecto en el registro de hallazgos: la forma V8; la próxima sesión no producirá nulls) y ancla la tarea que cierra el changeset #469 (cierre del #468). El fix es del diario, no del core: entra por la puerta como contract_sync. | 2 | aplicado | `cc33037f21… → 026c2bc5dd…` |
| 471 | F22-Q-V8.2 (Ejecutor): cierre — ancla la tarea que cierra el changeset #469 (ancla del #468 que quedó rezagado cuando el #470 se auto-ancló por su propia tarea). Doble ancla: el rezagado + el que esta spec crea (patrón V8 #453, cerrado al nacer). | 1 | aplicado | `026c2bc5dd… → 8501286506…` |
| 472 | F22-Q-V8.2 (Ejecutor): tarea 4 del plan del auditor — reubicación del observador a las herramientas de auditoría (precedente #338/339, ancla ADR-053: el motor vuelve a 44 contratos, la vista de progreso vive fuera del core como el escáner de contexto y el sugeridor de patrones) + las 3 correcciones de medición de la auditoría H-C/H-D/H-E: ventana de trayectoria = la vía del gate (motivo + patrón de fase), tasa de ROJO del diario separada del ruido real (motivos duplicados + auto-anclajes), enum real de deudas (declarada/revisada, no 'abierta' que devolvía 0). La vista reubicada corre y su snapshot A==B determinista. Sin contract_sync: el motor NO cambia (solo se retira el contrato del archivo movido — event sourcing: la fila muere, la historia queda). | 2 | aplicado | `8501286506… → 0f74cf0851…` |
| 473 | F22-Q-V8.2 (Ejecutor): cierre final — (a) ancla el eslabón #471 rezagado, (b) auto-ancla el eslabón que esta spec crea. Con esto los eslabones 468-473 de V8.2 quedan todos con prueba de cierre y la fase termina VERDE 54/54. | 1 | aplicado | `0f74cf0851… → 636bb199c2…` |
| 474 | ABORT tgd_amend: CHECK constraint failed: severity IN ('bloqueante','advertencia') | 0 | abortado | `636bb199c2… → 636bb199c2…` |
| 475 | ABORT tgd_amend: FOREIGN KEY constraint failed | 0 | abortado | `636bb199c2… → 636bb199c2…` |
| 476 | F22-Q-V8.3 (Ejecutor): DE LA PORTABILIDAD PROBADA AL ECOSISTEMA QUE GUÍA. (1) Hito registrado: GSH idéntico Linux/Windows (636bb199…) — la frontera canon()/disco() resolvió la clase de los 86 contratos; PATRON_FASE ahora cuenta V8/V8.1/V8.2 por separado (N-5: la fusión daba 88). (2) HIJO-VERIFIED resuelto SIN env: el resolver sube desde __file__ por marcadores (ancestro con hijo_generado+LLAVES = paquete; 08_Hijo = taller) y lee el scoreboard legítimo del hijo (ok + fases.ataques 9/9) — jamás fabrica (T-005/T-006). (3) N-3: INTEGRIDAD-DECISION imprime UMBRAL_INTEGRIDAD=316 (el que ADR-050 declara). (4) N-4: OBS-1 rechaza sha256 placeholder (hex-64 real exigido) y los 3 deliverables re-registrados con sus sha256 reales. (5) N-6: la historia ENTRA a la ventana del check 54 y se cuenta como inventario exento (7 archivos; V8.2 daba 0 porque no la examinaba). (6) N-8: nid_mermaid() también en declaraciones de stores/procs — 0 nodos fantasma (nivel0: 4 declarados = 4 en aristas). (7) B-1 tgd_unificar_vistas.py (encoding strict, detección VISTAS_MOJIBAKE, exit 0/1/2) y B-2 tgd_cierre_sesion.py (C0..C7 con checkpoint reanudable, HALLAZGOS_NUEVOS y CANDIDATOS_V_NEXT) en 06_Herramientas_Auditor/ (precedente #338/339). Batería F83 [CONFORME]. | 3 | aplicado | `636bb199c2… → 260d380aba…` |
| 477 | F22-Q-V8.3 (Ejecutor): cierre — ancla la tarea que cierra el changeset #476 (implementación V8.3: hijo al lugar real del paquete, umbral 316, sha reales + anti-placeholder, fases separables, historia exenta contada, nid_mermaid completo, las dos funciones del ecosistema). Doble ancla: el eslabón #476 y el que esta spec crea. | 1 | aplicado | `260d380aba… → fd315fe5d9…` |
| 478 | F22-Q-V8.3 (Ejecutor): remediación N-5b — las tareas ancla de las fases V8.1/V8.2/V8.3 llevaban la fase fusionada 'F22-Q-V8' mientras el gate (PATRON_FASE con puntos desde esta fase) exige la fase EXACTA del changeset. Re-atribución fase_literal: cada tarea ancla pasa a la fase de su propio eslabón. La deuda histórica V5.2 (eslabones 343-369 sin ancla) queda DECLARADA como hallazgo T.11 de V8.3 (no amnistiada): su remedio requiere specs dedicadas por la fase del Propietario original. | 1 | aplicado | `fd315fe5d9… → d9acef1ad3…` |
| 479 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre fd315fe5d924… y el estado actual es d9acef1ad3b8… — re-redactar la enmienda | 0 | abortado | `d9acef1ad3… → d9acef1ad3…` |
| 480 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_amend.py excede límites: FILE_TOO_LARGE: 57572B > 57344B | 0 | abortado | `d9acef1ad3… → d9acef1ad3…` |
| 481 | F22-Q-V8.3: remediación N-5b (re-redactada sobre el estado vigente) — la op task_upsert ahora transiciona 'fase': 17 tareas ancla pasan de la fase fusionada 'F22-Q-V8' a la fase literal de su changeset (V8.1/V8.2/V8.3). El eslabón que esta spec crea se auto-ancla a la fase V8.3. | 2 | aplicado | `d9acef1ad3… → c8523bea66…` |
| 482 | ABORT tgd_amend: pattern_upsert: categoria 'cadena_estado' fuera de la taxonomía cerrada (ADR-018; la taxonomía solo crece por enmienda) | 0 | abortado | `c8523bea66… → c8523bea66…` |
| 483 | ABORT tgd_amend: 'ref_decision' | 0 | abortado | `c8523bea66… → c8523bea66…` |
| 484 | ABORT tgd_amend: the JSON object must be str, bytes or bytearray, not dict | 0 | abortado | `c8523bea66… → c8523bea66…` |
| 485 | ABORT tgd_amend: 'id' | 0 | abortado | `c8523bea66… → c8523bea66…` |
| 486 | F22-Q-V8.3: cierre final — (a) ancla el eslabón #481 (re-atribución N-5b: 17 tareas ancla a su fase literal; el regex con puntos del PATRON_FASE las exige así), (b) re-extrae los 3 patrones de forma (PAT-FORM-ABORT-002 · CHAIN-001 · DECRET-004) cuyo hash_codigo quedó STALE tras la mutación del amend (PATTERN_DRIFT_STALE, ADR-027 §3 iii), (c) auto-ancla el eslabón que esta spec crea. La deuda V5.2 (eslabones 343-369 sin ancla, sin Parte 0, sin T.11) queda DECLARADA en T.11 de V8.3 — su remedio es del Propietario original de esa fase (specs dedicadas), no amnistía. | 2 | aplicado | `c8523bea66… → 1319cc1879…` |
| 487 | F22-Q-V8.3: cierre — re-extracción de los 3 patrones de forma restantes (CHAIN/DECRET/EXPECTHASH) con el hash AST del módulo vivo (PATTERN_DRIFT_STALE, ADR-027 §3 iii) + ancla del eslabón #486. La deuda V5.2 queda declarada en T.11. | 2 | aplicado | `1319cc1879… → fd15993b9e…` |
| 488 | F22-Q-V8.3: remediación N-5b para la deuda V5.2 (declarada en F1-SES-057): las 26 tareas ancla de los eslabones V5.2 llevan fase fusionada 'F22-Q-V5'/'SIN-FASE'; se re-atribuyen a la fase literal de su changeset (F22-Q-V5.2). Mismo patrón aprobado por #481 (fase transicionable). El eslabón que esta spec crea se auto-ancla a V8.3. | 1 | aplicado | `fd15993b9e… → dba8b25e84…` |
| 489 | ABORT tgd_amend: CHECK constraint failed: domain IN ('arquitectura','proceso','flujo de datos') | 0 | abortado | `dba8b25e84… → dba8b25e84…` |
| 490 | F22-Q-V8.4 S2 T-030: .other/.log/.jsonl historia exenta como inventario (igual que 04_Evidencia) | 1 | aplicado | `dba8b25e84… → dba8b25e84…` |
| 491 | ABORT tgd_amend: CHECK constraint failed: domain IN ('arquitectura','proceso','flujo de datos') | 0 | abortado | `dba8b25e84… → dba8b25e84…` |
| 492 | ABORT tgd_amend: CHECK constraint failed: severity IN ('bloqueante','advertencia') | 0 | abortado | `dba8b25e84… → dba8b25e84…` |
| 493 | F22-Q-V8.4 S2 T-030: .other/.log/.jsonl historia exenta como inventario (igual que 04_Evidencia) | 1 | aplicado | `dba8b25e84… → dba8b25e84…` |
| 494 | ABORT tgd_amend: CHECK constraint failed: severity IN ('bloqueante','advertencia') | 0 | abortado | `dba8b25e84… → dba8b25e84…` |
| 495 | F22-Q-V8.4 S2: ley 9 etapas ADR-071 + 9 criterios fallables (batería LEY9 [CONFORME] 12/12) | 10 | aplicado | `dba8b25e84… → d815e88213…` |
| 496 | F22-Q-V8.4 S2 T-030: .other/.log/.jsonl historia exenta como inventario (igual que 04_Evidencia) | 1 | aplicado | `d815e88213… → d815e88213…` |
| 497 | F22-Q-V8.4: tareas de la fase ancladas a sus changesets (GATE-PLAN) | 1 | aplicado | `d815e88213… → d5b04b7d2a…` |
| 498 | ABORT tgd_amend: 'archivo' | 0 | abortado | `d5b04b7d2a… → d5b04b7d2a…` |
| 499 | F22-Q-V8.4 S2 Bloque E: catálogo de extractores stdlib declarado por capability_declare (json/md/csv) tras sandbox con positivas y negativas — estado probación | 2 | aplicado | `d5b04b7d2a… → e0be7ac72b…` |
| 500 | F22-Q-V8.4: anclaje de TODOS los eslabones de la fase (GATE-PLAN ii) | 1 | aplicado | `e0be7ac72b… → 34e1f74355…` |
| 501 | F22-Q-V8.4: ancla del changeset #500 al cierre (GATE-PLAN) | 1 | aplicado | `34e1f74355… → 614d1d9cd9…` |
| 502 | F22-Q-V8.4: ancla del changeset #500 al cierre (GATE-PLAN) | 1 | aplicado | `614d1d9cd9… → 614d1d9cd9…` |
| 503 | F22-Q-V8.4: ancla de los changesets del cierre (GATE-PLAN) | 1 | aplicado | `614d1d9cd9… → a9a52f537c…` |
| 504 | F22-Q-V8.4: ancla final de eslabones (GATE-PLAN) | 1 | aplicado | `a9a52f537c… → 9441260364…` |
| 505 | F22-Q-V8.4: ancla final de eslabones (GATE-PLAN) | 1 | aplicado | `9441260364… → 45529e5040…` |
| 506 | F22-Q-V8.4: ancla final de eslabones (GATE-PLAN) | 1 | aplicado | `45529e5040… → e6dcd4f84b…` |
| 507 | F22-Q-V8.4: ancla final de eslabones (GATE-PLAN) | 1 | aplicado | `e6dcd4f84b… → 7c03412e1d…` |
| 508 | F22-Q-V8.4: ancla final de eslabones (GATE-PLAN) | 1 | aplicado | `7c03412e1d… → a5abda076c…` |
| 509 | F22-Q-V8.4: cierre auto-anclado — ancla los eslabones [508] y el eslabón #509 que esta spec crea se auto-ancla (patrón V8 #453) | 1 | aplicado | `a5abda076c… → 9cac859b48…` |
| 510 | ABORT tgd_amend: GATE_TAREAS_FASE: tareas p1 de fases anteriores sin cerrar (F22QV84-T03 (F22-Q-V8.4)) — completarlas o saltarlas con declaración (F22-L, ADR-039) | 0 | abortado | `9cac859b48… → 9cac859b48…` |
| 511 | F22-Q-V8.5 r2 T-01b: cierre de F22QV84-T03 — capabilities stdlib json/md/csv contratadas en canary por #499 (251/251 + 3 negativas) + 4 checks de tarjeta nuevos anclados a ADR-072 | 4 | aplicado | `9cac859b48… → 0f4640a6c7…` |
| 512 | F22-Q-V8.5 r2 T-02/T-09: ancla AGENTS_NUCLEO_ANCLA (invariante con 9a prohibicion) en ssot_meta + tarjeta partida en 3 bloques + herramienta tgd_agents_card.py (genera/verifica) | 2 | aplicado | `0f4640a6c7… → 0e47c41989…` |
| 513 | F22-Q-V8.5 r2 T-10: retiro por event sourcing de los 6 residuos del panorama (spec_panorama*.json, battery_v5_panorama.log en kit_dominios/ y 08_Hijo) — ancla de motivo en el diario | 1 | aplicado | `0e47c41989… → 383c01ee33…` |
| 514 | F22-Q-V8.5 r2 T-11/T-12: MAPA_PROYECTO.json (clasificacion de raiz con check que lee cada load-bearing) + LEEME_V8_4.md e INFORME_V8_4.pdf en raiz — 0 sin clasificar | 1 | aplicado | `383c01ee33… → 91cdecf0a5…` |
| 515 | F22-Q-V8.5 r2 T-13: Parte 0 + T.11/T.12 de la fase en audit_findings + ancla de cierre del eslabon #511 + razonamiento G0-G6 del ciclo (CICLO-7-PUERTAS) | 1 | aplicado | `91cdecf0a5… → c6a0a64830…` |
| 516 | F22-Q-V8.5 r2 T-13b: ancla de cierre del eslabon #511 (cierre tardio de F22QV85R2-T01) — la puerta exigió el ancla tras el abort #510 leído como spec | 1 | aplicado | `c6a0a64830… → e732501b60…` |
| 517 | F22-Q-V8.5 r2 T-13c: renombrar la tarea F22QV85R2-T01 a la fase canonica F22-Q-V8.5 (la etiqueta -r2 creo una fase fantasma en la ventana CICLO-7) + ancla de cierre de #515 | 1 | aplicado | `e732501b60… → a2c3a47fa6…` |
| 518 | F22-Q-V8.5 r2 T-13d: anclas de cierre de #516 y #517 (cierre tardio de las specs de anclaje) — cierra el GATE-PLAN de la fase | 1 | aplicado | `a2c3a47fa6… → 30d94e33d4…` |
| 519 | F22-Q-V8.5 r2 T-13e: anclas de cierre de #516 y #517 — cierre auto-anclado (patron V8 #453): el eslabon #519 que esta spec crea se auto-ancla | 1 | aplicado | `30d94e33d4… → c585cabe9d…` |
| 520 | F22-Q-V8.5 r3: enmienda ADR-072 criterio C5 — la prueba de subida es recibo externo verificable (no campo del agente); sin recibo = NO_VERIFICADO jamas VERDE; campo subida autorreferencial = ROJO ENTREGA_AUTOCERTIFICADA (ADR-050 §3) | 2 | aplicado | `c585cabe9d… → 433c539163…` |
| 521 | F22-Q-V8.5 r3: re-ancla del bloque invariante (9a prohibicion corregida: entrega = recibo externo verificable; sin recibo = NO_VERIFICADO; campo del agente = ROJO AUTOCERTIFICADA) — la ley cambia solo por enmienda | 2 | aplicado | `433c539163… → c5e8ed8dfe…` |
| 522 | F22-Q-V8.5 r3: lote de remediacion H1-H9 — NEW-02 VERDE (evidencia/contratos), router sin crash, PATTERN_CONFORMANCE fail-closed, tarjeta veraz, journal fresco, criterios vacuos re-derivados | 5 | aplicado | `c5e8ed8dfe… → 8654308d91…` |
| 523 | F22-Q-V8.5 r3: registra la deuda PATTERN_SIN_FORMAS con condicion de cierre (sembrar operation_type en los 36 patrones; 750 unidades post-umbral) — ROJO honesto declarado | 2 | aplicado | `8654308d91… → 833f1bd323…` |
| 524 | ABORT tgd_amend: table criteria has 7 columns but 5 values were supplied | 0 | abortado | `833f1bd323… → 833f1bd323…` |
| 525 | F22-Q-V8.5 r3: C2 registro de capacidades (ADR-074) — capabilities + 6 junctions + CAP-01..05 + migracion v12 + techo 61440 + deuda de division | 9 | aplicado | `833f1bd323… → bfc240d02f…` |
| 526 | F22-Q-V8.5 r3: C2-D2 — reparacion D2 del cierre canonico: tgd_generate_views exige columnas explicitas de criteria (v12 agrego 2), manifest deja de morir por unpacking; contract_sync re-ancla el motor | 3 | aplicado | `bfc240d02f… → dd150b12e4…` |
| 527 | F22-Q-V8.5 r3: C2-G4 — verificacion de la vuelta: se registra la condicion pre-existente que bloquea el empaquetado (22 specs de la bateria sin bloque impacto) tras medir 73/95 con 0 regresiones | 2 | aplicado | `dd150b12e4… → 02dcbc4f86…` |
| 528 | F22-Q-V8.5 r3: ADV — check 60 ADV-POR-CHANGESET (prueba de bateria enlazada al estado del changeset, ventana declarada) + criterio CRIT-075-1 + cierre de DEUDA-ADVERSARIAL-COBERTURA | 7 | aplicado | `02dcbc4f86… → d7f14009c5…` |
| 529 | F22-Q-V8.5 r3: BAT-F — frescura del proof (log_sha256 + ventana temporal) y check 61 UTC-EXPLICITO; cierra DEUDA-PROOF-FRESCURA | 7 | aplicado | `d7f14009c5… → c76adde15c…` |
| 530 | Fase 8 · telemetría de consulta confirmada (ADR-019 §3): el agente consultó el Buscador con --pre y confirmó la consulta para la spec spec_borrador_batjson.json — 2 patrón(es) dentro del tope TOP_N, changeset previsto #531. El veredicto final lo fija el juez al cerrar el changeset real (RI-8: la memoria consulta, nunca ejecuta). | 2 | aplicado | `c76adde15c… → d13152fbe5…` |
| 531 | Fase 8 · telemetría de consulta confirmada (ADR-019 §3): el agente consultó el Buscador con --pre y confirmó la consulta para la spec spec_borrador_batjson.json — 2 patrón(es) dentro del tope TOP_N, changeset previsto #532. El veredicto final lo fija el juez al cerrar el changeset real (RI-8: la memoria consulta, nunca ejecuta). | 2 | aplicado | `d13152fbe5… → ab9067ad18…` |
| 532 | F22-Q-V8.5 r3: reparacion — ancla de los changesets de telemetria #530/#531 (GATE-PLAN) y deuda del op de memoria | 2 | aplicado | `ab9067ad18… → e4b7b86864…` |
| 533 | F22-Q-V8.5 r3: INSTRUMENTO — contrato maquina del validador (ADR-077) y constructor de spec gobernada (ADR-078); cierra el SIN-FASE de la consulta de memoria | 6 | aplicado | `e4b7b86864… → 67baacc550…` |
| 534 | F22-Q-V8.5 · telemetría de consulta confirmada (ADR-019 §3): el agente consultó el Buscador con --pre y confirmó la consulta para la spec spec_borrador_batjson.json — 2 patrón(es) dentro del tope TOP_N, changeset previsto #535. El veredicto final lo fija el juez al cerrar el changeset real (RI-8: la memoria consulta, nunca ejecuta). | 3 | aplicado | `67baacc550… → 3debae7ddb…` |
| 535 | F22-Q-V8.5 r3: LOTE-1 CS1 — O-E: el arbitro hereda fase y ancla por el constructor; deja de contaminar la poblacion de PATTERN | 5 | aplicado | `3debae7ddb… → f7575ab04b…` |
| 536 | F22-Q-V8.5 r3: LOTE-1 CS2 — fase_heredada retrocede hasta la fase del trabajo (regresion P31) y seed del contraejemplo de CRIT-079-1 | 3 | aplicado | `f7575ab04b… → c08c1eb55a…` |
| 537 | F22-Q-V8.5 r3: LOTE-1 CS3 — B1: conformidad condicional y referencia fechada #319; cierra PATTERN | 7 | aplicado | `c08c1eb55a… → 7e470f2137…` |
| 538 | F22-Q-V8.5 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 9cf05d82af5d… ≠ vivo 2d52c34105ed…) | 2 | aplicado | `7e470f2137… → 36edd309f9…` |
| 539 | F22-Q-V8.5 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 9cf05d82af5d… ≠ vivo 2d52c34105ed…) | 2 | aplicado | `36edd309f9… → 597b78907a…` |
| 540 | F22-Q-V8.5 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 9cf05d82af5d… ≠ vivo 2d52c34105ed…) | 2 | aplicado | `597b78907a… → 26dda725a0…` |
| 541 | F22-Q-V8.5 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `26dda725a0… → bf76ae90ce…` |
| 542 | F22-Q-V8.5 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `bf76ae90ce… → 1a1836d3bd…` |
| 543 | F22-Q-V8.5 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `1a1836d3bd… → e691f9affe…` |
| 544 | F22-Q-V8.5 r3: LOTE-2 CS1 — B5: detector citar-vs-cablear en NEW-E; C16/C17 a PARCIAL | 5 | aplicado | `e691f9affe… → 503d08924e…` |
| 545 | F22-Q-V8.5 r3: LOTE-2 CS3 — JEV config point (clave del entorno, modelo de decisiones) y C05 a PARCIAL | 5 | aplicado | `503d08924e… → 842cf3c2cf…` |
| 546 | ABORT tgd_amend: UNIQUE constraint failed: criteria.code | 0 | abortado | `842cf3c2cf… → 842cf3c2cf…` |
| 547 | F22-Q-V8.5 r3: DET — copia de fixture WAL-safe (sqlite backup) y guarda de GSH; criterio AISLAMIENTO-DEL-OBSERVADOR | 5 | aplicado | `842cf3c2cf… → f758273a94…` |
| 548 | F22-Q-V8.5 r3: FIX f15 — snapshot inline (identidad de copia) y reporte de familia con la sub-prueba nombrada | 5 | aplicado | `f758273a94… → 829001a90d…` |
| 549 | F22-Q-V8.5 r3: CAP-05 por efecto, anti-amnistia y profundidad; cierra el unico ROJO del gate | 5 | aplicado | `829001a90d… → f5046ad50a…` |
| 550 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_battery.py excede límites: FILE_TOO_LARGE(exports): 35 > 34 | 0 | abortado | `f5046ad50a… → f5046ad50a…` |
| 551 | F22-Q-V8.5 r3: guarda de base pristina anclada por la cadena (snapshot unico, recalculado en subproceso, 3 lados) y SSOT_META_STALE EJECUTADO | 5 | aplicado | `f5046ad50a… → c3aa36e4af…` |
| 552 | F22-Q-V8.5 r3: seed del contraejemplo de CRIT-087-1 (insertado por #551) — CAP-05 por efecto | 2 | aplicado | `c3aa36e4af… → caf9ac5a79…` |
| 553 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre 000000000000… y el estado actual es caf9ac5a798c… — re-redactar la enmienda | 0 | abortado | `caf9ac5a79… → caf9ac5a79…` |
| 554 | F22-Q-V8.5 · O1/O2: manifiesto verificar/publicar + medicion fuera del set estable | 6 | aplicado | `caf9ac5a79… → c1c85c2e12…` |
| 555 | F22-Q-V8.5 · O1/O2: cierre GATE-PLAN del #554 (tarea anclada) — DB-only | 2 | aplicado | `c1c85c2e12… → bd506417ab…` |
| 556 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre 000000000000… y el estado actual es bd506417ab41… — re-redactar la enmienda | 0 | abortado | `bd506417ab… → bd506417ab…` |
| 557 | F22-Q-V8.5 · O6: impacto P26 + portabilidad D5 + registros O7 | 7 | aplicado | `bd506417ab… → 72b2ac6a72…` |
| 558 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre 000000000000… y el estado actual es 72b2ac6a722f… — re-redactar la enmienda | 0 | abortado | `72b2ac6a72… → 72b2ac6a72…` |
| 559 | F22-Q-V8.5 · O10A: P23.12/P24.8 impacto+proof y mutacion AST | 5 | aplicado | `72b2ac6a72… → 5e5c8c3f83…` |
| 560 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre 000000000000… y el estado actual es 5e5c8c3f83af… — re-redactar la enmienda | 0 | abortado | `5e5c8c3f83… → 5e5c8c3f83…` |
| 561 | F22-Q-V8.5 · O10B: P24.9 impacto+proof | 5 | aplicado | `5e5c8c3f83… → a85f886574…` |
| 562 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre 000000000000… y el estado actual es a85f8865743e… — re-redactar la enmienda | 0 | abortado | `a85f886574… → a85f886574…` |
| 563 | F22-Q-V8.5 · O2: C.canon en op_capability_retire | 5 | aplicado | `a85f886574… → a306c1cf18…` |
| 564 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre 000000000000… y el estado actual es a306c1cf1880… — re-redactar la enmienda | 0 | abortado | `a306c1cf18… → a306c1cf18…` |
| 565 | F22-Q-V8.5 · O3: cobertura 54 (H3 borrado + H9 sha256sum) | 4 | aplicado | `a306c1cf18… → 223a2d15ca…` |
| 566 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre 000000000000… y el estado actual es 223a2d15caac… — re-redactar la enmienda | 0 | abortado | `223a2d15ca… → 223a2d15ca…` |
| 567 | F22-Q-V8.5 · O1: fixture tgd_battery_f8 reporta el codigo de cada ROJO | 3 | aplicado | `223a2d15ca… → a12b6c0120…` |
| 568 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre 000000000000… y el estado actual es a12b6c0120eb… — re-redactar la enmienda | 0 | abortado | `a12b6c0120… → a12b6c0120…` |
| 569 | F22-Q-V8.5 · O1: fixture tgd_battery_f10 reporta el codigo de cada ROJO | 4 | aplicado | `a12b6c0120… → 335367cb2a…` |
| 570 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre 000000000000… y el estado actual es 335367cb2ace… — re-redactar la enmienda | 0 | abortado | `335367cb2a… → 335367cb2a…` |
| 571 | F22-Q-V8.5 · O1: fixture tgd_battery_f11b reporta el codigo de cada ROJO | 2 | aplicado | `335367cb2a… → f7469b0b87…` |
| 572 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre 000000000000… y el estado actual es f7469b0b873e… — re-redactar la enmienda | 0 | abortado | `f7469b0b87… → f7469b0b87…` |
| 573 | F22-Q-V8.5 · O1: fixture tgd_battery_f11d reporta el codigo de cada ROJO | 2 | aplicado | `f7469b0b87… → 3c2389f92e…` |
| 574 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre 000000000000… y el estado actual es 3c2389f92e3b… — re-redactar la enmienda | 0 | abortado | `3c2389f92e… → 3c2389f92e…` |
| 575 | F22-Q-V8.5 · A: OBS-1 sha real del entregable en f11d | 5 | aplicado | `3c2389f92e… → b6810c9b69…` |
| 576 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre 000000000000… y el estado actual es b6810c9b690b… — re-redactar la enmienda | 0 | abortado | `b6810c9b69… → b6810c9b69…` |
| 577 | F22-Q-V8.5 · PASO 2 (R1): anclar las 3 deudas de clase | 5 | aplicado | `b6810c9b69… → a88f319fdb…` |
| 578 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre 000000000000… y el estado actual es a88f319fdbf2… — re-redactar la enmienda | 0 | abortado | `a88f319fdb… → a88f319fdb…` |
| 579 | F22-Q-V8.5 · P1: cuatro fixtures con ciclo completo y proof real del lote | 6 | aplicado | `a88f319fdb… → 09ce3e2fda…` |
| 580 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre 000000000000… y el estado actual es 09ce3e2fda1b… — re-redactar la enmienda | 0 | abortado | `09ce3e2fda… → 09ce3e2fda…` |
| 581 | F22-Q-V8.5 · O-2: f11d importa _py + contract_sync | 5 | aplicado | `09ce3e2fda… → d5a24493fe…` |
| 582 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre 000000000000… y el estado actual es d5a24493fe94… — re-redactar la enmienda | 0 | abortado | `d5a24493fe… → d5a24493fe…` |
| 583 | F22-Q-V8.5 · P1-C: encoding-aware en [CONFORME] + log UTF-16 #581 | 6 | aplicado | `d5a24493fe… → ac92315af2…` |
| 584 | F22-Q-V8.5 · P1-C bis: anclar #583 (id 582 consumido por el rollback de prueba) | 2 | aplicado | `ac92315af2… → f9ee24ab96…` |
| 585 | F22-Q-V8.5 · P1-D: f11b importa _py (P25.23) + contract_sync | 5 | aplicado | `f9ee24ab96… → db9008f5c0…` |
| 586 | F22-Q-V8.5 · P1-D bis: P24.7 ancla el changeset real + contract_sync | 5 | aplicado | `db9008f5c0… → c02e722184…` |
| 587 | F22-Q-V8.5 · O3: mapa de dirección — correcciones de registro del lote 1 | 10 | aplicado | `c02e722184… → 52c881a63b…` |
| 588 | F22-Q-V8.5 · O3: cierre de CONSTRUCTOR-NID-ABORTO (13 tareas re-ancladas) | 6 | aplicado | `52c881a63b… → 0414e71e4f…` |
| 589 | F22-Q-V8.5 · O1/O2: mapa B — piezas invisibles y techo del gate | 5 | aplicado | `0414e71e4f… → 3798c5b000…` |
| 590 | F22-Q-V8.5 · O1: impacto de motor por AST (ast_sha256) | 5 | aplicado | `3798c5b000… → 02e164cfb7…` |
| 591 | F22-Q-V8.5 · O2/O3: registro F16 y techo honesto | 6 | aplicado | `02e164cfb7… → c2d1508865…` |
| 592 | F22-Q-V8.5 · #592: cierre drift de impacto + nombre de log reutilizado | 3 | aplicado | `c2d1508865… → df9368661a…` |
| 593 | F22-Q-V8.5 · O2: debt_update con plazo validado + 11 plazos | 18 | aplicado | `df9368661a… → 20b4e76d59…` |
| 594 | F22-Q-V8.5 · O3: guard de nombre de log de proof | 5 | aplicado | `20b4e76d59… → 7f53e02e2d…` |
| 595 | F22-Q-V8.5 · O4: P25.28 aviso no bloqueante + deuda de clase | 7 | aplicado | `7f53e02e2d… → 9a518018b7…` |
| 596 | F22-Q-V8.5 · O3-bis: fixtures con proof unico + contract_sync | 5 | aplicado | `9a518018b7… → 8eac851500…` |
| 597 | F22-Q-V8.5 · O3-bis-2: P23.12 con proof unico + contract_sync | 5 | aplicado | `8eac851500… → cbc83b5122…` |
| 598 | F22-Q-V8.5 · O2/O3: cierres formales y denominador honesto | 7 | aplicado | `cbc83b5122… → e1278496a2…` |
| 599 | F22-Q-V8.5 · B: registro de verificaciones en la puerta | 6 | aplicado | `e1278496a2… → 26d89d43e6…` |
| 600 | ABORT tgd_amend: FOREIGN KEY constraint failed | 0 | abortado | `26d89d43e6… → 26d89d43e6…` |
| 601 | ABORT tgd_amend: FOREIGN KEY constraint failed | 0 | abortado | `26d89d43e6… → 26d89d43e6…` |
| 602 | ABORT tgd_amend: FOREIGN KEY constraint failed | 0 | abortado | `26d89d43e6… → 26d89d43e6…` |
| 603 | F22-Q-V8.5 · C/E: C11 COMPLETA y CAP-02 con poblacion + cierres | 12 | aplicado | `26d89d43e6… → 3e2e40da57…` |
| 604 | F22-Q-V8.5 · E: cierre de VERIF-REG-AUSENTE (registro + guard) | 2 | aplicado | `3e2e40da57… → 489a2932f0…` |
| 605 | F22-Q-V8.5 · O2/O3/O4: C12 COMPLETA + 17 criterios + techo 18/61 | 6 | aplicado | `489a2932f0… → 77d20e5541…` |
| 606 | F22-Q-V8.5 · O5: cierre HIJO-CHECK-RUTA-EVAL (hijo 53/53) | 2 | aplicado | `77d20e5541… → 40eae20e86…` |
| 607 | F22-Q-V8.5 · O1/O2/O5: F20-H1 por manifiesto, SIN-CUOTAS y PROOF-UTF16 | 7 | aplicado | `40eae20e86… → 72742c4cda…` |
| 608 | F22-Q-V8.5 · O1-1: AUDIT-LOGPATH por basename+sha (7/8) | 7 | aplicado | `72742c4cda… → 674e007335…` |
| 609 | F22-Q-V8.5 · O1: auditoria 7/7 (resolver estado/ + 3 deudas de hash) | 7 | aplicado | `674e007335… → 2afb0655e8…` |
| 610 | F22-Q-V8.5 · O1/O2/O3: puente cacheado+pid, contadores derivados y H18 | 9 | aplicado | `2afb0655e8… → 8700063da5…` |
| 611 | ABORT tgd_amend: CHECK constraint failed: domain IN ('arquitectura','proceso','flujo de datos') | 0 | abortado | `8700063da5… → 8700063da5…` |
| 612 | F22-Q-V8.5 · T10/T12: C03 y C19 COMPLETA con denominador; C09 duplicada | 4 | aplicado | `8700063da5… → fd3512d50e…` |
| 613 | F22-Q-V8.5 · T3: H9 por propiedad AST (no lista) + ps aux con guarda | 5 | aplicado | `fd3512d50e… → babc023f2d…` |
| 614 | F22-Q-V8.5 · CAP-05: CRIT-034-3 EJECUTADO (cierra rojo de #613) | 3 | aplicado | `babc023f2d… → 01c36c0173…` |
| 615 | F22-Q-V8.5 · H07: ADR-123 deriva de ADR-122 (arista de grafo) | 2 | aplicado | `01c36c0173… → d694db2cab…` |
| 616 | F22-Q-V8.5 · T20: techo declarado A13-N06 (6 artefactos / 7 hallazgos) | 6 | aplicado | `d694db2cab… → a60a1f8762…` |
| 617 | F22-Q-V8.5 · C0: runner de ciclo F0-F6 y contexto persistido | 5 | aplicado | `a60a1f8762… → b910eff4ad…` |
| 618 | F22-Q-V8.5 · A2-A6: 5 criterios del pool ejecutados (A1 defecto medido) | 4 | aplicado | `b910eff4ad… → f90ced2f3f…` |
| 619 | F22-Q-V8.5 · H07: ADR-126 deriva de ADR-125 (arista de grafo) | 2 | aplicado | `f90ced2f3f… → c150824ed3…` |
| 620 | F22-Q-V8.5 · Clase 13: arista derivada en decision_upsert | 6 | aplicado | `c150824ed3… → 79fbd37a6a…` |
| 621 | F22-Q-V8.5 · D1/D2: trabajo medido y P25.28 como asercion | 7 | aplicado | `79fbd37a6a… → 48476b0d5c…` |
| 622 | F22-Q-V8.5 · D3/D4: C04 COMPLETA 1/1 + 14 destinos del pool | 4 | aplicado | `48476b0d5c… → 10f11e8108…` |
| 623 | F22-Q-V8.5 · Fix P25.2: medir() con spec no-dict | 6 | aplicado | `10f11e8108… → fce7b70da6…` |
| 624 | F22-Q-V8.5 · B3: deuda AUDIT-LOGREF-183 (168 archivo / 15 prosa) | 2 | aplicado | `fce7b70da6… → dfb2e5bcc2…` |
| 625 | F22-Q-V8.5 · C05: guard JEV + eje de criterios (2 criterios) | 4 | aplicado | `dfb2e5bcc2… → b9b37cc8eb…` |
| 626 | F22-Q-V8.5 · C05 COMPLETA 9/9: CRIT-065-1 re-cotejado | 4 | aplicado | `b9b37cc8eb… → dad555caea…` |
| 627 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_validate.py excede límites: CONTRACT_FANOUT_EXCEEDED: 9 > 8 | 0 | abortado | `dad555caea… → dad555caea…` |
| 628 | F22-Q-V8.5 · B4: check 62 PANEL-SSOT + fanout 9 acotado | 7 | aplicado | `dad555caea… → d5ac77abd3…` |
| 629 | F22-Q-V8.5 · C05 reparada: seed COMPLETA 9/9 y estados vigentes | 5 | aplicado | `d5ac77abd3… → 052b665f44…` |
| 630 | F22-Q-V8.5 · F16-HELP-PATTERN P33 (5/5) y gaps medidos | 6 | aplicado | `052b665f44… → 3d4b03754e…` |
| 631 | F22-Q-V8.5 · Guard CAPACITY_DOWNGRADE_SIN_ADR + C05 restaurada | 6 | aplicado | `3d4b03754e… → 4ae7b7fa7a…` |
| 632 | F22-Q-V8.5 · F16-ARBITER P34 (6/6) y deuda de encoding | 7 | aplicado | `4ae7b7fa7a… → b95b2d35fe…` |
| 633 | F22-Q-V8.5 · C08 primer lote: ast_sha256 + autorizador (seed criteria-only) | 5 | aplicado | `b95b2d35fe… → 0313b51aa2…` |
| 634 | F22-Q-V8.5 · C08: firma HMAC + sello application_id | 5 | aplicado | `0313b51aa2… → deefc52308…` |
| 635 | F22-Q-V8.5 · C08: VIEW_PUBLICATION_BIJECTION (archivo ajeno) | 5 | aplicado | `deefc52308… → 4d539a183d…` |
| 636 | F22-Q-V8.5 · Faro compuesto + loop del runner | 6 | aplicado | `4d539a183d… → bbf86b632f…` |
| 637 | F22-Q-V8.5 · B3: suplemento de trazabilidad + techo de evidencia | 7 | aplicado | `bbf86b632f… → 0e9bec089f…` |
| 638 | F22-Q-V8.5 · Faro: base del juez 18/43 -> 43/61 | 6 | aplicado | `0e9bec089f… → a01251b175…` |
| 639 | F22-Q-V8.5 · C16 5/5: núcleo limpio v17 + SKILL onboarding | 6 | aplicado | `a01251b175… → 25cb842707…` |
| 640 | F22-Q-V8.5 · C08: vista no publicada + esquema monótono | 4 | aplicado | `25cb842707… → 310be316eb…` |
| 641 | F22-Q-V8.5 · C01 2/2: cadena de relevo y no re-ejecución | 4 | aplicado | `310be316eb… → 6e81ba76e9…` |
| 642 | F22-Q-V8.5 · C08: META/DIARIO/VIEWS ancla rota | 4 | aplicado | `6e81ba76e9… → e0ed0eacac…` |
| 643 | F23-Q-T1 · C02 5/5: validacion multi-elemento por tarea atomica | 5 | aplicado | `e0ed0eacac… → e7d69cb04e…` |
| 644 | ABORT tgd_amend: CHECK constraint failed: domain IN ('arquitectura','proceso','flujo de datos') | 0 | abortado | `e7d69cb04e… → e7d69cb04e…` |
| 645 | F22-Q-V8.5 · instrumento: PATRON_FASE deriva fases F##-Q-* | 4 | aplicado | `e7d69cb04e… → 7a834219fc…` |
| 646 | F22-Q-V8.5 · cierre ciclo 23: test #645 enlazado y regeneracion | 3 | aplicado | `7a834219fc… → c551a79c78…` |
| 647 | F22-Q-V8.5 · C08 14/29: token, inventario y publicacion | 4 | aplicado | `c551a79c78… → 2bbdddc4a4…` |
| 648 | ABORT tgd_amend: CHECK constraint failed: estado IN ('declarada','revisada','cerrada') | 0 | abortado | `2bbdddc4a4… → 2bbdddc4a4…` |
| 649 | F22-Q-V8.5 · N/N: capacidad COMPLETA exige cobertura total | 5 | aplicado | `2bbdddc4a4… → a25b931ae8…` |
| 650 | F22-Q-V8.5 · C07 10/10: motor de seleccion de tests | 5 | aplicado | `a25b931ae8… → d74d1641ac…` |
| 651 | F22-Q-V8.5 · C03 12/12: guardas del acta de roles | 6 | aplicado | `d74d1641ac… → 3c713618fc…` |
| 652 | F22-Q-V8.5 · C10 4/4: H07 + OBS-2 + deuda de impactos | 6 | aplicado | `3c713618fc… → ac5551dd1b…` |
| 653 | F22-Q-V8.5 · C12 5/5: techos declarados (F11_ops y recibo externo) | 6 | aplicado | `ac5551dd1b… → c7198c9441…` |
| 654 | F22-Q-V8.5 · C19 17/18: memoria y SIN_AMNISTIAS; MT-CONTEXTO pendiente | 5 | aplicado | `c7198c9441… → bb75651b32…` |
| 655 | F22-Q-V8.5 · Panorama de calidad y deuda del microtest onboardeado | 5 | aplicado | `bb75651b32… → 849c2f2a68…` |
| 656 | F22-Q-V8.5 · C22 13/13: 8 adversariales + 5 F13 | 5 | aplicado | `849c2f2a68… → 8edbae0bcb…` |
| 657 | F22-Q-V9 · #657: cierres inmutables ligados a su changeset (HISTORIA-CIERRE-655) | 3 | aplicado | `8edbae0bcb… → fbf7e4d6c0…` |
| 658 | F22-Q-V9 · #658: cierre de los rojos del #657 (H4/H07/GATE-PLAN/ADV) | 4 | aplicado | `fbf7e4d6c0… → 86e6c12709…` |
| 659 | F22-Q-V9 · #659: A1 — el umbral impreso deriva de la ley (316) | 4 | aplicado | `86e6c12709… → d8d4e6d5fd…` |
| 660 | F22-Q-V9 · #660: H07 ADR-162 con arista y H01 vistas vigentes | 2 | aplicado | `d8d4e6d5fd… → 79cef1e211…` |
| 661 | F22-Q-V9 · #661: MT-CONTEXTO-HONESTO — staging íntegro del paquete | 6 | aplicado | `79cef1e211… → e953aed51a…` |
| 662 | F22-Q-V9 · #662: C08/C11 4 criterios con negativa real (leyes 160/285) | 4 | aplicado | `e953aed51a… → bf5d04c5db…` |
| 663 | F22-Q-V9 · #663: C11 4 criterios con mutación real (leyes 164/285) | 4 | aplicado | `bf5d04c5db… → acc191583b…` |
| 664 | F22-Q-V9 · #664: C14 7/7 (6 ataques + techo N1); N/N 14/23 | 4 | aplicado | `acc191583b… → 104922b71f…` |
| 665 | F22-Q-V9 · #665: faro función/autonomía/N6 y casas (instrumento) | 3 | aplicado | `104922b71f… → d64a7486f8…` |
| 666 | F22-Q-V9 · #666: H07 ADR-167 con arista y task de cierre | 2 | aplicado | `d64a7486f8… → 7d0ce5f9be…` |
| 667 | F22-Q-V9 · #667: F1 al runner; autonomía 2/7 -> 3/7 | 3 | aplicado | `7d0ce5f9be… → 67b3a876d6…` |
| 668 | F22-Q-V9 · #668: H07 ADR-168 con arista y task de cierre | 2 | aplicado | `67b3a876d6… → 6c978e59c6…` |
| 669 | F22-Q-V9 · #669: F5 al runner; autonomía 3/7 -> 4/7 | 3 | aplicado | `6c978e59c6… → 3bb2581ddf…` |
| 670 | F22-Q-V9 · #670: H07 ADR-169 con arista y task de cierre | 2 | aplicado | `3bb2581ddf… → 9b7975db9d…` |
| 671 | F22-Q-V9 · #671: F2 runner + AGENTS 4 + guard H07 | 5 | aplicado | `9b7975db9d… → de106a6702…` |
| 672 | F22-Q-V9 · #672: traspaso de código F2/guard + contract_sync | 2 | aplicado | `de106a6702… → 1033d278f5…` |
| 673 | F22-Q-V9 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 14bff652caca… ≠ vivo 41aa4b8c2291…) | 2 | aplicado | `1033d278f5… → 7235f2bac3…` |
| 674 | F22-Q-V9 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 14bff652caca… ≠ vivo 41aa4b8c2291…) | 2 | aplicado | `7235f2bac3… → 558ae0b582…` |
| 675 | F22-Q-V9 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 14bff652caca… ≠ vivo 41aa4b8c2291…) | 2 | aplicado | `558ae0b582… → fc346e1404…` |
| 676 | F22-Q-V9 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `fc346e1404… → 54e8f09c9f…` |
| 677 | F22-Q-V9 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `54e8f09c9f… → 09c3457414…` |
| 678 | F22-Q-V9 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `09c3457414… → 3a38c8cbde…` |
| 679 | F22-Q-V9 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante ['battery_proof', 'contract_sync', 'expect_hash', 'impacto', 'motivo', 'operations', 'spec_version'] (propuesta #19, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3a38c8cbde… → 5aee90887a…` |
| 680 | F22-Q-V9 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante ['expect_hash', 'motivo', 'operations', 'spec_version'] (propuesta #20, validada contra el código local — changeset por la puerta) | 2 | aplicado | `5aee90887a… → ac5e9fd8c5…` |
| 681 | F22-Q-V9 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante ['expect_hash', 'motivo', 'operations', 'spec_version'] (propuesta #21, validada contra el código local — changeset por la puerta) | 2 | aplicado | `ac5e9fd8c5… → 1129d44641…` |
| 682 | F22-Q-V9 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante ['expect_hash', 'motivo', 'operations', 'spec_version'] (propuesta #22, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1129d44641… → f2419b49a5…` |
| 683 | F22-Q-V9 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante ['expect_hash', 'motivo', 'operations', 'spec_version'] (propuesta #23, validada contra el código local — changeset por la puerta) | 2 | aplicado | `f2419b49a5… → 8dcfda60b1…` |
| 684 | F22-Q-V9 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante ['expect_hash', 'motivo', 'operations', 'spec_version'] (propuesta #24, validada contra el código local — changeset por la puerta) | 2 | aplicado | `8dcfda60b1… → e45dbb2101…` |
| 685 | F22-Q-V9 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #25, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e45dbb2101… → 8fc33c8fc5…` |
| 686 | F22-Q-V9 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #26, validada contra el código local — changeset por la puerta) | 2 | aplicado | `8fc33c8fc5… → 356e523bc6…` |
| 687 | F22-Q-V9 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #27, validada contra el código local — changeset por la puerta) | 2 | aplicado | `356e523bc6… → fc929fa141…` |
| 688 | F22-Q-V9 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #28, validada contra el código local — changeset por la puerta) | 2 | aplicado | `fc929fa141… → 0ab0f26bc0…` |
| 689 | F22-Q-V9 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #29, validada contra el código local — changeset por la puerta) | 2 | aplicado | `0ab0f26bc0… → a1408c7244…` |
| 690 | F22-Q-V9 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #30, validada contra el código local — changeset por la puerta) | 2 | aplicado | `a1408c7244… → 6acb3eab54…` |
| 691 | F22-Q-V9 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #31, validada contra el código local — changeset por la puerta) | 2 | aplicado | `6acb3eab54… → fe2c3be7a7…` |
| 692 | F22-Q-V9 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #32, validada contra el código local — changeset por la puerta) | 2 | aplicado | `fe2c3be7a7… → 69df96faf0…` |
| 693 | F22-Q-V9 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #33, validada contra el código local — changeset por la puerta) | 2 | aplicado | `69df96faf0… → d42f56b5da…` |
| 694 | F22-Q-V9 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #34, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d42f56b5da… → 1a063da9e7…` |
| 695 | F22-Q-V9 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #35, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1a063da9e7… → 3cd2aeeb74…` |
| 696 | F22-Q-V9 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #36, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3cd2aeeb74… → 368887ac95…` |
| 697 | F22-Q-V9 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #37, validada contra el código local — changeset por la puerta) | 2 | aplicado | `368887ac95… → 688d6244a2…` |
| 698 | F22-Q-V9 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #38, validada contra el código local — changeset por la puerta) | 2 | aplicado | `688d6244a2… → 901c3114ef…` |
| 699 | F22-Q-V9 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #39, validada contra el código local — changeset por la puerta) | 2 | aplicado | `901c3114ef… → d903cca3db…` |
| 700 | F22-Q-V9 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #40, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d903cca3db… → 2cd0639d3a…` |
| 701 | F22-Q-V9 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #41, validada contra el código local — changeset por la puerta) | 2 | aplicado | `2cd0639d3a… → cde850e8a7…` |
| 702 | F22-Q-V9 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #42, validada contra el código local — changeset por la puerta) | 2 | aplicado | `cde850e8a7… → 29d6daf91b…` |
| 703 | F22-Q-V9 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #43, validada contra el código local — changeset por la puerta) | 2 | aplicado | `29d6daf91b… → b353961d25…` |
| 704 | F22-Q-V9 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #44, validada contra el código local — changeset por la puerta) | 2 | aplicado | `b353961d25… → e16d0d0dfe…` |
| 705 | F22-Q-V9 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #45, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e16d0d0dfe… → 76c638382b…` |
| 706 | F22-Q-V9 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #46, validada contra el código local — changeset por la puerta) | 2 | aplicado | `76c638382b… → efd5b91a05…` |
| 707 | F22-Q-V9 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #47, validada contra el código local — changeset por la puerta) | 2 | aplicado | `efd5b91a05… → 7f7b270313…` |
| 708 | F22-Q-V9 · #708: ventana PATTERN_FORMAS_DESDE=#599 (verif_paso) | 2 | aplicado | `7f7b270313… → 53bf284ad6…` |
| 709 | F22-Q-V9 · #709: ventana de formas re-anclada (era verif_paso) | 2 | aplicado | `53bf284ad6… → db07cb041d…` |
| 710 | F22-Q-V9 · #710: PAT-FORM con verif_paso opcional (test/battery) | 2 | aplicado | `db07cb041d… → caab94a0e6…` |
| 711 | F22-Q-V9 · #711: baseline N0 + C11 6/6 (cobertura declarativa) | 7 | aplicado | `caab94a0e6… → 570ee57130…` |
| 712 | F22-Q-V9 · #712: C15 12/12 + corrección de texto C11 + enmienda baseline | 6 | aplicado | `570ee57130… → 861485bdf0…` |
| 713 | F22-Q-V9 · #713: funcion C06 + frente juez + sello/step derivados | 7 | aplicado | `861485bdf0… → cbcfc2bfc7…` |
| 714 | F22-Q-V9 · #714: C08 6/6 + juez 50/62 | 6 | aplicado | `cbcfc2bfc7… → 24a993966b…` |
| 715 | F22-Q-V9 · #715: F3 al runner (6/7) + enmienda N0 | 6 | aplicado | `24a993966b… → 4b6032743d…` |
| 716 | F22-Q-V9 · #716: F4 al runner (7/7) + enmienda N0 | 6 | aplicado | `4b6032743d… → b649be1c83…` |
| 717 | F22-Q-V9 · #717: C08 5 ejecutados + 1 techo medido | 6 | aplicado | `b649be1c83… → c7356e1501…` |
| 718 | F22-Q-V9 · #718: LEY9 L1..L9 + C20 VERDE | 6 | aplicado | `c7356e1501… → f2b12c52b5…` |
| 719 | F22-Q-V9 · #719: F12 + F16 6/6 y C18 VERDE | 6 | aplicado | `f2b12c52b5… → 8b37cc805f…` |
| 720 | F22-Q-V9 · #720: C17 3/3 + dominio + documentación .mmd | 7 | aplicado | `8b37cc805f… → 46c3074ea0…` |
| 721 | F22-Q-V9 · #721: C21 desacoplamiento real + documentación | 7 | aplicado | `46c3074ea0… → 28f523c292…` |
| 722 | F22-Q-V9 · #722: corrección CAP-04 (C21 enlazada a su módulo) | 6 | aplicado | `28f523c292… → 252622eb60…` |
| 723 | F22-Q-V9 ? #723: declarar C21 como nodo para cerrar H06 | 5 | aplicado | `252622eb60… → 8536d4d5d5…` |
| 724 | F22-Q-V9 ? #724: cerrar H07 de ADR-183 | 5 | aplicado | `8536d4d5d5… → 3f57b7049c…` |
| 725 | F22-Q-V9 · #725: H07 preventivo en toda ruta de decision | 7 | aplicado | `3f57b7049c… → 085a01afa3…` |
| 726 | F22-Q-V9 ? #726: revert H07 por bater?a P26 (13 fallos) | 6 | aplicado | `085a01afa3… → 476e12390b…` |
| 727 | F22-Q-V9 ? #727: re-anclar formas PAT-FORM tras revert | 6 | aplicado | `476e12390b… → 666ebcfd71…` |
| 728 | F22-Q-V9 · #728: 5 criterios C13 + mmd | 6 | aplicado | `666ebcfd71… → b0a90beafc…` |
| 729 | F22-Q-V9 · #729: C13 7/7 y faro 0.8175 | 6 | aplicado | `b0a90beafc… → 2c42a12b90…` |
| 730 | F22-Q-V9 · #730: 10 checks del juez con probe | 5 | aplicado | `2c42a12b90… → 4ac69378bf…` |
| 731 | F22-Q-V9 · #731: 4 criterios sueltos + mmd | 6 | aplicado | `4ac69378bf… → 83d3cc4250…` |
| 732 | F22-Q-V9 · #732: 5 criterios de integridad con negativa real + 3 deudas medidas | 7 | aplicado | `83d3cc4250… → 3e42ab84b9…` |
| 733 | F22-Q-V9 · #733: F5 ejecuta la vista de progreso; CRIT-070-2 cerrada; calidad antes que N6 | 9 | aplicado | `3e42ab84b9… → 494393fb46…` |
| 734 | F22-Q-V10 · #734: clase 'cifra sin fuente sostenida' — autonomía por call-sites + cotejo casas | 9 | aplicado | `494393fb46… → f2b0631935…` |
| 735 | F22-Q-V11 · #735: CASAS-SIN-FUENTE cerrada — guard cableado en F5 con negativa | 9 | aplicado | `f2b0631935… → 1373ab0ea3…` |
| 736 | F22-Q-V11 · #736: corrige el ancla de cierre de #735 | 1 | aplicado | `1373ab0ea3… → 662e9109e7…` |
| 737 | F22-Q-V12 · #737: DOUBLE_WRITE ejecutado con escritor unico por almacen | 19 | aplicado | `662e9109e7… → 98228bd5e5…` |
| 738 | F22-Q-V12 · #738: corrige DFD-2 de #738 (E2 entidad no proceso) | 13 | aplicado | `98228bd5e5… → c795f1151f…` |
| 739 | F22-Q-V12 · #739: retira el proceso E2 duplicado (correccion de #738) | 2 | aplicado | `c795f1151f… → 644b56e830…` |
| 740 | F22-Q-V12 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 41aa4b8c2291… ≠ vivo 26d12c02e1d9…) | 2 | aplicado | `644b56e830… → 0d92648321…` |
| 741 | F22-Q-V12 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 41aa4b8c2291… ≠ vivo 26d12c02e1d9…) | 2 | aplicado | `0d92648321… → 6c2761b136…` |
| 742 | F22-Q-V12 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 41aa4b8c2291… ≠ vivo 26d12c02e1d9…) | 2 | aplicado | `6c2761b136… → 96496efb4a…` |
| 743 | F22-Q-V12 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `96496efb4a… → df940afbb6…` |
| 744 | F22-Q-V12 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `df940afbb6… → ef2cfce9fb…` |
| 745 | F22-Q-V12 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `ef2cfce9fb… → de53234235…` |
| 746 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #48, validada contra el código local — changeset por la puerta) | 2 | aplicado | `de53234235… → 873a3e7a81…` |
| 747 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #49, validada contra el código local — changeset por la puerta) | 2 | aplicado | `873a3e7a81… → ce42da85b0…` |
| 748 | F22-Q-V12 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #50, validada contra el código local — changeset por la puerta) | 2 | aplicado | `ce42da85b0… → d03803bca0…` |
| 749 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #51, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d03803bca0… → 598f844a86…` |
| 750 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #52, validada contra el código local — changeset por la puerta) | 2 | aplicado | `598f844a86… → 8ed823488e…` |
| 751 | F22-Q-V12 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #53, validada contra el código local — changeset por la puerta) | 2 | aplicado | `8ed823488e… → 1955de4863…` |
| 752 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #54, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1955de4863… → 189b242170…` |
| 753 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #55, validada contra el código local — changeset por la puerta) | 2 | aplicado | `189b242170… → 8745786adc…` |
| 754 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #56, validada contra el código local — changeset por la puerta) | 2 | aplicado | `8745786adc… → 4b5a38fd46…` |
| 755 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #57, validada contra el código local — changeset por la puerta) | 2 | aplicado | `4b5a38fd46… → 477ab21e3a…` |
| 756 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #58, validada contra el código local — changeset por la puerta) | 2 | aplicado | `477ab21e3a… → a41eef56fd…` |
| 757 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #59, validada contra el código local — changeset por la puerta) | 2 | aplicado | `a41eef56fd… → 45a2632e68…` |
| 758 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #60, validada contra el código local — changeset por la puerta) | 2 | aplicado | `45a2632e68… → 8db129eba4…` |
| 759 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #61, validada contra el código local — changeset por la puerta) | 2 | aplicado | `8db129eba4… → df29201480…` |
| 760 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #62, validada contra el código local — changeset por la puerta) | 2 | aplicado | `df29201480… → 38ebe3f6a4…` |
| 761 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #63, validada contra el código local — changeset por la puerta) | 2 | aplicado | `38ebe3f6a4… → 20023e0586…` |
| 762 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #64, validada contra el código local — changeset por la puerta) | 2 | aplicado | `20023e0586… → 8f6d04f727…` |
| 763 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #65, validada contra el código local — changeset por la puerta) | 2 | aplicado | `8f6d04f727… → bf75ca4ee0…` |
| 764 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #66, validada contra el código local — changeset por la puerta) | 2 | aplicado | `bf75ca4ee0… → 8414193579…` |
| 765 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #67, validada contra el código local — changeset por la puerta) | 2 | aplicado | `8414193579… → 29c3c4eacb…` |
| 766 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #68, validada contra el código local — changeset por la puerta) | 2 | aplicado | `29c3c4eacb… → 9d1b74a573…` |
| 767 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #69, validada contra el código local — changeset por la puerta) | 2 | aplicado | `9d1b74a573… → 3251369280…` |
| 768 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #70, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3251369280… → c29e3037c4…` |
| 769 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #71, validada contra el código local — changeset por la puerta) | 2 | aplicado | `c29e3037c4… → 0f55604f85…` |
| 770 | F22-Q-V12 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #72, validada contra el código local — changeset por la puerta) | 2 | aplicado | `0f55604f85… → c8b2eebb97…` |
| 771 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #73, validada contra el código local — changeset por la puerta) | 2 | aplicado | `c8b2eebb97… → 30c6be5154…` |
| 772 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #74, validada contra el código local — changeset por la puerta) | 2 | aplicado | `30c6be5154… → 4c9225a7a8…` |
| 773 | F22-Q-V12 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #75, validada contra el código local — changeset por la puerta) | 2 | aplicado | `4c9225a7a8… → 35f4ec90a5…` |
| 774 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #76, validada contra el código local — changeset por la puerta) | 2 | aplicado | `35f4ec90a5… → 56cb41cbe6…` |
| 775 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #77, validada contra el código local — changeset por la puerta) | 2 | aplicado | `56cb41cbe6… → 4e9cb84fbe…` |
| 776 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #78, validada contra el código local — changeset por la puerta) | 2 | aplicado | `4e9cb84fbe… → 96462f2d51…` |
| 777 | F22-Q-V12 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #79, validada contra el código local — changeset por la puerta) | 2 | aplicado | `96462f2d51… → 601aeb0e15…` |
| 778 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #80, validada contra el código local — changeset por la puerta) | 2 | aplicado | `601aeb0e15… → f6135466f8…` |
| 779 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #81, validada contra el código local — changeset por la puerta) | 2 | aplicado | `f6135466f8… → f18461db37…` |
| 780 | F22-Q-V12 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #82, validada contra el código local — changeset por la puerta) | 2 | aplicado | `f18461db37… → d4451f59a3…` |
| 781 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #83, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d4451f59a3… → eb6ed034a6…` |
| 782 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #84, validada contra el código local — changeset por la puerta) | 2 | aplicado | `eb6ed034a6… → 51303c7a0d…` |
| 783 | F22-Q-V12 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #85, validada contra el código local — changeset por la puerta) | 2 | aplicado | `51303c7a0d… → 431956ef3a…` |
| 784 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #86, validada contra el código local — changeset por la puerta) | 2 | aplicado | `431956ef3a… → 2bf40c6357…` |
| 785 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #87, validada contra el código local — changeset por la puerta) | 2 | aplicado | `2bf40c6357… → aea6fb8293…` |
| 786 | F22-Q-V12 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #88, validada contra el código local — changeset por la puerta) | 2 | aplicado | `aea6fb8293… → f4b5bcc880…` |
| 787 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #89, validada contra el código local — changeset por la puerta) | 2 | aplicado | `f4b5bcc880… → 7fb5b253f5…` |
| 788 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #90, validada contra el código local — changeset por la puerta) | 2 | aplicado | `7fb5b253f5… → 1bea7848c9…` |
| 789 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #91, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1bea7848c9… → 4b460f2f1c…` |
| 790 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #92, validada contra el código local — changeset por la puerta) | 2 | aplicado | `4b460f2f1c… → f5db9c1f58…` |
| 791 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #93, validada contra el código local — changeset por la puerta) | 2 | aplicado | `f5db9c1f58… → b2e2f5be66…` |
| 792 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #94, validada contra el código local — changeset por la puerta) | 2 | aplicado | `b2e2f5be66… → 4b11b20f25…` |
| 793 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #95, validada contra el código local — changeset por la puerta) | 2 | aplicado | `4b11b20f25… → e6f5677641…` |
| 794 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #96, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e6f5677641… → 491ffd8786…` |
| 795 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #97, validada contra el código local — changeset por la puerta) | 2 | aplicado | `491ffd8786… → cc1c6eac11…` |
| 796 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #98, validada contra el código local — changeset por la puerta) | 2 | aplicado | `cc1c6eac11… → 21551326aa…` |
| 797 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #99, validada contra el código local — changeset por la puerta) | 2 | aplicado | `21551326aa… → cf387822aa…` |
| 798 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #100, validada contra el código local — changeset por la puerta) | 2 | aplicado | `cf387822aa… → e84e48b980…` |
| 799 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #101, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e84e48b980… → 918469124f…` |
| 800 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #102, validada contra el código local — changeset por la puerta) | 2 | aplicado | `918469124f… → 8a4d63c711…` |
| 801 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #103, validada contra el código local — changeset por la puerta) | 2 | aplicado | `8a4d63c711… → d1856b8347…` |
| 802 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #104, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d1856b8347… → 67700c2a18…` |
| 803 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #105, validada contra el código local — changeset por la puerta) | 2 | aplicado | `67700c2a18… → ea27f7e6e9…` |
| 804 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #106, validada contra el código local — changeset por la puerta) | 2 | aplicado | `ea27f7e6e9… → db7666f800…` |
| 805 | F22-Q-V12 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #107, validada contra el código local — changeset por la puerta) | 2 | aplicado | `db7666f800… → 0a364d4a22…` |
| 806 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #108, validada contra el código local — changeset por la puerta) | 2 | aplicado | `0a364d4a22… → e9788e9c88…` |
| 807 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #109, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e9788e9c88… → a392e0cf8a…` |
| 808 | F22-Q-V12 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #110, validada contra el código local — changeset por la puerta) | 2 | aplicado | `a392e0cf8a… → 37717ac115…` |
| 809 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #111, validada contra el código local — changeset por la puerta) | 2 | aplicado | `37717ac115… → f539b53f77…` |
| 810 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #112, validada contra el código local — changeset por la puerta) | 2 | aplicado | `f539b53f77… → d5b0b94f33…` |
| 811 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #113, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d5b0b94f33… → 3c261296ba…` |
| 812 | F22-Q-V12 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #114, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3c261296ba… → dfe737f1c1…` |
| 813 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #115, validada contra el código local — changeset por la puerta) | 2 | aplicado | `dfe737f1c1… → 26c2d458ea…` |
| 814 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #116, validada contra el código local — changeset por la puerta) | 2 | aplicado | `26c2d458ea… → 659dd8d404…` |
| 815 | F22-Q-V12 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #117, validada contra el código local — changeset por la puerta) | 2 | aplicado | `659dd8d404… → 8b96643b10…` |
| 816 | F22-Q-V12 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #118, validada contra el código local — changeset por la puerta) | 2 | aplicado | `8b96643b10… → 2d53522243…` |
| 817 | F22-Q-V12 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #119, validada contra el código local — changeset por la puerta) | 2 | aplicado | `2d53522243… → e1730583ae…` |
| 818 | F22-Q-V12 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 26d12c02e1d9… ≠ vivo 41aa4b8c2291…) | 2 | aplicado | `e1730583ae… → 73c5faf834…` |
| 819 | F22-Q-V12 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 26d12c02e1d9… ≠ vivo 41aa4b8c2291…) | 2 | aplicado | `73c5faf834… → 4f857fce75…` |
| 820 | F22-Q-V12 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 26d12c02e1d9… ≠ vivo 41aa4b8c2291…) | 2 | aplicado | `4f857fce75… → 772e0d1798…` |
| 821 | F22-Q-V12 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `772e0d1798… → 11c82caa92…` |
| 822 | F22-Q-V12 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `11c82caa92… → 288e31be8e…` |
| 823 | F22-Q-V12 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `288e31be8e… → 41d37d8513…` |
| 824 | Contract-First: regeneración AST de contratos | 57 | aplicado | `41d37d8513… → cafa879f95…` |
| 825 | F22-Q-V13 · #825: generador de specs del arbitro deriva campos de la forma canonica | 7 | aplicado | `cafa879f95… → 3542877c61…` |
| 826 | F22-Q-V13 · #826: excepcion acotada a la cascada del arbitro + cierre de #824 | 7 | aplicado | `3542877c61… → 1deee1e6ab…` |
| 827 | F22-Q-V13 · #827:_ancla la excepcion del arbitro y cierra #824 | 7 | aplicado | `1deee1e6ab… → 9d94d25a98…` |
| 828 | F22-Q-V13 · #828: cierre de la cascada del arbitro (tareas y entrega) | 5 | aplicado | `9d94d25a98… → fc561126e9…` |
| 829 | F22-Q-V14 · #829: ancla documental y trazabilidad de los ciclos 68/69 | 5 | aplicado | `fc561126e9… → 912ba99ba7…` |
| 830 | F22-Q-V15 · #830: cablear el gate de rendimiento en el validador de entrada (R14) | 7 | aplicado | `912ba99ba7… → 73913c2537…` |
| 831 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #120, validada contra el código local — changeset por la puerta) | 2 | aplicado | `73913c2537… → c3447161c1…` |
| 832 | F22-Q-V15 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #121, validada contra el código local — changeset por la puerta) | 2 | aplicado | `c3447161c1… → 26c791618b…` |
| 833 | F22-Q-V15 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #122, validada contra el código local — changeset por la puerta) | 2 | aplicado | `26c791618b… → 795cecf894…` |
| 834 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #123, validada contra el código local — changeset por la puerta) | 2 | aplicado | `795cecf894… → f18f6750ca…` |
| 835 | F22-Q-V15 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #124, validada contra el código local — changeset por la puerta) | 2 | aplicado | `f18f6750ca… → 4b98a4dae8…` |
| 836 | F22-Q-V15 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #125, validada contra el código local — changeset por la puerta) | 2 | aplicado | `4b98a4dae8… → 170de6d8fa…` |
| 837 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #126, validada contra el código local — changeset por la puerta) | 2 | aplicado | `170de6d8fa… → 22cf834ca9…` |
| 838 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #127, validada contra el código local — changeset por la puerta) | 2 | aplicado | `22cf834ca9… → 951610886e…` |
| 839 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #128, validada contra el código local — changeset por la puerta) | 2 | aplicado | `951610886e… → ec28319a22…` |
| 840 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #129, validada contra el código local — changeset por la puerta) | 2 | aplicado | `ec28319a22… → 053e3f1a46…` |
| 841 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #130, validada contra el código local — changeset por la puerta) | 2 | aplicado | `053e3f1a46… → a5e8a158a9…` |
| 842 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #131, validada contra el código local — changeset por la puerta) | 2 | aplicado | `a5e8a158a9… → f1c22faa55…` |
| 843 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #132, validada contra el código local — changeset por la puerta) | 2 | aplicado | `f1c22faa55… → b493beef24…` |
| 844 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #133, validada contra el código local — changeset por la puerta) | 2 | aplicado | `b493beef24… → 99aad60f0a…` |
| 845 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #134, validada contra el código local — changeset por la puerta) | 2 | aplicado | `99aad60f0a… → a33e09ac26…` |
| 846 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #135, validada contra el código local — changeset por la puerta) | 2 | aplicado | `a33e09ac26… → c47b934bff…` |
| 847 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #136, validada contra el código local — changeset por la puerta) | 2 | aplicado | `c47b934bff… → 163a5c1e2b…` |
| 848 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #137, validada contra el código local — changeset por la puerta) | 2 | aplicado | `163a5c1e2b… → 18313550d0…` |
| 849 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #138, validada contra el código local — changeset por la puerta) | 2 | aplicado | `18313550d0… → 5b1f73498c…` |
| 850 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #139, validada contra el código local — changeset por la puerta) | 2 | aplicado | `5b1f73498c… → 702c45bdc9…` |
| 851 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #140, validada contra el código local — changeset por la puerta) | 2 | aplicado | `702c45bdc9… → d9d080609f…` |
| 852 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #141, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d9d080609f… → e3711955df…` |
| 853 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #142, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e3711955df… → 9bc06a8689…` |
| 854 | F22-Q-V15 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #143, validada contra el código local — changeset por la puerta) | 2 | aplicado | `9bc06a8689… → a2200b7cf0…` |
| 855 | F22-Q-V15 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #144, validada contra el código local — changeset por la puerta) | 2 | aplicado | `a2200b7cf0… → 29cac47b8b…` |
| 856 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #145, validada contra el código local — changeset por la puerta) | 2 | aplicado | `29cac47b8b… → 80ddac8ca3…` |
| 857 | F22-Q-V15 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #146, validada contra el código local — changeset por la puerta) | 2 | aplicado | `80ddac8ca3… → a80d019561…` |
| 858 | F22-Q-V15 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #147, validada contra el código local — changeset por la puerta) | 2 | aplicado | `a80d019561… → 7879460c1d…` |
| 859 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #148, validada contra el código local — changeset por la puerta) | 2 | aplicado | `7879460c1d… → 0e32a82218…` |
| 860 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #149, validada contra el código local — changeset por la puerta) | 2 | aplicado | `0e32a82218… → 5705dc184c…` |
| 861 | F22-Q-V15 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #150, validada contra el código local — changeset por la puerta) | 2 | aplicado | `5705dc184c… → 4c5ec558ea…` |
| 862 | F22-Q-V15 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #151, validada contra el código local — changeset por la puerta) | 2 | aplicado | `4c5ec558ea… → 87a0bfb6e6…` |
| 863 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #152, validada contra el código local — changeset por la puerta) | 2 | aplicado | `87a0bfb6e6… → a7e73af330…` |
| 864 | F22-Q-V15 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #153, validada contra el código local — changeset por la puerta) | 2 | aplicado | `a7e73af330… → 1d23ca04d9…` |
| 865 | F22-Q-V15 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #154, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1d23ca04d9… → e5e86d5e5c…` |
| 866 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #155, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e5e86d5e5c… → 67cfba7da6…` |
| 867 | F22-Q-V15 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #156, validada contra el código local — changeset por la puerta) | 2 | aplicado | `67cfba7da6… → 2ce2598cc4…` |
| 868 | F22-Q-V15 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #157, validada contra el código local — changeset por la puerta) | 2 | aplicado | `2ce2598cc4… → 036924f57b…` |
| 869 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #158, validada contra el código local — changeset por la puerta) | 2 | aplicado | `036924f57b… → 1ad02e9d6b…` |
| 870 | F22-Q-V15 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #159, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1ad02e9d6b… → cf48d1abb8…` |
| 871 | F22-Q-V15 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #160, validada contra el código local — changeset por la puerta) | 2 | aplicado | `cf48d1abb8… → 672fc31ae5…` |
| 872 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #161, validada contra el código local — changeset por la puerta) | 2 | aplicado | `672fc31ae5… → 54820a2d70…` |
| 873 | F22-Q-V15 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante ['rentabilidad'] (propuesta #162, validada contra el código local — changeset por la puerta) | 2 | aplicado | `54820a2d70… → 2abe13eb5f…` |
| 874 | F22-Q-V16 · #874: re-registro de la entrega OBS-1 con recibo externo verificado | 8 | aplicado | `2abe13eb5f… → be10023a3e…` |
| 875 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 41aa4b8c2291… ≠ vivo a5bb69f160d5…) | 2 | aplicado | `be10023a3e… → 7b6e7e5f52…` |
| 876 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 41aa4b8c2291… ≠ vivo a5bb69f160d5…) | 2 | aplicado | `7b6e7e5f52… → 3763eca10c…` |
| 877 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 41aa4b8c2291… ≠ vivo a5bb69f160d5…) | 2 | aplicado | `3763eca10c… → 821d281799…` |
| 878 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `821d281799… → 0e232c3052…` |
| 879 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `0e232c3052… → f46798e8e4…` |
| 880 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `f46798e8e4… → 5870bf1d9f…` |
| 881 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #163, validada contra el código local — changeset por la puerta) | 2 | aplicado | `5870bf1d9f… → d6df039184…` |
| 882 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #164, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d6df039184… → 6350360708…` |
| 883 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #165, validada contra el código local — changeset por la puerta) | 2 | aplicado | `6350360708… → 867d2cf4d5…` |
| 884 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #166, validada contra el código local — changeset por la puerta) | 2 | aplicado | `867d2cf4d5… → 57d4af389b…` |
| 885 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #167, validada contra el código local — changeset por la puerta) | 2 | aplicado | `57d4af389b… → 923b271431…` |
| 886 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #168, validada contra el código local — changeset por la puerta) | 2 | aplicado | `923b271431… → 73ebb83e5b…` |
| 887 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #169, validada contra el código local — changeset por la puerta) | 2 | aplicado | `73ebb83e5b… → 24c4b6b813…` |
| 888 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #170, validada contra el código local — changeset por la puerta) | 2 | aplicado | `24c4b6b813… → e163819148…` |
| 889 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #171, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e163819148… → f0ced844a6…` |
| 890 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #172, validada contra el código local — changeset por la puerta) | 2 | aplicado | `f0ced844a6… → 5af3c57c95…` |
| 891 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #173, validada contra el código local — changeset por la puerta) | 2 | aplicado | `5af3c57c95… → 601e744555…` |
| 892 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #174, validada contra el código local — changeset por la puerta) | 2 | aplicado | `601e744555… → 796e0d8642…` |
| 893 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #175, validada contra el código local — changeset por la puerta) | 2 | aplicado | `796e0d8642… → 8cc6c9bbf8…` |
| 894 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #176, validada contra el código local — changeset por la puerta) | 2 | aplicado | `8cc6c9bbf8… → 1d3ffaa4e5…` |
| 895 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #177, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1d3ffaa4e5… → 49e9efae5f…` |
| 896 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #178, validada contra el código local — changeset por la puerta) | 2 | aplicado | `49e9efae5f… → 8069c9cc4e…` |
| 897 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #179, validada contra el código local — changeset por la puerta) | 2 | aplicado | `8069c9cc4e… → 4d169642aa…` |
| 898 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #180, validada contra el código local — changeset por la puerta) | 2 | aplicado | `4d169642aa… → 2ad66755b0…` |
| 899 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #181, validada contra el código local — changeset por la puerta) | 2 | aplicado | `2ad66755b0… → f5048abcf0…` |
| 900 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #182, validada contra el código local — changeset por la puerta) | 2 | aplicado | `f5048abcf0… → 99b5e29697…` |
| 901 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #183, validada contra el código local — changeset por la puerta) | 2 | aplicado | `99b5e29697… → 871a371b1f…` |
| 902 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #184, validada contra el código local — changeset por la puerta) | 2 | aplicado | `871a371b1f… → 8d65c2aa41…` |
| 903 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #185, validada contra el código local — changeset por la puerta) | 2 | aplicado | `8d65c2aa41… → 3744d9db85…` |
| 904 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #186, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3744d9db85… → a4be207394…` |
| 905 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #187, validada contra el código local — changeset por la puerta) | 2 | aplicado | `a4be207394… → 02df164414…` |
| 906 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #188, validada contra el código local — changeset por la puerta) | 2 | aplicado | `02df164414… → 1adf1c67f1…` |
| 907 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #189, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1adf1c67f1… → d528355b15…` |
| 908 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #190, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d528355b15… → 28d010e1f9…` |
| 909 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #191, validada contra el código local — changeset por la puerta) | 2 | aplicado | `28d010e1f9… → 7a21cdfb5e…` |
| 910 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #192, validada contra el código local — changeset por la puerta) | 2 | aplicado | `7a21cdfb5e… → ad7afe76bd…` |
| 911 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #193, validada contra el código local — changeset por la puerta) | 2 | aplicado | `ad7afe76bd… → cac5f84b86…` |
| 912 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #194, validada contra el código local — changeset por la puerta) | 2 | aplicado | `cac5f84b86… → 98ecf056be…` |
| 913 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #195, validada contra el código local — changeset por la puerta) | 2 | aplicado | `98ecf056be… → 99b46e6f61…` |
| 914 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #196, validada contra el código local — changeset por la puerta) | 2 | aplicado | `99b46e6f61… → c9e0ba42b7…` |
| 915 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #197, validada contra el código local — changeset por la puerta) | 2 | aplicado | `c9e0ba42b7… → c9c17d2321…` |
| 916 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #198, validada contra el código local — changeset por la puerta) | 2 | aplicado | `c9c17d2321… → e8815f6024…` |
| 917 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #199, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e8815f6024… → 689ec1cd3f…` |
| 918 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #200, validada contra el código local — changeset por la puerta) | 2 | aplicado | `689ec1cd3f… → e5ee53f25c…` |
| 919 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #201, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e5ee53f25c… → bc7e609f97…` |
| 920 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #202, validada contra el código local — changeset por la puerta) | 2 | aplicado | `bc7e609f97… → 07bdc32bfb…` |
| 921 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #203, validada contra el código local — changeset por la puerta) | 2 | aplicado | `07bdc32bfb… → 1a61c8c028…` |
| 922 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #204, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1a61c8c028… → 25c9f0d524…` |
| 923 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #205, validada contra el código local — changeset por la puerta) | 2 | aplicado | `25c9f0d524… → d39709c0d2…` |
| 924 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante ['rentabilidad'] (propuesta #206, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d39709c0d2… → 0437585a6f…` |
| 925 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #207, validada contra el código local — changeset por la puerta) | 2 | aplicado | `0437585a6f… → 3e3cb43d40…` |
| 926 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #208, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3e3cb43d40… → 3cf6db861b…` |
| 927 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #209, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3cf6db861b… → 866700cdc0…` |
| 928 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #210, validada contra el código local — changeset por la puerta) | 2 | aplicado | `866700cdc0… → 56b50b8b20…` |
| 929 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #211, validada contra el código local — changeset por la puerta) | 2 | aplicado | `56b50b8b20… → 42cd831ee1…` |
| 930 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #212, validada contra el código local — changeset por la puerta) | 2 | aplicado | `42cd831ee1… → 8cea989a4a…` |
| 931 | Contract-First: regeneración AST de contratos | 57 | aplicado | `8cea989a4a… → f104b3d4b7…` |
| 932 | F22-Q-V16 · #932: sincronizar GSH de la entrega re-registrada | 7 | aplicado | `f104b3d4b7… → a226651435…` |
| 933 | F22-Q-V16 · #933: anclar GSH de entrega al padre publicado | 6 | aplicado | `a226651435… → 106d74315d…` |
| 934 | Contract-First: regeneración AST de contratos | 57 | aplicado | `106d74315d… → dc86086d7f…` |
| 935 | F22-Q-V16 · #935: anclar GSH de entrega al padre publicado | 6 | aplicado | `dc86086d7f… → 3bc8b42134…` |
| 936 | F22-Q-V16 · #936: tareas de cierre y entrega sincronizada | 6 | aplicado | `3bc8b42134… → fea523afef…` |
| 937 | F22-Q-V16 · #937: reparar la batería 38/97 — declaración de rendimiento en specs de fixture y log único por prueba | 8 | aplicado | `fea523afef… → cc301a9912…` |
| 938 | F22-Q-V16 · #938: reparar los parches de fixture de #937 (P24.9, P25.19) | 8 | aplicado | `cc301a9912… → d37c71dfcc…` |
| 939 | F22-Q-V16 · #939: copias de batería autocontenidas y veredicto individual | 8 | aplicado | `d37c71dfcc… → 3bedfbe71d…` |
| 940 | F22-Q-V16 · #940: ejecutar 3 criterios de leyes con negativa armada en copia | 9 | aplicado | `3bedfbe71d… → 43b19004f5…` |
| 941 | F22-Q-V16 · #941: ejecutar CAFE_NADA_SQL_LIBRE con negativa tgd_tx_valid | 9 | aplicado | `43b19004f5… → 495e1561db…` |
| 942 | F22-Q-V16 · #942: completar la absorción C09 por C20 con evidencia preservada | 9 | aplicado | `495e1561db… → 959b146343…` |
| 943 | F22-Q-V16 · #943: sanear el estado de C20 tras la deduplicación | 9 | aplicado | `959b146343… → 29ded90254…` |
| 944 | F22-Q-V16 · #944: primera unidad del frente de adaptadores — contrato de persistencia sustituible | 8 | aplicado | `29ded90254… → c97c6d22eb…` |
| 945 | F22-Q-V16 · #945: unidad 2 del frente — primer consumidor migrado al contrato de persistencia | 8 | aplicado | `c97c6d22eb… → e085a76529…` |
| 946 | F22-Q-V16 · #946: unidad 3 — migrar consumidor y corregir proveedor filesystem del adaptador | 8 | aplicado | `e085a76529… → 4080ac5af1…` |
| 947 | F22-Q-V16 · #947: unidad 4 — migrar consumidor con medición reclasificada | 8 | aplicado | `4080ac5af1… → 0c22b28687…` |
| 948 | F22-Q-V16 · #948: cierre del frente de adaptadores — excepciones confinadas | 8 | aplicado | `0c22b28687… → 3cafa15001…` |
| 949 | F22-Q-V16 · #949: criterio del frente precisado y guard de no-regresión | 8 | aplicado | `3cafa15001… → c981f87f52…` |
| 950 | F22-Q-V16 · #950: cerrar el alcance del guard de adaptadores (4 huecos, fanout validate 9→10 declarado) | 9 | aplicado | `c981f87f52… → 728120617b…` |
| 951 | F22-Q-V16 · #951: el guard de adaptadores viaja al núcleo limpio y distingue ausencia intencional | 8 | aplicado | `728120617b… → 6ba266ce42…` |
| 952 | F22-Q-V16 · #952: nombrar juez ADR-050 (Propietario) y activar C13 con identidad real | 10 | aplicado | `6ba266ce42… → f66012fede…` |
| 953 | F22-Q-V16 · #953: convertir INDEX_AS_TRUTH con negativa F11 en copia | 7 | aplicado | `f66012fede… → 030e348fa8…` |
| 954 | F22-Q-V16 · #954: registrar deuda activa de enforcement de criterios (33/36 sin check) | 7 | aplicado | `030e348fa8… → a132e5dd23…` |
| 955 | F22-Q-V16 · #955: CAP-03 v2 — ventana estructurada y cotejo temporal de evidencia | 10 | aplicado | `a132e5dd23… → f1e2057970…` |
| 956 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado a5bb69f160d5… ≠ vivo 4e2b349450cf…) | 2 | aplicado | `f1e2057970… → e9358b1c5e…` |
| 957 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado a5bb69f160d5… ≠ vivo 4e2b349450cf…) | 2 | aplicado | `e9358b1c5e… → 9ee69ca58a…` |
| 958 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado a5bb69f160d5… ≠ vivo 4e2b349450cf…) | 2 | aplicado | `9ee69ca58a… → 15d9444c87…` |
| 959 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `15d9444c87… → 13a34c73e2…` |
| 960 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `13a34c73e2… → a7be6aa8b9…` |
| 961 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `a7be6aa8b9… → 1a5ed701c0…` |
| 962 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #213, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1a5ed701c0… → 539401880d…` |
| 963 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #214, validada contra el código local — changeset por la puerta) | 2 | aplicado | `539401880d… → f148e327f9…` |
| 964 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #215, validada contra el código local — changeset por la puerta) | 2 | aplicado | `f148e327f9… → 719439f15b…` |
| 965 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #216, validada contra el código local — changeset por la puerta) | 2 | aplicado | `719439f15b… → 19cfd43f47…` |
| 966 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #217, validada contra el código local — changeset por la puerta) | 2 | aplicado | `19cfd43f47… → 1f30047854…` |
| 967 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #218, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1f30047854… → ddbe493f75…` |
| 968 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #219, validada contra el código local — changeset por la puerta) | 2 | aplicado | `ddbe493f75… → 0f544188a8…` |
| 969 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #220, validada contra el código local — changeset por la puerta) | 2 | aplicado | `0f544188a8… → 10c74e0f0d…` |
| 970 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #221, validada contra el código local — changeset por la puerta) | 2 | aplicado | `10c74e0f0d… → 875274ab62…` |
| 971 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #222, validada contra el código local — changeset por la puerta) | 2 | aplicado | `875274ab62… → 4e0412645b…` |
| 972 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #223, validada contra el código local — changeset por la puerta) | 2 | aplicado | `4e0412645b… → 4091b91e4b…` |
| 973 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #224, validada contra el código local — changeset por la puerta) | 2 | aplicado | `4091b91e4b… → 252070ac55…` |
| 974 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #225, validada contra el código local — changeset por la puerta) | 2 | aplicado | `252070ac55… → c47d0e2211…` |
| 975 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #226, validada contra el código local — changeset por la puerta) | 2 | aplicado | `c47d0e2211… → 96d30d274e…` |
| 976 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #227, validada contra el código local — changeset por la puerta) | 2 | aplicado | `96d30d274e… → 3da83f31df…` |
| 977 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #228, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3da83f31df… → b67b0931b2…` |
| 978 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #229, validada contra el código local — changeset por la puerta) | 2 | aplicado | `b67b0931b2… → 8c9caf40fd…` |
| 979 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #230, validada contra el código local — changeset por la puerta) | 2 | aplicado | `8c9caf40fd… → 0b6bf03194…` |
| 980 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #231, validada contra el código local — changeset por la puerta) | 2 | aplicado | `0b6bf03194… → 4ad53ff534…` |
| 981 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #232, validada contra el código local — changeset por la puerta) | 2 | aplicado | `4ad53ff534… → dce2616bb3…` |
| 982 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #233, validada contra el código local — changeset por la puerta) | 2 | aplicado | `dce2616bb3… → 7ca350ab3e…` |
| 983 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #234, validada contra el código local — changeset por la puerta) | 2 | aplicado | `7ca350ab3e… → 8dbd7b816e…` |
| 984 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #235, validada contra el código local — changeset por la puerta) | 2 | aplicado | `8dbd7b816e… → e96940d9c9…` |
| 985 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #236, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e96940d9c9… → 6d2118397f…` |
| 986 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #237, validada contra el código local — changeset por la puerta) | 2 | aplicado | `6d2118397f… → 44fde8005f…` |
| 987 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #238, validada contra el código local — changeset por la puerta) | 2 | aplicado | `44fde8005f… → c0a7702a91…` |
| 988 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #239, validada contra el código local — changeset por la puerta) | 2 | aplicado | `c0a7702a91… → 43eecfab0e…` |
| 989 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #240, validada contra el código local — changeset por la puerta) | 2 | aplicado | `43eecfab0e… → d73bc17e48…` |
| 990 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #241, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d73bc17e48… → e4b2080299…` |
| 991 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #242, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e4b2080299… → 7979cd4d54…` |
| 992 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #243, validada contra el código local — changeset por la puerta) | 2 | aplicado | `7979cd4d54… → e737c61a57…` |
| 993 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #244, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e737c61a57… → 9f74b333be…` |
| 994 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #245, validada contra el código local — changeset por la puerta) | 2 | aplicado | `9f74b333be… → 90c79c010b…` |
| 995 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #246, validada contra el código local — changeset por la puerta) | 2 | aplicado | `90c79c010b… → ff7f2bd42d…` |
| 996 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #247, validada contra el código local — changeset por la puerta) | 2 | aplicado | `ff7f2bd42d… → 5fc8eed9bf…` |
| 997 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #248, validada contra el código local — changeset por la puerta) | 2 | aplicado | `5fc8eed9bf… → 9a8a444061…` |
| 998 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #249, validada contra el código local — changeset por la puerta) | 2 | aplicado | `9a8a444061… → 7b4d4e875a…` |
| 999 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #250, validada contra el código local — changeset por la puerta) | 2 | aplicado | `7b4d4e875a… → f7db6696d3…` |
| 1000 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #251, validada contra el código local — changeset por la puerta) | 2 | aplicado | `f7db6696d3… → cc3d9bf382…` |
| 1001 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #252, validada contra el código local — changeset por la puerta) | 2 | aplicado | `cc3d9bf382… → 0c87f16eec…` |
| 1002 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #253, validada contra el código local — changeset por la puerta) | 2 | aplicado | `0c87f16eec… → c3b83fd1f4…` |
| 1003 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #254, validada contra el código local — changeset por la puerta) | 2 | aplicado | `c3b83fd1f4… → fe5a0ac474…` |
| 1004 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #255, validada contra el código local — changeset por la puerta) | 2 | aplicado | `fe5a0ac474… → 087293ca2a…` |
| 1005 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #256, validada contra el código local — changeset por la puerta) | 2 | aplicado | `087293ca2a… → d51dca6f60…` |
| 1006 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #257, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d51dca6f60… → badc0cb2d7…` |
| 1007 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #258, validada contra el código local — changeset por la puerta) | 2 | aplicado | `badc0cb2d7… → 7f4fb85afa…` |
| 1008 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #259, validada contra el código local — changeset por la puerta) | 2 | aplicado | `7f4fb85afa… → 583a800b96…` |
| 1009 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #260, validada contra el código local — changeset por la puerta) | 2 | aplicado | `583a800b96… → 1f12949090…` |
| 1010 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #261, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1f12949090… → d8eb9c5200…` |
| 1011 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #262, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d8eb9c5200… → 70a0d39262…` |
| 1012 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #263, validada contra el código local — changeset por la puerta) | 2 | aplicado | `70a0d39262… → 726a51d3ff…` |
| 1013 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #264, validada contra el código local — changeset por la puerta) | 2 | aplicado | `726a51d3ff… → aa886844b0…` |
| 1014 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #265, validada contra el código local — changeset por la puerta) | 2 | aplicado | `aa886844b0… → 1ba7f04d34…` |
| 1015 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #266, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1ba7f04d34… → 761014d231…` |
| 1016 | F22-Q-V16 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #267, validada contra el código local — changeset por la puerta) | 2 | aplicado | `761014d231… → 31640e3040…` |
| 1017 | F22-Q-V16 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #268, validada contra el código local — changeset por la puerta) | 2 | aplicado | `31640e3040… → fff07fa601…` |
| 1018 | F22-Q-V16 · #1018: registrar incidente de bucle del árbitro y su deuda de prevención | 7 | aplicado | `fff07fa601… → 59bc00b57b…` |
| 1019 | F22-Q-V16 · #1021: presupuesto de automatización (1 propuesta por invocación) y rentabilidad del árbitro | 10 | aplicado | `59bc00b57b… → d7993017e2…` |
| 1020 | F22-Q-V16 · #1020: cortar la reposición del árbitro en el emisor | 9 | aplicado | `d7993017e2… → 036ba3837a…` |
| 1021 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 4e2b349450cf… ≠ vivo c2719a92bdfb…) | 2 | aplicado | `036ba3837a… → dae23246bc…` |
| 1022 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 4e2b349450cf… ≠ vivo c2719a92bdfb…) | 2 | aplicado | `dae23246bc… → 6151e7df32…` |
| 1023 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 4e2b349450cf… ≠ vivo c2719a92bdfb…) | 2 | aplicado | `6151e7df32… → 4256bb4570…` |
| 1024 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `4256bb4570… → 91bf8e4256…` |
| 1025 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `91bf8e4256… → 14d83f9264…` |
| 1026 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `14d83f9264… → df0c0c9a70…` |
| 1027 | F22-Q-V16 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #269, validada contra el código local — changeset por la puerta) | 2 | aplicado | `df0c0c9a70… → d08fef97de…` |
| 1028 | Contract-First: regeneración AST de contratos | 58 | aplicado | `d08fef97de… → 2857d08cb5…` |
| 1029 | F22-Q-V16 · #1029: re-anclar los 3 patrones de forma y cerrar el changeset 1028 | 9 | aplicado | `2857d08cb5… → 2d0bc2bae6…` |
| 1030 | F22-Q-V16 · #1030: planificador completo y contrato de cierre por delta | 8 | aplicado | `2d0bc2bae6… → 4c5ce42ae8…` |
| 1031 | F22-Q-V16 · #105: entrega anclada al ZIP v6 y derivas como métrica | 11 | aplicado | `4c5ce42ae8… → d72b417a90…` |
| 1032 | F22-Q-V16 · #1032: la copia de batería conserva el ZIP entregado | 3 | aplicado | `d72b417a90… → 35b50b1017…` |
| 1033 | F22-Q-V16 · #1033: registrar la entrega v7 certificada por la batería 105B | 2 | aplicado | `35b50b1017… → 787a4c5fd8…` |
| 1034 | F22-Q-V16 · #1034: faro honesto — interconexión inversa, techo con plazo, denominadores derivados | 7 | aplicado | `787a4c5fd8… → bb4e1433c3…` |
| 1035 | F22-Q-V16 · #1035: piloto de 10 enlaces ejecutados a C10/C09/C02 | 2 | aplicado | `bb4e1433c3… → 26f2d1d00d…` |
| 1036 | F22-Q-V16 · #1036: la copia de batería lleva el ZIP que la fila declara | 4 | aplicado | `26f2d1d00d… → fb01b0a264…` |
| 1037 | F22-Q-V16 · #1037: registrar la entrega v8 certificada por la batería 106B | 2 | aplicado | `fb01b0a264… → ea440a7549…` |
| 1038 | F22-Q-V16 · #1038: 107 ENLACE-20 (C02 4 + C04 16) | 2 | aplicado | `ea440a7549… → f2405ecdb3…` |
| 1039 | F22-Q-V16 · #1040: 108 ENLACE-20 (C04 20) | 2 | aplicado | `f2405ecdb3… → 091ddd5670…` |
| 1040 | F22-Q-V16 · #1040: 109 ENLACE-20 (C04 15 + C05 2 + C03 3) | 2 | aplicado | `091ddd5670… → 4e7cbb752b…` |
| 1041 | F22-Q-V16 · #1041: ancla TAREA-1039 (GATE-PLAN 109) | 1 | aplicado | `4e7cbb752b… → 0f7b0b876e…` |
| 1042 | F22-Q-V16 · #1042: ancla 1041+1042 (GATE-PLAN) | 1 | aplicado | `0f7b0b876e… → f5fc06ff6d…` |
| 1043 | F22-Q-V16 · #1043: 110 ENLACE-21 final (253/285) | 2 | aplicado | `f5fc06ff6d… → d273fd190a…` |
| 1044 | F22-Q-V16 · #1044: 111-116 LEYES-7 verdes + SCOPE_CREEP; 5 bloqueos medidos | 3 | aplicado | `d273fd190a… → 59fb0e53d5…` |
| 1045 | F22-Q-V16 · #1045: REPOSITORY_BYPASS · tgd_capability_check por el adaptador | 4 | aplicado | `59fb0e53d5… → c08b623330…` |
| 1046 | F22-Q-V16 · #1046: cierre 111-117 · bloqueo 0,9158 (leyes + funcion) | 3 | aplicado | `c08b623330… → 64a314e877…` |
| 1047 | F22-Q-V16 · #1047: PARED-SQL-PROSA (R8/R9 a operations) + PRINCIPLE | 7 | aplicado | `64a314e877… → 5514dc4c26…` |
| 1048 | F22-Q-V16 · #1048: C23-FUNC especificado; juez de contexto pendiente | 2 | aplicado | `5514dc4c26… → 2cf5a3fe7c…` |
| 1049 | F22-Q-V16 · #1049: C23-FUNC juez de contexto (benigno + 5 hostiles) | 4 | aplicado | `2cf5a3fe7c… → d794d0bd39…` |
| 1050 | F22-Q-V16 · #1050: C23 VERDE por veredicto del Propietario | 4 | aplicado | `d794d0bd39… → f78f7fd572…` |
| 1051 | F22-Q-V16 · #1051: arista JUEZ-C23-001 -> PDR-002 (H07) | 2 | aplicado | `f78f7fd572… → 84157ac26f…` |
| 1052 | F22-Q-V16 · #1052: techos de 6 leyes sin evidencia; no EJECUTADO | 3 | aplicado | `84157ac26f… → b54b93106a…` |
| 1053 | F22-Q-V16 · #1053: 125 instrumentación base (sesión + impacto + checks) | 3 | aplicado | `b54b93106a… → d4b50f45d6…` |
| 1054 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 4d1af76d92b5… ≠ vivo 09752c69e73b…) | 2 | aplicado | `d4b50f45d6… → f04a2fd179…` |
| 1055 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 4d1af76d92b5… ≠ vivo 09752c69e73b…) | 2 | aplicado | `f04a2fd179… → a3706ce7b7…` |
| 1056 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 4d1af76d92b5… ≠ vivo 09752c69e73b…) | 2 | aplicado | `a3706ce7b7… → 95293f6d23…` |
| 1057 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `95293f6d23… → e5a7f44b73…` |
| 1058 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `e5a7f44b73… → cdd459fe0c…` |
| 1059 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `cdd459fe0c… → 614e2202fc…` |
| 1060 | F22-Q-V16 · #1059: ciclo 127 cierre de brecha | 4 | aplicado | `614e2202fc… → e49d8863ab…` |
| 1061 | F22-Q-V16 ? #1061: repara anclaje de tareas del ciclo 127 | 1 | aplicado | `e49d8863ab… → b9ad51f3f3…` |
| 1062 | F22-Q-V16 · #1062: ciclo 128 cierre de brecha | 4 | aplicado | `b9ad51f3f3… → 5fcff40deb…` |
| 1063 | F22-Q-V16 · #1063: ciclo 129 cierre de brecha | 4 | aplicado | `5fcff40deb… → 5ca5ca5c5c…` |
| 1064 | F22-Q-V16 · #1064: ciclo 130 cierre de brecha | 4 | aplicado | `5ca5ca5c5c… → c5bf46ec01…` |
| 1065 | F22-Q-V16 · #1065: ciclo 131 cierre de brecha | 4 | aplicado | `c5bf46ec01… → 710aff8ac3…` |
| 1066 | F22-Q-V16 · #1066: ciclo 132 cierre de brecha | 4 | aplicado | `710aff8ac3… → 3481232530…` |
| 1067 | F22-Q-V16 · #1067: ciclo 133 | 4 | aplicado | `3481232530… → d3b0c09cfc…` |
| 1068 | F22-Q-V16 · #1068: ciclo 134 | 4 | aplicado | `d3b0c09cfc… → 2f4c4edd71…` |
| 1069 | F22-Q-V16 · #1069: ciclo 135 | 4 | aplicado | `2f4c4edd71… → 25bc801830…` |
| 1070 | F22-Q-V16 · #1070: ciclo 136 | 4 | aplicado | `25bc801830… → 46248c229c…` |
| 1071 | F22-Q-V16 · #1071: ciclo 137 | 4 | aplicado | `46248c229c… → 71b0830f61…` |
| 1072 | F22-Q-V16 · #1072: ciclo 138 | 3 | aplicado | `71b0830f61… → 826459f222…` |
| 1073 | F22-Q-V16 · #1073: ciclo 139 | 4 | aplicado | `826459f222… → dba8a89b65…` |
| 1074 | F22-Q-V16 · #1074: ciclo 140 | 4 | aplicado | `dba8a89b65… → 5f1f1e45ae…` |
| 1075 | F22-Q-V16 · #1075: ciclo 141 | 5 | aplicado | `5f1f1e45ae… → 0160569400…` |
| 1076 | F22-Q-V16 · #1076: ciclo 142 | 3 | aplicado | `0160569400… → f2e39da2af…` |
| 1077 | F22-Q-V16 · #1077: ciclo 143 | 3 | aplicado | `f2e39da2af… → 2caaa65b6a…` |
| 1078 | F22-Q-V16 · #1078: ciclo 144 | 5 | aplicado | `2caaa65b6a… → 4a948b7825…` |
| 1079 | F22-Q-V16 · #1079: ciclo 145 | 3 | aplicado | `4a948b7825… → ad337b3b41…` |
| 1080 | F22-Q-V16 · #1080: ciclo 146 | 3 | aplicado | `ad337b3b41… → fe7843ed4f…` |
| 1081 | F22-Q-V16 · #1081: ciclo 147 | 4 | aplicado | `fe7843ed4f… → c53dd0f69f…` |
| 1082 | F22-Q-V16 · #1082: ciclo 148 | 4 | aplicado | `c53dd0f69f… → a8e0514e2d…` |
| 1083 | F22-Q-V16 · #1083: ciclo 149 | 4 | aplicado | `a8e0514e2d… → ba9c4bdb31…` |
| 1084 | F22-Q-V16 · #1084: ciclo 150 | 3 | aplicado | `ba9c4bdb31… → 801b2a3152…` |
| 1085 | F22-Q-V16 · #1085: ciclo 151 | 3 | aplicado | `801b2a3152… → ffe91bb096…` |
| 1086 | F22-Q-V16 · #1086: ciclo 152 | 3 | aplicado | `ffe91bb096… → 07f166bedb…` |
| 1087 | F22-Q-V16 · #1087: ciclo 153 | 3 | aplicado | `07f166bedb… → 6bd8e91723…` |
| 1088 | F22-Q-V16 · #1088: ciclo 154 | 3 | aplicado | `6bd8e91723… → fa1075e257…` |
| 1089 | F22-Q-V16 · #1089: ciclo 155 | 4 | aplicado | `fa1075e257… → cf0d62ae9c…` |
| 1090 | F22-Q-V16 · #1090: ciclo 156 | 4 | aplicado | `cf0d62ae9c… → a7bd861c29…` |
| 1091 | F22-Q-V16 · #1091: ciclo 157 | 3 | aplicado | `a7bd861c29… → 6fdacda433…` |
| 1092 | F22-Q-V16 ? #1092: ciclo 158 re-aplicado (grafo v?lido) | 3 | aplicado | `6fdacda433… → fb7c507b3e…` |
| 1093 | F22-Q-V16 · #1093: ciclo 159 | 3 | aplicado | `fb7c507b3e… → 53bdcb69a1…` |
| 1094 | F22-Q-V16 · #1094: ciclo 160 | 3 | aplicado | `53bdcb69a1… → 01a1c8f26f…` |
| 1095 | F22-Q-V16 · #1095: ciclo 161 | 3 | aplicado | `01a1c8f26f… → 0b134c869d…` |
| 1096 | F22-Q-V16 · #1096: ciclo 162 | 3 | aplicado | `0b134c869d… → f00a258834…` |
| 1097 | F22-Q-V16 · #1097: ciclo 163 | 3 | aplicado | `f00a258834… → d9d9add5ca…` |
| 1098 | F22-Q-V16 · #1098: ciclo 164 | 3 | aplicado | `d9d9add5ca… → 66a96a7bd3…` |
| 1099 | F22-Q-V16 · #1099: ciclo 165 | 3 | aplicado | `66a96a7bd3… → ba2bfe1801…` |
| 1100 | ABORT tgd_amend: STATE_OUTDATED: la spec se redactó sobre ba2bfe1801f5… y el estado actual es ba2bfe1801f5… — re-redactar la enmienda | 0 | abortado | `ba2bfe1801… → ba2bfe1801…` |
| 1101 | F22-Q-V16 ? #1101: corrige techo de trazabilidad (reintento con hash completo) | 2 | aplicado | `ba2bfe1801… → ccc88ab0d8…` |
| 1102 | F22-Q-V16 ? #1102: techo vigente de trazabilidad | 2 | aplicado | `ccc88ab0d8… → f06f134fe5…` |
| 1103 | F22-Q-V16 · #1103: ciclo 166 | 3 | aplicado | `f06f134fe5… → fa7bc44217…` |
| 1104 | F22-Q-V16 · #1104: ciclo 167 | 3 | aplicado | `fa7bc44217… → 55b6dd718f…` |
| 1105 | F22-Q-V16 · #1105: ciclo 168 | 3 | aplicado | `55b6dd718f… → a386600916…` |
| 1106 | F22-Q-V16 · #1106: ciclo 169 | 3 | aplicado | `a386600916… → 3ed8609038…` |
| 1107 | F22-Q-V16 · #1107: ciclo 170 | 3 | aplicado | `3ed8609038… → 43db1e7957…` |
| 1108 | F22-Q-V16 · #1108: ciclo 171 | 3 | aplicado | `43db1e7957… → e45dd8929a…` |
| 1109 | F22-Q-V16 · #1109: ciclo 172 | 3 | aplicado | `e45dd8929a… → 7a3052f2ee…` |
| 1110 | F22-Q-V16 · #1110: ciclo 173 | 3 | aplicado | `7a3052f2ee… → 57dfc1056a…` |
| 1111 | F22-Q-V16 · #1111: ciclo 174 | 3 | aplicado | `57dfc1056a… → f2b7b3d8f2…` |
| 1112 | F22-Q-V16 · #1112: ciclo 175 | 3 | aplicado | `f2b7b3d8f2… → c13445819c…` |
| 1113 | F22-Q-V16 · #1113: ciclo 176 | 3 | aplicado | `c13445819c… → 71b0d884f7…` |
| 1114 | F22-Q-V16 · #1114: ciclo 177 | 3 | aplicado | `71b0d884f7… → b34d1ef517…` |
| 1115 | F22-Q-V16 · #1115: ciclo 178 | 4 | aplicado | `b34d1ef517… → c15ef6101a…` |
| 1116 | F22-Q-V16 · #1116: ciclo 179 | 4 | aplicado | `c15ef6101a… → 0325a085f1…` |
| 1117 | F22-Q-V16 ? #1117: dedup real C09?C20 | 6 | aplicado | `0325a085f1… → bf4219833d…` |
| 1118 | F22-Q-V16 ? #1118: GATE_EDIT_REQUIRES_AMENDMENT | 4 | aplicado | `bf4219833d… → 60f1615860…` |
| 1119 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_delivery.py excede límites: HEADER_LINE_MISSING: sin línea de cabecera de conexiones | 0 | abortado | `60f1615860… → 60f1615860…` |
| 1120 | F22-Q-V16 ? #1119: contract_sync de recuperaci?n | 3 | aplicado | `60f1615860… → 6b4ecc475d…` |
| 1121 | F22-Q-V16 ? #1121: repara anclaje GATE-PLAN | 1 | aplicado | `6b4ecc475d… → a12cd47216…` |
| 1122 | F22-Q-V16 ? #1122: alta v10 + guard + F13 m?nima | 6 | aplicado | `a12cd47216… → 69f66ea9ba…` |
| 1123 | ABORT tgd_amend: 'id' | 0 | abortado | `69f66ea9ba… → 69f66ea9ba…` |
| 1124 | F22-Q-V16 ? #1123: re-ancla PAT-FORM-CHAIN-001 | 4 | aplicado | `69f66ea9ba… → d330de332e…` |
| 1125 | F22-Q-V16 ? #1125: re-ancla PAT-FORM-CHAIN-001 (id string) | 4 | aplicado | `d330de332e… → f9ac098baf…` |
| 1126 | F22-Q-V16 ? #1126: re-ancla patrones 09752c69 | 4 | aplicado | `f9ac098baf… → cd62df51fb…` |
| 1127 | F22-Q-V16 ? #1127: ancla GATE-PLAN 1124 | 2 | aplicado | `cd62df51fb… → 9370aea980…` |
| 1128 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_amend.py excede límites: FILE_TOO_LARGE: 61516B > 61440B | 0 | abortado | `9370aea980… → 9370aea980…` |
| 1129 | F22-Q-V16 ? #1128: guard portable + patrones | 6 | aplicado | `9370aea980… → 402f9a5066…` |
| 1130 | F22-Q-V16 ? #1130: ancla GATE-PLAN 1129 | 3 | aplicado | `402f9a5066… → c176589968…` |
| 1131 | F22-Q-V16 ? #1131: alta formal v11 | 2 | aplicado | `c176589968… → 036e535915…` |
| 1132 | F22-Q-V16 ? #1132: ratificar 13 techos MURO | 4 | aplicado | `036e535915… → 7a408877ac…` |
| 1133 | F22-Q-V16 ? #1133: clasificar checks del gate | 6 | aplicado | `7a408877ac… → 2caebb3b6c…` |
| 1134 | F22-Q-V16 ? #1134: checkpoint derivado sin examen hist?rico | 5 | aplicado | `2caebb3b6c… → 587f5bedee…` |
| 1135 | F22-Q-V16 ? #1135: cerrar deudas cumplidas | 14 | aplicado | `587f5bedee… → feb05ba12a…` |
| 1136 | F22-Q-V16 ? #1136: runner consume plan y persiste TREN | 5 | aplicado | `feb05ba12a… → ed256615a4…` |
| 1137 | F22-Q-V16 ? #1137: dividir dispatch de tgd_amend | 6 | aplicado | `ed256615a4… → 6782660ac6…` |
| 1138 | F22-Q-V16 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado ba13c4a61b45… ≠ vivo 55a70502cf1c…) | 2 | aplicado | `6782660ac6… → 722ad41093…` |
| 1139 | F22-Q-V16 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `722ad41093… → 61b89033b0…` |
| 1140 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado ba13c4a61b45… ≠ vivo 55a70502cf1c…) | 2 | aplicado | `61b89033b0… → 9068e08d6f…` |
| 1141 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado ba13c4a61b45… ≠ vivo 55a70502cf1c…) | 2 | aplicado | `9068e08d6f… → 5830057ec5…` |
| 1142 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado ba13c4a61b45… ≠ vivo 55a70502cf1c…) | 2 | aplicado | `5830057ec5… → c8cce923ae…` |
| 1143 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `c8cce923ae… → 28db5bb913…` |
| 1144 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `28db5bb913… → 4cf9ffcedd…` |
| 1145 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `4cf9ffcedd… → 9584df5944…` |
| 1146 | F22-Q-V16 ? #1146: pared y puerta sobre fuente unica | 5 | aplicado | `9584df5944… → 8d9fbe1f3f…` |
| 1147 | F22-Q-V16 ? #1147: exencion ADV de re-anclo | 5 | aplicado | `8d9fbe1f3f… → 8edc1f3c7d…` |
| 1148 | F22-Q-V16 ? #1148: F16 sobre fuente dividida | 5 | aplicado | `8edc1f3c7d… → 95a9875910…` |
| 1149 | F22-Q-V16 ? #1149: limpieza automatica de sandbox | 5 | aplicado | `95a9875910… → aa320caf1d…` |
| 1150 | F22-Q-V16 ? #1150: JEV advisory en puerta | 5 | aplicado | `aa320caf1d… → c3607e32a5…` |
| 1151 | F22-Q-V16 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado 55a70502cf1c… ≠ vivo 4c8e900fa5ee…) | 2 | aplicado | `c3607e32a5… → 2b5a9f8421…` |
| 1152 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 55a70502cf1c… ≠ vivo 4c8e900fa5ee…) | 2 | aplicado | `2b5a9f8421… → 628c9c9c5c…` |
| 1153 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 55a70502cf1c… ≠ vivo 4c8e900fa5ee…) | 2 | aplicado | `628c9c9c5c… → 1aa0a9e6f9…` |
| 1154 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 55a70502cf1c… ≠ vivo 4c8e900fa5ee…) | 2 | aplicado | `1aa0a9e6f9… → d5cf5f59a2…` |
| 1155 | F22-Q-V16 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `d5cf5f59a2… → 9792cd26ed…` |
| 1156 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `9792cd26ed… → 88d3e35079…` |
| 1157 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `88d3e35079… → 29e4cf348e…` |
| 1158 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `29e4cf348e… → 9b8d76e636…` |
| 1159 | F22-Q-V16 ? #1159: cierre y estado en core | 5 | aplicado | `9b8d76e636… → f40d860ef9…` |
| 1160 | F22-Q-V16 ? #1160: faro con hard gate | 5 | aplicado | `f40d860ef9… → c0ab17c121…` |
| 1161 | F22-Q-V16 ? #1161: leyes inmutables | 5 | aplicado | `c0ab17c121… → f0aa61bb28…` |
| 1162 | F22-Q-V16 ? #1162: retiro gobernado de decisiones | 5 | aplicado | `f0aa61bb28… → 8aed6189a8…` |
| 1163 | F22-Q-V16 ? #1163: documentaci?n por GSH | 5 | aplicado | `8aed6189a8… → b31c8883c9…` |
| 1164 | F22-Q-V16 ? #1164: F4 unidad exacta | 5 | aplicado | `b31c8883c9… → e966ce4837…` |
| 1165 | F22-Q-V16 ? #1165: garant?as nativas | 5 | aplicado | `e966ce4837… → a2c94182e6…` |
| 1166 | F22-Q-V16 ? #1166: excepciones firmadas | 5 | aplicado | `a2c94182e6… → c34f6849f4…` |
| 1167 | F22-Q-V16 ? #1167: migraci?n completa de excepciones | 5 | aplicado | `c34f6849f4… → 9f50eb7eff…` |
| 1168 | F22-Q-V16 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado 4c8e900fa5ee… ≠ vivo b2b5364135ee…) | 2 | aplicado | `9f50eb7eff… → 2e49c88faf…` |
| 1169 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 4c8e900fa5ee… ≠ vivo b2b5364135ee…) | 2 | aplicado | `2e49c88faf… → 8f5c296742…` |
| 1170 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 4c8e900fa5ee… ≠ vivo b2b5364135ee…) | 2 | aplicado | `8f5c296742… → 6954c3f6a6…` |
| 1171 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 4c8e900fa5ee… ≠ vivo b2b5364135ee…) | 2 | aplicado | `6954c3f6a6… → bd099cfd60…` |
| 1172 | F22-Q-V16 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `bd099cfd60… → 8ad758434e…` |
| 1173 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `8ad758434e… → 9ba1c4b50f…` |
| 1174 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `9ba1c4b50f… → deb2bcc69f…` |
| 1175 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `deb2bcc69f… → 1e3b686686…` |
| 1176 | F22-Q-V16 ? #1176: estados epist?micos | 5 | aplicado | `1e3b686686… → 3929825e44…` |
| 1177 | F22-Q-V16 ? #1177: F3 unidad exacta | 5 | aplicado | `3929825e44… → 3aff01ee06…` |
| 1178 | F22-Q-V16 ? #1178: productor JEV v2 | 5 | aplicado | `3aff01ee06… → b6dc4fe7a9…` |
| 1179 | F22-Q-V16 ? #1179: migraci?n JEV v2 | 5 | aplicado | `b6dc4fe7a9… → 11ee8e0fcd…` |
| 1180 | F22-Q-V16 ? #1180: cerrar JEV-GATE-SIN-LECTORES | 4 | aplicado | `11ee8e0fcd… → b13d7e4568…` |
| 1181 | F22-Q-V16 ? #1181: grafo exacto | 5 | aplicado | `b13d7e4568… → d8ba4e6da4…` |
| 1182 | F22-Q-V16 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado b2b5364135ee… ≠ vivo 8a27381b3a47…) | 2 | aplicado | `d8ba4e6da4… → 83191692a7…` |
| 1183 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado b2b5364135ee… ≠ vivo 8a27381b3a47…) | 2 | aplicado | `83191692a7… → a6cd156225…` |
| 1184 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado b2b5364135ee… ≠ vivo 8a27381b3a47…) | 2 | aplicado | `a6cd156225… → 4b5976d43e…` |
| 1185 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado b2b5364135ee… ≠ vivo 8a27381b3a47…) | 2 | aplicado | `4b5976d43e… → b82f9468ac…` |
| 1186 | F22-Q-V16 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `b82f9468ac… → 7a3d6ee0a0…` |
| 1187 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `7a3d6ee0a0… → ed84023f32…` |
| 1188 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `ed84023f32… → 3f556a4df1…` |
| 1189 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `3f556a4df1… → 51c7d93a57…` |
| 1190 | F22-Q-V16 ? #1190: reconectar grafo | 5 | aplicado | `51c7d93a57… → 46622d8739…` |
| 1191 | F22-Q-V16 ? #1191: manuales y F11 real | 7 | aplicado | `46622d8739… → 69959e1921…` |
| 1192 | F22-Q-V16 ? #1192: sesiones AMEND cerradas | 5 | aplicado | `69959e1921… → 70e161f3d5…` |
| 1193 | F22-Q-V16 ? #1193: reauditor?a y cierres + sincronizaci?n de excepciones idempotente | 10 | aplicado | `70e161f3d5… → 5fdffa5c5d…` |
| 1194 | F22-Q-V16 ? #1194: F16 UTF-8 | 6 | aplicado | `5fdffa5c5d… → 2e4711e618…` |
| 1195 | F22-Q-V16 ? #1195: cierres inmutables en runner | 6 | aplicado | `2e4711e618… → 84e91c21c2…` |
| 1196 | F22-Q-V16 ? #1196: portabilidad Windows/WSL | 7 | aplicado | `84e91c21c2… → 1da9c8fa9d…` |
| 1197 | F22-Q-V16 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado 8a27381b3a47… ≠ vivo 0f9a38d739af…) | 2 | aplicado | `1da9c8fa9d… → 39fe74aca6…` |
| 1198 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 8a27381b3a47… ≠ vivo 0f9a38d739af…) | 2 | aplicado | `39fe74aca6… → 1def4e0396…` |
| 1199 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 8a27381b3a47… ≠ vivo 0f9a38d739af…) | 2 | aplicado | `1def4e0396… → ccc8c68cbc…` |
| 1200 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 8a27381b3a47… ≠ vivo 0f9a38d739af…) | 2 | aplicado | `ccc8c68cbc… → 7e75db92dc…` |
| 1201 | F22-Q-V16 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `7e75db92dc… → 74d259fea5…` |
| 1202 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `74d259fea5… → 6c8ae796a6…` |
| 1203 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `6c8ae796a6… → 6954ad6f4e…` |
| 1204 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `6954ad6f4e… → c9ceab0ca4…` |
| 1205 | F22-Q-V16 ? #1205: cach? determinista | 8 | aplicado | `c9ceab0ca4… → be36a0d462…` |
| 1206 | F22-Q-V16 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado 0f9a38d739af… ≠ vivo 791a07e60729…) | 2 | aplicado | `be36a0d462… → 930e999a84…` |
| 1207 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 0f9a38d739af… ≠ vivo 791a07e60729…) | 2 | aplicado | `930e999a84… → bbecaf364d…` |
| 1208 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 0f9a38d739af… ≠ vivo 791a07e60729…) | 2 | aplicado | `bbecaf364d… → 4152d2d6f5…` |
| 1209 | F22-Q-V16 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 0f9a38d739af… ≠ vivo 791a07e60729…) | 2 | aplicado | `4152d2d6f5… → 78a39b2e03…` |
| 1210 | F22-Q-V16 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `78a39b2e03… → e9d72a2cd6…` |
| 1211 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `e9d72a2cd6… → e8fafc3d35…` |
| 1212 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `e8fafc3d35… → a15a9b15e5…` |
| 1213 | F22-Q-V16 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `a15a9b15e5… → 19933a6c45…` |
| 1214 | F22-Q-V16 ? #1214: D5 Merkle RFC 6962 | 7 | aplicado | `19933a6c45… → 7ef20006ad…` |
| 1215 | F22-Q-V16 ? #1215: orden D5/manifiesto | 5 | aplicado | `7ef20006ad… → 0a10e68169…` |
| 1216 | F22-Q-V16 ? #1216: doble de coherencia del gate | 7 | aplicado | `0a10e68169… → a29e70ccc5…` |
| 1217 | F22-Q-V16 ? #1217: anclaje GSH de capacidades | 7 | aplicado | `a29e70ccc5… → fbb11035df…` |
| 1218 | F22-Q-V16 ? #1218: cierre de deudas por techo A13-N06 | 7 | aplicado | `fbb11035df… → 2381bb1661…` |
| 1219 | F22-Q-V16 ? #1219: clasificaci?n can?nica del gate | 5 | aplicado | `2381bb1661… → 5bff13f538…` |
| 1220 | F22-Q-V16 ? #1220: criterios visibles en impacto | 6 | aplicado | `5bff13f538… → 60ce8fbe09…` |
| 1221 | F22-Q-V16 ? #1221: whitelist ANTI-HARDCODEO | 6 | aplicado | `60ce8fbe09… → 6d1947509f…` |
| 1222 | F22-Q-V16 ? #1222: auditor?a prospectiva por tarea | 7 | aplicado | `6d1947509f… → cb71b617fd…` |
| 1223 | F22-Q-V16 ? #1223: recuperaci?n H06 y ciclo 187 | 7 | aplicado | `cb71b617fd… → f49b918c19…` |
| 1224 | F22-Q-V16 ? #1224: reconciliar MURO y ciclo 187 | 4 | aplicado | `f49b918c19… → 8fe2b23603…` |
| 1225 | F22-Q-V16 ? #1225: reconciliar 732-DU y ciclo 188 | 4 | aplicado | `8fe2b23603… → 03cc23388a…` |
| 1226 | F22-Q-V16 ? #1226: corregir F4 evidencia | 6 | aplicado | `03cc23388a… → 5758aaf6b6…` |
| 1227 | F22-Q-V16 ? #1227: reconciliar V82 y reintento 189 | 4 | aplicado | `5758aaf6b6… → 01e3b2dece…` |
| 1228 | F22-Q-V16 ? #1228: reconciliar impacto/F21 y ciclo 190 | 5 | aplicado | `01e3b2dece… → c841e35625…` |
| 1229 | F22-Q-V16 ? #1229: guard AGENTS y ciclo 191 | 3 | aplicado | `c841e35625… → 03979c0a23…` |
| 1230 | F22-Q-V16 ? #1230: ADR cierre H11 y ciclo 192 | 4 | aplicado | `03979c0a23… → c540cdf5d0…` |
| 1231 | F22-Q-V16 ? #1231: cierre H11 y ciclo 193 | 5 | aplicado | `c540cdf5d0… → af54b7b008…` |
| 1232 | F22-Q-V16 ? #1232: n?cleo schema/spec y ciclo 194 | 7 | aplicado | `af54b7b008… → ffc772697a…` |
| 1233 | F22-Q-V16 ? #1233: techos vigentes y ciclo 195 | 7 | aplicado | `ffc772697a… → d1de866da9…` |
| 1234 | F22-Q-V17 ? #1234: sandbox temporal, custodia selectiva y runner honesto | 5 | aplicado | `d1de866da9… → ce93b25a65…` |
| 1235 | F22-Q-V18 ? #1235: H25 refutado por AST y cierre de deuda | 6 | aplicado | `ce93b25a65… → ce54b39a8c…` |
| 1236 | F22-Q-V19 ? #1236: deudas firmadas por estado y cierre 732-DU | 6 | aplicado | `ce54b39a8c… → 123a5195d2…` |
| 1237 | F22-Q-V20 ? #1237: re-anclar hashes PATTERN tras schema v13 | 7 | aplicado | `123a5195d2… → 2de22c5608…` |
| 1238 | F22-Q-V21 ? #1238: formas AST completas y cierre PATTERN-SIN-FORMAS | 7 | aplicado | `2de22c5608… → 91b6ebbcca…` |
| 1239 | F22-Q-V22 ? #1239: PATTERN completo y veredictos individuales | 7 | aplicado | `91b6ebbcca… → e8bc4cb1dd…` |
| 1240 | F22-Q-V23 ? #1240: impacto s?lo de especificaciones aplicadas | 7 | aplicado | `e8bc4cb1dd… → 27701e9887…` |
| 1241 | F22-Q-V24 ? #1241: correcciones append-only de tareas | 8 | aplicado | `27701e9887… → b7390fbd2c…` |
| 1242 | F22-Q-V25 ? #1242: F4 prueba el parche real | 5 | aplicado | `b7390fbd2c… → 3c691c77b6…` |
| 1243 | F22-Q-V26 ? #1243: cerrar V82 por contexto | 6 | aplicado | `3c691c77b6… → 69bbf74c44…` |
| 1244 | F22-Q-V27 ? #1244: ADR de bloques append-only | 8 | aplicado | `69bbf74c44… → 861d5a2c72…` |
| 1245 | F22-Q-V28 ? #1245: cerrar residual H8 | 6 | aplicado | `861d5a2c72… → 4a12f451d6…` |
| 1246 | F1-RUNNER #1246: gobernanza integral del tren, cierre tras gate doble, proof contractual, rollback real y presupuesto de contexto persistido | 5 | aplicado | `4a12f451d6… → 9a14d43823…` |
| 1247 | F22-Q-V29 · #1247: hotfix append-only del runner #1246; regex H4, clasificador gate y cierre de incidencia SIN-FASE | 5 | aplicado | `9a14d43823… → 5ec4742ab4…` |
| 1248 | F1-CONTEXTO #1248: proyecciones canónicas token-aware de faro y preflight sin ocultar veredictos ni denominadores | 5 | aplicado | `5ec4742ab4… → 31d0c7a35d…` |
| 1249 | F22-Q-V29 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #270, validada contra el código local — changeset por la puerta) | 2 | aplicado | `31d0c7a35d… → 6dc05d470f…` |
| 1250 | F22-Q-V30 · #1250: hotfix append-only de contexto #1248; JSON acotado al validador y cierre SIN-FASE | 5 | aplicado | `6dc05d470f… → efa91e5f42…` |
| 1251 | F22-Q-V30 ? #1251: variante de recuperaci?n PATTERN para #1248 sin relajar el patr?n estricto 449 | 5 | aplicado | `efa91e5f42… → 257a188b85…` |
| 1252 | F22-Q-V31 · causa 2: OBS-1 y entrega con aplicación y denominador reales | 5 | aplicado | `257a188b85… → 484f7d03d1…` |
| 1253 | F22-Q-V32 · causa 3: EXC-TECHO-ENFORCEMENT fail-closed si falta | 5 | aplicado | `484f7d03d1… → 5653aeb755…` |
| 1254 | F22-Q-V33 · causa 4: inventario con nid/ciclo derivados y perímetro denominado | 4 | aplicado | `5653aeb755… → d2525faffa…` |
| 1255 | F22-Q-V34 · causa 5: supersedes append-only CIERRE_1224..1228 | 4 | aplicado | `d2525faffa… → ef7a92fb88…` |
| 1256 | F22-Q-V35 · causa 6: JEV V2 con TTL/HTTP/modelo/complementariedad fail-closed | 5 | aplicado | `ef7a92fb88… → 1f7453dbe3…` |
| 1257 | F22-Q-V36 · hotfix #1257: migración JEV V2 dentro del amend | 5 | aplicado | `1f7453dbe3… → b83acf4a46…` |
| 1258 | F22-Q-V36 · #1258: revalidación PATTERN tras drift de tgd_amend | 5 | aplicado | `b83acf4a46… → 3f28a8500d…` |
| 1259 | F22-Q-V38 · #1259: compatibilidad del runner con cierres legacy y registro F4 | 5 | aplicado | `3f28a8500d… → 0ecb029a00…` |
| 1260 | F22-Q-V40 · #1260: runner reconoce TREN nuevo vacío al derivar ciclo | 5 | aplicado | `0ecb029a00… → 7b628d0e58…` |
| 1261 | F22-Q-V41 · #1261 causa 7: reconciliar H15/entorno y umbrales HSM 10^4 vs 10^5; nombre exacto de la variable: TGD_CLAVE_RAIZ | 5 | aplicado | `7b628d0e58… → 355c68d985…` |
| 1262 | F22-Q-V42 · integración CORE real v15 y backfill CONTROL 69/17 | 7 | aplicado | `355c68d985… → 131f9dd2f5…` |
| 1263 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_amend.py excede límites: CONTRACT_FANOUT_EXCEEDED: 9 > 8 | 0 | abortado | `131f9dd2f5… → 131f9dd2f5…` |
| 1264 | F22-Q-V43 · JEV V2 RAG acotado al agente: el resumen global del dataset bajaba la confidence a 0.1 y producía JEV_NO_VERIFICADO; acotado al agente sube a 0.9 y emite advisory PASA con receipt real | 4 | aplicado | `131f9dd2f5… → b07630fbc9…` |
| 1265 | F22-Q-V43 · anclar TAREA-CICLO-1264 al eslabón JEV RAG acotado y declarar Parte 0 para GATE-PLAN | 4 | aplicado | `b07630fbc9… → 7fc4e63840…` |
| 1266 | F22-Q-V43 · cerrar anclaje de tareas 1265 y 1266 y Parte 0 del ciclo 220 | 3 | aplicado | `7fc4e63840… → 4ec263ea72…` |
| 1267 | F22-Q-V43 · retirar arista TAREA-CICLO-1264 -> ADR-JEV-RAG-1263 (extremo no declarado, H06) y anclar tarea 1267 | 4 | aplicado | `4ec263ea72… → 10094b3b8f…` |
| 1268 | ABORT tgd_amend: DEBT_INEXISTENTE: DEUDA-MURO-13-TECHOS | 0 | abortado | `10094b3b8f… → 10094b3b8f…` |
| 1269 | ABORT tgd_amend: TASK_CHANGESET_NO_APLICADO:TAREA-CICLO-1268:1268 | 0 | abortado | `10094b3b8f… → 10094b3b8f…` |
| 1270 | F22-Q-V43 · cerrar deudas V7-CICLO-REGISTRO y H18 con evidencia medida; actualizar MURO-13-TECHOS a 7 vigentes | 6 | aplicado | `10094b3b8f… → eed1b3adef…` |
| 1271 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #271, validada contra el código local — changeset por la puerta) | 2 | aplicado | `eed1b3adef… → 3c416f463b…` |
| 1272 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #272, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3c416f463b… → 11ea0cd718…` |
| 1273 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #273, validada contra el código local — changeset por la puerta) | 2 | aplicado | `11ea0cd718… → 947c1b3f44…` |
| 1274 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #274, validada contra el código local — changeset por la puerta) | 2 | aplicado | `947c1b3f44… → 9f2a52622a…` |
| 1275 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #275, validada contra el código local — changeset por la puerta) | 2 | aplicado | `9f2a52622a… → ff8e660ee5…` |
| 1276 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #276, validada contra el código local — changeset por la puerta) | 2 | aplicado | `ff8e660ee5… → 548cdc7069…` |
| 1277 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #277, validada contra el código local — changeset por la puerta) | 2 | aplicado | `548cdc7069… → 9851e0a175…` |
| 1278 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #278, validada contra el código local — changeset por la puerta) | 2 | aplicado | `9851e0a175… → 870197f319…` |
| 1279 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #279, validada contra el código local — changeset por la puerta) | 2 | aplicado | `870197f319… → 0156a53ce8…` |
| 1280 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #280, validada contra el código local — changeset por la puerta) | 2 | aplicado | `0156a53ce8… → e3ce965a87…` |
| 1281 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #281, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e3ce965a87… → e3fd44c1c1…` |
| 1282 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #282, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e3fd44c1c1… → 49fe6ff50c…` |
| 1283 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #283, validada contra el código local — changeset por la puerta) | 2 | aplicado | `49fe6ff50c… → f382add1c7…` |
| 1284 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #284, validada contra el código local — changeset por la puerta) | 2 | aplicado | `f382add1c7… → 7fd310289e…` |
| 1285 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #285, validada contra el código local — changeset por la puerta) | 2 | aplicado | `7fd310289e… → c214f738b4…` |
| 1286 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #286, validada contra el código local — changeset por la puerta) | 2 | aplicado | `c214f738b4… → 38ea89dc14…` |
| 1287 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #287, validada contra el código local — changeset por la puerta) | 2 | aplicado | `38ea89dc14… → 7455905364…` |
| 1288 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #288, validada contra el código local — changeset por la puerta) | 2 | aplicado | `7455905364… → 043cbcd3ea…` |
| 1289 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #289, validada contra el código local — changeset por la puerta) | 2 | aplicado | `043cbcd3ea… → af89d308b7…` |
| 1290 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #290, validada contra el código local — changeset por la puerta) | 2 | aplicado | `af89d308b7… → d055151971…` |
| 1291 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #291, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d055151971… → cbe040fc1f…` |
| 1292 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #292, validada contra el código local — changeset por la puerta) | 2 | aplicado | `cbe040fc1f… → c18f8a1e23…` |
| 1293 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #293, validada contra el código local — changeset por la puerta) | 2 | aplicado | `c18f8a1e23… → dda7e036e6…` |
| 1294 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #294, validada contra el código local — changeset por la puerta) | 2 | aplicado | `dda7e036e6… → c7a2d2eb06…` |
| 1295 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #295, validada contra el código local — changeset por la puerta) | 2 | aplicado | `c7a2d2eb06… → a3f0a7dfb3…` |
| 1296 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #296, validada contra el código local — changeset por la puerta) | 2 | aplicado | `a3f0a7dfb3… → 656afbfa23…` |
| 1297 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #297, validada contra el código local — changeset por la puerta) | 2 | aplicado | `656afbfa23… → d19df110fc…` |
| 1298 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #298, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d19df110fc… → 9de70f5c3c…` |
| 1299 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #299, validada contra el código local — changeset por la puerta) | 2 | aplicado | `9de70f5c3c… → 5429343d17…` |
| 1300 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #300, validada contra el código local — changeset por la puerta) | 2 | aplicado | `5429343d17… → 98bed8d482…` |
| 1301 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #301, validada contra el código local — changeset por la puerta) | 2 | aplicado | `98bed8d482… → 0e674f6f6c…` |
| 1302 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #302, validada contra el código local — changeset por la puerta) | 2 | aplicado | `0e674f6f6c… → 3fcd78ef58…` |
| 1303 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #303, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3fcd78ef58… → e3d79b2be2…` |
| 1304 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #304, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e3d79b2be2… → 0d4e6c384d…` |
| 1305 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #305, validada contra el código local — changeset por la puerta) | 2 | aplicado | `0d4e6c384d… → 800cdac53a…` |
| 1306 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #306, validada contra el código local — changeset por la puerta) | 2 | aplicado | `800cdac53a… → fcb79cbcd2…` |
| 1307 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #307, validada contra el código local — changeset por la puerta) | 2 | aplicado | `fcb79cbcd2… → ad617bfe1c…` |
| 1308 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #308, validada contra el código local — changeset por la puerta) | 2 | aplicado | `ad617bfe1c… → e904b6e1c0…` |
| 1309 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #309, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e904b6e1c0… → 2bdd4f6169…` |
| 1310 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #310, validada contra el código local — changeset por la puerta) | 2 | aplicado | `2bdd4f6169… → 7058b129ef…` |
| 1311 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #311, validada contra el código local — changeset por la puerta) | 2 | aplicado | `7058b129ef… → fe8e075e87…` |
| 1312 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #312, validada contra el código local — changeset por la puerta) | 2 | aplicado | `fe8e075e87… → 3603e381a0…` |
| 1313 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #313, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3603e381a0… → 32d087b54c…` |
| 1314 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #314, validada contra el código local — changeset por la puerta) | 2 | aplicado | `32d087b54c… → aacc8fcf0b…` |
| 1315 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #315, validada contra el código local — changeset por la puerta) | 2 | aplicado | `aacc8fcf0b… → 027f917b67…` |
| 1316 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #316, validada contra el código local — changeset por la puerta) | 2 | aplicado | `027f917b67… → 8494424cd6…` |
| 1317 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #317, validada contra el código local — changeset por la puerta) | 2 | aplicado | `8494424cd6… → 7f2581352c…` |
| 1318 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #318, validada contra el código local — changeset por la puerta) | 2 | aplicado | `7f2581352c… → 04ae87226f…` |
| 1319 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #319, validada contra el código local — changeset por la puerta) | 2 | aplicado | `04ae87226f… → 3dec22f404…` |
| 1320 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #320, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3dec22f404… → f015ccdbc6…` |
| 1321 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #321, validada contra el código local — changeset por la puerta) | 2 | aplicado | `f015ccdbc6… → 06d846d9cf…` |
| 1322 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #322, validada contra el código local — changeset por la puerta) | 2 | aplicado | `06d846d9cf… → 3296ea7195…` |
| 1323 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #323, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3296ea7195… → d0554fb2be…` |
| 1324 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #324, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d0554fb2be… → 93b5a09548…` |
| 1325 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #325, validada contra el código local — changeset por la puerta) | 2 | aplicado | `93b5a09548… → b292c0a377…` |
| 1326 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #326, validada contra el código local — changeset por la puerta) | 2 | aplicado | `b292c0a377… → 51b68ddfc7…` |
| 1327 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #327, validada contra el código local — changeset por la puerta) | 2 | aplicado | `51b68ddfc7… → 0e490a6257…` |
| 1328 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #328, validada contra el código local — changeset por la puerta) | 2 | aplicado | `0e490a6257… → bcb70f8349…` |
| 1329 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #329, validada contra el código local — changeset por la puerta) | 2 | aplicado | `bcb70f8349… → fad2418587…` |
| 1330 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #330, validada contra el código local — changeset por la puerta) | 2 | aplicado | `fad2418587… → 6def30a4a9…` |
| 1331 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #331, validada contra el código local — changeset por la puerta) | 2 | aplicado | `6def30a4a9… → 985b7d9ea8…` |
| 1332 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #332, validada contra el código local — changeset por la puerta) | 2 | aplicado | `985b7d9ea8… → 576066de7d…` |
| 1333 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #333, validada contra el código local — changeset por la puerta) | 2 | aplicado | `576066de7d… → 854fa5f708…` |
| 1334 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #334, validada contra el código local — changeset por la puerta) | 2 | aplicado | `854fa5f708… → ea3d5355a2…` |
| 1335 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #335, validada contra el código local — changeset por la puerta) | 2 | aplicado | `ea3d5355a2… → 1dc2eefc6b…` |
| 1336 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #336, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1dc2eefc6b… → dfb24a529a…` |
| 1337 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #337, validada contra el código local — changeset por la puerta) | 2 | aplicado | `dfb24a529a… → 2e96d2740a…` |
| 1338 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #338, validada contra el código local — changeset por la puerta) | 2 | aplicado | `2e96d2740a… → edde3d9a02…` |
| 1339 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #339, validada contra el código local — changeset por la puerta) | 2 | aplicado | `edde3d9a02… → e879828bd1…` |
| 1340 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #340, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e879828bd1… → 1cecac3724…` |
| 1341 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #341, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1cecac3724… → 3ea6e48f2d…` |
| 1342 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #342, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3ea6e48f2d… → 1fd9712abd…` |
| 1343 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #343, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1fd9712abd… → 293ebccfed…` |
| 1344 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #344, validada contra el código local — changeset por la puerta) | 2 | aplicado | `293ebccfed… → b3119a37a2…` |
| 1345 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #345, validada contra el código local — changeset por la puerta) | 2 | aplicado | `b3119a37a2… → fc44302068…` |
| 1346 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #346, validada contra el código local — changeset por la puerta) | 2 | aplicado | `fc44302068… → d079c9f777…` |
| 1347 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #347, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d079c9f777… → fd54b29f3e…` |
| 1348 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #348, validada contra el código local — changeset por la puerta) | 2 | aplicado | `fd54b29f3e… → 0d8142dc3c…` |
| 1349 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #349, validada contra el código local — changeset por la puerta) | 2 | aplicado | `0d8142dc3c… → ff984623e4…` |
| 1350 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #350, validada contra el código local — changeset por la puerta) | 2 | aplicado | `ff984623e4… → d5923340db…` |
| 1351 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #351, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d5923340db… → a0d920e4eb…` |
| 1352 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #352, validada contra el código local — changeset por la puerta) | 2 | aplicado | `a0d920e4eb… → 742a645c93…` |
| 1353 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #353, validada contra el código local — changeset por la puerta) | 2 | aplicado | `742a645c93… → 684756c8ab…` |
| 1354 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #354, validada contra el código local — changeset por la puerta) | 2 | aplicado | `684756c8ab… → 00910bf2ab…` |
| 1355 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #355, validada contra el código local — changeset por la puerta) | 2 | aplicado | `00910bf2ab… → 4f5a16f37f…` |
| 1356 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #356, validada contra el código local — changeset por la puerta) | 2 | aplicado | `4f5a16f37f… → de8769bd15…` |
| 1357 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #357, validada contra el código local — changeset por la puerta) | 2 | aplicado | `de8769bd15… → d696b5e3f4…` |
| 1358 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #358, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d696b5e3f4… → 8652e905ab…` |
| 1359 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #359, validada contra el código local — changeset por la puerta) | 2 | aplicado | `8652e905ab… → 4a9107aee8…` |
| 1360 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #360, validada contra el código local — changeset por la puerta) | 2 | aplicado | `4a9107aee8… → 995e97479a…` |
| 1361 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #361, validada contra el código local — changeset por la puerta) | 2 | aplicado | `995e97479a… → b818a5ccc5…` |
| 1362 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #362, validada contra el código local — changeset por la puerta) | 2 | aplicado | `b818a5ccc5… → 6079c0e2b5…` |
| 1363 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #363, validada contra el código local — changeset por la puerta) | 2 | aplicado | `6079c0e2b5… → 322d30ffd0…` |
| 1364 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #364, validada contra el código local — changeset por la puerta) | 2 | aplicado | `322d30ffd0… → 9159993f6c…` |
| 1365 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #365, validada contra el código local — changeset por la puerta) | 2 | aplicado | `9159993f6c… → e58e54068a…` |
| 1366 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #366, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e58e54068a… → 368d123a4d…` |
| 1367 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #367, validada contra el código local — changeset por la puerta) | 2 | aplicado | `368d123a4d… → 7ea0c11be5…` |
| 1368 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #368, validada contra el código local — changeset por la puerta) | 2 | aplicado | `7ea0c11be5… → 9b6c670883…` |
| 1369 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #369, validada contra el código local — changeset por la puerta) | 2 | aplicado | `9b6c670883… → ed50cab45f…` |
| 1370 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #370, validada contra el código local — changeset por la puerta) | 2 | aplicado | `ed50cab45f… → 462fd09dcc…` |
| 1371 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #371, validada contra el código local — changeset por la puerta) | 2 | aplicado | `462fd09dcc… → 8fb5edd71e…` |
| 1372 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #372, validada contra el código local — changeset por la puerta) | 2 | aplicado | `8fb5edd71e… → 783b429103…` |
| 1373 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #373, validada contra el código local — changeset por la puerta) | 2 | aplicado | `783b429103… → 2b2101dce1…` |
| 1374 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #374, validada contra el código local — changeset por la puerta) | 2 | aplicado | `2b2101dce1… → 6e3aea3c14…` |
| 1375 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #375, validada contra el código local — changeset por la puerta) | 2 | aplicado | `6e3aea3c14… → bcc830338f…` |
| 1376 | F22-Q-V43 · F16 arbiter: PAT-FORM-CHAIN-001 gana la variante [] (propuesta #376, validada contra el código local — changeset por la puerta) | 2 | aplicado | `bcc830338f… → 7b0a7e9f35…` |
| 1377 | F22-Q-V43 · F16 arbiter: PAT-FORM-DECRET-004 gana la variante [] (propuesta #377, validada contra el código local — changeset por la puerta) | 2 | aplicado | `7b0a7e9f35… → 6b816f575d…` |
| 1378 | F22-Q-V43 · F16 arbiter: PAT-FORM-EXPECTHASH-003 gana la variante [] (propuesta #378, validada contra el código local — changeset por la puerta) | 2 | aplicado | `6b816f575d… → 524c45908c…` |
| 1379 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #379, validada contra el código local — changeset por la puerta) | 2 | aplicado | `524c45908c… → 3570b16a9a…` |
| 1380 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #381, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3570b16a9a… → 5467751e94…` |
| 1381 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #382, validada contra el código local — changeset por la puerta) | 2 | aplicado | `5467751e94… → c96186a0b3…` |
| 1382 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #383, validada contra el código local — changeset por la puerta) | 2 | aplicado | `c96186a0b3… → 1163df3741…` |
| 1383 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #384, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1163df3741… → 705dfe5ac3…` |
| 1384 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #385, validada contra el código local — changeset por la puerta) | 2 | aplicado | `705dfe5ac3… → 6f0abe5c01…` |
| 1385 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #386, validada contra el código local — changeset por la puerta) | 2 | aplicado | `6f0abe5c01… → d30f701071…` |
| 1386 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #387, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d30f701071… → d3ba51f155…` |
| 1387 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #388, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d3ba51f155… → 03aa36a7bb…` |
| 1388 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #389, validada contra el código local — changeset por la puerta) | 2 | aplicado | `03aa36a7bb… → cae8d86b99…` |
| 1389 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #390, validada contra el código local — changeset por la puerta) | 2 | aplicado | `cae8d86b99… → 1a57c6f530…` |
| 1390 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #391, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1a57c6f530… → 8ca2485fc2…` |
| 1391 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #392, validada contra el código local — changeset por la puerta) | 2 | aplicado | `8ca2485fc2… → cd656a6723…` |
| 1392 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #393, validada contra el código local — changeset por la puerta) | 2 | aplicado | `cd656a6723… → 652b6bd91d…` |
| 1393 | F22-Q-V43 · F16 arbiter: 449 gana la variante [] (propuesta #394, validada contra el código local — changeset por la puerta) | 2 | aplicado | `652b6bd91d… → c17dda457d…` |
| 1394 | F22-Q-V44 · reparar el arbitro de patrones: no regenerar propuestas de variante ya arbitradas (MURO-ARBITER-PATRONES-220) | 5 | aplicado | `c17dda457d… → 0d59fa4e4a…` |
| 1395 | F22-Q-V44 · reparar deadlock: anclar las 120 tareas del bucle de arbitraje (1274-1393) para GATE-PLAN | 3 | aplicado | `0d59fa4e4a… → c2145c0dc4…` |
| 1396 | F22-Q-V44 · anclar TAREA-CICLO-1395 al changeset de reparacion y cerrar GATE-PLAN | 3 | aplicado | `c2145c0dc4… → 1aa4129624…` |
| 1397 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP — marcado requiere_revalidacion=1 (hash citado c6fd0ebaabb2… ≠ vivo 21d6e508e07b…) | 2 | aplicado | `1aa4129624… → bf74549776…` |
| 1398 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-RECOVERY-1251 — marcado requiere_revalidacion=1 (hash citado c6fd0ebaabb2… ≠ vivo 21d6e508e07b…) | 2 | aplicado | `bf74549776… → 4a902a0246…` |
| 1399 | F22-Q-V44 · reparar el race del arbiter: el amend coteja el GSH vivo de ssot_meta, no el snapshot CHECKPOINT_VERAZ | 5 | aplicado | `4a902a0246… → 108b7c774c…` |
| 1400 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado c6fd0ebaabb2… ≠ vivo 0074bb6d3058…) | 2 | aplicado | `108b7c774c… → 6c863b86e5…` |
| 1401 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado c6fd0ebaabb2… ≠ vivo 0074bb6d3058…) | 2 | aplicado | `6c863b86e5… → fa6d796be6…` |
| 1402 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado c6fd0ebaabb2… ≠ vivo 0074bb6d3058…) | 2 | aplicado | `fa6d796be6… → c5106c5c85…` |
| 1403 | F22-Q-V44 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado c6fd0ebaabb2… ≠ vivo 0074bb6d3058…) | 2 | aplicado | `c5106c5c85… → aa81d36bea…` |
| 1404 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `aa81d36bea… → 343bed8cd2…` |
| 1405 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-SPEC-RECOVERY-1251 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `343bed8cd2… → a8271b8e82…` |
| 1406 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `a8271b8e82… → 38a9e32758…` |
| 1407 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `38a9e32758… → 3bb6dc848e…` |
| 1408 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `3bb6dc848e… → b60eb4f410…` |
| 1409 | F22-Q-V44 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `b60eb4f410… → 0984451306…` |
| 1410 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #395, validada contra el código local — changeset por la puerta) | 2 | aplicado | `0984451306… → cd936aeece…` |
| 1411 | F22-Q-V44 · arbiter: marcar la propuesta aceptada antes del amend para que la guarda no regenere la variante | 5 | aplicado | `cd936aeece… → e5edcd7313…` |
| 1412 | F22-Q-V44 · arbitro: derivar verif_paso del registro para no divergir del patron 449 | 5 | aplicado | `e5edcd7313… → 4318bad554…` |
| 1413 | F22-Q-V44 · PATTERN: una propuesta aceptada cubre el faltante si la forma canonica ya lo exige (ops historicas sin verif_paso) | 5 | aplicado | `4318bad554… → 449d1d8955…` |
| 1414 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #396, validada contra el código local — changeset por la puerta) | 2 | aplicado | `449d1d8955… → 1dda297973…` |
| 1415 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #397, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1dda297973… → f6d80be894…` |
| 1416 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #398, validada contra el código local — changeset por la puerta) | 2 | aplicado | `f6d80be894… → 68733a66d9…` |
| 1417 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #399, validada contra el código local — changeset por la puerta) | 2 | aplicado | `68733a66d9… → 6b6c85dcd4…` |
| 1418 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #400, validada contra el código local — changeset por la puerta) | 2 | aplicado | `6b6c85dcd4… → 41ad439190…` |
| 1419 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #401, validada contra el código local — changeset por la puerta) | 2 | aplicado | `41ad439190… → 6fa468bfa1…` |
| 1420 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #402, validada contra el código local — changeset por la puerta) | 2 | aplicado | `6fa468bfa1… → 8e92851806…` |
| 1421 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #403, validada contra el código local — changeset por la puerta) | 2 | aplicado | `8e92851806… → 5a24fb1976…` |
| 1422 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #404, validada contra el código local — changeset por la puerta) | 2 | aplicado | `5a24fb1976… → 253cdfd640…` |
| 1423 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #405, validada contra el código local — changeset por la puerta) | 2 | aplicado | `253cdfd640… → 41f30d09a4…` |
| 1424 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #406, validada contra el código local — changeset por la puerta) | 2 | aplicado | `41f30d09a4… → c92ac8d461…` |
| 1425 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #407, validada contra el código local — changeset por la puerta) | 2 | aplicado | `c92ac8d461… → b59a6f47fb…` |
| 1426 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #408, validada contra el código local — changeset por la puerta) | 2 | aplicado | `b59a6f47fb… → 6d61935aed…` |
| 1427 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #409, validada contra el código local — changeset por la puerta) | 2 | aplicado | `6d61935aed… → 881baba213…` |
| 1428 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #410, validada contra el código local — changeset por la puerta) | 2 | aplicado | `881baba213… → c5b5d7a7c1…` |
| 1429 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #411, validada contra el código local — changeset por la puerta) | 2 | aplicado | `c5b5d7a7c1… → 58c3437f51…` |
| 1430 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #412, validada contra el código local — changeset por la puerta) | 2 | aplicado | `58c3437f51… → f23a033d90…` |
| 1431 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #413, validada contra el código local — changeset por la puerta) | 2 | aplicado | `f23a033d90… → 88001e89d6…` |
| 1432 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #414, validada contra el código local — changeset por la puerta) | 2 | aplicado | `88001e89d6… → 7f24e9a94e…` |
| 1433 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #415, validada contra el código local — changeset por la puerta) | 2 | aplicado | `7f24e9a94e… → 92c1e6cb7f…` |
| 1434 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #416, validada contra el código local — changeset por la puerta) | 2 | aplicado | `92c1e6cb7f… → d66dd3daaa…` |
| 1435 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #417, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d66dd3daaa… → 42910e35a5…` |
| 1436 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #418, validada contra el código local — changeset por la puerta) | 2 | aplicado | `42910e35a5… → aae6f452be…` |
| 1437 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #419, validada contra el código local — changeset por la puerta) | 2 | aplicado | `aae6f452be… → 843c5133a1…` |
| 1438 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #420, validada contra el código local — changeset por la puerta) | 2 | aplicado | `843c5133a1… → 17d3ced3b9…` |
| 1439 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #421, validada contra el código local — changeset por la puerta) | 2 | aplicado | `17d3ced3b9… → a54071240c…` |
| 1440 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #422, validada contra el código local — changeset por la puerta) | 2 | aplicado | `a54071240c… → 7e7e333766…` |
| 1441 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #423, validada contra el código local — changeset por la puerta) | 2 | aplicado | `7e7e333766… → 0467b591bc…` |
| 1442 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #424, validada contra el código local — changeset por la puerta) | 2 | aplicado | `0467b591bc… → 2f35f9dca4…` |
| 1443 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #425, validada contra el código local — changeset por la puerta) | 2 | aplicado | `2f35f9dca4… → 41fc422918…` |
| 1444 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #426, validada contra el código local — changeset por la puerta) | 2 | aplicado | `41fc422918… → 39fe1f7000…` |
| 1445 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #427, validada contra el código local — changeset por la puerta) | 2 | aplicado | `39fe1f7000… → e0cdee727e…` |
| 1446 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #428, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e0cdee727e… → a4f1894306…` |
| 1447 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #429, validada contra el código local — changeset por la puerta) | 2 | aplicado | `a4f1894306… → 67232f6dbe…` |
| 1448 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #430, validada contra el código local — changeset por la puerta) | 2 | aplicado | `67232f6dbe… → ea73dd3d64…` |
| 1449 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #431, validada contra el código local — changeset por la puerta) | 2 | aplicado | `ea73dd3d64… → d71beb979e…` |
| 1450 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #432, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d71beb979e… → d5e72ee709…` |
| 1451 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #433, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d5e72ee709… → 1984fb3a5e…` |
| 1452 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #434, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1984fb3a5e… → 7fd18c6f4c…` |
| 1453 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #435, validada contra el código local — changeset por la puerta) | 2 | aplicado | `7fd18c6f4c… → d37a384a3a…` |
| 1454 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #436, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d37a384a3a… → 36a73e1af3…` |
| 1455 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #437, validada contra el código local — changeset por la puerta) | 2 | aplicado | `36a73e1af3… → 606d08a607…` |
| 1456 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #438, validada contra el código local — changeset por la puerta) | 2 | aplicado | `606d08a607… → 80692b5181…` |
| 1457 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #439, validada contra el código local — changeset por la puerta) | 2 | aplicado | `80692b5181… → 592a353e16…` |
| 1458 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #440, validada contra el código local — changeset por la puerta) | 2 | aplicado | `592a353e16… → 8571431d5f…` |
| 1459 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #441, validada contra el código local — changeset por la puerta) | 2 | aplicado | `8571431d5f… → e7943b6dc2…` |
| 1460 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #442, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e7943b6dc2… → e836352287…` |
| 1461 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #443, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e836352287… → 362430d588…` |
| 1462 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #444, validada contra el código local — changeset por la puerta) | 2 | aplicado | `362430d588… → 2cb2b945a7…` |
| 1463 | F22-Q-V44 · F16 arbiter: 449 gana la variante [] (propuesta #445, validada contra el código local — changeset por la puerta) | 2 | aplicado | `2cb2b945a7… → d02b2ad68c…` |
| 1464 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #446, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d02b2ad68c… → 7b3bc2fab8…` |
| 1465 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #447, validada contra el código local — changeset por la puerta) | 2 | aplicado | `7b3bc2fab8… → 3e9eae52ca…` |
| 1466 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #448, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3e9eae52ca… → 87442be491…` |
| 1467 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #449, validada contra el código local — changeset por la puerta) | 2 | aplicado | `87442be491… → 7fddc26773…` |
| 1468 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #450, validada contra el código local — changeset por la puerta) | 2 | aplicado | `7fddc26773… → 90276fda57…` |
| 1469 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #451, validada contra el código local — changeset por la puerta) | 2 | aplicado | `90276fda57… → 73eb477684…` |
| 1470 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #452, validada contra el código local — changeset por la puerta) | 2 | aplicado | `73eb477684… → 5e68ecf272…` |
| 1471 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #453, validada contra el código local — changeset por la puerta) | 2 | aplicado | `5e68ecf272… → 7652d05a86…` |
| 1472 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #454, validada contra el código local — changeset por la puerta) | 2 | aplicado | `7652d05a86… → d19e21001e…` |
| 1473 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #455, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d19e21001e… → 48974855b2…` |
| 1474 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #456, validada contra el código local — changeset por la puerta) | 2 | aplicado | `48974855b2… → 61032116d7…` |
| 1475 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #457, validada contra el código local — changeset por la puerta) | 2 | aplicado | `61032116d7… → 41f4508928…` |
| 1476 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #458, validada contra el código local — changeset por la puerta) | 2 | aplicado | `41f4508928… → 3ef51e815b…` |
| 1477 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #459, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3ef51e815b… → c9ad7426d8…` |
| 1478 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #460, validada contra el código local — changeset por la puerta) | 2 | aplicado | `c9ad7426d8… → 5d08682667…` |
| 1479 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #461, validada contra el código local — changeset por la puerta) | 2 | aplicado | `5d08682667… → 44966ccab8…` |
| 1480 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #462, validada contra el código local — changeset por la puerta) | 2 | aplicado | `44966ccab8… → 600ab10155…` |
| 1481 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #463, validada contra el código local — changeset por la puerta) | 2 | aplicado | `600ab10155… → fc4d2ba144…` |
| 1482 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #464, validada contra el código local — changeset por la puerta) | 2 | aplicado | `fc4d2ba144… → 727f2937f1…` |
| 1483 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #465, validada contra el código local — changeset por la puerta) | 2 | aplicado | `727f2937f1… → a7946d9e1e…` |
| 1484 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #466, validada contra el código local — changeset por la puerta) | 2 | aplicado | `a7946d9e1e… → 04400f6c1b…` |
| 1485 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #467, validada contra el código local — changeset por la puerta) | 2 | aplicado | `04400f6c1b… → 95ba05f214…` |
| 1486 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #468, validada contra el código local — changeset por la puerta) | 2 | aplicado | `95ba05f214… → 468fd2b963…` |
| 1487 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #469, validada contra el código local — changeset por la puerta) | 2 | aplicado | `468fd2b963… → e74df587f4…` |
| 1488 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #470, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e74df587f4… → 6449b2d280…` |
| 1489 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #471, validada contra el código local — changeset por la puerta) | 2 | aplicado | `6449b2d280… → f4c9b2690e…` |
| 1490 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #472, validada contra el código local — changeset por la puerta) | 2 | aplicado | `f4c9b2690e… → 07f6b29f4e…` |
| 1491 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #473, validada contra el código local — changeset por la puerta) | 2 | aplicado | `07f6b29f4e… → 1eab699db3…` |
| 1492 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #474, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1eab699db3… → ec51a989b7…` |
| 1493 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #475, validada contra el código local — changeset por la puerta) | 2 | aplicado | `ec51a989b7… → 83707f5f4d…` |
| 1494 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #476, validada contra el código local — changeset por la puerta) | 2 | aplicado | `83707f5f4d… → a554f65061…` |
| 1495 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #477, validada contra el código local — changeset por la puerta) | 2 | aplicado | `a554f65061… → 4bd517af20…` |
| 1496 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #478, validada contra el código local — changeset por la puerta) | 2 | aplicado | `4bd517af20… → be2eb4a624…` |
| 1497 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #479, validada contra el código local — changeset por la puerta) | 2 | aplicado | `be2eb4a624… → d5e28f95d7…` |
| 1498 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #480, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d5e28f95d7… → 47e9d3ba6d…` |
| 1499 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #481, validada contra el código local — changeset por la puerta) | 2 | aplicado | `47e9d3ba6d… → 41186834d2…` |
| 1500 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #482, validada contra el código local — changeset por la puerta) | 2 | aplicado | `41186834d2… → 4f0a573e3f…` |
| 1501 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #483, validada contra el código local — changeset por la puerta) | 2 | aplicado | `4f0a573e3f… → 662d5260eb…` |
| 1502 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #484, validada contra el código local — changeset por la puerta) | 2 | aplicado | `662d5260eb… → aee51d1db0…` |
| 1503 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #485, validada contra el código local — changeset por la puerta) | 2 | aplicado | `aee51d1db0… → 292b90f2d4…` |
| 1504 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #486, validada contra el código local — changeset por la puerta) | 2 | aplicado | `292b90f2d4… → cf43ffb245…` |
| 1505 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #487, validada contra el código local — changeset por la puerta) | 2 | aplicado | `cf43ffb245… → 28a7a2e52b…` |
| 1506 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #488, validada contra el código local — changeset por la puerta) | 2 | aplicado | `28a7a2e52b… → 481eb998f9…` |
| 1507 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #489, validada contra el código local — changeset por la puerta) | 2 | aplicado | `481eb998f9… → dcedb434d5…` |
| 1508 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #490, validada contra el código local — changeset por la puerta) | 2 | aplicado | `dcedb434d5… → a589ce90e6…` |
| 1509 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #491, validada contra el código local — changeset por la puerta) | 2 | aplicado | `a589ce90e6… → ea3d28f476…` |
| 1510 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #492, validada contra el código local — changeset por la puerta) | 2 | aplicado | `ea3d28f476… → 712e5d0c1e…` |
| 1511 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #493, validada contra el código local — changeset por la puerta) | 2 | aplicado | `712e5d0c1e… → d82f8a3842…` |
| 1512 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #494, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d82f8a3842… → 2af904dfe6…` |
| 1513 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #495, validada contra el código local — changeset por la puerta) | 2 | aplicado | `2af904dfe6… → f71f39e5c4…` |
| 1514 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #496, validada contra el código local — changeset por la puerta) | 2 | aplicado | `f71f39e5c4… → 725b6393ea…` |
| 1515 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #497, validada contra el código local — changeset por la puerta) | 2 | aplicado | `725b6393ea… → 416df443b3…` |
| 1516 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #498, validada contra el código local — changeset por la puerta) | 2 | aplicado | `416df443b3… → fc6ced7b4e…` |
| 1517 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #499, validada contra el código local — changeset por la puerta) | 2 | aplicado | `fc6ced7b4e… → 2a53b32b90…` |
| 1518 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #500, validada contra el código local — changeset por la puerta) | 2 | aplicado | `2a53b32b90… → 58d868e63f…` |
| 1519 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #501, validada contra el código local — changeset por la puerta) | 2 | aplicado | `58d868e63f… → 048f033181…` |
| 1520 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #502, validada contra el código local — changeset por la puerta) | 2 | aplicado | `048f033181… → b4790061bf…` |
| 1521 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #503, validada contra el código local — changeset por la puerta) | 2 | aplicado | `b4790061bf… → 2e1a147014…` |
| 1522 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #504, validada contra el código local — changeset por la puerta) | 2 | aplicado | `2e1a147014… → ef8540f0ac…` |
| 1523 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #505, validada contra el código local — changeset por la puerta) | 2 | aplicado | `ef8540f0ac… → 88aef5aca8…` |
| 1524 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #506, validada contra el código local — changeset por la puerta) | 2 | aplicado | `88aef5aca8… → c97209359b…` |
| 1525 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #507, validada contra el código local — changeset por la puerta) | 2 | aplicado | `c97209359b… → 1716fd81a6…` |
| 1526 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #508, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1716fd81a6… → deedd7dbbc…` |
| 1527 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #509, validada contra el código local — changeset por la puerta) | 2 | aplicado | `deedd7dbbc… → 181808cdd1…` |
| 1528 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #510, validada contra el código local — changeset por la puerta) | 2 | aplicado | `181808cdd1… → 83018aecca…` |
| 1529 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #511, validada contra el código local — changeset por la puerta) | 2 | aplicado | `83018aecca… → 590b4b0e8c…` |
| 1530 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #512, validada contra el código local — changeset por la puerta) | 2 | aplicado | `590b4b0e8c… → 0d2ed9b722…` |
| 1531 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #513, validada contra el código local — changeset por la puerta) | 2 | aplicado | `0d2ed9b722… → 3e11059b5c…` |
| 1532 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #514, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3e11059b5c… → c7822a5fa6…` |
| 1533 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #515, validada contra el código local — changeset por la puerta) | 2 | aplicado | `c7822a5fa6… → bbc68a8d8b…` |
| 1534 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #516, validada contra el código local — changeset por la puerta) | 2 | aplicado | `bbc68a8d8b… → c8669b8c3f…` |
| 1535 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #517, validada contra el código local — changeset por la puerta) | 2 | aplicado | `c8669b8c3f… → 3dcafec6f1…` |
| 1536 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #518, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3dcafec6f1… → c69ef2bbab…` |
| 1537 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #519, validada contra el código local — changeset por la puerta) | 2 | aplicado | `c69ef2bbab… → 41da53548e…` |
| 1538 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #520, validada contra el código local — changeset por la puerta) | 2 | aplicado | `41da53548e… → e855bcdda4…` |
| 1539 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #521, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e855bcdda4… → 2fd70f46df…` |
| 1540 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #522, validada contra el código local — changeset por la puerta) | 2 | aplicado | `2fd70f46df… → 0165be3cc7…` |
| 1541 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #523, validada contra el código local — changeset por la puerta) | 2 | aplicado | `0165be3cc7… → 1e7d6338b0…` |
| 1542 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #524, validada contra el código local — changeset por la puerta) | 2 | aplicado | `1e7d6338b0… → dddb285cf9…` |
| 1543 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #525, validada contra el código local — changeset por la puerta) | 2 | aplicado | `dddb285cf9… → e284cabaf1…` |
| 1544 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #526, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e284cabaf1… → cb65f229c8…` |
| 1545 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #527, validada contra el código local — changeset por la puerta) | 2 | aplicado | `cb65f229c8… → e2538e1c19…` |
| 1546 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #528, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e2538e1c19… → 2a229328c6…` |
| 1547 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #529, validada contra el código local — changeset por la puerta) | 2 | aplicado | `2a229328c6… → af812d7c71…` |
| 1548 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #530, validada contra el código local — changeset por la puerta) | 2 | aplicado | `af812d7c71… → 78643d8b4f…` |
| 1549 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #531, validada contra el código local — changeset por la puerta) | 2 | aplicado | `78643d8b4f… → 9a3929d142…` |
| 1550 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #532, validada contra el código local — changeset por la puerta) | 2 | aplicado | `9a3929d142… → 0dc6007214…` |
| 1551 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #533, validada contra el código local — changeset por la puerta) | 2 | aplicado | `0dc6007214… → 04c8a8091a…` |
| 1552 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #534, validada contra el código local — changeset por la puerta) | 2 | aplicado | `04c8a8091a… → 21082e0072…` |
| 1553 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #535, validada contra el código local — changeset por la puerta) | 2 | aplicado | `21082e0072… → f175598970…` |
| 1554 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #536, validada contra el código local — changeset por la puerta) | 2 | aplicado | `f175598970… → ddc49c6086…` |
| 1555 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #537, validada contra el código local — changeset por la puerta) | 2 | aplicado | `ddc49c6086… → fb4b8c7ad8…` |
| 1556 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #538, validada contra el código local — changeset por la puerta) | 2 | aplicado | `fb4b8c7ad8… → 614a9af9a3…` |
| 1557 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #539, validada contra el código local — changeset por la puerta) | 2 | aplicado | `614a9af9a3… → 34cbd5a9e7…` |
| 1558 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #540, validada contra el código local — changeset por la puerta) | 2 | aplicado | `34cbd5a9e7… → 755a911c30…` |
| 1559 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #541, validada contra el código local — changeset por la puerta) | 2 | aplicado | `755a911c30… → 06e89301b8…` |
| 1560 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #542, validada contra el código local — changeset por la puerta) | 2 | aplicado | `06e89301b8… → 51cc907186…` |
| 1561 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #543, validada contra el código local — changeset por la puerta) | 2 | aplicado | `51cc907186… → e3a334e8a4…` |
| 1562 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #544, validada contra el código local — changeset por la puerta) | 2 | aplicado | `e3a334e8a4… → 15e830a82e…` |
| 1563 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #545, validada contra el código local — changeset por la puerta) | 2 | aplicado | `15e830a82e… → ea73325820…` |
| 1564 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #546, validada contra el código local — changeset por la puerta) | 2 | aplicado | `ea73325820… → b1d52e768a…` |
| 1565 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #547, validada contra el código local — changeset por la puerta) | 2 | aplicado | `b1d52e768a… → 413fba8ade…` |
| 1566 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #548, validada contra el código local — changeset por la puerta) | 2 | aplicado | `413fba8ade… → 8f0a569727…` |
| 1567 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #549, validada contra el código local — changeset por la puerta) | 2 | aplicado | `8f0a569727… → 4a5068fd4e…` |
| 1568 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #550, validada contra el código local — changeset por la puerta) | 2 | aplicado | `4a5068fd4e… → 06f28b0c90…` |
| 1569 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #551, validada contra el código local — changeset por la puerta) | 2 | aplicado | `06f28b0c90… → de2162325e…` |
| 1570 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #552, validada contra el código local — changeset por la puerta) | 2 | aplicado | `de2162325e… → 352131f53e…` |
| 1571 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #553, validada contra el código local — changeset por la puerta) | 2 | aplicado | `352131f53e… → 43a7f66cde…` |
| 1572 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #554, validada contra el código local — changeset por la puerta) | 2 | aplicado | `43a7f66cde… → 30bbf35d4d…` |
| 1573 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #555, validada contra el código local — changeset por la puerta) | 2 | aplicado | `30bbf35d4d… → 3f21ffbdc2…` |
| 1574 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #556, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3f21ffbdc2… → 6115a40bc5…` |
| 1575 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #557, validada contra el código local — changeset por la puerta) | 2 | aplicado | `6115a40bc5… → b9cf32c060…` |
| 1576 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #558, validada contra el código local — changeset por la puerta) | 2 | aplicado | `b9cf32c060… → 6d4b6bea0d…` |
| 1577 | F22-Q-V44 · F16 arbiter: PAT-FORM-SPEC-RECOVERY-1251 gana la variante [] (propuesta #559, validada contra el código local — changeset por la puerta) | 2 | aplicado | `6d4b6bea0d… → 0b6615bdbd…` |
| 1578 | F22-Q-V44 · PATTERN: cualquier propuesta aceptada del changeset cubre la variante (el resolver puede elegir otro patron) | 5 | aplicado | `0b6615bdbd… → f7835d4513…` |
| 1579 | F22-Q-V44 · PATTERN: sin propuesta pero el faltante ya esta en la forma canonica (op historica) | 5 | aplicado | `f7835d4513… → be3b054240…` |
| 1580 | F22-Q-V44 · amend: guardia ssot_meta con fallback CHECKPOINT_VERAZ para restaurar la bateria en sandbox | 5 | aplicado | `be3b054240… → dcf14ad726…` |
| 1581 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP — marcado requiere_revalidacion=1 (hash citado 0074bb6d3058… ≠ vivo 101a8f864be4…) | 2 | aplicado | `dcf14ad726… → 1ce7bfec14…` |
| 1582 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 0074bb6d3058… ≠ vivo 101a8f864be4…) | 2 | aplicado | `1ce7bfec14… → 1d4ca7ecdb…` |
| 1583 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 0074bb6d3058… ≠ vivo 101a8f864be4…) | 2 | aplicado | `1d4ca7ecdb… → 98575ac38d…` |
| 1584 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 0074bb6d3058… ≠ vivo 101a8f864be4…) | 2 | aplicado | `98575ac38d… → 6dca29e824…` |
| 1585 | F22-Q-V44 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado 0074bb6d3058… ≠ vivo 101a8f864be4…) | 2 | aplicado | `6dca29e824… → d667e43422…` |
| 1586 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-RECOVERY-1251 — marcado requiere_revalidacion=1 (hash citado 0074bb6d3058… ≠ vivo 101a8f864be4…) | 2 | aplicado | `d667e43422… → 0aeb2dd4b0…` |
| 1587 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `0aeb2dd4b0… → 2cc6bc091a…` |
| 1588 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `2cc6bc091a… → 59bf242229…` |
| 1589 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `59bf242229… → 41c1e483e3…` |
| 1590 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `41c1e483e3… → 1b21a59436…` |
| 1591 | F22-Q-V44 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `1b21a59436… → a4066f47b3…` |
| 1592 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-SPEC-RECOVERY-1251 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `a4066f47b3… → b001c50934…` |
| 1593 | F22-Q-V44 · amend: restaurar SPEC_SIN_EXPECT_HASH (guardia expect_hash None) | 5 | aplicado | `b001c50934… → 44ec1d7518…` |
| 1594 | ABORT tgd_amend: 'ref_decision' | 0 | abortado | `44ec1d7518… → 44ec1d7518…` |
| 1595 | ABORT tgd_amend: pattern_upsert: disparador no es JSON de objeto válido (Expecting value: line 1 column 1 (char 0)) — sin lenguaje humano en la memoria (ADR-018) | 0 | abortado | `44ec1d7518… → 44ec1d7518…` |
| 1596 | ABORT tgd_amend: pattern_upsert: antipatron no es JSON de objeto válido (Expecting value: line 1 column 1 (char 0)) — sin lenguaje humano en la memoria (ADR-018) | 0 | abortado | `44ec1d7518… → 44ec1d7518…` |
| 1597 | ABORT tgd_amend: pattern_upsert: antipatron falta las claves ['causa', 'efecto'] | 0 | abortado | `44ec1d7518… → 44ec1d7518…` |
| 1598 | ABORT tgd_amend: pattern_upsert: solucion falta las claves ['macro_accion', 'pasos', 'verificacion'] | 0 | abortado | `44ec1d7518… → 44ec1d7518…` |
| 1599 | ABORT tgd_amend: pattern_upsert: origen no es JSON de objeto válido (Expecting value: line 1 column 1 (char 0)) — sin lenguaje humano en la memoria (ADR-018) | 0 | abortado | `44ec1d7518… → 44ec1d7518…` |
| 1600 | ABORT tgd_amend: pattern_upsert: origen falta las claves ['fuente', 'ref'] | 0 | abortado | `44ec1d7518… → 44ec1d7518…` |
| 1601 | ABORT tgd_amend: TASK_CHANGESET_NO_APLICADO:TAREA-CICLO-1594:1594 | 0 | abortado | `44ec1d7518… → 44ec1d7518…` |
| 1602 | F22-Q-V44 · PATTERN: patrón 449 sin hash_codigo (el hash se deriva en runtime, no se cita) | 4 | aplicado | `44ec1d7518… → 1b606fdee9…` |
| 1603 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP — marcado requiere_revalidacion=1 (hash citado 101a8f864be4… ≠ vivo ee46f4682d74…) | 2 | aplicado | `1b606fdee9… → 6c92810552…` |
| 1604 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 101a8f864be4… ≠ vivo ee46f4682d74…) | 2 | aplicado | `6c92810552… → 8d2430c6d3…` |
| 1605 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 101a8f864be4… ≠ vivo ee46f4682d74…) | 2 | aplicado | `8d2430c6d3… → 6d89cea631…` |
| 1606 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 101a8f864be4… ≠ vivo ee46f4682d74…) | 2 | aplicado | `6d89cea631… → 1cf7bd5698…` |
| 1607 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-RECOVERY-1251 — marcado requiere_revalidacion=1 (hash citado 101a8f864be4… ≠ vivo ee46f4682d74…) | 2 | aplicado | `1cf7bd5698… → bdf8a27f18…` |
| 1608 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `bdf8a27f18… → 3ce575c7b7…` |
| 1609 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `3ce575c7b7… → c532160154…` |
| 1610 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `c532160154… → b5e1d33705…` |
| 1611 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `b5e1d33705… → d662d46d3a…` |
| 1612 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-SPEC-RECOVERY-1251 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `d662d46d3a… → e1140a17ed…` |
| 1613 | F22-Q-V44 · PATTERN: patrones stale con hash NULL (el hash se deriva en runtime, no se cita) | 4 | aplicado | `e1140a17ed… → 0edbbb96da…` |
| 1614 | F22-Q-V44 · PATTERN: añadir forma para process_drop (changeset 739 sin forma) | 4 | aplicado | `0edbbb96da… → 11db162ded…` |
| 1615 | F22-Q-V44 · preflight: R8 escanea spec completa incluyendo motivo (PARED-SQL-PROSA cierre) | 5 | aplicado | `11db162ded… → d0c6dabcfa…` |
| 1616 | F22-Q-V44 · preflight: R8 restaurado a operations-only (PARED-SQL-PROSA) para las pruebas P25.9/P25.10/P23.10 | 5 | aplicado | `d0c6dabcfa… → ca3129df9b…` |
| 1617 | F22-Q-V44 · amend: restaurar SPEC_SIN_EXPECT_HASH en la guardia ssot_meta | 5 | aplicado | `ca3129df9b… → cf729b2cd9…` |
| 1618 | F22-Q-V44 · PATTERN: 3 patrones stale con hash NULL (el hash se deriva en runtime, no se cita) | 4 | aplicado | `cf729b2cd9… → 5738c43937…` |
| 1619 | F22-Q-V44 · PATTERN: patrones spec con hash NULL (el hash se deriva en runtime, no se cita) | 4 | aplicado | `5738c43937… → 6cf88e4547…` |
| 1620 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP — marcado requiere_revalidacion=1 (hash citado ee46f4682d74… ≠ vivo b35c9d0891e8…) | 2 | aplicado | `6cf88e4547… → d8730e27ee…` |
| 1621 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `d8730e27ee… → 9ad8ada7ab…` |
| 1622 | F22-Q-V44 · bateria: P28.02 usa GSH real y operacion hostil (PARED-SQL-PROSA); abort visible en amend | 5 | aplicado | `9ad8ada7ab… → 37afd6d4e9…` |
| 1623 | F22-Q-V44 · P31: la copia efimera lleva registro/VERIFICACIONES.jsonl y excluye los archivos de la base (WinError 33) | 5 | aplicado | `37afd6d4e9… → da047cedb6…` |
| 1624 | F22-Q-V44 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado b35c9d0891e8… ≠ vivo ad0bfe44a3e8…) | 2 | aplicado | `da047cedb6… → 61e5acd758…` |
| 1625 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-RECOVERY-1251 — marcado requiere_revalidacion=1 (hash citado b35c9d0891e8… ≠ vivo ad0bfe44a3e8…) | 2 | aplicado | `61e5acd758… → dd03e819fa…` |
| 1626 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado b35c9d0891e8… ≠ vivo ad0bfe44a3e8…) | 2 | aplicado | `dd03e819fa… → a47d1b9edc…` |
| 1627 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado b35c9d0891e8… ≠ vivo ad0bfe44a3e8…) | 2 | aplicado | `a47d1b9edc… → ecb2dfeecd…` |
| 1628 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado b35c9d0891e8… ≠ vivo ad0bfe44a3e8…) | 2 | aplicado | `ecb2dfeecd… → 16c8d6781b…` |
| 1629 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP — marcado requiere_revalidacion=1 (hash citado b35c9d0891e8… ≠ vivo ad0bfe44a3e8…) | 2 | aplicado | `16c8d6781b… → e79accc1d6…` |
| 1630 | F22-Q-V44 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `e79accc1d6… → 704be8f16e…` |
| 1631 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-SPEC-RECOVERY-1251 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `704be8f16e… → e58a5f5a25…` |
| 1632 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `e58a5f5a25… → f364db4866…` |
| 1633 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `f364db4866… → a452167c8e…` |
| 1634 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `a452167c8e… → d43523b236…` |
| 1635 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `d43523b236… → 792b3eb2b8…` |
| 1636 | F22-Q-V44 · P24.10: STATE_OUTDATED para hash estelado y preflight registra el abort sin expect_hash | 5 | aplicado | `792b3eb2b8… → 6c063594f0…` |
| 1637 | F22-Q-V44 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado ad0bfe44a3e8… ≠ vivo 04aafdd38d92…) | 2 | aplicado | `6c063594f0… → 807f2e1ff7…` |
| 1638 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-RECOVERY-1251 — marcado requiere_revalidacion=1 (hash citado ad0bfe44a3e8… ≠ vivo 04aafdd38d92…) | 2 | aplicado | `807f2e1ff7… → ee6b7eecc4…` |
| 1639 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado ad0bfe44a3e8… ≠ vivo 04aafdd38d92…) | 2 | aplicado | `ee6b7eecc4… → 080d983521…` |
| 1640 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado ad0bfe44a3e8… ≠ vivo 04aafdd38d92…) | 2 | aplicado | `080d983521… → 0b855c6550…` |
| 1641 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado ad0bfe44a3e8… ≠ vivo 04aafdd38d92…) | 2 | aplicado | `0b855c6550… → 55b0978ead…` |
| 1642 | F22-Q-V44 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP — marcado requiere_revalidacion=1 (hash citado ad0bfe44a3e8… ≠ vivo 04aafdd38d92…) | 2 | aplicado | `55b0978ead… → a3d8ee088a…` |
| 1643 | F22-Q-V44 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `a3d8ee088a… → cf5f0feccd…` |
| 1644 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-SPEC-RECOVERY-1251 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `cf5f0feccd… → 97c7963f5c…` |
| 1645 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `97c7963f5c… → 48d741af5f…` |
| 1646 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `48d741af5f… → f9d0fa49df…` |
| 1647 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `f9d0fa49df… → dc961ca714…` |
| 1648 | F22-Q-V44 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `dc961ca714… → 9241caaa51…` |
| 1649 | F22-Q-V44 · boveda: origen sintetizado en los 6 patrones spec (sin ADR-0xx crudo) | 4 | aplicado | `9241caaa51… → d5cdb9ab42…` |
| 1650 | F22-Q-V44 · PATTERN: forma para process_drop (changeset 739) | 4 | aplicado | `d5cdb9ab42… → 140d6f3019…` |
| 1651 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_checkpoints.py excede límites: FILE_TOO_LARGE: 57450B > 57344B | 0 | abortado | `140d6f3019… → 140d6f3019…` |
| 1652 | ABORT tgd_amend: TASK_CHANGESET_NO_APLICADO:TAREA-CICLO-1651:1651 | 0 | abortado | `140d6f3019… → 140d6f3019…` |
| 1653 | ABORT tgd_amend: TASK_CHANGESET_NO_APLICADO:TAREA-CICLO-1652:1652 | 0 | abortado | `140d6f3019… → 140d6f3019…` |
| 1654 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_checkpoints.py excede límites: HEADER_LINE_MISSING: sin línea de cabecera de conexiones | 0 | abortado | `140d6f3019… → 140d6f3019…` |
| 1655 | F22-Q-V44 · CHECKPOINTS: NO_APLICA en nucleo limpio sin checkpoint_blocks (el paquete no aborta) | 5 | aplicado | `140d6f3019… → 7dee434629…` |
| 1656 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_checkpoints.py excede límites: FILE_TOO_LARGE: 58581B > 57344B | 0 | abortado | `7dee434629… → 7dee434629…` |
| 1657 | F22-Q-V44 · CHECKPOINTS: NO_APLICA en nucleo limpio sin checkpoint_blocks (el paquete no aborta) | 5 | aplicado | `7dee434629… → 0683d5c679…` |
| 1658 | F22-Q-V44 · paquete: la copia de los ataques D1/S1/C5b lleva registro/VERIFICACIONES.jsonl | 5 | aplicado | `0683d5c679… → 9a25e2e1a7…` |
| 1659 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_amend_ops.py excede límites: FILE_TOO_LARGE(exports): 35 > 34 | 0 | abortado | `9a25e2e1a7… → 9a25e2e1a7…` |
| 1660 | F22-Q-V45 · excepciones: ciclo de vida exception_retire + centinela por alcance (renovar sin duplicar) | 5 | aplicado | `9a25e2e1a7… → dd47ef3ce5…` |
| 1661 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-TASK-LINK-CORRECT — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `dd47ef3ce5… → 4db8931724…` |
| 1662 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-TASK-UPSERT — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `4db8931724… → a975fe4d81…` |
| 1663 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-DECISION-UPSERT — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `a975fe4d81… → e6dad925d8…` |
| 1664 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-DEPENDENCY-ADD — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `e6dad925d8… → 4728b9160c…` |
| 1665 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-META-SET — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `4728b9160c… → f19e0d58c2…` |
| 1666 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-CONTRACT-SYNC — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `f19e0d58c2… → b794c5958a…` |
| 1667 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-DEBT-UPDATE — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `b794c5958a… → 2ca847db20…` |
| 1668 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-DELIVERY-UPDATE — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `2ca847db20… → a17fb6c9a0…` |
| 1669 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-LABEL-DEPRECATE — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `a17fb6c9a0… → 992f9f8317…` |
| 1670 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-DEBT-INSERT — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `992f9f8317… → 8a0b2ebc6d…` |
| 1671 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-CRITERIA-INSERT — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `8a0b2ebc6d… → 4e27f7658d…` |
| 1672 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-STORE-WRITER-DECLARE — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `4e27f7658d… → fe59ae3c66…` |
| 1673 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-CAPABILITY-VENTANA — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `fe59ae3c66… → ac699d9448…` |
| 1674 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-ENTITY-UPSERT — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `ac699d9448… → c522c2e8ec…` |
| 1675 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-DEPENDENCY-DEPRECATE — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `c522c2e8ec… → 27a1a89817…` |
| 1676 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-ELEMENT-INSERT — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `27a1a89817… → ec9756563b…` |
| 1677 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-EXCEPTION-UPSERT — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `ec9756563b… → ccd41da1ea…` |
| 1678 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-INSERT — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `ccd41da1ea… → ddb506731b…` |
| 1679 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-CRITERIA-INSERT-SUFFIX — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `ddb506731b… → fa70cb5096…` |
| 1680 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-INSERT-SUFFIX — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `fa70cb5096… → fa95f4a866…` |
| 1681 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-BINDINGS-UPSERT — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `fa95f4a866… → 020d1912a7…` |
| 1682 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-CAPABILITY-DECLARE — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `020d1912a7… → 34877be7e0…` |
| 1683 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-DECISION-RETIRE — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `34877be7e0… → 5b779bd412…` |
| 1684 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-FLOW-ADD — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `5b779bd412… → a27512c66a…` |
| 1685 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-FLOW-ROUTE-ADD — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `a27512c66a… → 1fc5fa3e44…` |
| 1686 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-FLOW-SET — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `1fc5fa3e44… → f859bd5bec…` |
| 1687 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-LITERAL-INSERT — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `f859bd5bec… → 07f2eafad2…` |
| 1688 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-STORE-AMEND — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `07f2eafad2… → 7b4cd2f529…` |
| 1689 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-STORE-INSERT — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `7b4cd2f529… → a54401c41f…` |
| 1690 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-STORE-RECORD-UPSERT — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `a54401c41f… → 78e40146f9…` |
| 1691 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-CHECKPOINT-JOURNAL — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `78e40146f9… → 2decc0331e…` |
| 1692 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-CHECKPOINT-EVIDENCE — marcado requiere_revalidacion=1 (hash citado 588ce248e5b2… ≠ vivo b7e8d09866a4…) | 2 | aplicado | `2decc0331e… → 570a74809b…` |
| 1693 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-TASK-LINK-CORRECT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `570a74809b… → 679464b474…` |
| 1694 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-TASK-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `679464b474… → 0c59f87c38…` |
| 1695 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-DECISION-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `0c59f87c38… → 4b0b362a2a…` |
| 1696 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-DEPENDENCY-ADD — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `4b0b362a2a… → e69e4442d0…` |
| 1697 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-META-SET — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `e69e4442d0… → ef80fc37ea…` |
| 1698 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-CONTRACT-SYNC — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `ef80fc37ea… → f7de6d8cf3…` |
| 1699 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-DEBT-UPDATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `f7de6d8cf3… → 4e14ca03ae…` |
| 1700 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-DELIVERY-UPDATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `4e14ca03ae… → de0ab8dec2…` |
| 1701 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-LABEL-DEPRECATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `de0ab8dec2… → a9bf74ff54…` |
| 1702 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-DEBT-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `a9bf74ff54… → ee723bcd60…` |
| 1703 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-CRITERIA-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `ee723bcd60… → 205935c10a…` |
| 1704 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-STORE-WRITER-DECLARE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `205935c10a… → ab9bd11957…` |
| 1705 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-CAPABILITY-VENTANA — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `ab9bd11957… → 5e9d53b51b…` |
| 1706 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-ENTITY-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `5e9d53b51b… → 9ee9eddb78…` |
| 1707 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-DEPENDENCY-DEPRECATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `9ee9eddb78… → ff5d00bd97…` |
| 1708 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-ELEMENT-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `ff5d00bd97… → 4bae077272…` |
| 1709 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-EXCEPTION-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `4bae077272… → a84f05d5f6…` |
| 1710 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-PROCESS-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `a84f05d5f6… → 01e54008c4…` |
| 1711 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-CRITERIA-INSERT-SUFFIX — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `01e54008c4… → 2293f77278…` |
| 1712 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-PROCESS-INSERT-SUFFIX — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `2293f77278… → 987cee0c0b…` |
| 1713 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-BINDINGS-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `987cee0c0b… → 3e46a063c4…` |
| 1714 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-CAPABILITY-DECLARE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `3e46a063c4… → be59bc9a44…` |
| 1715 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-DECISION-RETIRE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `be59bc9a44… → 10dbeefc6a…` |
| 1716 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-FLOW-ADD — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `10dbeefc6a… → 4bb9f1e5fd…` |
| 1717 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-FLOW-ROUTE-ADD — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `4bb9f1e5fd… → 0c4599e7cd…` |
| 1718 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-FLOW-SET — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `0c4599e7cd… → de30374de4…` |
| 1719 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-LITERAL-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `de30374de4… → 04ac5103be…` |
| 1720 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-STORE-AMEND — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `04ac5103be… → 04dcfae6fa…` |
| 1721 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-STORE-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `04dcfae6fa… → b803dc72d8…` |
| 1722 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-STORE-RECORD-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `b803dc72d8… → c4784e73cb…` |
| 1723 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-CHECKPOINT-JOURNAL — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `c4784e73cb… → 0b30e53735…` |
| 1724 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-CHECKPOINT-EVIDENCE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `0b30e53735… → 396c95598b…` |
| 1725 | F22-Q-V45 · P0: las 7 tablas del registro de capacidades entran al guard de escritura y al GSH (antes 0 triggers y mutables por SQL directo) | 5 | aplicado | `396c95598b… → c2b479ea8c…` |
| 1726 | F22-Q-V45 · P1: 4 checks del registro de capacidades (CAP-CHECKS, CAP-DAG, CAP-OPS, CAP-MODULES) | 5 | aplicado | `c2b479ea8c… → 46b9b68c65…` |
| 1727 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_checks_v2.py excede límites: FILE_TOO_LARGE: 58191B > 57344B | 0 | abortado | `46b9b68c65… → 46b9b68c65…` |
| 1728 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_validate.py excede límites: FILE_TOO_LARGE: 58331B > 57344B | 0 | abortado | `46b9b68c65… → 46b9b68c65…` |
| 1729 | F22-Q-V45 · P2: cablear AGENTS-NUCLEO al validador (check ya escrito y verde) | 5 | aplicado | `46b9b68c65… → 6e6fbc5454…` |
| 1730 | F22-Q-V45 · P3: TECHO_AMEND se lee de ssot_meta (el literal de LIMITES_POR_ARCHIVO queda como fallback) | 5 | aplicado | `6e6fbc5454… → ed8dd6dbab…` |
| 1731 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_validate.py excede límites: CONTRACT_FANOUT_EXCEEDED: 11 > 10 | 0 | abortado | `ed8dd6dbab… → ed8dd6dbab…` |
| 1732 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_validate.py excede límites: FILE_TOO_LARGE: 57363B > 57344B; CONTRACT_FANOUT_EXCEEDED: 11 > 10 | 0 | abortado | `ed8dd6dbab… → ed8dd6dbab…` |
| 1733 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_validate.py excede límites: CONTRACT_FANOUT_EXCEEDED: 11 > 10; HEADER_LINE_MISSING: sin línea de cabecera de conexiones | 0 | abortado | `ed8dd6dbab… → ed8dd6dbab…` |
| 1734 | F22-Q-V45 · P4: promover IMPACT-EVIDENCE al validador (contexto, impacto y cobertura sin gaps) | 5 | aplicado | `ed8dd6dbab… → af0947b2cc…` |
| 1735 | F22-Q-V45 · P5: declarar deprecadas la tabla muerta y las claves legacy (sin borrar historia) | 5 | aplicado | `af0947b2cc… → 58f65c2fd2…` |
| 1736 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_validate.py excede límites: HEADER_LINE_MISSING: sin línea de cabecera de conexiones | 0 | abortado | `58f65c2fd2… → 58f65c2fd2…` |
| 1737 | F22-Q-V45 · validate emite JSON con veredicto, rojos, gsh y toctou (el faro lo consume) | 5 | aplicado | `58f65c2fd2… → 52aa60b97b…` |
| 1738 | F22-Q-V45 · renovar las 17 excepciones con supersede y re-ventanar H20/H22/H24 y MURO-13-TECHOS | 8 | aplicado | `52aa60b97b… → 344b783e39…` |
| 1739 | F21-G1 + IMPACTOS + H4 (#1739): deudas y ssot_meta como nodos tipados del impacto; H4 con bloque por corrida y GSH invariante | 6 | aplicado | `344b783e39… → a9b6fa3da1…` |
| 1740 | F22-Q-V45 · GATE-PLAN: la fase se resuelve por la tarea estructurada cuando el motivo del changeset no la declara | 3 | aplicado | `a9b6fa3da1… → ab95a3163b…` |
| 1741 | F22-Q-V45 · NUMBERING_GAP: frontera append-only, censo completo de 12 huecos y cierre del techo | 9 | aplicado | `ab95a3163b… → 633b9f5cf9…` |
| 1742 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-TASK-LINK-CORRECT — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `633b9f5cf9… → cb94873c0d…` |
| 1743 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-TASK-UPSERT — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `cb94873c0d… → 7a5bcf1d3c…` |
| 1744 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-DECISION-UPSERT — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `7a5bcf1d3c… → 0f425ad841…` |
| 1745 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-DEPENDENCY-ADD — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `0f425ad841… → b0af5d84d1…` |
| 1746 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-META-SET — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `b0af5d84d1… → ac0faf21b3…` |
| 1747 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-CONTRACT-SYNC — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `ac0faf21b3… → 211f6f465c…` |
| 1748 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-DEBT-UPDATE — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `211f6f465c… → db8276594d…` |
| 1749 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-DELIVERY-UPDATE — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `db8276594d… → 8396435de1…` |
| 1750 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-LABEL-DEPRECATE — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `8396435de1… → a3c7b3d287…` |
| 1751 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-DEBT-INSERT — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `a3c7b3d287… → 1204d90703…` |
| 1752 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-CRITERIA-INSERT — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `1204d90703… → bfcc557c34…` |
| 1753 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-STORE-WRITER-DECLARE — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `bfcc557c34… → f4ea037250…` |
| 1754 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-CAPABILITY-VENTANA — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `f4ea037250… → 5bae2ce48c…` |
| 1755 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-ENTITY-UPSERT — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `5bae2ce48c… → b4e1b6c86a…` |
| 1756 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-DEPENDENCY-DEPRECATE — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `b4e1b6c86a… → 4f53df10e6…` |
| 1757 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-ELEMENT-INSERT — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `4f53df10e6… → 492b4d4ae9…` |
| 1758 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-EXCEPTION-UPSERT — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `492b4d4ae9… → 4ba8da2ab2…` |
| 1759 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-INSERT — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `4ba8da2ab2… → 36047c1b16…` |
| 1760 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-CRITERIA-INSERT-SUFFIX — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `36047c1b16… → 15b77d977c…` |
| 1761 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-INSERT-SUFFIX — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `15b77d977c… → 6fd7ba56a4…` |
| 1762 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-BINDINGS-UPSERT — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `6fd7ba56a4… → 61ce60abd4…` |
| 1763 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-CAPABILITY-DECLARE — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `61ce60abd4… → 16547193f1…` |
| 1764 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-DECISION-RETIRE — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `16547193f1… → 1393b987da…` |
| 1765 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-FLOW-ADD — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `1393b987da… → 0cde373b58…` |
| 1766 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-FLOW-ROUTE-ADD — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `0cde373b58… → 32a1191daa…` |
| 1767 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-FLOW-SET — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `32a1191daa… → 4e8024b567…` |
| 1768 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-LITERAL-INSERT — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `4e8024b567… → 106c6ecb9e…` |
| 1769 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-STORE-AMEND — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `106c6ecb9e… → 7e68d6d070…` |
| 1770 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-STORE-INSERT — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `7e68d6d070… → d1e2c10dd0…` |
| 1771 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-STORE-RECORD-UPSERT — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `d1e2c10dd0… → 3937489112…` |
| 1772 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-CHECKPOINT-JOURNAL — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `3937489112… → 0b0d2493b4…` |
| 1773 | F22-Q-V45 · F16 arbiter: drift de módulo en PAT-FORM-CHECKPOINT-EVIDENCE — marcado requiere_revalidacion=1 (hash citado b7e8d09866a4… ≠ vivo bd11b13debfd…) | 2 | aplicado | `0b0d2493b4… → 7dde7689cc…` |
| 1774 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-TASK-LINK-CORRECT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `7dde7689cc… → 9e9b6ff7cd…` |
| 1775 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-TASK-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `9e9b6ff7cd… → 5ec90dde8d…` |
| 1776 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-DECISION-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `5ec90dde8d… → 7fb8b2ec0c…` |
| 1777 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-DEPENDENCY-ADD — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `7fb8b2ec0c… → 37d602402e…` |
| 1778 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-META-SET — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `37d602402e… → cee394eaec…` |
| 1779 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-CONTRACT-SYNC — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `cee394eaec… → a9b3f2827e…` |
| 1780 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-DEBT-UPDATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `a9b3f2827e… → 7bf723b373…` |
| 1781 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-DELIVERY-UPDATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `7bf723b373… → df147f1a39…` |
| 1782 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-LABEL-DEPRECATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `df147f1a39… → 1d82dbf660…` |
| 1783 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-DEBT-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `1d82dbf660… → e48534f945…` |
| 1784 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-CRITERIA-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `e48534f945… → be8075bcdf…` |
| 1785 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-STORE-WRITER-DECLARE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `be8075bcdf… → 65c023b980…` |
| 1786 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-CAPABILITY-VENTANA — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `65c023b980… → 10c1327409…` |
| 1787 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-ENTITY-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `10c1327409… → 482fe03f20…` |
| 1788 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-DEPENDENCY-DEPRECATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `482fe03f20… → fc6c4412eb…` |
| 1789 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-ELEMENT-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `fc6c4412eb… → 3530c0bee3…` |
| 1790 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-EXCEPTION-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `3530c0bee3… → 77a30b831b…` |
| 1791 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-PROCESS-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `77a30b831b… → 41d3f967f3…` |
| 1792 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-CRITERIA-INSERT-SUFFIX — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `41d3f967f3… → 65ce0b5385…` |
| 1793 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-PROCESS-INSERT-SUFFIX — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `65ce0b5385… → 3f1cc52f39…` |
| 1794 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-BINDINGS-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `3f1cc52f39… → ee854a05f6…` |
| 1795 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-CAPABILITY-DECLARE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `ee854a05f6… → 01f1d8b9ec…` |
| 1796 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-DECISION-RETIRE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `01f1d8b9ec… → b8ee4f175c…` |
| 1797 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-FLOW-ADD — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `b8ee4f175c… → e82c687813…` |
| 1798 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-FLOW-ROUTE-ADD — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `e82c687813… → 89415f5859…` |
| 1799 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-FLOW-SET — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `89415f5859… → 34c25a3bbe…` |
| 1800 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-LITERAL-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `34c25a3bbe… → 7affa4c5da…` |
| 1801 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-STORE-AMEND — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `7affa4c5da… → e8326ae539…` |
| 1802 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-STORE-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `e8326ae539… → 4b28a2e6a7…` |
| 1803 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-STORE-RECORD-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `4b28a2e6a7… → 036844219c…` |
| 1804 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-CHECKPOINT-JOURNAL — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `036844219c… → 02a9b02f65…` |
| 1805 | F22-Q-V45 · F16 arbiter: revalidación de PAT-FORM-CHECKPOINT-EVIDENCE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `02a9b02f65… → fa558db166…` |
| 1806 | F22-Q-V45 · limites de diseno y techos permanentes: H20/H24 aceptados por ADR; A13/V52/V8 sin fecha ficticia | 8 | aplicado | `fa558db166… → 9b860c9e6d…` |
| 1807 | F22-Q-V45 · techo del hash 1262, H16 re-acotada al ancla externa y 4 fechas 2027 convertidas a condiciones | 9 | aplicado | `9b860c9e6d… → d20f8ac425…` |
| 1808 | F22-Q-V45 · JEV automatico en la puerta, ancla externa encadenada y politica de segmentacion del diario | 8 | aplicado | `d20f8ac425… → efbc58a639…` |
| 1809 | F22-Q-V45 · re-anclar las formas spec 449/PAT-FORM-* al hash vivo de tgd_amend.py con origen ADR-027 | 3 | aplicado | `efbc58a639… → ab779b348c…` |
| 1810 | F22-Q-V45 · corregir la fuga id_decision_origen del 1809: origen sintetizado y ref_decision ADR-027 | 2 | aplicado | `ab779b348c… → 884365f506…` |
| 1811 | F22-Q-V45 · capacidad criteria_supersede: esquema v16, op gobernada, denominador activo y patrones re-anclados | 4 | aplicado | `884365f506… → 77fac4b641…` |
| 1812 | F22-Q-V45 · re-anclar las 6 formas spec al tgd_amend.py vivo tras el registro de criteria_supersede | 2 | aplicado | `77fac4b641… → d9ff8284e9…` |
| 1813 | F22-Q-V45 · re-anclar PAT-FORM-PROCESS-DROP-OP al hash vivo del motor | 2 | aplicado | `d9ff8284e9… → 1898a2a953…` |
| 1814 | F22-Q-V45 · arbitro: resolver el origen sintetizado a ADR-027 para el ref_decision sin meter el id crudo en el origen | 3 | aplicado | `1898a2a953… → 31c1a0aed9…` |
| 1815 | F22-Q-V45 · N6 medido: predicado data-driven sobre descriptores, criteria, runner y recibo; el faro deja el literal 0 | 3 | aplicado | `31c1a0aed9… → 678eb5cc5b…` |
| 1816 | F22-Q-V46 · Contract-First por la puerta tras resume v15: los contratos AST del motor se re-anclan en un changeset con spec y tarea (el sync standalone deja gap IMPACT-EVIDENCE); EVAL3 entra a continuacion | 2 | aplicado | `678eb5cc5b… → 7d30645a1b…` |
| 1817 | F22-Q-V46 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado c765e65d6f07… ≠ vivo cc73607d80c5…) | 2 | aplicado | `7d30645a1b… → c0daf14d11…` |
| 1818 | F22-Q-V46 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado c765e65d6f07… ≠ vivo cc73607d80c5…) | 2 | aplicado | `c0daf14d11… → ab48a8389d…` |
| 1819 | F22-Q-V46 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado c765e65d6f07… ≠ vivo cc73607d80c5…) | 2 | aplicado | `ab48a8389d… → e3c6a2a8e9…` |
| 1820 | F22-Q-V46 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado c765e65d6f07… ≠ vivo cc73607d80c5…) | 2 | aplicado | `e3c6a2a8e9… → 98c83239dd…` |
| 1821 | F22-Q-V46 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP — marcado requiere_revalidacion=1 (hash citado c765e65d6f07… ≠ vivo cc73607d80c5…) | 2 | aplicado | `98c83239dd… → b974431bde…` |
| 1822 | F22-Q-V46 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-RECOVERY-1251 — marcado requiere_revalidacion=1 (hash citado c765e65d6f07… ≠ vivo cc73607d80c5…) | 2 | aplicado | `b974431bde… → 688bdf59a1…` |
| 1823 | F22-Q-V46 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP-OP — marcado requiere_revalidacion=1 (hash citado c765e65d6f07… ≠ vivo cc73607d80c5…) | 2 | aplicado | `688bdf59a1… → 518b322b30…` |
| 1824 | F22-Q-V46 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `518b322b30… → 136a07cd76…` |
| 1825 | F22-Q-V46 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `136a07cd76… → 092264111c…` |
| 1826 | F22-Q-V46 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `092264111c… → 973b2d61d4…` |
| 1827 | F22-Q-V46 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `973b2d61d4… → 2cf302ab0a…` |
| 1828 | F22-Q-V46 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `2cf302ab0a… → 26683ad4cc…` |
| 1829 | F22-Q-V46 · F16 arbiter: revalidación de PAT-FORM-SPEC-RECOVERY-1251 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `26683ad4cc… → 424f0dedae…` |
| 1830 | F22-Q-V46 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP-OP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `424f0dedae… → f098aeff65…` |
| 1831 | F22-Q-V46 · EVAL3: acreditacion de criterios por positiva + negativa ROJA observada + ausencia; la op criteria_evidence_upsert verifica seed->m3 antes de EJECUTADO | 4 | aplicado | `f098aeff65… → fcea94e8b0…` |
| 1832 | F22-Q-V46 · registrar la forma de la op criteria_evidence_upsert (nueva op EVAL3) para que PATTERN no tenga unidades sin forma | 2 | aplicado | `fcea94e8b0… → 70ad90cab0…` |
| 1833 | F22-Q-V46 · la forma de criteria_evidence_upsert se extrae de tgd_capability_registry.py: extender MODULOS_OP del arbitro y re-anclar contratos por la puerta | 2 | aplicado | `70ad90cab0… → d74e0065ae…` |
| 1834 | F22-Q-V46 · F16 arbiter: drift de módulo en PAT-FORM-CRITERIA-EVIDENCE-UPSERT — marcado requiere_revalidacion=1 (hash citado cc73607d80c5… ≠ vivo 5c7eded28022…) | 2 | aplicado | `d74e0065ae… → adf17511c6…` |
| 1835 | F22-Q-V46 · F16 arbiter: revalidación de PAT-FORM-CRITERIA-EVIDENCE-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `adf17511c6… → 31036d58a9…` |
| 1836 | F22-Q-V46 (runner T14, dominio generico): absorción automática vía mecanismos M0-M4 — 3 regla(s), 2 proceso(s) de ingesta, 2 almacén(es), evaluador autoeval@instalador (nivel medicion_reproducible); fuentes ancladas por M1 (1); EVAL3 3/3 EJECUTADO (positiva+negativa ROJA+ausencia). | 18 | aplicado | `31036d58a9… → 4fbeeb3e7a…` |
| 1837 | F22-Q-V46 · el runner de dominio emitia aristas 'usa' para proceso->almacen y OBS-2 las confunde con imports de contracts: se deprecan y se re-emiten como 'deriva' | 3 | aplicado | `4fbeeb3e7a… → 9c85e0dcd4…` |
| 1838 | F22-Q-V46 · modelo de recibo externo v17 en deliverables y limpieza de sandboxes cableada en F6; contratos re-anclados por la puerta | 2 | aplicado | `9c85e0dcd4… → c5c6b1552d…` |
| 1839 | F22-Q-V46 · F16 arbiter: drift de módulo en PAT-FORM-DELIVERY-INSERT — marcado requiere_revalidacion=1 (hash citado c0795a2f6234… ≠ vivo 0d90ae5ffd7b…) | 2 | aplicado | `c5c6b1552d… → dbbb50188a…` |
| 1840 | F22-Q-V46 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado cc73607d80c5… ≠ vivo 9448eef69534…) | 2 | aplicado | `dbbb50188a… → 641b8c97f0…` |
| 1841 | F22-Q-V46 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado cc73607d80c5… ≠ vivo 9448eef69534…) | 2 | aplicado | `641b8c97f0… → 2000650f66…` |
| 1842 | F22-Q-V46 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado cc73607d80c5… ≠ vivo 9448eef69534…) | 2 | aplicado | `2000650f66… → 9373e12b77…` |
| 1843 | F22-Q-V46 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado cc73607d80c5… ≠ vivo 9448eef69534…) | 2 | aplicado | `9373e12b77… → 51d96d9799…` |
| 1844 | F22-Q-V46 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP — marcado requiere_revalidacion=1 (hash citado cc73607d80c5… ≠ vivo 9448eef69534…) | 2 | aplicado | `51d96d9799… → 7588bb18c8…` |
| 1845 | F22-Q-V46 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-RECOVERY-1251 — marcado requiere_revalidacion=1 (hash citado cc73607d80c5… ≠ vivo 9448eef69534…) | 2 | aplicado | `7588bb18c8… → d830dc41b9…` |
| 1846 | F22-Q-V46 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP-OP — marcado requiere_revalidacion=1 (hash citado cc73607d80c5… ≠ vivo 9448eef69534…) | 2 | aplicado | `d830dc41b9… → 45c9c430d1…` |
| 1847 | F22-Q-V46 · F16 arbiter: drift de módulo en PAT-FORM-CRITERIA-EVIDENCE-UPSERT — marcado requiere_revalidacion=1 (hash citado 5c7eded28022… ≠ vivo 7d1ac3c3b62a…) | 2 | aplicado | `45c9c430d1… → b464882e85…` |
| 1848 | F22-Q-V46 · F16 arbiter: revalidación de PAT-FORM-DELIVERY-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `b464882e85… → 2f813425da…` |
| 1849 | F22-Q-V46 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `2f813425da… → e73272801f…` |
| 1850 | F22-Q-V46 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `e73272801f… → 12c2ddfe99…` |
| 1851 | F22-Q-V46 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `12c2ddfe99… → bc38061aed…` |
| 1852 | F22-Q-V46 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `bc38061aed… → 83fca58dd7…` |
| 1853 | F22-Q-V46 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `83fca58dd7… → 031292ec80…` |
| 1854 | F22-Q-V46 · F16 arbiter: revalidación de PAT-FORM-SPEC-RECOVERY-1251 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `031292ec80… → f49223bd5c…` |
| 1855 | F22-Q-V46 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP-OP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `f49223bd5c… → 1578686e03…` |
| 1856 | F22-Q-V46 · F16 arbiter: revalidación de PAT-FORM-CRITERIA-EVIDENCE-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `1578686e03… → 1ada7cf623…` |
| 1857 | F22-Q-V46 · registrar el paquete v16 en deliverables con el modelo de recibo externo: sin recibo de plataforma queda NO_VERIFICADO (la copia local no es entrega) | 2 | aplicado | `1ada7cf623… → 7a8388232a…` |
| 1858 | F22-Q-V46 · cerrar la limpieza de sandboxes: max-dirs 6 para que la ventana inspeccione candidatos; re-anclar contratos por la puerta | 2 | aplicado | `7a8388232a… → 16cd529666…` |
| 1859 | F22-Q-V46 · recibo externo real del release v21-audit-16cd5296: registrar la entrega, cerrar RECIBO-EXTERNO-AUSENTE y DEUDA-H16, medir N6 con recibo | 4 | aplicado | `16cd529666… → 581a2a685c…` |
| 1860 | F22-Q-V47 (runner T14, dominio promo_hub): absorción automática vía mecanismos M0-M4 — 24 regla(s), 10 proceso(s) de ingesta, 10 almacén(es), evaluador promo-evaluador@dominio (nivel medicion_reproducible); fuentes ancladas por M1 (9); EVAL3 24/24 EJECUTADO (positiva+negativa ROJA+ausencia). | 58 | aplicado | `581a2a685c… → 29c36a8113…` |
| 1861 | F22-Q-V47 · enlazar los 24 criterios PROMO-HUB a C20 (generador de harness/skills adaptativo por dominio) para restaurar interconexion_criterios sin crear capacidades fuera del mapa C1 | 2 | aplicado | `29c36a8113… → ca15b5424f…` |
| 1862 | F22-Q-V47 · entrega del dominio promo_hub: app + export CSV real 24/24 y recibo GitHub; medir N6=2 | 2 | aplicado | `ca15b5424f… → 15835d49b4…` |
| 1863 | F22-Q-V47 · delta PROMO-HUB: censo/actividad de secciones y ancla/recibo externos con EVAL3 28/28 sobre el export real | 3 | aplicado | `15835d49b4… → e2aaf480d2…` |
| 1864 | F22-Q-V47 · supersede de 5 techos con criterios PROMO-HUB ejecutados (28/28): 3 C-MULTIMEDIA + ANCHOR_STALE + ENTREGA; queda SIGNATURE_INVALID por llave | 4 | aplicado | `e2aaf480d2… → 00e54b834b…` |
| 1865 | F22-Q-V47 · registrar la forma de criteria_supersede (op usada en #1864) para que PATTERN no tenga unidades sin forma | 2 | aplicado | `00e54b834b… → 14669f308e…` |
| 1866 | F22-Q-V47 · corregir el origen de PAT-FORM-CRITERIA-SUPERSEDE: ADR-T14-PROMO_HUB-001 no es citable por REF_RE (underscore); se cita ADR-027, que gobierna las formas | 2 | aplicado | `14669f308e… → 9d1d764f99…` |
| 1867 | F22-Q-V47 · corregir el origen de PAT-FORM-CRITERIA-SUPERSEDE a ADR-EVAL3-001 (citable y sin FUGA en la bóveda) | 2 | aplicado | `9d1d764f99… → 12989be49f…` |
| 1868 | F22-Q-V47 · corregir la medida de capacidades: los criterios superseded no cuentan como faltantes en el faro ni en el guard COMPLETA; re-anclar contratos | 2 | aplicado | `12989be49f… → 06974edc9f…` |
| 1869 | F22-Q-V47 · F16 arbiter: drift de módulo en PAT-FORM-CRITERIA-EVIDENCE-UPSERT — marcado requiere_revalidacion=1 (hash citado 7d1ac3c3b62a… ≠ vivo 72c2c4e0294a…) | 2 | aplicado | `06974edc9f… → 8da7d3c7ec…` |
| 1870 | F22-Q-V47 · F16 arbiter: drift de módulo en PAT-FORM-CRITERIA-SUPERSEDE — marcado requiere_revalidacion=1 (hash citado 7d1ac3c3b62a… ≠ vivo 72c2c4e0294a…) | 2 | aplicado | `8da7d3c7ec… → d794c60d2f…` |
| 1871 | F22-Q-V47 · F16 arbiter: revalidación de PAT-FORM-CRITERIA-EVIDENCE-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `d794c60d2f… → f0b88e68fd…` |
| 1872 | F22-Q-V47 · F16 arbiter: revalidación de PAT-FORM-CRITERIA-SUPERSEDE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `f0b88e68fd… → 325a9d4236…` |
| 1873 | F22-Q-V48 · H1: batería adversarial en 8 procesos con snapshot compartido solo-lectura; default serial; contract_sync del módulo nuevo y de tgd_package.py | 2 | aplicado | `325a9d4236… → e730a14574…` |
| 1874 | F22-Q-V48 · H1-C: activar default 8 workers tras igualdad 97/97 (1281.7 s frente a 1898.4 s serial) | 2 | aplicado | `e730a14574… → 0e258f954a…` |
| 1875 | F22-Q-V48 · H10: la herencia de H1 al hijo v11 queda bloqueada por OBS-1 (sin delivery_insert) y OBS-2 (sin reparar_derivacion_usa); se declara deuda, no se fuerza | 2 | aplicado | `0e258f954a… → 353d6a76ab…` |
| 1876 | F22-Q-V48 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado 9448eef69534… ≠ vivo ad2997fbe2ba…) | 2 | aplicado | `353d6a76ab… → b6ea5af511…` |
| 1877 | F22-Q-V48 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 9448eef69534… ≠ vivo ad2997fbe2ba…) | 2 | aplicado | `b6ea5af511… → 316d2787c7…` |
| 1878 | F22-Q-V48 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 9448eef69534… ≠ vivo ad2997fbe2ba…) | 2 | aplicado | `316d2787c7… → 829ae4ad53…` |
| 1879 | F22-Q-V48 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 9448eef69534… ≠ vivo ad2997fbe2ba…) | 2 | aplicado | `829ae4ad53… → 352306aae2…` |
| 1880 | F22-Q-V48 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP — marcado requiere_revalidacion=1 (hash citado 9448eef69534… ≠ vivo ad2997fbe2ba…) | 2 | aplicado | `352306aae2… → 32acc5eb15…` |
| 1881 | F22-Q-V48 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-RECOVERY-1251 — marcado requiere_revalidacion=1 (hash citado 9448eef69534… ≠ vivo ad2997fbe2ba…) | 2 | aplicado | `32acc5eb15… → 63b158dd8e…` |
| 1882 | F22-Q-V48 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP-OP — marcado requiere_revalidacion=1 (hash citado 9448eef69534… ≠ vivo ad2997fbe2ba…) | 2 | aplicado | `63b158dd8e… → 34761b5d9c…` |
| 1883 | F22-Q-V48 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `34761b5d9c… → fa14beca5a…` |
| 1884 | F22-Q-V48 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `fa14beca5a… → a740a629ba…` |
| 1885 | F22-Q-V48 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `a740a629ba… → 5363937379…` |
| 1886 | F22-Q-V48 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `5363937379… → f1cf913949…` |
| 1887 | F22-Q-V48 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `f1cf913949… → cffc5f96c9…` |
| 1888 | F22-Q-V48 · F16 arbiter: revalidación de PAT-FORM-SPEC-RECOVERY-1251 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `cffc5f96c9… → b0a35cc81d…` |
| 1889 | F22-Q-V48 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP-OP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `b0a35cc81d… → f58b366aa1…` |
| 1890 | F22-Q-V49 · H8: contract_sync de tgd_amend.py (dedup exacto del par patron/op/campos + TTL del mismo par) y OBS-3 del hijo v11 declarada en la deuda H10 | 3 | aplicado | `f58b366aa1… → 7c25a19f48…` |
| 1891 | F22-Q-V49 · H8: cierre del ciclo — tareas ancladas a #1890 y #1891; sync del motor y 7 patrones spec revalidados; regresion 97/97 post-sync en el ledger | 1 | aplicado | `7c25a19f48… → cf0837cd3b…` |
| 1892 | F22-Q-V49 · H10: upgrade del hijo v11 aplicado — OBS-1/OBS-2/OBS-3 cerrados, validate 53/53 y bateria diferencial 67/95=67/95; se declara la deuda de la base 67/95 | 3 | aplicado | `cf0837cd3b… → 5286dcaec1…` |
| 1893 | F22-Q-V49 · H10-B: fixes del ciclo 226 en el hijo (check 47 ruta de copia, drift AST del preflight, 3 patrones genericos) — bateria 69/95, 2 resueltas y 0 nuevas | 2 | aplicado | `5286dcaec1… → 00c977b2e2…` |
| 1894 | F22-Q-V49 · H5: entrega unica v34 registrada con recibo externo; OBS-1 DERIVA_ENTREGA 1->0; politica zip solo en entrega | 2 | aplicado | `00c977b2e2… → 982bbbf062…` |
| 1895 | F22-Q-V49 · 229: hijo vivo 95/95 y 53/53; 26 fallas clasificadas A=24/B=2/C=0 sin retiros; se cierran las deudas H10/H1 | 3 | aplicado | `982bbbf062… → 1cdc691721…` |
| 1896 | F22-Q-V49 · H11: una sola corrida de las familias f15/f16 por snapshot en el runner paralelo; evita los 6 timeouts de P29-P34 con 8 workers | 2 | aplicado | `1cdc691721… → 3d9d9122b1…` |
| 1897 | F22-Q-V49 · H11: cierre de tareas y anclaje de #1896 (cache de familia) y #1897 | 1 | aplicado | `3d9d9122b1… → 6d1807314c…` |
| 1898 | F22-Q-V52 Â· H-P: absorber como dominio gobernado el frontend local (read-only, intake, registro aditivo, harness, grafo 2D/3D) con puertos propios, propuestas por puerta y calidad medida | 20 | aplicado | `6d1807314c… → 90fa5e1de2…` |
| 1899 | F22-Q-V52 · H-P: corregir las aristas de proceso→módulo del frontend para OBS-2 (no son imports; pasan de usa a implementa) y anclar la tarea de cierre | 3 | aplicado | `90fa5e1de2… → fe93e57036…` |
| 1900 | F22-Q-V52 · H-P7: sincronizar el frontend final (CWV/flow/audit/check) y declarar el instalador V8 del hijo con modo -Restaurar 53/53 y puertos propios | 2 | aplicado | `fe93e57036… → d9931c6681…` |
| 1901 | F22-Q-V52 · H-P0/P1: corregir la resolución parent-vs-installed del frontend (workspace root y propuestas fuera del taller) y re-sincronizar el nucleo del hijo | 1 | aplicado | `d9931c6681… → 171ef496aa…` |
| 1902 | F22-Q-V52 · H-P: re-enrutar el flujo intake→puerta del frontend a P4 (subagentes) para no añadir el 9º vecino de P6; dict_check y batería deben volver a VERDE | 2 | aplicado | `171ef496aa… → d18519c1cc…` |
| 1903 | F22-Q-V52 ? H-P: deprecar la versi?n legacy del flujo intake?P6 (etiqueta mojibake de 1898) y dejar el intake en P4; P6 vuelve a 8 vecinos | 2 | aplicado | `d18519c1cc… → 1ff541c672…` |
| 1904 | ABORT tgd_amend: CHECK constraint failed: domain IN ('arquitectura','proceso','flujo de datos') | 0 | abortado | `1ff541c672… → 1ff541c672…` |
| 1905 | ABORT tgd_amend: TASK_ESTADO_INVALIDO: 'en_curso' | 0 | abortado | `1ff541c672… → 1ff541c672…` |
| 1906 | F22-Q-V52 · H-E/H-UX: absorber 6 necesidades de observación y el flujo de decisiones en vivo como artefactos gobernados, sin instrumentar el harness ni escribir snapshots | 3 | aplicado | `1ff541c672… → a61875a05a…` |
| 1907 | F22-Q-V52 · cierre de la puerta #1906: anclar tareas completadas, dar arista a la decisión de observación y limpiar el patrón de forma de task_upsert | 2 | aplicado | `a61875a05a… → 6f273227bb…` |
| 1908 | F22-Q-V52 · extender op_task_upsert por su puerta para que el extractor AST vea el campo reservada_a ya leido dinamicamente y re-anclar contratos (ADR-012/027) | 2 | aplicado | `6f273227bb… → 5d194b4caa…` |
| 1909 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-BINDINGS-UPSERT — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `5d194b4caa… → e4a11c330d…` |
| 1910 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-CAPABILITY-DECLARE — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `e4a11c330d… → 4f6f0fdf15…` |
| 1911 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-CAPABILITY-VENTANA — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `4f6f0fdf15… → 26e83738f8…` |
| 1912 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-CHECKPOINT-EVIDENCE — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `26e83738f8… → fb9190e0bb…` |
| 1913 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-CHECKPOINT-JOURNAL — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `fb9190e0bb… → 4eb3d647cd…` |
| 1914 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-CONTRACT-SYNC — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `4eb3d647cd… → 5dc01833f2…` |
| 1915 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-CRITERIA-INSERT — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `5dc01833f2… → 7b67a9ccef…` |
| 1916 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-CRITERIA-INSERT-SUFFIX — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `7b67a9ccef… → 87ae07a039…` |
| 1917 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-DEBT-INSERT — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `87ae07a039… → a6061c4bb3…` |
| 1918 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-DEBT-UPDATE — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `a6061c4bb3… → 926bdfefbc…` |
| 1919 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-DECISION-RETIRE — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `926bdfefbc… → f23bbc32e4…` |
| 1920 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-DECISION-UPSERT — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `f23bbc32e4… → a9c3a0c5e7…` |
| 1921 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-DELIVERY-UPDATE — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `a9c3a0c5e7… → 1e71bef2fd…` |
| 1922 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-DEPENDENCY-ADD — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `1e71bef2fd… → 7a4d008389…` |
| 1923 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-DEPENDENCY-DEPRECATE — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `7a4d008389… → 46c02b6330…` |
| 1924 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-ELEMENT-INSERT — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `46c02b6330… → 3a2356765b…` |
| 1925 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-ENTITY-UPSERT — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `3a2356765b… → 81e9c4a7d8…` |
| 1926 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-EXCEPTION-UPSERT — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `81e9c4a7d8… → 3f46dc005e…` |
| 1927 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-FLOW-ADD — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `3f46dc005e… → f14bcdc339…` |
| 1928 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-FLOW-ROUTE-ADD — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `f14bcdc339… → 03318589df…` |
| 1929 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-FLOW-SET — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `03318589df… → e62de1d628…` |
| 1930 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-LABEL-DEPRECATE — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `e62de1d628… → 42abd4ad7c…` |
| 1931 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-LITERAL-INSERT — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `42abd4ad7c… → 2ab0e18b32…` |
| 1932 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-META-SET — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `2ab0e18b32… → 394854cd77…` |
| 1933 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-INSERT — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `394854cd77… → 265332eec0…` |
| 1934 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-INSERT-SUFFIX — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `265332eec0… → 5078d930b0…` |
| 1935 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-STORE-AMEND — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `5078d930b0… → 28b98691ea…` |
| 1936 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-STORE-INSERT — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `28b98691ea… → 6afb209423…` |
| 1937 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-STORE-RECORD-UPSERT — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `6afb209423… → 60526c5b11…` |
| 1938 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-STORE-WRITER-DECLARE — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `60526c5b11… → 2d9dcaea0a…` |
| 1939 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-TASK-LINK-CORRECT — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `2d9dcaea0a… → 9a2d992a68…` |
| 1940 | F22-Q-V52 · F16 arbiter: drift de módulo en PAT-FORM-TASK-UPSERT — marcado requiere_revalidacion=1 (hash citado da14222e0026… ≠ vivo 81c31a6cb02a…) | 2 | aplicado | `9a2d992a68… → 0055e3c96f…` |
| 1941 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-BINDINGS-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `0055e3c96f… → 8099ac4100…` |
| 1942 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-CAPABILITY-DECLARE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `8099ac4100… → d1aa19cfa8…` |
| 1943 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-CAPABILITY-VENTANA — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `d1aa19cfa8… → df8b7951fd…` |
| 1944 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-CHECKPOINT-EVIDENCE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `df8b7951fd… → 8bc1cb140f…` |
| 1945 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-CHECKPOINT-JOURNAL — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `8bc1cb140f… → edec87563a…` |
| 1946 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-CONTRACT-SYNC — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `edec87563a… → 05be3654f1…` |
| 1947 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-CRITERIA-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `05be3654f1… → 0fcaa1acc7…` |
| 1948 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-CRITERIA-INSERT-SUFFIX — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `0fcaa1acc7… → 925f475e5a…` |
| 1949 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-DEBT-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `925f475e5a… → c884bb43e7…` |
| 1950 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-DEBT-UPDATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `c884bb43e7… → 32b36072d4…` |
| 1951 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-DECISION-RETIRE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `32b36072d4… → 94da2c6bdc…` |
| 1952 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-DECISION-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `94da2c6bdc… → 89135812fd…` |
| 1953 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-DELIVERY-UPDATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `89135812fd… → de09999224…` |
| 1954 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-DEPENDENCY-ADD — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `de09999224… → 1df888609f…` |
| 1955 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-DEPENDENCY-DEPRECATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `1df888609f… → 54d8b74f06…` |
| 1956 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-ELEMENT-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `54d8b74f06… → c8aecab2f4…` |
| 1957 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-ENTITY-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `c8aecab2f4… → b4107b100f…` |
| 1958 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-EXCEPTION-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `b4107b100f… → 9415c0c814…` |
| 1959 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-FLOW-ADD — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `9415c0c814… → 1050470126…` |
| 1960 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-FLOW-ROUTE-ADD — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `1050470126… → 66bc754520…` |
| 1961 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-FLOW-SET — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `66bc754520… → 50ba3043b9…` |
| 1962 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-LABEL-DEPRECATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `50ba3043b9… → e120e60bb9…` |
| 1963 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-LITERAL-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `e120e60bb9… → 370c69f922…` |
| 1964 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-META-SET — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `370c69f922… → 0a6f8667f6…` |
| 1965 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-PROCESS-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `0a6f8667f6… → ae191688af…` |
| 1966 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-PROCESS-INSERT-SUFFIX — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `ae191688af… → a2a10cac5e…` |
| 1967 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-STORE-AMEND — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `a2a10cac5e… → 4e749be2bc…` |
| 1968 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-STORE-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `4e749be2bc… → 8f5bf76161…` |
| 1969 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-STORE-RECORD-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `8f5bf76161… → 99de5426a9…` |
| 1970 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-STORE-WRITER-DECLARE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `99de5426a9… → 344ee94750…` |
| 1971 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-TASK-LINK-CORRECT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `344ee94750… → a25c1eda4f…` |
| 1972 | F22-Q-V52 · F16 arbiter: revalidación de PAT-FORM-TASK-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `a25c1eda4f… → 3043ddfa63…` |
| 1973 | F22-Q-V52 · F16 arbiter: PAT-FORM-CRITERIA-INSERT gana la variante [] (propuesta #560, validada contra el código local — changeset por la puerta) | 2 | aplicado | `3043ddfa63… → 6c4db8b2d6…` |
| 1974 | F22-Q-V53 · H-A3: absorber el registro de adaptadores de reloj de proceso y el subconjunto verificado de Diagram Design como capacidades con contrato y negativa supply-chain; flujo integral nivel 1/2 y diff de backup bajo demanda quedan como proyecciones read-only. | 4 | aplicado | `6c4db8b2d6… → dec575c7bb…` |
| 1975 | F22-Q-V53 · cierre de gobernanza: tareas completadas que anclan #1974 y #1975, con hallazgo Parte 0 y no-medibles T.11/T.12 ya registrados en F53-SES-002. | 1 | aplicado | `dec575c7bb… → 752160be42…` |
| 1976 | F22-Q-V53 · cierre 2: ARBITER-1975 gana evidencia verificable y ARBITER-1976 ancla el propio #1976; el mapa del panel se regenera con la herramienta derivada. | 1 | aplicado | `752160be42… → 2c9efa14f4…` |
| 1977 | F22-Q-V53 · re-anclar contratos AST: las puertas tgd_adapters_gate.py y tgd_diagram_gate.py declaran su cabecera de conexiones; contract_sync elimina el HEADER_LINE_MISSING que hizo fallar P24.8/P24.9/P26.1/P26.13. | 2 | aplicado | `2c9efa14f4… → 8c21a38327…` |
| 1978 | F22-Q-V54 · H-I8: absorber el estabilizador de arranque (handoff + presupuesto) como capability con contrato AST y negativa de desaparición al corregir; H-I1..I10 quedan medidos en el frontend. | 4 | aplicado | `8c21a38327… → a3722ac657…` |
| 1979 | F22-Q-V56 · absorber la propuesta gobernada de la próxima sesión: necesidad N-HANDOFF con sha b356d751… y su estabilizador ya declarado en #1978/ADR-HI-1; se registra como decisión y elemento con plan anclado, sin instalar nada desde la UI. | 4 | aplicado | `a3722ac657… → b1f9746dfd…` |
| 1980 | F22-Q-V56 · reparar el blast radius ciego de la decisión de próxima sesión: arista autoriza de ADR-NECESIDAD-HANDOFF-1979 a N-HANDOFF y cierre del changeset. | 2 | aplicado | `b1f9746dfd… → 34ae3d0ee5…` |
| 1981 | ABORT tgd_amend: CHECK constraint failed: kind IN ('humano','rol','entidad_externa','almacen_logico') | 0 | abortado | `34ae3d0ee5… → 34ae3d0ee5…` |
| 1982 | ABORT tgd_amend: TASK_CHANGESET_NO_APLICADO:TAREA-HANDOFF-1981:1981 | 0 | abortado | `34ae3d0ee5… → 34ae3d0ee5…` |
| 1983 | F22-Q-V56 · declarar los extremos de la arista autoriza para que H06 no quede ciego: entidades de la decisión y de la necesidad N-HANDOFF. | 2 | aplicado | `34ae3d0ee5… → e2e6765655…` |
| 1984 | F22-Q-V58 · absorber por la puerta la propuesta de próxima sesión marcada con check en Auditoría (sha bceb0efe), re-anclando NEXT_SESSION_PLAN_SHA y con su arista y extremo declarados; no instala nada. | 5 | aplicado | `e2e6765655… → 2c7e22f41e…` |
| 1985 | ABORT tgd_amend: FOREIGN KEY constraint failed | 0 | abortado | `2c7e22f41e… → 2c7e22f41e…` |
| 1986 | ABORT tgd_amend: TASK_CHANGESET_NO_APLICADO:TAREA-HQ-1985:1985 | 0 | abortado | `2c7e22f41e… → 2c7e22f41e…` |
| 1987 | ABORT tgd_amend: TASK_CHANGESET_NO_APLICADO:TAREA-HQ-1985:1986 | 0 | abortado | `2c7e22f41e… → 2c7e22f41e…` |
| 1988 | F22-Q-V60 ? H-Q1/Q2: gobernar la baseline de escrituras de taller/ y activar TALLER_WRITE_GOVERNED; cumplir con spec+battery_proof | 3 | aplicado | `2c7e22f41e… → 0a167cf5a2…` |
| 1989 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_taller_write_check.py excede límites: HEADER_LINE_MISSING: sin línea de cabecera de conexiones | 0 | abortado | `0a167cf5a2… → 0a167cf5a2…` |
| 1990 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_validate.py excede límites: FILE_TOO_LARGE: 57520B > 57344B; CONTRACT_FANOUT_EXCEEDED: 11 > 10 | 0 | abortado | `0a167cf5a2… → 0a167cf5a2…` |
| 1991 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_validate.py excede límites: CONTRACT_FANOUT_EXCEEDED: 11 > 10 | 0 | abortado | `0a167cf5a2… → 0a167cf5a2…` |
| 1992 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_validate.py excede límites: CONTRACT_FANOUT_EXCEEDED: 11 > 10 | 0 | abortado | `0a167cf5a2… → 0a167cf5a2…` |
| 1993 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_validate.py excede límites: CONTRACT_FANOUT_EXCEEDED: 11 > 10 | 0 | abortado | `0a167cf5a2… → 0a167cf5a2…` |
| 1994 | F22-Q-V61 · gobernar el check TALLER_WRITE_GOVERNED y el store de baseline: contrato AST, decision que autoriza, entidades, aristas, flujo y cierre; sin ruta absoluta | 7 | aplicado | `0a167cf5a2… → 62150412d6…` |
| 1995 | F22-Q-V61 · corrección gobernada de los 6 ROJOS introducidos por #1994: token de flujo, writer del store, nodo huérfano, conexiones sin arista y evidencia adversarial; sin amnistía ni fabricación de artefactos | 8 | aplicado | `62150412d6… → caa29cc9d6…` |
| 1996 | F22-Q-V61 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado ad2997fbe2ba… ≠ vivo 8af56aaefd23…) | 2 | aplicado | `caa29cc9d6… → 42aecc9d80…` |
| 1997 | F22-Q-V61 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado ad2997fbe2ba… ≠ vivo 8af56aaefd23…) | 2 | aplicado | `42aecc9d80… → 459fd99f72…` |
| 1998 | F22-Q-V61 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado ad2997fbe2ba… ≠ vivo 8af56aaefd23…) | 2 | aplicado | `459fd99f72… → 37c30cce3f…` |
| 1999 | F22-Q-V61 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado ad2997fbe2ba… ≠ vivo 8af56aaefd23…) | 2 | aplicado | `37c30cce3f… → 531631447c…` |
| 2000 | F22-Q-V61 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP — marcado requiere_revalidacion=1 (hash citado ad2997fbe2ba… ≠ vivo 8af56aaefd23…) | 2 | aplicado | `531631447c… → 5bf4b6c90f…` |
| 2001 | F22-Q-V61 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-RECOVERY-1251 — marcado requiere_revalidacion=1 (hash citado ad2997fbe2ba… ≠ vivo 8af56aaefd23…) | 2 | aplicado | `5bf4b6c90f… → 456428a545…` |
| 2002 | F22-Q-V61 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP-OP — marcado requiere_revalidacion=1 (hash citado ad2997fbe2ba… ≠ vivo 8af56aaefd23…) | 2 | aplicado | `456428a545… → 84afddfbcb…` |
| 2003 | F22-Q-V61 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `84afddfbcb… → 7ed8f6e436…` |
| 2004 | F22-Q-V61 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `7ed8f6e436… → 6df37c5b11…` |
| 2005 | F22-Q-V61 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `6df37c5b11… → 3a7dd4260a…` |
| 2006 | F22-Q-V61 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `3a7dd4260a… → 0554c1a40d…` |
| 2007 | F22-Q-V61 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `0554c1a40d… → 331f46854d…` |
| 2008 | F22-Q-V61 · F16 arbiter: revalidación de PAT-FORM-SPEC-RECOVERY-1251 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `331f46854d… → f3745d017d…` |
| 2009 | F22-Q-V61 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP-OP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `f3745d017d… → 33cc9b07c3…` |
| 2010 | F22-Q-V61 · gobernar la forma de entity_retire y re-anclar el extractor de patrones al módulo que define la op (ADR-027 §3 iii) | 3 | aplicado | `33cc9b07c3… → c9bf1cf3b7…` |
| 2011 | F22-Q-V61 · gobernar por la puerta el delta de la negativa controlada en 10_Frontend/README.md (sha + changeset + batería), sin amnistiar el ROJO | 3 | aplicado | `c9bf1cf3b7… → d2e1c52505…` |
| 2012 | F22-Q-V61 · cerrar el blast radius de ADR-HQ-DELTA-GOB con la arista que autoriza el store gobernado | 2 | aplicado | `d2e1c52505… → baa741edbb…` |
| 2013 | F22-Q-V61 · retirar por la puerta el contrato duplicado del check de escritura (tgd_taller_write_check.py era capability, no módulo propio) y reparar la arista sin extremo declarado de #2012 | 7 | aplicado | `baa741edbb… → 32a7f156ae…` |
| 2014 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_preflight.py excede límites: FILE_TOO_LARGE: 59397B > 59392B | 0 | abortado | `32a7f156ae… → 32a7f156ae…` |
| 2015 | ABORT tgd_amend: TASK_CHANGESET_NO_APLICADO:TAREA-HQ-EDGES:2014 | 0 | abortado | `32a7f156ae… → 32a7f156ae…` |
| 2016 | F22-Q-V61 · decaer las aristas 'usa' del módulo retirado para que la derivación OBS-2 vuelva a coincidir con la realidad | 3 | aplicado | `32a7f156ae… → 3802b481f3…` |
| 2017 | F22-Q-V61 · excluir los registros JSON estructurados de la amnistía §9 del diccionario (son dato con esquema, no átomos de prosa) para que P28.03 vuelva a 97/97 | 4 | aplicado | `3802b481f3… → a18dc031e7…` |
| 2018 | F22-Q-V61 · gobernar los cuatro archivos de UI/gateway que corrigen zona horaria, necesidades, branches, diff y procedencia de batería | 7 | aplicado | `a18dc031e7… → bf62e1ad1a…` |
| 2019 | F22-Q-V61 · gobernar la selección de necesidades abiertas para la próxima sesión como PROPUESTA (no instalación): sin veredicto de viabilidad se estudia, no se bloquea | 5 | aplicado | `bf62e1ad1a… → b2374765ef…` |
| 2020 | F22-Q-V61 · N-DRILL-EDAD seleccionada en la próxima sesión: hacer visible la edad del último drill de restauración y alertar a los 90 días, con sha del artefacto; gobernar el cambio de catalog.mjs | 4 | aplicado | `b2374765ef… → 852d064e9a…` |
| 2021 | F22-Q-V61 · abordar por la puerta la necesidad N-DRILL-EDAD ya trabajada en #2020: declararla como elemento gobernado con su decisión y tarea verificable para que salga de abiertas y pase a historial | 2 | aplicado | `852d064e9a… → a6715b27a7…` |
| 2022 | F22-Q-V61 · reparar la trazabilidad de N-DRILL-EDAD: arista decisión→necesidad y sha individual de evidencia (no el sha global del plan), citando la propuesta 69e916370ca0… | 3 | aplicado | `a6715b27a7… → 36ed9296b0…` |
| 2023 | F22-Q-V61 · cerrar la trazabilidad de N-DRILL-EDAD: declarar la entidad que da extremo a la arista y anclar tareas de cierre a #2021 y #2022 | 2 | aplicado | `36ed9296b0… → 899b74ca5e…` |
| 2024 | F22-Q-V61 · cerrar GATE-PLAN: tarea de cierre para #2023 y para este mismo #2024 | 1 | aplicado | `899b74ca5e… → beea968054…` |
| 2025 | F22-Q-V61 · PRIORIDAD trazabilidad: reglas de preflight que impiden a cualquier modelo dejar necesidades sin arista/entidad o changesets sin tarea de cierre, y check que impide repetir el sha global en el historial | 4 | aplicado | `beea968054… → 86c7647864…` |
| 2026 | F22-Q-V61 · F16 arbiter: drift de módulo en PAT-FORM-ENTITY-RETIRE — marcado requiere_revalidacion=1 (hash citado 368ea5e5a236… ≠ vivo 1d6d7590a7cf…) | 2 | aplicado | `86c7647864… → 02cd2feaa1…` |
| 2027 | F22-Q-V61 · F16 arbiter: revalidación de PAT-FORM-ENTITY-RETIRE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `02cd2feaa1… → a81daab0aa…` |
| 2028 | F22-Q-V61 · cerrar OBS-2: el nuevo validador de trazabilidad vive en tgd_graph.py y usa tgd_spec_gob.py; declarar la arista usa | 2 | aplicado | `a81daab0aa… → 2a612c8db7…` |
| 2029 | ABORT tgd_amend: name 'CHECKPOINT_SNAPSHOT_ROLLBACK' is not defined | 0 | abortado | `2a612c8db7… → 2a612c8db7…` |
| 2030 | F22-Q-V61 · reparar el enlace battery_proof↔estado de #2028 con la op tipada spec_proof_link y registrar su forma | 6 | aplicado | `2a612c8db7… → db9cee9eba…` |
| 2031 | F22-Q-V61 · corregir el falso positivo de ADV: una arista dependency_add no muta el motor; solo contract_sync o declaración/retiro de contratos cuenta como mutación | 4 | aplicado | `db9cee9eba… → ca2f044981…` |
| 2032 | F22-Q-V61 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado 8af56aaefd23… ≠ vivo 4c553fbd8cf0…) | 2 | aplicado | `ca2f044981… → eba7f7e10b…` |
| 2033 | F22-Q-V61 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 8af56aaefd23… ≠ vivo 4c553fbd8cf0…) | 2 | aplicado | `eba7f7e10b… → 31c42e7258…` |
| 2034 | F22-Q-V61 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 8af56aaefd23… ≠ vivo 4c553fbd8cf0…) | 2 | aplicado | `31c42e7258… → d59bf3a027…` |
| 2035 | F22-Q-V61 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 8af56aaefd23… ≠ vivo 4c553fbd8cf0…) | 2 | aplicado | `d59bf3a027… → 4d587f6560…` |
| 2036 | F22-Q-V61 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP — marcado requiere_revalidacion=1 (hash citado 8af56aaefd23… ≠ vivo 4c553fbd8cf0…) | 2 | aplicado | `4d587f6560… → 8c6dfff1fd…` |
| 2037 | F22-Q-V61 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-RECOVERY-1251 — marcado requiere_revalidacion=1 (hash citado 8af56aaefd23… ≠ vivo 4c553fbd8cf0…) | 2 | aplicado | `8c6dfff1fd… → d7488463a0…` |
| 2038 | F22-Q-V61 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP-OP — marcado requiere_revalidacion=1 (hash citado 8af56aaefd23… ≠ vivo 4c553fbd8cf0…) | 2 | aplicado | `d7488463a0… → 4e1dee11fb…` |
| 2039 | F22-Q-V61 · F16 arbiter: drift de módulo en PAT-FORM-ENTITY-RETIRE — marcado requiere_revalidacion=1 (hash citado 1d6d7590a7cf… ≠ vivo 944d172374cb…) | 2 | aplicado | `4e1dee11fb… → cecd5fec96…` |
| 2040 | F22-Q-V61 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `cecd5fec96… → 4a86398bf7…` |
| 2041 | F22-Q-V61 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `4a86398bf7… → e742b99e6a…` |
| 2042 | F22-Q-V61 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `e742b99e6a… → b99e084f2d…` |
| 2043 | F22-Q-V61 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `b99e084f2d… → 41a5f3f0ec…` |
| 2044 | F22-Q-V61 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `41a5f3f0ec… → c9b170d6d6…` |
| 2045 | F22-Q-V61 · F16 arbiter: revalidación de PAT-FORM-SPEC-RECOVERY-1251 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `c9b170d6d6… → 03cc5a2faa…` |
| 2046 | F22-Q-V61 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP-OP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `03cc5a2faa… → 333e18f572…` |
| 2047 | F22-Q-V61 · F16 arbiter: revalidación de PAT-FORM-ENTITY-RETIRE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `333e18f572… → 006bd76aed…` |
| 2048 | F22-Q-V61 · PRIORIDAD trazabilidad: añadir P28.05-07 a la batería para cubrir las tres negativas de R15 y sostener el denominador 97 | 2 | aplicado | `006bd76aed… → 417479ccb9…` |
| 2049 | F22-Q-V61 ? R15 no debe romper los fixtures de bater?a: exenci?n declarada para spec_version 9.0 con defecto medido BATERIA_FIXTURE_ | 2 | aplicado | `417479ccb9… → 7127e52bb3…` |
| 2050 | F22-Q-V61 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-PROOF-LINK — marcado requiere_revalidacion=1 (hash citado 944d172374cb… ≠ vivo a4b78ca9fec0…) | 2 | aplicado | `7127e52bb3… → 3d2b893bf2…` |
| 2051 | F22-Q-V61 · F16 arbiter: drift de módulo en PAT-FORM-ENTITY-RETIRE — marcado requiere_revalidacion=1 (hash citado 944d172374cb… ≠ vivo a4b78ca9fec0…) | 2 | aplicado | `3d2b893bf2… → 32500f4176…` |
| 2052 | F22-Q-V61 · F16 arbiter: revalidación de PAT-FORM-SPEC-PROOF-LINK — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `32500f4176… → 49035778e5…` |
| 2053 | F22-Q-V61 · F16 arbiter: revalidación de PAT-FORM-ENTITY-RETIRE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `49035778e5… → 0861e2c679…` |
| 2054 | F22-Q-V61 ? R15: la exenci?n de fixtures se identifica por defecto_medido BATERIA_FIXTURE_ (construir ya no usa spec_version 9.0) | 2 | aplicado | `0861e2c679… → 01530fd6ce…` |
| 2055 | F22-Q-V61 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-PROOF-LINK — marcado requiere_revalidacion=1 (hash citado a4b78ca9fec0… ≠ vivo 13f6fe04ac28…) | 2 | aplicado | `01530fd6ce… → 11cccfe1c5…` |
| 2056 | F22-Q-V61 · F16 arbiter: drift de módulo en PAT-FORM-ENTITY-RETIRE — marcado requiere_revalidacion=1 (hash citado a4b78ca9fec0… ≠ vivo 13f6fe04ac28…) | 2 | aplicado | `11cccfe1c5… → 5545c60528…` |
| 2057 | F22-Q-V61 · F16 arbiter: revalidación de PAT-FORM-SPEC-PROOF-LINK — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `5545c60528… → 6145918151…` |
| 2058 | F22-Q-V61 · F16 arbiter: revalidación de PAT-FORM-ENTITY-RETIRE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `6145918151… → 4d8ecb3988…` |
| 2059 | F22-Q-V61 ? auditor?a externa convertida en hip?tesis y verificada: corregir ramas N2, documentaci?n PROMO_HUB y script hu?rfano | 10 | aplicado | `4d8ecb3988… → 2de9621348…` |
| 2060 | F22-Q-V61 ? /api/process-coverage expone el nivel del proceso para que la vista distinga N1/N2/N3 con dato medido | 2 | aplicado | `2de9621348… → 56b5c1a954…` |
| 2061 | F22-Q-V61 ? siguiente del handoff: veredicto de viabilidad gobernado de las necesidades abiertas (6 vivas; el handoff dec?a 7 y N-DRILL-EDAD ya fue abordada) | 9 | aplicado | `56b5c1a954… → 1c37ecb9d7…` |
| 2062 | F22-Q-V61 ? F1: corregir cabeceras rancias de HANDOFF_234.json y declarar valor vivo en HQ.json | 7 | aplicado | `1c37ecb9d7… → a53a1f7b2f…` |
| 2063 | F22-Q-V61 ? F2: ejecutar por la puerta las 6 necesidades con veredicto de viabilidad gobernado | 31 | aplicado | `a53a1f7b2f… → ede0b9067d…` |
| 2064 | F22-Q-V61 ? F1-F4: tabla de propuestas sin inferencia, aristas declaradas y seleccionables, movimiento SSE real | 9 | aplicado | `ede0b9067d… → b460852d0e…` |
| 2065 | F22-Q-V61 ? correccion de trazabilidad de bateria: #2064 re-anco 88/97 como 97/97; se re-ejecuta y se declara | 4 | aplicado | `b460852d0e… → 4a775bc7be…` |
| 2066 | ABORT tgd_amend: DECISION_INMUTABLE: el id ya existe con otro texto o sin sustituta accepted; crear un id nuevo y declarar supersedes | 0 | abortado | `4a775bc7be… → 4a775bc7be…` |
| 2067 | F22-Q-V61 ? decision sucesora que corrige el texto 97/99 a 97/97 | 3 | aplicado | `4a775bc7be… → cf1cf092dc…` |
| 2068 | F22-Q-V61 ? algoritmo: cache AST por proceso en ast_sha256 y reuso del arbol en extraer_contrato (misma semantica, hashes identicos) | 4 | aplicado | `cf1cf092dc… → 899a6486ec…` |
| 2069 | F22-Q-V61 ? algoritmo: OBS-3 en una pasada (conteo por extremo) en vez de 8292 COUNT por token | 4 | aplicado | `899a6486ec… → 1df44383a1…` |
| 2070 | F22-Q-V61 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-PROOF-LINK — marcado requiere_revalidacion=1 (hash citado 13f6fe04ac28… ≠ vivo d6c5133766df…) | 2 | aplicado | `1df44383a1… → 3fecb59fdd…` |
| 2071 | F22-Q-V61 · F16 arbiter: drift de módulo en PAT-FORM-ENTITY-RETIRE — marcado requiere_revalidacion=1 (hash citado 13f6fe04ac28… ≠ vivo d6c5133766df…) | 2 | aplicado | `3fecb59fdd… → 2a1a796c9e…` |
| 2072 | F22-Q-V61 · F16 arbiter: revalidación de PAT-FORM-SPEC-PROOF-LINK — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `2a1a796c9e… → 56fd07a43c…` |
| 2073 | F22-Q-V61 · F16 arbiter: revalidación de PAT-FORM-ENTITY-RETIRE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `56fd07a43c… → e522a4c4ef…` |
| 2074 | F22-Q-V61 ? tarjeta de agentes sin constantes rancias: checks derivados por AST (72) y ops observadas en specs (38) | 3 | aplicado | `e522a4c4ef… → 016324513f…` |
| 2075 | F22-Q-V61 ? algoritmo: check54 en una pasada BFS (padres/docs/guardas/dumps) y H3 sin ast.dump por funcion | 4 | aplicado | `016324513f… → e5c54f1c7e…` |
| 2076 | F22-Q-V61 ? algoritmo: cobertura de checkpoints por bisect + excepcion de techo autorizada (tamano 60000, exports 72) | 4 | aplicado | `e5c54f1c7e… → 6ea08a5747…` |
| 2077 | F22-Q-V61 ? algoritmo: cache de textos y arboles por modulo en el arbitro de patrones | 4 | aplicado | `6ea08a5747… → 857b2341c9…` |
| 2078 | F22-Q-V61 ? algoritmo: cache de arboles AST compartida y de locales por directorio (utc reutiliza arboles) | 4 | aplicado | `857b2341c9… → 5af2d85830…` |
| 2079 | F22-Q-V61 ? algoritmo: hallazgos test cargados una vez por proceso (sustituye LIKE x4 por changeset, conteos identicos 1914/1914) | 4 | aplicado | `5af2d85830… → 380d6629a8…` |
| 2080 | F22-Q-V62 batería: tgd_validate --solo <checks> (subconjunto declarado, default los 72 intacto) + excepción de techo 60000 declarada para tgd_validate.py | 4 | aplicado | `380d6629a8… → c9c7b14a72…` |
| 2081 | F22-Q-V62 batería: _validar(copia, solo) en P01/P06-P15 (11 sitios, sandbox 11/11) + reproducir_* full | 4 | aplicado | `c9c7b14a72… → 5bea27ccb1…` |
| 2082 | F22-Q-V62 batería: --solo H02 en P24.7 (1ª corrida) y --solo PREFLIGHT en P25.18 (x2); VERDE-total queda full | 4 | aplicado | `5bea27ccb1… → e3bef9e00a…` |
| 2083 | F22-Q-V62 batería: --solo HONESTY en P28.04/P30 y --solo PATTERN en el drift de P31; base/final full | 4 | aplicado | `e3bef9e00a… → b36c47119f…` |
| 2084 | F22-Q-V62 motor: micro-test vivo roto (fundación sin revisores DECISION_SIN_REVISION + E3c contra PARED-SQL-PROSA) | 4 | aplicado | `b36c47119f… → 5637eb3e87…` |
| 2085 | F22-Q-V62 motor: base fresca — derivar_grafo FK-seguro (ADR-030/033) + micro-test autocontenido DIAG/H06 | 4 | aplicado | `5637eb3e87… → 2909fc865a…` |
| 2086 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-PROOF-LINK — marcado requiere_revalidacion=1 (hash citado d6c5133766df… ≠ vivo a590fecf16e5…) | 2 | aplicado | `2909fc865a… → f9f17e9730…` |
| 2087 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-ENTITY-RETIRE — marcado requiere_revalidacion=1 (hash citado d6c5133766df… ≠ vivo a590fecf16e5…) | 2 | aplicado | `f9f17e9730… → f029053dc1…` |
| 2088 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-SPEC-PROOF-LINK — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `f029053dc1… → 67222309d2…` |
| 2089 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-ENTITY-RETIRE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `67222309d2… → 3cd23b2298…` |
| 2090 | F22-Q-V62 molde: instalador/nucleo refrescado al motor vivo (94 py + frontend) con génesis adaptada y deuda declarada DEUDA-MOLDE-VIVO-72 | 4 | aplicado | `3cd23b2298… → 67349a3dac…` |
| 2091 | F22-Q-V62 algoritmo: extraer_contrato reusa arbol_cacheado (huella identica 89/90, 1.36->0.92s) | 4 | aplicado | `67349a3dac… → 4031c669bf…` |
| 2092 | F22-Q-V62 batería: familias f15/f16 solapadas con el pool + worker por PID (sandbox 5/5) | 4 | aplicado | `4031c669bf… → 2412daf4d9…` |
| 2093 | F22-Q-V62 batería: workers por defecto = min(8, cpu_count) (A/B 238s vs 225s, sin regresion) | 4 | aplicado | `2412daf4d9… → 1c06833796…` |
| 2094 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_checks_v2.py excede límites: FILE_TOO_LARGE: 58033B > 57344B | 0 | abortado | `1c06833796… → 1c06833796…` |
| 2095 | F22-Q-V62 motor: AGENTS-NUCLEO/HIJO-VERIFIED adaptados al perfil agnostico (sin degradar el taller) | 4 | aplicado | `1c06833796… → 71ef6371b3…` |
| 2096 | F22-Q-V62 molde: genesis v2 (manifiesto publicado, entrega ZIP real, dataset reconciliado con secuencia, vistas finales) — hijo fresco 68/72 | 4 | aplicado | `71ef6371b3… → b3e9bfad11…` |
| 2097 | F22-Q-V62 batería: familias en paralelo entre si (solape con pool descartado: timeout f16 medido en corrida final) | 4 | aplicado | `b3e9bfad11… → 9703da7902…` |
| 2098 | F22-Q-V62 batería: snapshot con pycache CHECKED_HASH heredado por copias (rancio por timestamp descartado por medido) | 4 | aplicado | `9703da7902… → c303de1ff1…` |
| 2099 | F22-Q-V62 algoritmo: check_54 reusa arbol_cacheado (detalle identico, 1.19->0.85s en caliente) | 4 | aplicado | `c303de1ff1… → 9d834d722a…` |
| 2100 | F22-Q-V62 grafo: derivar aristas usa desde contracts (contract_sync raiz) — OBS-2 tras #2099 | 5 | aplicado | `9d834d722a… → bc0f93b0e5…` |
| 2101 | F22-Q-V62 motor: A01/A03/CAP-01/CAP-05 NO_APLICA por perfil agnostico sin opt-in (dominio no se siembra) | 4 | aplicado | `bc0f93b0e5… → 6b7f0119c2…` |
| 2102 | F22-Q-V62 molde: sincronizar nucleo con motor mejorado (extraer-tree, familias, workers, hash-pyc, check54-tree, perfil) — hijo fresco 72/72 | 4 | aplicado | `6b7f0119c2… → 30bc615167…` |
| 2103 | F22-Q-V62 frontend: vista Flujo en llano (etapas por defecto, strip veraz, rechazos traducidos) + diagrama Archify del camino | 6 | aplicado | `30bc615167… → 6d21f1c8de…` |
| 2104 | F22-Q-V62 frontend: baseline TALLER_WRITE canonica (10_Frontend/...) tras #2103 — filas con prefijo taller/ quedan huerfanas declaradas | 6 | aplicado | `6d21f1c8de… → 226c2d2e45…` |
| 2105 | F22-Q-V62 frontend UX: Flujo entendible para no-tecnicos (intro guiada, strip clicable a evidencia, niveles y etiquetas llanas, procesos agrupados) | 4 | aplicado | `226c2d2e45… → 90fae7e1de…` |
| 2106 | F22-Q-V62 frontend: panel Las 97 en Flujo (artefacto de la ultima corrida, check por prueba, sin-dato declarado) | 4 | aplicado | `90fae7e1de… → d00fb3fd16…` |
| 2107 | F22-Q-V62 algoritmo 1.1: extraer_contrato reusa ast_sha256 cacheado (huellas 89/90, 1.09->0.26s) | 4 | aplicado | `d00fb3fd16… → e5b0131e28…` |
| 2108 | F22-Q-V62 algoritmo 1.2: IMPACT-EVIDENCE una pasada con preloads (1.54->0.29s, listas identicas) | 4 | aplicado | `e5b0131e28… → e34856ba85…` |
| 2109 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_common.py excede límites: FILE_TOO_LARGE(exports): 35 > 34 | 0 | abortado | `e34856ba85… → e34856ba85…` |
| 2110 | F22-Q-V62 algoritmo 1.5: hashing canonico en streaming (digests identicos, defect_log 0.46->0.38s) | 4 | aplicado | `e34856ba85… → aaa909d3ef…` |
| 2111 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_checkpoints.py excede límites: FILE_TOO_LARGE: 62560B > 60000B; FILE_TOO_LARGE(exports): 73 > 72 | 0 | abortado | `aaa909d3ef… → aaa909d3ef…` |
| 2112 | F22-Q-V62 algoritmo 1.3+1.4: CHECKPOINTS con precarga unica por verificar (1.92->1.28s, listas identicas) | 4 | aplicado | `aaa909d3ef… → 4b269898fb…` |
| 2113 | F22-Q-V62 algoritmo 1.6a: check_54 regex precompiladas + import unico + sin leer fuente con arbol (hallazgos identicos) | 4 | aplicado | `4b269898fb… → 563f261c04…` |
| 2114 | F22-Q-V62 algoritmo 1.7+1.8: OBS-2 por sets precargados y file_sha256 con cache en proceso (listas identicas) | 4 | aplicado | `563f261c04… → f14479b467…` |
| 2115 | F22-Q-V62 algoritmo 1.9: arbol AST compartido entre preflight, diagnostic y arbiter (salidas identicas) | 4 | aplicado | `f14479b467… → b5fa991a2f…` |
| 2116 | F22-Q-V62 algoritmo 1.10: amend sin triple trabajo (sincronizar/F16/derivar con preloads, salidas identicas) | 4 | aplicado | `b5fa991a2f… → 3a1081ff78…` |
| 2117 | F22-Q-V62 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado 4c553fbd8cf0… ≠ vivo 6bf29969b1b9…) | 2 | aplicado | `3a1081ff78… → b8a08e876c…` |
| 2118 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 4c553fbd8cf0… ≠ vivo 6bf29969b1b9…) | 2 | aplicado | `b8a08e876c… → 9f99ff983d…` |
| 2119 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 4c553fbd8cf0… ≠ vivo 6bf29969b1b9…) | 2 | aplicado | `9f99ff983d… → c59f8ed976…` |
| 2120 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 4c553fbd8cf0… ≠ vivo 6bf29969b1b9…) | 2 | aplicado | `c59f8ed976… → b34f9f6ebd…` |
| 2121 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP — marcado requiere_revalidacion=1 (hash citado 4c553fbd8cf0… ≠ vivo 6bf29969b1b9…) | 2 | aplicado | `b34f9f6ebd… → be61085978…` |
| 2122 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-RECOVERY-1251 — marcado requiere_revalidacion=1 (hash citado 4c553fbd8cf0… ≠ vivo 6bf29969b1b9…) | 2 | aplicado | `be61085978… → 09cb6bc9b7…` |
| 2123 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP-OP — marcado requiere_revalidacion=1 (hash citado 4c553fbd8cf0… ≠ vivo 6bf29969b1b9…) | 2 | aplicado | `09cb6bc9b7… → 35de3de23e…` |
| 2124 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-PROOF-LINK — marcado requiere_revalidacion=1 (hash citado a590fecf16e5… ≠ vivo e0bf653fdc40…) | 2 | aplicado | `35de3de23e… → f5833da8f9…` |
| 2125 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-ENTITY-RETIRE — marcado requiere_revalidacion=1 (hash citado a590fecf16e5… ≠ vivo e0bf653fdc40…) | 2 | aplicado | `f5833da8f9… → 8683bba351…` |
| 2126 | F22-Q-V62 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `8683bba351… → 433185b22a…` |
| 2127 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `433185b22a… → 23bf20a834…` |
| 2128 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `23bf20a834… → 83cb8d13b8…` |
| 2129 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `83cb8d13b8… → 06f4929d41…` |
| 2130 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `06f4929d41… → 925c686da6…` |
| 2131 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-SPEC-RECOVERY-1251 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `925c686da6… → 65c079a27f…` |
| 2132 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP-OP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `65c079a27f… → 07d939b961…` |
| 2133 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-SPEC-PROOF-LINK — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `07d939b961… → 57b9568aac…` |
| 2134 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-ENTITY-RETIRE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `57b9568aac… → d31918dd54…` |
| 2135 | F22-Q-V62 algoritmo 1.11: memoizacion solo-lectura de hash_tabla/state_hash con invalidacion por data_version | 4 | aplicado | `d31918dd54… → 0f6988d52a…` |
| 2136 | F22-Q-V62 bateria B1+B2+B3: familias en procesos paralelos, hash-pyc en copias de familia y scheduling LPT (subconjunto 5/5) | 4 | aplicado | `0f6988d52a… → 05ffa06ee3…` |
| 2137 | F22-Q-V62 H2: cache AST persistente firmada opt-in entre procesos (frio 4.81s -> caliente 2.5s en F09-copia, tamper recomputado) | 4 | aplicado | `05ffa06ee3… → 7de57412eb…` |
| 2138 | BATOPT S1: workers por defecto cpu//2 tope 4 (E3 back-to-back W2 mejor; CPU x4.7 a W8; sandbox 6/6) | 4 | aplicado | `7de57412eb… → ae6825671c…` |
| 2139 | BATOPT S2: telemetria copias/subprocesos por prueba en el JSON de bateria (conteos E0 exactos en sandbox) | 4 | aplicado | `ae6825671c… → 21ab60dae1…` |
| 2140 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_battery.py excede límites: FILE_TOO_LARGE: 59717B > 57344B; FILE_TOO_LARGE(exports): 37 > 34 | 0 | abortado | `21ab60dae1… → 21ab60dae1…` |
| 2141 | BATOPT S3: hardcopy whitelist + _escribible + guardian stat + caso P36 (copia 4.9->2.5s mediana; snapshot intacto) | 4 | aplicado | `21ab60dae1… → 37772bb0e5…` |
| 2142 | BATOPT S3b grafo: contract_sync deriva arista usa f11d->battery (OBS-2 ROJO tras #2141) | 5 | aplicado | `37772bb0e5… → 4669b3c240…` |
| 2143 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_battery.py excede límites: FILE_TOO_LARGE: 60142B > 60000B | 0 | abortado | `4669b3c240… → 4669b3c240…` |
| 2144 | BATOPT S5: casos P37 (UTC-EXPLICITO plantado) y P38 (tamper cache AST) - denominador 98->100 | 4 | aplicado | `4669b3c240… → 907c0dfedb…` |
| 2145 | BATOPT S5b: P38 con --sin-diario para no confundir el sellado fail-closed con la cache (post-#2144) | 4 | aplicado | `907c0dfedb… → dc958401ba…` |
| 2146 | BATOPT frontend: panel de bateria sin denominador tecleado (100 casos) + telemetria copias/subprocesos visible | 5 | aplicado | `dc958401ba… → 5fca83e7f3…` |
| 2147 | BATOPT molde: nucleo sincronizado con motor vivo (#2138-#2146) + frontend vivo; hijo fresco 72/72 medido en staging | 3 | aplicado | `5fca83e7f3… → dec2fc16ca…` |
| 2148 | BATOPT deps: tgd_deps.py (0.18s, SQL-match en 3 nodos) + obligacion en tarjeta de arranque | 5 | aplicado | `dec2fc16ca… → 67e3aaf5b3…` |
| 2149 | ABORT tgd_amend: cannot unpack non-iterable NoneType object | 0 | abortado | `67e3aaf5b3… → 67e3aaf5b3…` |
| 2150 | BATOPT BAT8: detalle de derivaciones sin truncar a media palabra (fantasma tg de #2148) + regla legacy acotada en OBS-2 | 4 | aplicado | `67e3aaf5b3… → 066f147126…` |
| 2151 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-PROOF-LINK — marcado requiere_revalidacion=1 (hash citado e0bf653fdc40… ≠ vivo 709cdb21d2ac…) | 2 | aplicado | `066f147126… → 88ca48b86d…` |
| 2152 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-ENTITY-RETIRE — marcado requiere_revalidacion=1 (hash citado e0bf653fdc40… ≠ vivo 709cdb21d2ac…) | 2 | aplicado | `88ca48b86d… → 2a52bbd4a9…` |
| 2153 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-SPEC-PROOF-LINK — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `2a52bbd4a9… → 086faaa3c9…` |
| 2154 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-ENTITY-RETIRE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `086faaa3c9… → 3908cab4b4…` |
| 2155 | BATOPT atlas: dependencias por direccion para humanos y agentes (depsOf == tgd_deps en grafo real) + enlace directo por nodo | 4 | aplicado | `3908cab4b4… → 9a0f0dc97e…` |
| 2156 | BATOPT molde: nucleo sincronizado con motor vivo (#2138-#2146) + frontend vivo; hijo fresco 72/72 medido en staging | 3 | aplicado | `9a0f0dc97e… → 6addda8424…` |
| 2157 | BATOPT Rust R1: extractor tgd_rust_extract (canary CAP:EXTRACTOR_RUST_STDLIB) + caso P39; denominador 100->101 | 5 | aplicado | `6addda8424… → 062533a03f…` |
| 2158 | BATOPT Rust R1b: extractor usa tgd_common.file_sha256 (hijo fresco H07 71/72 -> 72/72 medido) | 5 | aplicado | `062533a03f… → c3515403c9…` |
| 2159 | BATOPT molde: nucleo sincronizado con motor vivo (#2138-#2146) + frontend vivo; hijo fresco 72/72 medido en staging | 3 | aplicado | `c3515403c9… → a0a1efd225…` |
| 2160 | BATOPT Go G1: extractor tgd_go_extract (canary CAP:EXTRACTOR_GO_STDLIB) + caso P40; denominador 101->102 | 5 | aplicado | `a0a1efd225… → 866c52ba94…` |
| 2161 | BATOPT Go G1b grafo: contract_sync raiz deriva usa go_extract->common (OBS-2 tras #2160) | 5 | aplicado | `866c52ba94… → 527ba1c210…` |
| 2162 | BATOPT A1: ancla de contratos de dominio Rust/Go por perfil (meta DOMINIO_EXTRAER_RAICES, sin efecto sin declarar) | 5 | aplicado | `527ba1c210… → 5b44860bef…` |
| 2163 | BATOPT MWG: tablas Flujo/Atlas segun guia responsive-table (caption, region tabindex, scope, sticky, container) | 6 | aplicado | `5b44860bef… → f9ea9e6a08…` |
| 2164 | BATOPT molde: nucleo sincronizado con motor vivo (#2138-#2146) + frontend vivo; hijo fresco 72/72 medido en staging | 3 | aplicado | `f9ea9e6a08… → a6e7765929…` |
| 2165 | BATOPT honestidad: sin checks fabricados (CAP-02 derivado, Sesion sin check inventado) + paginacion de propuestas 154 | 6 | aplicado | `a6e7765929… → 53c1f000cb…` |
| 2166 | JEV-CFG: proveedor/modelo/endpoint gobernados por ssot_meta (precedencia entorno>meta>defaults); llave solo por entorno | 8 | aplicado | `53c1f000cb… → 1e118dc684…` |
| 2167 | BATOPT molde: nucleo sincronizado con motor vivo (#2138-#2146) + frontend vivo; hijo fresco 72/72 medido en staging | 3 | aplicado | `1e118dc684… → ec89675fc8…` |
| 2168 | BATOPT flujo: etapas nivel1/2 alineadas a la arquitectura vigente (tgd_deps/JEV/bateria telemetrica) + chip JEV en Sesion | 5 | aplicado | `ec89675fc8… → a9b5b0a5dd…` |
| 2169 | BATOPT S-A: Sesion/Flujo accionable (totales BD, colores+subdivisiones, detalle al clic, JEV visible) + declaracion de atomicidad | 9 | aplicado | `a9b5b0a5dd… → 189a707225…` |
| 2170 | BATOPT S-B: Auditoria accionable (razonamiento con tasa sin-pasos visible, leyes citadas reales, censo sin blanco, contador de propuestas) | 4 | aplicado | `189a707225… → b987c90016…` |
| 2171 | BATOPT molde: nucleo sincronizado con motor vivo (#2138-#2146) + frontend vivo; hijo fresco 72/72 medido en staging | 3 | aplicado | `b987c90016… → e8681dae65…` |
| 2172 | BATOPT S-C: metrica Patrones visible en Auditoria (vault+sha) + seccion JEV en Harness (variable/proveedor/modelo sin secretos, guardado como propuesta) | 5 | aplicado | `e8681dae65… → 0725285d5b…` |
| 2173 | BATOPT molde: nucleo sincronizado con motor vivo (#2138-#2146) + frontend vivo; hijo fresco 72/72 medido en staging | 3 | aplicado | `0725285d5b… → 137791f32b…` |
| 2174 | BATOPT E1: tgd_encoding_check caza UTF-16/mojibake (baseline vivo 13 declarados) + caso P41; denominador 102->103 | 5 | aplicado | `137791f32b… → 5ef2cf6542…` |
| 2175 | BATOPT P1: tgd_proceso checklist obligatoria completa (16 procesos nombrados) + caso P42; denominador 103->104 | 5 | aplicado | `5ef2cf6542… → 4f1c5f7bd6…` |
| 2176 | BATOPT D1: salud del dataset de entrenamiento (ruido unico 110 sin veredicto) + exportacion depurada v1 + caso P43; denominador 104->105 | 5 | aplicado | `4f1c5f7bd6… → 25f1eeb5fa…` |
| 2177 | BATOPT molde: nucleo sincronizado con motor vivo (#2138-#2146) + frontend vivo; hijo fresco 72/72 medido en staging | 3 | aplicado | `25f1eeb5fa… → 274d3bf25e…` |
| 2178 | BATOPT D2: dedup por spec_sha en exportacion (29 duplicadas fuera) + stats de contaminacion en manifiesto; P43 actualizada | 5 | aplicado | `274d3bf25e… → 2f8d1048f3…` |
| 2179 | BATOPT UI2: Registro con patron recomendado+seleccion y Auditoria con seccion Dataset (salud/export/conexiones) via /api/dataset | 8 | aplicado | `2f8d1048f3… → 620fbce245…` |
| 2180 | BATOPT molde: nucleo sincronizado con motor vivo (#2138-#2146) + frontend vivo; hijo fresco 72/72 medido en staging | 3 | aplicado | `620fbce245… → 6ed65640c2…` |
| 2181 | BATOPT D3: ejemplos de adjudicacion v2 con split temporal + descontaminacion asertada + benchmark base; P43 actualizada | 5 | aplicado | `6ed65640c2… → bc8c9dee88…` |
| 2182 | BATOPT UI3: seccion Dataset en Auditoria (salud/conexiones/export via /api/dataset) + endpoint en gateway | 5 | aplicado | `bc8c9dee88… → 7860052417…` |
| 2183 | BATOPT molde: nucleo sincronizado con motor vivo (#2138-#2146) + frontend vivo; hijo fresco 72/72 medido en staging | 3 | aplicado | `7860052417… → 7ec1f08300…` |
| 2184 | ABORT tgd_amend: DECISION_INMUTABLE: el id ya existe con otro texto o sin sustituta accepted; crear un id nuevo y declarar supersedes | 0 | abortado | `7ec1f08300… → 7ec1f08300…` |
| 2185 | BATOPT F1: sustitucion BATOPT10->10B titulo unico (LAW_CONFLICT #2183; inmutable=supersedes) | 6 | aplicado | `7ec1f08300… → e55b66aa1d…` |
| 2186 | BATOPT F7: benchmark + salud-puerta en Auditoria via /api/dataset (sin tocar motor) | 5 | aplicado | `e55b66aa1d… → 541f2d4bdb…` |
| 2187 | BATOPT molde11: nucleo con benchmark visible (#2186 UI4); hijo fresco 72/72 medido en staging | 3 | aplicado | `541f2d4bdb… → f70f13d961…` |
| 2188 | BATOPT F4c: exclusion JEV sin score del export con conteo en manifiesto; P43 actualizada | 5 | aplicado | `f70f13d961… → 5cabf0fc39…` |
| 2189 | BATOPT formatos: exportar jsonl/json/csv stdlib con manifiesto por formato; P43 extendida a 3 formatos | 5 | aplicado | `5cabf0fc39… → 812554987e…` |
| 2190 | BATOPT FMT-UI: selector de formato en Auditoria + validacion en gateway (motor ya exporta csv/json) | 5 | aplicado | `812554987e… → 5f8922ce31…` |
| 2191 | ABORT tgd_amend: contrato de ../01_Motor_SSoT/tgd_battery.py excede límites: FILE_TOO_LARGE: 61180B > 61000B | 0 | abortado | `5f8922ce31… → 5f8922ce31…` |
| 2192 | BATOPT F4b: benchmark de impacto sin entrenar (4 baselines, macro P/R/F1) + caso P44 | 5 | aplicado | `5f8922ce31… → 757dc2c721…` |
| 2193 | BATOPT F5: abort del amend atribuido desde TGD_AGENTE_ID (espejo del commit) + caso P45 | 5 | aplicado | `757dc2c721… → e7ef6d01d5…` |
| 2194 | F22-Q-V62 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado 6bf29969b1b9… ≠ vivo b7dd21c03f83…) | 2 | aplicado | `e7ef6d01d5… → 75d1da4211…` |
| 2195 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 6bf29969b1b9… ≠ vivo b7dd21c03f83…) | 2 | aplicado | `75d1da4211… → 969bdd9c07…` |
| 2196 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 6bf29969b1b9… ≠ vivo b7dd21c03f83…) | 2 | aplicado | `969bdd9c07… → 8772884c7a…` |
| 2197 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 6bf29969b1b9… ≠ vivo b7dd21c03f83…) | 2 | aplicado | `8772884c7a… → 7a18afb7b6…` |
| 2198 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP — marcado requiere_revalidacion=1 (hash citado 6bf29969b1b9… ≠ vivo b7dd21c03f83…) | 2 | aplicado | `7a18afb7b6… → d422d4f6ff…` |
| 2199 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-RECOVERY-1251 — marcado requiere_revalidacion=1 (hash citado 6bf29969b1b9… ≠ vivo b7dd21c03f83…) | 2 | aplicado | `d422d4f6ff… → 0ea79ef3cc…` |
| 2200 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP-OP — marcado requiere_revalidacion=1 (hash citado 6bf29969b1b9… ≠ vivo b7dd21c03f83…) | 2 | aplicado | `0ea79ef3cc… → 82887681a7…` |
| 2201 | F22-Q-V62 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `82887681a7… → 1ad5532fc9…` |
| 2202 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `1ad5532fc9… → 29b1c4c266…` |
| 2203 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `29b1c4c266… → f2fa555cbf…` |
| 2204 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `f2fa555cbf… → 53da188f7c…` |
| 2205 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `53da188f7c… → 4d8e84d598…` |
| 2206 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-SPEC-RECOVERY-1251 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `4d8e84d598… → 6e5fd93b2d…` |
| 2207 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP-OP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `6e5fd93b2d… → 678da5a3a5…` |
| 2208 | BATOPT F6: ocupacion firmada (validacion+solape en preflight, persistencia en amend) + caso P46 | 5 | aplicado | `678da5a3a5… → 32da8807d2…` |
| 2209 | BATOPT F6b: ocupacion opcional en extraer_forma del arbitro (forma del sobre, sin reescribir historia) | 5 | aplicado | `32da8807d2… → bcb4b912f3…` |
| 2210 | F22-Q-V62 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado b7dd21c03f83… ≠ vivo a5a0a2af3674…) | 2 | aplicado | `bcb4b912f3… → 7d681f5b2f…` |
| 2211 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado b7dd21c03f83… ≠ vivo a5a0a2af3674…) | 2 | aplicado | `7d681f5b2f… → f89e92daf8…` |
| 2212 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado b7dd21c03f83… ≠ vivo a5a0a2af3674…) | 2 | aplicado | `f89e92daf8… → 3e2a891e3c…` |
| 2213 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado b7dd21c03f83… ≠ vivo a5a0a2af3674…) | 2 | aplicado | `3e2a891e3c… → a0c0c146fa…` |
| 2214 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP — marcado requiere_revalidacion=1 (hash citado b7dd21c03f83… ≠ vivo a5a0a2af3674…) | 2 | aplicado | `a0c0c146fa… → 16b142fc1a…` |
| 2215 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-RECOVERY-1251 — marcado requiere_revalidacion=1 (hash citado b7dd21c03f83… ≠ vivo a5a0a2af3674…) | 2 | aplicado | `16b142fc1a… → 10f0047976…` |
| 2216 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP-OP — marcado requiere_revalidacion=1 (hash citado b7dd21c03f83… ≠ vivo a5a0a2af3674…) | 2 | aplicado | `10f0047976… → 93f8012e63…` |
| 2217 | F22-Q-V62 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `93f8012e63… → 8fdb1fa209…` |
| 2218 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `8fdb1fa209… → 4ac5eaf454…` |
| 2219 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `4ac5eaf454… → ae5b01b3d3…` |
| 2220 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `ae5b01b3d3… → f509fe13ba…` |
| 2221 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `f509fe13ba… → 61deac069a…` |
| 2222 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-SPEC-RECOVERY-1251 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `61deac069a… → bce4d40eac…` |
| 2223 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP-OP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `bce4d40eac… → 5d64bf5c05…` |
| 2224 | BATOPT G: benchmarks patron/razonamiento/solape-proxy sin entrenar + caso P47 | 5 | aplicado | `5d64bf5c05… → 5bde851193…` |
| 2225 | BATOPT molde12: nucleo con tanda dataset-completa (#2188-#2224); hijo fresco 72/72 medido en staging | 3 | aplicado | `5bde851193… → c5afd7a7c2…` |
| 2226 | FIX12: re-anclar tareas molde11 (#2187) y molde12 (#2225) tras el reuso de task_id en el script derivado | 5 | aplicado | `c5afd7a7c2… → fd842d9569…` |
| 2227 | AUD: evaluacion exhaustiva de calidad registrada (decision + 10 deudas), sin implementar arreglos | 4 | aplicado | `fd842d9569… → aa352ba651…` |
| 2228 | Ciclo C1 calidad: jev_receipts_v2 a TABLAS_DIARIO (guard total, fuera del GSH) | 5 | aplicado | `aa352ba651… → 45a57c9704…` |
| 2229 | Ciclo 1 A1: techos justificados (telemetry/diagnostic declarados con porqu? medido, revision al 98%) | 5 | aplicado | `45a57c9704… → 8cb9086c97…` |
| 2230 | Ciclo 1 A2a: retiro de tgd_cycle_audit (huerfano real: 0 usos vivos por AST) motor+nucleo | 5 | aplicado | `8cb9086c97… → e93dc8319c…` |
| 2231 | Ciclo 1 A2b: tgd_delivery adoptado con import estatico en tgd_amend (consumo visible en grafo) | 5 | aplicado | `e93dc8319c… → 282cad2a6b…` |
| 2232 | F22-Q-V62 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado a5a0a2af3674… ≠ vivo dbcce2a9bcbb…) | 2 | aplicado | `282cad2a6b… → 48ca4b33fe…` |
| 2233 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado a5a0a2af3674… ≠ vivo dbcce2a9bcbb…) | 2 | aplicado | `48ca4b33fe… → 7b7b0cf32d…` |
| 2234 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado a5a0a2af3674… ≠ vivo dbcce2a9bcbb…) | 2 | aplicado | `7b7b0cf32d… → 567f5f6e3d…` |
| 2235 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado a5a0a2af3674… ≠ vivo dbcce2a9bcbb…) | 2 | aplicado | `567f5f6e3d… → 8a2daa49a2…` |
| 2236 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP — marcado requiere_revalidacion=1 (hash citado a5a0a2af3674… ≠ vivo dbcce2a9bcbb…) | 2 | aplicado | `8a2daa49a2… → b5f4315c84…` |
| 2237 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-RECOVERY-1251 — marcado requiere_revalidacion=1 (hash citado a5a0a2af3674… ≠ vivo dbcce2a9bcbb…) | 2 | aplicado | `b5f4315c84… → 849666c1d9…` |
| 2238 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP-OP — marcado requiere_revalidacion=1 (hash citado a5a0a2af3674… ≠ vivo dbcce2a9bcbb…) | 2 | aplicado | `849666c1d9… → c2cd13647e…` |
| 2239 | F22-Q-V62 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `c2cd13647e… → a135a14840…` |
| 2240 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `a135a14840… → 756658e5f8…` |
| 2241 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `756658e5f8… → c2ef04d1db…` |
| 2242 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `c2ef04d1db… → 0ecc89f9e4…` |
| 2243 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `0ecc89f9e4… → 58a3ba94c4…` |
| 2244 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-SPEC-RECOVERY-1251 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `58a3ba94c4… → 70df717d74…` |
| 2245 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP-OP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `70df717d74… → 6977df409e…` |
| 2246 | Ciclo 3 B6: seleccion de bateria resuelta contra BD viva (cache_access poblado) + caso P48 | 5 | aplicado | `6977df409e… → 63412c8a53…` |
| 2247 | Ciclo 3 C1b: jev_receipts_v2 creada en cada TX del amend + fanout amend declarado 10 (genesis REAL17 VERDE) | 5 | aplicado | `63412c8a53… → c5a84a56cc…` |
| 2248 | F22-Q-V62 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado dbcce2a9bcbb… ≠ vivo cc1a46873b7f…) | 2 | aplicado | `c5a84a56cc… → 946fc63e76…` |
| 2249 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado dbcce2a9bcbb… ≠ vivo cc1a46873b7f…) | 2 | aplicado | `946fc63e76… → 55ff82221e…` |
| 2250 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado dbcce2a9bcbb… ≠ vivo cc1a46873b7f…) | 2 | aplicado | `55ff82221e… → a9a500e35d…` |
| 2251 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado dbcce2a9bcbb… ≠ vivo cc1a46873b7f…) | 2 | aplicado | `a9a500e35d… → ea75920d08…` |
| 2252 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP — marcado requiere_revalidacion=1 (hash citado dbcce2a9bcbb… ≠ vivo cc1a46873b7f…) | 2 | aplicado | `ea75920d08… → 64ea25c220…` |
| 2253 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-RECOVERY-1251 — marcado requiere_revalidacion=1 (hash citado dbcce2a9bcbb… ≠ vivo cc1a46873b7f…) | 2 | aplicado | `64ea25c220… → 7bbed40357…` |
| 2254 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP-OP — marcado requiere_revalidacion=1 (hash citado dbcce2a9bcbb… ≠ vivo cc1a46873b7f…) | 2 | aplicado | `7bbed40357… → 9ba62c99a7…` |
| 2255 | F22-Q-V62 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `9ba62c99a7… → 99feb9f76d…` |
| 2256 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `99feb9f76d… → b6797add7d…` |
| 2257 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `b6797add7d… → 124a8ea79b…` |
| 2258 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `124a8ea79b… → d99ca1db8b…` |
| 2259 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `d99ca1db8b… → 09b1761e0b…` |
| 2260 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-SPEC-RECOVERY-1251 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `09b1761e0b… → 3c875abdd6…` |
| 2261 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP-OP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `3c875abdd6… → 71a62de852…` |
| 2262 | BATOPT molde13: nucleo ciclo calidad 1-3 (#2228-#2247); genesis REAL17 72/72 tras corregir fundacion | 3 | aplicado | `71a62de852… → 41f2490c26…` |
| 2263 | FIX P46: aislamiento del caso frente al registro vivo de ocupaciones (hallazgo FINAL21) | 5 | aplicado | `41f2490c26… → 90052cc878…` |
| 2264 | FIX P45: ocupacion propia del caso + convergencia dinamica de impacto (hallazgo FINAL22) | 5 | aplicado | `90052cc878… → 7e351c1ecb…` |
| 2265 | BATOPT molde14: nucleo con arreglos P45/P46 (#2263/#2264); genesis REAL18 72/72 | 3 | aplicado | `7e351c1ecb… → 448194f729…` |
| 2266 | Ciclo 2 A3/B5: mapa de cobertura generado por el motor (modulo/check <-> casos) + caso P49 | 5 | aplicado | `448194f729… → 74c955d813…` |
| 2267 | Ciclo 2 A4a: extractor JS stdlib en canary (capability_declare) + caso P50, sin ancla aun | 6 | aplicado | `74c955d813… → 86fd30b60f…` |
| 2268 | Ciclo 2 A4b: ancla de dominio JS (meta DOMINIO_EXTRAER_RAICES + extractor-js en contracts) | 6 | aplicado | `86fd30b60f… → a6b175a4c9…` |
| 2269 | Ciclo 2 B7: check_54 automatico total (.py AST + .mjs/.js textual) + tools sin literales + whitelist JS declarada | 19 | aplicado | `a6b175a4c9… → ffcf5a867f…` |
| 2270 | Ciclo 2 B7b: whitelist anti-hardcodeo asegurada en fundacion (seed + TX del amend); genesis REAL21 VERDE | 5 | aplicado | `ffcf5a867f… → 00c3ba1f22…` |
| 2271 | F22-Q-V62 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado cc1a46873b7f… ≠ vivo 6f012e019201…) | 2 | aplicado | `00c3ba1f22… → f104977713…` |
| 2272 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado cc1a46873b7f… ≠ vivo 6f012e019201…) | 2 | aplicado | `f104977713… → 25e2f4d68b…` |
| 2273 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado cc1a46873b7f… ≠ vivo 6f012e019201…) | 2 | aplicado | `25e2f4d68b… → 08c548c6bc…` |
| 2274 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado cc1a46873b7f… ≠ vivo 6f012e019201…) | 2 | aplicado | `08c548c6bc… → 6bd5130fe5…` |
| 2275 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP — marcado requiere_revalidacion=1 (hash citado cc1a46873b7f… ≠ vivo 6f012e019201…) | 2 | aplicado | `6bd5130fe5… → bcd44d4169…` |
| 2276 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-RECOVERY-1251 — marcado requiere_revalidacion=1 (hash citado cc1a46873b7f… ≠ vivo 6f012e019201…) | 2 | aplicado | `bcd44d4169… → e622fbe0b8…` |
| 2277 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP-OP — marcado requiere_revalidacion=1 (hash citado cc1a46873b7f… ≠ vivo 6f012e019201…) | 2 | aplicado | `e622fbe0b8… → 50560e7d53…` |
| 2278 | F22-Q-V62 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `50560e7d53… → 8fd6411a65…` |
| 2279 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `8fd6411a65… → a794e56582…` |
| 2280 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `a794e56582… → 5e6087f95e…` |
| 2281 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `5e6087f95e… → 39cfff2fb0…` |
| 2282 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `39cfff2fb0… → 4089b5f851…` |
| 2283 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-SPEC-RECOVERY-1251 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `4089b5f851… → 2276bd17eb…` |
| 2284 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP-OP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `2276bd17eb… → d23d951b8b…` |
| 2285 | BATOPT molde15: nucleo ciclo 2 (#2266-#2270); genesis REAL21 72/72 | 3 | aplicado | `d23d951b8b… → 8b39f3273a…` |
| 2286 | Ciclo 3 C2: retiro de capability_coverage (fuera de TABLES y del DDL, migracion v18 en la TX) | 5 | aplicado | `8b39f3273a… → 1260d5257b…` |
| 2287 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CRITERIA-EVIDENCE-UPSERT — marcado requiere_revalidacion=1 (hash citado 72c2c4e0294a… ≠ vivo ed1de78b63c7…) | 2 | aplicado | `1260d5257b… → 67a34c63f5…` |
| 2288 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CRITERIA-SUPERSEDE — marcado requiere_revalidacion=1 (hash citado 72c2c4e0294a… ≠ vivo ed1de78b63c7…) | 2 | aplicado | `67a34c63f5… → b511c89465…` |
| 2289 | F22-Q-V62 · F16 arbiter: drift de módulo en 449 — marcado requiere_revalidacion=1 (hash citado 6f012e019201… ≠ vivo 37536d94ff8c…) | 2 | aplicado | `b511c89465… → ffb2ad2fc2…` |
| 2290 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 6f012e019201… ≠ vivo 37536d94ff8c…) | 2 | aplicado | `ffb2ad2fc2… → 0f68992c52…` |
| 2291 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 6f012e019201… ≠ vivo 37536d94ff8c…) | 2 | aplicado | `0f68992c52… → b90dd6cc3a…` |
| 2292 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 6f012e019201… ≠ vivo 37536d94ff8c…) | 2 | aplicado | `b90dd6cc3a… → 95dbf7c609…` |
| 2293 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP — marcado requiere_revalidacion=1 (hash citado 6f012e019201… ≠ vivo 37536d94ff8c…) | 2 | aplicado | `95dbf7c609… → 34cbe0c252…` |
| 2294 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-SPEC-RECOVERY-1251 — marcado requiere_revalidacion=1 (hash citado 6f012e019201… ≠ vivo 37536d94ff8c…) | 2 | aplicado | `34cbe0c252… → a953e46e28…` |
| 2295 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-DROP-OP — marcado requiere_revalidacion=1 (hash citado 6f012e019201… ≠ vivo 37536d94ff8c…) | 2 | aplicado | `a953e46e28… → d0c4975941…` |
| 2296 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CRITERIA-EVIDENCE-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `d0c4975941… → 174a0e246c…` |
| 2297 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CRITERIA-SUPERSEDE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `174a0e246c… → 7edb9a6aef…` |
| 2298 | F22-Q-V62 · F16 arbiter: revalidación de 449 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `7edb9a6aef… → fd3afceda5…` |
| 2299 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `fd3afceda5… → 42d8f4dd5f…` |
| 2300 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `42d8f4dd5f… → 1cc0dcdbd8…` |
| 2301 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `1cc0dcdbd8… → b650b74f55…` |
| 2302 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `b650b74f55… → 4c14630f65…` |
| 2303 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-SPEC-RECOVERY-1251 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `4c14630f65… → 82453a9446…` |
| 2304 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-PROCESS-DROP-OP — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `82453a9446… → 15e05f86fc…` |
| 2305 | Ciclo 3 C5: rewire C09->C20 (op capability_rewire fail-closed) + caso P51 | 6 | aplicado | `15e05f86fc… → 145274d6e1…` |
| 2306 | Ciclo 3 C5b: elements_ref de C09 tras el rewire (CAP-04 sin huerfana) + caso P52 | 6 | aplicado | `145274d6e1… → b368edf57f…` |
| 2307 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-BINDINGS-UPSERT — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `b368edf57f… → 0090805447…` |
| 2308 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CAPABILITY-DECLARE — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `0090805447… → 1c0a195f7d…` |
| 2309 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CAPABILITY-VENTANA — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `1c0a195f7d… → f3191aa91d…` |
| 2310 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CHECKPOINT-EVIDENCE — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `f3191aa91d… → 122781828b…` |
| 2311 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CHECKPOINT-JOURNAL — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `122781828b… → 9640dc76f3…` |
| 2312 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CONTRACT-SYNC — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `9640dc76f3… → 1ac3430912…` |
| 2313 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CRITERIA-INSERT-SUFFIX — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `1ac3430912… → d8d4b1cd30…` |
| 2314 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DEBT-INSERT — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `d8d4b1cd30… → 521c7cc046…` |
| 2315 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DEBT-UPDATE — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `521c7cc046… → 21cf1cd6f8…` |
| 2316 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DECISION-RETIRE — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `21cf1cd6f8… → c3d40bfbc2…` |
| 2317 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DECISION-UPSERT — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `c3d40bfbc2… → 892a80952c…` |
| 2318 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DELIVERY-UPDATE — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `892a80952c… → fcca2d4367…` |
| 2319 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DEPENDENCY-ADD — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `fcca2d4367… → bee2f674bf…` |
| 2320 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DEPENDENCY-DEPRECATE — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `bee2f674bf… → f8cc0132ba…` |
| 2321 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-ELEMENT-INSERT — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `f8cc0132ba… → fcb966057b…` |
| 2322 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-ENTITY-UPSERT — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `fcb966057b… → 93facfd4ba…` |
| 2323 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-EXCEPTION-UPSERT — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `93facfd4ba… → 0c4579518c…` |
| 2324 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-FLOW-ADD — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `0c4579518c… → 11c18bc0f9…` |
| 2325 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-FLOW-ROUTE-ADD — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `11c18bc0f9… → d655b3e268…` |
| 2326 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-FLOW-SET — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `d655b3e268… → b93ab92870…` |
| 2327 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-LABEL-DEPRECATE — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `b93ab92870… → 4195c7b514…` |
| 2328 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-LITERAL-INSERT — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `4195c7b514… → e9054cf2dd…` |
| 2329 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-META-SET — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `e9054cf2dd… → c310b9a57e…` |
| 2330 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-INSERT — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `c310b9a57e… → d53f514f55…` |
| 2331 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-INSERT-SUFFIX — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `d53f514f55… → 179aecc959…` |
| 2332 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-STORE-AMEND — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `179aecc959… → 8435fe0f6f…` |
| 2333 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-STORE-INSERT — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `8435fe0f6f… → 897903acae…` |
| 2334 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-STORE-RECORD-UPSERT — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `897903acae… → fab366b101…` |
| 2335 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-STORE-WRITER-DECLARE — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `fab366b101… → b4dc4485e0…` |
| 2336 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-TASK-LINK-CORRECT — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `b4dc4485e0… → 919cd0bd6d…` |
| 2337 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-TASK-UPSERT — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `919cd0bd6d… → 7c802c3757…` |
| 2338 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CRITERIA-INSERT — marcado requiere_revalidacion=1 (hash citado 81c31a6cb02a… ≠ vivo 9981d3dc763b…) | 2 | aplicado | `7c802c3757… → a2db2d6e29…` |
| 2339 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-BINDINGS-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `a2db2d6e29… → 6d458b31ec…` |
| 2340 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CAPABILITY-DECLARE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `6d458b31ec… → 6d5e2691c4…` |
| 2341 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CAPABILITY-VENTANA — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `6d5e2691c4… → 1c41387081…` |
| 2342 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CHECKPOINT-EVIDENCE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `1c41387081… → 80726cb186…` |
| 2343 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CHECKPOINT-JOURNAL — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `80726cb186… → 4ee1fdcfe0…` |
| 2344 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CONTRACT-SYNC — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `4ee1fdcfe0… → 8c7767d05d…` |
| 2345 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CRITERIA-INSERT-SUFFIX — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `8c7767d05d… → 23c3273119…` |
| 2346 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DEBT-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `23c3273119… → 09924cbe42…` |
| 2347 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DEBT-UPDATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `09924cbe42… → ee903f877c…` |
| 2348 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DECISION-RETIRE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `ee903f877c… → 3b53ce53fa…` |
| 2349 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DECISION-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `3b53ce53fa… → 927678cc0e…` |
| 2350 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DELIVERY-UPDATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `927678cc0e… → 3ba57d518f…` |
| 2351 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DEPENDENCY-ADD — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `3ba57d518f… → 046e5bcb74…` |
| 2352 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DEPENDENCY-DEPRECATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `046e5bcb74… → c278038526…` |
| 2353 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-ELEMENT-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `c278038526… → 39e454ba18…` |
| 2354 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-ENTITY-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `39e454ba18… → 3e9a61ff1b…` |
| 2355 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-EXCEPTION-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `3e9a61ff1b… → afe22470e1…` |
| 2356 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-FLOW-ADD — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `afe22470e1… → 82c16e06b1…` |
| 2357 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-FLOW-ROUTE-ADD — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `82c16e06b1… → 5d892d97fa…` |
| 2358 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-FLOW-SET — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `5d892d97fa… → 244a222d2a…` |
| 2359 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-LABEL-DEPRECATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `244a222d2a… → 78c2e3bda1…` |
| 2360 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-LITERAL-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `78c2e3bda1… → 6c830b03b1…` |
| 2361 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-META-SET — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `6c830b03b1… → d64d3ad96d…` |
| 2362 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-PROCESS-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `d64d3ad96d… → 899a508902…` |
| 2363 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-PROCESS-INSERT-SUFFIX — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `899a508902… → c7acfd59e1…` |
| 2364 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-STORE-AMEND — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `c7acfd59e1… → 37593d9b00…` |
| 2365 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-STORE-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `37593d9b00… → 449c6c7d88…` |
| 2366 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-STORE-RECORD-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `449c6c7d88… → 0a72723137…` |
| 2367 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-STORE-WRITER-DECLARE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `0a72723137… → 98278fd2c9…` |
| 2368 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-TASK-LINK-CORRECT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `98278fd2c9… → ef197b9ade…` |
| 2369 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-TASK-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `ef197b9ade… → 1c556aea57…` |
| 2370 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CRITERIA-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `1c556aea57… → b81218fa92…` |
| 2371 | Ciclo 3 FORMS: registro de formas para capability_rewire y capability_elements_ref (PATTERN_SIN_FORMAS=0) | 6 | aplicado | `b81218fa92… → b8bbf65cbc…` |
| 2372 | BATOPT molde16: nucleo ciclo 3 (#2286-#2371); genesis REAL22 72/72 sin capability_coverage | 3 | aplicado | `b8bbf65cbc… → 9f1036c4d8…` |
| 2373 | FIX P51: desenlace idempotente del caso de rewire (hallazgo FINAL25 113/114) | 5 | aplicado | `9f1036c4d8… → 90b34aacba…` |
| 2374 | BATOPT molde17: nucleo con FIXP51 (#2373); genesis REAL23 72/72 | 3 | aplicado | `90b34aacba… → 56aab81bcc…` |
| 2375 | JEVC: consumo gobernado de la propuesta JEV bbf90bbc (meta_set) + fuente_llave visible en status/UI | 10 | aplicado | `56aab81bcc… → d38bfbfadc…` |
| 2376 | Ciclo 4 B2: ventana pre-firma formal (excepcion EXC-PREFIRMA) + marca sin_firma en ejemplos | 6 | aplicado | `d38bfbfadc… → 2909b5da7a…` |
| 2377 | F22-Q-V62 · F16 arbiter: PAT-FORM-EXCEPTION-UPSERT gana la variante ['cerrar'] (propuesta #561, validada contra el código local — changeset por la puerta) | 2 | aplicado | `2909b5da7a… → a8546763f3…` |
| 2378 | F22-Q-V62 · F16 arbiter: PAT-FORM-PROCESS-DROP gana la variante [] (propuesta #568, validada contra el código local — changeset por la puerta) | 2 | aplicado | `a8546763f3… → d9656c77c7…` |
| 2379 | F22-Q-V62 · F16 arbiter: PAT-FORM-PROCESS-DROP gana la variante [] (propuesta #569, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d9656c77c7… → d24119ef9b…` |
| 2380 | F22-Q-V62 · F16 arbiter: PAT-FORM-PROCESS-DROP gana la variante [] (propuesta #570, validada contra el código local — changeset por la puerta) | 2 | aplicado | `d24119ef9b… → c7157e72f3…` |
| 2381 | F22-Q-V62 · F16 arbiter: PAT-FORM-PROCESS-DROP gana la variante [] (propuesta #571, validada contra el código local — changeset por la puerta) | 2 | aplicado | `c7157e72f3… → 379617c190…` |
| 2382 | F22-Q-V62 · F16 arbiter: PAT-FORM-CRITERIA-INSERT-SUFFIX gana la variante [] (propuesta #572, validada contra el código local — changeset por la puerta) | 2 | aplicado | `379617c190… → fd9d36b1ac…` |
| 2383 | Ciclo 4 B4R: registro de la revision (6 propuestas arbitradas a 0 pendientes; 18 excepciones re-confirmadas con vencimiento) | 5 | aplicado | `fd9d36b1ac… → 49220163bd…` |
| 2384 | Ciclo 4 B3A: revision manual con JEV de 55 hallazgos (finding_revision por la puerta) | 60 | aplicado | `49220163bd… → c22f8f9f0e…` |
| 2385 | Ciclo 4 FORMS2: forma canonica de finding_revision registrada antes de la tanda B3B | 6 | aplicado | `c22f8f9f0e… → 90c7f027ce…` |
| 2386 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-BINDINGS-UPSERT — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `90c7f027ce… → e66ac65d72…` |
| 2387 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CAPABILITY-DECLARE — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `e66ac65d72… → 8e74fc9f8c…` |
| 2388 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CAPABILITY-VENTANA — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `8e74fc9f8c… → 6911f8542d…` |
| 2389 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CHECKPOINT-EVIDENCE — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `6911f8542d… → 279582a93a…` |
| 2390 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CHECKPOINT-JOURNAL — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `279582a93a… → 736c002c30…` |
| 2391 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CONTRACT-SYNC — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `736c002c30… → 5396537ad4…` |
| 2392 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DEBT-INSERT — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `5396537ad4… → 5cd8126a83…` |
| 2393 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DEBT-UPDATE — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `5cd8126a83… → 9c3d577c89…` |
| 2394 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DECISION-RETIRE — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `9c3d577c89… → 70c903a174…` |
| 2395 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DECISION-UPSERT — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `70c903a174… → aa0a28bffc…` |
| 2396 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DELIVERY-UPDATE — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `aa0a28bffc… → 24e5f8e290…` |
| 2397 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DEPENDENCY-ADD — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `24e5f8e290… → bb6fef9196…` |
| 2398 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DEPENDENCY-DEPRECATE — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `bb6fef9196… → a9a0056770…` |
| 2399 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-ELEMENT-INSERT — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `a9a0056770… → 916eef8063…` |
| 2400 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-ENTITY-UPSERT — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `916eef8063… → 4532a72b0c…` |
| 2401 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-FLOW-ADD — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `4532a72b0c… → 9be59c5128…` |
| 2402 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-FLOW-ROUTE-ADD — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `9be59c5128… → ca13056479…` |
| 2403 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-FLOW-SET — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `ca13056479… → d3e75e9e7b…` |
| 2404 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-LABEL-DEPRECATE — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `d3e75e9e7b… → b9af49bf7c…` |
| 2405 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-LITERAL-INSERT — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `b9af49bf7c… → 6aee1c1e17…` |
| 2406 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-META-SET — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `6aee1c1e17… → 4d8338e439…` |
| 2407 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-INSERT — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `4d8338e439… → 5d9238e86a…` |
| 2408 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-INSERT-SUFFIX — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `5d9238e86a… → 92e8a8da9f…` |
| 2409 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-STORE-AMEND — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `92e8a8da9f… → 2c5477070a…` |
| 2410 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-STORE-INSERT — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `2c5477070a… → bbf9ea5433…` |
| 2411 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-STORE-RECORD-UPSERT — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `bbf9ea5433… → 2732686ca7…` |
| 2412 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-STORE-WRITER-DECLARE — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `2732686ca7… → 61377449c1…` |
| 2413 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-TASK-LINK-CORRECT — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `61377449c1… → b281324d2d…` |
| 2414 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-TASK-UPSERT — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `b281324d2d… → 29b37da659…` |
| 2415 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CRITERIA-INSERT — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `29b37da659… → 617bb0df38…` |
| 2416 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CAPABILITY-REWIRE — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `617bb0df38… → fceacbe600…` |
| 2417 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CAPABILITY-ELEMENTS-REF — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `fceacbe600… → d38d8c4509…` |
| 2418 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-EXCEPTION-UPSERT — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `d38d8c4509… → d4ac340298…` |
| 2419 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CRITERIA-INSERT-SUFFIX — marcado requiere_revalidacion=1 (hash citado 9981d3dc763b… ≠ vivo 23578fdd89bd…) | 2 | aplicado | `d4ac340298… → e9304a67bc…` |
| 2420 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-BINDINGS-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `e9304a67bc… → c33c6354b8…` |
| 2421 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CAPABILITY-DECLARE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `c33c6354b8… → 19821413c7…` |
| 2422 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CAPABILITY-VENTANA — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `19821413c7… → 6e42cce179…` |
| 2423 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CHECKPOINT-EVIDENCE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `6e42cce179… → 3d1c1f3b12…` |
| 2424 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CHECKPOINT-JOURNAL — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `3d1c1f3b12… → f8756956b0…` |
| 2425 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CONTRACT-SYNC — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `f8756956b0… → 2a5c4bf25b…` |
| 2426 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DEBT-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `2a5c4bf25b… → b2e6275ab7…` |
| 2427 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DEBT-UPDATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `b2e6275ab7… → 99522383d7…` |
| 2428 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DECISION-RETIRE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `99522383d7… → 0eeb0deb79…` |
| 2429 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DECISION-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `0eeb0deb79… → 73c6a7579f…` |
| 2430 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DELIVERY-UPDATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `73c6a7579f… → b547af10f7…` |
| 2431 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DEPENDENCY-ADD — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `b547af10f7… → 364229dcd9…` |
| 2432 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DEPENDENCY-DEPRECATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `364229dcd9… → b2ae95ad3a…` |
| 2433 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-ELEMENT-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `b2ae95ad3a… → c36257f52b…` |
| 2434 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-ENTITY-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `c36257f52b… → 49043fc32b…` |
| 2435 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-FLOW-ADD — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `49043fc32b… → 9aff9e2140…` |
| 2436 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-FLOW-ROUTE-ADD — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `9aff9e2140… → 83c687ab3d…` |
| 2437 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-FLOW-SET — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `83c687ab3d… → 31a29622c6…` |
| 2438 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-LABEL-DEPRECATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `31a29622c6… → 45365ad69c…` |
| 2439 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-LITERAL-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `45365ad69c… → f69793a005…` |
| 2440 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-META-SET — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `f69793a005… → af03f1de69…` |
| 2441 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-PROCESS-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `af03f1de69… → 01336a9326…` |
| 2442 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-PROCESS-INSERT-SUFFIX — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `01336a9326… → 30aea967b4…` |
| 2443 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-STORE-AMEND — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `30aea967b4… → 598dc889a0…` |
| 2444 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-STORE-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `598dc889a0… → 5c6e177549…` |
| 2445 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-STORE-RECORD-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `5c6e177549… → 0bdad9cfc4…` |
| 2446 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-STORE-WRITER-DECLARE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `0bdad9cfc4… → 67374cf351…` |
| 2447 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-TASK-LINK-CORRECT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `67374cf351… → 923c2068cc…` |
| 2448 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-TASK-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `923c2068cc… → 45a768f571…` |
| 2449 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CRITERIA-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `45a768f571… → 0e7a7b081f…` |
| 2450 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CAPABILITY-REWIRE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `0e7a7b081f… → cd824f863a…` |
| 2451 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CAPABILITY-ELEMENTS-REF — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `cd824f863a… → 3ed12b5d7a…` |
| 2452 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-EXCEPTION-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `3ed12b5d7a… → b29525f4dd…` |
| 2453 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CRITERIA-INSERT-SUFFIX — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `b29525f4dd… → 3d31b3bdd6…` |
| 2454 | Ciclo 4 B3B: revision manual con JEV de 55 hallazgos (finding_revision por la puerta) | 60 | aplicado | `3d31b3bdd6… → a011cc4a72…` |
| 2455 | BATOPT molde18: nucleo ciclo 4 (#2375-#2454); genesis REAL24 72/72 | 3 | aplicado | `a011cc4a72… → def9f1f81d…` |
| 2456 | Ciclo 2/4 C4: mapa completo de criterios en tgd_cobertura (P54) + 5 advertencia marcados informativos declarados | 10 | aplicado | `def9f1f81d… → 1886f517bc…` |
| 2457 | Ciclo 5 D3: rutas files/write|delete documentadas como guardia 405 deliberada (retiro refutado por medicion) | 6 | aplicado | `1886f517bc… → fb588e9880…` |
| 2458 | Ciclo 5 D4: registro de versiones del dataset en ssot_meta al exportar (solo destinos reales estado/DATASET_vN) | 5 | aplicado | `fb588e9880… → af3779960f…` |
| 2459 | Ciclo 5 D6: segundos reales por caso de familia en la telemetria de bateria (f15/f16 + worker) | 5 | aplicado | `af3779960f… → e82b7a8256…` |
| 2460 | Ciclo 5 D1: separar en superficie patrones del vault (30) de formas operacionales (89 BD) | 6 | aplicado | `e82b7a8256… → 49df798800…` |
| 2461 | Ciclo 5 D2: vista Motor + ruta /api/cobertura (el motor visible como identidad, sin renumerar vistas) | 8 | aplicado | `49df798800… → e85720e640…` |
| 2462 | BATOPT molde19: nucleo ciclos 4-5 (#2375-#2461); genesis REAL25 72/72 | 3 | aplicado | `e85720e640… → 2fbb233be4…` |
| 2463 | Ciclo 4 C4b: runner SUPERSEDE-MISSING (check 73, P56) + reparacion de las 4 inconsistencias reales | 9 | aplicado | `2fbb233be4… → d8f841a6fe…` |
| 2464 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-FINDING-REVISION — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `d8f841a6fe… → 647be7312c…` |
| 2465 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-BINDINGS-UPSERT — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `647be7312c… → 59b57bad3c…` |
| 2466 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CAPABILITY-DECLARE — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `59b57bad3c… → fd3fbabcfa…` |
| 2467 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CAPABILITY-VENTANA — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `fd3fbabcfa… → c57e066c18…` |
| 2468 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CHECKPOINT-EVIDENCE — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `c57e066c18… → a40be15cf0…` |
| 2469 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CHECKPOINT-JOURNAL — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `a40be15cf0… → 60db537565…` |
| 2470 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CONTRACT-SYNC — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `60db537565… → 861639321b…` |
| 2471 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DEBT-INSERT — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `861639321b… → 06eb9bc53d…` |
| 2472 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DEBT-UPDATE — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `06eb9bc53d… → 0aaef167d3…` |
| 2473 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DECISION-RETIRE — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `0aaef167d3… → 9facff0c78…` |
| 2474 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DECISION-UPSERT — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `9facff0c78… → a20e337f27…` |
| 2475 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DELIVERY-UPDATE — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `a20e337f27… → 595017ead4…` |
| 2476 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DEPENDENCY-ADD — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `595017ead4… → a8cc31ce03…` |
| 2477 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DEPENDENCY-DEPRECATE — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `a8cc31ce03… → c90c3b8044…` |
| 2478 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-ELEMENT-INSERT — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `c90c3b8044… → 0637937b21…` |
| 2479 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-ENTITY-UPSERT — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `0637937b21… → 1b138eaa71…` |
| 2480 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-FLOW-ADD — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `1b138eaa71… → 9db876d69f…` |
| 2481 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-FLOW-ROUTE-ADD — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `9db876d69f… → a918aadc24…` |
| 2482 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-FLOW-SET — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `a918aadc24… → 9144ce786b…` |
| 2483 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-LABEL-DEPRECATE — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `9144ce786b… → 5c2c559f86…` |
| 2484 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-LITERAL-INSERT — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `5c2c559f86… → 5c0b8bb70c…` |
| 2485 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-META-SET — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `5c0b8bb70c… → db597a863e…` |
| 2486 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-INSERT — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `db597a863e… → de71c2d45b…` |
| 2487 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-PROCESS-INSERT-SUFFIX — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `de71c2d45b… → 903d5db73c…` |
| 2488 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-STORE-AMEND — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `903d5db73c… → 2ee370a06a…` |
| 2489 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-STORE-INSERT — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `2ee370a06a… → 1c778a0658…` |
| 2490 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-STORE-RECORD-UPSERT — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `1c778a0658… → e9b0055717…` |
| 2491 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-STORE-WRITER-DECLARE — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `e9b0055717… → 1fc10a3e2d…` |
| 2492 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-TASK-LINK-CORRECT — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `1fc10a3e2d… → 002e378c47…` |
| 2493 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-TASK-UPSERT — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `002e378c47… → 80e72cb001…` |
| 2494 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CRITERIA-INSERT — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `80e72cb001… → 0c4f135753…` |
| 2495 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CAPABILITY-REWIRE — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `0c4f135753… → 59daa492f9…` |
| 2496 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CAPABILITY-ELEMENTS-REF — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `59daa492f9… → 0d8f67f81f…` |
| 2497 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-EXCEPTION-UPSERT — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `0d8f67f81f… → 6e36de4816…` |
| 2498 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-CRITERIA-INSERT-SUFFIX — marcado requiere_revalidacion=1 (hash citado 23578fdd89bd… ≠ vivo 2966df4032fd…) | 2 | aplicado | `6e36de4816… → f778c2208e…` |
| 2499 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-FINDING-REVISION — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `f778c2208e… → 3d2a1edf10…` |
| 2500 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-BINDINGS-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `3d2a1edf10… → 7983196cdf…` |
| 2501 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CAPABILITY-DECLARE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `7983196cdf… → 8c5cf3827b…` |
| 2502 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CAPABILITY-VENTANA — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `8c5cf3827b… → cb688012ec…` |
| 2503 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CHECKPOINT-EVIDENCE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `cb688012ec… → 964658b7f0…` |
| 2504 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CHECKPOINT-JOURNAL — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `964658b7f0… → b2b1a6fadd…` |
| 2505 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CONTRACT-SYNC — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `b2b1a6fadd… → 8423a82aaf…` |
| 2506 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DEBT-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `8423a82aaf… → 23d53dbfc6…` |
| 2507 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DEBT-UPDATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `23d53dbfc6… → 82d3eb9828…` |
| 2508 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DECISION-RETIRE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `82d3eb9828… → 985668ed3f…` |
| 2509 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DECISION-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `985668ed3f… → 54840e5b6b…` |
| 2510 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DELIVERY-UPDATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `54840e5b6b… → f2e83fb0d2…` |
| 2511 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DEPENDENCY-ADD — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `f2e83fb0d2… → c22ea2f9df…` |
| 2512 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DEPENDENCY-DEPRECATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `c22ea2f9df… → 0977896fce…` |
| 2513 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-ELEMENT-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `0977896fce… → f2a19bcdaa…` |
| 2514 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-ENTITY-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `f2a19bcdaa… → 3b9aa103bc…` |
| 2515 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-FLOW-ADD — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `3b9aa103bc… → 56cb5b1a63…` |
| 2516 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-FLOW-ROUTE-ADD — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `56cb5b1a63… → 0eda4a1a9c…` |
| 2517 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-FLOW-SET — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `0eda4a1a9c… → 947feb2780…` |
| 2518 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-LABEL-DEPRECATE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `947feb2780… → 0d31f3b4a8…` |
| 2519 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-LITERAL-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `0d31f3b4a8… → 09af9d40cc…` |
| 2520 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-META-SET — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `09af9d40cc… → e012a999ea…` |
| 2521 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-PROCESS-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `e012a999ea… → 955c677f89…` |
| 2522 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-PROCESS-INSERT-SUFFIX — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `955c677f89… → 0c9a1f32d9…` |
| 2523 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-STORE-AMEND — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `0c9a1f32d9… → 7e2848fb5e…` |
| 2524 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-STORE-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `7e2848fb5e… → d10f53c685…` |
| 2525 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-STORE-RECORD-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `d10f53c685… → cc026f0311…` |
| 2526 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-STORE-WRITER-DECLARE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `cc026f0311… → 54d73de7e3…` |
| 2527 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-TASK-LINK-CORRECT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `54d73de7e3… → bbd8c4f502…` |
| 2528 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-TASK-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `bbd8c4f502… → e69fc8ab87…` |
| 2529 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CRITERIA-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `e69fc8ab87… → 4bbd98ef28…` |
| 2530 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CAPABILITY-REWIRE — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `4bbd98ef28… → 745cb917f6…` |
| 2531 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CAPABILITY-ELEMENTS-REF — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `745cb917f6… → 77317a5289…` |
| 2532 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-EXCEPTION-UPSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `77317a5289… → 63f04d58f9…` |
| 2533 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-CRITERIA-INSERT-SUFFIX — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `63f04d58f9… → 3839662baf…` |
| 2534 | BATOPT molde20: nucleo cierre ciclo 4 (#2456-#2463); genesis REAL26 73/73 | 3 | aplicado | `3839662baf… → 745ead8d8b…` |
| 2535 | FIXM20: titulo unico para la decision de molde20 (LAW_CONFLICT con BATOPT19 por transformacion silenciosa) | 6 | aplicado | `745ead8d8b… → 87328adbcd…` |
| 2536 | Ciclo 4 C4F: clasificador v4 de criterios (319/319, sin_runner=0) + centinela P54 completo | 5 | aplicado | `87328adbcd… → 433403e3ca…` |
| 2537 | Ciclo 4/6 C6: solape real declaracion-contra-declaracion sustituye al proxy retirado (P55) | 5 | aplicado | `433403e3ca… → d711806bf6…` |
| 2538 | Ciclo 5 PATABS: absorcion analizada de 12 formas GOBERNANZA (10 tal cual, 2 --suffix corregidas a su uso real) | 6 | aplicado | `d711806bf6… → c567c0673e…` |
| 2539 | Ciclo 5 PAQ: paso paquete_listo en el checklist del agente + proceso registrado (zip siempre vigente tras cada actualizacion) | 6 | aplicado | `c567c0673e… → 8778eb9c39…` |
| 2540 | FIX PAQ: paquete_listo enlazado a P7 (dependencia usa + flujo) ? fin de H07/DFD-2 huerfanos | 7 | aplicado | `8778eb9c39… → f1378570e7…` |
| 2541 | FIX PAQ2: atomo paquete en elements + flujo recompuesto { paquete } (F02/DFD-1 verdes) | 7 | aplicado | `f1378570e7… → 1c2b5cec17…` |
| 2542 | Ciclo 3 ART: checkpoint_artifacts declarada dormida por diseno (escritor vivo, cero artefactos declarados) | 5 | aplicado | `1c2b5cec17… → d75d4f67af…` |
| 2543 | PAQFIX: cita ADR-050 en delivery como prosa completa (vaciador NEW-E verde, paquete puede cerrar) | 5 | aplicado | `d75d4f67af… → e3bb86f0fd…` |
| 2544 | F22-Q-V62 · F16 arbiter: drift de módulo en PAT-FORM-DELIVERY-INSERT — marcado requiere_revalidacion=1 (hash citado 0d90ae5ffd7b… ≠ vivo b698aaf1d0dd…) | 2 | aplicado | `e3bb86f0fd… → 1adddedc93…` |
| 2545 | F22-Q-V62 · F16 arbiter: revalidación de PAT-FORM-DELIVERY-INSERT — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `1adddedc93… → 48a632765f…` |
| 2546 | PAQFIX2: comparacion UTC del zip en paquete_listo (falso PENDIENTE por zona horaria, medido tras el empaquetado) | 5 | aplicado | `48a632765f… → e6e4d6652d…` |
| 2547 | BATOPT molde21: nucleo con PAQFIX2 (#2546); genesis REAL27 73/73 | 3 | aplicado | `e6e4d6652d… → 8f32c531dd…` |
| 2548 | FIXM21: titulo unico para la decision de molde21 (LAW_CONFLICT con BATOPT19 por transformacion silenciosa, tercer caso) | 6 | aplicado | `8f32c531dd… → 471525fd9b…` |
| 2549 | BATOPT molde22: nucleo resincronizado (3 archivos); genesis REAL28 73/73 | 3 | aplicado | `471525fd9b… → 48a435c2ce…` |
| 2550 | FIXM22: titulo unico para la decision de molde22 (LAW_CONFLICT con BATOPT19, cuarto caso del antipatron) | 6 | aplicado | `48a435c2ce… → 2aa63c2a60…` |
| 2551 | FRONT: criterios por clase en /api/cobertura y en la Vista Motor; primera ocupacion lane frontend | 7 | aplicado | `2aa63c2a60… → 1062f60cec…` |
| 2552 | BATOPT molde23: nucleo con FRONT (#2551); genesis REAL29 73/73 | 3 | aplicado | `1062f60cec… → 3ddfb2e3d6…` |
| 2553 | PATRONES: tabla completa de patrones absorbidos (BD por categoria + vault) con censo real en /api/patterns y en el Registro | 7 | aplicado | `3ddfb2e3d6… → 178e6b4ece…` |
| 2554 | TOTVIS: denominadores BD en Sesion (totales_db) y Auditoria (incidentes total/ultimo); ventana declarada, sin borrar nada | 10 | aplicado | `178e6b4ece… → 954968bb9f…` |
| 2555 | COTEJO: fila cotejo_registro en tgd_proceso (changeset vs hallazgo, sha frontend, techos declarados) + limpieza TEMP >=1d ejecutable | 5 | aplicado | `954968bb9f… → 8a94b1796e…` |
| 2556 | TARJETA: plantilla tgd_agents_card sin 66/~601 ni JEV-inexistente; bloque derivado regenerado en el cierre | 5 | aplicado | `8a94b1796e… → 84f1d6011e…` |
| 2557 | BATOPT molde24: nucleo con FRONT (#2551); genesis REAL29 73/73 | 3 | aplicado | `84f1d6011e… → 1c2169084d…` |
| 2558 | AUTO: refresco suave global con guardas + ventana Sesion ampliable 600->8000 + backup sin sha fijo | 7 | aplicado | `1c2169084d… → 948abab5bd…` |
| 2559 | ACCIONES: whitelist /api/actions/* (validar/proceso/limpiar/regen/paquete async) + panel en Vista Motor | 7 | aplicado | `948abab5bd… → ae43fe31d5…` |
| 2560 | BATOPT molde25: nucleo con FRONT (#2551); genesis REAL29 73/73 | 3 | aplicado | `ae43fe31d5… → 76a1bbf1a2…` |
| 2561 | BUILD: ui_build en /api/status + recarga dura automatica de la SPA al cambiar el codigo UI | 7 | aplicado | `76a1bbf1a2… → ab07b58d80…` |
| 2562 | COBCACHE: cache por GSH de /api/cobertura en el gateway + rotulo en la Vista Motor | 7 | aplicado | `ab07b58d80… → 44e11722fd…` |
| 2563 | VIVO: alarma SIN VIVO con antiguedad de datos si el SSE cae; se limpia sola al reconectar | 6 | aplicado | `44e11722fd… → 58f423b652…` |
| 2564 | LIMPIEZA: prefijos tgd_broker/p28_/p29_ en el inventario de copias del sandbox (solo TEMP >=1d) | 5 | aplicado | `58f423b652… → 5b3da8231a…` |
| 2565 | BATOPT molde26: nucleo con FRONT (#2551); genesis REAL29 73/73 | 3 | aplicado | `5b3da8231a… → 71a21c2155…` |
| 2566 | TIMEOUT: timeoutMs en api.mjs + aviso 8s y reintentar en cobertura/dataset/patrones | 8 | aplicado | `71a21c2155… → 004676339a…` |
| 2567 | CANCEL: POST /api/actions/paquete/cancelar (arbol) + progreso aprox y segundos en /api/actions/estado y en Motor | 7 | aplicado | `004676339a… → e90b73b128…` |
| 2568 | FIXH9: programa de cancelacion por plataforma en variable (H9 sin literal), resto SIGTERM | 6 | aplicado | `e90b73b128… → 887d32b274…` |
| 2569 | HIST: ACCIONES_HISTORIAL.jsonl por accion + historial_ultimo en estado y lista en /historial | 7 | aplicado | `887d32b274… → 195f7fdbd3…` |
| 2570 | HIJO: /api/actions/hijo copia instalador a staging HIJO_FRESCO_<ts> y corre la genesis sin encender servidores | 7 | aplicado | `195f7fdbd3… → c7eee5d4de…` |
| 2571 | ATLAS: leyenda con denominador BD declarado + _sinGuia en el refresco suave (tour no reaparece) | 7 | aplicado | `c7eee5d4de… → 43b5537887…` |
| 2572 | BATOPT molde27: nucleo con FRONT (#2551); genesis REAL29 73/73 | 3 | aplicado | `43b5537887… → 6aff55b12a…` |
| 2573 | EVENTOS: decisiones de tabla + bateria vigente como eventos decision/check con representantes en ventana | 6 | aplicado | `6aff55b12a… → a698a6f22c…` |
| 2574 | FLOW: metricas validate (sesion BD) y battery (ultimo FINAL) vivas en catalog.mjs; drill vencido declarado | 6 | aplicado | `a698a6f22c… → 06252eb66a…` |
| 2575 | UNBUF: spawn del paquete con -u para bitacora en vivo y progreso creciente | 6 | aplicado | `06252eb66a… → 9fb2834370…` |
| 2576 | FIXREP: top-up a 3 representantes decision/check y FINAL mas nuevo entre ambas evidencias | 6 | aplicado | `9fb2834370… → 07078ac52a…` |
| 2577 | BATOPT molde28: nucleo con FRONT (#2551); genesis REAL29 73/73 | 3 | aplicado | `07078ac52a… → 870f69ee62…` |
| 2578 | FIXHIJO: _resolver_hijos reconoce la raiz auto-hijo (LLAVE_HIJO.txt+SEMILLA_V3.json) y el hijo valida 73/73 en su sitio | 5 | aplicado | `870f69ee62… → 9ac189170b…` |
| 2579 | BATOPT molde29: nucleo con FRONT (#2551); genesis REAL29 73/73 | 3 | aplicado | `9ac189170b… → 4ce63de592…` |
| 2580 | NECESIDAD: respuesta medida y registrada a la pregunta de necesidad de procesos/ciclos (sin recortes) | 5 | aplicado | `4ce63de592… → 42d465b84e…` |
| 2581 | FORENSE: auditoria 34 hipotesis + patron PAT-PROC-PODA-001 registrado; cero podas ejecutadas | 6 | aplicado | `42d465b84e… → b5268a94fa…` |
| 2582 | OPT: _copia hibrida (zips por enlace + copias reales en 8 hilos) tras 32 hipotesis medidas; techo battery 66000 declarado | 5 | aplicado | `b5268a94fa… → d34e5ae046…` |
| 2583 | BATOPT molde30: nucleo con FRONT (#2551); genesis REAL29 73/73 | 3 | aplicado | `d34e5ae046… → aedf035bdc…` |
| 2584 | RESET: pool de copias con reset auditado en _copia/_liberar_copia + migracion de 111 liberaciones; ciclo 0.19s medido | 5 | aplicado | `aedf035bdc… → 5b6fa0cb32…` |
| 2585 | BATOPT molde31: nucleo con FRONT (#2551); genesis REAL29 73/73 | 3 | aplicado | `5b6fa0cb32… → 13ba4fd4ee…` |
| 2586 | FIXLIB: wrappers _liberar_copia en f10/f11 (import perezoso como _copia) tras aborto fail-closed de FINAL41 | 5 | aplicado | `13ba4fd4ee… → 5df6878fcf…` |
| 2587 | BATOPT molde32: nucleo con FRONT (#2551); genesis REAL29 73/73 | 3 | aplicado | `5df6878fcf… → 86b69e6e29…` |
| 2588 | FIXLIB2: wrappers _liberar_copia en f8/f9 tras aborto fail-closed de FINAL42 (NameError B) | 5 | aplicado | `86b69e6e29… → 8c5236a32e…` |
| 2589 | BATOPT molde33: nucleo con FRONT (#2551); genesis REAL29 73/73 | 3 | aplicado | `8c5236a32e… → 82edc9da58…` |
| 2590 | AUTOQ: auto-cuestionario calidad/beneficios/deudas respondido con evidencia y registrado (sin cambios de codigo) | 5 | aplicado | `82edc9da58… → c5687f98f5…` |
| 2591 | HERENCIA: filas herencia_hijo (hijo==nucleo por sha) y dataset_vigente (rezago >10 avisa) en tgd_proceso | 5 | aplicado | `c5687f98f5… → a7df572f06…` |
| 2592 | BATOPT molde34: nucleo con FRONT (#2551); genesis REAL29 73/73 | 3 | aplicado | `a7df572f06… → f5f9e3849c…` |
| 2593 | ALERTAS: check historico (>48h) sin rojo eterno + banner solo rojo fresco + PREFLIGHT rotulado esperado | 7 | aplicado | `f5f9e3849c… → f1ad28ac90…` |
| 2594 | ENLACE: drawer de evento con hrefs profundos (incidente/negativa/metrica/nodo) y Auditoria que los honra al montar | 7 | aplicado | `f1ad28ac90… → 05d5813f91…` |
| 2595 | BATOPT molde35: nucleo con FRONT (#2551); genesis REAL29 73/73 | 3 | aplicado | `05d5813f91… → be2bdee399…` |
| 2596 | TOUR: onboarding solo en Atlas al boot + salto automatico al navegar fuera + esqueleto en etapas de Flujo | 7 | aplicado | `be2bdee399… → 42b749d651…` |
| 2597 | MIRADA: titulo/botones en llano y tabla Procesos dentro del DFD (sin duplicar abajo) | 6 | aplicado | `42b749d651… → 1723e94921…` |
| 2598 | BATOPT molde36: nucleo con FRONT (#2551); genesis REAL29 73/73 | 3 | aplicado | `1723e94921… → c51b6a23ca…` |
| 2599 | GRAFO: cache de /api/graph por GSH en gateway + timeout/aviso/reintentar en la vista Atlas | 8 | aplicado | `c51b6a23ca… → c7a13e3c37…` |
| 2600 | BATOPT molde37: nucleo con FRONT (#2551); genesis REAL29 73/73 | 3 | aplicado | `c7a13e3c37… → ceece5060e…` |
| 2601 | RESPIRA: cache TTL 2s de collectSession + timeout 25s en api.get + guarda anti-solape y error visible en Sesion | 8 | aplicado | `ceece5060e… → 7acb195c08…` |
| 2602 | BATOPT molde38: nucleo con FRONT (#2551); genesis REAL29 73/73 | 3 | aplicado | `7acb195c08… → 04be84a5c3…` |
| 2603 | FIXVIG: vigente de dataset por numero de version en gateway y proceso (v10 ya no queda tapada por v9) | 6 | aplicado | `04be84a5c3… → 5682289ed2…` |
| 2604 | BATOPT molde39: nucleo con FRONT (#2551); genesis REAL29 73/73 | 3 | aplicado | `5682289ed2… → 8045cbdc33…` |
| 2605 | RESPIRA2: cache de collectSession por huella BD/WAL/outbox (30s) + chrome sin-vivo honesta sin status inicial | 7 | aplicado | `8045cbdc33… → c2689459cb…` |
| 2606 | BATOPT molde40: nucleo con FRONT (#2551); genesis REAL29 73/73 | 3 | aplicado | `c2689459cb… → 5220ddbe75…` |
| 2607 | DSHDET: deteccion DSH en gateway (sin degradar OpenCode) + expand acotado 48ms (era >120s) | 5 | aplicado | `5220ddbe75… → cb32bdca12…` |
| 2608 | DSHDET2: ancla file: sha de los 3 archivos DSHDET en tgd_taller_write (cierra TALLER_WRITE_GOVERNED 72/73 post-#2607) | 8 | aplicado | `cb32bdca12… → 3e69ea1dd4…` |
| 2609 | BATOPT molde41: nucleo con FRONT (DSHDET #2607/#2608); genesis REAL48 73/73 | 3 | aplicado | `3e69ea1dd4… → 8eff3c5485…` |
| 2610 | FIXP2711: caso P27.11 hermetico (llave mock sin red) tras 117/118 en FINAL52 y paquete abortado fail-closed | 5 | aplicado | `8eff3c5485… → 326622e9b7…` |
| 2611 | BATOPT molde42: nucleo con FRONT (DSHDET #2607/#2608); genesis REAL49 73/73 | 3 | aplicado | `326622e9b7… → 78fb9af9bc…` |
| 2612 | FECHAS: sustitutas con fecha real 2026-12-13 para las 3 decisiones con fecha fija erronea 2026-12-10 del tooling | 12 | aplicado | `78fb9af9bc… → 341c808d67…` |
| 2613 | PLUGINS: escaneo de bundles del perfil DSH en deteccion + reflejo en la vista (29 medidos en sandbox) | 7 | aplicado | `341c808d67… → ef354231cc…` |
| 2614 | BATOPT molde43: nucleo con FRONT (FECHAS #2612 + PLUGINS #2613); genesis REAL50 73/73 | 3 | aplicado | `ef354231cc… → aebae40b6f…` |

Contadores al render: changesets **2614** · defect_log **80232** · views **16** · changeset_outcome **2532** (recalculados en tiempo real; las corridas de aceptación posteriores añaden filas al diario del juez, que está fuera del hash de estado).

