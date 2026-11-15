# C1 · MAPA DE CAPACIDADES — v2 (corregido por C1.5)

GSH `833f1bd323fd48489b634349e506481d5c5a015377cb527dc6e2902d0ee54b08` · C0 `5f02a9b57d71…` · C0.5 `e51e8016b4ef…`

`estado` = gobernanza (taxonomía 8 estados). `funcional` = si el código opera, medido. `checks reales` = checks de la lista A (comparación real).

| ID | Capacidad | Capa | Estado gob. | Funcional | Fallables sustantivos | Checks reales | Evidencia | Hueco |
|---|---|---|---|---|---:|---|---|---|
| C01 | flujos automáticos con intervención mínima | 4 | **SIN_JUEZ** | PARCIAL | 0 | 1 | orchestrator_help, trigger_estado | re-derivar criterios fallables (hoy 0/2); separacion de roles + jueces |
| C02 | validación multi-elemento por tarea atómica | 1 | **SIN_JUEZ** | VERDE (1 ROJO PATTERN declarado) | 0 | 3 | dict_check | re-derivar criterios fallables (hoy 0/3); 34 checks sin denominador |
| C03 | ataques con medición de suficiencia | 4 | **SIN_JUEZ** | PARCIAL | 0 | 0 | jev_api_help | re-derivar criterios fallables (hoy 0/12); suficiencia JEV (residual<e |
| C04 | plan adaptativo por ciclo | 4 | **PARCIAL** | VERDE | 0 | 1 | orchestrator_help | re-derivacion adaptativa no medida |
| C05 | JEV como selector de rutas | 3 | **ROTA** | ROTA | 0 | 0 | jev_api_help | endpoint real + lector de gate |
| C06 | análisis de hipótesis | 1 | **SIN_JUEZ** | PARCIAL | 0 | 1 | audit_verificar | re-derivar criterios fallables (hoy 0/7); audit --verificar ROJO por l |
| C07 | sandbox | 1 | **SIN_JUEZ** | VERDE | 0 | 0 | — | re-derivar criterios fallables (hoy 0/10); sanitize sin --help verific |
| C08 | implementación determinista con huella | 1 | **SIN_JUEZ** | VERDE | 0 | 1 | contract_verificar | re-derivar criterios fallables (hoy 0/23); ninguno medido |
| C09 | absorción de documentación de dominios | 3 | **DUPLICADA** | PARCIAL | 0 | 1 | domain_runner_help | deduplicar; extractores no-Python |
| C10 | grafos adaptativos por stack | 1 | **SIN_JUEZ** | VERDE | 0 | 2 | — | re-derivar criterios fallables (hoy 0/4); sin adaptadores por stack |
| C11 | documentación gestionada por modificación de archivos | 5 | **SIN_JUEZ** | VERDE | 0 | 1 | unificar_verificar | los 3 criterios V2 son inerciales; H01 (16=16=16) es el juez real de l |
| C12 | generador de paquetes Linux/Windows para dominios nuevos | 5 | **SIN_JUEZ** | PARCIAL | 0 | 1 | package_help | CRIT-067-1-V2 reasignado desde C20, pero es inercial; instalador Windo |
| C13 | multi-lenguaje | 3 | **PARCIAL** | CANARY (json/md/csv 251/251 + 3 negativas; sin activacion) | 0 | 0 | — | extractores CAP:EXTRACTOR_* en probacion (elements); falta activacion  |
| C14 | adquisición de skills/MCP/plugins/tools con registro permisivo | 3 | **SIN_JUEZ** | PARCIAL | 0 | 0 | scanner_mostrar, broker_help | re-derivar criterios fallables (hoy 0/7); broker P26 falla pre-existen |
| C15 | gestión de decisiones | 1 | **SIN_JUEZ** | VERDE | 0 | 1 | — | re-derivar criterios fallables (hoy 0/12); 29 ADRs sin criterios |
| C16 | autoregeneración ante rompimiento | 4 | **ROTA** | ROTA | 0 | 0 | evolve_help | evolve rechaza el arbol por rastro ADR-069 |
| C17 | automejora del TGD | 4 | **ROTA** | ROTA | 0 | 0 | evolve_help, pattern_arbiter_help | evolve + formas |
| C18 | memoria de patrones agnósticos | 4 | **SIN_JUEZ** | PARCIAL | 0 | 1 | memory_help, pattern_arbiter_help | re-derivar criterios fallables (hoy 0/25); sembrar operation_type (fas |
| C19 | memoria de proyecto | 4 | **SIN_JUEZ** | PARCIAL | 0 | 1 | memory_help, memory_compiler_help | re-derivar criterios fallables (hoy 0/18); sin evidencia de uso fresco |
| C20 | generador de harness/skills adaptativo por dominio | 5 | **DUPLICADA** | PARCIAL | 0 | 0 | domain_runner_help | CRIT-067-1-V2 se reasigno a C12 (pertenece a manuales/paquete, no al h |
| C21 | gestión de cualquier arquitectura | 2 | **DECLARADA** | AUSENTE | 0 | 0 | — | adaptadores por arquitectura |
| C22 | sistema adversarial determinista | 4 | **SIN_JUEZ** | PARCIAL | 0 | 0 | — | re-derivar criterios fallables (hoy 0/13); P31 pre-existente; 25 falla |
| C23 | orquestación y separación de roles con jueces de contexto acumulativo | 4 | **SIN_JUEZ** | AUSENTE | 0 | 0 | orchestrator_help | re-derivar criterios fallables (hoy 0/7); implementar roles + jueces d |

## Fallables por sustancia (los 5 V2)

| Criterio | ADR | Propiedad declarada | ¿Verifica? | Clase | Contraejemplo |
|---|---|---|---|---|---|
| CRIT-064-1-V2 | ADR-064 | biyeccion 16=16=16 (publicadas == regenerables == disco) | **NO** | UMBRAL_INERCIAL | CE2_CRIT-064-1-V2.txt |
| CRIT-064-2-V2 | ADR-064 | los 6 MMD nuevos existen y se derivan por codigo | **NO** | UMBRAL_INERCIAL | CE3_CRIT-064-2-V2.txt |
| CRIT-065-1-V2 | ADR-065 | conectores JEV/broker con techo y 0 lectores de gate (JEV op | **NO** | UMBRAL_INERCIAL | CE1_CRIT-065-1-V2.txt |
| CRIT-066-1-V2 | ADR-066 | hash_codigo = ast_sha256 y battery_proof con gsh == state_ha | **NO** | UMBRAL_INERCIAL | CE4_CRIT-066-1-V2.txt |
| CRIT-067-1-V2 | ADR-067 | los 5 manuales viajan en DOCUMENTACION/ y sus comandos fuero | **NO** | UMBRAL_INERCIAL | CE5_CRIT-067-1-V2.txt |

## Checks: comparación real vs solo conteo

**A · comparación real (16/54)**: H01, H02, NEW-01, NEW-03, NEW-04, OBS-2, OBS-3, CONN-DECLARED, HIJO-VERIFIED, GATE-PLAN, CERTEZA-SIN-NULL, HONESTY, ANTI-HARDCODEO, PATTERN, TASKS, NEW-06

**B · solo conteo (4/54)**: F09, H07, CICLO-7-PUERTAS, DIAG-VERIFIED

**Sin denominador (34/54)**: los demás. Denominador real del gate: **16/54** con comparación; 4/54 solo conteo.

## OBS-2 · por qué 95 ≠ 97 pasa

El check verifica **contención** (cada conexión declarada tiene arista `usa`), no igualdad. Las 2 aristas extra son legítimas del dominio Multimedia USB (`p_modulos→d_modulos`, `p_multimedia_usb_fuentes→d_multimedia_usb_fuentes`), no declaradas por contratos. El `=` de la línea es un **defecto de redacción**; la lógica es contención.

## Cadenas de bloqueo

- **C17 automejora -> C16 autoregeneracion -> evolve** — evolve_help exit 1: NEW-E rastro del taller en tgd_check_54.py: 'ADR-069' → la automejora no puede re-ejecutarse sobre este arbol
- **C03 suficiencia -> C05 JEV** — 13 evaluaciones: 6 analogo_ok + 3 http_error + 4 sin_configurar; 0 exito real; JEV_CALIBRACION.json ausente; PDR-041 0 lectores → sin JEV no hay medicion de suficiencia por residual
- **C13 multi-lenguaje -> extractores no-Python** — CAP:EXTRACTOR_* en probacion (190/190, 60/60, 1/1 + 3 negativas); contracts 44 Python; 0 extractores de lenguajes de codigo → multi-lenguaje de codigo sigue en 0

## C1.6 · Barrido de tablas (0 capacidades nuevas)

- **36 tablas** escaneadas. `elements` 46 = **3 CAP:EXTRACTOR_*** + 43 formatos de dato (diccionario, no capacidades).
- `contracts` con `generador='capability_declare'` = **3 herramientas** (diagnostic_check, jev_api, microtest_f11): componentes, no capacidades nuevas.
- `entities` 287: 1 mención ('tgd_generate_estado.py por capacidad'), nodo del grafo.
- Resto de tablas: menciones históricas en specs/findings/logs, **ninguna declaración**.
- **Nuevas vs mapa v2: 0.** Los 3 extractores ya estaban en C1.5; el denominador se sostiene.

## C1.6 · Los 16 checks con comparación: negativa o hueco

| Check | Negativa demostrada | Evidencia | ROJO histórico |
|---|---|---|---:|
| H01 | SÍ | batería: 'editar una vista a mano' + 'publicar vista falsa' → H01 ROJO (BATTERY_V86_LOTE.log);  | 129 |
| H02 | **NO** | P24.7 es positiva (H02 VERDE); 16 ROJO históricos en defect_log | 16 |
| NEW-01 | SÍ | batería: DROP TRIGGER + flujo clandestino → NEW-01 ROJO; P24.1 CONFORME | 18 |
| NEW-03 | **NO** | C5b deja NEW-03 VERDE; 22 ROJO históricos | 22 |
| NEW-04 | **NO** | sin caso de batería; 5 ROJO históricos | 5 |
| OBS-2 | **NO** | 0 ROJO en todo el histórico; sin caso de batería | 0 |
| OBS-3 | **NO** | 0 ROJO en todo el histórico; sin caso de batería | 0 |
| CONN-DECLARED | **NO** | 0 ROJO en todo el histórico; sin caso de batería | 0 |
| HIJO-VERIFIED | **NO** | sin caso de batería; 25 ROJO históricos | 25 |
| GATE-PLAN | **NO** | sin caso de batería; 166 ROJO históricos | 166 |
| CERTEZA-SIN-NULL | **NO** | sin caso de batería; 30 ROJO históricos | 30 |
| HONESTY | SÍ | P28.04: desviación grave → HONESTY ROJO (CONFORME en ambas baterías) | 47 |
| ANTI-HARDCODEO | **NO** | 0 ROJO; no hay caso CRIT-069/check 54 en las baterías | 0 |
| PATTERN | **NO** | P31 FALLA en el lote; el ROJO actual es PATTERN_SIN_FORMAS (estado, no negativa controlada) | 31 |
| TASKS | SÍ | changeset #510 abortado por GATE_TAREAS_FASE (negativa por puerta, no batería); 19 ROJO históri | 19 |
| NEW-06 | SÍ | P24.2/P24.3 CONFORME: USAGE_DOUBLE_LOG y USAGE_VEREDICTO_JUEZ abortan | 2 |

**Resultado: 5/16 con negativa demostrada; 11/16 huecos** (4 de ellos con 0 ROJO histórico: OBS-2, OBS-3, CONN-DECLARED, ANTI-HARDCODEO).

## C1.6 · Los 5 manuales de ADR-067

**Nunca se crearon.** 11 zips escaneados (custodia, taller, evidencia, descartes) y todo el árbol: **0 hallazgos** de CARGA_IDEAS, VISION_HOLISTICA, EVASION, WINDOWS_11, MANUAL_CUSTODIA. No es artefacto perdido: es **ley que declara lo inexistente**.

## C1.6 · Regla que C2 hereda (candidata a criterio)

**CRITERIO-SIN-NEGATIVA**: todo criterio nuevo entra con su contraejemplo armado y ejecutado; si no se puede construir un estado que lo haga fallar, no es criterio. Forma sustantiva: contención/ejecutabilidad (log con ROJO armado + VERDE limpio). Contraejemplo: agregar un criterio sin log de negativa → el meta-criterio va ROJO. Aplicada retroactivamente, habría rechazado los 5 V2.

## C1.7 · Contraejemplos específicos por grupo (v4)

**212 criterios**: A **67** (negativa literal en el cotejo: 39 cotejo_literal + 28 batería_citada) · B **6** (INVERIFICABLE_HOY) · C **2** (ataque mal dirigido) · D **5** (contradice medición, CE ejecutados) · E **132** (PLANTILLA_NO_EJECUTADA).

**Estados**: EJECUTADO 5 · PROPUESTO_ESPECIFICO 69 · INVERIFICABLE_HOY 6 · PLANTILLA_NO_EJECUTADA 132.

**Confianza**: alta 5 (solo ejecutados) · media 69 · baja 138.

**Esquema nuevo por criterio**: `forma_propuesta` · `contraejemplo_texto` · `contraejemplo_estado` · `contraejemplo_fuente` · `confianza` · `evidencia` (sha del log si EJECUTADO).

**Grupo B (INVERIFICABLE_HOY)**: SIGNATURE_INVALID (Ed25519, DEUDA-H15), ROOT_MISMATCH (Merkle, ADR-002/DEUDA-H15), ANCHOR_STALE (RFC 3161, ADR-022), CACHE_KEY_AMBIGUOUS y CACHE_STALE (ADR-014 §5f), GATE_DOUBLE_MISMATCH (PDR-009).

**Grupo C (ataque mal dirigido)**: GRAPH_CYCLE (quitar aristas elimina ciclos; el ataque es AGREGAR la arista que cierra el ciclo) · CRIT-066-1 (mutar un byte cambia el AST; el ataque es cambiar solo un comentario y verificar hash invariante).

**Grupo D (contradice medición)**: los 5 V2. CE1-CE5 midieron que el cotejo vigente PASA con la violación; el campo `medicion_actual` declara eso y la forma sustantiva declara lo que debería ser.

**Reconciliación 24/14 → 23/15**: PLAN_VIGENTE decía existencia 24 / ejecutabilidad 14; C1_6_FORMAS (tras el fix de 065-1-V2) dice 23/15. Canónico: **23/15** (065 pasó de existencia a ejecutabilidad). Plan corregido.

**Regla C2**: CRITERIO-SIN-NEGATIVA — sin contraejemplo ejecutado no es criterio; el campo `contraejemplo_estado` separa lo ejecutado de lo propuesto.
