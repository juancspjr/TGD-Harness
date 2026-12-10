# TGD — Taller de Arquitectura Gobernada por Documentos (3.0)

> README dinámico: lo regenera P9 (Generador de README) desde el SSoT tras cada cambio estructural (PDR-005). No se escribe a mano ni envejece.
>
> GLOBAL_STATE_HASH: `46191dcfe9e7eddb8d20ace5a9ffc0cca0b4926fb077cea9327d733b26460622`

El taller se gobierna por una fuente única de verdad relacional (`tgd_core.db`, ADR-010). La tríada documental, el README y los diagramas son vistas regeneradas por script; la coherencia no se declara, se calcula.

## Estado del sistema

- Decisiones Nivel 1: **52** (38 ADRs · 14 PDRs)
- Criterios verificables con código estable: **4**
- Procesos en el DFD: **10** · Almacenes D1–D9: **8**
- Flujos activos (rutas): **12** · Átomos del diccionario: **5**
- Contratos de código vigentes: **48** (generados por AST)

## El motor (scripts con contrato, F09)

| Script | Símbolos | Conexiones | Autoriza (Nivel 1) |
|---|---|---|---|
| `tgd_activar_hijo.py` | 1 | 6 | ADR-055 |
| `tgd_agente.py` | 14 | 3 | — |
| `tgd_amend.py` | 32 | 6 | ADR-010 ADR-012 ADR-015 PDR-011 |
| `tgd_apply_change.py` | 25 | 2 | ADR-001 ADR-006 ADR-010 |
| `tgd_audit.py` | 10 | 2 | ADR-014 ADR-021 ADR-024 |
| `tgd_battery.py` | 30 | 8 | — |
| `tgd_battery_f10.py` | 9 | 3 | ADR-010 |
| `tgd_battery_f11.py` | 24 | 2 | — |
| `tgd_battery_f11b.py` | 15 | 2 | ADR-010 ADR-012 |
| `tgd_battery_f11c.py` | 23 | 5 | ADR-010 ADR-011 ADR-012 PDR-009 |
| `tgd_battery_f11d.py` | 19 | 2 | — |
| `tgd_battery_f15.py` | 7 | 2 | ADR-026 |
| `tgd_battery_f16.py` | 13 | 0 | ADR-027 |
| `tgd_battery_f8.py` | 17 | 2 | ADR-012 ADR-019 PDR-009 |
| `tgd_battery_f9.py` | 5 | 2 | ADR-010 ADR-020 |
| `tgd_battery_parallel.py` | 5 | 1 | — |
| `tgd_broker.py` | 19 | 1 | ADR-010 ADR-011 ADR-012 ADR-015 |
| `tgd_checks_v2.py` | 22 | 4 | ADR-004 ADR-010 ADR-012 ADR-013 ADR-015 |
| `tgd_common.py` | 30 | 0 | ADR-001 ADR-003 ADR-010 ADR-012 ADR-015 |
| `tgd_connections_check.py` | 2 | 1 | ADR-010 ADR-015 ADR-039 |
| `tgd_connections_index.py` | 4 | 1 | ADR-010 ADR-015 ADR-039 |
| `tgd_contract_scan.py` | 7 | 2 | ADR-003 ADR-010 |
| `tgd_diagnostic_check.py` | 14 | 3 | ADR-018 ADR-026 ADR-039 ADR-043 ADR-046 ADR-047 |
| `tgd_diagnostico.py` | 9 | 1 | ADR-110 |
| `tgd_dict_check.py` | 3 | 1 | ADR-010 ADR-012 |
| `tgd_evolve.py` | 5 | 1 | ADR-016 ADR-017 ADR-018 |
| `tgd_generate_estado.py` | 12 | 1 | ADR-028 |
| `tgd_generate_project_docs.py` | 14 | 1 | ADR-002 ADR-003 ADR-010 |
| `tgd_generate_views.py` | 18 | 1 | ADR-001 ADR-010 ADR-012 ADR-014 ADR-015 PDR-005 |
| `tgd_graph.py` | 9 | 1 | ADR-033 ADR-037 |
| `tgd_init.py` | 1 | 2 | ADR-001 ADR-009 ADR-010 |
| `tgd_jev_api.py` | 12 | 1 | ADR-010 ADR-012 ADR-021 |
| `tgd_manifest.py` | 5 | 4 | ADR-002 ADR-010 ADR-015 |
| `tgd_memory.py` | 11 | 2 | ADR-017 ADR-018 |
| `tgd_memory_compiler.py` | 5 | 2 | ADR-017 ADR-018 |
| `tgd_microtest_f11.py` | 5 | 0 | — |
| `tgd_obs.py` | 3 | 2 | ADR-010 ADR-015 ADR-033 ADR-037 ADR-038 |
| `tgd_orchestrator.py` | 9 | 0 | ADR-015 ADR-046 ADR-048 ADR-051 |
| `tgd_package.py` | 5 | 3 | — |
| `tgd_pattern_arbiter.py` | 24 | 4 | ADR-027 |
| `tgd_preflight.py` | 23 | 5 | ADR-010 |
| `tgd_refuerzos.py` | 17 | 1 | ADR-110 |
| `tgd_restore.py` | 5 | 1 | ADR-010 ADR-015 ADR-038 |
| `tgd_sanitize.py` | 4 | 1 | ADR-010 ADR-012 ADR-013 ADR-015 ADR-016 |
| `tgd_seed_data.py` | 0 | 0 | ADR-000 ADR-001 ADR-010 |
| `tgd_tasks_check.py` | 1 | 1 | ADR-010 ADR-015 ADR-039 |
| `tgd_telemetry.py` | 22 | 3 | ADR-015 ADR-018 ADR-019 ADR-027 |
| `tgd_validate.py` | 32 | 8 | ADR-010 ADR-015 ADR-017 ADR-018 |

## Cómo se opera

```bash
python3 tgd_init.py            # (una sola vez) siembra el estado original
python3 tgd_validate.py        # auditoría: 18 hallazgos + 5 filtros DFD + H01-H08 + NEW-01/NEW-02
python3 tgd_dict_check.py      # diccionario contra figuras y átomos
python3 tgd_apply_change.py --demo-rollback   # prueba adversarial de atomicidad
python3 tgd_amend.py <spec.json>              # enmienda tipada: LA puerta de cambio
python3 tgd_contract_scan.py --verificar      # contract-first: caza CONTRACT_DRIFT
python3 tgd_generate_views.py  # regenera la tríada, mermaid, doc de la DB y este README
python3 tgd_generate_project_docs.py --decision <ID> \
                                    [--slug SLUG] [--specs DIR] [--evidencia DIR]  # expediente de proyecto desde el SSoT
python3 tgd_manifest.py        # publica y FIRMA STATE_MANIFEST.json (HMAC, ADR-015)
python3 tgd_package.py         # pruebas activas + manifiesto del paquete + zip de auditoría
```

## Límites y alcance (ADR-014)

El taller es una base de gobierno documental — SSoT, validación determinista y evidencia verificable, reutilizable para cualquier proyecto de software — y su alcance termina ahí. Lo que NO es (criptografía real con gestión de claves, runtime vivo de tests, gestor de infraestructura, árbitro de semántica, fortaleza frente al dueño del sistema de archivos) está declarado en el propio SSoT:

Límites y raíz de confianza del motor. — decisión del motor TGD heredada (referenciada por los contratos AST de los módulos).

## Dónde está la verdad

- **Verdad:** `02_Base_Datos/tgd_core.db` (tablas gobernadas; ver `03_Documentacion_Vistas/TGD_07_SSoT_DB.md`).
- **Vistas:** `03_Documentacion_Vistas/` (TGD_01 ADRs, TGD_02 PDRs, TGD_03 DFDs + `mermaid/`, TGD_07 doc de la base).
- **Ancla del paquete:** `02_Base_Datos/STATE_MANIFEST.json`, firmado con HMAC-SHA256 (ADR-015).
- **Lectura de agentes:** únicamente por Truth-MCP (ADR-011).

