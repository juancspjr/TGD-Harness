# Contexto para la siguiente sesión · estado al cierre de los Ciclos 1–5

Fecha: 2026-12-12 · GSH vivo: `3ddfb2e3d670b3ab18a334c681539263686a1f2a9dc047f6684e43b030c8c824`
(validate **73/73 VERDE**, batería por paquete completo **118/118** en FINAL33,
zip instalable vigente en disco). Este documento + `HANDOFF_234.json` +
`PLAN_ADAPTATIVO_CALIDAD.md` son el contexto de arranque. Léelos en ese orden.

## Estado certificado (medido, no afirmado)

- Motor vivo == núcleo en 97/97 módulos; frontend vivo == núcleo.
- Paquete listo: `C:\Users\juancarlos\TGD\TGD_Audit_Package_v6.zip`
  (27.241.827 B, sha256 `15eed63197fb4b03e0f9742919bbefab117db5cfc5075cbccece182cdc008fc8`),
  posterior al último molde (#2552). `tgd_proceso` paso 17 en OK.
- Dataset vigente registrado: `DATASET_v8` en `ssot_meta` (dataset:DATASET_v8).
- JEV: proveedor openrouter, modelo typesafe/jev-1.14, llave solo en entorno
  (la sesión de trabajo la tiene en `OPENROUTER_API_KEY`); `/api/status`
  publica `fuente_llave`.
- Pila activa: lanzador `start.mjs` (UI 7431 / gateway 7433); verificar
  puertos antes de asumir (los PID cambian al reiniciar).

## Qué se completó (por la puerta, con sandbox en cada slice)

- **Ciclo 0–1**: diagnóstico F0 → cierre LAW_CONFLICT por sustitución (#2185);
  techos justificados sin partir (#2229); huérfano `tgd_cycle_audit` retirado
  (#2230); `tgd_delivery` adoptado con import estático (#2231).
- **Ciclo 2**: mapa de cobertura `tgd_cobertura` (P49); extractor JS canary
  (P50) + ancla de dominio en contracts (#2268, deriva cazada por F09);
  check_54 automático total sobre el árbol vivo — 157 examinados, `.py` por
  AST y `.mjs/.js` textual H1/H2/H9 (#2269); whitelist asegurada en fundación
  (#2270, génesis REAL21 verde tras REAL19/20 rojas cazadas).
- **Ciclo 3 datos**: `jev_receipts_v2` = diario con guard total (#2228);
  `capability_coverage` retirada con migración v18 (#2286, génesis sin ella);
  caché de selección poblada en vivo (P48, `cache_access` ya no es 0);
  `checkpoint_artifacts` declarada dormida por diseño (#2542, escritor vivo).
- **Ciclo 4 gobernanza histórica**: ventana pre-firma B2 (#2376, 219
  decisiones / 205 ejemplos marcados); arbitraje a **0 pendientes** ×2 tandas;
  **110 revisiones manuales B3 con JEV** (102 REPRODUCIDO / 3 REFUTADO /
  5 TECHO) vía `finding_revision` (los originales sellados quedan intactos:
  la revisión nace como hallazgo nuevo enlazado); excepción pre-firma vigente.
- **C4 completo**: 319 criterios clasificados (101 emisor / 70 cotejo /
  80 histórico / 34 normativo / 34 dominio), **sin_runner = 0** centinela P54;
  **check 73 SUPERSEDE-MISSING** con runner real que cazó y reparó 4
  inconsistencias históricas (#2463, P56).
- **Ciclo 5 superficie**: Vista Motor (08) + `/api/cobertura` verificados en
  vivo; «Patrones del vault» (30) vs «Formas operacionales» (92) separados;
  rutas files/write|delete documentadas como guardia 405 deliberada (el
  retiro quedó refutado por medición); registro `dataset:<v>` en ssot_meta;
  telemetría de familias real por caso; README regenerado por script desde BD.
- **Solape real (C6 madurado)**: el proxy por nodo raro fue **eliminado por
  decisión del Propietario**; `benchmark_solape_real` mide declaración contra
  declaración (P55). Hoy: 43 declaraciones, 2 pares (motor, frontend),
  prevalencia de duros observada = 0.
- **Patrones**: 12 formas GOBERNANZA analizadas; 10 absorbidas tal cual,
  2 `--suffix` corregidas a su uso real (#2538). Formas de ops nuevas siempre
  se registran en su propio slice (lección FORMS/FORMS2).
- **Molde**: molde23 (#2552) es el vigente; toda actualización de motor o
  frontend exige overlay + génesis fresca + slice de molde + **reempaquetado**
  (el zip debe nacer posterior al último molde o `paquete_listo` marca
  PENDIENTE). El título del molde ahora se **calcula** (`N_MOLDE`) y hay
  guarda anti-duplicado en el script patrón `govern_molde23.py`.

## Pendiente declarado (no escondido)

1. **Variedad multi-actor del solape**: solo hay 2 pares (actor, lane) reales
   — el mismo agente con lanes motor/frontend. Un segundo actor real (otra
   sesión en paralelo) daría duros observados; no se fabrica variedad falsa.
   El tooling ya acepta `lane` y `ocupacion_conjunto` por slice.
2. **Mapeo fino residual**: los 74 bloqueantes nominales ya quedaron
   clasificados por el mapa (la clase es el mapeo); construirles runner
   nominal propio solo tiene sentido caso a caso con especificación, no por
   lote. El centinela P54 obliga a declarar cualquier criterio nuevo.
3. **Diferidos por orden expresa del Propietario** (reactivar solo con orden):
   encender el hijo real (`C:\Users\juancarlos\TGD_NUEVO_PROYECTO`, llave en
   custodia `TGD_CUSTODIA\hijo_TGD_NUEVO_PROYECTO_20261211\`), drill de
   custodia H-G5, triage del git-tree sucio (~7.600 entradas fuera de `taller/`).
4. **Hijos existentes no heredan solos**: cada hijo conserva su motor/GSH;
   solo nacen actualizados los hijos nuevos desde el molde.

## Playbook operativo (lo que funciona, medido)

- **Puerta**: todo cambio en `taller/` por `tgd_preflight.py → tgd_amend.py
  --expect-hash <GSH vivo>`; un slice = una preocupación; sandbox en copia
  (snapshot de batería o copia manual si el snapshot rechaza la base
  editada-sin-gobernar: `FIXTURE_BASE_SUCIA` es esperado en ese caso).
- **Tooling de gobierno**: `estado/SPECS_V62/govern_slice.py` (build_spec con
  ocupación automática lane/conjunto por cfg, `extra_ops`, `capability`,
  `supersedes_decision`) + `govern_generic.py <cfg.json>` +
  `estado/BATOPT_EXP/rehearsal_generic.py <cfg>` para el ensayo en snapshot.
  Scripts de molde en `estado/BATOPT_EXP/govern_molde*.py` (título calculado).
- **Trampas ya cazadas** (no repetir): títulos de decisión duplicados
  (cuatro casos: siempre sustitución, nunca renombrado); logs de batería
  reutilizados (nombre nuevo por intento); techo de exports/tamaño de
  `tgd_battery_f11d` y `tgd_amend_ops` (sube por caso nuevo: declararlo en el
  mismo slice); ola PATTERN tras editar `tgd_amend.py`/`tgd_amend_ops.py`
  (árbitro en copia → vivo → regen); snapshot rechaza bases editadas sin
  gobernar cuando cambia el dump de TABLES.
- **Cierre de ciclo**: molde (overlay+ génesis) → paquete completo
  (`tgd_package.py` sin flags: publica, acepta, batería, vaciador, zip y
  valores externos) → `regen.py` (el paquete avanza cabezas de checkpoint;
  sin regen el validate queda ROJO H01/NEW-02) → `tgd_proceso.py` (verificar
  herencia_molde y paquete_listo en OK) → regenerar README → commit + push
  por `estado/SPECS_V62/push_sha256_v3.py` verificando `ls-remote`.
- **Pearl de cierre**: el zip nunca se commitea (es artefacto local listo
  para instalar); su sha y tamaño se declaran en el handoff.

## Siguiente paso sugerido

Lo que el plan deja abierto es decisión del Propietario: (a) trabajar con un
segundo actor/lane real para madurar el solape, (b) instalar el paquete en un
hijo nuevo y verificarlo en vivo, o (c) abrir una capacidad nueva sobre la
base actual (el mapa de cobertura dirá dónde hay hueco real). Sin orden
expresa, no se enciende el hijo real ni se toca custodia.

## Actualizacion 2026-12-12 (tarde) ? slices #2553-#2557 (esta sesion)

GSH vivo: `1c2169084df16b193579a293be621fe8c3b310e9c74e2a264ad8e993ea4b78f1` (changeset 2557) ? validate **73/73 VERDE** ? paquete FINAL34
**118/118** ? zip `27304784B` sha `87cc380880b71f3b136a8051ddd93cca4868c39dbf2bf68eaa65fc0becbfc1eb` (posterior a molde24 #2557).

- **PATRONES #2553**: el Registro ya no muestra una ventana de 12 "para analizar".
  `/api/patterns` devuelve el universo completo (92 activos: GOBERNANZA 68 +
  SEGURIDAD_HACKER 7, RESILIENCIA 5, resto 12) con tipo/estado/confianza/exitos/usos,
  censo real por COUNT (propuestas 572, no 8) y tabla separada del vault (30).
  Un patron activo ya esta absorbido; marcarlo solo crea propuesta.
- **TOTVIS #2554**: Sesion y Auditoria declaran denominador. `/api/session` trae
  `totales_db` por tipo desde la BD (la vista dice visibles/ventana/construidos/
  historico); `/api/incidents` trae total + ultimo (HQ-ADV-2557 al cierre).
  Medido: nada se borro ? Sesion limit600 construye 2857 y muestra 600 paginando
  de 60; BD intacta (2853+ hallazgos). La bajada 600->211 era ventana+filtro.
- **COTEJO #2555**: `tgd_proceso` suma `cotejo_registro` (punto unico cambio->registro):
  ultimo changeset vs ultimo hallazgo, delta sha del frontend vivo (0/33) y techos
  (6 modulos sobre el default 57344B, los 6 con excepcion declarada verificada por
  F09 ? excepcion declarada no es pase silencioso). Limpieza TEMP: umbral 7d->1d y
  ejecucion real (99 copias borradas; las de hoy <1d se limpian al cumplir el dia).
  El sandbox SI corre: esas copias son su evidencia; todo slice se ensaya en copia.
- **TARJETA #2556**: plantilla AGENTS sin "66 de ~601" ni JEV-inexistente;
  `--check stale/nucleo` VERDE tras regen.
- **Molde24 #2557**: overlay completo; genesis REAL30 73/73 (hijo 7dab1ec9...).
  FINAL34 paquete completo rc=0, bateria 118/118, zip vigente, paquete_listo OK.
- **AGENTS.md raiz** actualizado con este estado (fuera de taller/, libre).

## Actualizacion 2026-12-12 (tarde 2) ? auditoria por modulo + slices #2558-#2560

GSH vivo: `76a1bbf1a2e9ed71d45e1b68c3af6b4e6f33036d6df228931713523235e8faca` (changeset 2560) ? validate **73/73 VERDE** ? paquete FINAL35
**118/118 generado con el propio boton por script** (job rc=0, ~27 min) ?
zip `27348763B` sha `37a412b9098de0e7285980e5addd07275a7a57882c5a8c499d5e7923d40bf0b9` (posterior a molde25 #2560).

- **Auditoria por modulo** (navegador real, 8 vistas): 0 errores de consola,
  0 HTTP>=400. Informe: `estado/HQ_234/AUDITORIA_FRONTEND_MODULOS.md`.
  Faltaba frescura, no datos. Declarado: capa decisiones del Atlas (585 nodos
  derivados) != tabla decisions (588 accepted); cobertura tarda segundos.
- **AUTO #2558**: refresco suave cada 30 s y ante cambio de GSH (guardas:
  foco en campo, drawer abierto, pestana oculta; en Sesion solo chrome);
  hora de datos en la chrome; ?cargar mas? en Sesion amplia la ventana
  600->8000 al agotarla; backup sin sha fijo en el texto.
- **ACCIONES #2559**: whitelist `/api/actions/*` (validar sin diario,
  proceso+cotejo, limpiar >=1d, regen 501 honesto sin script, paquete como
  job unico async con estado en `/api/actions/estado`) + panel
  ?Mantenimiento por script? en la Vista Motor. Verificado en vivo:
  validar VERDE rc=0 (12s), proceso con cotejo, desconocida 404, regen
  REGEN_OK (22s) y paquete FINAL35 completo por el boton (rc=0).
- **Molde25 #2560**: overlay completo; genesis REAL31 73/73 (hijo c1c7fc93...).

## Actualizacion 2026-12-12 (tarde 3) ? frescura total + limpieza completa (#2561-#2565)

GSH vivo: `71a21c21553f125f3c7b5994119d3514a50110f1f064c07a15e396e902607c4a` (changeset 2565) ? validate **73/73 VERDE** ? paquete FINAL36
**118/118 por el boton por script** (job rc=0) ? zip `27406893B` sha `7c9298aa1467e447708f0d57223fd0e9d8ed506a607cb7c55397667d47321afb`
(posterior a molde26 #2565).

- **BUILD #2561**: `/api/status` publica `ui_build`; la SPA recarga duro al cambiar el codigo UI (guardas foco/drawer/oculta), sin Ctrl+F5 manual. El no-store ya existia: el problema era la SPA viva.
- **COBCACHE #2562**: cobertura cacheada por GSH exacta en el gateway. Medido en vivo: fria 1403ms, caliente 2ms (desde_cache=true). Nunca rancia: GSH nueva recalcula.
- **VIVO #2563**: si el SSE se corta, la chrome declara SIN VIVO con hora y antiguedad de los datos; se limpia sola al reconectar.
- **LIMPIEZA #2564**: el inventario de copias suma tgd_broker (412) y p28_/p29_ (medido 1762 totales, 101 de >=1d); ejecutada: 103 borradas. Solo TEMP, el proyecto no se toca. P42 ok.
- **Molde26 #2565**: genesis REAL32 73/73 (hijo 21fc6a02...). FINAL36 via boton rc=0.

## Actualizacion 2026-12-12 (tarde 4) ? propuestas 4-8 (#2566-#2572)

GSH vivo: `6aff55b12a1c9ef40f99943cdcabf7dd0825907a9ad87f5447adfa3a040708e2` (changeset 2572) ? validate **73/73 VERDE** ? paquete FINAL37
**118/118 por boton** (job rc=0, 1785s, registrado en el historial) ? zip
`27483022B` sha `49930943f7982bed87c76a6870fd7c189b8797ee44025c78a6ee4913a0e55589` (posterior a molde27 #2572).

- **TIMEOUT #2566**: timeoutMs en api.mjs (error TIMEOUT tipado); cobertura/dataset/patrones con aviso a los 8s y boton reintentar.
- **CANCEL #2567 + FIXH9 #2568**: cancelar paquete por arbol (taskkill /T /F con guarda de plataforma en variable; resto SIGTERM), rc=-2, 409 sin job. Verificado en vivo con job real cancelado + regen/validate restaurado. El validate llego a ROJO 72/73 por H9 literal y se corrigio por la puerta en FIXH9 (sin amnistia).
- **HIST #2569**: ACCIONES_HISTORIAL.jsonl (ts/accion/rc/duracion) por cada boton; /api/actions/historial + historial_ultimo en estado; ultima accion visible en el panel.
- **HIJO #2570**: boton hijo-fresco (staging HIJO_FRESCO_<ts> + instalar_molde, genesis sin encender nada). Verificado en vivo: rc=0 en 137s, hijo fresco 73/73 (gsh f8fb78e2...).
- **ATLAS #2571**: leyenda declara capas=nodos derivados vs decisiones en BD; _sinGuia impide que el tour reaparezca tras refresco suave. (Log ATLASDEN: BATERIA_V62_ATLAS.log ya estaba anclado en #2155 y fue restaurado intacto.)
- **Molde27 #2572**: genesis REAL33 73/73 (hijo 3971deaa...). FINAL37 por boton rc=0.
- Residual declarado: el % aprox por bitacora apenas se movio en FINAL37 (la salida de tgd_package va buffereada al pipe); los segundos transcurridos si son exactos. Mejora siguiente posible: lanzar con -u (unbuffered).

## Actualizacion 2026-12-12 (tarde 5) ? decisiones/checks vivos + Flujo sin falso vencido + hijo actualizado (#2573-#2579)

GSH vivo: `4ce63de5922e05492374ba739cbd26ed720e6b02250a7cfff73d9226a5e15773` (changeset 2579) ? validate **73/73 VERDE** ? paquete FINAL39
**118/118 por boton** (rc=0, 1546s) ? zip `27567493B` sha `ab344c048b8c36412a74b9c0f900b2f92f50ab27b163dc549b8b9b284e3c760e` (posterior a molde29 #2579).

- **Diagnostico (medido)**: en la ventana de 600 eventos habia decision=0 y check=0 (totales 524/10 historicos fuera del corte). Causas: branches solo de audit_reasoning historico; checks solo de 9 evidencias viejas; decisiones nuevas y corridas nuevas nunca entraban. No se retiro nada: se alimento cada mecanismo.
- **EVENTOS #2573 + FIXREP #2576**: ultimas 400 decisiones de tabla como eventos con branch (ts = fecha+mediodia UTC declarado), ultimo FINAL*.log como check vigente (busca en ambas evidencias), representantes top-up a 3 por tipo en ventana. Verificado en vivo: ventana600 decision=3 check=3, check = FINAL37 (118/118).
- **FLOW #2574**: la tira deriva de fuentes vivas: validate por ultima audit_sessions (gsh_al_cierre vs vivo; VERDE sesion vigente medido, adios falso vencido), baterias por ultimo FINAL (118/118), drill vencido declarado con su orden. El vencido de la captura era artefacto VALIDATE_FINAL_V62.json de otro GSH + PACKAGE_FINAL.out congelado (105/105): fuentes que nadie regeneraba.
- **UNBUF #2575**: paquete con -u; el % por bitacora se movio 5->57 en FINAL39 (la bateria interna bufferiza el resto; segundos exactos siempre).
- **FIXHIJO #2578**: HIJO-VERIFIED se reconoce a si mismo (LLAVE_HIJO.txt+SEMILLA_V3.json; el padre no los tiene y su ruta 08_Hijo sigue intacta). Sandbox fiel con check=True en ambos contextos.
- **Molde28 #2577 + Molde29 #2579**: genesis REAL34/REAL35 73/73.
- **Hijo real ACTUALIZADO** (orden expresa): respaldo prev_20261212 (original) y prev_molde26 intactos; reinstalado fresco desde molde29 en TGD_NUEVO_PROYECTO: INSTALAR rc=0, microtest 9/9, refuerzos VERDE, **validate 73/73 VERDE en su raiz (gsh 38d463bd...)**, llave nueva en destino. **NO encendido** (7432/7434 sin listener): encenderlo sigue esperando orden.
- Log BATERIA_V62_ATLAS.log (#2155) restaurado intacto tras sobrescritura accidental (git checkout; sin linea en git status).

## Actualizacion 2026-12-12 (tarde 6) ? pregunta de necesidad registrada (#2580)

GSH vivo: `42d465b84e196be0cac4c8c4f976b159d59c7309f639faff86f6a79ca103d341` (changeset 2580). Solo pregunta, sin recortes: **ADR-HQ-AUDITORIA-NECESIDAD**
registra la respuesta medida (informe `estado/HQ_234/AUDITORIA_NECESIDAD.md`): no todos los procesos/ciclos
son igualmente necesarios ? nucleo necesario en uso, periferia cara/poco ejercitada/dormida y ceremonia
revisable, con numeros de uso y coste por capa. Sin molde ni repaquete (no cambia motor/frontend;
paquete_listo sigue OK).

## Actualizacion 2026-12-12 (tarde 7) ? auditoria forense + patron de poda (#2581)

GSH vivo: `b5268a94faa49be41b6f99714562a028788206fafb1000cea964f645907d6757` (changeset 2581) ? validate **73/73 VERDE** ? sin molde/repaquete (solo decision + patron).

- **AUDITORIA_FORENSE.md** (estado/HQ_234): 34 hipotesis con veredicto medido sobre las previas (BATOPT_DIAG E2).
- **Ruido**: criterio declarado (sin novedad ni transicion). defect_log: 78334 filas, 4477 primeras apariciones, **0 transiciones**, 94.28% sin novedad; pero anclado al manifiesto (tgd_checks_v2 hasta_id) -> poda solo con reanclaje + equivalencia.
- **Cuello**: _copia() 120 llamadas en bateria; copytree hoy 2.62s, _copia real 8.85s (n=1, varianza), hardcopy dic-10 1.477s; BD 50MB copia en 0.04s (dominan operaciones por fichero: 2213 ficheros/94.7MB). Re-medir A/B antes de optimizar.
- **Raiz**: 35 zips (463MB), 98 spec_*.json, git 8280 entradas (estado 6971). Clasificados podables fuera de gobernanza tras verificar referencias; nada borrado en esta tanda.
- **PAT-PROC-PODA-001 registrado** (forma_procedimiento activa): telemetria -> equivalencia en copia -> negativa que dispara -> reversion probada, con battery_proof PODA-SEGURA. Ninguna poda sin recorrerlo.

## Actualizacion 2026-12-12 (tarde 8) ? optimizacion cuantificada aplicada (#2582-#2583, FINAL40)

GSH vivo: `aedf035bdc0e0f5bcdc47e1301020132ee465c181590d6e96457a80d1474d34f` (changeset 2583) ? validate **73/73 VERDE** ? paquete FINAL40
**118/118 por boton en 905s (FINAL39: 1546s; -41.5% medido)** ? zip `27620764B`
sha `f61a571c67243f771397938c0555dcef9519d4b3684206c5a29c0981fed75290` (posterior a molde30 #2583).

- **OPT #2582**: _copia hibrida segura (zips por enlace duro auditado + copias reales en 8 hilos; _copia caliente ~1.25s vs 3-6s). Rechazadas con evidencia en OPTIMIZACION_CUANTIADA.md (32 hipotesis): evidencia enlazada (corrompe snapshot, C2), copia minimal (68/73), motor enlazado sin auditoria, mas workers, in-process. Techo tgd_battery 66000 declarado.
- **Molde30 #2583**: genesis REAL36 73/73 (hijo 51046c5e...). FINAL40 primero con progreso visible 5->57->98%.
- El hijo real queda en molde29 (73/73 sin encender); reinstalarlo a molde30 espera orden tuya.

## Actualizacion 2026-12-12 (tarde 9) ? pool de copias aplicado (#2584-#2589, FINAL43 en 672s)

GSH vivo: `82edc9da587de5c371d48a074fe74e5b13ecddfda4d51f30ac02961f4a24c5d7` (changeset 2589) ? validate **73/73 VERDE** ? paquete FINAL43
**118/118 por boton en 672s** (FINAL40 905s, FINAL39 1546s: -56.5% acumulado) ?
zip `27704516B` sha `35e3d0befbb0cd0edb4339aa2861eb1f11d4f7543cdcb6f181f4d62632acb404` (posterior a molde33 #2589).

- **RESET #2584**: _copia() reutiliza copias liberadas con reset auditado (stat+recopia en hilos, BD siempre recopiada, re-enlaces, extras borrados; sin marcador = rmtree clasico). Ciclo crear+liberar 0.19s medido; correccion verificada en 3 procesos frescos + P42.
- **FINAL41/42 abortaron fail-closed** (89/118 y 106/118, nada empaquetado): B._liberar_copia sin alias en familias con import perezoso (f10/f11, luego f8/f9). **FIXLIB #2586 + FIXLIB2 #2588**: wrappers por modulo como _copia(); casos reales aislados True en las 4 familias.
- **Molde31 #2585, Molde32 #2587, Molde33 #2589** (genesis REAL37/38/39 73/73). FINAL43 rc=0 672s con progreso visible.
- El hijo real queda en molde29 (73/73 sin encender); molde33 disponible en el zip para cuando ordenes reinstalar.

## Actualizacion 2026-12-12 (tarde 10) ? auto-cuestionario registrado (#2590)

GSH vivo: `c5687f98f58d14b1afdcc5e17f29b659d40f30be7b7e7ac154260734a2b40fb6` (changeset 2590). Solo decision+tarea, sin codigo: **ADR-HQ-AUTOAUDITORIA** con
`estado/HQ_234/AUTOAUDITORIA.md` (15 preguntas respondidas con mediciones del dia: mejora con calidad
intacta 118/118 y -56.5% de wall; hijo en molde29 sin heredar aun la optimizacion (92/101 iguales,
validate propio 73/73); limpieza sandbox segura ejecutada (50 hoy, validate+git limpios tras ella);
dataset v8 sirve como corpus pero congelado 05:53 y sin entrenar (NO_MEDIDO); deuda nueva declarada
(techos, wrappers, complejidad del pool); cero podas ejecutadas).

## Actualizacion 2026-12-13 (tarde 11) ? herencia siempre + dataset vivo (#2591-#2592, FINAL44)

GSH vivo: `f5f9e3849ced724263e4d4ab898f805860904398d21a91d6701d570b0cfe50e4` (changeset 2592) ? validate **73/73 VERDE** ? paquete FINAL44
**118/118 por boton en 783s** ? zip `27752659B` sha `9a255b9a8640dfdedefa0e00218a37c311b01be5e6b3601e41af5769d5c2f8be` (posterior a molde34 #2592).

- **DATASET_v9 exportada** (accion existente): 2397 specs unicas (split 1917/480 corte 2111), rutas 8->0, registrada en ssot_meta. Ya no congela sin avisar:
- **HERENCIA #2591**: tgd_proceso suma herencia_hijo (sha hijo vs nucleo: nacio PENDIENTE 92/101) y dataset_vigente (rezago >10 specs unicas -> PENDIENTE reexportar).
- **Molde34 #2592** (genesis REAL40 73/73).
- **Hijo real reinstalado a molde34**: respaldo prev_molde29 intacto (y prev_20261212/prev_molde26 anteriores), INSTALAR rc=0, microtest ok, **validate hijo 73/73 VERDE en su raiz (gsh fef7f4f4...)**, NO encendido (7432/7434 sin listener).
- **Cierre del ciclo verificado**: proceso del padre muestra herencia_hijo OK 101/101 y dataset_vigente OK (v9, ?2 por los slices 2591-2592).

## Actualizacion 2026-12-13 (tarde 12) ? alertas honestas + enlaces profundos (#2593-#2595, FINAL45)

GSH vivo: `be2bdee399f4fc2628b6b131a66db4e66dd00a46839f81f9dd880128ef2f540e` (changeset 2595) ? validate **73/73 VERDE** ? paquete FINAL45
**118/118 por boton en 721s** ? zip `27792267B` sha `f58494d71a1d528ff9173bc9b28058f5385e2dab4b1e9970f65dfe5d5926947a` (posterior a molde35 #2595).

- **ALERTAS #2593**: CHECK.json historico (2026-12-06, fallo por puertos) ya no pinta rojo eterno (severidad solo <48h, detalle lo declara historico); banner check-rojo solo fresco <24h; PREFLIGHT_* rotulado rechazo esperado de la puerta al iterar. Verificado en vivo: CHECK.json sale info/historico.
- **ENLACE #2594**: drawer de evento -> origen exacto (incidente/HQ-ADV en Auditoria con expediente abierto; negativa a su seccion; check a metrica battery; nodo ADR-HQ-* al Atlas con regex completa + artifact decisions#). Verificado clicando: cs:2595 -> #/audit?incidente=HQ-ADV-2595 abre el expediente; atlas?nodo= fija el buscador en el nodo. 0 errores de consola.
- **Molde35 #2595** (genesis REAL41 73/73). FINAL45 rc=0 721s. TEMP tras el pool: 622 copias (antes 2708) ? reutilizar ademas deja menos residuo.
- El hijo sigue en molde34 (validado, sin encender) correctamente al dia en motor (herencia_hijo OK mide .py); la UI nueva del molde35 llega al reinstalarlo o a hijos nuevos.

## Actualizacion 2026-12-13 (tarde 13) ? Flujo sin tour y sin duplicados (#2596-#2598, FINAL46)

GSH vivo: `c51b6a23ca40ddb4f892c9424c582b1ec801d0aac3cd91c3e039f608fb59d1f7` (changeset 2598) ? validate **73/73 VERDE** ? paquete FINAL46
**118/118 por boton en 660s** ? zip `27832457B` sha `95fb6184ae11def98d64a0e005389af3a0d74f3bf6b241702d3868e38b0587cc` (posterior a molde36 #2598).

- **TOUR #2596**: diagnosticado en navegador: Flujo cargaba completo (etapas/DFD/bateria/procesos, 0 errores) pero el tour tapaba la vista en cualquier ruta si nunca se salto, y cada recarga por cambio de codigo lo reiniciaba. Ahora solo arranca en Atlas y se salta solo (persistido) al navegar fuera; etapas con esqueleto de carga.
- **MIRADA #2597**: adios 'El mismo camino, dos miradas' (eran 3 botones + tabla duplicada). Ahora: 'El recorrido de un cambio' con Etapas (simple) por defecto; Plano tecnico contiene la tabla de Procesos (movida, mismo #proc-table) en vez de duplicarla abajo; Datos que viajan intacto.
- **Molde36 #2598** (genesis REAL43 73/73). Verificado clicando: aterrizar en #/flow sin tour, etapas pobladas, Plano tecnico muestra Procesos (43 filas) dentro del panel. 0 errores de consola.
- El hijo sigue en molde34 sin encender (motor al dia 101/101; UI molde35/36 llega al reinstalar).

## Actualizacion 2026-12-13 (tarde 14) ? Atlas sin espera muda (#2599-#2600, FINAL47)

GSH vivo: `ceece5060ea22d20729878640984e5a359a214104e5f291bf0f67b2f542f82ef` (changeset 2600) ? validate **73/73 VERDE** ? paquete FINAL47
**118/118 por boton en 702s** ? zip `27859912B` sha `dff8442c1622115e05ad4025abc3d82e69ce8a567896b2dff4de5d741d7da9d9` (posterior a molde37 #2600).

- **GRAFO #2599**: /api/graph cacheado por (scope,GSH,layers) exacta en el gateway (desde_cache declarado; en reposo 70-115ms sin cache, el hit evita recalcular 4 tablas bajo carga) y la vista Atlas pide con timeout 20s + aviso a los 8s + reintentar: nunca 'leyendo el grafo...' para siempre.
- Verificado en navegador: Atlas pobla (793 de 1458 nodos, loading oculto) sin errores.
- **Molde37 #2600** (genesis REAL44 73/73). FINAL47 rc=0 702s.
- dataset_vigente en ?10 (borde del umbral): la proxima exportacion v10 avisara al superarlo; exportar es un clic del panel Motor.

## Actualizacion 2026-12-13 (tarde 15) ? el frontend respira + hijo al molde39 (#2599-#2604, FINAL49)

GSH vivo: `8045cbdc33083c09879f59eefe16029aaa2f5d292eb3e67cb1b7323eee193c3b` (changeset 2604) ? validate **73/73 VERDE** ? paquete FINAL49
**118/118 por boton en 692s** ? zip `27920759B` sha `2646ea81d371891d9e85fc263f6bbcf532a40c09b205f25593cb00218743df2c` (posterior a molde39 #2604).

- **GRAFO #2599**: /api/graph cacheado por (scope,GSH,layers) en el gateway + timeout 20s/aviso 8s/reintentar en la vista Atlas (nunca 'leyendo el grafo...' muda).
- **RESPIRA #2601**: collectSession cachea 2s por (scope,limit) - era ~950ms sincronicos por llamada invocados por poll 5s + push SSE 10s + broadcasts, bloqueando el bucle del gateway en cascada (todo esperando: Atlas/Motor/Sesion a la vez). api.get con timeout por defecto 25s; Sesion sin solapes y con error visible/reintento por pulso. Medido: sesion frio ~1.0s -> caliente 0.29s (serializacion del payload de 2.5MB domina el hit).
- **FIXVIG #2603**: vigente de dataset por numero de version en gateway y proceso (v10 ya no queda tapada por v9 lexicografico); la exportacion v10 fuera de TX dejo H01/NEW-02 interim que el govern re-anclo a 73/73.
- **Molde37 #2600 + Molde38 #2602 + Molde39 #2604** (genesis REAL44/45/46 73/73). FINAL49 rc=0 692s.
- **Hijo reinstalado a molde39** (respaldo prev_molde34 intacto; validate hijo 73/73 VERDE gsh 0f7a8e06; SIN encender). herencia_hijo OK 101/101 verificado desde el padre tras el cambio de proceso; dataset_vigente OK v10 ?2.

## Actualizacion 2026-12-13 (tarde 16) ? el gateway respira de verdad (#2599-#2606, FINAL50)

GSH vivo: `5220ddbe75e098f63b78d987fe1aa7c7fa308d2b0b6a1ce20b030b9bb8090e04` (changeset 2606) ? validate **73/73 VERDE** ? paquete FINAL50
**118/118 por boton en 1060s** (varianza de maquina entre corridas con pool: 672-1060s) ?
zip `27949378B` sha `dcbe1a1e3fdd0236172ea9491e1113bb75442d520fd5aa9adfc278505e755956` (posterior a molde40 #2606).

- **Causa raiz del 'todo esperando' (medida)**: collectSession ~950ms sincronicos por llamada (limit 600), invocado por poll UI 5s + push SSE 10s + broadcasts: bloqueaba el bucle del gateway en cascada; sin timeout en la mayoria de fetches, la espera era muda e infinita percibida.
- **GRAFO #2599**: /api/graph cacheado por GSH exacta + timeout/aviso/reintentar en Atlas.
- **RESPIRA #2601**: cache TTL 2s de sesion + timeout cliente 25s en api.get + anti-solape en Sesion.
- **RESPIRA2 #2605**: la cache de sesion pasa a huella de cambio (BD+WAL size@mtime + outbox; tope 30s): sin cambios se reutiliza entre polls (medido caliente ~0.29s vs ~1.0s recalculando; la serializacion del payload de 2.5MB domina el hit) y con cambios recalcula al instante. Chrome sin status inicial declara 'sin vivo reintentando hace Xs' en vez de 'conectando...' eterno.
- **FIXVIG #2603**: vigente de dataset por numero en gateway+proceso+README (v10 exportada 2409 unicas registrada; su registro fuera de TX dejo H01/NEW-02 interim re-anclado por el govern, patron v9).
- **Molde37 #2600, Molde38 #2602, Molde39 #2604, Molde40 #2606** (genesis REAL44-47 73/73). FINAL50 rc=0.
- Verificado en navegador: Atlas/Flujo/Sesion pueblan sin 'cargando/leyendo' eterno, 0 errores de consola. Hijo en molde39 sin encender (herencia_hijo OK 101/101; dataset ?4).

## Actualizacion 2026-12-13 (tarde) ? deteccion DSH + plugins + fechas (#2607-#2614, paquete serial 118/118)

GSH vivo: `aebae40b6ffd1d157797d5e6174f18e41c850aac2b605abb9910c56cc26f87cd` (changeset 2614) ? validate **73/73 VERDE** ? paquete completo serial (workers=1) **118/118** ? zip `28090727B` sha `a20737de6a4e645f419a7cf5a2887154b766429d6e2ca73dc0b915db652ce1c6` (posterior a molde43 #2614). Paralelo medido inestable en esta maquina: 117/118 y 107/118 (interferencia del snapshot compartido en P25/P26/P27); serial es la aceptacion determinista.

- **DSHDET #2607 + gobierno #2608**: la vista Harness declaraba OpenCode 99% (score 8) con la sesion activa en DeepSeek Harness. Causa medida: el gateway (7433) heredo OPENCODE_* de su lanzador ya muerto y el peso por entorno (x3) dominaba; ademas collectLogSignals(dsh) tardaba >120s (expand() reescaneaba la base en cada recursion sobre ~/.dsh). Fix: senales DSH reales en harness.mjs (env DSH_PROFILE/PROFILE_DIR/INSTALL_DIR/NODE_EXECUTABLE, proceso DeepSeek Harness en cadena/lista, configs reales del perfil), peso de cadena 6 simetrico (OpenCode intacto desde OpenCode: sandbox huerfano opencode 7 > dsh 3), expand() de una sola caminata acotada (dsh 48ms en vivo, opencode 0ms), globs DSH concretos (sesiones .jsonl.zstd). En vivo tras relanzar desde DSH: detected=dsh score 18 conf 0.99 alertas 0.
- **FIXP2711 #2610**: la bateria serial media 117/118 con unico fallo P27.11 (score malformado 7.5 -> jev_sin_configurar en vez de jev_respuesta_malformada): el caso interceptaba el transporte pero el gate de llave cortaba antes sin TGD_JEV_API_KEY ambiental. Fix hermetico de una linea en el caso (llave mock sin red); aislados P27.11/P27.9/P27.1 = 3/3.
- **FECHAS #2612**: 3 decisiones (#2607/#2608/#2610) traian la fecha fija 2026-12-10 del tooling govern_slice (medido: 650 decisiones, 0 sin fecha). Corregidas por sustitutas con fecha real 2026-12-13 y supersedes (la decision es inmutable); govern_slice ya usa fecha dinamica.
- **PLUGINS #2613**: la deteccion DSH escanea los bundles del perfil activo (package.json dsh.profile.bundles) y los publica como evidencia bundles:N + per_harness[dsh].plugins + summary.dsh_plugins; la vista los pinta en el detalle por harness. Medido: 29 == perfil real, en sandbox y en vivo.
- **JEV**: OPENROUTER_API_KEY existe en ambito de usuario pero no en el proceso del gateway (por eso el panel decia falta variable). El gateway se relanzo propagandola solo en memoria del proceso hijo (nunca en archivos/BD/logs); /api/status responde configurado=True fuente_llave=OPENROUTER_API_KEY en 148ms en caliente. La llave tampoco vive en el entorno de la sesion DSH del operador: cada relanzamiento debe propagarla igual o el panel volvera a decir ausente (correcto, no inventado).
- **Tiempos sin cuelgue (medido en vivo)**: /api/status 148ms caliente (5.0s la primera llamada tras relanzar, bajo carga de bateria el endpoint llego a esperar segundos: el bucle unico del gateway se bloquea con detectHarness sincrono ~1.8s en force); /api/harness cacheado 43ms; /api/session ~2.9-3.5s por llamada (payload 1.8MB; la cache por huella no siempre hits porque la BD/WAL se mueve). Deuda nombrada: pintar Sesion por estrato/progresivo y acotar el force de deteccion; ningun bucle infinito medido (polls con guardas de foco/drawer/oculta #2558 + timeouts #2566).
- **Molde41 #2609 (REAL48), Molde42 #2611 (REAL49), Molde43 #2614 (REAL50)**: genesis frescas 73/73 sin encender hijos (gsh hijo 4da33494..., 20e528d1..., 179ed2b0...). Hijo real sigue en molde39 SIN encender (herencia_hijo 100/101: atras tgd_battery_f11d.py; su reinstalacion espera orden expresa con respaldo). Dataset reexportado a **DATASET_v11** (2421 unicas, delta 0) por la accion de la Vista Motor; su registro de meta exigio regen para re-anclar H01/NEW-02 (patron FIXVIG).
- **Limpieza**: proceso --limpiar-copias ejecutado en el cierre (130 + 45 copias >=1d eliminadas). Pendientes nombrados no bloqueantes: encoding baseline (13, declarada en ledger), herencia_hijo (arriba), y la deuda de tiempos de Sesion/force.
