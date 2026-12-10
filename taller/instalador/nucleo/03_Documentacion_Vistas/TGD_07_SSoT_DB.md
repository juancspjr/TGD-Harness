# TGD — La Base SSoT: esquema y reglas (TGD 07)

> Este documento describe `tgd_core.db`, la fuente única de verdad del Taller 3.0. Se genera desde la propia base (ADR-010): el esquema se lee con PRAGMA, no se recuerda de memoria.
>
> GLOBAL_STATE_HASH: `46191dcfe9e7eddb8d20ace5a9ffc0cca0b4926fb077cea9327d733b26460622`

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

### `audit_findings` — 4 fila(s)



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

### `audit_reasoning` — 0 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| razon_id | INTEGER | PK |
| finding_id | TEXT | — |
| paso | INTEGER | — |
| tipo_paso | TEXT | — |
| contenido | TEXT | — |
| referencia | TEXT | — |

### `audit_sessions` — 1 fila(s)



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

### `broker_events` — 0 fila(s)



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

### `changeset_outcome` — 25 fila(s) al render de esta vista

denominador de telemetría Fase 8: una fila por changeset cerrado, con o sin consulta de memoria (ADR-019; diario del juez). Contador vivo recalculado en el instante del render (H09), no congelado en un estado anterior a la publicación.

### `changeset_spec` — 25 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| changeset_id | INTEGER | PK |
| spec_sha256 | TEXT | — |
| spec_json | TEXT | — |
| ts | TEXT | — |

### `changesets` — 40 fila(s) al render de esta vista

transacciones aplicadas y abortadas (diario). Contador vivo recalculado en el instante del render (H09), no congelado en un estado anterior a la publicación.

### `contracts` — 48 fila(s)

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

### `criteria` — 4 fila(s)

criterios verificables con código estable, por decisión

| Columna | Tipo | Clave |
|---|---|---|
| code | TEXT | PK |
| decision_id | TEXT | — |
| criterion | TEXT | — |
| severity | TEXT | — |
| cotejo | TEXT | — |

### `debts` — 3 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | TEXT | PK |
| hallazgo | TEXT | — |
| categoria | TEXT | — |
| motivo | TEXT | — |
| fecha | TEXT | — |
| plazo | TEXT | — |
| estado | TEXT | — |

### `decisions` — 52 fila(s)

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

### `defect_log` — 1643 fila(s) al render de esta vista

observaciones del juez (diario; crece con cada validación). Contador vivo recalculado en el instante del render (H09), no congelado en un estado anterior a la publicación.

### `deliverables` — 2 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| nombre | TEXT | — |
| sha256 | TEXT | — |
| gsh | TEXT | — |
| changeset_id | INTEGER | — |
| ts | TEXT | — |

### `dependencies` — 498 fila(s)

grafo de impacto: aristas tipadas autoriza/implementa/valida/afecta/deriva; decaen con estado/motivo (event sourcing, ADR-015), jamás DELETE físico

| Columna | Tipo | Clave |
|---|---|---|
| origen | TEXT | PK |
| destino | TEXT | PK |
| tipo_arista | TEXT | PK |
| estado | TEXT | — |
| motivo | TEXT | — |

### `domain_bindings` — 27 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| clave | TEXT | PK |
| valor | TEXT | — |
| tipo_valor | TEXT | — |
| descripcion | TEXT | — |
| ref_decision | TEXT | — |
| estado | TEXT | — |

### `domain_literals` — 3 fila(s)

alfabetos cerrados de literales de dominio

| Columna | Tipo | Clave |
|---|---|---|
| literal | TEXT | PK |
| fuente | TEXT | — |

### `elements` — 5 fila(s)

átomos del diccionario §7 (estado active/deprecated/retired)

| Columna | Tipo | Clave |
|---|---|---|
| id | TEXT | PK |
| formato_dominio | TEXT | — |
| regla | TEXT | — |
| ref_decision | TEXT | — |
| estado | TEXT | — |

### `entities` — 102 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | TEXT | PK |
| kind | TEXT | — |
| name | TEXT | — |
| descripcion | TEXT | — |
| hash_identidad | TEXT | — |
| ref_decision | TEXT | — |

### `figure_labels` — 12 fila(s)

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

### `flows` — 12 fila(s)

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

### `graph_derivations` — 3 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| changeset_id | INTEGER | — |
| regla | TEXT | — |
| nodos | INTEGER | — |
| aristas | INTEGER | — |
| detalle | TEXT | — |
| ts | TEXT | — |

### `impact_analyses` — 5700 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| changeset_id | INTEGER | — |
| rol | TEXT | — |
| nodo | TEXT | — |
| via | TEXT | — |
| ts | TEXT | — |

### `jev_evaluations` — 0 fila(s)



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

### `pattern_absorptions` — 0 fila(s)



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

### `pattern_proposals` — 6 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| id | INTEGER | PK |
| proposal | TEXT | — |
| estado | TEXT | — |
| changeset_origen | INTEGER | — |
| motivo_rechazo | TEXT | — |
| scope | TEXT | — |
| proyecto_id | TEXT | — |

### `preflight_rejects` — 2 fila(s)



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

### `processes` — 10 fila(s)

procesos del DFD por nivel (P1–P9, P2.x, P6.x, P4.x)

| Columna | Tipo | Clave |
|---|---|---|
| id | TEXT | PK |
| parent_id | TEXT | — |
| level | INTEGER | — |
| name | TEXT | — |
| description | TEXT | — |
| rol | TEXT | — |

### `ssot_meta` — 13 fila(s)

metadatos del SSoT (versión, hash global publicado, fundación)

| Columna | Tipo | Clave |
|---|---|---|
| key | TEXT | PK |
| value | TEXT | — |

### `store_records` — 1 fila(s)

registros de almacén §9 con su composición gramatical

| Columna | Tipo | Clave |
|---|---|---|
| store_id | TEXT | PK |
| registro | TEXT | PK |
| composicion | TEXT | — |

### `store_writers` — 7 fila(s)



| Columna | Tipo | Clave |
|---|---|---|
| store_id | TEXT | PK |
| writer | TEXT | PK |
| registro | TEXT | PK |
| motivo | TEXT | — |

### `stores` — 8 fila(s)

almacenes D1–D9 y particiones de D4, con escritor único

| Columna | Tipo | Clave |
|---|---|---|
| id | TEXT | PK |
| name | TEXT | — |
| writer | TEXT | — |
| tech | TEXT | — |
| description | TEXT | — |

### `system_pattern_usage` — 0 fila(s)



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

### `system_patterns` — 15 fila(s)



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

### `tasks` — 0 fila(s)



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

### `views` — 32 fila(s) al render de esta vista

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
  }
  debts {
    string id PK
    string hallazgo
    string categoria
    string motivo
    string fecha
    string plazo
    string estado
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
  decisions ||--o{ criteria : "decision_id -> id"
  decisions ||--o{ domain_bindings : "ref_decision -> id"
  decisions ||--o{ elements : "ref_decision -> id"
  decisions ||--o{ entities : "ref_decision -> id"
  processes ||--o{ processes : "parent_id -> id"
  stores ||--o{ store_records : "store_id -> id"
  stores ||--o{ store_writers : "store_id -> id"
  processes ||--o{ stores : "writer -> id"

```

## Grafo de dependencias (blast radius)

| Origen | Destino | Arista | Estado |
|---|---|---|---|
| ..\01_Motor_SSoT\tgd_activar_hijo.py | tgd_amend.py | usa | active |
| ..\01_Motor_SSoT\tgd_activar_hijo.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_activar_hijo.py | tgd_contract_scan.py | usa | active |
| ..\01_Motor_SSoT\tgd_activar_hijo.py | tgd_graph.py | usa | active |
| ..\01_Motor_SSoT\tgd_activar_hijo.py | tgd_refuerzos.py | usa | active |
| ..\01_Motor_SSoT\tgd_activar_hijo.py | tgd_telemetry.py | usa | active |
| ..\01_Motor_SSoT\tgd_agente.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_agente.py | tgd_diagnostico.py | usa | active |
| ..\01_Motor_SSoT\tgd_agente.py | tgd_refuerzos.py | usa | active |
| ..\01_Motor_SSoT\tgd_amend.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_amend.py | tgd_contract_scan.py | usa | active |
| ..\01_Motor_SSoT\tgd_amend.py | tgd_graph.py | usa | active |
| ..\01_Motor_SSoT\tgd_amend.py | tgd_pattern_arbiter.py | usa | active |
| ..\01_Motor_SSoT\tgd_amend.py | tgd_preflight.py | usa | active |
| ..\01_Motor_SSoT\tgd_amend.py | tgd_telemetry.py | usa | active |
| ..\01_Motor_SSoT\tgd_apply_change.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_apply_change.py | tgd_contract_scan.py | usa | active |
| ..\01_Motor_SSoT\tgd_audit.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_audit.py | tgd_telemetry.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery.py | tgd_battery_f10.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery.py | tgd_battery_f11.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery.py | tgd_battery_f11b.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery.py | tgd_battery_f11c.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery.py | tgd_battery_f8.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery.py | tgd_battery_f9.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery.py | tgd_validate.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery_f10.py | tgd_battery.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery_f10.py | tgd_battery_f8.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery_f10.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery_f11.py | tgd_battery.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery_f11.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery_f11b.py | tgd_battery_f11.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery_f11b.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery_f11c.py | tgd_battery.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery_f11c.py | tgd_battery_f11.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery_f11c.py | tgd_battery_f11d.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery_f11c.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery_f11c.py | tgd_graph.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery_f11d.py | tgd_battery_f11.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery_f11d.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery_f15.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery_f15.py | tgd_preflight.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery_f8.py | tgd_battery.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery_f8.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery_f9.py | tgd_battery.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery_f9.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_battery_parallel.py | tgd_battery.py | usa | active |
| ..\01_Motor_SSoT\tgd_broker.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_checks_v2.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_checks_v2.py | tgd_dict_check.py | usa | active |
| ..\01_Motor_SSoT\tgd_checks_v2.py | tgd_generate_views.py | usa | active |
| ..\01_Motor_SSoT\tgd_checks_v2.py | tgd_pattern_arbiter.py | usa | active |
| ..\01_Motor_SSoT\tgd_connections_check.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_connections_index.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_contract_scan.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_contract_scan.py | tgd_telemetry.py | usa | active |
| ..\01_Motor_SSoT\tgd_diagnostic_check.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_diagnostic_check.py | tgd_contract_scan.py | usa | active |
| ..\01_Motor_SSoT\tgd_diagnostic_check.py | tgd_preflight.py | usa | active |
| ..\01_Motor_SSoT\tgd_diagnostico.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_dict_check.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_evolve.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_generate_estado.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_generate_project_docs.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_generate_views.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_graph.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_init.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_init.py | tgd_seed_data.py | usa | active |
| ..\01_Motor_SSoT\tgd_jev_api.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_manifest.py | tgd_checks_v2.py | usa | active |
| ..\01_Motor_SSoT\tgd_manifest.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_manifest.py | tgd_contract_scan.py | usa | active |
| ..\01_Motor_SSoT\tgd_manifest.py | tgd_generate_views.py | usa | active |
| ..\01_Motor_SSoT\tgd_memory.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_memory.py | tgd_telemetry.py | usa | active |
| ..\01_Motor_SSoT\tgd_memory_compiler.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_memory_compiler.py | tgd_telemetry.py | usa | active |
| ..\01_Motor_SSoT\tgd_obs.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_obs.py | tgd_graph.py | usa | active |
| ..\01_Motor_SSoT\tgd_package.py | tgd_battery.py | usa | active |
| ..\01_Motor_SSoT\tgd_package.py | tgd_battery_parallel.py | usa | active |
| ..\01_Motor_SSoT\tgd_package.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_pattern_arbiter.py | tgd_amend.py | usa | active |
| ..\01_Motor_SSoT\tgd_pattern_arbiter.py | tgd_audit.py | usa | active |
| ..\01_Motor_SSoT\tgd_pattern_arbiter.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_pattern_arbiter.py | tgd_preflight.py | usa | active |
| ..\01_Motor_SSoT\tgd_preflight.py | tgd_amend.py | usa | active |
| ..\01_Motor_SSoT\tgd_preflight.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_preflight.py | tgd_contract_scan.py | usa | active |
| ..\01_Motor_SSoT\tgd_preflight.py | tgd_graph.py | usa | active |
| ..\01_Motor_SSoT\tgd_preflight.py | tgd_pattern_arbiter.py | usa | active |
| ..\01_Motor_SSoT\tgd_refuerzos.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_restore.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_sanitize.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_tasks_check.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_telemetry.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_telemetry.py | tgd_contract_scan.py | usa | active |
| ..\01_Motor_SSoT\tgd_telemetry.py | tgd_pattern_arbiter.py | usa | active |
| ..\01_Motor_SSoT\tgd_validate.py | tgd_checks_v2.py | usa | active |
| ..\01_Motor_SSoT\tgd_validate.py | tgd_common.py | usa | active |
| ..\01_Motor_SSoT\tgd_validate.py | tgd_connections_check.py | usa | active |
| ..\01_Motor_SSoT\tgd_validate.py | tgd_diagnostic_check.py | usa | active |
| ..\01_Motor_SSoT\tgd_validate.py | tgd_dict_check.py | usa | active |
| ..\01_Motor_SSoT\tgd_validate.py | tgd_obs.py | usa | active |
| ..\01_Motor_SSoT\tgd_validate.py | tgd_preflight.py | usa | active |
| ..\01_Motor_SSoT\tgd_validate.py | tgd_tasks_check.py | usa | active |
| ACTA1 | ADR-100 | deriva | active |
| ADR-000 | ..\01_Motor_SSoT\tgd_seed_data.py | autoriza | active |
| ADR-000 | tgd_seed_data.py | autoriza | active |
| ADR-001 | ..\01_Motor_SSoT\tgd_apply_change.py | autoriza | active |
| ADR-001 | ..\01_Motor_SSoT\tgd_common.py | autoriza | active |
| ADR-001 | ..\01_Motor_SSoT\tgd_generate_views.py | autoriza | active |
| ADR-001 | ..\01_Motor_SSoT\tgd_init.py | autoriza | active |
| ADR-001 | ..\01_Motor_SSoT\tgd_seed_data.py | autoriza | active |
| ADR-001 | tgd_apply_change.py | autoriza | active |
| ADR-001 | tgd_common.py | autoriza | active |
| ADR-001 | tgd_generate_views.py | autoriza | active |
| ADR-001 | tgd_init.py | autoriza | active |
| ADR-001 | tgd_seed_data.py | autoriza | active |
| ADR-002 | ..\01_Motor_SSoT\tgd_generate_project_docs.py | autoriza | active |
| ADR-002 | ..\01_Motor_SSoT\tgd_manifest.py | autoriza | active |
| ADR-002 | tgd_generate_project_docs.py | autoriza | active |
| ADR-002 | tgd_manifest.py | autoriza | active |
| ADR-003 | ..\01_Motor_SSoT\tgd_common.py | autoriza | active |
| ADR-003 | ..\01_Motor_SSoT\tgd_contract_scan.py | autoriza | active |
| ADR-003 | ..\01_Motor_SSoT\tgd_generate_project_docs.py | autoriza | active |
| ADR-003 | tgd_common.py | autoriza | active |
| ADR-003 | tgd_contract_scan.py | autoriza | active |
| ADR-003 | tgd_generate_project_docs.py | autoriza | active |
| ADR-004 | ..\01_Motor_SSoT\tgd_checks_v2.py | autoriza | active |
| ADR-004 | tgd_checks_v2.py | autoriza | active |
| ADR-006 | ..\01_Motor_SSoT\tgd_apply_change.py | autoriza | active |
| ADR-006 | tgd_apply_change.py | autoriza | active |
| ADR-009 | ..\01_Motor_SSoT\tgd_init.py | autoriza | active |
| ADR-009 | tgd_init.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_agente.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_amend.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_apply_change.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_battery.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_battery_f10.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_battery_f11.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_battery_f11b.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_battery_f11c.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_battery_f11d.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_battery_f9.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_battery_parallel.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_broker.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_checks_v2.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_common.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_connections_check.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_connections_index.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_contract_scan.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_dict_check.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_generate_project_docs.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_generate_views.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_init.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_jev_api.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_manifest.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_microtest_f11.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_obs.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_package.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_preflight.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_restore.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_sanitize.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_seed_data.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_tasks_check.py | autoriza | active |
| ADR-010 | ..\01_Motor_SSoT\tgd_validate.py | autoriza | active |
| ADR-010 | tgd_agente.py | autoriza | active |
| ADR-010 | tgd_amend.py | autoriza | active |
| ADR-010 | tgd_apply_change.py | autoriza | active |
| ADR-010 | tgd_battery.py | autoriza | active |
| ADR-010 | tgd_battery_f10.py | autoriza | active |
| ADR-010 | tgd_battery_f11.py | autoriza | active |
| ADR-010 | tgd_battery_f11b.py | autoriza | active |
| ADR-010 | tgd_battery_f11c.py | autoriza | active |
| ADR-010 | tgd_battery_f11d.py | autoriza | active |
| ADR-010 | tgd_battery_f9.py | autoriza | active |
| ADR-010 | tgd_broker.py | autoriza | active |
| ADR-010 | tgd_checks_v2.py | autoriza | active |
| ADR-010 | tgd_common.py | autoriza | active |
| ADR-010 | tgd_connections_check.py | autoriza | active |
| ADR-010 | tgd_connections_index.py | autoriza | active |
| ADR-010 | tgd_contract_scan.py | autoriza | active |
| ADR-010 | tgd_dict_check.py | autoriza | active |
| ADR-010 | tgd_generate_project_docs.py | autoriza | active |
| ADR-010 | tgd_generate_views.py | autoriza | active |
| ADR-010 | tgd_init.py | autoriza | active |
| ADR-010 | tgd_jev_api.py | autoriza | active |
| ADR-010 | tgd_manifest.py | autoriza | active |
| ADR-010 | tgd_microtest_f11.py | autoriza | active |
| ADR-010 | tgd_obs.py | autoriza | active |
| ADR-010 | tgd_package.py | autoriza | active |
| ADR-010 | tgd_preflight.py | autoriza | active |
| ADR-010 | tgd_restore.py | autoriza | active |
| ADR-010 | tgd_sanitize.py | autoriza | active |
| ADR-010 | tgd_seed_data.py | autoriza | active |
| ADR-010 | tgd_tasks_check.py | autoriza | active |
| ADR-010 | tgd_validate.py | autoriza | active |
| ADR-011 | ..\01_Motor_SSoT\tgd_battery_f11c.py | autoriza | active |
| ADR-011 | ..\01_Motor_SSoT\tgd_broker.py | autoriza | active |
| ADR-011 | tgd_battery_f11c.py | autoriza | active |
| ADR-011 | tgd_broker.py | autoriza | active |
| ADR-012 | ..\01_Motor_SSoT\tgd_amend.py | autoriza | active |
| ADR-012 | ..\01_Motor_SSoT\tgd_battery_f11b.py | autoriza | active |
| ADR-012 | ..\01_Motor_SSoT\tgd_battery_f11c.py | autoriza | active |
| ADR-012 | ..\01_Motor_SSoT\tgd_battery_f8.py | autoriza | active |
| ADR-012 | ..\01_Motor_SSoT\tgd_broker.py | autoriza | active |
| ADR-012 | ..\01_Motor_SSoT\tgd_checks_v2.py | autoriza | active |
| ADR-012 | ..\01_Motor_SSoT\tgd_common.py | autoriza | active |
| ADR-012 | ..\01_Motor_SSoT\tgd_dict_check.py | autoriza | active |
| ADR-012 | ..\01_Motor_SSoT\tgd_generate_views.py | autoriza | active |
| ADR-012 | ..\01_Motor_SSoT\tgd_jev_api.py | autoriza | active |
| ADR-012 | ..\01_Motor_SSoT\tgd_sanitize.py | autoriza | active |
| ADR-012 | tgd_amend.py | autoriza | active |
| ADR-012 | tgd_battery_f11b.py | autoriza | active |
| ADR-012 | tgd_battery_f11c.py | autoriza | active |
| ADR-012 | tgd_battery_f8.py | autoriza | active |
| ADR-012 | tgd_broker.py | autoriza | active |
| ADR-012 | tgd_checks_v2.py | autoriza | active |
| ADR-012 | tgd_common.py | autoriza | active |
| ADR-012 | tgd_dict_check.py | autoriza | active |
| ADR-012 | tgd_generate_views.py | autoriza | active |
| ADR-012 | tgd_jev_api.py | autoriza | active |
| ADR-012 | tgd_sanitize.py | autoriza | active |
| ADR-013 | ..\01_Motor_SSoT\tgd_checks_v2.py | autoriza | active |
| ADR-013 | ..\01_Motor_SSoT\tgd_sanitize.py | autoriza | active |
| ADR-013 | tgd_checks_v2.py | autoriza | active |
| ADR-013 | tgd_sanitize.py | autoriza | active |
| ADR-014 | ..\01_Motor_SSoT\tgd_audit.py | autoriza | active |
| ADR-014 | ..\01_Motor_SSoT\tgd_generate_views.py | autoriza | active |
| ADR-014 | tgd_audit.py | autoriza | active |
| ADR-014 | tgd_generate_views.py | autoriza | active |
| ADR-015 | ..\01_Motor_SSoT\tgd_amend.py | autoriza | active |
| ADR-015 | ..\01_Motor_SSoT\tgd_broker.py | autoriza | active |
| ADR-015 | ..\01_Motor_SSoT\tgd_checks_v2.py | autoriza | active |
| ADR-015 | ..\01_Motor_SSoT\tgd_common.py | autoriza | active |
| ADR-015 | ..\01_Motor_SSoT\tgd_connections_check.py | autoriza | active |
| ADR-015 | ..\01_Motor_SSoT\tgd_connections_index.py | autoriza | active |
| ADR-015 | ..\01_Motor_SSoT\tgd_generate_views.py | autoriza | active |
| ADR-015 | ..\01_Motor_SSoT\tgd_manifest.py | autoriza | active |
| ADR-015 | ..\01_Motor_SSoT\tgd_obs.py | autoriza | active |
| ADR-015 | ..\01_Motor_SSoT\tgd_orchestrator.py | autoriza | active |
| ADR-015 | ..\01_Motor_SSoT\tgd_restore.py | autoriza | active |
| ADR-015 | ..\01_Motor_SSoT\tgd_sanitize.py | autoriza | active |
| ADR-015 | ..\01_Motor_SSoT\tgd_tasks_check.py | autoriza | active |
| ADR-015 | ..\01_Motor_SSoT\tgd_telemetry.py | autoriza | active |
| ADR-015 | ..\01_Motor_SSoT\tgd_validate.py | autoriza | active |
| ADR-015 | tgd_amend.py | autoriza | active |
| ADR-015 | tgd_broker.py | autoriza | active |
| ADR-015 | tgd_checks_v2.py | autoriza | active |
| ADR-015 | tgd_common.py | autoriza | active |
| ADR-015 | tgd_connections_check.py | autoriza | active |
| ADR-015 | tgd_connections_index.py | autoriza | active |
| ADR-015 | tgd_generate_views.py | autoriza | active |
| ADR-015 | tgd_manifest.py | autoriza | active |
| ADR-015 | tgd_obs.py | autoriza | active |
| ADR-015 | tgd_orchestrator.py | autoriza | active |
| ADR-015 | tgd_restore.py | autoriza | active |
| ADR-015 | tgd_sanitize.py | autoriza | active |
| ADR-015 | tgd_tasks_check.py | autoriza | active |
| ADR-015 | tgd_telemetry.py | autoriza | active |
| ADR-015 | tgd_validate.py | autoriza | active |
| ADR-016 | ..\01_Motor_SSoT\tgd_evolve.py | autoriza | active |
| ADR-016 | ..\01_Motor_SSoT\tgd_sanitize.py | autoriza | active |
| ADR-016 | tgd_evolve.py | autoriza | active |
| ADR-016 | tgd_sanitize.py | autoriza | active |
| ADR-017 | ..\01_Motor_SSoT\tgd_evolve.py | autoriza | active |
| ADR-017 | ..\01_Motor_SSoT\tgd_memory.py | autoriza | active |
| ADR-017 | ..\01_Motor_SSoT\tgd_memory_compiler.py | autoriza | active |
| ADR-017 | ..\01_Motor_SSoT\tgd_validate.py | autoriza | active |
| ADR-017 | tgd_evolve.py | autoriza | active |
| ADR-017 | tgd_memory.py | autoriza | active |
| ADR-017 | tgd_memory_compiler.py | autoriza | active |
| ADR-017 | tgd_validate.py | autoriza | active |
| ADR-018 | ..\01_Motor_SSoT\tgd_diagnostic_check.py | autoriza | active |
| ADR-018 | ..\01_Motor_SSoT\tgd_evolve.py | autoriza | active |
| ADR-018 | ..\01_Motor_SSoT\tgd_memory.py | autoriza | active |
| ADR-018 | ..\01_Motor_SSoT\tgd_memory_compiler.py | autoriza | active |
| ADR-018 | ..\01_Motor_SSoT\tgd_telemetry.py | autoriza | active |
| ADR-018 | ..\01_Motor_SSoT\tgd_validate.py | autoriza | active |
| ADR-018 | tgd_diagnostic_check.py | autoriza | active |
| ADR-018 | tgd_evolve.py | autoriza | active |
| ADR-018 | tgd_memory.py | autoriza | active |
| ADR-018 | tgd_memory_compiler.py | autoriza | active |
| ADR-018 | tgd_telemetry.py | autoriza | active |
| ADR-018 | tgd_validate.py | autoriza | active |
| ADR-019 | ..\01_Motor_SSoT\tgd_battery_f8.py | autoriza | active |
| ADR-019 | ..\01_Motor_SSoT\tgd_telemetry.py | autoriza | active |
| ADR-019 | tgd_battery_f8.py | autoriza | active |
| ADR-019 | tgd_telemetry.py | autoriza | active |
| ADR-020 | ..\01_Motor_SSoT\tgd_battery_f9.py | autoriza | active |
| ADR-020 | tgd_battery_f9.py | autoriza | active |
| ADR-021 | ..\01_Motor_SSoT\tgd_audit.py | autoriza | active |
| ADR-021 | ..\01_Motor_SSoT\tgd_jev_api.py | autoriza | active |
| ADR-021 | tgd_audit.py | autoriza | active |
| ADR-021 | tgd_jev_api.py | autoriza | active |
| ADR-024 | ..\01_Motor_SSoT\tgd_audit.py | autoriza | active |
| ADR-024 | tgd_audit.py | autoriza | active |
| ADR-026 | ..\01_Motor_SSoT\tgd_battery_f15.py | autoriza | active |
| ADR-026 | ..\01_Motor_SSoT\tgd_diagnostic_check.py | autoriza | active |
| ADR-026 | tgd_battery_f15.py | autoriza | active |
| ADR-026 | tgd_diagnostic_check.py | autoriza | active |
| ADR-027 | ..\01_Motor_SSoT\tgd_battery_f16.py | autoriza | active |
| ADR-027 | ..\01_Motor_SSoT\tgd_pattern_arbiter.py | autoriza | active |
| ADR-027 | ..\01_Motor_SSoT\tgd_telemetry.py | autoriza | active |
| ADR-027 | tgd_battery_f16.py | autoriza | active |
| ADR-027 | tgd_pattern_arbiter.py | autoriza | active |
| ADR-027 | tgd_telemetry.py | autoriza | active |
| ADR-028 | ..\01_Motor_SSoT\tgd_generate_estado.py | autoriza | active |
| ADR-028 | tgd_generate_estado.py | autoriza | active |
| ADR-033 | ..\01_Motor_SSoT\tgd_graph.py | autoriza | active |
| ADR-033 | ..\01_Motor_SSoT\tgd_obs.py | autoriza | active |
| ADR-033 | tgd_graph.py | autoriza | active |
| ADR-033 | tgd_obs.py | autoriza | active |
| ADR-037 | ..\01_Motor_SSoT\tgd_graph.py | autoriza | active |
| ADR-037 | ..\01_Motor_SSoT\tgd_obs.py | autoriza | active |
| ADR-037 | tgd_graph.py | autoriza | active |
| ADR-037 | tgd_obs.py | autoriza | active |
| ADR-038 | ..\01_Motor_SSoT\tgd_obs.py | autoriza | active |
| ADR-038 | ..\01_Motor_SSoT\tgd_restore.py | autoriza | active |
| ADR-038 | tgd_obs.py | autoriza | active |
| ADR-038 | tgd_restore.py | autoriza | active |
| ADR-039 | ..\01_Motor_SSoT\tgd_connections_check.py | autoriza | active |
| ADR-039 | ..\01_Motor_SSoT\tgd_connections_index.py | autoriza | active |
| ADR-039 | ..\01_Motor_SSoT\tgd_diagnostic_check.py | autoriza | active |
| ADR-039 | ..\01_Motor_SSoT\tgd_tasks_check.py | autoriza | active |
| ADR-039 | tgd_connections_check.py | autoriza | active |
| ADR-039 | tgd_connections_index.py | autoriza | active |
| ADR-039 | tgd_diagnostic_check.py | autoriza | active |
| ADR-039 | tgd_tasks_check.py | autoriza | active |
| ADR-043 | ..\01_Motor_SSoT\tgd_diagnostic_check.py | autoriza | active |
| ADR-043 | tgd_diagnostic_check.py | autoriza | active |
| ADR-046 | ..\01_Motor_SSoT\tgd_diagnostic_check.py | autoriza | active |
| ADR-046 | ..\01_Motor_SSoT\tgd_orchestrator.py | autoriza | active |
| ADR-046 | tgd_diagnostic_check.py | autoriza | active |
| ADR-046 | tgd_orchestrator.py | autoriza | active |
| ADR-047 | ..\01_Motor_SSoT\tgd_diagnostic_check.py | autoriza | active |
| ADR-047 | tgd_diagnostic_check.py | autoriza | active |
| ADR-048 | ..\01_Motor_SSoT\tgd_orchestrator.py | autoriza | active |
| ADR-048 | tgd_orchestrator.py | autoriza | active |
| ADR-051 | ..\01_Motor_SSoT\tgd_orchestrator.py | autoriza | active |
| ADR-051 | tgd_orchestrator.py | autoriza | active |
| ADR-055 | ..\01_Motor_SSoT\tgd_activar_hijo.py | autoriza | active |
| ADR-055 | tgd_activar_hijo.py | autoriza | active |
| ADR-060 | tgd_diagnostic_check.py | autoriza | active |
| ADR-063 | tgd_diagnostic_check.py | valida | active |
| ADR-063 | tgd_validate.py | autoriza | active |
| ADR-066 | tgd_contract_scan.py | autoriza | active |
| ADR-102 | ADR-100 | deriva | active |
| ADR-103 | ADR-107 | deriva | active |
| ADR-104 | ADR-107 | deriva | active |
| ADR-105 | ADR-107 | deriva | active |
| ADR-106 | ADR-107 | deriva | active |
| ADR-108 | ADR-100 | deriva | active |
| ADR-110 | ..\01_Motor_SSoT\tgd_diagnostico.py | autoriza | active |
| ADR-110 | ..\01_Motor_SSoT\tgd_refuerzos.py | autoriza | active |
| ADR-110 | tgd_diagnostico.py | autoriza | active |
| ADR-110 | tgd_refuerzos.py | autoriza | active |
| ADR-1100 | ADR-110 | deriva | active |
| ADR-1101 | ADR-110 | deriva | active |
| ADR-1102 | ADR-110 | deriva | active |
| COLA1 | ADR-101 | deriva | active |
| COT1 | ADR-100 | deriva | active |
| DER1 | ADR-107 | deriva | active |
| ELEM-VEREDICTO-PAUSA | ADR-100 | deriva | active |
| ENT-PROPIETARIO | ADR-100 | deriva | active |
| EVI1 | ADR-100 | deriva | active |
| EVI1 | DER1 | deriva | active |
| GATE1 | ADR-100 | deriva | active |
| GEN1 | ADR-107 | deriva | active |
| GOB1 | ADR-100 | deriva | active |
| GRAF1 | ADR-107 | deriva | active |
| JUEZ1 | ADR-100 | deriva | active |
| MUL1 | ADR-101 | deriva | active |
| NOT1 | ADR-101 | deriva | active |
| OPS1 | ADR-101 | deriva | active |
| PAUSA | ADR-101 | deriva | active |
| PDR-005 | ..\01_Motor_SSoT\tgd_generate_views.py | autoriza | active |
| PDR-005 | tgd_generate_views.py | autoriza | active |
| PDR-009 | ..\01_Motor_SSoT\tgd_battery_f11c.py | autoriza | active |
| PDR-009 | ..\01_Motor_SSoT\tgd_battery_f8.py | autoriza | active |
| PDR-009 | tgd_battery_f11c.py | autoriza | active |
| PDR-009 | tgd_battery_f8.py | autoriza | active |
| PDR-011 | ..\01_Motor_SSoT\tgd_amend.py | autoriza | active |
| PDR-011 | tgd_amend.py | autoriza | active |
| PUB1 | ADR-107 | deriva | active |
| REG1 | ADR-100 | deriva | active |
| REG2 | ADR-101 | deriva | active |
| REG3 | ADR-101 | deriva | active |
| SIN1 | ADR-107 | deriva | active |
| documento | ADR-100 | deriva | active |
| movimiento | ADR-101 | deriva | active |
| pieza | ADR-101 | deriva | active |
| tgd_activar_hijo.py | tgd_amend.py | usa | active |
| tgd_activar_hijo.py | tgd_common.py | usa | active |
| tgd_activar_hijo.py | tgd_contract_scan.py | usa | active |
| tgd_activar_hijo.py | tgd_graph.py | usa | active |
| tgd_activar_hijo.py | tgd_refuerzos.py | usa | active |
| tgd_activar_hijo.py | tgd_telemetry.py | usa | active |
| tgd_agente.py | tgd_common.py | usa | active |
| tgd_agente.py | tgd_diagnostico.py | usa | active |
| tgd_agente.py | tgd_refuerzos.py | usa | active |
| tgd_amend.py | tgd_common.py | usa | active |
| tgd_amend.py | tgd_contract_scan.py | usa | active |
| tgd_amend.py | tgd_graph.py | usa | active |
| tgd_amend.py | tgd_pattern_arbiter.py | usa | active |
| tgd_amend.py | tgd_preflight.py | usa | active |
| tgd_amend.py | tgd_telemetry.py | usa | active |
| tgd_apply_change.py | tgd_common.py | usa | active |
| tgd_apply_change.py | tgd_contract_scan.py | usa | active |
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
| tgd_battery_f11d.py | tgd_battery_f11.py | usa | active |
| tgd_battery_f11d.py | tgd_common.py | usa | active |
| tgd_battery_f15.py | tgd_common.py | usa | active |
| tgd_battery_f15.py | tgd_preflight.py | usa | active |
| tgd_battery_f8.py | tgd_battery.py | usa | active |
| tgd_battery_f8.py | tgd_common.py | usa | active |
| tgd_battery_f9.py | tgd_battery.py | usa | active |
| tgd_battery_f9.py | tgd_common.py | usa | active |
| tgd_broker.py | tgd_common.py | usa | active |
| tgd_checks_v2.py | tgd_common.py | usa | active |
| tgd_checks_v2.py | tgd_dict_check.py | usa | active |
| tgd_checks_v2.py | tgd_generate_views.py | usa | active |
| tgd_checks_v2.py | tgd_pattern_arbiter.py | usa | active |
| tgd_connections_check.py | tgd_common.py | usa | active |
| tgd_connections_index.py | tgd_common.py | usa | active |
| tgd_contract_scan.py | tgd_common.py | usa | active |
| tgd_contract_scan.py | tgd_telemetry.py | usa | active |
| tgd_diagnostic_check.py | tgd_common.py | usa | active |
| tgd_diagnostic_check.py | tgd_contract_scan.py | usa | active |
| tgd_diagnostic_check.py | tgd_preflight.py | usa | active |
| tgd_diagnostico.py | tgd_common.py | usa | active |
| tgd_dict_check.py | tgd_common.py | usa | active |
| tgd_evolve.py | tgd_common.py | usa | active |
| tgd_generate_estado.py | tgd_common.py | usa | active |
| tgd_generate_project_docs.py | tgd_common.py | usa | active |
| tgd_generate_views.py | tgd_common.py | usa | active |
| tgd_graph.py | tgd_common.py | usa | active |
| tgd_init.py | tgd_common.py | usa | active |
| tgd_init.py | tgd_seed_data.py | usa | active |
| tgd_jev_api.py | tgd_common.py | usa | active |
| tgd_manifest.py | tgd_checks_v2.py | usa | active |
| tgd_manifest.py | tgd_common.py | usa | active |
| tgd_manifest.py | tgd_contract_scan.py | usa | active |
| tgd_manifest.py | tgd_generate_views.py | usa | active |
| tgd_memory.py | tgd_common.py | usa | active |
| tgd_memory.py | tgd_telemetry.py | usa | active |
| tgd_memory_compiler.py | tgd_common.py | usa | active |
| tgd_memory_compiler.py | tgd_telemetry.py | usa | active |
| tgd_obs.py | tgd_common.py | usa | active |
| tgd_obs.py | tgd_graph.py | usa | active |
| tgd_package.py | tgd_battery.py | usa | active |
| tgd_package.py | tgd_common.py | usa | active |
| tgd_pattern_arbiter.py | tgd_amend.py | usa | active |
| tgd_pattern_arbiter.py | tgd_audit.py | usa | active |
| tgd_pattern_arbiter.py | tgd_common.py | usa | active |
| tgd_pattern_arbiter.py | tgd_preflight.py | usa | active |
| tgd_preflight.py | tgd_amend.py | usa | active |
| tgd_preflight.py | tgd_common.py | usa | active |
| tgd_preflight.py | tgd_graph.py | usa | active |
| tgd_preflight.py | tgd_pattern_arbiter.py | usa | active |
| tgd_refuerzos.py | tgd_common.py | usa | active |
| tgd_restore.py | tgd_common.py | usa | active |
| tgd_sanitize.py | tgd_common.py | usa | active |
| tgd_tasks_check.py | tgd_common.py | usa | active |
| tgd_telemetry.py | tgd_common.py | usa | active |
| tgd_telemetry.py | tgd_contract_scan.py | usa | active |
| tgd_telemetry.py | tgd_pattern_arbiter.py | usa | active |
| tgd_validate.py | tgd_checks_v2.py | usa | active |
| tgd_validate.py | tgd_common.py | usa | active |
| tgd_validate.py | tgd_connections_check.py | usa | active |
| tgd_validate.py | tgd_diagnostic_check.py | usa | active |
| tgd_validate.py | tgd_dict_check.py | usa | active |
| tgd_validate.py | tgd_obs.py | usa | active |
| tgd_validate.py | tgd_preflight.py | usa | active |
| tgd_validate.py | tgd_tasks_check.py | usa | active |

## Entidades del sistema (registro de identidades, ADR-012)

| Id | Tipo | Nombre | Descripción | Ref |
|---|---|---|---|---|
| ..\01_Motor_SSoT\tgd_activar_hijo.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-055 | ADR-055 |
| ..\01_Motor_SSoT\tgd_agente.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| ..\01_Motor_SSoT\tgd_amend.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-012 ADR-015 PDR-011 | ADR-010 |
| ..\01_Motor_SSoT\tgd_apply_change.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-001 ADR-006 ADR-010 | ADR-001 |
| ..\01_Motor_SSoT\tgd_audit.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-014 ADR-021 ADR-024 | ADR-014 |
| ..\01_Motor_SSoT\tgd_battery.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| ..\01_Motor_SSoT\tgd_battery_f10.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 | ADR-010 |
| ..\01_Motor_SSoT\tgd_battery_f11.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| ..\01_Motor_SSoT\tgd_battery_f11b.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-012 | ADR-010 |
| ..\01_Motor_SSoT\tgd_battery_f11c.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-011 ADR-012 PDR-009 | ADR-010 |
| ..\01_Motor_SSoT\tgd_battery_f11d.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| ..\01_Motor_SSoT\tgd_battery_f15.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-026 | ADR-026 |
| ..\01_Motor_SSoT\tgd_battery_f16.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-027 | ADR-027 |
| ..\01_Motor_SSoT\tgd_battery_f8.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-012 ADR-019 PDR-009 | ADR-012 |
| ..\01_Motor_SSoT\tgd_battery_f9.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-020 | ADR-010 |
| ..\01_Motor_SSoT\tgd_battery_parallel.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| ..\01_Motor_SSoT\tgd_broker.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-011 ADR-012 ADR-015 | ADR-010 |
| ..\01_Motor_SSoT\tgd_checks_v2.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-004 ADR-010 ADR-012 ADR-013 ADR-015 | ADR-004 |
| ..\01_Motor_SSoT\tgd_common.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-001 ADR-003 ADR-010 ADR-012 ADR-015 | ADR-001 |
| ..\01_Motor_SSoT\tgd_connections_check.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-039 | ADR-010 |
| ..\01_Motor_SSoT\tgd_connections_index.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-039 | ADR-010 |
| ..\01_Motor_SSoT\tgd_contract_scan.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-003 ADR-010 | ADR-003 |
| ..\01_Motor_SSoT\tgd_diagnostic_check.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-018 ADR-026 ADR-039 ADR-043 ADR-046 ADR-047 | ADR-018 |
| ..\01_Motor_SSoT\tgd_diagnostico.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-110 | ADR-110 |
| ..\01_Motor_SSoT\tgd_dict_check.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-012 | ADR-010 |
| ..\01_Motor_SSoT\tgd_evolve.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-016 ADR-017 ADR-018 | ADR-016 |
| ..\01_Motor_SSoT\tgd_generate_estado.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-028 | ADR-028 |
| ..\01_Motor_SSoT\tgd_generate_project_docs.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-002 ADR-003 ADR-010 | ADR-002 |
| ..\01_Motor_SSoT\tgd_generate_views.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-001 ADR-010 ADR-012 ADR-014 ADR-015 PDR-005 | ADR-001 |
| ..\01_Motor_SSoT\tgd_graph.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-033 ADR-037 | ADR-033 |
| ..\01_Motor_SSoT\tgd_init.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-001 ADR-009 ADR-010 | ADR-001 |
| ..\01_Motor_SSoT\tgd_jev_api.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-012 ADR-021 | ADR-010 |
| ..\01_Motor_SSoT\tgd_manifest.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-002 ADR-010 ADR-015 | ADR-002 |
| ..\01_Motor_SSoT\tgd_memory.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-017 ADR-018 | ADR-017 |
| ..\01_Motor_SSoT\tgd_memory_compiler.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-017 ADR-018 | ADR-017 |
| ..\01_Motor_SSoT\tgd_microtest_f11.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| ..\01_Motor_SSoT\tgd_obs.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-033 ADR-037 ADR-038 | ADR-010 |
| ..\01_Motor_SSoT\tgd_orchestrator.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-015 ADR-046 ADR-048 ADR-051 | ADR-015 |
| ..\01_Motor_SSoT\tgd_package.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| ..\01_Motor_SSoT\tgd_pattern_arbiter.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-027 | ADR-027 |
| ..\01_Motor_SSoT\tgd_preflight.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 | ADR-010 |
| ..\01_Motor_SSoT\tgd_refuerzos.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-110 | ADR-110 |
| ..\01_Motor_SSoT\tgd_restore.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-038 | ADR-010 |
| ..\01_Motor_SSoT\tgd_sanitize.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-012 ADR-013 ADR-015 ADR-016 | ADR-010 |
| ..\01_Motor_SSoT\tgd_seed_data.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-000 ADR-001 ADR-010 | ADR-000 |
| ..\01_Motor_SSoT\tgd_tasks_check.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-039 | ADR-010 |
| ..\01_Motor_SSoT\tgd_telemetry.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-015 ADR-018 ADR-019 ADR-027 | ADR-015 |
| ..\01_Motor_SSoT\tgd_validate.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-017 ADR-018 | ADR-010 |
| ELEM-VEREDICTO-PAUSA | almacen_logico | Elemento veredicto con PAUSA | Nodo derivado: veredicto del juez con estado PAUSA (DFD-3) | ADR-100 |
| ENT-PROPIETARIO | humano | Propietario | Decididor humano final (voz y voto) | ADR-100 |
| PAUSA | almacen_logico | Átomo PAUSA | Nodo derivado: estado de pausa del juez (DFD-3) | ADR-101 |
| documento | almacen_logico | Átomo documento | Nodo derivado: átomo de composición de flujos (F02) | ADR-100 |
| movimiento | almacen_logico | Átomo movimiento | Nodo derivado: átomo de composición de flujos (F02) | ADR-101 |
| pieza | almacen_logico | Átomo pieza | Nodo derivado: átomo de composición de flujos (F02) | ADR-101 |
| tgd_activar_hijo.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-055 | ADR-055 |
| tgd_agente.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_amend.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-012 ADR-015 PDR-011 | ADR-010 |
| tgd_apply_change.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-001 ADR-006 ADR-010 | ADR-001 |
| tgd_audit.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-014 ADR-021 ADR-024 | ADR-014 |
| tgd_battery.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_battery_f10.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 | ADR-010 |
| tgd_battery_f11.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_battery_f11b.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-012 | ADR-010 |
| tgd_battery_f11c.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-011 ADR-012 PDR-009 | ADR-010 |
| tgd_battery_f11d.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_battery_f15.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-026 | ADR-026 |
| tgd_battery_f16.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-027 | ADR-027 |
| tgd_battery_f8.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-012 ADR-019 PDR-009 | ADR-012 |
| tgd_battery_f9.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-020 | ADR-010 |
| tgd_battery_parallel.py | almacen_logico | tgd_battery_parallel.py | runner paralelo H10 del hijo (bateria en procesos separados, snapshot compartido) |  |
| tgd_broker.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-011 ADR-012 ADR-015 | ADR-010 |
| tgd_checks_v2.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-004 ADR-010 ADR-012 ADR-013 ADR-015 | ADR-004 |
| tgd_common.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-001 ADR-003 ADR-010 ADR-012 ADR-015 | ADR-001 |
| tgd_connections_check.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-039 | ADR-010 |
| tgd_connections_index.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-039 | ADR-010 |
| tgd_contract_scan.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-003 ADR-010 | ADR-003 |
| tgd_diagnostic_check.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-018 ADR-026 ADR-039 ADR-043 ADR-046 ADR-047 | ADR-018 |
| tgd_diagnostico.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-110 | ADR-110 |
| tgd_dict_check.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-012 | ADR-010 |
| tgd_evolve.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-016 ADR-017 ADR-018 | ADR-016 |
| tgd_generate_estado.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-028 | ADR-028 |
| tgd_generate_project_docs.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-002 ADR-003 ADR-010 | ADR-002 |
| tgd_generate_views.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-001 ADR-010 ADR-012 ADR-014 ADR-015 PDR-005 | ADR-001 |
| tgd_graph.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-033 ADR-037 | ADR-033 |
| tgd_init.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-001 ADR-009 ADR-010 | ADR-001 |
| tgd_jev_api.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-012 ADR-021 | ADR-010 |
| tgd_manifest.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-002 ADR-010 ADR-015 | ADR-002 |
| tgd_memory.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-017 ADR-018 | ADR-017 |
| tgd_memory_compiler.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-017 ADR-018 | ADR-017 |
| tgd_microtest_f11.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_obs.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-033 ADR-037 ADR-038 | ADR-010 |
| tgd_orchestrator.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-015 ADR-046 ADR-048 ADR-051 | ADR-015 |
| tgd_package.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ninguna | ADR-010 |
| tgd_pattern_arbiter.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-027 | ADR-027 |
| tgd_preflight.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 | ADR-010 |
| tgd_refuerzos.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-110 | ADR-110 |
| tgd_restore.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-038 | ADR-010 |
| tgd_sanitize.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-012 ADR-013 ADR-015 ADR-016 | ADR-010 |
| tgd_seed_data.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-000 ADR-001 ADR-010 | ADR-000 |
| tgd_tasks_check.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-039 | ADR-010 |
| tgd_telemetry.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-015 ADR-018 ADR-019 ADR-027 | ADR-015 |
| tgd_validate.py | almacen_logico | Módulo del motor (contrato v1) | Nodo derivado (ADR-033): artefacto de código contratado (AST anclado por el scan, drift vigilado por P24.8); refs_nivel1: ADR-010 ADR-015 ADR-017 ADR-018 | ADR-010 |

## Deudas declaradas (PDR-007)

| Id | Hallazgo | Categoría | Motivo | Fecha | Plazo | Estado |
|---|---|---|---|---|---|---|
| DEUDA-V6-PANORAMA-01 | PANORAMA-01 | cobertura_verificacion | Cobertura crónica check↔patrón 0 % por diseño: los checks del motor no ejecutan los patrones de la bóveda (regla de bóveda); medido por el panorama retirado en F22-Q-V5. Requiere programa de telemetría dedicado para cerrarse. | 2026-11-11 | próximo ciclo de gobierno (P1) | declarada |
| DEUDA-V6-PANORAMA-02 | PANORAMA-02 | telemetria_patrones | 37/42 patrones de la bóveda sin telemetría jamás registrada: 'nunca usado' puede ser 'nunca visto'. Medido por el panorama retirado en F22-Q-V5; cerrar exige exposiciones reales o deprecación. | 2026-11-11 | próximo ciclo de gobierno (P1) | declarada |
| DEUDA-V6-PANORAMA-03 | PANORAMA-03 | divergencia_boveda_bd | Bóveda 30 patrones vs BD 42: divergencia medida por el panorama retirado en F22-Q-V5 (la bóveda de producción no contiene todos los patrones gobernados). Cerrar exige sincronización bóveda↔BD. | 2026-11-11 | próximo ciclo de gobierno (P1) | declarada |

## Diario de transacciones (event sourcing)

| # | Motivo | Cambios | Estado | Hash antes → después |
|---|---|---|---|---|
| 1 | Fundacion del hijo agnostico V3 (tgd_activar_hijo.py, ADR-055): esquema vivo completo, contratos AST, clave nacida en la maquina del adoptante, sin datos del taller de origen, con boveda de patrones | 47 | aplicado | `9e57855a89… → 62c01bb981…` |
| 2 | V3 refuerzos: sellado del baseline de huellas del motor (R1 auto-integridad, 47 archivos; ADR-1100) — re-sellado solo con MOTOR_CHANGE_AUTHORIZED (R5) | 1 | aplicado | `62c01bb981… → 62c01bb981…` |
| 3 | V3 ley de la instalación (tgd_activar_hijo.py v3): ADR-1100 (los 8 Refuerzos R1-R8) + ADR-1101 (capacidades carril B) + ADR-1102 (la ley se demuestra en vivo) + STACK_DECLARED + sellado R1 del baseline de huellas — la gobernanza nace DENTRO de la instalación, no como anexo | 5 | aplicado | `62c01bb981… → cda81b13f3…` |
| 4 | V8: ley del linaje de evolución citada por los módulos del nucleo V8 | 7 | aplicado | `cda81b13f3… → f41ab545c6…` |
| 5 | V3: decisiones citadas por los módulos del motor (ADR-055 del activador, ADR-110 de los refuerzos V3) — ancla de FK para la derivación del grafo (contract_sync) | 2 | aplicado | `f41ab545c6… → 0805575740…` |
| 6 | V3 fundación del hijo AGNÓSTICO: decisiones, procesos, almacenes, flujos y 2 bindings base | 14 | aplicado | `0805575740… → 2a8fb3aa10…` |
| 7 | V3 R2: ADR-055 + dictámenes V3 (D1/D2/D4) re-aplicados por la puerta — fuente: informes V3-F3/F5/P5D del Propietario | 4 | aplicado | `2a8fb3aa10… → 86a28a2d3e…` |
| 8 | V3: completar los 42 patrones del padre — 12 GOBERNANCA sin bóveda por la puerta con procedencia y battery_proof de los procedure | 1 | aplicado | `86a28a2d3e… → 490d66c5a9…` |
| 9 | V3: procedencia del motor (refs_nivel1 de contracts) sembrada antes del contract_sync | 32 | aplicado | `490d66c5a9… → 77378577ac…` |
| 10 | V3 anclaje agnóstico: 27 bindings + nodos + criterios + flujos + escritores + elementos PAUSA | 37 | aplicado | `77378577ac… → 4510c5e547…` |
| 11 | V3 X1 (ADR-033): elementos derivados registrados como entidades — nodos declarados para H06/H07 | 1 | aplicado | `4510c5e547… → ce4403ed27…` |
| 12 | V3 remate final: F05/F11/A01/A03/H07 — textos exigidos por los checks y aristas de huérfanos | 5 | aplicado | `ce4403ed27… → 13b273c885…` |
| 13 | V3 cierre H07: decisiones V3 (ADR-102..106) ancladas al grafo con aristas deriva | 1 | aplicado | `13b273c885… → a78acd3bb3…` |
| 14 | V3: contract_sync — re-ancla los 39 contratos AST y re-deriva las aristas usa (OBS-2) | 1 | aplicado | `a78acd3bb3… → 17519e731c…` |
| 15 | V6 · MEDICIONES HONESTAS del observador retirado (F22-Q-V6), registradas como deudas por la puerta (PDR-007): el panorama se retira del core; su visión queda como deudas declaradas, no como código firmado. El observador no forma parte del core que observa. | 1 | aplicado | `17519e731c… → d94e9a223e…` |
| 16 | prueba V3: spec legal de alta sobre cerrado (R8 se cumple leyendo MANUAL_AGENTE.md) | 1 | aplicado | `d94e9a223e… → 565e27a9e8…` |
| 17 | V3 cierre H07: nodos de la ley y átomos cuelgan de sus decisiones (no-huérfanos; blast radius visible) | 1 | aplicado | `565e27a9e8… → a53f14a9d5…` |
| 18 | F22-Q-V8.5 · regenerar el manifiesto del hijo en su propia puerta | 2 | aplicado | `a53f14a9d5… → e04f33ba5e…` |
| 19 | F22-Q-V8.5 · HIJO-VERIFIED con ruta relativa en la puerta del hijo | 2 | aplicado | `e04f33ba5e… → bcd55d8a83…` |
| 20 | F16 arbiter: drift de módulo en PAT-FORM-CHAIN-001 — marcado requiere_revalidacion=1 (hash citado 811edf1a3824… ≠ vivo 967eb914492c…) | 2 | aplicado | `bcd55d8a83… → 39ce66fcc8…` |
| 21 | F16 arbiter: drift de módulo en PAT-FORM-DECRET-004 — marcado requiere_revalidacion=1 (hash citado 811edf1a3824… ≠ vivo 967eb914492c…) | 2 | aplicado | `39ce66fcc8… → 9ac59675b8…` |
| 22 | F16 arbiter: drift de módulo en PAT-FORM-EXPECTHASH-003 — marcado requiere_revalidacion=1 (hash citado 811edf1a3824… ≠ vivo 967eb914492c…) | 2 | aplicado | `9ac59675b8… → b80eefbcde…` |
| 23 | F16 arbiter: drift de módulo en PAT-FORM-ABORT-002 — marcado requiere_revalidacion=1 (hash citado 811edf1a3824… ≠ vivo 967eb914492c…) | 2 | aplicado | `b80eefbcde… → a6ec8b8fdd…` |
| 24 | F16 arbiter: revalidación de PAT-FORM-CHAIN-001 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `a6ec8b8fdd… → fe6ec6b8b9…` |
| 25 | F16 arbiter: revalidación de PAT-FORM-DECRET-004 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `fe6ec6b8b9… → caf2a5c42e…` |
| 26 | F16 arbiter: revalidación de PAT-FORM-EXPECTHASH-003 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `caf2a5c42e… → b2c0ffedca…` |
| 27 | F16 arbiter: revalidación de PAT-FORM-ABORT-002 — forma re-extraída del código vivo, hash re-anclado, requiere_revalidacion=0 | 2 | aplicado | `b2c0ffedca… → 04f019191e…` |
| 28 | F22-Q-V50 · H10: declarar tgd_battery_parallel.py como entidad del grafo (H06) en el hijo vivo | 1 | aplicado | `04f019191e… → f4195931dd…` |
| 29 | F22-Q-V50 · H10: registrar V4_INSTALACION del hijo vivo (zip firmado; GSH f4195931) | 1 | aplicado | `f4195931dd… → f4195931dd…` |
| 30 | F22-Q-V51 · H10-B: sembrar los 3 patrones genericos que la bateria del hijo espera y re-anclar el check 47 (ruta de copia) | 2 | aplicado | `f4195931dd… → 7572b40024…` |
| 31 | F22-Q-V51 · P26: el writer del test del hijo es GOB1 (proceso del hijo), no P1 (padre); contract_sync del arnes | 2 | aplicado | `7572b40024… → 93c1da246c…` |
| 32 | F22-Q-V51 · P24/P12/F16: el arnes del hijo llama tgd_manifest.py sin --publicar (10 llamadas); se agrega el flag y se re-ancla el contrato | 2 | aplicado | `93c1da246c… → fd5382835c…` |
| 33 | F22-Q-V51 · P23.12: el fixture del test declara battery_proof (log real del hijo) para la spec de ciclo telemetrizado; re-ancla f10 | 2 | aplicado | `fd5382835c… → 6485190fc6…` |
| 34 | F22-Q-V51 · P24.9: la consulta del generador usa LIKE por el separador nativo; re-ancla f9 | 2 | aplicado | `6485190fc6… → 657da10ec8…` |
| 35 | F22-Q-V51 · P24.9/P27.11/P31: fixtures y aserciones del arnes del hijo (LIKE nativo, key mock JEV, deteccion de drift) | 2 | aplicado | `657da10ec8… → f33f317d33…` |
| 36 | F22-Q-V51 · P24.8/P26.2/P26.9/P26.10: mutacion AST, check de derogacion, sha256 portatil y claves del snapshot | 2 | aplicado | `f33f317d33… → 742ca1bf7f…` |
| 37 | F22-Q-V51 · P26.2/P26.10: fixture battery_proof para la derogacion y sha real del archivo en el snapshot | 2 | aplicado | `742ca1bf7f… → 4bc5d02fd0…` |
| 38 | F22-Q-V51 · 229.4: re-fundar el origen de los 3 patrones genericos en evidencia del hijo; pattern_upsert preserva success_count | 2 | aplicado | `4bc5d02fd0… → 931d5e5cb1…` |
| 39 | F22-Q-V51 · H11: cache de familia f15/f16 una vez por snapshot en el runner del hijo + default workers 4 | 2 | aplicado | `931d5e5cb1… → a516ceb3c4…` |
| 40 | F22-Q-V51 · H11-B: _FAMILIA_CACHE en tgd_battery del hijo para que el runner comparta la familia f16 una vez por snapshot | 2 | aplicado | `a516ceb3c4… → 46191dcfe9…` |

Contadores al render: changesets **40** · defect_log **1643** · views **32** · changeset_outcome **25** (recalculados en tiempo real; las corridas de aceptación posteriores añaden filas al diario del juez, que está fuera del hash de estado).

