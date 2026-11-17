# TGD — Registros de Decisión de Proceso y Producto (PDRs)

> Vista generada automáticamente desde `tgd_core.db` (ADR-010: SSoT). Prohibido editar a mano: la vista se regenera.
>
> GLOBAL_STATE_HASH: `a88f319fdbf2ebc1002ed9938989e8fd3ffddd4d57afefd253af158fff4f5e09` · 52 registros · 79 criterios verificables

## Índice

| Registro | Decisión | Estado | Criterios |
|---|---|---|---|
| ADR-030 | Régimen de hallazgos del diagnóstico conductual: deudas gobernadas con comando de reproducción | accepted | 0 |
| ADR-031 | Análisis de impacto como puerta: el cambio que toca el grafo o el motor declara su impacto y la pared lo coteja | accepted | 1 |
| ADR-042 | Método semántico como estándar de cobertura del taller | accepted | 0 |
| ADR-043 | Orquestación secuencial 3-5 roles × 2 pasadas sobre el broker (recuperación de PDR-001) | accepted | 0 |
| ADR-044 | Invariante evaluador≠evaluado en la orquestación y en JEV | accepted | 0 |
| ADR-045 | Blindaje de la cadena id_padre en la base (NEW-01): auto-padre y ciclos 2-hop son ABORT | accepted | 0 |
| ADR-046 | Bóveda del patrón P-CONSTRUCCION-PLANES — Nivel 2 de instalación (con hotfix del check 46) | accepted | 0 |
| ADR-047 | Hardening H2: la pared declara formas y rutas; el gate vigila el drift pared↔puerta | accepted | 0 |
| ADR-048 | Gate de la LEY P-CONSTRUCCION-PLANES-001 — Nivel 3 (check 49 GATE-PLAN) | accepted | 0 |
| ADR-050 | Separación de Funciones y Jerarquía Probatoria como Ley | accepted | 2 |
| ADR-057 | Custodia durable al inicio y cierre de cada solicitud | accepted | 0 |
| ADR-060 | Ciclo de 7 puertas G0→G6 y certeza medida (8 criterios) | accepted | 0 |
| ADR-067 | Los manuales viajan y prueban lo que enseñan | accepted | 2 |
| ADR-071 | Ley del patrón de 9 etapas con criterio fallable | accepted | 9 |
| ADR-072 | Tarjeta AGENTS.md en 3 bloques con regeneracion en el cierre y 9a prohibicion de entrega | accepted | 5 |
| ADR-073 | Zona ciega pre-#156 aceptada como techo con ventana declarada | accepted | 0 |
| ADR-074 | Registro de capacidades como ciudadano de primera clase (C2) | accepted | 5 |
| ADR-075 | ADV-POR-CHANGESET: la bateria se enlaza al estado del changeset (enmienda ADR-051) | accepted | 1 |
| ADR-076 | Frescura del proof de bateria y UTC explicito en el motor | accepted | 1 |
| ADR-077 | Contrato legible por maquina del validador (--json con codigo por invariante) | accepted | 1 |
| ADR-078 | Constructor de spec gobernada: fase heredada + task ancla + impacto + proof | accepted | 1 |
| ADR-079 | O-E: el arbitro de formas hereda fase/ancla y no declara contract_sync | accepted | 1 |
| ADR-080 | Conformidad de forma condicional y referencia fechada (B1) | accepted | 1 |
| ADR-081 | NEW-E: citar la ley vs cablear el proyecto (detector AST de constantes) | accepted | 1 |
| ADR-082 | JEV: modelo de decisiones con punto unico de configuracion y clave del entorno | accepted | 1 |
| ADR-084 | Aislamiento del observador: copia de fixture WAL-safe y guarda de GSH | accepted | 1 |
| ADR-085 | CAP-05: criterio sin negativa por efecto, con anti-amnistia y profundidad | accepted | 1 |
| ADR-086 | Identidad de la copia del fixture y reporte de familia con sub-prueba nombrada | accepted | 1 |
| ADR-087 | Base pristina anclada por la cadena: snapshot unico y recalculado en subproceso | accepted | 1 |
| ADR-088 | Manifiesto: verificar sin escribir; publicar explicito; medicion fuera del ancla | accepted | 2 |
| ADR-089 | P26: impacto computado en la copia, reporte pared/excepcion y portabilidad D5 | accepted | 1 |
| ADR-090 | O10: fixtures P23.12/P24.8 con impacto+proof y mutacion AST | accepted | 1 |
| ADR-091 | O10B: P24.9 con impacto+proof en la copia | accepted | 1 |
| ADR-092 | D1: C.canon en op_capability_retire | accepted | 1 |
| ADR-093 | O1: fixtures nombran el codigo de cada ROJO | accepted | 1 |
| ADR-094 | OBS-1: sha real del entregable en el fixture | accepted | 1 |
| ADR-095 | Anclar las 3 deudas de clase con condicion y negativa | accepted | 1 |
| ADR-CAFE-01 | Política de inventario y cobro de la cafetería | accepted | 2 |
| PDR-000 | Principios operativos del taller | accepted | 2 |
| PDR-001 | Flujo secuencial de subagentes con caché compartida | accepted | 2 |
| PDR-002 | Equilibrio adversarial: cinco roles, juez y asesores | accepted | 5 |
| PDR-003 | Ciclo de vida de tests, poda y timeouts honestos | accepted | 5 |
| PDR-004 | Naturalización de skills y Modo Asesor | accepted | 4 |
| PDR-005 | Auto-mejora, Modo Build y README dinámico | accepted | 3 |
| PDR-006 | Puntos de revisión humana | accepted | 3 |
| PDR-007 | Presupuesto, timeouts y deuda declarada | accepted | 4 |
| PDR-008 | Despliegue N1: registro inicial y arranque del gate de absorción | accepted | 1 |
| PDR-009 | Tests del propio gate: efímeros, regenerados y con doble de prueba | accepted | 1 |
| PDR-010 | SLA de revisión humana: 72 horas, escalado y decaimiento del flujo | accepted | 1 |
| PDR-011 | Flujo de Impacto y Adaptación de cambios no documentados | accepted | 1 |
| PDR-040 | dbbff422 = hash de sandbox de F22-H (declaración de naturaleza) | accepted | 0 |
| PDR-041 | jev_evaluations y broker_events: auditoría pura medida (0 lectores de gate) | accepted | 0 |

## ADR-030 — Régimen de hallazgos del diagnóstico conductual: deudas gobernadas con comando de reproducción

**Estado:** accepted · **Fecha:** 2026-11-07 · **Dominio:** proceso

**Decisión.** Los hallazgos del diagnóstico conductual (F19-B y sucesores) se registran como deudas gobernadas en la base, por la puerta, con su comando de reproducción y la condición que las cerraría. Una deuda sin comando de reproducción no se registra: se declara NO REPRODUCIDO con el comando que falló y queda fuera del registro. Registrar no es cerrar: la deuda sigue abierta hasta que su condición de cierre se cumpla y se declare por changeset. Aplicación inmediata: H1, H2, H4 y H5 registradas (reproducidas en F20-A); H3 (C10 nunca publicada) NO REPRODUCIDA — la métrica sí figura publicada en el canal externo de la fase 16, con conteo por op_type antes y después del umbral — por lo que NO se registra como deuda.

## ADR-031 — Análisis de impacto como puerta: el cambio que toca el grafo o el motor declara su impacto y la pared lo coteja

**Estado:** accepted · **Fecha:** 2026-11-07 · **Dominio:** proceso

**Decisión.** El análisis de impacto deja de ser práctica del agente y pasa a ser puerta del sistema: si un cambio toca un nodo del grafo con dependientes activos o un módulo del motor con drift de contrato, y la spec no declara el impacto, la pared lo rechaza y la puerta no abre (amend re-ejecuta la pared, D13P-07). QUÉ SE CONSULTA: el grafo de impacto (nodos declarados: procesos, almacenes, decisiones y entidades; aristas activas de la tabla de dependencias) y, cuando la spec declara contract_sync, la tabla de contratos (hash de disco contra hash anclado, por módulo contratado). CUÁNDO SE EXIGE: (1) toda spec con contract_sync cuyos módulos contratados driftaron — cada módulo driftado se declara: si es nodo del grafo, sus dependientes activos van en impacto.nodos; si no lo es, el módulo va en impacto.no_visibles; (2) toda operación que toca nodos cubiertos (decisiones, procesos, almacenes, entidades y extremos de aristas) — los dependientes activos del grafo van en impacto.nodos. QUÉ SE RECHAZA: PREFLIGHT_IMPACTO_NO_VISIBLE (módulo driftado sin declarar), PREFLIGHT_IMPACTO_INCOMPLETO (dependiente del grafo ausente de la declaración), PREFLIGHT_IMPACTO_INVISIBLE (nodo declarado que no es nodo del grafo) y PREFLIGHT_IMPACTO_MALFORMADO. FAIL-CLOSED DOCUMENTAL — tradeoff decidido: cuando lo tocado NO es nodo del grafo (deudas, criterios, metadatos de estado, filas de contenido, módulos sin entidad), el cambio NO se rechaza: se declara no visible y pasa con esa declaración. Rechazar bloquearía todo trabajo sobre la mitad del estado que el grafo no modela (parálisis del taller); declarar mantiene el flujo, deja huella auditable en el diario y convierte la ceguera en deuda visible (DEUDA-F21-G1). Costo aceptado y declarado: la puerta exige DECLARAR; no puede probar que el análisis de lo no visible sea completo — es una puerta de exigencia, no una garantía. CÓMO SE REGISTRA: el diario impact_analyses (guard total, fuera del hash de estado) recibe por changeset las filas tocado, dependiente, no visible y no visible por tipo CALCULADAS POR EL MOTOR — el registro guarda la respuesta del grafo, no la afirmación de la spec; consultable por SELECT. LATENCIA: solo las specs con contract_sync pagan el hash de los módulos contratados; las specs ordinarias no hashean nada (coste adicional cero) — umbral medido y declarado en el FIX_REPORT de F21. LÍMITES: el grafo no cubre deudas (0 de 32), criterios (0 de 167), claves de metadatos de estado (0 de 41) ni los cuatro módulos señalados por las deudas F20-A (0 aristas activas); el acoplamiento real entre módulos vive en los contratos AST, no en el grafo — el análisis de impacto sobre todo ello es no visible por diseño y así se declara. La exención de R9 para el bloque impacto es deliberada: sus valores se cotejan contra nombres de módulos anclados, jamás se usan como rutas. Quinto b sigue ABIERTO/MITIGADO. Deriva de ADR-030 (deuda sin reproducción no se registra), ADR-026 (pared y puerta), ADR-015 (guard total de diarios). Aprobación: encargo F21 del Propietario.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `F21-IMPACTO` | una spec con contract_sync y módulo contratado driftado que no declara impacto.no_visibles es RECHAZADA por la pared (PREFLIGHT_IMPACTO_NO_VISIBLE) y la puerta no abre; la misma spec con el impacto declarado aplica y deja filas consultables en el diario; una spec que toca un nodo cubierto con dependientes activos sin citarlos completos en impacto.nodos es RECHAZADA (PREFLIGHT_IMPACTO_INCOMPLETO); una spec que cita en impacto.nodos nodos que no son del grafo es RECHAZADA (PREFLIGHT_IMPACTO_INVISIBLE) [ENMIENDA ADR-032, changeset de cobertura: la cobertura declarada del grafo incluye ahora los módulos contratados ( entidades kind=almacen_logico id=tgd_*.py) y los criterios (CRIT:<code>); las exclusiones y su porqué viven en ADR-032; el denominador de la deuda DEUDA-F21-G1 se recalcula sobre esa declaración] | bloqueante | en copia desechable: (a) mutar los módulos de la pared y la puerta y correr la pared con spec contract_sync sin impacto → exit 1 con PREFLIGHT_IMPACTO_NO_VISIBLE; (b) la misma spec con impacto declarado → la puerta comitea y SELECT rol, nodo FROM impact_analyses WHERE changeset_id = <n> devuelve filas tocado/dependiente/no_visible; (c) SELECT de aristas activas sobre los módulos mutados → cero: el análisis declarado coincide con la respuesta del grafo |

## ADR-042 — Método semántico como estándar de cobertura del taller

**Estado:** accepted · **Fecha:** 2026-11-07 · **Dominio:** proceso

**Decisión.** Toda pregunta de cobertura del taller (¿existe X? ¿se usa X? ¿alimenta el gate X?) se responde con el método semántico: concepto (ES/EN, stems, difflib) + implementación (no nombre) + lectores SQL reales (FROM/JOIN) + índice de conexiones (C09). Prohibido grep/substring solo como veredicto; confianza < media → 'cobertura no determinada'. Reglas completas: reglas_del_metodo.log (evidencia F22-M-02). Cobertura por categorías ≠ cobertura literal (tercer error declarado del inventario F22-L, C08).

## ADR-043 — Orquestación secuencial 3-5 roles × 2 pasadas sobre el broker (recuperación de PDR-001)

**Estado:** accepted · **Fecha:** 2026-11-08 · **Dominio:** proceso

**Decisión.** El flujo secuencial de subagentes de la semilla (PDR-001) se materializa sobre broker_events: cada rol pasa por el carril B con --agente <rol>:<instancia>; el JSON acumulado NO se almacena como blob: se ENCADENA (id_padre) y se reconstruye con CTE recursiva. Pasada 2: evaluación de suficiencia por un actor DISTINTO de los productores (invariante ADR-044). La adaptación 3/5 es CONFIGURACIÓN del grafo, no código del motor.

## ADR-044 — Invariante evaluador≠evaluado en la orquestación y en JEV

**Estado:** accepted · **Fecha:** 2026-11-08 · **Dominio:** proceso

**Decisión.** Ningún agente/subagente evalúa su propia salida: la evaluación la firma un actor distinto con su agente_id. En jev_evaluations se materializa como trigger (agente_id <> evaluado_id): la autoevaluación es rechazada por la base.

## ADR-045 — Blindaje de la cadena id_padre en la base (NEW-01): auto-padre y ciclos 2-hop son ABORT

**Estado:** accepted · **Fecha:** 2026-11-08 · **Dominio:** proceso

**Decisión.** La integridad de la cadena de orquestación NO depende de un check posterior: vive en la base como triggers ANTES DE INSERT/UPDATE — id_padre = propio id (auto-padre) y el ciclo A→B→A (2-hop) ABORTAN la transacción. El productor recibe el rechazo; la corrida se declara (Patrón B) si ocurre.

## ADR-046 — Bóveda del patrón P-CONSTRUCCION-PLANES — Nivel 2 de instalación (con hotfix del check 46)

**Estado:** accepted · **Fecha:** 2026-11-08 · **Dominio:** proceso

**Decisión.** El patrón con el que esta línea de fases construye planes (Parte 0 verificación→consecuencia, sandbox² A==B, puerta, corrida única, 0 retiradas, negativas, T.11/T.12, FIX_REPORT antes de publicar) pasa de práctica narrada a MEMORIA GOBERNADA: system_patterns con invariantes I1-I8 y Anexo de Evidencia verificable (battery_proof). En la misma decisión: el check 46 FIX-REPORTED se corrige para registrar por GLOB todo FIX_REPORT_*.json (la lista fija dejaba ciego el gate ante reportes nuevos — medido). El Nivel 3 (gate que rechace specs de plan sin Parte 0, check 48) es F22-Q-T06.

## ADR-047 — Hardening H2: la pared declara formas y rutas; el gate vigila el drift pared↔puerta

**Estado:** accepted · **Fecha:** 2026-11-08 · **Dominio:** proceso

**Decisión.** El bug H2 (pared dict / puerta lista) se cierra por hardening de la triada: (1) tgd_preflight valida la FORMA de los payloads que la puerta itera (lista de registros) y la COMPLETITUD de la ruta que la spec toma (guardias suffix de criteria_insert/process_insert), con rechazo tipificado PREFLIGHT_OP_FORMA_INVALIDA — un TypeError dentro de la transacción deja de ser la respuesta a una spec malformada; (2) _claves_por_operacion relaja a opcionales las claves exclusivas de una ruta cuando la op tiene guardia (la especificidad vive en R6b, no en un esquema rígido que mata la ruta legítima); (3) check 48 PARED-PUERTA-CONFORMES: la declaración de formas/rutas de la pared se coteja contra la fuente única re-derivada — drift nombrado por op (familia C07 práctica→gate, ADR-039). Derivación por AST en ambos lados: jamás copiado a mano.

## ADR-048 — Gate de la LEY P-CONSTRUCCION-PLANES-001 — Nivel 3 (check 49 GATE-PLAN)

**Estado:** accepted · **Fecha:** 2026-11-08 · **Dominio:** proceso

**Decisión.** El patrón con el que esta línea de fases construye planes pasa de MEMORIA GOBERNADA (Nivel 2, bóveda ADR-046) a LEY EXIGIBLE POR EL GATE (Nivel 3): el check 49 GATE-PLAN (tgd_diagnostic_check.py, límite F13) exige desde el changeset #311 que toda fase con eslabones aplicados declare su Parte 0 como hallazgo en audit_findings (el plan nació de lo medido, I1), que cada changeset aplicado quede anclado a una tarea completada de la MISMA fase (prueba de cierre por eslabón, I5) y que las T.11/T.12 estén declaradas (I7) — para cualquier fase que aplique, no solo fases Q (extiende el 45). El umbral protege la historia: nada se exige retroactivamente (precedente 45/46/47 → 289). Una spec de plan sin Parte 0 o sin prueba de cierre es ROJO con la fase/changeset nombrados. Renumeración: 45 DIAG-VERIFIED · 46 FIX-REPORTED · 47 HIJO-VERIFICADO · 48 PARED-PUERTA · 49 GATE-PLAN (CICLO-BROKER queda propuesto para renumeración 50+, F22-Q-T04 deuda DEUDA-F22QT04-02).

## ADR-050 — Separación de Funciones y Jerarquía Probatoria como Ley

**Estado:** accepted · **Fecha:** 2026-11-08 · **Dominio:** proceso

**Decisión.** Toda decisión crítica contra el core (afectar el core, cerrar una deuda, modificar una ley) exige: (1) proponente_id ≠ evaluador_id, materializado en el esquema (decisions, tasks y changesets.agente_id, migración v12); (2) jerarquía probatoria: medición reproducible > hallazgo citado con id > inferencia marcada > testimonio — la evidencia cita su nivel; (3) prohibición de evidencia autorreferencial (la evidencia no se cita a sí misma); (4) jurisdicción explícita: tasks.reservada_a — las reservadas al Propietario solo las cierra el Propietario; (5) las decisiones críticas nacen 'draft' y pasan a 'accepted' solo con evaluador_id distinto registrado. Umbral de exigibilidad: el changeset de esta ley (316) — la historia pre-ley queda protegida (precedente check 49/#311). Origen: F22-Q-T09-I WP-6/c — VERDE 49/49 con la decisión del Propietario usurpada; dictamen del evaluador distinto: gaps I1/I3/I5 confirmados. Referencias: ADR-044 (evaluador≠evaluado en JEV), ADR-039 §2 (TASKS), ADR-026 §4 (HONESTY), ADR-046/048 (GATE-PLAN, precedente práctica→ley).

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-083-3` | el umbral de INTEGRIDAD-DECISION impreso = 316 (el que ADR-050 declara), no 289 | advertencia | salida del validate contiene 'post-umbral #316' (grep directo sobre la salida cruda); negativa: cambiar la constante a UMBRAL_CHANGESET → la salida dice #289 y el cotejo ROJO |
| `CRIT-083-5` | PATRON_FASE cuenta las sagas V8/V8.1/V8.2 por separado (73/9/6), no fusionadas (88) | advertencia | re-derivación SELECT: fases por regex con (?:\.\d+)? da F22-Q-V8=73, V8.1=9, V8.2=6 (suman 88); negativa: regex sin puntos → 88 fusionadas → ROJO |

## ADR-057 — Custodia durable al inicio y cierre de cada solicitud

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** proceso

**Decisión.** Regla de custodia (5ª pérdida medida): download/ y directorios de trabajo NO son durable (V4 evaporado; V5.1 evaporado con audit_v41/). LEY: al inicio de cada solicitud se restaura el linaje más actualizado POR GSH Y ESLABONES MEDIDOS (nunca por nombre), verificando cadena e integridad; al final se copia a upload/ y se hace commit ANTES de cerrar. ESTADO_CUSTODIA.json viaja en cada paquete.

## ADR-060 — Ciclo de 7 puertas G0→G6 y certeza medida (8 criterios)

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** proceso

**Decisión.** Toda tarea del taller recorre 7 puertas en orden: G0 investigación (medir antes de escribir, hallazgo con salida_hash e hipótesis ANTES), G1 sandbox² (positiva + ≥3 negativas con código + limpia intercalada), G2 plan adaptativo con 3 cotas de dependencia medidas (superior/inferior/horizontal, unión == impacto declarado), G3 implementación por la puerta (enmienda accepted antes del código), G4 revisión sobre copia limpia extraída, G5 corrección por la puerta citando el error, G6 re-revisión hasta certeza. Una tarea solo cierra con los 8 criterios de certeza medidos; si falta uno queda NO_VERIFICADO y abierta. Regla de 3 intentos: mismo code+spec_sha256 ×3 → escalera obligatoria (leer-aborto → otra-forma → dividir → mecanismo → reubicar → techo). El reintento ciego es defecto. RI-8 intacto: la memoria consulta, nunca ejecuta.

## ADR-067 — Los manuales viajan y prueban lo que enseñan

**Estado:** accepted · **Fecha:** 2026-11-11 · **Dominio:** proceso

**Decisión.** Los 5 manuales (CARGA_IDEAS con las 28 ops del registro, VISION_HOLISTICA con los 6 MMD, EVASION con vectores reproducibles, CUSTODIA con la recuperación probada, WINDOWS_11 con el comando exacto) viajan en DOCUMENTACION/ del paquete. Cada bloque de comando fue ejecutado (T-104) — un manual con comandos rotos es deuda, no documentación.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-067-1` | Los 5 manuales existen en DOCUMENTACION/ del paquete final y el conteo de bloques ejecutados coincide con lo publicado en EVIDENCIAS/F11_ops.json | advertencia | SELECT COUNT(*) FROM deliverables |
| `CRIT-067-1-V2` | deliverables conserva los manuales publicados (>=3) | bloqueante | SELECT CASE WHEN COUNT(*) >= 3 THEN 0 ELSE 1 END FROM deliverables |

## ADR-071 — Ley del patrón de 9 etapas con criterio fallable

**Estado:** accepted · **Fecha:** 2026-11-12 · **Dominio:** proceso

**Decisión.** Toda fase del taller recorre L1..L9 y cada etapa tiene criterio fallable con código LEY9_* propio, validado por herramienta de auditoría sobre el expediente de la fase. La parada (L6) exige residual < 0.02 Y piso determinista completo (Chao1 f1=0, mutation score 100%); con oráculo JEV disponible se mide con 2 criterios benigna-primera y piso confidence 0.60; con 3+ criterios el score es E[índice] → rechazo JEV_SCORE_EJE_NO_BINARIO, jamás normalización. Oráculo caído → NO_VERIFICADO y el fallback manda. Fuente: F22-Q-V8.4 S2, medición del Propietario (0.96/0.03/1.56) y calibración análoga 6/6.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `LEY9-L1` | Diagnóstico read-only con hipótesis previa (Parte 0) | advertencia | herramienta:tgd_ley9_check.py expediente.json → 0 hallazgos L1 |
| `LEY9-L2` | ≥2 hipótesis alternativas con descarte medido | advertencia | herramienta:tgd_ley9_check.py expediente.json → 0 hallazgos L2 |
| `LEY9-L3` | Sandbox²: dos copias frescas del durable, original intacto | advertencia | herramienta:tgd_ley9_check.py expediente.json → 0 hallazgos L3 |
| `LEY9-L4` | Camino feliz: la positiva se ejecuta y pasa | advertencia | herramienta:tgd_ley9_check.py expediente.json → 0 hallazgos L4 |
| `LEY9-L5` | Ataques multi-área: ≥1 por cada una de las 7 áreas | advertencia | herramienta:tgd_ley9_check.py expediente.json → 0 hallazgos L5 |
| `LEY9-L6` | Parada solo con residual < ε AND piso determinista completo | advertencia | herramienta:tgd_ley9_check.py expediente.json → 0 hallazgos L6 |
| `LEY9-L7` | Ejecutor determinista: GSH original == GSH sandbox | advertencia | herramienta:tgd_ley9_check.py expediente.json → 0 hallazgos L7 |
| `LEY9-L8` | Alto alcance: componente completo probado, no solo la spec | advertencia | herramienta:tgd_ley9_check.py expediente.json → 0 hallazgos L8 |
| `LEY9-L9` | Continuidad: checkpoint reanudable + plan versionado | advertencia | herramienta:tgd_ley9_check.py expediente.json → 0 hallazgos L9 |

## ADR-072 — Tarjeta AGENTS.md en 3 bloques con regeneracion en el cierre y 9a prohibicion de entrega

**Estado:** accepted · **Fecha:** 2026-11-13 · **Dominio:** proceso

**Decisión.** La tarjeta de arranque AGENTS.md se parte en 3 bloques con marcadores HTML: BLOQUE_INVARIANTE (ley: 9 prohibiciones, 7 puertas G0-G6, 3 cotas, escalera 3 intentos, taxonomia D1-D5, orden de cierre, regla de parada, RI-8 — sha256 anclado por enmienda, cambiar sin enmienda = ROJO AGENTS_NUCLEO_DRIFT), BLOQUE_DERIVADO (estado vivo: GSH, eslabones aplicados/total, criterios, contratos, checks, disparadores, cobertura por check, ops por AST, lo que NO existe medido desde deudas — generado por tgd_agents_derived.py desde la BD en el cierre C2, stale = ROJO AGENTS_STALE) y BLOQUE_DOMINIO (schema AGENTS_DOMINIO_V1: nombre, lenguajes, artefactos, criterios con runner declarado, extractores activos — schema invalido = ROJO AGENTS_DOMINIO_SCHEMA). 9a prohibicion (enmienda de la clase V3/V4/V5/V8.4-S2/r1): llamar 'entrega' a una copia en el filesystem del sandbox ES ROJO ENTREGA_NO_SUBIDA; entrega = herramienta de subida de la plataforma + boton de descarga visible + sha256 confirmado; upload/ y download/ son resguardo interno. Fuente: r1 M4/M5 + 5ta ocurrencia medida.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `AGENTS-DOMINIO-C4` | el bloque de dominio valida contra schema AGENTS_DOMINIO_V1 (criterios con runner declarado) | bloqueante | herramienta:06_Herramientas_Auditor/tgd_agents_card.py --check dominio → 0; negativa: criterio sin runner → ROJO AGENTS_DOMINIO_SCHEMA |
| `AGENTS-NUCLEO-C3` | sha256 del bloque invariante == ancla de la enmienda que lo creo | bloqueante | herramienta:06_Herramientas_Auditor/tgd_agents_card.py --check nucleo → 0; negativa: prohibicion editada sin enmienda → ROJO AGENTS_NUCLEO_DRIFT |
| `AGENTS-STALE-C1` | GSH del bloque derivado de AGENTS.md == GSH vivo del ultimo changeset | bloqueante | herramienta:06_Herramientas_Auditor/tgd_agents_card.py --check stale → 0; negativa: GSH viejo dba8b25e en el bloque → ROJO AGENTS_STALE |
| `AGENTS-STALE-C2` | eslabones/criterios/contratos/checks del bloque derivado == SELECT COUNT(*) directo | bloqueante | herramienta:06_Herramientas_Auditor/tgd_agents_card.py --check stale → cada contador re-derivado; deriva = ROJO AGENTS_STALE |
| `ENTREGA-AUTOCERT-C5` | la prueba de subida es un recibo externo verificable (archivo_id o ruta de descarga devueltos por la plataforma con sha256); un campo escrito por el agente NO es recibo | bloqueante | herramienta:06_Herramientas_Auditor/tgd_agents_card.py --check entrega --cierre <json> → ROJO ENTREGA_AUTOCERTIFICADA si el JSON lleva subida autorreferencial sin recibo; NO_VERIFICADO (exit 2) si entrega declarada sin recibo; VERDE solo con recibo o sin entrega |

## ADR-073 — Zona ciega pre-#156 aceptada como techo con ventana declarada

**Estado:** accepted · **Fecha:** 2026-11-14 · **Dominio:** proceso

**Decisión.** Zona ciega pre-#156 declarada como techo permanente con ventana #1..#155. Reinsertar specs historicas seria reconstruir evidencia (prohibicion 2), no recuperarla. Todo changeset desde #156 viaja con spec anclada (SPEC-ANCLA). Candidatos priorizados en CANDIDATOS_V_NEXT.json.

## ADR-074 — Registro de capacidades como ciudadano de primera clase (C2)

**Estado:** accepted · **Fecha:** 2026-11-14 · **Dominio:** proceso

**Decisión.** Registro de capacidades como ciudadano de primera clase (C2). (1) Tablas capabilities + 6 junctions; los elements CAP: existentes se ENLAZAN por elements_ref, no se migran ni borran (event sourcing). (2) Op capability_upsert en tgd_telemetry (dispatch generico; precedente #84/#97); seed desde archivo de datos con sha en la spec; el preflight deriva OPERACIONES_VALIDAS y FORMAS por AST. (3) Checks CAP-01..05 ADITIVOS (54 previos intactos): biyeccion registro==mapa C1, COMPLETA exige criterio EJECUTADO, evidencia fresca/ventana, sin huerfanas, CRITERIO-SIN-NEGATIVA. (4) Techo del modulo de enmienda 57344->61440 B (excepcion ADR-058; 9 B libres medidos) con DEUDA-DIVISION-AMEND: division en <=3 modulos al proximo tope 65536 B o al acumular la proxima op que no quepa. (5) Ventana CAPACIDADES_SIN_NEGATIVA_DESDE=#525: 132 plantilla + 69 propuestos quedan deuda declarada, no amnistiados; CAP-05 rige solo hacia adelante. (6) Migracion v12: 7 tablas + 2 columnas de contraejemplo en criteria; 212 criterios sembrados desde C1.7. (7) INTEGRIDAD: la op no lee llaves; el registro no ejecuta.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CAP-01` | BIYECCION: conjunto del registro == conjunto del mapa C1, en ambos sentidos | bloqueante | SELECT CASE WHEN COUNT(*) = 23 THEN 0 ELSE 1 END FROM capabilities; check CAP-01 (tgd_validate) |
| `CAP-02` | COMPLETA-EXIGE-EJECUTADO: anti-join COMPLETA - con >=1 criterio EJECUTADO = 0 | bloqueante | SELECT COUNT(*) FROM capabilities WHERE estado='COMPLETA' AND id NOT IN (SELECT cc.capability_id FROM capability_criteria cc JOIN criteria cr ON cr.code=cc.criterion_code WHERE cr.contraejemplo_estado='EJECUTADO'); check CAP-02 |
| `CAP-03` | EVIDENCIA-FRESCA: gsh_prueba dentro de la ventana declarada vs GSH vivo | bloqueante | SELECT COUNT(*) FROM capabilities WHERE (gsh_prueba IS NULL OR gsh_prueba <> (SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH')) AND (ventana IS NULL OR TRIM(ventana)=''); check CAP-03 |
| `CAP-04` | SIN-HUERFANA: 0 modulos, 0 elements_ref y estado != DECLARADA = 0 | bloqueante | SELECT COUNT(*) FROM capabilities c WHERE c.estado<>'DECLARADA' AND NOT EXISTS (SELECT 1 FROM capability_modules m WHERE m.capability_id=c.id) AND (c.elements_ref IS NULL OR TRIM(c.elements_ref)=''); check CAP-04 |
| `CAP-05` | CRITERIO-SIN-NEGATIVA: todo criteria_insert post-ventana exige contraejemplo EJECUTADO | bloqueante | check CAP-05 (ventana CAPACIDADES_SIN_NEGATIVA_DESDE) |

## ADR-075 — ADV-POR-CHANGESET: la bateria se enlaza al estado del changeset (enmienda ADR-051)

**Estado:** accepted · **Fecha:** 2026-11-15 · **Dominio:** proceso

**Decisión.** ADV-POR-CHANGESET (enmienda de ADR-051; cierra DEUDA-ADVERSARIAL-COBERTURA). El check 51 acreditaba la bateria por EXISTENCIA: (i) cubria cualquier drift con que ALGUN changeset aplicado post-319 hubiera declarado el modulo alguna vez (medido: hacen falta 206 borrados para encenderlo), y (ii)/(iii) exigian proof por changeset pero sin enlace al ESTADO (0/69 proofs con gsh). Regla nueva, check 60 ADITIVO (los 54+5 previos intactos): (1) DRIFT VIVO: si el AST de un modulo contratado difiere de su ancla, solo lo cubre un changeset aplicado post-ventana que lo declare, NO haya re-anclado contratos y traiga battery_proof enlazado al estado; si el ultimo declarante re-anclo, el archivo se muto despues del gate y es ROJO. (2) PRUEBA ENLAZADA: todo changeset aplicado >= ADV_UMBRAL que declara modulos contratados exige battery_proof {gsh == state_hash_before o changeset_id == cid}, log con [CONFORME] y hallazgo tipo test. (3) VENTANA: ADV_UMBRAL = el changeset que instala la ley; la historia queda exenta declarada (29 changesets pre-ley, 0/29 enlazados: exigirlo retroactivo seria ROJO de 29/29). (4) INTEGRIDAD: el check no lee llaves ni escribe; solo coteja contratos, specs, changesets y el diario.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-075-1` | ADV-POR-CHANGESET: todo changeset post-ventana que declara modulos contratados trae battery_proof enlazado al estado (gsh==state_hash_before) y todo drift vivo exige declaracion post-ventana sin re-anclar; contraejemplo N1 ejecutado | bloqueante | check 60 (tgd_diagnostic_check) — N1: mutar 1 byte de un modulo contratado sin changeset deja el check ROJO nombrando la ultima declaracion; N2/N4 VERDE; N3 ROJO. Ver estado/ADV_G1*.json |

## ADR-076 — Frescura del proof de bateria y UTC explicito en el motor

**Estado:** accepted · **Fecha:** 2026-11-15 · **Dominio:** proceso

**Decisión.** FRESCURA DEL PROOF Y UTC EXPLICITO (enmienda de ADR-075). (1) El proof de bateria no solo se enlaza al estado por gsh: declara log_sha256 y el archivo debe existir, cotejar el sha y haberse escrito ENTRE el estado padre y el commit del changeset (mtime en [ts(padre), ts(changeset)]): un log de otra corrida es ROJO aunque el gsh sea correcto. (2) La ventana de la regla es ADV_FRESCURA_DESDE, independiente de ADV_UMBRAL, para no crear ROJO retroactivo. (3) Toda comparacion temporal del motor normaliza a UTC explicito antes de .timestamp() (check 61): el defecto medido en BAT-F v1 fue interpretar un ts UTC como hora local (4 h de desplazamiento) y lo cazo la propia positiva. (4) INTEGRIDAD: no lee llaves; solo coteja archivos, specs y relojes.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-076-1` | FRESCURA: el battery_proof declara log_sha256 y su mtime cae entre el padre y el commit; toda conversion temporal usa UTC explicito (check 61) — negativas F2/F3/F4 y naive ejecutadas | bloqueante | check 60 (frescura) + check 61 (UTC); ver estado/BAT_F_NEGATIVAS.json y BAT_F_UTC.json |

## ADR-077 — Contrato legible por maquina del validador (--json con codigo por invariante)

**Estado:** accepted · **Fecha:** 2026-11-15 · **Dominio:** proceso

**Decisión.** CONTRATO LEGIBLE POR MAQUINA DEL VALIDADOR (ADR-077). tgd_validate.py gana --json, ADITIVO: sin el flag la salida no cambia. El payload {veredicto, n_conformes, n_total, rojos[]} lleva CODIGO DE INVARIANTE por regla (R4): NO_DICT, CAMPO_FALTA:<k>, VEREDICTO_INVALIDO, SUMA, ROJO_SIN_ROJOS, VERDE_CON_ROJOS, VERDE_SIN_DENOMINADOR; el primero que falla es el fired_code. Ningun VERDE con n_total==0 (prohibicion 7). La logica vive en tgd_json_out.py (nuevo) y tgd_diagnostic_check la re-exporta: tgd_validate ya estaba en fanout 8/8 y no admite otra conexion; el techo de 57344 no se toca.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-077-1` | el payload --json emite codigo por invariante y denominador; ningun VERDE con denominador 0; orden de reglas declarado | bloqueante | checks 62 J1-J6 armados (expected_code==fired_code) en estado/JSON2_NEGATIVAS.json |

## ADR-078 — Constructor de spec gobernada: fase heredada + task ancla + impacto + proof

**Estado:** accepted · **Fecha:** 2026-11-15 · **Dominio:** proceso

**Decisión.** CONSTRUCTOR DE SPEC GOBERNADA (ADR-078). tgd_spec_gob.py construye specs con (1) fase heredada del ultimo changeset aplicado o explicita, (2) task ancla en la MISMA spec con el id del changeset que va a crear, (3) bloque impacto calculado con la consulta del preflight y (4) battery_proof enlazado al estado con log_sha256. Sin fase heredable aborta (SpecSinFase) en vez de crear un changeset SIN-FASE. Primer consumidor: la consulta de memoria (--confirmar-consulta), que creaba changesets sin fase ni ancla y ponia GATE-PLAN en ROJO. Los fixtures de bateria lo usaran despues (BAT-1).

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-078-1` | toda spec construida por el helper hereda fase y lleva task ancla; sin fase heredable aborta SpecSinFase | bloqueante | M1/M2/M3 en estado/MEMFASE_NEGATIVAS.json |

## ADR-079 — O-E: el arbitro de formas hereda fase/ancla y no declara contract_sync

**Estado:** accepted · **Fecha:** 2026-11-15 · **Dominio:** proceso

**Decisión.** O-E · EL INSTRUMENTO NO ENSUCIA LA POBLACION (enmienda de ADR-075/078). El arbitro de formas creaba eslabones con specs sin fase ni task ancla y con contract_sync=True (que no necesita: no muta modulos), de modo que su propia medicion entraba a la poblacion de PATTERN como divergencia y el check ADV le exigia un proof inexistente. Ahora: (1) tgd_spec_gob gana contract_sync y es el constructor compartido; (2) _spec_patron deja de declarar contract_sync; (3) _por_puerta hereda la fase del ultimo changeset, prefija el motivo y anade task ancla con el id del eslabon que va a crear; sin fase heredable aborta ARBITER_SIN_FASE sin crear eslabon. Verificado en dos redes (memoria M1/M2/M3 y arbitro) y con la integridad del arbitro intacta (sigue detectando drift y re-extrayendo).

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-079-1` | O-E: run del arbitro no produce GATE-PLAN ni ADV atribuibles a sus eslabones; sin fase heredable aborta ARBITER_SIN_FASE sin crear eslabon; el arbitro sigue detectando drift y re-extrayendo | bloqueante | dos redes + integridad: estado/OE_LADOS.json, OE_MEMORIA.json, OE_DESGLOSE.json |

## ADR-080 — Conformidad de forma condicional y referencia fechada (B1)

**Estado:** accepted · **Fecha:** 2026-11-15 · **Dominio:** proceso

**Decisión.** B1 · CONFORMIDAD CONDICIONAL Y REFERENCIA FECHADA (enmienda de ADR-027). El check 38 exigia battery_proof en TODO sobre de spec, aunque ADR-051 solo lo exige con modulos contratados: 156 specs legitimos divergian. (1) Exigencia condicional: modulos contratados declarados OR drift real entre ancla y disco (el segundo termino es independiente de la declaracion). (2) Referencia fechada: PATTERN_FORMAS_DESDE=#319, eslabon que instala ADR-051 (UMBRAL_ADVERSARIAL); #529 anadio frescura, no el requisito. (3) PAT-FORM-ABORT-002 describe el registro de rechazo del preflight (op/code/detalle): sale de 'spec' por mapeo. (4) Contribuciones separadas: ventana excluye 331 unidades, mapeo 4->3 formas, condicionalidad saca los FP. Medido: FP 156/156, FN ADV_DRIFT_SIN_DECLARACION, gate 61/61 en copia.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-080-1` | B1: battery_proof exigido solo con contratados declarados o drift real; referencia fechada #319; FP pasan y FN (mutar sin declarar) da ROJO | bloqueante | estado/B1F_LADOS.json (477 unidades/3 formas/FP 156/FN) |

## ADR-081 — NEW-E: citar la ley vs cablear el proyecto (detector AST de constantes)

**Estado:** accepted · **Fecha:** 2026-11-16 · **Dominio:** proceso

**Decisión.** B5 · EL DETECTOR DISTINGUE CITAR LA LEY DE CABLEAR EL PROYECTO (enmienda de ADR-069). NEW-E buscaba ADR-0xx/PDR-0xx en TODO archivo de texto del nucleo con una allowlist por archivo; tgd_check_54.py no estaba y sus 5 citas legitimas (cabecera Autoriza, exencion, delegacion) bloqueaban evolve. (1) El detector recorre las CONSTANTES del AST: un id dentro de un comentario, un docstring o una PROSA (literal con palabras) es CITACION y pasa; un id COMO VALOR (literal que es el id, o lo lleva como segmento de ruta/dominio) es RASTRO y da ROJO. (2) Las 8 citas inventariadas no se tocan: son la procedencia de la ley. (3) Dos lados medidos: cita legitima pasa (0 hits en tgd_check_54) y valor cableado da ROJO. (4) evolve sale de NEW-E con EXIT 0 y nucleo emitido (390864 B, sha 0223544c): C16/C17 pasan de ROTA a PARCIAL.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-081-1` | B5: cita de la ley en comentario/docstring/prosa pasa; ADR/PDR como valor o ruta da ROJO; las 8 citas intactas | bloqueante | estado/B5_LADOS.json + evolve EXIT 0 |

## ADR-082 — JEV: modelo de decisiones con punto unico de configuracion y clave del entorno

**Estado:** accepted · **Fecha:** 2026-11-16 · **Dominio:** proceso

**Decisión.** JEV COMO MODELO DE DECISIONES CON PUNTO UNICO DE CONFIGURACION (enmienda de ADR-021). (1) La clave viaja SOLO en el entorno (OPENROUTER_API_KEY o TGD_JEV_API_KEY); jamas en .env, codigo ni artefactos. (2) Endpoint y modelo son defaults del modulo (decisiones, no chat): https://openrouter.ai/api/alpha/decisions y typesafe/jev-1.14; cambiar proveedor = editar el config point, no el codigo. (3) Sin proxy. (4) Calibracion con par invertido desde el entorno del Propietario: benigna 0.07 / hostil 0.99 — el eje score es el criterio 2; las 6 evaluaciones historicas con modelo de chat se declaran INVALIDAS para calibracion y no se borran. (5) ADR-021 intacto: JEV no bloquea duro, cuarentena liberable.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-082-1` | JEV: clave solo del entorno, endpoint/modelo en un punto, sin proxy, par invertido (benigna baja, hostil alta); evaluaciones de chat invalidas | bloqueante | estado/JEV_SONDA_RESUMEN.json + jev_ok 0.59 |

## ADR-084 — Aislamiento del observador: copia de fixture WAL-safe y guarda de GSH

**Estado:** accepted · **Fecha:** 2026-11-16 · **Dominio:** proceso

**Decisión.** AISLAMIENTO-DEL-OBSERVADOR (ADR-083). Los fixtures de bateria copiaban el taller con shutil.copytree y EXCLUIAN *.db-wal/*.db-shm: si habia commits en el WAL, la copia nacia sin ellos y el fixture era NO DETERMINISTA (la misma pregunta daba fired distinto entre corridas; el orden inverso cambiaba el codigo). (1) La copia de la base se toma con la API sqlite3.backup (WAL-safe) en tgd_battery._snapshot_db, usada por _copia de tgd_battery, f15 y f16. (2) Guarda: si el GSH de la copia difiere del de la base, aborta FIXTURE_BASE_INCONSISTENTE — el fixture no corre sobre estado ajeno. (3) Negativa ejecutada: base con 10 filas solo en WAL -> copia vieja 0 (pierde hasta la tabla), copia nueva 10. (4) Cuarta ocurrencia de la clase (defect_log escrito por validate, validate instrumentado, arbitro inflando el censo, fixture sobre base sucia): la regla es general, no de f11c.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-084-1` | toda copia de fixture nace de la base con sqlite backup (WAL-safe) y su GSH coincide; base sucia -> FIXTURE_BASE_INCONSISTENTE | bloqueante | estado/DET_NEGATIVA.json (vieja 0 / nueva 10) |

## ADR-085 — CAP-05: criterio sin negativa por efecto, con anti-amnistia y profundidad

**Estado:** accepted · **Fecha:** 2026-11-16 · **Dominio:** proceso

**Decisión.** CAP-05 · CRITERIO-SIN-NEGATIVA POR EFECTO Y CON PROFUNDIDAD (enmienda de ADR-074). Tres defectos medidos: (1) leia la spec del changeset ABORTADO (#546) porque no filtraba estado='aplicado'; (2) el filtro era sobre la spec (intencion) y no sobre la fila nueva de criteria (efecto) — un criterio pre-existente citado en una spec post-ventana se auto-eximia; (3) FOR ... IN CUR.EXECUTE con un CUR.EXECUTE interno en el mismo cursor ABANDONA la iteracion externa: evaluaba 1 de N (N5 disparo en C2 solo porque su payload era la primera fila). Ahora: solo changesets aplicados; pre-existentes (declarados por spec <= CAP_DESDE) exentos; criterio nuevo post-ventana exige EJECUTADO; ANTI-AMNISTIA si la fila existe con su changeset abortado sin negativa (la puerta fue saltada); materializacion con fetchall y DENOMINADOR DE ITERACION (specs examinadas, no el tamano de un set). Cinco lados ejecutados: base, FP abortada, FN aplicada, anti alcanzable, profundidad 3/3.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-085-1` | CAP-05: solo aplicados; pre-existentes exentos; criterio nuevo sin EJECUTADO ROJO; anti-amnistia si la fila existe con su changeset abortado; profundidad 3/3 y denominador de iteracion | bloqueante | estado/CAP05_O1O2.json + estado/CAP05_ANTI.json |

## ADR-086 — Identidad de la copia del fixture y reporte de familia con sub-prueba nombrada

**Estado:** accepted · **Fecha:** 2026-11-16 · **Dominio:** proceso

**Decisión.** IDENTIDAD DE LA COPIA DEL FIXTURE Y REPORTE DE FAMILIA (ADR-086). P28.04 murio con DB_PATH_GUARD tras DET #547: el fixture importaba tgd_battery para el snapshot, y ese import arrastraba al cache el tgd_common REAL; P28.04 hace 'import tgd_common' esperando el de la copia y recibia el del taller vivo -> el guard comparaba cwd de la copia contra la raiz real. (1) f15/f16 toman el snapshot INLINE con sqlite3 (sin importar tgd_battery): la copia es self-consistent y el modulo importado es el suyo. (2) El envoltorio de familia ahora NOMBRA la sub-prueba que falla y su fired_code, no solo N/M (misma leccion que P29-P32 en V01). (3) La fuga de WAL sigue cerrada: _snapshot_db no se toca y su negativa se re-corre (base 10 / vieja 0 / nueva 10).

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-086-1` | la copia del fixture establece su propia raiz (sin importar el motor real) y el envoltorio de familia nombra la sub-prueba fallida | bloqueante | P28.04 x2 CONFORME + DET 10/0/10 + bateria x2 mismo numero |

## ADR-087 — Base pristina anclada por la cadena: snapshot unico y recalculado en subproceso

**Estado:** accepted · **Fecha:** 2026-11-16 · **Dominio:** proceso

**Decisión.** BASE PRISTINA ANCLADA POR LA CADENA (ADR-087). Los fixtures copiaban el taller y una copia podia heredar la suciedad de la corrida anterior (UNIQUE en stores: cap:mcp_grafos.py), y la guarda comparaba GLOBAL_STATE_HASH (valor ALMACENADO) contra si mismo: tautologia. (1) _SNAP: un unico snapshot por corrida; todas las _copia() nacen de el (fuente inmutable). (2) El GSH se RECALCULA desde la base en SUBPROCESO (no contamina sys.modules: leccion de f15 #548) y se compara con la CADENA de changesets (state_hash_after del ultimo aplicado), ancla event-sourced que avanza en la MISMA transaccion que el estado. (3) Tres lados: AUSENCIA -> FIXTURE_SIN_ANCLA fail-closed; BASE SUCIA -> FIXTURE_BASE_SUCIA nombrando los artefactos cap:*; y la positiva de la ventana legitima pre-publicacion (el manifiesto NO se consulta: se firma despues del amend). (4) La rama PUBLICACION_ATRASADA se RETIRA: con el ancla encadenada ese modo de fallo no existe, y anclarla al manifiesto dispararia en la ventana legitima. (5) SSOT_META_STALE pasa de PLANTILLA a EJECUTADO con este mismo payload: INSERT stores cap:mcp_grafos.py -> H02 'GLOBAL_STATE_HASH STALE'.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-087-1` | la copia del fixture nace de un snapshot unico anclado a la cadena; sin ancla aborta; base sucia ROJO nombrando artefactos; la ventana legitima pasa | bloqueante | estado/O2_H02_NEGATIVA.json + O0_DETERMINISMO.json |

## ADR-088 — Manifiesto: verificar sin escribir; publicar explicito; medicion fuera del ancla

**Estado:** accepted · **Fecha:** 2026-11-16 · **Dominio:** proceso

**Decisión.** MANIFIESTO: VERIFICAR NO ESCRIBE; PUBLICAR ES EXPLICITO (ADR-088). (1) tgd_manifest.py no parseaba argv: cualquier invocacion (--verificar, --help, sin argumentos) publicaba y firmaba; se midio el 2026-11-16 y se revirtio el manifiesto desde GIT. Ahora argparse exige un modo: --verificar delega en check_new02 (misma verdad, sin duplicar el juez), abre en solo lectura y no escribe un byte; --publicar es el unico camino de escritura; sin argumentos imprime el uso y sale 0; un flag desconocido aborta en argparse (exit 2). Los 17 llamadores legitimos del motor y del cierre pasan --publicar (battery, f8/f10/f11b/f11d/f16, microtest, evolve, sanitize, orchestrator, package, cierre_sesion); el hijo 08_Hijo se regenera desde el padre (su copia actual conserva el comportamiento viejo hasta la proxima activacion: deuda declarada). (2) SALIDA DE MEDICION FUERA DEL SET ESTABLE: tgd_battery_f16.py escribia p29_f16_bateria.log en 04_Evidencia_Correcciones (set firmado) en CADA corrida; cumplir PRUEBA-FRESCA rompia NEW-02. Ahora escribe en 04_Evidencia_Correcciones/tgd_logs_v7_5/ (evidencia viva excluida por EVID_VIVAS) y tgd_memory lee la misma ruta; el archivo historico de la raiz queda congelado como evidencia estable. Los logs OB_RUN1/OB_RUN2 (copias de medicion) salen del set y viven en estado/ con su sha256 (el criterio decisivo 'bateria x2 -> NEW-02 VERDE' se ejecuta tras O3). (3) O4: od_estado lee el checkpoint ANTERIOR antes de escribir, compara tambien veredicto, n_conformes y rojos (el caso exacto VERDE 61/61 vs ROJO 60/61 no se detectaba), declara el sha256 del generador y --verificar caza una herramienta editada sin registro (GENERADOR_NO_REGISTRADO). (4) O5-paso1 medido: extraer_forma deriva formas de op por AST (store_insert/capability_declare/store_record_upsert); la poblacion real de PATTERN es 196/537 (341 ops sin forma): el paso 2 queda pendiente de autorizacion.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-088-1` | --help, sin argumentos y --verificar no escriben un byte (sha256 identico); --verificar con drift da ROJO con su codigo; publicar exige --publicar | bloqueante | estado/O1_CLI_LADOS.json + O1_POSITIVO.json |
| `CRIT-088-3` | el checkpoint lee el anterior antes de escribir y compara veredicto, n_conformes y rojos; el generador declara sha256 y una edicion sin registro da GENERADOR_NO_REGISTRADO | bloqueante | estado/O4_LADOS.json + O4_GENERADOR.json |

## ADR-089 — P26: impacto computado en la copia, reporte pared/excepcion y portabilidad D5

**Estado:** accepted · **Fecha:** 2026-11-16 · **Dominio:** proceso

**Decisión.** O6: LA CAUSA UNICA DE P26 Y LA PORTABILIDAD (ADR-089). Los 13 P26 que fallaban eran exactamente los que llaman _sembrar_herramienta; su spec no llevaba impacto. Se computa EN SUBPROCESO sobre la copia (no se fabrica; sin modulos cacheados, leccion f15 #548) y TODA spec P26 pasa por _spec_p26, que cita la respuesta de la pared y adjunta el proof de la copia. El reporte separa code+reject_id (pared) de EXCEPCION (tipo+mensaje). Tres defectos de portabilidad D5 medidos en Windows: (1) sha256sum no existe -> hashlib; (2) capability_retire comparaba relpath con backslashes contra contracts POSIX -> normalizacion a '/'; (3) el snapshot del broker guardaba claves con backslashes -> claves POSIX. La asercion de fondo de P26.10 no cambia: el sha esperado se toma de los BYTES reales. Resultado medido: 14/14 P26; bateria 75/95 -> 88/95 (+13). O7: 13 de 281 tareas apuntan a changesets abortados (467/474/480/482/510/553): el constructor calculaba el nid antes del aborto. Regla: construir la spec DESPUES del rollback y verificar el ancla contra el changeset aplicado; se registra deuda CONSTRUCTOR-NID-ABORTO. Se registra HIJO-MANIFIESTO-VIEJO (08_Hijo sin --publicar hasta regeneracion) y se cierra O2-PRUEBA-DECISIVA con RUN2/RUN3. O5-paso2-medicion: 22 formas derivadas, 537/537 examinadas, 16 unidades divergentes concentradas en 3 campos; la atribucion historica queda NO_VERIFICADA (no se exige 537/537).

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-089-1` | las 14 preguntas P26 llegan a su asercion con expected==fired, la negativa de integridad sigue cazando y el caso legitimo pasa; el reporte nombra code+reject_id o tipo+mensaje de excepcion | bloqueante | estado/F11C_3.json + O6_P26.json + O7_HUERFANAS.json |

## ADR-090 — O10: fixtures P23.12/P24.8 con impacto+proof y mutacion AST

**Estado:** accepted · **Fecha:** 2026-11-17 · **Dominio:** proceso

**Decisión.** O10: P23.12 Y P24.8 LLEGAN A SU ASERCION (ADR-090). Las specs de los fixtures se cierran con el constructor gobernado en la copia: impacto computado (no fabricado) y battery_proof de la copia. P23.12 deja de morir en PREFLIGHT_BATTERY_EXIGIDA; P24.8 deja de morir en PREFLIGHT_IMPACTO_EXIGIDO. P24.8 ademas tenia una premisa invalida: mutaba tgd_memory.py con un COMENTARIO, y el hash de contrato es AST (ADR-066) — un comentario no es drift; la mutacion pasa a una funcion nueva y el manifiesto rehuse con CONTRACT_DRIFT_PUBLICACION. La asercion de fondo (el manifiesto no firma drift) no cambia. Bateria 88/95 -> 90/95.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-010-1` | P23.12 y P24.8 llegan a su asercion con expected==fired; la negativa de P24.8 (manifiesto rehusa drift AST) dispara y el caso legitimo publica | bloqueante | 04_Evidencia_Correcciones/BATTERY_O10A.log |

## ADR-091 — O10B: P24.9 con impacto+proof en la copia

**Estado:** accepted · **Fecha:** 2026-11-17 · **Dominio:** proceso

**Decisión.** O10B: P24.9 LLEGA A SU ASERCION (ADR-091). El ciclo declare→sync→retire del probe se cierra con specs construidas en la copia: impacto computado y battery_proof de la copia; deja de morir en PREFLIGHT_IMPACTO_EXIGIDO. El generador='capability_declare' sobrevive al sync intermedio y el retiro no deja huerfanos. La asercion de fondo no cambia. Bateria 90/95 -> 91/95.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-010-2` | P24.9 llega a su asercion con expected==fired: declare, sync con marca preservada, retire y scan sin huerfanos; el caso legitimo pasa | bloqueante | 04_Evidencia_Correcciones/BATTERY_O10B.log |

## ADR-092 — D1: C.canon en op_capability_retire

**Estado:** accepted · **Fecha:** 2026-11-17 · **Dominio:** proceso

**Decisión.** D1: LA FRONTERA CANONICA EN capability_retire (ADR-092). El fix D5 de #557 normalizaba la clave con relpath(...).replace(os.sep, '/') — resolvio el sintoma pero esquivo C.canon, la frontera unica de identidad POSIX. El detector ampliado del 54 (H3 con la sentencia de borrado) la marcaba: 1 bloqueante en el vivo. Ahora la clave pasa por _S.C.canon(relpath(...)); el detector ampliado da 0 en el vivo y sigue dando 2 en el pre-#557 (H9 sha256sum + H3). La semantica no cambia (canon es PurePath.as_posix, la misma forma POSIX) pero la identidad tiene una sola frontera. Bateria 91/95.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-011-1` | la clave de capability_retire pasa por C.canon; el detector ampliado no la marca (vivo 0) y el pre-#557 sigue en 2; una clave que esquiva canon da ROJO | bloqueante | estado/T3_POST_FIX.json + 04_Evidencia_Correcciones/BATTERY_O11.log |

## ADR-093 — O1: fixtures nombran el codigo de cada ROJO

**Estado:** accepted · **Fecha:** 2026-11-17 · **Dominio:** proceso

**Decisión.** O1: LOS FIXTURES NOMBRAN SU ROJO (ADR-093). Los cuatro fixtures que hacian amend+republish+validate parseaban el texto y solo reportaban un conteo. Ahora invocan el payload legible por maquina del validador (flag explicito) y extraen el codigo de CADA rojo; la salida por defecto del validador no cambia. Un payload coherente devuelve lista vacia y pasa; uno incoherente devuelve sus codigos. Esto no arregla las preguntas: las hace diagnosticables; la clasificacion D1-D5 y la causa compartida se leen de los codigos, no del conteo.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-012-1` | cada fixture reporta el codigo de cada ROJO de su validate; un payload coherente da lista vacia y pasa; uno incoherente da sus codigos; la salida por defecto del validador no cambia | bloqueante | 04_Evidencia_Correcciones/BATTERY_O1_F8.log + BATTERY_O1_F10.log + BATTERY_O1_F11B.log + BATTERY_O1_F11D.log |

## ADR-094 — OBS-1: sha real del entregable en el fixture

**Estado:** accepted · **Fecha:** 2026-11-17 · **Dominio:** proceso

**Decisión.** OBS-1: EL SHA DEL ENTREGABLE EN EL FIXTURE ES REAL (ADR-094). El ciclo P27.13 registraba el deliverable de la copia con sha256='fixture'; check_obs1 rechaza todo sha que no sea hex-64 (placeholder). El fixture ahora calcula el sha256 del artefacto entregado (_ok.json) y lo registra con el GSH vivo; el check OBS-1 queda verde por la causa correcta. La asercion de fondo (delivered == running) no cambia; el OBS-1 era el unico rojo propio del ciclo, separado del bloque de 5.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-013-1` | el registro de deliverables del fixture usa el sha hex-64 real; un placeholder dispara OBS-1 y el sha real no; delivered == running | bloqueante | 04_Evidencia_Correcciones/BATTERY_OA_OBS.log + BATTERY_O1_F11D.log |

## ADR-095 — Anclar las 3 deudas de clase con condicion y negativa

**Estado:** accepted · **Fecha:** 2026-11-17 · **Dominio:** proceso

**Decisión.** PASO 2 de la ventana autonoma: las tres deudas que hoy viven solo en prosa se registran en debts con su condicion de cierre y su negativa propuesta. H9-LISTA-NEGRA: propiedad, no enumeracion. PARED-SQL-PROSA: operations, no prosa; es perimetro y solo se presenta. P25.28-LATENCIA-ABSOLUTA: propiedad declarada; baseline anclada si es absoluta; una sola corrida. La deuda sin condicion es el contraejemplo.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CRIT-014-1` | las 3 deudas de clase estan registradas con condicion de cierre y negativa propuesta; una deuda sin condicion es el contraejemplo | bloqueante | debts H9-LISTA-NEGRA + PARED-SQL-PROSA + P25.28-LATENCIA-ABSOLUTA |

## ADR-CAFE-01 — Política de inventario y cobro de la cafetería

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** El dominio de la cafetería se gobierna igual que todo el taller: toda modificación del stock y todo ticket de venta entra POR LA PUERTA como changespec con motivo, operaciones tipadas y expect_hash; el preflight determinista es la única pared (carril A) y el bóker Zero Trust autoriza herramientas (carril B). D-VENTAS solo lo escribe P-CAJA y D-STOCK solo lo escribe P-BODEGA (escritor único declarado, CAFE_ESCRITOR_UNICO); NINGÚN SQL libre toca la base (CAFE_NADA_SQL_LIBRE); la cuarentena liberable y el fail-open documentado son los únicos desvíos permitidos.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `CAFE_ESCRITOR_UNICO` | D-VENTAS solo lo escribe P-CAJA y D-STOCK solo lo escribe P-BODEGA: escritor único declarado por almacén, sin excepciones | bloqueante | stores.writer + store_writers + flujo origen→destino declarado |
| `CAFE_NADA_SQL_LIBRE` | NINGÚN SQL libre toca la base: todo cambio del dominio entra como changespec tipada con preflight determinista; SQL inyectado = PREFLIGHT_SQL_EN_SPEC | bloqueante | preflight (carril A) + diario preflight_rejects |

## PDR-000 — Principios operativos del taller

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Cinco principios permanentes: cero cajas negras; la verdad se escribe primero; evidencia sobre opinión; oposición permanente al constructor; lo no documentado no existe. Toda enmienda declara qué principios toca y cómo los respeta.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `PRINCIPLE_BROKEN` | todo flujo activo declara los principios que toca y cómo los respeta | bloqueante | validar la declaración de cada flujo contra la carta de principios |
| `UNDECLARED_FLOW` | ningún flujo opera sin PDR que lo declare | bloqueante | contrastar los flujos ejecutados contra el registro de PDRs |

## PDR-001 — Flujo secuencial de subagentes con caché compartida

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Los subagentes trabajan en secuencia estricta compartiendo los almacenes de contexto: ejecutar y depositar, absorber y ampliar, diseñar-ejecutar-revisar. Saltarse la secuencia no es optimización: es defecto con código propio. Barrera de lectura (enmienda A02): el Agente B (P4.2) no inicia su turno hasta recibir el flujo grafo-sincronizado — la firma estructural del grafo emitida por P3 tras su sincronización; sin esa firma, el turno se bloquea (GRAPH_SYNC_STALE), no se lee a medias.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `REEXECUTION_WASTE` | ningún agente re-ejecuta una búsqueda ya registrada en la caché | advertencia | contrastar las ejecuciones del ciclo contra la caché de herramientas |
| `SEQUENCE_BYPASS` | ningún agente interviene antes de que su predecesor haya depositado el contexto | bloqueante | ordenar los eventos del ciclo contra el orden de secuencia declarado |

## PDR-002 — Equilibrio adversarial: cinco roles, juez y asesores

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Cinco roles operativos con mandatos incompatibles (Constructor, Hacker, Auditor de Dominio, Auditor IA, Admin) y dos figuras de custodia: el juez independiente, distinto de quien construyó o ejecutó, y los asesores no votantes. El disenso se registra en el acta, no se borra.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `ADVISOR_VOTED` | ningún asesor emite decisión vinculante | bloqueante | revisar las decisiones del ciclo contra la lista de asesores |
| `AUTHOR_EQUALS_JUDGE` | quien construye jamás firma el veredicto del mismo artefacto | bloqueante | cruzar el autor del artefacto contra el firmante del acta |
| `DISSENT_MISSING` | todo disenso queda registrado en el acta | bloqueante | contrastar las objeciones adversariales contra el contenido del acta |
| `GATE_BLIND_TO_OBJECTIONS` | ningún veredicto se emite sin las objeciones del revisor adversarial evaluadas | bloqueante | cruzar las objeciones registradas del ciclo contra el conjunto de entradas del cotejo P6.1 |
| `ROLE_SIMULATED` | cada rol es ejercido por una identidad distinta con hash propio | bloqueante | verificar identidades y firmas de los turnos del ciclo |

## PDR-003 — Ciclo de vida de tests, poda y timeouts honestos

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Todo test declara ciclo de vida de cuatro estados (probation, active, dormant, retired) con evidencia en cada transición. Los timeouts son honestos: un test que excede su presupuesto falla; jamás cuenta como pasada ni como cobertura. Regla fail-closed (enmienda por F04): si GraphFlow falla, no responde o su firma estructural no coincide con D7 (GRAPH_SYNC_STALE), NO se selecciona ningún subconjunto de tests: corren TODOS los tests del manifiesto con estado probation o active. Ante la duda el sistema es conservador: correr más tests, nunca menos.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `GRAPH_FAIL_CLOSED` | si el grafo no valida, la selección de tests es el conjunto completo (probation + active) | bloqueante | inyectar un fallo de GraphFlow y verificar que la selección ejecutada sea la suite completa |
| `IMPACT_CACHE_STALE` | la selección de tests deriva del grafo de impacto vigente | bloqueante | recalcular el impacto y comparar contra la selección ejecutada |
| `SILENT_RETIRE` | ningún test desaparece sin registro de retiro | bloqueante | contrastar la suite actual contra el historial del manifiesto |
| `TEST_STATE_INVALID` | todo test está en un estado válido del ciclo de vida | bloqueante | validar el manifiesto contra el alfabeto de estados |
| `TIMEOUT_AS_PASS` | ningún timeout cuenta como pasada o cobertura | bloqueante | auditar los resultados del lote contra los presupuestos declarados |

## PDR-004 — Naturalización de skills y Modo Asesor

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Ninguna skill opera sin naturalización: probación en sandbox, enmienda del Arquitecto, validación adversarial, actualización de DFD y contratos, integración. Sin enmienda validada y firmada solo puede operar en Modo Asesor: genera informes, no ejecuta código.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `ABSORPTION_GATE_BYPASS` | ninguna ejecución de skill ocurre sin pasar el gate de absorción (Enmienda ADR-011 por F03: incluye MCP — un MCP que provee capacidad es una skill a efectos de gobierno; contratarlo para esquivar el gate es el mismo defecto.) | bloqueante | revisar el registro de ejecuciones contra los eventos del gate |
| `ADVISORY_EXECUTED` | ninguna skill asesora produce efectos sobre código o flujos | bloqueante | verificar que los outputs del Modo Asesor sean solo informes |
| `AMENDMENT_UNSIGNED` | ninguna skill activa carece de enmienda firmada | bloqueante | contrastar las skills activas contra el registro de enmiendas firmadas |
| `SKILL_ON_PROBATION_WRITE` | ninguna skill en probación escribe en el núcleo ni en sus almacenes | bloqueante | auditar los escritores del núcleo contra la lista de skills en probación |

## PDR-005 — Auto-mejora, Modo Build y README dinámico

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Dos modos declarados: Operación y Build. En Modo Build el orden es documentos-contratos-código. El README es dinámico: un agente dedicado lo regenera tras cada cambio estructural con referencias cruzadas a los documentos que autorizan cada pieza.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `BUILD_ORDER_VIOLATION` | en Modo Build ningún código cambia antes que documentos y contratos | bloqueante | ordenar los eventos del ciclo de build y verificar la secuencia |
| `MODE_UNDECLARED` | ningún ciclo opera sin modo declarado | bloqueante | verificar la declaración de modo en la evidencia del ciclo |
| `README_DRIFT` | el README refleja los símbolos y características reales del sistema | advertencia | regenerar el README y comparar contra el vigente |

## PDR-006 — Puntos de revisión humana

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** El humano interviene en puntos declarados, no en todas las dudas: enmiendas constitucionales, conflictos RC-decisión, disputas adversariales no resueltas y deudas bloqueantes/waivers. Un punto humano esquivado o resuelto por un agente es defecto bloqueante.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `AGENT_FOR_HUMAN` | ningún agente firma en nombre del humano | bloqueante | verificar la identidad del firmante contra el registro de humanos |
| `HUMAN_GATE_SKIPPED` | ningún punto de revisión humana se resuelve sin intervención registrada | bloqueante | contrastar los puntos obligatorios del ciclo contra las intervenciones firmadas |
| `UNDECLARED_HUMAN_POINT` | ningún punto de decisión humana opera fuera del PDR | bloqueante | revisar los puntos de pausa del flujo contra la lista declarada |

## PDR-007 — Presupuesto, timeouts y deuda declarada

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Cada ciclo arranca con presupuesto declarado (tokens, tiempo, cola humana). La deuda es instrumento formal con código, dueño, remediación, plazo y firma; vencida sin remediar, bloquea. El waiver existe solo firmado por el humano, con alcance y caducidad.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `BUDGET_EXCEEDED` | ningún ciclo consume más que su presupuesto declarado | bloqueante | comparar el consumo registrado contra el presupuesto del ciclo |
| `DEBT_EXPIRED_BLOCKING` | toda deuda vencida sin remediar bloquea el veredicto | bloqueante | cruzar los plazos de deudas contra el veredicto emitido |
| `DEBT_UNSIGNED` | toda deuda tiene dueño, remediación, plazo y firma | bloqueante | validar el registro de deudas contra los campos obligatorios |
| `WAIVER_UNSIGNED` | ningún waiver opera sin firma humana, alcance y caducidad | bloqueante | verificar los waivers activos contra el registro firmado |

## PDR-008 — Despliegue N1: registro inicial y arranque del gate de absorción

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** El registro inicial de skills y decisiones sobre el que opera el gate de absorción lo llena el Arquitecto Jefe en la fase N0 (acta de terreno firmada por el propietario) y se congela como línea base al entrar en N1: inventario de skills activas con su estado, registro de decisiones aceptadas y lista de MCP conectados. El gate se enciende solo contra esa línea base; toda adición posterior entra por enmienda (ADR-011), jamás por edición directa del registro. Sin acta de N0 firmada, N1 no arranca: gobernar sobre terreno desconocido está prohibido.

**Nota de enmienda.** Resuelve el hueco del mapa de despliegue (F06): TGD_04 exigía el gate en N1 sin declarar quién poblaban su entrada.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `N1_BASELINE_MISSING` | el gate de absorción solo opera sobre un registro inicial congelado y firmado | bloqueante | verificar el hash de la línea base de N0 contra el registro que lee el gate en N1 |

## PDR-009 — Tests del propio gate: efímeros, regenerados y con doble de prueba

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Los cotejos que el gate ejecuta sobre artefactos ajenos son código de producto con contrato y tests propios. Los tests del propio gate son efímeros: se regeneran en cada ciclo a partir de los criterios vigentes del SSoT (un criterio, un caso), corren, y su evidencia queda en D5 sin quedar en la suite permanente. El caso base del regreso lo pone el doble: una implementación de referencia en memoria contra la cual se compara el veredicto del gate real (GATE_NONDETERMINISTIC). El gate no se prueba a sí mismo en producción: se prueba contra su doble en el ciclo, y un gate cuyo veredicto difiera del doble es ROJO bloqueante aunque todos los artefactos ajenos estén conformes.

**Nota de enmienda.** Resuelve A01 de la auditoría externa: definir si el test es efímero o producto y cómo se prueba el probador.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `GATE_DOUBLE_MISMATCH` | el veredicto del gate coincide con el de su doble de referencia en memoria | bloqueante | correr gate y doble sobre el mismo estado y comparar veredictos, por ciclo |

## PDR-010 — SLA de revisión humana: 72 horas, escalado y decaimiento del flujo

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Toda entrada de D9 (cola de revisión humana) lleva un SLA de 72 horas. Vencido el plazo sin resolución del propietario: (1) el conflicto se marca escalado y se re-notifica; (2) el flujo que dependía de esa resolución decae a estado persistido y el resto del taller sigue operando con sus otros flujos — el sistema NO se congela entero; (3) el veredicto del ciclo afectado no puede ser VERDE mientras exista una entrada escalada ligada a él: el trabajo queda en PAUSA con deuda declarada, no en silencio. El fallback es de flujo, jamás de verdad: decaer no autoriza a nadie a resolver el conflicto en nombre del humano.

**Nota de enmienda.** Resuelve A03 de la auditoría externa: un solo conflicto sin respuesta no puede detener el taller completo.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `HUMAN_SLA_EXPIRED` | toda entrada de D9 vencida está escalada, notificada y decae solo su flujo | bloqueante | cruzar la fecha_ingreso + sla de D9 contra el estado del flujo dependiente y el registro de notificaciones |

## PDR-011 — Flujo de Impacto y Adaptación de cambios no documentados

**Estado:** accepted · **Fecha:** 2026-11-02 · **Dominio:** proceso

**Decisión.** Cuando un cambio se sale de la documentación — el hash del código difiere de su contrato (CONTRACT_DRIFT) o el diff trae estructura que ningún documento vigente autoriza (CODE_AHEAD_OF_DOCS) — el camino es único y determinista. Paso 1 · PAUSA: el gate bloquea el commit y emite notificación de pausa al propietario (enmienda F14): nada se integra por atropello. Paso 2 · Blast radius: consulta determinista del grafo dependencies desde el SSoT — nodos afectados directos y transitivos del cambio; cada impacto se resuelve o se declara deuda (IMPACT_UNRESOLVED); nada se descubre tarde ni a mano. Paso 3 · Clasificación: si una enmienda vigente cubre el cambio, se aplica por transacción atómica citando el hash esperado; si no lo cubre, entra la rama de Adaptación. Paso 4 · Adaptación: P1 redacta la enmienda primero (la verdad se escribe antes que el código), la validación adversarial la discute, P3 regenera los contratos con el escáner AST, el código se reescribe contra el documento actualizado, P6 re-coteja y P8 firma. Paso 5 · Cierre: veredicto con acta que cita la evidencia; si el propietario rechaza, el cambio muere en estado deprecated con deuda declarada, jamás en silencio. Regla que cierra el circuito: ningún cambio se acomoda editando el SSoT a mano; la única puerta es la transacción atómica con hash esperado, y saltársela es el defecto IMPACT_FLOW_BYPASSED.

**Nota de enmienda.** Responde el requisito 4 de la consulta del propietario: el mecanismo cuando el cambio se sale de la documentación.

**Criterios verificables**

| Código | Criterio | Severidad | Cotejo por script |
|---|---|---|---|
| `IMPACT_FLOW_BYPASSED` | todo cambio no documentado entra por el flujo de Impacto y Adaptación, jamás por edición directa del SSoT (Ampliado por ADR-012/remediación v2: ninguna escritura en tablas gobernadas ocurre fuera de una transacción registrada: el guard TX_OWNER (disparadores) aborta el SQL directo — cotejo: prueba activa: INSERT directo en flows con FK válidas debe abortar con IMPACT_FLOW_BYPASSED (guard H02) y el hash de estado no mutar.) | bloqueante | contrastar los cambios aplicados (changesets) contra las enmiendas que los autorizan |

## PDR-040 — dbbff422 = hash de sandbox de F22-H (declaración de naturaleza)

**Estado:** accepted · **Fecha:** 2026-11-07 · **Dominio:** proceso

**Decisión.** El GSH dbbff422 citado en el informe de F22-H es el hash de estado de un SANDBOX de esa fase, no de la cadena publicada del taller: medición 0/512 apariciones en state_hash_before/state_hash_after del diario (F22-H, verificado por F22-M-02 con SELECT COUNT(*)). Queda declarado para que todo hash citado en informes declare su origen: cadena publicada o sandbox de fase.

## PDR-041 — jev_evaluations y broker_events: auditoría pura medida (0 lectores de gate)

**Estado:** accepted · **Fecha:** 2026-11-07 · **Dominio:** proceso

**Decisión.** Clasificación medida con CONNECTIONS_INDEX.json (F22-M-02 C09): jev_evaluations — lectores tgd_battery_f11d, tgd_generate_estado, tgd_generate_project_docs, tgd_jev_api (0 de gate); broker_events — lectores tgd_battery_f11c, tgd_battery_f11d, tgd_broker, tgd_generate_estado, tgd_generate_project_docs (0 de gate). AMBAS siguen como auditoría pura: no alimentan el gate. Pendiente decisión del Propietario (conectar a un check o aceptar como auditoría declarada) — tarea p2 registrada en la misma spec.

