# Propuestas híbridas de velocidad (sin Rust, sin aplicar todavía) — 2026-12-10

Base: revisión de algoritmo por check + 3 evaluaciones en paralelo (hotspots de código, presupuesto de batería, runtimes/Cython/JSON/caché) + prototipos propios en copias. **Nada aplicado en `taller/` en esta tanda.** Todo número abajo es medido o está marcado como estimación de la evaluación que lo midió.

## Dónde se va hoy el tiempo (medido)

- **validate completo ~11 s**: F09 2,36 · CHECKPOINTS 1,84 · IMPACT-EVIDENCE 1,51 · ANTI-HARDCODEO 1,29 · NEW-02 1,07 · resto 67 checks <0,6 c/u. Arranque de intérprete+import: ~0,6 s. Poblar caché AST (90 archivos): 1,25 s (parse 433 ms + `_valor_ast_estable` 607 ms + json 269 ms + sha 27 ms). IMPACT-EVIDENCE ejecuta 2.278 queries SQL (1,98 s en perfil): N+1 clásico.
- **Batería ~1000 s de pared**: ~310 subprocesos de motor; la copia del árbol son ~320 s agregados (≈5 %); P26 (broker, siembras por la puerta) concentra el 31 % de la suma; las familias pre-pool cuestan ~184 s de pared.
- **orjson medido**: dumps byte-idénticos 90/90 y 3,7× más rápido en el segmento (269→60 ms por pasada completa).

## Las 3 propuestas híbridas (ordenadas por ganancia/riesgo)

### H1 — Python incremental sobre la base actual (recomendada primera)

Sin cambiar runtime ni semántica; cada corte con equivalencia byte a byte en sandbox:

1. `extraer_contrato` reusa el hash ya cacheado por `ast_sha256` en vez de re-hashear (hoy: doble hash por archivo en F09 y en cada amend con sync). −0,6 a −1,1 s en F09.
2. IMPACT-EVIDENCE en una pasada (precargar sets de sesiones/impactos; parsear cada spec una vez): −0,9 a −1,2 s.
3. CHECKPOINTS: preloads por scope (`_max_rowid` izado, rowids por bisect una carga, `_canon` una vez, `estado_sesiones` una vez): −0,5 a −0,9 s.
4. `hash_tabla`/`dump_canonico` en streaming (mismo digest por construcción; el GSH no se mueve ni un bit si la equivalencia pasa): −0,2 a −0,4 s y menos memoria.
5. check_54: fundir el segundo `ast.walk` en el BFS ya existente + regex de dominio precompilada con filtro de longitud primero: −0,4 a −0,7 s.
6. Caché de árbol compartida preflight/diagnostic/arbiter (hoy ~7 parses de los módulos grandes por validate; 12 por amend en frío, solo por importar preflight): −30 a −80 ms × cientos de subprocesos de batería.
7. Batería: paralelizar f16 por dentro (−45 a −75 s de pared), familias heredan el hash-pyc del snapshot (−8 a −14 s), scheduling por duración previa (−0 a −40 s).

Proyección: **validate 11 → 7–8 s**; batería −1 a −2 min de pared. Riesgo bajo en todos; ninguno toca denominadores ni amplitud.

### H2 — Caché AST persistente firmada (+ H1) (recomendada segunda)

Entre procesos, fuera de `taller/%TEMP%`, con el mismo secreto que ya firma el manifiesto: clave = sha256(bytes del fuente) + versión de CPython + versión del algoritmo (al cambiar cualquiera, miss natural); entrada texto `{src, ast, mac}` con HMAC y verificación `compare_digest` **antes** de confiar; nunca pickle; escritura atómica; topes de cantidad/tamaño con expulsión LRU; sin clave → miss y recomputo (degrada a velocidad, jamás a corrección).

Prototipo propio medido: frío 1,56 s → **caliente 0,02 s** (90 hits verificados); entrada manipulada → firma rota detectada, recomputo correcto, resultado idéntico. En validate: 11 → ~5,5–6,5 s combinado con H1 (el populate de 1,25 s desaparece en caliente); en batería se multiplica por ~250 subprocesos (~75 s de pared). orjson-msgpec quedan como acelerador opcional del dump frío (90/90 byte-idénticos medidos, ~0,2 s) **solo con fallback stdlib** — con la caché caliente su ganancia casi desaparece, así que no justifica romper el «stdlib puro» como dependencia fija.

### H3 — Paralelismo de checks (multiprocessing hoy; free-threaded como variante futura)

Medido en prototipo (procesos separados, cada worker su conexión readonly + BEGIN, mismos veredictos): top-5 checks **8,47 → 4,82 s (−43%)**. Extrapolado con el resto secuencial: validate 11 → ~7,7 s sin H1/H2; combinado con H1+H2 el techo baja a ~4–5 s (el suelo lo fijan TOCTOU/hash final y los checks de cola larga no paralelizable). Condiciones de seguridad: snapshot por worker + hash final del proceso principal como detector TOCTOU (si alguien escribe en medio, ROJO como hoy); nunca compartir conexión/cursor.

**Free-threaded (3.15t)**: único runtime alternativo con veredicto favorable condicionado — mismo `ast.parse`/`repr` por construcción — pero exige el refactor de paralelismo con hilos (conexión por hilo: hay deadlocks documentados con conexiones compartidas y callbacks), sin refactor es 1–10 % *más lento*, y la batería de subprocesos cortos no gana nada. PyPy y GraalPy: **NO-GO con evidencia** (`sqlite3` sin `uri`/`deterministic`, parsers divergentes justo en las superficies de identidad, warmup JIT incompatible con subprocesos cortos). Cython: **descartado medido** (~1,1–1,2× en el segmento = ~6% total; sin compilador en PATH —setuptools localiza MSVC pero el `.pyd` por versión sale del alcance de los contratos AST—).

## Rust (registrado, no propuesto)

Evaluación completa en `ALGORITMO_EVAL_RUST.md`: total NO-GO (30–45 personas-semana, destruye el objeto gobernado); batch acotado solo tras experimento-oráculo en copia. Queda descartado por tu decisión en esta tanda.

## Cómo cada propuesta encarece las malas prácticas

- Ninguna toca las puertas: preflight/amend con `expect_hash`, batería como oráculo, validate completo como aceptación. Los cortes son de re-derivación, no de exigencia: dos checks que hoy no existen en las propuestas seguirían sin existir, y cada equivalencia se prueba byte a byte (huellas, digests, listas de hallazgos) antes de gobernar.
- El trabajo incompleto seguiría cazado donde ya se cazó esta sesión: techo en el amend (#2094), arista sin derivar en OBS-2 (#2099→#2100), timeout de familia en la batería (#2092→#2097). Las propuestas no abren ningún atajo nuevo: H2 verifica firma antes de confiar y H3 conserva el detector TOCTOU.

## Orden sugerido si se aprueba aplicar

H1.1 + H1.2 (validate −~2 s, riesgo mínimo) → H2 caché firmada (el grueso en batería) → H1.3–H1.7 + palancas de batería (f16 interno, herencia de pyc en familias, scheduling) → H3 paralelismo de checks con su refactor de snapshot por worker. Cada paso: sandbox de equivalencia → preflight → amend → regen → hallazgo → validate cronometrado, y batería completa solo al cierre del lote.
