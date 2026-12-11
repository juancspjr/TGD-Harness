# Auditoría y Sesión por componente + Flujo vs arquitectura vigente (2026-12-11)

Verificación en vivo: UI 7431 + gateway 7433 (reiniciados y comprobados),
APIs `/api/session`, `/api/metrics`, `/api/graph`, código de las vistas.
Veredicto por componente: **Claro** (uso evidente, fuente declarada) ·
**Mejorable** (útil pero denso/duplicado) · **Corregido hoy**.

## Auditoría (`/#/audit`) — «Cada número con su check»

| Componente | Uso claro | Fuente | Veredicto |
|---|---|---|---|
| Tira de métricas (GSH, cambios, criterios, capacidades, contratos, deudas, validate, faro, batería) | El pulso verificable del taller en una fila | SQL + artefactos con sha (catalog) | **Claro** tras #2165: ningún número se disfraza de check; CAP-02 ahora deriva de su conteo (22/23 → gap) con artefacto real |
| Incidentes reconstruibles | Reconstruir qué pasó y qué lo cerró | `/api/incidents` (BD) | **Claro** |
| Negativas que disparan | Ver que la puerta realmente dice «no» (preflight/broker/abortos) | `/api/negatives` + dataset | **Claro** — es la prueba visible de fail-closed |
| Glosario vivo (cobertura + regla) | Todo término técnico debe tener entrada | censo DOM vs glosario | **Mejorable**: la tarjeta de cobertura arranca con texto de espera; el dato llega tras el censo. Recomendación menor: skeleton con el número esperado al cargar |
| Glosario completo y seleccionable | Buscar cualquier término y su definición/link | glosario gobernado | **Claro** |
| Razonamiento de cada prueba | Pasos con sha de cada corrida adversarial | `/api/reasoning` (audit_reasoning) | **Claro** |
| Necesidades y decisiones (grid 3 columnas + priorizar/mandar a próxima sesión) | Ciclo propio: abrir → priorizar → propuesta (nunca instala) | decisiones+tareas+evidencia | **Claro pero denso**: la nota lo explica; conviene mantenerla |
| Tabla de propuestas | Censo de propuestas con campos declarados | `estado/PROPUESTAS_FRONTEND` vía API | **Corregido hoy**: antes cortaba en 80 sin aviso (74 invisibles de 154); ahora pagina con total visible. Censo cerrado: 154/4/150 |
| La ley que se cita | El bloque invariante con su sha de ancla | AGENTS.md invariante + meta | **Claro** |

## Sesión (`/#/session`) — «Qué está pasando, con fuente»

| Componente | Uso claro | Fuente | Veredicto |
|---|---|---|---|
| Relojes (agente / monitor) + banner de trabajo | Separar trabajo real de peticiones del propio monitor | procesos + log (vivo) | **Claro**; medido fresco (último evento = última fila BD) |
| Filtros (tipo/gravedad/módulo/búsqueda) + refrescar/exportar/importar | Encontrar un evento; exportar la sesión (zip con manifiesto) | snapshot SSE/poll | **Claro**; exportar/importar es potente y poco visible — recomendación: subtítulo ya existente basta |
| Eventos (lista + cargar más) | La línea de tiempo gobernada (600 de 2821 por carga) | `/api/session` (600/petición, total declarado) | **Claro** tras medir: sin atraso (SSE 10s + poll 5s); sin eventos nuevos = sin escrituras gobernadas recientes |
| Flujo de proceso · etapas (nivel 1) | Las 7 etapas con último evento y conteos | proyección de eventos (gateway) | **Corregido hoy**: los textos estaban pre-BATOPT; ahora nombran tgd_deps, JEV, copia verificada y batería telemétrica |
| Mapa del flujo · nivel 2 (SVG + minimapa + detalle) | Ver la secuencia propuesta→…→monitor con necesidades | misma proyección | **Claro** con la leyenda existente; el detalle por etapa ya dice conteo/estado/artefacto |
| Cobertura de procesos (details) | Qué procesos del DFD tienen actividad | snapshot | **Claro** (plegado: no estorba) |
| Comparar backup (`comparar ahora`) | Difundir deriva acumulada del respaldo | diff de backup (auditado bajo demanda) | **Claro** |
| Decisiones y rechazos recientes | Lo último decidido/rechazado de un vistazo | eventos decision/negative | **Claro** |
| Panel de mando (tablero + ciclo de vida + admin + «generar propuesta») | Siguientes decisiones accionables; el botón crea propuesta, no instala | necesidades/decisiones | **Mejorable**: es la sección más densa; el botón está bien rotulado, el resto se sostiene con la guía existente |
| Interpretaciones auto-verificadas (ES/EN) | Anotaciones con fundamento y verificador independiente | store de interpretaciones con sha | **Claro** (dice «anotaciones, no hechos») |
| Necesidades en flujo (kanban) | El mismo ciclo de necesidades, en vivo | needs board | **Mejorable (duplicación consciente)**: solapa con Auditoría a propósito (vivo vs censo); recomendación: enlace cruzado explícito ya existe vía navegación, mantener |
| Timeline con branches | Decisiones con alternativas razonadas | audit_reasoning | **Claro** |
| Antes/después | El diff explicado o la razón de su ausencia, con enlace | snapshots del evento | **Claro** (nunca vacío mudo) |
| Métricas (sin tokens/coste) | Números del monitor sin fingir telemetría de IA | snapshot | **Corregido hoy**: chip JEV visible (proveedor/modelo/configurado, sin secretos); el drawer ya no fabrica checks |
| Alertas (checkboxes + notificación navegador) | Avisos locales opt-in | cliente | **Claro** |

## Flujo (`/#/flow`) — ¿concuerda con la arquitectura nueva?

**Estructuralmente sí; textualmente quedó actualizado hoy.** El mapa y las
etapas salen de fuentes gobernadas vivas (grafo: 1259 nodos con los módulos
nuevos `tgd_deps.py`, `tgd_rust_extract.py`, `tgd_go_extract.py` ya como
nodos; batería: panel desde el artefacto FINAL con columnas de telemetría).
Lo que estaba atrasado eran los **textos**: las etapas no nombraban la
consulta de dependencias previa a la spec, ni JEV, ni la telemetría de la
batería — corregido en gateway (#2168) y verificado en vivo por
`/api/session` (las 7 etapas con sus textos nuevos legibles).
Las vistas autogeneradas (`03_Documentacion_Vistas`) se regeneran en cada
cierre y hoy reflejan el estado tras #2167; el README raíz nuevo
(`README.md`) las resume para humanos sin reemplazarlas.

## Recomendaciones (sin implementar, priorizadas)

1. **Censo de glosario sin espera muda**: mostrar el conteo anterior
   cacheado mientras llega el censo (detalle menor de UX).
2. **Enlace cruzado Auditoría↔Sesión en Necesidades**: un renglón en cada
   vista («ver en vivo» / «ver censo») para que la duplicación sea navegación,
   no confusión.
3. **Panel de mando**: titular cada sub-bloque (tablero/ciclo/admin) con una
   línea de uso — hoy se sostiene en la guía inferior.
4. **JEV en Métricas ya quedó** — extender el mismo chip a Auditoría es
   opcional y barato cuando se toque esa vista.
5. **Documentación**: el README raíz nuevo es la capa humana; las vistas
   autogeneradas siguen siendo la fuente (nunca al revés: si divergen,
   manda la vista/BD y el README se regenera).
