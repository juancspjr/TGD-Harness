# Plan adaptativo de calidad · cierre uno a uno de AUDITORIA_CALIDAD.md

Fecha: 2026-12-11 · Origen: `AUDITORIA_CALIDAD.md` (#2227, 10 deudas DEUDA-AUD-*).
Decisiones del Propietario (esta sesión): **B2** ventana marcada + marca en
dataset · **B3** revisión manual de los 110 · **B7** automático sobre todo
el archivo fuente del árbol · **C1** jev_receipts_v2 = diario ·
**B6** poblar cache_access en vivo · **A1** techos justificados sin partir.

Método por hallazgo (inamovible): **hipótesis → medición → sandbox en copia
→ slice por la puerta → re-medición → cierre o deuda honesta con su porqué**.
Nada se arregla «en rápido»: cada slice lleva su sandbox y su negativo.
El plan se reordenó tras cada ciclo según lo medido (adaptativo).

## Ciclo 0 · Mediciones uno a uno (HECHO — `ciclo0_mediciones.py`/`ciclo0.json`)

- **A2**: `tgd_cycle_audit` — 0 imports vivos (solo specs congeladas en raíz
  y documentos generados); `tgd_delivery` — menciones textuales en 4 módulos
  sin import AST confirmado (a verificar import exacto al abrir su slice).
  Veredicto parcial: 1 huérfano real, 1 dudoso.
- **A3**: 36 módulos con caso nominal, 55 alcanzables por clausura desde
  batería/validate/amend/preflight, **31 sin nada** (incluye entrypoints del
  flujo de gobierno: deps, package, proceso, manifest, microtest… que se
  ejercitan fuera de la batería). El mapa correcto exige semillas del flujo
  completo (regen + genesis), no solo batería.
- **B5**: checks usados con `--solo` en batería: solo 5 (F09, H02, HONESTY,
  PATTERN, PREFLIGHT). El resto se ejerce vía validate completo en copias.
- **B7**: universo fuente vivo medido: motor .py 96 + frontend .mjs 53
  (+ instalador foto 107+50 y scripts de evidencia congelados, que **no**
  son fuente viva: se excluyen declarando la exclusión). ~149 archivos.
- **C2/C3**: `capability_coverage` no tiene **ningún** escritor en el motor
  (retirar); `checkpoint_artifacts` escribe `tgd_checkpoints` (poblar ya
  ocurre en su camino, 0 filas hoy); `cache_access` escribe `tgd_cache.resolver`
  en cada llamada (el cero es porque la selección nunca corre contra la BD viva).
- **D3**: `/api/files/write` sin consumidor en todo el árbol;
  `/api/files/uploads` sí se usa (intake); `/api/activity` sí (cliente api);
  `/api/files/delete` sin uso confirmado (hits genéricos de la palabra delete).

## Ciclo 1 · Estructura firme (A1, A2)

- **A1 Techos justificados** (decisión: sin partir). Hipótesis: cada techo
  actual es suficiente si se justifica con medición (tamaño, crecimiento
  por slice último año, cohesión). Slice: comentarios de justificación en
  `LIMITES_POR_ARCHIVO` por módulo + entradas en `exception_registry` para
  los 8 críticos; telemetry (9 B de margen) recibe techo justificado o
  reducción menor sin partir (mover docstrings/comentarios no es partir).
  Cierre: ningún módulo >98% sin justificación escrita y fechada.
- **A2 Huérfanos uno a uno**: `tgd_cycle_audit` → retiro por puerta
  (contrato, núcleo, referencias en documentos regenerados); `tgd_delivery`
  → primero import exacto (AST): si 0, mismo retiro; si hay consumo
  dinámico, adopción con consumidor declarado. Cierre: 0 módulos sin
  importador ni `main`.

## Ciclo 2 · Cobertura automática (A3, B5, B7, A4)

- **A3+B5 Mapa de cobertura generado por el motor** (`tgd_cobertura.py`):
  clausura de imports desde TODOS los entrypoints (batería, validate,
  amend, preflight, regen, package, microtest, genesis) + mapa
  check↔caso desde el código de batería. Salida: lista de módulos/checks
  sin ejercicio nominal. Cierre: mapa regenerable + casos nuevos solo
  donde el mapa demuestre hueco real (no por intuición).
- **B7 check_54 completo y automático** (decisión: todo archivo fuente del
  árbol vivo: motor .py + frontend .mjs/.js + herramientas vivas;
  excluidos declarados: `instalador/` foto y `04_Evidencia_Correcciones/scripts_*`
  congelados). Hipótesis a medir primero en sandbox: costo en tiempo y
  hallazgos nuevos al ampliar de 66 a ~149 archivos. Cierre: la ventana
  deja de ser un número fijo — el universo lo calcula el check cada corrida;
  todo hallazgo nuevo se tria por puerta (corregir o declarar excepción),
  nunca se amnistía.
- **A4 Contrato JS**: extractor `tgd_js_extract.py` (patrón rust/go ya
  gobernado: `extraer(raiz) -> items/aristas/hash/archivos_sha256`) para
  `10_Frontend` + dominio declarado en meta + caso de batería (P48) +
  deriva. Cierre: el frontend deja de gobernarse solo por sha.

## Ciclo 3 · Datos y BD (C1–C6)

- **C1** `jev_receipts_v2` → `TABLAS_DIARIO` en `tgd_common` con comentario
  de fase (patrón jev_evaluations Fase 12) + guard total. **HECHO en este ciclo** (primer slice).
- **C2/C3**: `capability_coverage` se retira (0 escritores medido: tabla sin
  productor no es cobertura de nada); `checkpoint_artifacts` se puebla
  verificando su camino en `tgd_checkpoints` o se retira con la misma
  evidencia; `cache_access` (B6) se puebla corriendo la selección contra la
  BD viva al abrir `tgd_package`/`poblar_desde_bateria` en el camino real,
  con caso que lo aserte (P49).
- **C4**: verificar que los 60 criterios `advertencia` muerden de verdad
  (¿algún check los puede poner ROJO o son decorativos?): medición por
  runner; si son decorativos, slice que los conecte o los reclasifique.
- **C5**: la capacidad RETIRADA se verifica sin contratos vivos que la
  citen; si quedan, se retiran por puerta.
- **C6**: el tooling de gobierno declara `ocupacion` en cada slice nuevo
  (lane motor, conjunto = impacto.nodos) para que el registro nazca con
  historia; el benchmark de solape pasa de proxy a etiqueta
  declaración-contra-declaración cuando haya ≥30 declaraciones (medido).

## Ciclo 4 · Gobernanza histórica (B2, B3, B4)

- **B2**: excepción formal de ventana pre-firma en `exception_registry`
  (rango de changesets sin proponente/evaluador, medido) + marca
  `sin_firma` en los ejemplos del export de esa era. Nada se rellena.
- **B3**: dossiers de los 110 (resultado/antes/despues/hash por ficha) →
  revisión manual con veredicto propuesto por ficha → aplicación por la
  vía gobernada que se diseñe en el ciclo (op nueva
  `finding_verdict_set` con su caso, o camino de auditoría existente si
  aplica). Cierre: 0 hallazgos sin veredicto o lista explícita de los que
  la evidencia no alcanza (declarados, no ocultos).
- **B4**: `--resolver` del árbitro sobre las 5 propuestas pendientes
  (presupuesto 1, en copia primero; `--drenar` solo con proof en copia) y
  revisión una a una de las 17 excepciones activas (renovar con porqué o
  retirar; las vencidas se cierran con su evidencia).

## Ciclo 5 · Superficie honesta (D1–D6)

- **D2 Vista Motor**: sección «Motor» (estado vivo desde `/api/status`,
  acciones agrupadas y **etiquetadas como del motor**: exportar dataset,
  salud, benchmark, para-el-agente). Cierre: un usuario encuentra «el
  motor» sin saber dónde mirar.
- **D1 Nombres**: «Patrones del vault (30 curados)» vs «Formas
  operacionales (89 BD)» en métricas y documentos, cada cifra con su fuente.
- **D3 Rutas**: retirar `/api/files/write` (0 consumidores medido) y
  `/api/files/delete` si el ciclo confirma 0; `uploads`/`activity` se
  quedan con su consumidor declarado en el mapa de rutas.
- **D4 Registro de dataset**: `exportar()` registra cada versión en
  `ssot_meta` (`dataset:<version>` = gsh/formato/sha) desde el camino vivo.
- **D5**: README raíz regenerado desde vistas vivas al cierre (script, no foto).
- **D6**: la batería reporta tiempos reales de familias f15/f16 en su JSON.

## Ciclo 6 · Cierre

Molde re-sincronizado, FINAL en el GSH nuevo, HANDOFF y ledger al día,
commit + push verificados. Cada deuda DEUDA-AUD-* se cierra con
`debt_update` citando el changeset que la resolvió — o queda abierta con
su porqué re-medido. Nada se cierra por decreto.

## Orden y dependencias

0 (medido) → C1 (independiente) → 1 (techos/huérfanos) → 3 (datos, B6 toca
cache) → 2 (cobertura/check54/JS: el más grande, con A4 como prerequisito
de B7-frontend) → 4 (histórico B2/B3/B4) → 5 (superficie) → 6 (cierre).
Si una medición contradice una hipótesis, el ciclo se replantea antes de
gobernar: esa es la parte adaptativa.
