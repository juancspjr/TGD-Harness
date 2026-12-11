# Plan de mejoras sin perder calidad — listado completo para luz verde (2026-12-10)

Estado: **nada aplicado** en esta tanda (solo este documento). Cada punto es un slice gobernado
(`sandbox de equivalencia → spec → preflight → amend → regen → hallazgo test → validate ×2 cronometrado`),
con **avance entregado al Propietario tras cada pasada** antes de seguir. Commit git por slice;
push verificado por bloque (H1 / H2 / H3+B / cierre). Ningún punto cambia denominadores, checks ni
amplitud: la equivalencia exigida es byte a byte (huellas, digests, listas de hallazgos/Veredictos).

## H1 — Python incremental (orden de ejecución)

| id | punto (archivos) | sandbox de equivalencia exigido | ganancia est. |
|---|---|---|---|
| 1.1 | `extraer_contrato` usa `ast_sha256` cacheado en vez de re-hashear (`tgd_contract_scan.py:218`) | dump de `contracts` tras sincronizar en copia idéntico campo a campo; `--solo F09` verde | −0,6 a −1,1s en F09 y por amend con sync |
| 1.2 | IMPACT-EVIDENCE en una pasada (sets precargados de sesiones/impactos, un solo `json.loads` por spec; ramas de error intactas) | gaps plantados (sin sesión, sin filas, sin spec, spec corrupta, sync sin battery_proof) → listas `faltan` idénticas incl. orden | −0,9 a −1,2s (medido: 2.278 queries) |
| 1.5 | Hashing en streaming (`hash_tabla_where`/`dump_canonico`: sin segunda query LIMIT 0, sha256 por filas) | digest viejo==nuevo en tablas vacías/NULL/mezcladas **y GSH real sin moverse** | −0,2 a −0,4s + memoria |
| 1.3+1.4 | CHECKPOINTS preloads (un `_max_rowid` por scope, rowids una carga + bisect, `_canon` una vez, `estado_sesiones` una vez devuelto, sets precargados) | mutaciones de cobertura/cadena/artefactos/sesiones → problemas exactos | −0,9 a −1,6s (solapan) |
| 1.6a | check_54 bajo riesgo: regex de dominio precompilada con filtro `len` primero, import fuera del bucle, no leer `src` si hay árbol | hallazgos H1–H12 idénticos en lista completa | −0,2 a −0,4s |
| 1.7 | OBS-2: unión de ids precargada (una query en vez de una por token/fila) | nodo derivado inexistente plantado → mismo problema OBS-2 | −0,1 a −0,4s |
| 1.8 | `file_sha256` con caché en proceso `(ruta, mtime_ns, size)` (mismo patrón ya aceptado en `_AST_CACHE`) | vista modificada (mismo tamaño) detectada roja | −0,1 a −0,3s |
| 1.9 | Caché de árbol compartida (preflight `_claves/_formas/_rutas`, diagnostic `_derivar_*`, arbiter `_arbol_modulo` consumen `arbol_cacheado`) | **PARED-PUERTA con drift plantado debe seguir cazando** (no tautológico: se comparte el árbol, no el veredicto) | −30 a −80ms × cientos de subprocesos |
| 1.6b | check_54 fusión BFS+walk en una pasada (constantes dentro del BFS) | hallazgos idénticos con línea exacta + mutación plantada por clase H | −0,2 a −0,3s |
| 1.10 | Amend: un solo `_comparar` F16 por op; preloads en derivación (decisions/entities sets, `esperadas` pasada a `reparar_usa`); `sincronizar` precarga generadores (**sin** saltar INSERTs: `ts_sincronizado` es semántica, no gasto) | misma spec en dos copias gemelas (con/sin cambio) → dumps de BD idénticos | ms × ~40 amends de batería |
| 1.11 | Memoización solo-lectura `hash_tabla(changeset_spec)` + `state_hash` por conexión con invalidación `PRAGMA data_version` (nunca en conexión de escritura) | mutación externa entre llamadas invalida; `--solo` en frío sigue cazando ancla rota | −0,4 a −0,8s |

Proyección H1: **validate 11,1 → ~7,5s**; batería −~2 min vía startups/amends.

## H2 — Caché AST persistente firmada (+ H1)

Prototipo medido: frío 1,56s → caliente **0,02s**; entrada manipulada detectada y recomputada, resultado idéntico.

| id | punto | clave de seguridad |
|---|---|---|
| 2.1 | Diseño fijo: clave `sha256(bytes)` + versión CPython + versión de algoritmo dentro de la clave y del MAC; entrada texto ~200B (`src`, `ast`, `mac`), **nunca pickle**; escritura atómica (temp+`os.replace`); topes 8.192 ficheros/64MiB con expulsión LRU; fuera de `taller/` (`%LOCALAPPDATA%\TGD\ast_cache` o `TGD_AST_CACHE_DIR`); **apagada por defecto**: solo con env explícita (batería/cierre), el validate humano no escribe nada | Sin clave o con clave equivocada → miss total y recomputo (degrada velocidad, jamás corrección) |
| 2.2 | Integración en `ast_sha256`/`arbol_cacheado`: hit solo-hash no puebla `_TREE_CACHE` (quien necesita el árbol re-parsea, correcto); lectura única de bytes (mata también la ventana stat→read de la caché en proceso actual) | sandbox: frío/caliente/tamper/sin-clave, hashes idénticos a referencia |
| 2.3 | Enrutado de `extraer_contrato` por el hash cacheado (depende de 1.1): sin esto la caché solo paga en rutas solo-hash | huellas 90/90 |
| 2.4 | Concurrencia: dos procesos escribiendo la misma clave escriben el mismo valor determinista (sin locks); entradas de otro usuario/máquina no verifican (MAC con `CLAVE_RAIZ` del proyecto) | test de concurrencia en sandbox (8 procesos simultáneos) |
| 2.5 | Batería: el padre fija `TGD_AST_CACHE_DIR` temporal de corrida; las copias heredan env (clave = la del taller, mismo secreto que firma manifiesto) | batería limpia sin entradas rancias (clave por contenido) |

Proyección H2 sobre H1: populate 1,25s → ~0,02s en caliente ⇒ **validate ~6,3s**; batería −~75s de pared. Sin dependencia nueva (orjson queda fuera: su ganancia la absorbe la caché y rompería «stdlib puro»).

## H3 — Paralelismo de checks

| id | punto | condición |
|---|---|---|
| 3.1 | Prototipo ya medido (multiprocessing top-5): 8,47→4,82s, mismos veredictos | — |
| 3.2 | Diseño gobernado: worker = conexión readonly propia + `BEGIN`; orden de resultados determinista por índice de CHECKS; timeout por check (colgado ⇒ ROJO explícito de ese check, nunca verde por defecto); el snapshot y el TOCTOU final siguen en el proceso principal | sandbox: mutación concurrente durante validate paralelo ⇒ TOCTOU rojo como hoy |
| 3.3 | Selección top-K por coste medido (F09, CHECKPOINTS, IMPACT-EVIDENCE ya optimizado en 1.2 pasa a secuencial si baja del umbral); medición A/B del validate completo en copia antes de gobernar | umbral de entrada ≥1,8× en el bloque paralelo o no se aplica |
| 3.4 | Variante free-threaded (3.15t): solo si se instala y pasa `sys._is_gil_enabled()==False` tras importar sqlite3/hashlib/json + estrés ×100 anti-deadlock con salida byte a byte vs secuencial. Sin refactor, no gana nada (es −1 a −10%) | si no pasa el gate, queda multiprocessing (3.2) |

Proyección H3 sobre H1+H2: **validate ~4,5–5,5s**. Riesgo principal: semántica de snapshot (mitigada en 3.2); por eso va último.

## B — Palancas de batería (sin tocar amplitud)

| id | palanca | ahorro pared est. | guardarraíl |
|---|---|---|---|
| B1 | f16 paralelizada por dentro (6 tests, copias independientes; join antes de escribir el log) | −45 a −75s | misma caché por corrida (H11) |
| B2 | Familias heredan el hash-pyc del snapshot (hoy copian RAIZ vivo en frío) | −8 a −14s | P31 muta `tgd_amend_ops.py`: con hash, recompila solo (medido) |
| B3 | Scheduling LPT (caras primero, duraciones del artefacto previo como heurística) | −0 a −40s | resultados por id; el orden final no cambia |
| B4 | `_py` puros (lectura sqlite-RO + escritura de spec) en proceso; builders con motor siguen subproceso (lección #548) | −5 a −12s | equivalencia byte a byte del spec escrito |
| B5 | `preflight --padre` de preparación → lectura RO equivalente (donde `--padre` **es** lo asertado, se queda subproceso) | −5 a −10s | probar identidad de la query contra `--padre` en sandbox |
| — | **No**: snapshot sembrado para P26 (rompe el ancla fail-closed), solape familias-pool (timeout medido), robocopy (solo tras cotejo por hash), caché persistente sin firmar | — | decisiones ya tomadas con medida |

## F — Reflejo en el frontend (al terminar cada bloque)

| id | punto |
|---|---|
| F1 | Tras H1: verificar en vivo strip/panel con artefactos nuevos (validate artifact del cierre copiado a `estado/VALIDATE_FINAL_V62.json`; panel 97 con segundos nuevos). Sin cambio de código si las cifras fluyen solas. |
| F2 | Tras H2/H3: idem + confirmar que el strip nunca muestra verde con artefacto vencido (la puerta ya existe desde #2103; solo se verifica con el artefacto fresco). |
| F3 | Cierre: nota en la vista del tiempo real medido **solo si** sale de artefacto/snapshot (nada tecleado); si no hay fuente gobernada para una cifra, no se muestra. |

## Protocolo por pasada (sin excepción)

1. Sandbox de equivalencia en copia (el de su fila) → si difiere un byte, parar y leer el aborto como spec.
2. Edición mínima en `taller/` → spec (decisión + arista + task de cierre propio + `battery_proof` con log **nuevo**) → preflight (iterar impacto si la pared lo pide) → amend `--expect-hash` → regen → hallazgo `test`.
3. Validate ×2 cronometrado (antes/después declarados, con rango) → **avance entregado al Propietario** → commit del slice.
4. Push verificado solo al cierre de cada bloque (H1 / H2 / H3+B / F). Batería completa solo al cierre de cada bloque, nunca re-anclada.
5. Cualquier ROJO nuevo en validate/batería = parar el lote, revertir el slice por la puerta y declarar.

## Proyección total (rangos, a confirmar pasada a pasada)

validate ~11s → H1 ~7,5s → +H2 ~6,3s → +H3 ~4,5–5,5s. Batería ~1050s → H1 (amends/startup) + H2 (populate) + B (~−100s) ≈ **750–850s**. Sin tocar denominadores (72 checks, 97 pruebas), sin caché sin firmar, sin solapes inseguros.
