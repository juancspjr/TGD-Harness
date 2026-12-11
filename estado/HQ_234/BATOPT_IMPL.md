# BATOPT · Registro de implementación (por la puerta, con sandbox equivalente)

Diagnóstico previo: `BATOPT_DIAG.md` (mismo directorio). Experimentos: `estado/BATOPT_EXP/`.
Cada slice: sandbox en copias (veredictos + tiempos antes/después + negativa que sigue
disparando) → spec → preflight → amend `--expect-hash` → regen → hallazgo → validate.
Nada se aplicó sin su sandbox. Los abortos quedan registrados como tales.

## Slices gobernados

| Slice | Changeset | Qué cambió | Sandbox (antes → después) | Resultado |
|---|---|---|---|---|
| S1 workers | **#2138** `ae682567…` | Default de paralelismo `cpu//2` (tope 4) en `tgd_battery_parallel.py` y `tgd_package.py`; docstring sin denominador fijo | E3 back-to-back: W1 49,3s / W2 35,2s / W8 42,5s (CPU ×4,7 a W8). Sandbox before: default(4) 47,6s vs 8: 59,2s. After: `workers_usados=2` verificado en JSON, 6/6 idénticos. Varianza entre corridas declarada | Validate 72/72 VERDE 8,1s |
| S2 telemetría | **#2139** `21ab60da…` | `_worker` publica `copias/seg_copias/subprocesos/seg_subprocesos/validar/seg_validar` por prueba (embudo único `tgd_battery`; parchear familias duplicaba, medido) | Conteos E0 exactos en P01 (1/3/1), P06 (1/2/1), P09 (1/1/1), P27.13 (1/10/0); P27.13 interim declarado y conforme post-amend en vivo (1/10) | Validate 72/72 VERDE 8,6s |
| S3 hardcopy | **#2141** `37772bb0…` (+ abort #2140 por techo, registrado) | Copia de ataque con hardlinks solo en subárboles sin escritura in-place (instalador, 10_Frontend, 08_Hijo, 09_Ejemplos, 05/06/07); BD/motor/vistas/instrucciones/evidencia copia real; `_escribible` (unlink-first); guardián por stat en worker y serial (snapshot cambiado = INVÁLIDO); caso nuevo **P36**; re-claveo de caché de selección en `tgd_testsel.py`; excepción de techo `tgd_battery.py` 60000B/38 | `_copia()` mediana 4,915s → 2,51s (full-hardlink 1,477s descartado: negativa in-place corrompe el snapshot y el guardián lo detecta). P01/P06/P09/P36 conformes, snapshot intacto por stat+sha | Validate 72/72 tras deriva |
| S3b deriva | **#2142** `4669b3c2…` | `contract_sync` raíz: deriva arista `usa` f11d→battery declarada en contrato (patrón #2100); llave raíz exigida por el amend, verificada en sandbox dentro de copia (OBS-2 ROJO→VERDE en la copia; GSH final de copia == vivo) | Validate completo 72/72 VERDE 7,7s |
| S5 casos nuevos | **#2144** `907c0df…` (+ abort #2143 por techo 60142>60000, registrado; techo declarado 61000B) | Casos **P37** (UTC-EXPLICITO plantado: baseline VERDE → ROJO con archivo/línea) y **P38** (tamper de caché AST firmada + clave errónea = mismo VERDE por recomputo). Denominador 98→**100** | P37 completo en sandbox; variante tzinfo no dispara (discrimina); variante drift rompe F09 (P38 no tautológico); P38 interim declarado pre-amend, **conforme post-amend** (frío/tamper/clave-errónea True, 90 entradas) | Validate 72/72 VERDE 8,1s |
| S5b P38 | **#2145** `dc958401…` | P38 corre con `--sin-diario`: con clave errónea el validate acierta F09 pero aborta al sellar checkpoint (fail-closed correcto); aislar la caché de ese sellado | Post-amend: P38 conforme (16,7s), frío/tamper/clave-errónea True | Validate 72/72 VERDE 8,0s |

## FINAL9 — batería completa re-ejecutada tras el lote (2026-12-11)

`tgd_package.py --solo-pruebas` con el default nuevo (workers=2), log
`BATERIA_V62_FINAL9.log` sha `c92b91be8fd7c72f557b1aa65be5c5d5d599d3f58a70f304287bdfa9827d9f54`:

| Métrica | FINAL8 (antes) | FINAL9 (después) |
|---|---|---|
| Casos | 97/97 | **100/100** (+P36/P37/P38) |
| Pared | 1046,0s | **985,9s** (−5,7% con 3 casos más) |
| Workers | 8 (explícito) | 2 (default nuevo) |
| Suma de segundos por prueba (pool) | 7027,1s | **1586,9s** (−77%) |
| Mediana por prueba (>0s) | 62,6s | **12,1s** |
| Máxima por prueba | 281,1s (P26.6) | **62,0s** (P14) |
| Pruebas >120s | 15 | **0** |

La pared solo baja 60s porque ahora domina la pre-fase de familias
(f15+f16 dedicadas, ~190s estimados: el JSON no publica sus segundos,
siguen ~0 — telemetría ciega en familias declarada en S6). El trabajo
del pool colapsó por la contención eliminada (W8→W2) y la copia abaratada.
Telemetría FINAL9 (pool): **93 copias (630s)**, **332 subprocesos (825s)**,
15 validate dirigidos. P36 4,8s · P37 15,0s · P38 18,9s, los tres conformes.
Ningún caso previo perdió detección: los 97 originales siguen CONFORME.

## Evaluados y NO aplicados (con evidencia, sin changeset)

- **S4 auditoría `--solo`**: 0 sitios convertibles sin perder amplitud.
  Los `_validar(copia)` completos restantes asertan totales (conteos
  `[ROJO]`, VERDE total vía `_verde_total`) o escriben la evidencia de
  paquete reproducir_* (precedente slice B: se quedan FULL por diseño).
- **S6 solape familias↔pool**: descartado medido en copia (dedicado
  197,8s vs solapado 194,8s; pool inflado ×4: P01 9,1→36,4s). Se conserva
  la pre-fase dedicada de #2097. Nota honesta: con la corrida completa
  la proporción familia/pool es distinta a la del subconjunto; un solape
  a workers=2 sobre la corrida entera queda como candidato futuro con su
  propio sandbox A/B completo, nunca por analogía.
- **S7 snippet `_py` persistente**: prototipo en copia con veredictos
  preservados en P01/P06/P09 (snippets servidos: 2/1/0) pero paredes
  inconclusas por la varianza de copia entre corridas separadas.
  Diferido: la telemetría FINAL9 (332 subprocesos, 825s) da el mapa
  exacto por prueba para atacarlo con controles de contaminación
  baseline antes de gobernar nada.

## Frontend

| Slice | Changeset | Qué cambió | Evidencia |
|---|---|---|---|
| BATOPT-Front | **#2146** `5fca83e7…` | Panel de Flujo: título/summary sin denominador tecleado (el total lo da el artefacto), columnas **copias/subprocs.** desde telemetría, `BAT_CHECK` P36/P37/P38, grupo «P36–P38 · guardianes BATOPT»; ejemplos de ayuda 100/100 y 99/100 | `node --check` rc=0 en ambos; servidor 7431 sirve disco==editado con las marcas nuevas; validate 72/72 VERDE post-amend (8,7s) |

`INT-BATERIA-97` (tools/interpretations.mjs) queda **intacta a propósito**:
describe su corrida histórica congelada (`estado/BATERIA_HA2.log`, 8 workers),
no la vigente; reescribirla falsearía el registro.

## Archivos que quedaron obsoletos o reemplazados

- `BATERIA_V62_FINAL8.log` (taller evidencia y estado): prueba vigente
  reemplazada por FINAL9 como evidencia corriente; se conserva como
  histórico (es el «antes» de esta medición).
- `11_pruebas_activas_v7_5.json`: la corrida FINAL9 sobrescribió el
  artefacto de FINAL8; los agregados de FINAL8 sobreviven citados en
  `BATOPT_DIAG.md` §1 y arriba (suma/mediana/máxima), ya no el detalle.
- Textos «Las 97» / «ver las 97» (flow.mjs) y ejemplos 97/97, 96/97
  (help.mjs): reemplazados por total-desde-artefacto y 100/100, 99/100.
- Ruta `copytree` integral de `tgd_battery._copia`: reemplazada por
  `_copia_arbol` (whitelist). Sobrevive copytree en las copias propias
  de las familias f15/f16 (no tocadas en este lote; candidatas a unificar).
- Default workers=8/núcleos en docs de slices J/M (`BATERIA_DIAG_2.md` §12):
  histórico; queda superseded por §13 de este registro. No se reescribe.
- Logs de prueba S3/S5 (taller evidencia): superseded por S3B/S5B tras
  los abortos #2140/#2143 (la puerta exige log nuevo por changeset).
- Directorios de conversión push en `%TEMP%` (conv8): reemplazado por
  conv9 en el push de este cierre; los restos en Temp son inofensivos.

## Cierre verificado

- Validate final ×2: **VERDE 72/72** (8,69s / 8,86s), GSH `5fca83e7f3057ed98c8bd91bec9081bb25cc33fbba7b22cb0d527e62458647ce`.
- Faro **0.9809** VERDE, motivos `[]`. Build `bc158163db170fc5` reproducible — NO entrega (sin recibo externo).
- Changesets del lote: aplicados #2138, #2139, #2141, #2142, #2144, #2145, #2146;
  abortados registrados #2140 (caché de selección/techo) y #2143 (techo).
- Dependencias: cada spec declaró su impacto completo (la pared exigió
  nodos nuevos en S3/S5/front — PDR-009, PDR-003, f11d, ADRs de mejora);
  la arista `usa` f11d→battery quedó derivada en #2142 y OBS-2 en verde.
- Pendiente declarado: H-G4/H-G5/H-C5a (Propietario), hijo en vivo sin
  arrancar, remoto `tgd` sin forzar, molde instalador por sincronizar
  cuando se autorice (los hijos no heredan solos), S7 diferido con mapa.


## Fase 2 (2026-12-11): custodia, molde, deps, Atlas y Rust

Orden del Propietario: aceptar riesgo H-G4, copia de custodia H-G5 (hijo SIN
encender), sincronizar el molde asegurando funcionamiento, y rehacer el uso
del Atlas para que los agentes conozcan dependencias obligatoriamente.

- **H-G4 riesgo aceptado** registrado en `estado/CUSTODIA_HIJO_20261211.md` y
  en el escalamiento. El respaldo sigue en claro por aceptaci?n formal (no es VERDE).
- **H-G5 copia de custodia** creada fuera del repo
  (`C:\Users\juancarlos\TGD_CUSTODIA\hijo_TGD_NUEVO_PROYECTO_20261211\`),
  verificada byte a byte (sha256 `da48866d?`). El hijo real NO se encendi?.
  Sigue abierto el drill de restauraci?n (NO_VERIFICADO hasta hacerlo).
- **Molde #2147 + re-sync #2156**: n?cleo sincronizado dos veces (tras BATOPT y
  tras deps/atlas). Verificado con instalaci?n fresca desde el n?cleo real:
  hijo temporal 72/72 VERDE en ambas (hu?rfano de staging descartable; el hijo
  real intacto y sin arrancar). Medido: 90/90 archivos del motor iguales tras #2147.
- **#2148 `tgd_deps.py`**: consulta de dependencias en 0,18s (superiores/
  inferiores/horizontales), id?ntica al SQL directo; obligatoria v?a tarjeta
  de arranque antes de escribir la spec (la pared ya exig?a el impacto completo).
- **#2150 OBS-2 truncado** (+ abort #2149 por defecto propio del edit, corregido
  y reprobado en sandbox con derivar_grafo real): el generador corta por token
  con marcador; OBS-2 perdona solo la cola truncada legada (fila #211).
- **#2151-#2154 ?rbitro PATTERN**: re-extracci?n de PAT-FORM-SPEC-PROOF-LINK y
  PAT-FORM-ENTITY-RETIRE (drift por los edits a tgd_graph), probada en copia y
  aplicada en vivo por la puerta propia del ?rbitro; regen re-publica y
  validate vuelve a 72/72.
- **#2155 Atlas**: inspector por direcci?n (depsOf == tgd_deps en el grafo real:
  8/13/182), bot?n ?para el agente?, Enter abre nodo, deep-link `?nodo=`.
  An?lisis completo: `ATLAS_ANALISIS.md`.
- **Rust**: evaluaci?n con prototipo medido en `RUST_DOMAIN_EVAL.md`
  (sint?tico 13/13 + cargo check; real itoa 15/15 nombres). Componente
  propuesto: `CAP:EXTRACTOR_RUST_STDLIB` por perfil de dominio. Sin aplicar.


## Fase 3 (2026-12-11): Rust gobernado, Go evaluado, FINAL10

- **Custodia (H-G5)**: copia verificada fuera del repo (sha da48866d?); drill
  pendiente (hijo sin encender). **H-G4**: riesgo aceptado registrado.
- **Molde #2147/#2156/#2159**: sincronizado tres veces; verificado con
  instalaciones frescas temporales 72/72 en cada ronda (el hijo real, intacto
  y sin arrancar). El hueco H07 del extractor nuevo en base fresca se caz? en
  la ronda 3 (71/72) y se corrigi? en #2158 antes de re-sincronizar.
- **#2148 tgd_deps + tarjeta obligatoria**; **#2150 OBS-2** (truncado a media
  palabra al pasar a 91 m?dulos; abort #2149 por defecto propio, corregido);
  **#2151-#2154 ?rbitro** re-extrae 2 formas; **#2155 Atlas** por direcci?n.
- **#2157 Rust R1**: `tgd_rust_extract.py` + `CAP:EXTRACTOR_RUST_STDLIB` en
  probaci?n + caso P39 (denominador 100->101). **#2158 Rust R1b**: usa
  `tgd_common.file_sha256` (arista real; genesis fresca 71/72 H07 -> 72/72).
- **Go evaluado sin aplicar** (`GO_DOMAIN_EVAL.md`): prototipo 9/9 sint?tico
  exacto, fixtures reales 16/17 con diferencias explicadas; sin toolchain Go
  en la m?quina (compilaci?n NO_MEDIDA). Componente propuesto:
  `CAP:EXTRACTOR_GO_STDLIB` + ancla por perfil com?n Rust+Go.
- **FINAL10**: 101/101 conformes, pared 1082.7s, suma pool 1784.4 worker-s,
  mediana 13.2s, m?x 102.3s (P26.6), 0 casos >120s; 94 copias, 332 subprocesos.
  Log sha 372b21ea? La pared sube vs FINAL9 (985.9s) por varianza de m?quina
  y trabajo concurrente durante la corrida (gobiernos/documentos en paralelo);
  el trabajo por caso sigue en el mismo orden (mediana 12.1->13.2s).
  Tras la corrida, NEW-02 qued? ROJO por evidencia nueva sin re-firmar:
  la re-publicaci?n (regen) lo devolvi? a VERDE sin mover el GSH ? el orden
  correcto tras una bater?a es regen antes de declarar el cierre.
- Cierre: validate 72/72 VERDE (GSH a0a1efd2?), faro 0.9809, build
  1fb3a9d5bb230325 reproducible NO entrega.


## Fase 4 (2026-12-11): Go gobernado, ancla Rust+Go, MWG y evaluaci?n frontend

- **#2160 Go R1**: `tgd_go_extract.py` (con tgd_common desde el inicio) +
  `CAP:EXTRACTOR_GO_STDLIB` en probaci?n + caso P40 (denominador 101->102).
  Sandbox: P40 conforme en vivo (items exactos, imports clasificados).
- **#2161 deriva Go**: contract_sync raiz deriva usa go_extract->comun
  (patron #2142; sandbox en copia con la spec real, OBS-2 VERDE en copia y vivo).
- **#2162 ancla de dominio (A1)**: meta DOMINIO_EXTRAER_RAICES por perfil +
  contratos .rs/.go en la misma tabla (hash de superficie por archivo,
  conexiones internas resueltas + el extractor como gobernado-por), derivacion
  generica existente, drift en F09. Puerta abierta documentada en
  _EXTRACTORES_DOMINIO (nuevo lenguaje = extractor + entrada + capacidad).
  Sandbox en copia: sin meta no-op, con meta+amend contratos_dominio=6 y
  edges=8, checks F09/OBS-2/H07/H06 VERDE, drift .rs cazado con ruta y
  restauracion VERDE. Dos defectos propios cazados por el sandbox antes de
  gobernar (Path no importado; clave de archivo con separador Windows).
- **#2163 MWG tablas**: guia responsive-table de Modern Web Guidance aplicada
  a Flujo/Atlas (caption, region+tabindex, scope, sticky, container-type),
  CLI oficial probada en esta maquina; contraste antes/despues medido.
- **#2164 molde4**: nucleo re-sincronizado (Go+ancla+MWG incluidos, 97 py);
  instalacion fresca temporal 72/72 (REAL5). Hijo real sin encender.
- **Evaluacion frontend** (`FRONTEND_STACK_EVAL.md`): React/Astro/Svelte/
  Solid/Vue comparados con docs vivas (Context7); MWG adoptado como criterio;
  A2UI v1.0 como contrato renderer para hijos; Liquid Glass/Xcodeagentico
  acotados a dominio Apple/Swift. Prototipo por framework medido (5/5 en
  muestras por construccion; sin AST real, limite declarado). Sin migrar la
  UI vanilla del taller: los frameworks entran por perfil de hijo.
- **FINAL11**: 102/102 conformes, pared 904.2s (mejor pared con mas casos),
  suma pool 1419.0 worker-s, mediana 13.2->9.7s, max 69.2s, 0 casos >120s;
  P39 5.0s y P40 3.1s conformes. Log sha d5c4b1fb?
  Tras la corrida, la re-publicacion (regen) devolvio NEW-02 a VERDE sin
  mover el GSH (orden correcto: regen antes de declarar cierre).
- Cierre: validate 72/72 VERDE (GSH a6e77659?), faro 0.9809, build
  30f36a0a4a9198b8 reproducible NO entrega.


## Fase 5 (2026-12-11): confirmacion de riesgos residuales + recertificacion

Veredicto por hipotesis del Propietario, medido en vivo (no de memoria):

1. **Certificado atrasado / faro 0.0 ? CONFIRMADO en mecanismo, ya recertificando.**
   El faro publicable exige bateria y juez en el GSH EXACTO vivo: tras FINAL11
   (GSH a6e77659) el slice de honestidad (#2165) movio el GSH a 53c1f000 y el
   faro CLI volvio a 0.0 con motivos BATERIA_OTRO_GSH + JUEZ_HISTORICO (medido
   en este ciclo, no supuesto). Es una deuda estructural de sincronizacion:
   cada changeset posterior a la bateria la invalida hasta re-correrla.
   Recertificacion en curso: FINAL12 (102 casos) al GSH vivo; al terminar,
   selle + regen dejan el faro en 0.9809 medido. El validate no se afecta.
2. **Censo de propuestas ? CONFIRMADO y cerrado.** Habia 154 archivos (no 158:
   confirmado por conteo), registro fechado 2026-12-06 con 148/4/144, y la
   vista cortaba con slice(0,80) ocultando 74. Verificadas las 4 consumidas
   (existen, sha256 coincide): registro actualizado a **154/4/150** con fecha
   2026-12-11 y paginacion real en Auditora (80/pagina con controles y total).
3. **Checks sinteticos con sha nulo ? CONFIRMADO y retirado (#2165).**
   session.mjs fabricaba un check {code: id-metrica, sha256: null} al abrir el
   drawer; catalog.mjs daba CAP-02 en green fijo con artifact/sha null pese a
   contar 22/23. Ahora: Sesion abre sin check inventado (el drawer muestra
   SIN CHECK) y CAP-02 deriva su estado del conteo (22/23 -> gap) con el
   artefacto MAPA_AB vigente y su sha real (probado por importacion directa:
   criteria 313/314 gap, capabilities 22/23 gap, debts gap, todos con
   artifact estado/MAPA_AB_2164.json y sha 050544a0?). El gateway en vivo
   tomara la logica nueva al reiniciarse (no se reinicio sin orden).
4. **Handoff con retraso ? PARCIAL.** El campo fecha seguia en 2026-12-07
   (corregido a 2026-12-11); el campo gsh ya estaba en el vivo a6e77659 tras
   FINAL11 y ahora se actualiza a 53c1f000 en este cierre. Los bloques de
   compactacion historicos conservan sus GSH de su fecha por diseno.
5. **Git sucio ? CONFIRMADO en magnitud.** HEAD commiteado y pusheado
   (verificado por ls-remote), pero el arbol sigue con miles de entradas sin
   rastrear (medido ~7701 lineas de status: borrados de raiz historicos y
   evidencia/validaciones de sesiones). La BD es el registro limpio; el git
   es la copia de transporte. Triage sigue pendiente si se quiere repo limpio.
6. **JEV: el mecanismo trabaja; hoy el proveedor real no esta configurado.**
   jev_evaluations: 13 (6 analogas z-ai-chat OK, 4 sin_configurar, 3 http_error
   contra typesafe/jev-1.14). jev_receipts_v2: **81 recibos reales** servidos
   por typesafe/jev-1.14-20261014 entre 2026-11-26 y 2026-12-02 (todos con
   2 criterios): el endpoint real SI trabajo en esa ventana. Hoy
   TGD_JEV_API_KEY y TGD_JEV_TTL_S estan AUSENTES del entorno (verificado por
   nombre, sin mostrar valores) y OPENROUTER_API_KEY si esta presente: el
   camino vigente es analogico/fail-open declarado (banda JEV_NO_DISPONIBLE,
   veredicto APROBADO con salvedad), nunca un verde inventado. Para volver al
   proveedor real basta reponer TGD_JEV_API_KEY en el entorno del lanzador.
7. **Variables protegidas en el frontend para modelos (propuesta evaluada).**
   Una apikey JAMAS debe vivir en el frontend: todo lo que el navegador puede
   leer es extraible (devtools/red), sin excepcion por ?protegido? en la UI.
   Diseno correcto: secretos solo en el host (variables de entorno del
   gateway/motor, nunca en archivos del repo), y la seccion de configuracion
   en pantalla muestra SOLO estado no secreto (proveedor, modelo solicitado/
   servido, configurado si/no, TTL) leyendo el entorno en el gateway sin
   exponer valores; escribir configuracion desde la UI seria una via de
   escritura nueva que rompe el monitor read-only (405): se edita el archivo/
   entorno y se reinicia, como hoy TGD_CLAVE_RAIZ. Los modelos de agentes y
   subagentes los elige el IDE/harness (fuera de TGD); el modelo de JEV es
   configuracion del motor (TGD_JEV_API_KEY + TTL), declarada en el entorno.
   Recomendacion: no implementar escritura de secretos desde el frontend;
   si se quiere, un slice de solo-lectura de estado (proveedor/modelo/configurado)
   en Sesion/Configuracion, sin campos de clave.


## Fase 6 (2026-12-11): JEV gobernado, gateway reiniciado, FINAL13

- **#2166 JEV-CFG**: proveedor/modelo/endpoint en ssot_meta por meta_set
  (openrouter / typesafe/jev-1.14 / decisions, valores de los 81 recibos
  reales); cargar_env(conn) con precedencia entorno > meta > .env > defaults;
  la llave SOLO por entorno (TGD_JEV_API_KEY u OPENROUTER_API_KEY, ya presente
  y verificada por nombre sin exponer valor). Sandbox en copia: sin meta
  default typesafe, con meta modelo-sandbox-x, entorno gana a la meta;
  regresion P27.4 conforme. callers cableados (main y jev_auto con su conexion;
  la bateria mock sigue sin conexion por diseno). Status del gateway publica
  el resumen sin secretos. El camino analogico z-ai-chat ya no existe en el
  codigo (solo quedan sus filas historicas de noviembre).
- **#2167 molde5**: nucleo re-sincronizado (JEV-CFG+honestidad incluidos);
  instalacion fresca temporal REAL6 72/72. Hijo real sin encender.
- **Gateway reiniciado** (orden del Propietario, PID nuevo verificado):
  CAP-02 ya se ve en vivo como gap 22/23 con artifact MAPA_AB_2167 y sha real;
  status jev configurado true sin secretos; Sesion fresca (ultimo evento ==
  ultima fila real de la BD; sin eventos nuevos entre acciones gobernadas,
  el mecanismo SSE/poll no tiene atraso medido).
- **FINAL13**: 102/102 pared 862.0s, suma pool 1396.4 worker-s, mediana 10.4s,
  max 57.6s, 0 casos >120s, log sha 922f572e? Orden de cierre correcto:
  bateria -> artefactos desde validate VERDE -> regen (re-ancla) -> validate
  FINAL VERDE sin mover GSH. Gateway: validate 72/72 VERDE gsh ec89675f?,
  faro 0.9809 publicable (artifact FARO_V62_FINAL.json raiz de estado).
- Cierre: validate 72/72 VERDE (GSH ec89675f?), faro 0.9809 publicable,
  build ce1bd086832f16db reproducible NO entrega.


## Fase 7 (2026-12-11): verificacion Auditora/Sesion/Flujo + README humano

- **Analisis por componente** en `AUDIT_SESSION_FLOW_ANALISIS.md` (verificado
  contra APIs reales): casi todo Claro con fuente declarada; mejorables
  menores anotados (espera del censo de glosario, enlace cruzado de
  Necesidades, subtitulos del panel de mando).
- **#2168 Flujo actualizado**: textos de etapa alineados a la arquitectura
  vigente (tgd_deps antes de la spec, JEV en decision, copia verificada,
  bateria telemetrica) + chip JEV sin secretos en Metricas de Sesion.
  Gateway reiniciado por el lanzador completo y verificado en vivo:
  /api/session sirve las etapas nuevas, CAP-02 gap con MAPA_AB_2168,
  validate/faro verdes al GSH vivo. Sesion fresca: el ultimo evento es la
  ultima fila real de la BD; entre acciones gobernadas no hay eventos que
  inventar (SSE 10s + poll 5s medidos, sin atraso del mecanismo).
- **README humano** en la raiz (`README.md`): presentacion para personas
  basada en las vistas autogeneradas (03_Documentacion_Vistas) y la tarjeta
  viva, con numeros de foto fechados y remision a verificar en UI/BD.
- **FINAL14**: 102/102 pared 1066.4s (varianza de maquina compartida;
  rango FINAL11-14: 861.7-1082.7s), suma pool 1775.7 worker-s, mediana 15.5s,
  max 72.2s, 0 casos >120s, log sha 92604e0a? Orden de cierre repetido:
  bateria -> artefactos desde VERDE -> regen (re-ancla) -> validate FINAL
  VERDE sin mover GSH (NEW-02 post-bateria es el transitorio conocido).
- Cierre: validate 72/72 VERDE (GSH a9b5b0a5?), faro 0.9809 publicable en
  CLI y gateway, build abc3442f69db027f reproducible NO entrega.


## Fase 8 (2026-12-11): Sesion/Flujo accionable, Auditoria accionable, atomicidad

- **#2169 S-A (Sesion/Flujo)** + declaracion **ADR-HQ-ATOMICIDAD**: todo pedido
  se descompone en cambiosets atomicos (un slice, un sandbox, una prueba);
  la declaracion de atomicidad como ley de trabajo quedo registrada como
  decision aceptada (el texto invariante solo cambia por enmienda ADR-072).
  Totales por etapa desde la BD (2168 changesets, 334 negativas, 506
  decisiones, 2507 hallazgos, 2720 sesiones, 154 propuestas), colores por
  etapa en N1/N2, subdivisiones (abortados/rojos/avisos), flechas vivas con
  guarda de movimiento reducido, mapa sin solapes al crecer (alto dinamico),
  detalle rico al clic en eventos (drawer con procedencia y enlaces),
  decisiones/rechazos con enlaces a procedencia/Atlas e historial declarado,
  panel de mando con subtitulos, kanban con conteos y vacios explicados,
  metricas con fuente y detalle por numero (13/13) y linea JEV dedicada.
- **#2170 S-B (Auditoria accionable)**: razonamiento con tasa visible
  (con/sin pasos y % sin razonamiento) y filtro por defecto en los SIN pasos
  con accion hacia el evento real (antes se filtraban en silencio);
  leyes citadas reales de la ventana reciente enlazadas al Atlas ademas del
  bloque invariante; glosario sin blanco inicial (?censo en curso?);
  contador de propuestas del outbox en la cabecera de Necesidades.
- **Gateway reiniciado** (lanzador completo): verificado en vivo ? etapas
  con totales y colores, metricas 13/13 con fuente, CAP-02 gap con artefacto.
  Sesion fresca: ultimo evento == ultima fila real de la BD.
- **#2171 molde6**: nucleo re-sincronizado (sesion/flujo/auditoria nuevos);
  hijo fresco temporal REAL7 72/72. Hijo real sin encender.
- FINAL15: pendiente de corrida (102 casos al GSH e8681dae?).


## Fase 9 (2026-12-11): Patrones visible + JEV en Harness

- **#2172 S-C**: metrica Patrones en Auditoria (30 formas del vault, estado
  derivado del artefacto validate, sha real del vault ? verificada por
  importacion directa: green con artifact taller/TGD_Pattern_Vault.json) y
  seccion Modelo de decision (JEV) en la vista Harness: estado visible
  (proveedor/modelo/configurado sin secretos) + selectores de variable de
  entorno (nombre, nunca el valor), proveedor y modelo (seleccion o texto,
  sugerencias de los registros reales) que guardan PROPUESTA con sha via
  intake; la llave sigue solo por entorno y aplicar exige meta_set por la
  puerta (#2166). Gateway reiniciado por el lanzador completo y verificado:
  /api/metrics muestra patrones green y CAP-02 gap con MAPA_AB vigente;
  /api/status muestra jev sin secretos; la UI sirve harness.mjs nuevo.
- **#2173 molde7**: nucleo re-sincronizado (catalogo patrones + harness JEV);
  instalacion fresca temporal REAL8 72/72. Hijo real sin encender.
- **FINAL16**: 102/102 pared 950.4s, suma pool 1563.5 worker-s, mediana 10.4s,
  max 64.6s, 0 casos >120s; log sha 6f6cc77c? Orden de cierre repetido:
  bateria -> artefactos desde VERDE -> regen (re-ancla) -> validate FINAL
  VERDE sin mover GSH. Gateway verificado: patrones 30 formas green con sha
  del vault, validate/faro verdes al GSH vivo 137791f3?, CAP-02 gap honesto.
- Cierre: validate 72/72 VERDE (GSH 137791f3?), faro 0.9809 publicable,
  build 99fc3090fa05f480 reproducible NO entrega.


## Fase 10 (2026-12-11): encoding temprano, proceso obligatorio y dataset

Pedido del Propietario, descompuesto en slices atomicos (cada uno con su
sandbox en copia, su negativa y su medicion):

- **#2174 E1 encoding**: `tgd_encoding_check.py` caza BOM UTF-16, UTF-8
  invalido, nulos y mojibake (construido por codepoints para no
  auto-detectarse; excluye los propios detectores y caches ocultas).
  Baseline viva medida: **13 hallazgos preexistentes declarados** (f16 x20
  en live+molde, vistas generadas desde textos con mojibake, measure_cwv,
  text.mjs, 11_pruebas json) ? su limpieza queda como slice futuro por
  archivo con su equivalencia; el detector ya los nombra todos.
  Caso P41 (102->103) y orden en la tarjeta de arranque.
- **#2175 P1 proceso del agente**: `tgd_proceso.py` nombra y mide los 16
  procesos obligatorios sin que el usuario tenga que pedirlos ?
  prompt mejorado, plan atomico, deps previo, JEV, sandbox en copia,
  negativas/ataques constantes, suficiencia de ataques, revision de tests
  y herramientas, limpieza de copias (inventario por edad; borrado solo
  con flag explicito y solo >=7 dias por defecto), patrones segun el caso,
  capacidades faltantes, rechazos/correcciones, memoria (handoff vs vivo),
  encoding, salud del dataset y herencia al molde (hashes vivo vs nucleo).
  Caso P42 (103->104). Corrida viva: 912 copias temporales inventariadas
  (5 de >=7 dias; limpieza ejecutada >=1 dia tras cerrar las baterias).
- **#2176 D1 dataset**: `tgd_dataset_health.py` ? salud medida en vivo
  (specs 2011/0 ilegibles, pasos 2145/525 con 0 vacios, recibos 81/0 sin
  modelo, rechazos 338/0 sin sha, propuestas 569/0 sin estado; UNICO ruido:
  110 hallazgos sin veredicto = 4.4%) y exportacion depurada versionada
  (`estado/DATASET_v1/`, manifiesto con sha por archivo). Caso P43
  (104->105): ruido plantado cazado (recibo sin modelo via sesion de la
  copia; paso vacio sobre mini-BD) y excluido de la exportacion.
  Evaluacion completa y mejoras propuestas en `DATASET_EVAL.md`
  (dedup por spec_sha, particion temporal, descontaminacion, balanceo,
  cerrar el ruido en origen, versionado encadenado por manifiesto).
- **#2177 molde8**: nucleo re-sincronizado (encoding/proceso/dataset);
  hijo fresco temporal REAL9 72/72. Hijo real sin encender.
- **FINAL17**: 105/105 pared 984.6s, suma pool 1630.4 worker-s, mediana 13.8s,
  max 63.5s, 0 casos >120s; P41 15.7s, P42 3.9s, P43 10.4s conformes; log sha
  19aa0485? Orden de cierre repetido: bateria -> artefactos desde VERDE ->
  regen (re-ancla) -> validate FINAL VERDE sin mover GSH.
- **Proceso en vivo** (al cierre): 14 de 16 sin pendiente bloqueante y 1
  pendiente NOMBRADO: encoding baseline 13 (slice de limpieza por archivo
  queda como trabajo futuro declarado, no escondido). herencia_molde OK
  (96/96 modulos iguales), dataset_health INFO con conteos reales.
- Cierre: validate 72/72 VERDE (GSH 274d3bf2?), faro 0.9809 publicable,
  build ee611057ca66e222 reproducible NO entrega.


## Fase 11 (2026-12-11): Patrones visible, JEV en Harness, dataset en Auditoria

- **#2178 D2 dedup**: la exportacion deduplica por spec_sha256 (29 duplicadas
  fuera de 2013, 1984 unicas) y el manifiesto declara duplicadas, rango
  temporal y specs con ruta de maquina (2-3 segun el conteo al momento; el
  patron escapado del JSON crudo se corrigio tras medirlo). P43 actualizada
  a la asercion deduplicada, conforme en vivo.
- **#2179 UI2**: Registro con patron recomendado (mayor success_count,
  criterio declarado en la propia tarjeta) + tabla de patrones
  seleccionables (layout fijo: la columna id ya no solapa el lado derecho);
  boton de analisis que guarda propuesta con sha (seleccionados + sin-exito
  sugeridos). Auditoria con seccion Dataset: salud por fuente en vivo,
  conexiones para post-entrenamiento declaradas con conteos, version vigente
  y boton de exportacion depurada (/api/dataset y /api/dataset/export en el
  gateway, invocando al motor; escribe solo en estado/DATASET_vN).
- **Gateway reiniciado** (lanzador completo): verificado en vivo ?
  /api/dataset responde salud (specs=2015 al momento), POST export creo
  DATASET_v2 con specs deduplicadas (1986 filas), metrica Patrones green
  con vault+sha, CAP-02 gap honesto. Tu propuesta JEV guardada desde Harness
  quedo verificada en el outbox (sha ecb041e7?, texto sin valor de llave:
  la propuesta es el registro; aplicar sigue exigiendo puerta).
- **#2180 molde9**: nucleo re-sincronizado (dataset dedup + UI registro/
  auditoria); instalacion fresca temporal REAL10 72/72. Hijo real sin encender.
- **FINAL18**: 105/105 pared 906.7s, suma pool 1480.8 worker-s, mediana 10.9s,
  max 49.7s, 0 casos >120s; log sha 038ef3d6? Orden de cierre repetido:
  bateria -> artefactos desde VERDE -> regen (re-ancla) -> validate FINAL
  VERDE sin mover GSH. Gateway verificado: patrones 30 formas green con sha
  del vault, validate/faro verdes al GSH vivo 6ed65640?, CAP-02 gap honesto
  con MAPA_AB_2173, /api/dataset responde salud y vigente DATASET_v2.
- Cierre: validate 72/72 VERDE (GSH 6ed65640?), faro 0.9809 publicable,
  build bda19c1e23113340 reproducible NO entrega.
