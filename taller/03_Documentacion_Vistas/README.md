# TGD — Taller de Arquitectura Gobernada por Documentos (3.0)

> README dinámico: lo regenera P9 (Generador de README) desde el SSoT tras cada cambio estructural (PDR-005). No se escribe a mano ni envejece.
>
> GLOBAL_STATE_HASH: `2fbb233be4aed237b50631dfa1d9148840bb630879a9e45c3c21e2ca5d2b7b0b`

El taller se gobierna por una fuente única de verdad relacional (`tgd_core.db`, ADR-010). La tríada documental, el README y los diagramas son vistas regeneradas por script; la coherencia no se declara, se calcula.

## Estado del sistema

- Decisiones Nivel 1: **573** (299 ADRs · 273 PDRs)
- Criterios verificables con código estable: **319**
- Procesos en el DFD: **40** · Almacenes D1–D9: **29**
- Flujos activos (rutas): **100** · Átomos del diccionario: **169**
- Contratos de código vigentes: **148** (generados por AST)

## El motor (scripts con contrato, F09)

| Script | Símbolos | Conexiones | Autoriza (Nivel 1) |
|---|---|---|---|
| `tgd_adapters_gate.py` | 4 | 0 | — |
| `tgd_amend.py` | 10 | 9 | ADR-010 ADR-012 ADR-015 PDR-011 |
| `tgd_amend_ops.py` | 37 | 8 | — |
| `tgd_anchor.py` | 8 | 1 | ADR-014 |
| `tgd_apply_change.py` | 25 | 2 | ADR-001 ADR-006 ADR-010 |
| `tgd_audit.py` | 12 | 3 | ADR-014 ADR-021 ADR-024 |
| `tgd_battery.py` | 37 | 8 | ADR-015 ADR-016 ADR-051 |
| `tgd_battery_f10.py` | 13 | 3 | ADR-010 |
| `tgd_battery_f11.py` | 24 | 2 | ADR-010 ADR-012 PDR-009 |
| `tgd_battery_f11b.py` | 18 | 2 | ADR-010 ADR-012 |
| `tgd_battery_f11c.py` | 24 | 5 | ADR-010 ADR-011 ADR-012 PDR-009 |
| `tgd_battery_f11d.py` | 41 | 3 | ADR-012 ADR-027 PDR-009 |
| `tgd_battery_f15.py` | 12 | 2 | ADR-026 |
| `tgd_battery_f16.py` | 16 | 0 | ADR-027 |
| `tgd_battery_f8.py` | 20 | 2 | ADR-012 ADR-019 PDR-009 |
| `tgd_battery_f9.py` | 6 | 2 | ADR-010 ADR-020 |
| `tgd_battery_parallel.py` | 4 | 1 | — |
| `tgd_broker.py` | 19 | 2 | ADR-010 ADR-011 ADR-012 ADR-015 |
| `tgd_cache.py` | 9 | 3 | — |
| `tgd_canon.py` | 1 | 0 | — |
| `tgd_capability_check.py` | 10 | 5 | ADR-074 |
| `tgd_capability_registry.py` | 7 | 1 | ADR-074 |
| `tgd_check_54.py` | 11 | 2 | ADR-027 ADR-042 ADR-053 ADR-068 ADR-069 |
| `tgd_checkpoint_anchors.py` | 4 | 2 | — |
| `tgd_checkpoint_integration.py` | 3 | 1 | — |
| `tgd_checkpoint_legacy.py` | 10 | 2 | — |
| `tgd_checkpoints.py` | 73 | 1 | ADR-015 ADR-024 ADR-124 |
| `tgd_checks_v2.py` | 24 | 7 | ADR-004 ADR-010 ADR-012 ADR-013 ADR-015 |
| `tgd_ciclo.py` | 34 | 8 | ADR-125 |
| `tgd_ciclo_runner.py` | 30 | 1 | — |
| `tgd_cierre.py` | 4 | 0 | — |
| `tgd_cobertura.py` | 5 | 1 | — |
| `tgd_common.py` | 34 | 0 | ADR-001 ADR-003 ADR-010 ADR-012 ADR-015 |
| `tgd_connections_check.py` | 2 | 1 | ADR-010 ADR-015 ADR-039 |
| `tgd_connections_index.py` | 4 | 1 | ADR-010 ADR-015 ADR-039 |
| `tgd_context_judge.py` | 3 | 1 | ADR-051 PDR-002 PDR-009 |
| `tgd_contract_scan.py` | 14 | 5 | ADR-003 ADR-010 |
| `tgd_dataset_health.py` | 12 | 1 | — |
| `tgd_debt_governance.py` | 6 | 1 | ADR-015 ADR-050 |
| `tgd_delivery.py` | 3 | 1 | ADR-050 |
| `tgd_deps.py` | 3 | 1 | ADR-031 ADR-033 ADR-037 |
| `tgd_diagnostic_check.py` | 27 | 8 | ADR-018 ADR-026 ADR-039 ADR-043 ADR-046 ADR-047 |
| `tgd_diagram_gate.py` | 5 | 0 | — |
| `tgd_dict_check.py` | 3 | 1 | ADR-010 ADR-012 |
| `tgd_doc_status.py` | 1 | 1 | — |
| `tgd_encoding_check.py` | 2 | 1 | — |
| `tgd_epistemic_status.py` | 3 | 2 | — |
| `tgd_estado.py` | 19 | 3 | — |
| `tgd_evolve.py` | 9 | 2 | ADR-016 ADR-017 ADR-018 |
| `tgd_exceptions.py` | 13 | 1 | — |
| `tgd_faro.py` | 11 | 7 | ADR-142 ADR-143 ADR-144 |
| `tgd_gate_classification.py` | 8 | 2 | — |
| `tgd_gate_double.py` | 4 | 0 | — |
| `tgd_generate_estado.py` | 12 | 1 | ADR-028 |
| `tgd_generate_project_docs.py` | 14 | 1 | ADR-002 ADR-003 ADR-010 |
| `tgd_generate_views.py` | 18 | 1 | ADR-001 ADR-010 ADR-012 ADR-014 ADR-015 PDR-005 |
| `tgd_go_extract.py` | 3 | 1 | ADR-071 |
| `tgd_graph.py` | 18 | 2 | ADR-033 ADR-037 |
| `tgd_init.py` | 1 | 2 | ADR-001 ADR-009 ADR-010 |
| `tgd_instrument_check.py` | 5 | 0 | ADR-007 ADR-023 PDR-011 |
| `tgd_instrument_write.py` | 8 | 8 | ADR-007 ADR-023 ADR-031 |
| `tgd_jev_api.py` | 16 | 2 | ADR-010 ADR-012 ADR-021 |
| `tgd_jev_auto.py` | 2 | 2 | — |
| `tgd_jev_gate.py` | 10 | 1 | — |
| `tgd_js_extract.py` | 3 | 1 | ADR-071 |
| `tgd_json_out.py` | 5 | 0 | ADR-077 |
| `tgd_logref.py` | 2 | 0 | ADR-143 |
| `tgd_manifest.py` | 10 | 7 | ADR-002 ADR-010 ADR-015 |
| `tgd_memory.py` | 11 | 3 | ADR-017 ADR-018 |
| `tgd_memory_compiler.py` | 5 | 2 | ADR-017 ADR-018 |
| `tgd_merkle.py` | 11 | 1 | — |
| `tgd_microtest_f11.py` | 6 | 0 | ADR-012 ADR-019 |
| `tgd_n6.py` | 5 | 1 | ADR-027 |
| `tgd_obs.py` | 4 | 2 | ADR-010 ADR-015 ADR-033 ADR-037 ADR-038 |
| `tgd_orchestrator.py` | 9 | 1 | ADR-015 ADR-046 ADR-048 ADR-051 |
| `tgd_package.py` | 6 | 5 | ADR-014 ADR-015 ADR-016 |
| `tgd_panel_check.py` | 2 | 1 | ADR-133 ADR-134 |
| `tgd_pattern_arbiter.py` | 29 | 7 | ADR-027 |
| `tgd_persistence_adapter.py` | 3 | 0 | ADR-011 ADR-053 PDR-008 |
| `tgd_preflight.py` | 23 | 8 | ADR-010 |
| `tgd_proceso.py` | 5 | 5 | — |
| `tgd_restore.py` | 5 | 2 | ADR-010 ADR-015 ADR-038 |
| `tgd_roles.py` | 7 | 0 | ADR-021 ADR-051 PDR-002 |
| `tgd_rust_extract.py` | 4 | 1 | ADR-071 |
| `tgd_sanitize.py` | 5 | 2 | ADR-010 ADR-012 ADR-013 ADR-015 ADR-016 |
| `tgd_schema_compat.py` | 1 | 1 | ADR-045 |
| `tgd_seed_data.py` | 0 | 0 | ADR-000 ADR-001 ADR-010 |
| `tgd_spec_gob.py` | 8 | 3 | ADR-078 |
| `tgd_startup_stabilizer.py` | 4 | 0 | — |
| `tgd_sustrato_adapter.py` | 1 | 0 | ADR-011 ADR-053 PDR-008 |
| `tgd_taller_write_gate.py` | 3 | 1 | — |
| `tgd_tasks_check.py` | 1 | 1 | ADR-010 ADR-015 ADR-039 |
| `tgd_telemetry.py` | 24 | 4 | ADR-015 ADR-018 ADR-019 ADR-027 |
| `tgd_testsel.py` | 6 | 2 | ADR-016 ADR-026 PDR-003 |
| `tgd_trabajo.py` | 1 | 0 | ADR-128 |
| `tgd_validate.py` | 32 | 10 | ADR-006 |
| `tgd_verif_reg.py` | 15 | 0 | ADR-112 |
| `adapters.mjs` | 57 | 2 | — |
| `backup.mjs` | 61 | 2 | — |
| `catalog.mjs` | 129 | 2 | — |
| `db.mjs` | 41 | 1 | — |
| `files.mjs` | 40 | 2 | — |
| `harness.mjs` | 84 | 2 | — |
| `hierarchy.mjs` | 14 | 4 | — |
| `intake.mjs` | 80 | 1 | — |
| `interpretations.mjs` | 71 | 2 | — |
| `invocations.mjs` | 32 | 2 | — |
| `needs_state.mjs` | 44 | 2 | — |
| `registry.mjs` | 63 | 4 | — |
| `server.mjs` | 207 | 13 | — |
| `session.mjs` | 216 | 6 | — |
| `text.mjs` | 7 | 1 | — |
| `zip.mjs` | 54 | 1 | — |
| `start.mjs` | 21 | 2 | — |
| `audit_measure.mjs` | 15 | 1 | — |
| `check.mjs` | 58 | 6 | — |
| `encoding_scan.mjs` | 14 | 1 | — |
| `harness_measure.mjs` | 7 | 2 | — |
| `harness_negative.mjs` | 12 | 2 | — |
| `hierarchy_negative.mjs` | 12 | 2 | — |
| `intake_measure.mjs` | 13 | 2 | — |
| `interpretations.mjs` | 31 | 1 | — |
| `measure_cwv.mjs` | 66 | 1 | — |
| `needs_measure.mjs` | 18 | 1 | — |
| `registry_measure.mjs` | 9 | 2 | — |
| `style_audit.mjs` | 24 | 1 | — |
| `upload_negative.mjs` | 23 | 1 | — |
| `api.mjs` | 30 | 1 | — |
| `app.mjs` | 52 | 16 | — |
| `diagram.mjs` | 79 | 1 | — |
| `glossary.mjs` | 60 | 2 | — |
| `graph.mjs` | 134 | 1 | — |
| `guides.mjs` | 16 | 1 | — |
| `help.mjs` | 71 | 1 | — |
| `hierarchy.mjs` | 80 | 1 | — |
| `onboarding.mjs` | 38 | 1 | — |
| `perf.mjs` | 3 | 1 | — |
| `server.mjs` | 15 | 1 | — |
| `timeline.mjs` | 25 | 2 | — |
| `ui.mjs` | 51 | 2 | — |
| `atlas.mjs` | 66 | 4 | — |
| `audit.mjs` | 121 | 5 | — |
| `flow.mjs` | 170 | 4 | — |
| `harness.mjs` | 45 | 3 | — |
| `intake.mjs` | 50 | 3 | — |
| `motor.mjs` | 26 | 3 | — |
| `registry.mjs` | 51 | 3 | — |
| `session.mjs` | 363 | 4 | — |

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
python3 tgd_manifest.py --publicar  # publica y FIRMA STATE_MANIFEST.json (HMAC, ADR-015); --verificar comprueba sin escribir
python3 tgd_package.py         # pruebas activas + manifiesto del paquete + zip de auditoría
```

## Límites y alcance (ADR-014)

El taller es una base de gobierno documental — SSoT, validación determinista y evidencia verificable, reutilizable para cualquier proyecto de software — y su alcance termina ahí. Lo que NO es (criptografía real con gestión de claves, runtime vivo de tests, gestor de infraestructura, árbitro de semántica, fortaleza frente al dueño del sistema de archivos) está declarado en el propio SSoT:

Este taller es una base de gobierno documental: fuente única de verdad relacional (SSoT), motor de validación determinista y evidencia verificable, reutilizable para cualquier proyecto de software. Su alcance termina ahí, y estos límites se declaran para que ningún lector confunda declaración con capacidad (SCOPE_LIMITS_DECLARED). (1) No implementa criptografía real: la firma del manifiesto y el token de sesión usan HMAC-SHA256 con una clave simétrica embebida en el código del motor (ADR-015); no hay gestión de claves, rotación ni firmas asimétricas operativas — Merkle, Ed25519 y el anclaje RFC 3161 siguen siendo prosa declarada (DEUDA-H15). La firma ancla el paquete entregado entre publicación y auditoría; no autentica identidades. (2) No ejecuta tests en un runtime vivo: los cotejos son estructurales y deterministas sobre el SSoT (esquema, grafo, diccionario, hashes, cadenas de transacciones); no corre código de producto, no orquesta agentes reales, y el doble de referencia del gate (PDR-009) es diseño, no implementación. (3) No es un gestor de infraestructura: no despliega, no gestiona entornos N0–N3, secretos, red ni integración continua; el mapa de despliegue es documento, no ejecutor. (4) No arbitra semántica: valida forma, matemática y trazas; no juzga si una decisión es buena ni si un contenido dice la verdad sobre el mundo. (5) No resiste al dueño del sistema de archivos: quien controla el entorno completo puede reescribir el motor y re-firmar; el sistema garantiza que todo cambio deja rastro verificable, no que ningún cambio sea posible (la frontera exacta está en ADR-015). Toda capacidad fuera de este alcance entra por enmienda que lo amplíe de forma explícita (SCOPE_CREEP). (5b) SIN-IDENTIDAD-DE-OPERADOR (nombrado en fase 5, ataque A7 del Auditor 5): el motor no distingue un operador legítimo de un atacante — la clave de firma viaja dentro del perímetro que defiende y las puertas legítimas (changespec + amend + views + manifest) fabrican un paquete VERDE completo con contenido arbitrario; cerrarlo exige criptografía asimétrica o gestión de claves externa al paquete, fuera del alcance stdlib del taller (DEUDA-SIN-IDENTIDAD-DE-OPERADOR, junto a DEUDA-H15). Mitigación operativa (endurecida en fase 6 tras el vector NEW-C del Auditor 6): el propietario verifica los TRES valores del canal externo — hash de estado, firma HMAC del manifiesto y sha256 del zip —; verificar SOLO el hash de estado es insuficiente: NEW-C demostró que la falsificación de documentación publicada no toca estado gobernado y deja el hash de estado idéntico byte a byte (la firma del manifiesto y el hash del zip sí detectan esa clase). (5c) DIARIO-RESIDUAL (declarado en fase 5): el ancla de prefijo del diario del juez protege las filas hasta hasta_id; las filas añadidas tras la publicación viven sin ancla hasta la próxima (DEUDA-H16). (5f) CACHES-DEL-MODELO (nombrado en fase 9, hallazgo A9-D06 del Auditor 9): las cachés C1/C2/C3 (ADR-007) son almacenes del MODELO del taller (el proceso con agentes P4.1/P4.2), no características del motor: el Buscador reprocesa la bóveda en cada consulta por diseño (determinismo y simplicidad); ninguna promesa de caché de consultas aplica al motor ejecutable. Implementar una caché C2 real con invalidación por GSH queda como posibilidad futura: es feature, no reparación. (6) Sin cuotas de diario: defect_log crece 30 filas por corrida sin compactación ni timeouts — compactar destruiría evidencia; revisar al superar ~10⁴ filas (DEUDA-SIN-CUOTAS). (7) SUPERFICIE-ANCLADA-EXTENDIDA (enmienda fase 6, cierra NEW-C y NEW-D del Auditor 6): la superficie bajo firma se extiende al registro de publicaciones (la tabla views es el diario de vistas: H01 exige la BIYECCIÓN exacta entre lo publicado, lo regenerable por el motor y los archivos en disco, de cualquier extensión — VIEW_PUBLICATION_BIJECTION) y al pliego del auditor (00_Instrucciones_Auditor/ viaja bajo el ancla de evidencia: reescribir el README_AUDITOR o el MANIFEST.json del paquete sin re-firmar es ROJO — cierra NEW-D, el paquete ya no puede reprogramar al siguiente juez). La amnistía de contadores de TGD_07 queda acotada aritméticamente (AMNISTIA_ARITMETICA): changesets y views EXACTOS entre disco y regeneración, defect_log igual al prefijo anclado — congelar contadores a valores falsos es ROJO incluso tras re-firmar por la puerta legítima, porque el manifiesto se niega a firmar vistas rancias (PROTOCOLO_PUBLICACION). Residuales que quedan abiertos CON NOMBRE: ⑤b no se reduce (una firma hand-craft con la clave extraída sigue fabricando VERDEs completos — frontera de atribución, no de integridad), ⑤c/DEUDA-H16 siguen (apéndice del diario sin ancla hasta la próxima publicación) y la evidencia viva de la fase en curso (tgd_logs_v6_fix) sigue siendo la zona de falsificación barata declarada (DEUDA-H18).

ENMIENDA DE FASE 12 (Diseñador 12, T-01, changeset #155 del plan) — tres declaraciones de límite y protocolo. (d) PROTOCOLO DE PUBLICACIÓN (enmienda al protocolo declarado por ADR-015): EVID_VIVAS excluye también por NOMBRE de archivo, además de por componente de directorio. Antes de esta enmienda, las entradas por nombre (el dataset de rechazos, el marcador del micro-test y el log del caso onboordeado) quedaban ANCLADAS contra su declaración de evidencia viva: el comprador que re-corriera el caso documentado rompía el ancla (AT-18: NEW-02 caía a 34/35). Con la enmienda, la evidencia viva lo es por directorio O por nombre. (e) ALCANCE DEL set_authorizer: el autorizador de conexiones instalado por el motor es DEFENSA EN PROFUNDIDAD de las conexiones PROPIAS del motor y NO CIERRA LA CONEXIÓN CRUDA — sigue siendo límite ⑤ de este ADR: la conexión sqlite3 cruda del atacante sigue ejecutando DDL por diseño, con detección post-hoc (validador ROJO y manifiesto que rehusa firmar). Declararlo no es rendirse: es el límite honesto del modelo N6. (f) RE-GENERACIÓN DEL NÚCLEO: correr el Vaciador Evolutivo sobre el paquete entregado regenera el núcleo anclado y rompe el ancla de evidencia hasta re-publicar — el flujo de trabajo termina SIEMPRE en publicación; quien evolucione el núcleo debe re-publicar después.

## Dónde está la verdad

- **Verdad:** `02_Base_Datos/tgd_core.db` (tablas gobernadas; ver `03_Documentacion_Vistas/TGD_07_SSoT_DB.md`).
- **Vistas:** `03_Documentacion_Vistas/` (TGD_01 ADRs, TGD_02 PDRs, TGD_03 DFDs + `mermaid/`, TGD_07 doc de la base).
- **Ancla del paquete:** `02_Base_Datos/STATE_MANIFEST.json`, firmado con HMAC-SHA256 (ADR-015).
- **Lectura de agentes:** únicamente por Truth-MCP (ADR-011).

