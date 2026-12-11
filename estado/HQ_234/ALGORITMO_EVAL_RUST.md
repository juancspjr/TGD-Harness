# Revisión de algoritmo + evaluación Rust (solo evaluación, nada aplicado) — 2026-12-10

Método: medición propia por check + 3 evaluaciones en paralelo (hotspots de código, presupuesto de batería desde artefactos, factibilidad Rust total con fuentes). Ningún archivo de `taller/` fue tocado en esta tanda.

## Veredicto de diseño: bien planteado

Puerta única con `expect_hash`, checks puros sobre un snapshot lector único (TOCTOU cerrado), vistas derivadas regenerables, fail-closed en cada frontera. El coste actual **no** es multiplicidad grosera (ya cazada en #2068–#2101): medir por check da 11,1 s totales con el 73 % en cinco checks — F09 contratos 2,36 s, CHECKPOINTS 1,84 s, IMPACT-EVIDENCE 1,51 s, ANTI-HARDCODEO 1,29 s, NEW-02 1,07 s — y el resto es cola larga sana (<0,6 s). Lo que queda es el precio de re-verificar todo en cada corrida, que es la virtud del sistema (amplitud), no un defecto.

Las malas prácticas ya salen caras solas, y esta sesión lo demostró tres veces: el techo de `tgd_checks_v2.py` abortó #2094 en el amend (rollback limpio, registrado), OBS-2 cazó la arista sin derivar de #2099, y el timeout de f16 cazó el solape inseguro de #2092 en la batería final. Trabajo incompleto no pasa: sin evidencia no hay amend, sin derivación no hay verde, sin batería no hay cierre.

## Propuesta 1 — Python incremental (sin rediseño; recomendada primera)

Misma semántica, menos trabajo repetido. Cada item con su prueba de equivalencia en sandbox antes de gobernar:

| # | cambio | ahorro est. | riesgo |
|---|---|---|---|
| 1.1 | `extraer_contrato` reusa el hash de `ast_sha256` (hoy lo recalcula: doble hash por archivo en F09 y en cada amend con sync) | 0,6–1,1 s en F09 + ídem por amend | Muy bajo (mismo valor cacheado) |
| 1.2 | IMPACT-EVIDENCE en una pasada con sets precargados (medido: 2.278 queries SQL puntuales, 1,98 s de su tiempo en perfil; patrón idéntico al ya cazado en ADV #2079) | 0,9–1,2 s | Bajo |
| 1.3 | CHECKPOINTS: preloads por `verificar()` (bloques una vez, rowids por bisect, `_canon` una vez, `estado_sesiones` una vez) | 0,5–0,9 s | Bajo-medio |
| 1.4 | `hash_tabla`/`dump` en streaming sin query extra de columnas | 0,2–0,4 s + memoria | Bajo (digest idéntico por construcción; el GSH no debe moverse ni un bit) |
| 1.5 | check_54: fundir el segundo `ast.walk` en el BFS ya existente + regex precompilada con filtro de longitud primero | 0,4–0,7 s | Medio (paridad de hallazgos byte a byte) |
| 1.6 | Caché de árbol compartida preflight/diagnostic/arbiter (hoy ~7 parses de los módulos grandes por validate; 12 por amend en frío) | 30–80 ms × cientos de subprocesos de batería | Bajo |
| 1.7 | Amend: un solo `_comparar` F16, preloads en derivación del grafo, guards convergidos una vez | ms × ~40 amends de batería | Bajo-medio |

Proyección conservadora: **validate 11 → 7–8 s**, más el ahorro en batería vía startup/amend (~310 subprocesos). Nada cambia de denominador ni de exigencia.

## Propuesta 2 — Núcleo Rust batch (sin puente por llamada; solo tras experimento-oráculo)

Un helper Rust invocado **una vez por validate** (o binario standalone por entrypoint) que devuelva hashes AST + extracción de contratos + findings de check_54. El obstáculo real no es la velocidad: es la **equivalencia**. Ningún parser Rust produce el AST de CPython campo a campo (RustPython hoy usa el AST de Ruff, anclado a Python 3.14): haría falta un traductor a la salida exacta de `_valor_ast_estable`, con trampas ya inventariadas y medidas sobre este corpus (benigno: sin match/genéricos/async, `type_params` siempre vacío, floats conflictivos contados). Probabilidad de hash-idéntico 90/90 tras iteración con oráculo: 75–85 %. Ganancia si pasa: F09+ANTI-HARDCODEO 3,7 s → ~0,3 s. Experimento decisivo en copia (~3–5 días, cero escritura en `taller/`): traductor + `py_float_repr` fuzzeado + gates 90/90 hashes, GSH sobre copia de BD, 100% de firmas de checkpoints y sondas del guard. Si no pasa, es evidencia suficiente para no-go del kernel, no solo de esta vía.

## Propuesta 3 — Rust total sin puentes (evaluada: NO-GO ahora)

Convertir los 94 módulos (~30–45 personas-semana con paridad defendible, incluida la batería como oráculo: sus asserts hablan de textos de error de CPython que en Rust no existen) para ahorrar ~8 s por validate (techo ~1,5–3,5 s) y llevar la batería de ~1000 s a ~150–300 s (acotada por copias e IO, no por lenguaje). Además borrar los `.py` destruye el objeto gobernado: los 90 contratos **son** hashes AST de Python (F09/F13/check_54 perderían su objeto y habría que re-gobernar todo). Solo se justifica si el objetivo estratégico fuera distribuir sin intérprete. Como optimización de tiempos, ROI negativo.

## Dónde se va hoy el tiempo de la batería (presupuesto medido)

Artefacto vigente: suma por-test 5.412–6.682 s según corrida (varianza alta bajo contención; pared 874–1.082 s en las corridas seguras). Por bucket: P26 (broker, siembras por la puerta repetidas) 31 %, P01–16 21 %, P25 21 %, P24 18 %. El CPU real son ~310 arranques de intérprete; cada copia de árbol cuesta 2,9 s limpio (~320 s agregados con familias). Palancas limpias que quedan (sin tocar amplitud): paralelizar f16 por dentro (−45 a −75 s de pared), heredar hash-pyc también en familias (−8 a −14 s), scheduling por duración previa (−0 a −40 s), `_py` puros en proceso (−5 a −12 s). Lo que NO se toca: copia desechable por test, subprocesos validate/amend sobre la copia, validate completo donde la aserción es verde-total, y sembrar por la puerta en P26 (es el precedente vivo del carril B, no un fixture prescindible).

## Recomendación ordenada

1. **Propuesta 1** por slices pequeños (1.1 y 1.2 primero: mayor ganancia/riesgo), cada uno con equivalencia byte a byte en sandbox, como hasta ahora.
2. **Experimento-oráculo de la Propuesta 2 en copia**, sin tocar `taller/`; decidir con sus gates (90/90 + GSH + checkpoints + guard).
3. **Propuesta 3 solo con decisión estratégica explícita** (distribuir sin Python), nunca como optimización.
