# F22-Q-T08 · Parte 0 — el plan nace de lo medido (LEY P-CONSTRUCCION-PLANES-001, I1)

Fase: F22-Q-T08 (limpieza, separación core/ejemplos y organización de la raíz).
Fecha: 2026-11-08 · Modo: medición ANTES de mutar el real (sandbox² después, corrida real única al final).

## M1 · Línea base V0.1
- validate VERDE 49/49 ×2 (clave raíz por canal separado, no impresa).
- GSH: `66adf0a747d80b3981c935ecc32cd0edfada62702a4ed4deb05ab04c71441c26` · changesets 312 (269 aplicados).
- 35 tablas · 102 disparadores guard · `graph_derivations` = 4 filas SIN guard (la única tabla de 35 sin clasificar).
- Árbol antes: `arbol_antes.txt` (356 archivos, find crudo con bytes).

## M2 · Tabla inmunológica movible/inmovible (criterio: referencias + anclas)
Criterio de MOVIBLE: 0 referencias en 01_Motor_SSoT/*.py (grep -rln por archivo, raw en log_p0_raw.txt) + no listado en PLIEGO_ARCHIVOS + no bajo onboarding/ + no evidencia viva.

| categoría | n | bytes | criterio |
|---|---|---|---|
| ejemplo (dominio café/herencia demo) | 4 | 217318 | docs de proyecto del dominio heredado v11 + specs demo + log de rollback del demo |
| histórico-narrativo | 17 | 196048 | párrafos del diseñador, specs históricas, logs de empaquetado, scripts_f13 |

SE QUEDAN (inmovibles por diseño — implantes o insumos del motor):
- `00_Instrucciones_Auditor/`, `FIX_REPORT_PHASE_6.json`, `FIX_REPORT_PHASE_7_5.json`, `TGD_Pattern_Vault.json`, `README_MICROTEST.md` — anclados en PLIEGO_ARCHIVOS (NEW-D): moverlos sin re-firma = ROJO INSTRUCCIONES_ANCLA.
- `04_Evidencia_Correcciones/onboarding/` completo (con TGD_Core_Clean.zip) — tgd_evolve/tgd_battery/tgd_package/tgd_sanitize lo referencian por ruta.
- Evidencia VIVA (EVID_VIVAS): tgd_logs_v6_fix, tgd_logs_v7_5, tgd_logs_v10, preflight_rejected.jsonl, microtest_scoreboard.json, log_microtest_onboardeado.txt — nunca se tocan.
- FIX_REPORTs de fases vivas del core (F21, F22-G, F22B, F22F, F22N, F22QT04-07, PHASE_10/12/13/15/18): el check 46 los lee por glob de la raíz y son el pliego del juez.

**Sin conflictos:** todos los movibles cumplen 0 refs + no pliego + no onboarding + no viva.

## M3 · Conteos de la base (V0.1)
{
 "changesets": 312,
 "aplicados": 269,
 "tablas": 35,
 "guards": 102,
 "graph_derivations": 4,
 "gsh": "66adf0a747d80b3981c935ecc32cd0edfada62702a4ed4deb05ab04c71441c26"
}

## M4 · Alcance del movimiento
- Archivos/carpetas a mover: 21 entradas · 413366 bytes (403.7 KB).
- A crear: `09_Ejemplos/` con README_EJEMPLOS.md (qué es ejemplo, por qué se conserva, cómo usarlo).

## M5 · CS-P5 — clasificación de graph_derivations
- Mutación de motor: `graph_derivations` entra a TABLAS_DIARIO (tgd_common.py) → guard_esperado() lo cubre → crear_guard_triggers() instala sus 3 disparadores AL ABRIR la sesión de la tx de #313 (patrón V4/V8 de F21/F22-G: el DDL converge por la puerta).
- Efecto medible: guards 102 → 105 · tablas con guard 34 → 35 · diarios 16 → 17 · la tabla sale del dump canónico → GSH cambia por diseño · `contract_sync: true` re-ancla el AST de tgd_common.py en la MISMA transacción.

## M6 · CS-P1 — separación física
- Los movimientos son DECISIÓN DE GOBERNANZA (ADR-049 enumera rutas), no código: el motor sigue agnóstico (jamás aprende "café").
- El script de movimiento vive en scripts/f22qt08/ del agente, nunca en 01_Motor_SSoT/.
- Ancla NEW-A (evidencia estable por ruta) cambia por herencia_agnostica/ y tgd_logs/03_demo_rollback.log → re-publicación de vistas + manifiesto re-firmado tras #313 (publación atómica).

## M7 · Hijo (herencia demostrada)
- tgd_evolve.py regenera el núcleo desde el padre YA mutado → el tgd_common.py del núcleo contiene graph_derivations en TABLAS_DIARIO (grep crudo) → micro-test 9/9 re-corrido sobre copia extraída.
- El hijo EXISTENTE (cierre/hijo/TGD_Core_Evolution, clave propia C44) NO se toca: propagar el cambio DENTRO de su base requiere su clave — deuda de sincronización interna declarada.
- NOTA DEL PROPIETARIO (esta fase): la clave del hijo regenerado viaja TAMBIÉN en LLAVE_RESCATE.txt — sin ella el hijo no sería operativo; brecha controlada bajo la misma tolerancia que la del padre (proyecto monolítico, F22-S-T01).

## M8 · Riesgos y contramedidas
- Riesgo: mover un anclado sin re-firma → ROJO. Contramedida: re-publicación atómica tras #313 + negativa demostrada en sandbox².
- Riesgo: mutar TABLAS_DIARIO sin contract_sync → CONTRACT_DRIFT. Contramedida: spec #313 con contract_sync: true + negativa demostrada.
- Riesgo: romper onboarding/evolve. Contramedida: onboarding/ no se toca; evolve corre en sandbox² ANTES del real.

## M9 · Verificación → consecuencia (cierre exigido por el check 49)
| verificación | consecuencia si falla |
|---|---|
| validate 49/49 ×2 tras la corrida real | fase abortada, rollback del taller (no aplica: movimientos físicos → restore del árbol con la tabla de movimientos) |
| sha256 de cada módulo del motor: SOLO tgd_common.py cambia | CONTRACT_DRIFT injustificado = abort |
| guards = 105 y graph_derivations con 3 disparadores | CS-P5 no aplicado = abort |
| 09_Ejemplos/ existe y raíz sin los movidos | CS-P1 no aplicado = abort |
| micro-test hijo 9/9 | herencia rota = abort |
| check 49 nombrando F22-Q-T08 con P0=sí, 1 eslabón, T.11/T.12≥1 | LEY incumplida = abort |

## Tabla de movimientos (detallada)
| origen | destino | cat | bytes | sha256 |
|---|---|---|---|---|
| 05_Documentacion_Proyecto/PROYECTO_CAFE.md | 09_Ejemplos/docs_cafe/PROYECTO_CAFE.md | ejemplo | 12735 | eec5505466ce61a8… |
| 05_Documentacion_Proyecto/VERIFICACION_CAFE.md | 09_Ejemplos/docs_cafe/VERIFICACION_CAFE.md | ejemplo | 5447 | d848bff7720803c9… |
| 04_Evidencia_Correcciones/herencia_agnostica | 09_Ejemplos/herencia_agnostica | ejemplo | 198349 | dir… |
| 04_Evidencia_Correcciones/tgd_logs/03_demo_rollback.log | 09_Ejemplos/logs_demo/03_demo_rollback.log | ejemplo | 787 | d70824c18c4da406… |
| PARRAFO_HONESTIDAD_RADICAL_DISENADOR_7.md | 09_Ejemplos/historia/PARRAFO_HONESTIDAD_RADICAL_DISENADOR_7.md | historico | 6263 | 6c992b44bccaa293… |
| PARRAFO_HONESTIDAD_RADICAL_DISENADOR_8.md | 09_Ejemplos/historia/PARRAFO_HONESTIDAD_RADICAL_DISENADOR_8.md | historico | 3997 | 1ab95e5e47a7d84c… |
| PARRAFO_HONESTIDAD_RADICAL_DISENADOR_10.md | 09_Ejemplos/historia/PARRAFO_HONESTIDAD_RADICAL_DISENADOR_10.md | historico | 5233 | cce0fbe4a0a33823… |
| _f18_t01_adr028.json | 09_Ejemplos/historia/_f18_t01_adr028.json | historico | 4497 | 2c0aee907e9858fd… |
| _f20a_deudas_hallazgos.json | 09_Ejemplos/historia/_f20a_deudas_hallazgos.json | historico | 4423 | 6d5523383a79ac7c… |
| _f21_impacto.json | 09_Ejemplos/historia/_f21_impacto.json | historico | 6460 | 26652881b932cbf8… |
| _skill_test_spec.json | 09_Ejemplos/historia/_skill_test_spec.json | historico | 411 | 7248b96d42d64934… |
| cs_adr022_enmienda.json | 09_Ejemplos/historia/specs/cs_adr022_enmienda.json | historico | 3213 | cdec95418b86222e… |
| cs_bateria_v17.json | 09_Ejemplos/historia/specs/cs_bateria_v17.json | historico | 620 | 4458204f1d1ef47c… |
| cs_motor_f16.json | 09_Ejemplos/historia/specs/cs_motor_f16.json | historico | 591 | 4764a0cd0ccec07c… |
| cs_motor_v17.json | 09_Ejemplos/historia/specs/cs_motor_v17.json | historico | 637 | 689502a8b80ae597… |
| empaquetado_v13.log | 09_Ejemplos/historia/empaquetado_v13.log | historico | 41665 | 31489b948826c662… |
| empaquetado_v13_final.log | 09_Ejemplos/historia/empaquetado_v13_final.log | historico | 41666 | 358cbc95567786ef… |
| empaquetado_v15.log | 09_Ejemplos/historia/empaquetado_v15.log | historico | 1783 | c746d0ddc7b283c6… |
| scripts_f13 | 09_Ejemplos/historia/scripts_f13 | historico | 40110 | dir… |
| spec_adr027.json | 09_Ejemplos/historia/specs/spec_adr027.json | historico | 17708 | 032b1bdc537fb316… |
| spec_adr027_aceptacion.json | 09_Ejemplos/historia/specs/spec_adr027_aceptacion.json | historico | 16771 | bf1f62cc6554b40f… |

— Parte 0 cerrada: el plan que sigue es ejecución de lo medido arriba.
