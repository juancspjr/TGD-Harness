# Auditoría de calidad de gobernanza · qué falta y qué no coincide con la realidad

Fecha: 2026-12-11 · Alcance: **evaluación sin implementar arreglos** (los
arreglos se proponen por hallazgo, en slices posteriores autorizados).
Método: medición read-only sobre BD viva + filesystem + herramientas del
motor (`tgd_validate --json`, `tgd_proceso`, `tgd_dataset_health`,
`tgd_encoding_check` vía proceso). Toda cifra lleva comando o conteo SQL;
lo no medido se marca NO_MEDIDO. Script de medición:
`estado/BATOPT_EXP/auditoria_calidad.py` (+ refinamiento en sesión).

Estado base verificado: validate **72/72 VERDE** (GSH `fd842d95…`),
batería FINAL20 **109/109**, motor activo (gateway 7433 responde
`/api/status`; UI 7431 sirve). La auditoría no encontró falsos verdes:
encontró **techos al límite, dos módulos huérfanos reales, superficie
HTTP sin consumidor, una acción de motor invisible como tal, y palabras
que significan dos cosas a la vez** («patrones» 30≠89).

## A · Estructura del motor (96 módulos)

**Fortalezas medidas:** los 96 módulos tienen contrato AST en `contracts`
(0 sin contrato); núcleo instalador == vivo en motor (96/96 sha) y en
frontend (0 diferencias); `AGENTS.md` derivado coincide con el GSH vivo.

| # | Hallazgo | Evidencia | Severidad |
|---|---|---|---|
| A1 | **8 módulos a >94% de su techo**; `tgd_telemetry.py` a **9 bytes** del límite (57335/57344, 100,0%). Siguen: battery 99,4%, validate 98,8%, battery_f11d 98,7%, preflight 98,6%, checkpoints 97,8%, checks_v2 96,7%, diagnostic_check 94,5% | `contracts.limite_tamano` vs tamaño real | **Alta** — cualquier edición aborta; el patrón vigente es subir el techo declarado (S3/F4b/F6) en vez de descomponer |
| A2 | **2 huérfanos reales**: `tgd_cycle_audit.py` (4.296 B) y `tgd_delivery.py` (4.344 B) — sin `main` y sin importadores en el árbol. Otros 25 «sin importadores» son entrypoints CLI legítimos (tienen `main`) | AST + grep de imports | Media — candidatos a retiro por puerta o a adopción; hoy son peso muerto contratado |
| A3 | 61 módulos sin caso de batería que los nombre literalmente (cobertura indirecta vía validate completo en copias) | grep en `tgd_battery*.py` | Media — no hay mapa módulo↔caso; la regresión por módulo se detecta tarde (validate total) |
| A4 | `DEUDA-FRONTEND-NODE-CONTRACT` ya abierta lo confirma: el contract_scan es AST de Python; gateway/checker Node (server.mjs, vistas) **sin contrato de forma** — el frontend gobierna por sha en `store_records`, no por forma | debts + ausencia en contracts | Media (ya rastreada) |

## B · Lógica de gobernanza

| # | Hallazgo | Evidencia | Severidad |
|---|---|---|---|
| B1 | 9 deudas abiertas rastreadas (custodia, identidad de operador, historia NULL 110, techos…) — la lista coincide con lo declarado en HANDOFF | `debts` estado≠cerrada | Informativa (sano) |
| B2 | 219 decisiones sin proponente/evaluador — **históricas pre-firma**; el check solo exige post-umbral (#316) | SQL | Baja/declarada — pero el dataset aprende de ellas como si fueran iguales |
| B3 | 110 hallazgos sin veredicto (DEUDA-V8-HISTORIA-NULL) y 21 tareas sin changeset — ruido ya declarado en salud del dataset | SQL + `tgd_dataset_health` | Baja (declarada) |
| B4 | 5 propuestas de patrón **pendientes** y 17 excepciones activas (35 filas en registro: 17 activas/17 superseded/1 retired) | SQL | Media — lo pendiente sin árbitro vence por TTL_PAR en silencio al expirar |
| B5 | Cobertura por check NO_MEDIDA en esta auditoría (mi parser no halló la clave de checks en el JSON de validate): se sabe por batería que todo check corre vía validate completo en copias (FINAL20), pero el mapa check↔caso-`--solo` es parcial y no está inventariado | — | Media — medir con el mapa correcto antes de afirmar cobertura fina |
| B6 | `cache_access` = 0 filas en vivo (`cache_entries` = 12): la telemetría de accesos a caché de selección **no se escribe fuera de las copias** | SQL | Baja — observabilidad muerta |
| B7 | Ventana parcial declarada: check 54 examina 66 de ~601 archivos (ADR-069) — VERDE_PARCIAL por diseño, visible en la tarjeta | `AGENTS.md` derivado | Baja (declarada) |

## C · Datos y BD (51 tablas)

| # | Hallazgo | Evidencia | Severidad |
|---|---|---|---|
| C1 | `jev_receipts_v2` (81 recibos, la única etiqueta externa) **no aparece en ninguna lista canónica** de `tgd_common.py` (0 menciones): tabla viva sin clasificar gobernada/diario | grep + SQL | Media — lo más valioso del dataset es lo menos clasificado |
| C2 | 3 tablas en 0 filas: `cache_access`, `capability_coverage`, `checkpoint_artifacts` — ¿muertas o a poblar? Nadie lo declara | SQL | Baja |
| C3 | `capability_coverage` en 0 pese a existir checks CAP-01/CAP-05 que hablan de cobertura: la tabla no es la fuente de esos checks | SQL + checks | Baja — nombre que promete lo que no hace |
| C4 | Criterios: 314 (259 bloqueantes, 60 advertencia; 5 superseded según tarjeta), **0 sin contraejemplo** — fortaleza medida | SQL | Informativa (sano) |
| C5 | Capacidades 23: 22 COMPLETA, 1 RETIRADA, **0 en probation** — el canary ya no existe como estado; todo lo declarado está activo | SQL | Informativa (sano) |
| C6 | Ocupaciones vivas en `ssot_meta`: **0** (el registro F6 existe, la historia no) — el benchmark de solape real seguirá sin etiqueta hasta que haya declaraciones | SQL | Esperado (diseñado así) |

## D · Declarado ≠ real (la superficie miente o se leen dos cosas)

| # | Hallazgo | Evidencia | Severidad |
|---|---|---|---|
| D1 | **«Patrones» significa dos universos**: la métrica pública dice 30 (vault JSON curado, `patrones: 30`) y la BD tiene **89** `system_patterns` activos (formas operacionales del árbitro). Ambas cifras son reales; la palabra es la misma | vault JSON (30) vs SQL (89) | **Media-alta** — un lector (o un modelo entrenado) no puede saber cuál manda |
| D2 | **No hay vista ni acción «Motor» en la UI** (7 vistas: atlas/audit/flow/harness/intake/registry/session). Lo que el motor hace se ve disperso: exportar dataset (Auditoría), «para el agente» (Atlas), propuesta JEV (Harness). El usuario no encontró «la acción en modo motor» porque **no existe como tal** — el motor está activo (gateway vivo) pero invisible como identidad | inventario de vistas + `/api/status` 200 | **Media-alta** — es el hueco que motivó esta auditoría |
| D3 | 4 rutas HTTP de escritura/lectura **sin consumidor en la UI**: `/api/files/write`, `/api/files/delete`, `/api/files/uploads`, `/api/activity` (el resto de «sin llamada» eran plantillas/query — falso positivo corregido) | rutas server.mjs vs llamadas ui | Media — superficie de escritura siempre activa sin uso declarado |
| D4 | Versiones `DATASET_v1..v7` viven como carpetas en `estado/` **sin registro en BD**: el manifiesto por carpeta es la única verdad; la federación por hijo (diseño DATASET_PORT) no está implementada ni registrada | ls estado + SQL (sin tabla) | Media |
| D5 | `README.md` raíz: números-foto fechados (declarado en el propio archivo) — no miente, pero todo número suyo está vencido respecto a la BD viva | lectura | Baja (declarada) |
| D6 | Telemetría de familias f15/f16 ≈0 en el JSON de batería (conocido: caché pre-fase) — la batería rinde cuentas por total, no por familia | FINAL20 + código | Baja (declarada) |

## E · Lo que SÍ coincide (verificado, para no tocarlo)

- Núcleo instalador == motor vivo y frontend vivo (sha a sha, 0 diferencias).
- `AGENTS.md` generado == BD (GSH y contadores).
- 0 módulos sin contrato; 0 criterios sin contraejemplo; 0 capacidades en probation fantasma.
- Deudas abiertas (9) == las declaradas en handoff; excepciones activas (17) == las contadas en fases previas.
- PANEL-SSOT, validate y batería en verde sobre el mismo GSH sin moverlo.

## Slices propuestos (NO ejecutados en esta tanda — requieren tu «implementa»)

1. **TECHOS**: descomponer `tgd_telemetry.py` (9 B de margen) y bajar battery/preflight del 98%+ — o admitir techos definitivos con justificación por módulo. ~2 slices con sandbox de equivalencia byte a byte.
2. **HUÉRFANOS**: retirar o adoptar `tgd_cycle_audit`/`tgd_delivery` (verificar uso dinámico antes; si mueren, contrato + núcleo se mueven por puerta).
3. **VISTA MOTOR**: sección «Motor» en la UI que nombre y agrupe lo que hoy está disperso (estado vivo vía `/api/status`, acción de exportar, «para el agente», salud) — para que «activar el motor» se **vea**.
4. **RUTAS**: retirar o justificar `/api/files/write|delete|uploads` y `/api/activity` (detrás de perfil o fuera del gateway de producción).
5. **NOMBRES**: renombrar en superficie «patrones del vault (curados)» vs «formas operacionales (BD)» con ambas cifras y su fuente.
6. **MAPA COBERTURA**: inventario módulo↔caso y check↔caso-`--solo` generado por el motor (como `tgd_proceso`), para cerrar B5/A3 con datos.
7. **REGISTRO DATASET**: tabla o meta que registre versiones exportadas (gsh, formato, sha) — paso previo a la federación por hijo.
8. **CLASIFICAR**: `jev_receipts_v2` en listas canónicas de `tgd_common` (gobernada o diario, declarado) y decidir `capability_coverage`/`checkpoint_artifacts`/`cache_access` (poblar o retirar).

## Veredicto

La gobernanza es **más fuerte en lo que registra que en lo que se ve**:
cadena, contratos, batería y núcleo cuadran a sha; lo que falta es
superficie honesta (motor visible, nombres que no colisionan) y aire en
los techos. Ningún hallazgo es un falso verde; dos (A1, D1/D2) merecen
prioridad cuando autorices implementar.
