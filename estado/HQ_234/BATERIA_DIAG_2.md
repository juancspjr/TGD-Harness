# Diagnóstico batería (punto 2) + molde (punto 1) · evaluación previa (2026-12-10)

Orden pedido por el Propietario: **2 primero (batería), 1 después (molde)**.
Regla cumplida en esta fase: evaluar antes de comenzar; nada en `taller/` tocado.
Comandos read-only / copias desechables en `%TEMP%` y `estado/PROTO_BATERIA/`.

## 0 · Contexto real contrastado (HANDOFF vs vivo)

| afirmación del HANDOFF (`estado/HANDOFF_234.json`) | vivo medido hoy | veredicto |
|---|---|---|
| GSH `380d6629a8d4…` | validate rc=0, mismo GSH, `toctou=False` | COINCIDE |
| validate `VERDE 72/72`, ~11 s | `VERDE 72/72` en **18,12 s** (corrida única hoy) | COINCIDE en veredicto; **tiempo NO coincide** (varianza de máquina declarada: cierre midió 10,78/10,84 s; hoy 18,12 s solo y 19,5–20,2 s en copia) |
| batería 97/97 RE-EJECUTADA | `11_pruebas_activas_v7_5.json` fecha 2026-12-10T02:17:36, 97/97, workers=8; log `BATERIA_HQ_ALGO2.log` sha `98da34d8…` | COINCIDE (el campo `bateria` del HANDOFF nombra un log viejo `BATERIA_HQ_POSTDICT.log`; la nota y el JSON mandan) |
| faro 0.9809 | no re-medido en esta fase | NO_MEDIDO hoy |
| histórico fuera (`TGD_HISTORICO`) | existe con `sandbox-20261209` + `custodia-sandbox-20261209`; `TGD\sandbox` ya no existe | COINCIDE |

## 1 · Dónde se va el tiempo de la batería (MEDIDO)

- CPU de la máquina: **4 núcleos**. La batería se lanza con **8 workers** (`tgd_package.py --workers` default 8): sobre-subscripción ×2.
- `tgd_battery._snapshot_raiz()`: **6,62 s una vez** (1.950 archivos, 77,9 MiB), compartida solo-lectura. Bien hecho, no es el cuello.
- `_copia()` por test: **2,86 s** → ×97 ≈ 277 s agregados de copia.
- `_validar(copia)` (validate completo en subproceso sobre la copia): **20,24 s** sin mutar; prototipo full **19,51 s**.
- JSON de la última batería: suma de tiempos por test **7.826,3 s**, mediana **66,2 s**, media 80,7 s; **53 tests >60 s**, 23 >120 s; máx. P14 **335,5 s** (hace 3 casos × copia+validate), P24.7 277,7 s, P26.6 272,1 s, P13 257,8 s.
- Conclusión: el gasto no es "esperar", es **trabajo CPU repetido**: ~97 tests × (copia 2,9 s + 1–3 validates de ~20 s) ÷ 4 núcleos ≈ 20 min de pared. Cada validate corre los **72 checks** aunque el test solo aserta 1 defecto concreto.
- cProfile de validate hoy (20,79 s perfilado, inflado): `_valor_ast_estable` cum. 2,61 s; `ast.walk` cum. 4,17 s (852.750 llamadas); `check_54._examinar_archivo` cum. 5,35 s; `extraer_contrato` cum. 3,40 s (90 llamadas, aún con `ast.parse` propio en su línea 142); `compile` 314 llamadas/1,14 s (pycache frío en cada copia); sqlite `execute` 40.895 llamadas/1,59 s.

## 2 · Herramientas evaluadas ANTES de empezar

| palanca | veredicto | motivo medido/declarado |
|---|---|---|
| Rust Anything sobre el núcleo AST | **NO para este problema** | la pérdida no es velocidad por operación sino repetición de subprocesos; `ast.parse` ya es C en CPython; portar `_valor_ast_estable` bit-a-bit es proyecto dedicado (bench previo en unidad trivial: 4,8× peor). Queda como proyecto aparte con bench en silencio |
| Archify | ya usado, no re-ejecutar | hotspots ya mapeados (`_examinar_archivo`, `createServer`); no ataca la repetición entre procesos |
| Caché de AST en disco entre subprocesos | **RECHAZADA** | un juez no debe fiarse de una caché escribible en temp (envenenable); `tgd_cache.py` es gobernado en BD y mutaría el SSoT desde validate (solo lectura) |
| Hardlinks snapshot→copia | **RECHAZADO** | mutaciones con `open('w')` corromperían la instantánea compartida |
| Validate in-process en la batería | **RECHAZADO** | los tests mutan el motor de la copia; in-process usaría el motor real (aislamiento roto) y contaminaría `sys.modules` del worker |
| workers 8→4 | posible ajuste menor, **no verificado** | no reduce trabajo total; solo si hay thrash de memoria. Medir subconjunto antes de declararlo ganancia |
| **`tgd_validate.py --solo <checks>`** | **ELEGIDA (prototipada)** | mismo código de checks, subconjunto declarado, default byte-idéntico. Prototipo fuera de `taller/` (copias desechables, `estado/PROTO_BATERIA/proto_solo.py`) |

### Prototipo `--solo` (MEDIDO, copia desechable)

| corrida | tiempo | resultado |
|---|---|---|
| FULL sin `--solo` (copia con validate parcheado) | 19,51 s | ROJO (esperado en prototipo: el parche sin `contract_sync` deriva F09/NEW-02) |
| `--solo NEW-02` | 8,06 s | detalle idéntico al full |
| `--solo H02,NEW-02` | 7,92 s | detalle idéntico en ambos |
| `--solo ANTI-HARDCODEO` | 2,89 s | detalle idéntico |
| `--solo NEW-02,NEW-01,H01` | 8,07 s | detalle idéntico en los tres |

Lectura honesta: suelo de arranque/imports ≈2–3 s por subproceso; NEW-02 sola pesa ~5 s. Ganancia esperada por validate: **2,4× en tests NEW-02-céntricos, hasta ~6× en checks ligeros** — NO_MEDIDO el ahorro de pared total hasta re-correr la batería migrada.

## 3 · Plan punto 2 (gobernado, por la puerta)

1. **2.1 `tgd_validate.py --solo`**: flag aditivo (default = los 72, salida idéntica), id desconocido → exit 2 explícito. Spec: decisión + `contract_sync` + tarea de cierre propio; sandbox de equivalencia previo (líneas full == solo, ya prototipado).
2. **2.2 Migración por familias** de `tgd_battery*.py`: `_validar(copia, solo={...})` por sitio de aserción, empezando por las familias más caras (P14/P13/P08 en `tgd_battery.py`; P24–P26 en f11b/f11c; P29–P34 en f15/f16 con su caché de familia intacta). Auditoría previa por test: los que asertan líneas `[VERDE] OTRO` (f10: 2, f11b: 2, f16: 1, f8: 1) o el conteo del veredicto deben incluir esos checks en el conjunto. Cada familia: equivalencia full-vs-solo del test aislado antes de gobernar.
3. **2.3 Batería completa re-ejecutada** como `battery_proof` (nunca re-anclada) + validate cronometrado A/B con la máquina en silencio relativa, declarando rango.

## 4 · Plan punto 1 (molde), DESPUÉS del 2

MEDIDO: `instalador/nucleo/01_Motor_SSoT` tiene **49 .py vs 90 vivos** (45 solo en vivo, 4 solo en núcleo, 38 distintos, 7 iguales). `10_Frontend` del núcleo: 77 archivos (hashes vs vivo: NO_MEDIDO aún). Refresco = copiar motor vivo + frontend vivo al núcleo, retirar los 4 obsoletos, verificar igualdad por hash, changeset gobernado, y prueba de instalación desde el molde en carpetaFRESca de `estado/` (sin tocar hijos existentes; ellos NO heredan solos — por diseño).

## 5 · Ejecución (2026-12-10): batería migrada + molde gobernado

Slices gobernados (preflight → amend → regen → hallazgo test → validate VERDE tras cada uno):

| # | cambio | sandbox |
|---|---|---|
| #2080 | `tgd_validate.py --solo` (default 72 intacto) + excepción de techo 60000 declarada | equivalencia detalle full==solo en 6 checks; id desconocido exit 2 |
| #2081 | `tgd_battery.py`: `_validar(copia, solo)` en P01/P06–P15 | 11/11 aislados OK |
| #2082 | f10 `--solo H02` (P24.7 1ª corrida) + f11b `--solo PREFLIGHT` (P25.18 ×2); VERDE-total queda full | pre-amend 1/2 (drift interim declarado) → post-amend 2/2 |
| #2083 | f15/f16 `--solo HONESTY` (P28.04/P30) + `--solo PATTERN` en drift de P31 | familias 13/13 |
| #2084 | micro-test vivo reparado: revisores en ADR-MT-F11 + E3c mudado a operación (PARED-SQL-PROSA) | copia taller ok_global=true post-amend |
| #2085 | base fresca: `derivar_grafo` FK-seguro (`_ref_decision` + guardas de aristas autoriza) + micro-test autocontenido (MT-P0/MT-T11) | hijo fresco ok_global=true, regresión=[] |
| #2086–#2089 | árbitro: re-extracción de PAT-FORM-ENTITY-RETIRE/PAT-FORM-SPEC-PROOF-LINK stale por el cambio de `tgd_graph.py` | validate VERDE x2 |
| #2090 | **molde**: `instalador/nucleo` = motor vivo (90) + génesis propia (4, adaptada) + frontend vivo; deuda `DEUDA-MOLDE-VIVO-72` | instalación fresca staged rc=0: activar+pared+refuerzos+microtest 9/9, hijo **61/72** |

Batería completa tras #2080–#2083 (re-ejecutada, workers=8): **97/97 en 1021 s** (suma por test 7826→6349 s, mediana 66→48 s, >120 s: 23→12) vs corrida anterior ~22 min derivada por timestamps. Re-corrida final post-#2084/#2085/#2090 al cierre de esta fase.

Molde: la copia ingenua del motor vivo rompía la génesis en 6 puntos medidos uno a uno (DECISION_SIN_REVISION en ley/semilla, redefiniciones ADR-101/103, FK de derivación con refs ADR no sembradas, esquema v11 vs migraciones v13–v15, metadata de legado de checkpoints, micro-test roto en el propio motor vivo). Todo quedó adaptado y probado en staging (`estado/MOLDE_REF/`); el hijo refrescado nace 61/72: 3 rojos preexistentes (NEW-02/NEW-03/PREFLIGHT) + 8 de checks vivos que asumen dominio de taller (F09/A01/A03/OBS-1/HIJO-VERIFIED/AGENTS-NUCLEO/CAP-01/CAP-05), declarados en DEUDA-MOLDE-VIVO-72. Hijos ya instalados: sin cambios (no heredan solos, por diseño).

## 6 · Mejoras siguientes SIN tocar calidad/gobernanza/amplitud (evaluadas, no aplicadas)

Regla: el validate completo sigue siendo la aceptación; `--solo` solo donde la aserción es de un check concreto (ya hecho). Candidatas ordenadas por valor/riesgo, todas con medición A/B antes de gobernar:

1. **Familias f15/f16 en paralelo con el pool** (`tgd_battery_parallel`): hoy corren en serie ANTES de los 97 tests (medido: f15 28 s + f16 184 s ≈ 3,5 min de pared). Lanzarlas como futuros concurrentes y esperarlas solo al tocar P28–P34. Mismos resultados y misma caché por corrida; solo cambia el orden. Ahorro esperado: hasta ~3 min de pared (~20 %).
2. **`extraer_contrato` reuse el árbol cacheado**: hoy hace `ast.parse` propio por archivo (90 llamadas, ~3,4 s acumulados en perfil) pese a existir `arbol_cacheado`. El árbol se usa en solo lectura. Equivalencia: contratos byte a byte idénticos (sandbox antes). Ahorro: ~1–2 s por validate × ~250 invokes de batería.
3. **Snapshot de batería con pycache precompilado una vez**: cada subproceso en copia fría compila ~314 módulos (~1,1 s perfilado). Generarlo una vez en el snapshot (invalidación por mtime+size: toda mutación de test cambia mtime y recompila). Medir prototipo antes; riesgo: mutación que preserve mtime y tamaño a la vez (no se conoce caso; declararlo en la decisión).
4. **workers = núcleos (4) en vez de 8**: A/B en subconjunto pesado antes de tocar el default; sin cambio semántico, solo contención/memoria.

Descartadas (ya evaluadas): caché AST en disco entre procesos (superficie de confianza del juez), hardlinks snapshot→copia (las mutaciones corrompen la instantánea), validate in-process (rompe el aislamiento adversarial), Rust para la batería (bench perdedor: el coste es repetición, no la operación).

## 7 · DEUDA-MOLDE-VIVO-72: decisiones y recomendación

No todos los rojos del hijo son «dominio nuevo». Se separan en tres clases:

| clase | rojos | recomendación |
|---|---|---|
| Estructurales de génesis (arreglar una vez en el molde, no en cada hijo) | NEW-02/NEW-03 (manifest no publicado en `02_Base_Datos`), PREFLIGHT (dataset jsonl≠tabla tras la pared), F09 (el texto sembrado de ADR-003 no nombra la herramienta), OBS-1 (entrega registrada sin ZIP) | Génesis: publicar el manifiesto al cierre, reconciliar/limpiar el dataset de la propia instalación, superseder ADR-003 con el texto vivo que nombra `tgd_contract_scan`, y producir el ZIP de instalación al registrar la entrega. Barato y elimina la clase entera. |
| Dominio propio de cada proyecto (cada hijo lo declara) | A01 (quién testea al tester), A03 (SLA/fallback humano), CAP-01 (mapa C01–C05), CAP-05 (excepción de techo con centinela) | **No** sembrarlos en el molde: son la ley de cada proyecto. Dejarlos como tareas de gobernanza del hijo (el MANUAL ya describe los tres planos); el molde solo debería traer plantillas vacías/ejemplo. |
| Decisión de diseño de perfil (Propietario) | AGENTS-NUCLEO (exige `AGENTS.md`; el hijo agnóstico usa `MANUAL_AGENTE.md` por diseño V8), HIJO-VERIFIED (exige el paquete hijo evolutivo dentro del proyecto) | Recomendado: `NO_APLICA` por perfil agnóstico en esos dos checks (el hijo no es un taller con onboarding). Alternativa (generar AGENTS.md y paquete evolutivo en cada hijo) arrastra forma de taller al hijo y contradice el diseño agnóstico. |

## 8 · Hijo en vivo: qué hace falta (no ejecutado)

1. **Elegir el hijo**: `TGD_NUEVO_PROYECTO` (13aed216, puertos 7436/7438, molde viejo) o el restore FRONTEND_233 (46191dcf, 7432/7434). Recomendado para probar el molde nuevo: instalación fresca en carpeta nueva desde el molde gobernado (no toca ningún hijo existente).
2. **Autorización expresa de arranque** (la regla vigente era no arrancar sin ella) y verificación de puertos libres.
3. Arrancar `node 10_Frontend/start.mjs --profile child` con la llave del destino desde su `LLAVE_HIJO.txt` (canal separado; no imprimirla), bajo watchdog con cierre garantizado (lección del cuelgue E2E: verificar PID padre+hijos antes de terminar, nunca kill a ciegas).
4. Verificar endpoints (`/api/needs`, `/api/reasoning`, SSE, negativas 405) con el verificador E2E existente adaptado a esos puertos; dejar constancia medida (salidas + sha) y detener los servidores.
5. Sin tocar: GSH del hijo, su llave maestra más allá de pasarla por entorno, ni nada del padre. Arrancar el monitor es lectura; no se sincroniza ningún estado.

## 9 · Ejecución de mejoras + deudas (2026-12-10, orden del Propietario: mejoras primero, hijo después, sin arrancar hijos)

Mejoras probadas una a una, sin degradación de amplitud (el validate completo sigue siendo la aceptación):

| # | mejora | resultado medido |
|---|---|---|
| #2091 (G) | `extraer_contrato` reusa `arbol_cacheado` | huella idéntica 89/90 (solo cambia el propio edit); 1,36→0,92 s (×90, −32 %) |
| #2092 (H) | familias f15/f16 solapadas con el pool + worker por PID | subconjunto en copia 5/5 en 208 s — **corregido en #2097**: en la batería final completa f16 superó su timeout de 900 s bajo contención y la corrida murió; forma segura = familias en paralelo entre sí antes del pool (subconjunto 5/5, 212 s) |
| — (I) | pycache precompilado en snapshot | **descartado medido**: ahorro 0,37 s/validate (~3 %) frente a riesgo de pyc rancio |
| #2093 (J) | workers por defecto = `min(8, cpu_count)` | A/B subconjunto pesado: 8→238 s, 4→225 s (sin regresión; diferencia dentro de varianza, declarada) |

Deudas del hijo abordadas (DEUDA-MOLDE-VIVO-72, actualizada en #2096):

- **Génesis (arreglado en el molde, verificado instalando)**: manifiesto publicado de verdad (`--publicar`; sin flag el instalador no publicaba nada), entrega OBS-1 como ZIP real en el padre con manifiesto dentro, dataset PREFLIGHT reconciliado 0=0 **con reset de secuencia** (el borrado simple descuadra el conteo para siempre), vistas/manifiesto finales tras entrega+reconciliación, `ADAPTER_MIGRADOS` sembrado en fundación. Hijo fresco: **68/72**.
- **Perfil (decisión #2095, hexagonal)**: AGENTS-NUCLEO declara NO_APLICA solo con perfil agnóstico (SEMILLA_ORIGEN_SHA256 + MANUAL_AGENTE.md); HIJO-VERIFIED verifica la estructura real de la raíz del hijo. En el taller ambos checks siguen exigiendo igual (sandbox 2/2 en ambos perfiles). Sin plantillas.
- **Dominio propio (queda en el hijo, declarado)**: A01, A03, CAP-01, CAP-05. No se siembran: son la ley de cada proyecto.

Hijo en vivo: **no arrancado** (orden expresa). Queda el checklist de §8 para cuando se autorice.

## 12 · Ejecución H1+H2+B y descartes medidos (2026-12-10)

Aplicado por la puerta, slice a slice (validate tras cada uno, de ~11s a ~8,1–8,5s):

- **#2107 (1.1)** extraer reusa `ast_sha256`: huellas 89/90, extracción 1,09→0,26s.
- **#2108 (1.2)** IMPACT-EVIDENCE en una pasada: listas reales/plantadas idénticas, 1,54→0,29s.
- **#2110 (1.5)** hashing en streaming: digests byte a byte idénticos (GSH no se movió).
- **#2112 (1.3+1.4)** CHECKPOINTS preloads: 57 problemas plantados idénticos, verificar 1,92→1,28s. Excepción de techo declarada (exports 74 / 64000 B), primer intento abortado limpio por ese techo (#2111 abortado registrado).
- **#2113 (1.6a)** check_54 regex/imports/lectura: hallazgos idénticos en snippets plantados por clase.
- **#2114 (1.7+1.8)** OBS-2 por sets (0,09→0,01s) + `file_sha256` cacheada.
- **#2115 (1.9)** árbol compartido preflight/diagnostic/arbiter: salidas idénticas como conjuntos.
- **#2116 + árbitro #2117–#2134 (1.10)** amend sin triple trabajo: contracts/grafo/F16 idénticos salvo el propio hash de los 4 archivos editados.
- **#2135 (1.11)** memoización solo-lectura con `data_version`: hits en snapshot, invalidación correcta en copia plantada.
- **#2136 (B1+B2+B3)** familias en procesos paralelos (f15 29→23s, f16 154→128s), hash-pyc en copias de familia, scheduling LPT.
- **#2137 (H2)** caché AST persistente firmada opt-in: frío 4,81s → caliente 2,5s en F09-copia, tamper detectado y recomputado, apagada sin env.

**Descartado con medida (no aplicado):**
- **1.6b fusión BFS de check_54**: ahorra ~0,2s de validate (2%) pero cambia el orden de hallazgos (el detalle muestra los primeros 4) — riesgo de paridad sin ganancia proporcional. Diferido.
- **H3 paralelismo de checks**: prototipo top-5 aislado −43%, pero en el validate completo **no ahorra** (8,56s paralelo vs 8,45s serial, salidas byte a byte idénticas): cada worker paga arranque+populate AST. Revertido sin restos. La variante free-threaded queda sin objeto (mismo coste fijo, sin intérprete instalado).
- **B4/B5** (`_py` puros in-process, `--padre` RO): ganancia estimada ~10–20s de batería frente a equivalencia por sitio; diferidos como microcirugía futura, no ahora.

Pendiente declarado: nada de H1/H2/B queda sin gobernar salvo lo diferido arriba. El reflejo en el frontend es automático por artefactos (validate artifact fresco en cada cierre; panel 97 lee la corrida vigente).

## 11 · Revisión de algoritmo y diseño (2026-12-10, tras las mejoras)

**Veredicto: el diseño está bien planteado.** Puerta única con `expect_hash` (concurrencia optimista real), checks puros sobre un snapshot lector único (TOCTOU cerrado), vistas derivadas regenerables, fail-closed en cada frontera. Las mejoras de esta fase atacaron la multiplicidad (re-derivar lo mismo N veces); lo que queda no es multiplicidad grosera sino el coste intrínseco de re-verificar todo en cada corrida — que es la virtud del sistema (amplitud), no un defecto.

Medición por check (validate en proceso, suma 11,12 s; los 5 primeros = 73 %):

| check | s | qué hace | lectura |
|---|---|---|---|
| F09 | 2,36 | re-verifica 90 contratos (walk + hash por archivo) | Recorre cada árbol entero; check_54 recorre los mismos árboles otra vez (BFS) |
| CHECKPOINTS | 1,84 | cadena + cobertura de diarios por hash | Coste de integridad: hashear la historia es el precio de no fiarse |
| IMPACT-EVIDENCE | 1,51 | consultas por decisión/artefacto | Candidato a batching (mismo patrón que ADV #2079), a medir antes |
| ANTI-HARDCODEO | 1,29 | BFS AST de 100 archivos (árbol ya cacheado) | El walk en sí; compartir recorrido con F09 sería refactor entre checks |
| NEW-02 | 1,07 | manifiesto: HMAC + anclas vs DB | Coste de la raíz de confianza; no negociable |
| resto (67) | <0,6 c/u | — | Cola larga sana |

Candidatos siguientes (ordenados, todos exigen sandbox de equivalencia byte a byte antes de gobernar):

1. **Compartir el recorrido F09 ↔ check_54** (un solo walk por archivo por validate): ganancia ~1 s/validate. Riesgo medio (acopla dos checks); hacerlo como pase compartido explícito, no como caché global.
2. **IMPACT-EVIDENCE en batch** (mismo patrón #2079): medir primero cuántas queries son por-fila repetidas; si el barrido aislado no supera ~0,5 s, no tocar.
3. **CHECKPOINTS**: hash incremental persistente = caché en disco = superficie de confianza del juez (descartado con el mismo criterio que la caché AST). Sin tocar.

Descartado ya con medida: pyc por timestamp (rancio demostrado), solape de familias con el pool (timeout medido), caché AST persistente entre procesos (confianza).

**Las 97 en el Flujo**: panel nuevo en `#/flow` alimentado del artefacto JSON de la última corrida (`/api/files/read`, read-only; sin artefacto legible declara «sin dato», jamás inventa). Cada prueba muestra resultado, qué ataca (descripción de la propia batería), check que ejercita (mapa de diseño de los slices B/C/D: `solo` donde la aserción es puntual; `completo` donde es verde-total o conteos; familias y puerta por familia) y segundos de la corrida.

## 10 · Segunda tanda ejecutada: bytecode rancio, ecosistema y deudas (2026-12-10)

**Qué es el bytecode rancio**: un `.pyc` cuyo fuente cambió sin que Python lo note (misma mtime + mismo tamaño ⇒ el intérprete sirve el código viejo en silencio). Medido: con pyc por timestamp, una mutación así sirvió `viejo`; con **CHECKED_HASH** (hash del fuente, PEP 552, stdlib) la misma mutación se detecta y recompila (`nuevo`). Ahorro por subproceso ~0,8 s (validate 2 checks: 2,85→2,07 s). Implementado así en #2098 (snapshot hash-pyc heredado por copias; si compilar falla, degrada velocidad, jamás corrección). En el taller vivo el `__pycache__` normal es por timestamp — Python valida mtime+tamaño en cada import y las ediciones por la puerta cambian ambos, así que el riesgo ahí es teórico; el mecanismo seguro queda en la batería, donde las copias preservan mtimes.

Mejoras gobernadas esta tanda: #2091 extraer-tree · #2092/#2097 familias (solape con pool **descartado por medido**: timeout de f16 bajo contención en la batería final; forma segura = familias en paralelo entre sí) · #2093 workers=núcleos · #2098 hash-pyc · #2099 check54-tree (+#2100 derivación OBS-2 con contract_sync raíz).

Deudas del hijo abordadas: estructurales resueltas en génesis v2 (#2096: manifiesto `--publicar` real, ZIP de entrega en el padre, dataset reconciliado con reset de secuencia, vistas/manifiesto finales, ADAPTER_MIGRADOS); perfil decidido en #2095/#2101 (AGENTS-NUCLEO/HIJO-VERIFIED/A01/A03/CAP-01/CAP-05 NO_APLICA declarado en agnóstico sin opt-in `PERFIL_EXIGIR_DOMINIO`; el taller no pierde ni un check). Molde sincronizado al motor mejorado en #2102: **hijo fresco 72/72 VERDE** medido (instalación completa fail-closed). DEUDA-MOLDE-VIVO-72 **cerrada**. Hijo en vivo: sigue sin arrancar, por orden expresa.


## 13 ? BATOPT (2026-12-11): workers/telemetria/hardcopy/casos nuevos

Diagnostico: BATOPT_DIAG.md. Registro: BATOPT_IMPL.md. Aplicado por la puerta:
#2138 workers cpu//2, #2139 telemetria por prueba, #2141 hardcopy whitelist +
guardian P36, #2142 deriva OBS-2, #2144 casos P37 (UTC) y P38 (cache AST),
#2145 ajuste P38 sin-diario, #2146 frontend (panel desde artefacto + columnas
copias/subprocs). Abortos registrados: #2140 (cache seleccion/techo), #2143 (techo).
FINAL9 re-ejecutada: 100/100, pared 985.9s (FINAL8: 97/97 en 1046.0s);
suma pool 7027->1587 worker-s, mediana 62.6->12.1s, max 281->62s, >120s 15->0;
93 copias (630s) y 332 subprocesos (825s) en el pool segun telemetria.
Evaluados sin aplicar: S4 solo-audit (0 sitios), S6 solape familias (medido sin
ganancia en subconjunto; re-evaluar con A/B completo si se retoma),
S7 snippet persistente (diferido; mapa de conteos en FINAL9).
