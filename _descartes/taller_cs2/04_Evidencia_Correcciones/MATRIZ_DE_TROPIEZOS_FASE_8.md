# MATRIZ_DE_TROPIEZOS_FASE_8 — Caminos de fallo del mundo real y cómo los cubre la implementación

**Emite:** Diseñador 8 · **Fecha:** 2026-11-04 · **Autoriza:** ADR-019
**Método:** cada tropiezo es un evento OPERACIONAL real (usuario, corte de luz,
documento ambiguo, herramienta rota), con el mecanismo concreto que lo cubre y
la prueba/evidencia que lo demuestra. Nada aquí es aspiracional: todo fue
ejecutado en esta fase o es comportamiento verificado del motor.

| # | Camino de tropiezo (mundo real) | Qué pasaría sin cobertura | Cómo lo cubre la Fase 8 | Prueba/evidencia |
|---|---|---|---|---|
| 1 | El usuario re-ejecuta el Paso 2¾ de onboarding tras un corte de luz a mitad de siembra | Traceback AttributeError, stdout vacío (A8-D1 exacto) | Rama YA_SEMBRADA idempotente: JSON puro, exit 0, cero escrituras | P23.8 (reproducido el defecto y el fix en vivo) |
| 2 | El agente consulta `--explica 'A'` (dedo torpe o prueba) | Dump de la bóveda completa 30/30 en el contexto | CONSULTA_CORTA estructurado exit 2 | P23.9 (A, E, '   ') |
| 3 | El agente consulta `--explica '   '` (solo espacios) | Igual que 'A': strip() dejaba pasar la consulta vacía | Longitud medida bruta Y tras strip (D8-01, defecto propio hallado) | P23.9 caso 3 |
| 4 | El agente quiere VER la bóveda completa a propósito | Tope oculto: no hay forma consciente | Flag `--completo` explícito (dump consciente que NO cuenta como telemetría) | P23.9 + ADR-019 §4 |
| 5 | El agente pasa `--confirmar-consulta` SIN `--pre` | Escritura de telemetría sin spec real (anti-RI-8 encubierto) | CONFIRMA_SIN_PRE JSON exit 2: el flag es complemento, no modo | Verificado en vivo (exit 2) |
| 6 | El agente pone `veredicto_final` en su spec de telemetría (se auto-califica) | Telemetría falsificada: tasa de éxito inventada | USAGE_VEREDICTO_JUEZ: columna solo-juez, cero filas escritas | P24.3 (incluye la corrección D8-02 del código de error) |
| 7 | El agente loguea el mismo (patrón, changeset) dos veces | n_usos inflado: gaming barato de R3 | UNIQUE(patron_id, changeset_id) + USAGE_DOUBLE_LOG estable | P24.2 |
| 8 | SQL suelto directo a `system_pattern_usage` (attacker con sqlite3) | Telemetría inyectada fuera de la puerta | Guard NEW-01: 3 disparadores nuevos, aborta `no such function: tgd_tx_valid` | P24.1 |
| 9 | El agente fabrica un changeset_id inexistente o lejano | Filas de uso ancladas a transacciones fantasma | USAGE_CHANGESET_INVALIDO: solo existentes o previsto ≤ MAX+2 | Diagnóstico en vivo (changeset #85 abortado a la vista) |
| 10 | El agente NUNCA consultó memoria pero su changeset commitió | Denominador invisible: sesgo de supervivencia | changeset_outcome con n_usos=0 (no-consulta = telemetría negativa) | P24.4 |
| 11 | Cambia el estado debajo del agente (carrera de escritores) | Telemetría culpando al patrón por un abort ajeno | STATE_OUTDATED aborta + el juez clasifica ABORT_ESTADO (no cuenta contra el patrón) | Changeset DB#87 (abort real clasificado en vivo) |
| 12 | El changeset de telemetría se aplica pero el agente nunca aplica su spec | Filas PENDING fantasma para siempre | La fila queda PENDING VISIBLE (telemetría negativa honesta); NEW-06 solo ROJO si contradice changeset CERRADO | ADR-019 §2d + NEW-06.4 |
| 13 | El validador corre sobre una base v3 (proyecto viejo tras la upgrade del motor) | ROJO falso por tablas V4 ausentes | NEW-06 estructural-verde si SCHEMA_VERSION < 4; META-5 rechaza v5+ | Código del check (guard v<4) |
| 14 | DROP TABLE de la tabla de uso (DDL no guardado) | Telemetría borrada en silencio | USO_TABLA_FALTANTE en NEW-06 + ancla de contadores del manifiesto + guard | NEW-06.1 (patrón A13b heredado) |
| 15 | Reescribir el diario changeset_outcome sin re-firmar | Historia del denominador falsificada | OUTCOME_ANCLA_ROTA en NEW-02 (ancla del 4º diario firmada) | Cambios #86 (ancla en tgd_manifest + verificación en checks_v2) |
| 16 | La bóveda compilada filuga rutas de evidencia del dominio | Fuga de dominio por el campo nuevo | Scrub ⑦ extendido (rutas con barra o ..) + validación de nombre canónico en la puerta | P23.10 |
| 17 | El compilador sobrescribe la confianza curada con la estimada | El motor reescribe su propia sabiduría | La estimación vive SOLO como campo aparte {estimada, wilson, n_usos}; pattern_upsert rechaza confianza_estimada como entrada | P23.11 + invariante §4.2 |
| 18 | Tamaño/exports del motor explota al añadir telemetría (pasó: 33>30 y 57869>48000) | Gate de absorción aborta los changesets (fracaso opaco) | Módulos propios: tgd_telemetry.py y tgd_battery_f8.py (precedente #41); aborts a la vista | Changesets DB#85/DB#94 (gate gobernó 3 veces, documentado) |
| 19 | El núcleo regenerado se lleva la telemetría del taller | Fuga masiva de datos del proyecto origen | Verificación ② del vaciador: ambas tablas a 0 filas; bóveda solo con agregados | Chequeo ⑦ + validador del núcleo (0 filas verificado) |
| 20 | Un operador con la clave re-firma para colar telemetría falsa (⑤b) | Límite declarado: no hay defensa criptográfica | DEUDA-H23 declarada + NEW-06 coteja coherencia con el diario (veredicto del outcome ≠ estado del changeset → ROJO aunque esté firmado) | ADR-019 §8.6 + NEW-06 |
| 21 | Contadores de TGD_07 congelados tras añadir el 4º diario (C5b repetido) | Amnistía aritmética desincronizada | Línea de contadores con changeset_outcome vivo en render/extractor/patrón/puerta (los 4 en tándem) | tgd_manifest rehusa STALE_PUBLICATION |
| 22 | Bóveda venenosa con pasos de exfiltración (ATK-10 del Auditor) | Veneno heredado por el siguiente proyecto | Intacto de fase 7.5: PATTERN_ORIGEN_GOBERNADO + taxonomía cerrada (no tocado, re-ejecutado) | P23.8 corre sobre el paquete con guard activo |
| 23 | El usuario pierde la clave raíz del núcleo nuevo | No puede re-firmar nada | Documentado en Skill Paso 0 (límite operacional, no del código) | SKILL_TGD_ONBOARDING.md |
| 24 | Two proyectos con el mismo nombre de carpeta | proyecto_id colisiona | Colisión SIN revelar el nombre (hash 8-hex); detectable por NEW-06 (mismo id, distinta base) | ADR-019 §2b.5 |
| 25 | El Auditor 9 re-ejecuta la RI-8 del Auditor 8 | (debe pasar igual que en 7.5) | P24.5: adaptada 4/4 — query_only, hash invariante, sin SQL de escritura, subproceso único | P24.5 CONFORME |

**Tres tropiezos que YO viví en esta fase** (y qué hizo el sistema): el gate de
absorción me abortó el changeset #83 por exports 33>30 (tuve que dividir el
módulo); la batería unificada excedía 48000B (dividida); y mi spec #85 se
quedó STATE_OUTDATED cuando el changeset de telemetría adelantó el estado (el
guard funcionó, re-redacté, y el abort clasificó ABORT_ESTADO en lugar de
echarle la culpa al patrón). Los tres quedaron a la vista en el diario de
changesets — el sistema no solo sobrevivió a su propio diseñador: lo dejó
documentado.
