# CARGA_IDEAS · manual de carga del SSoT

Generado: `2026-11-27T03:36:33.662341+00:00`

## Principio

Toda escritura pasa por la puerta tipada. El registro vigente se deriva de `tgd_amend.OPERACIONES`; no hay SQL directo ni operaciones inventadas.

## Operaciones vigentes (34)

| Operación | Propósito |
|---|---|
| `absorcion_abrir` | F16 (ADR-027 §7): ABRE la absorción de un legacy — cada patrón heredado |
| `absorcion_cerrar` | F16 (ADR-027 §7): CIERRA la absorción — fail-closed: abierta; ≥3 ops |
| `bindings_upsert` | Fase 7.5 (ADR-017, Oleada C): siembra o re-ancla un binding de dominio. |
| `capability_declare` | Fase 7.5 (NEW-J, Oleada D — ADR-011/ADR-013 aplicados): declara una |
| `capability_retire` | Fase 9 (A9-D08, ADR-020 §4): retiro gobernado de una capacidad |
| `capability_upsert` | C2 (ADR-074): siembra el registro de capacidades desde el archivo de datos |
| `capability_ventana` | #101: fija la ventana (y opcionalmente el gsh_prueba) de una capacidad |
| `contract_sync` | Re-ancla los contratos AST dentro de la transacción (P3). |
| `criteria_insert` | Registra criterios verificables (código estable único, ADR-006). Con |
| `debt_insert` | Registra una deuda declarada (PDR-007): id, hallazgo, motivo, estado. |
| `debt_update` | Operación tipada del registro cerrado. |
| `decision_retire` | Retira una decisi?n accepted sin reescribir su contenido. |
| `decision_upsert` | Decisi?n inmutable: mismo id + mismo contenido = no-op; cambio = ID nuevo. |
| `delivery_insert` | Operación tipada del registro cerrado. |
| `delivery_update` | #105 · registra el ZIP real: sha recalculado y GSH de su manifiesto. |
| `dependency_add` | Operación tipada del registro cerrado. |
| `dependency_deprecate` | El grafo no borra aristas: decaen con motivo (event sourcing, ADR-010). |
| `element_insert` | Operación tipada del registro cerrado. |
| `entity_upsert` | Operación tipada del registro cerrado. |
| `exception_upsert` | Registra una excepci?n tipada y firmada; nunca reescribe una existente. |
| `flow_add` | Alta de flujo nuevo: entra en diccionario Y figura, misma ruta (TGD_03 §10). |
| `flow_route_add` | Añade una RUTA extra a un flujo existente (remediación H05: el nivel de |
| `flow_set` | Versiona un flujo: depreca las versiones activas previas (flujos Y etiquetas |
| `label_deprecate` | Depreca filas de figure_labels (o flows) que cumplen la condición exacta |
| `literal_insert` | Operación tipada del registro cerrado. |
| `meta_set` | Fase 12 (A11-H02): la puerta interna verifica lo mismo que la pared — |
| `pattern_upsert` | Fase 7.5 (ADR-018) EXTENDIDA por F16 (ADR-027 §1): alta/actualización |
| `pattern_usage_log` | Inserta UNA fila de uso por (patrón, changeset) con validación |
| `process_insert` | Alta de proceso; con 'suffix' (+id) amplía la descripción de uno |
| `store_amend` | Operación tipada del registro cerrado. |
| `store_insert` | Operación tipada del registro cerrado. |
| `store_record_upsert` | Operación tipada del registro cerrado. |
| `store_writer_declare` | Declara los escritores completos de un almacén (remediación H08/ADR-013): |
| `task_upsert` | F22-L (ADR-039): registra o transiciona tareas de gobernanza. La lista |

## Procedimiento

1. Derivar el estado: `python -B 01_Motor_SSoT/tgd_ciclo.py --derivar`.
2. Redactar una spec con `expect_hash` del padre.
3. Probar en sandbox² antes de aplicar.
4. Ejecutar preflight y amend.
5. Regenerar vistas, manifiesto y mapa.
6. Validar dos veces y sellar checkpoint.

## Comandos ejecutables

```powershell
python -B -c "import sys;sys.path.insert(0,'01_Motor_SSoT');import tgd_amend as A;print(sorted(A.OPERACIONES))"
python -B 01_Motor_SSoT/tgd_preflight.py --help
```
