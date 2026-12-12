# Optimización cuantificada del cuello de botella · 30+ hipótesis medidas

Método: experimentos en TEMP (`estado/BATOPT_EXP/exp_hibrida.py` + tandas G/F),
equivalencia por veredictos (validate `--solo` y completo en copias), y respeto
a la evidencia previa (`BATOPT_DIAG.md` E1/E2, S4/S6/S7 evaluados). Nada aquí
degrada calidad: cada hipótesis aplicada exige la misma batería 118/118.

## Medido (resumen)

- `_copia()` actual: mediana 6,26 s (reps 8,94 / 3,57 — varianza alta por
  contención, ya documentada en BATOPT_DIAG).
- `copytree` simple del árbol (2.213 ficheros, 94,7 MB): 3,27 s.
- Híbrida zips-enlace: 3,00 s. +copia-real-en-hilos tras implementar: **1,25 s**
  de mediana en caliente (reps 6,22 frío / 1,25 / 1,19).
- Copia de la BD sola: 0,04 s (copy2) · backup sqlite: 0,27 s · snapshot frío
  completo: 4,97 s (compileall dentro: 1,89 s).
- validate: completo 11,05 s · `--solo` F09 2,7 s · H02 0,63 s · PATTERN 2,74 s.
- proceso completo: 1,34 s (inventario 0,10 · encoding 0,43 · dataset 0,31).
- git status (8.280 entradas): 0,18 s. Arranque de intérprete: ~0,04 s.
  Compresión zip motor+BD: 0,73 s. Borrar una copia: ~2–3 s.

## Hipótesis (32) — predicción, medición, veredicto

| # | Hipótesis | Medición | Veredicto / uso |
|---|---|---|---|
| O01 | Los zips de raíz (463 MB) dominan `_copia` | Copiarlos: 0,48 s; enlazarlos: 0,03 s | **Parcial**: ahorra 0,45 s/copia; seguro (ningún escritor usa nombres existentes; único escritor crea `entrega_bateria.zip` nuevo) → **aplicada** |
| O02 | Enlazar evidencia ahorra y es seguro | A4: 2,23 s vs 3,00 s; **C2: escritura in-place sobre enlace SÍ corrompe el snapshot** | **Rechazada** (riesgo real demostrado) |
| O03 | Copia real en hilos acelera | Serial 2,815 s vs 8 hilos 1,635 s (mediana 4 reps, estable) | **Confirmada** → **aplicada** |
| O04 | copytree simple ya gana al hardcopy actual | Hoy 3,27 s vs `_copia` 6,26 s; dic-10 fue al revés (1,48 hardcopy) | **Parcial**: la UG es el overhead por fichero, no el método |
| O05 | La copia mínima (sin instalador/hijo/evidencia) basta | validate completo en minimal: **ROJO 68/73** (NEW-02, PREFLIGHT, OBS-1, HIJO, ADVERSARIAL) | **Rechazada** para validate completo |
| O06 | Subconjuntos mínimos por caso viables | F09/H02 solos pasan en minimal (rc=0) | **Viable por familia de casos** (futuro; exige mapa caso→universo) |
| O07 | El arranque de intérprete domina | ~0,04 s/proceso | **Rechazada** |
| O08 | validate in-process eliminaría el coste | Ahorro acotado por O07 (~18 s/batería); aislamiento entre casos se pierde | **No aplicada** (riesgo > beneficio) |
| O09 | Snapshot frío por worker es coste oculto | 4,97 s por proceso (≈38 % compileall 1,89 s) | **Confirmada**; snapshot compartido entre procesos = futuro con lock+guardian |
| O10 | Reusar `__pycache__` vivo (hash) ahorra compileall | Relacionado con O09; CHECKED_HASH lo hace seguro por diseño | **Viable futura** (no medida aislada) |
| O11 | Borrar copias es gratis | Crear+borrar copytree: 6,33 s (borrado ~3 s) | **Confirmada**: reutilizar dirs con reset es la palanca siguiente |
| O12 | Más workers = más velocidad | BATOPT: contención ×4,7 medida | **Rechazada** |
| O13 | `--solo` masivo sin perder amplitud | S4 previo: 0 sitios convertibles sin perder aserción de conteo | **Rechazada** (ya auditado) |
| O14 | validate completo es desperdicio por slice | 11 s vs solo 0,6–2,7 s; el rehearsal ya usa solo | **Parcial**: en govern ya es 1 completo/slice, necesario |
| O15 | Regen ×2 es duplicación pura | 22 s ×2; el 2º cierra el hallazgo registrado entre medias | **Parcial**: ahorrar 22 s/slice reordenando el tooling (futuro) |
| O16 | El proceso (17 filas) cuesta | Completo 1,34 s | **Rechazada** |
| O17 | Encoding/dataset dentro del proceso cuestan | 0,43 s / 0,31 s | **Refutada** significativa |
| O18 | La cobertura sin caché tardaba por el cálculo | Fría 1,40 s → caliente 2 ms (ya resuelto #2562) | **Confirmada y resuelta** |
| O19 | git sucio frena al motor | git status 0,18 s; el motor no usa git | **Rechazada** (solo fricción humana) |
| O20 | La BD (50 MB) frena la copia | Copia BD: 0,04 s | **Refutada** |
| O21 | sqlite backup en cada copia ayudaría | backup: 0,27 s > copy2 0,04 s (y el snapshot ya usa backup 1 vez) | **Rechazada** por copia |
| O22 | Comprimir el zip del paquete es coste | 0,73 s (motor+BD) | **Refutada** |
| O23 | Enlazar `__pycache__` ahorra | A5 = A4 (2,23 s): sin ganancia medida | **Rechazada** (sin beneficio, no se toca) |
| O24 | Enlazar el motor entero es seguro | Casos mutan ficheros del motor in-place sin `_escribible` → corrompería el snapshot (mismo mecanismo C2) | **Rechazada** sin auditoría de escritores |
| O25 | El guardián por stat basta para enlaces nuevos | `_stat_links` cubre `_LINKS_DIRS`; zips fuera de esa lista: riesgo residual = escritores (auditados: ninguno sobre nombres existentes) | **Confirmada con auditoría** |
| O26 | Hacer copias en directorios por familia (compartir) | f15/f16 ya comparten vía caché; extender = O06/O09 | **Viable futura** |
| O27 | El zip de entrega debe copiarse entero | OBS-1 solo lee el zip declarado; los otros 34 viajan por si acaso (#106) | **Parcial**: enlazarlos (O01) resuelve sin recortar semántica |
| O28 | Poda del diario VERDE acelera validate | Escrituras del diario son ~1.400 inserts/run: coste no medido aislado; el ahorro real es de crecimiento, no de segundos | **No medida** su velocidad; viable con reanclaje (forense H03) |
| O29 | Filas INFO del proceso lentifican | Proceso total 1,34 s (O16) | **Rechazada** |
| O30 | Menos checks = validate más rápido sin perder calidad | check54 cazó H9 real esta semana; cada check cuesta ~0,15 s de media | **Rechazada** |
| O31 | Snapshot por slice (rehearsal) es el cuello | 1 copia (~1–3 s) vs 120 de la batería | **Refutada** |
| O32 | El cuello residual tras la híbrida serán deletes + validate | Borrado ~2–3 s/copia (F4/B5) rivaliza con la copia misma (1,25 s) | **Confirmada**: siguiente palanca = reutilización con reset |

## Solución híbrida aplicada (esta tanda)

1. **Zips de entrega por enlace duro** (fallback a copia real) en `_copia()`.
2. **Copias reales en paralelo** (8 hilos) dentro de `_copia_arbol()`;
   los destinos se crean en el paseo serial y cada hilo escribe el suyo:
   mismo resultado byte a byte, error propagado igual que el serial.
3. Techo de tamaño de `tgd_battery.py` declarado 64.000 → 66.000 B en
   `LIMITES_POR_ARCHIVO` (exports intactos), con su comentario.

Equivalencia exigida y medida: P42 ok en aislado antes de gobernar; batería
completa 118/118 dentro del paquete FINAL40 con su wall-clock comparado
contra FINAL39 (1.546 s). Lo rechazado queda rechazado con su evidencia:
evidencia enlazada (C2), copia mínima general (G2: 68/73), motor enlazado
(O24), más workers (O12), in-process (O08).

## Resultado medido tras aplicar (FINAL40, mismo botón)

- Paquete completo por la acción por script: **905 s** de batería+empaquetado
  (historial `paquete rc=0 duracion_s=905`), contra **1.546 s** de FINAL39:
  **−641 s (−41,5 %)** de wall-clock, con la batería **118/118 conformes**
  dentro (equivalencia completa: ningún veredicto cambió).
- El progreso por bitácora se movió en vivo (5 % → 57 % → 98 %): la salida
  sin buffer (`-u`, #2575) + la copia híbrida hacen visible el avance.
- `_copia()` en caliente: ~1,2 s frente a ~3–6 s de la anterior según corrida
  (varianza de contención documentada; la mediana de batería es la medida
  que manda: 905 s vs 1.546 s es la misma máquina y el mismo paquete).
- Siguiente palanca si se quiere más: reutilización de copias con reset
  (borrar una copia cuesta ~2–3 s, O11/O32) y snapshot compartido entre
  procesos (O09/O10). Ambas requieren su propia prueba A/B; no se aplicaron.

## Pool de copias con reset (aplicado después, #2584/#2586/#2588)

- `_copia()` reutiliza copias liberadas y reseteadas por `_liberar_copia()`
  (reales por stat+recopia en hilos, enlaces re-enlazados, BD siempre
  recopiada, extras del caso borrados; sin marcador, `rmtree` clásico).
  Ciclo crear+liberar en caliente: **0,19 s** (antes ~1,25 s crear + ~2,2 s
  borrar). 111 liberaciones migradas en 8 ficheros de batería.
- Dos abortos fail-closed en seco antes de acertar (FINAL41: 89/118 y
  FINAL42: 106/118, ambos por `B._liberar_copia` sin alias de módulo en
  familias con import perezoso — f10/f11 y luego f8/f9 — corregidos con
  wrapper por módulo, FIXLIB/FIXLIB2; nada se empaquetó en los abortos).
- **FINAL43 (molde33): batería 118/118 en 672 s** (historial `paquete rc=0`),
  contra 905 s (FINAL40) y 1.546 s (FINAL39): **−56,5 % acumulado** con la
  misma máquina y el mismo paquete. El pool queda como comportamiento por
  defecto con fallback seguro ante cualquier duda del reset.
