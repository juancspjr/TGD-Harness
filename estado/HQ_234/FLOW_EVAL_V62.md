# Evaluación `#/flow` (7431) contra el ecosistema mejorado — 2026-12-10

Método: código (`ui/views/flow.mjs`, `gateway/catalog.mjs`, `gateway/session.mjs`) + navegador en vivo (snapshot, clic en «etapas», consola sin errores) + contraste con BD/artefactos vivos (validate 72/72 GSH `30bc6151…`, batería FINAL4 97/97 sha `e1394a5c…`, hijo fresco 72/72).

## Por componente: qué muestra vs realidad

| componente | qué muestra hoy | realidad verificada | estado |
|---|---|---|---|
| Titular «El plano y la película» + lead DFD N0..N3 | Jerga DFD/N0/N1/estela sin explicar para un no-técnico | El proceso real es propuesta→pared→copia→puerta→verificación→historia | **Falta** (no explica el proceso TGD) |
| Strip · Validate | `72/72 VERDE` en verde, check VALIDATE | Sale de `estado/VALIDATE_FINAL_BAT.json` con gsh `cf1cf092…` (viejo lote), **no** del GSH actual `30bc6151…`. El número coincide de casualidad; la evidencia es rancia y el detalle lo admite («artefacto, no vivo») pero el usuario ve verde | **Roto (veracidad)** |
| Strip · Baterías | `97/97` | Correcto (FINAL4 re-ejecutada) pero el texto largo de PACKAGE_FINAL dice «#2092 familias solapadas» (diseño descartado en #2097) y omite #2098–#2102 | Funciona con texto rancio |
| Strip · Restore | `70/70 · hijo` **hardcodeado** en flow.mjs | El drill real (`HG_DRILL_232.json`): hace 6 días · 70/70 de su época · hijo VERDE · subset 3/3. El hardcode esconde fecha y subset | **Roto (hardcode)** |
| Strip · Criterios | `313/314` | Correcto, pero el estado es `gap` y la vista solo marca rojo si `status==='red'`: el faltante pasa desapercibido | Funciona a medias |
| Badges cabecera | 113 flujos · 40 procesos · 17 abortos | Flujos/procesos vivos ✓. «17 abortos» son los de la ventana `chain` cargada, no el total del SSoT (cadena real: 2102 changesets, abortados >150) — sin denominador declarado | Engañoso |
| Vista por defecto | DFD jerárquico (P1..P9 crípticos, «barycenter reduce cruces») | El proceso humano (etapas) está escondido en la tercera pestaña | **Falta** |
| Etapas (pestaña 3) | PROPUESTA 120 · PREFLIGHT 120 · DECISIÓN 524 · CHANGESET 120 · CHECK 10 (06/12) · HALLAZGO 132 · MONITOR 120 | Conteos sobre ventana cargada (varios topados en 120 sin decirlo); CHECK cuenta polls de sesión, no el validate (último 06/12: parece dormido cuando el validate corre a diario); sin batería ni molde ni tiempos nuevos | **Roto (denominadores)** |
| Estela de eventos | Cambios/rechazos reales con detalle | Rechazos crudos: código repetido sin traducción («PREFLIGHT_IMPACTO_INCOMPLETO» a secas), ruta de spec **absoluta** `C:\Users\...` visible, agente `desconocido:x@x` | Funciona, ilegible |
| Detalle de changeset | «finding: changeset #N», comando genérico `tgd_amend --expect-hash` | finding ≠ changeset (confunde); el comando no trae el hash que sí se muestra | A medias |
| Procesos (tabla) | P-BODEGA/P-CAJA (dominio demo) mezclados con P1–P9 del taller sin distinguir | Un no-técnico no sabe cuáles son de TGD y cuáles de ejemplo | Confuso |
| Glosario/ayuda | «70 checks sobre el estado vivo» (glossary.mjs, help.mjs) | Hoy son 72; texto congelado de otra época | **Rancio** |
| Lo que no aparece | Nada de: batería por subconjunto `--solo`, hash-pyc, check54-tree, familias, molde hijo 72/72, deuda cerrada, validación 72/72 con GSH actual, qué rechaza la pared y por qué | Es el ecosistema mejorado que pediste mostrar | **Falta** |

## Propuestas (numeradas; se aplican en esta tanda, sin tocar gateway ni reiniciar nada)

- **P1 · La vista por defecto es el camino humano**: «El camino de un cambio, paso a paso» — 1 Pides el cambio → 2 La pared lo mide → 3 Se decide con evidencia → 4 Se sella en la puerta → 5 Se verifica (validate + batería) → 6 Queda en la historia firmada. El DFD queda como vista técnica secundaria. Titular y lead reescritos en llano, con la promesa explícita: *lo que no se puede probar, se rechaza; lo que se afirma, trae su hash*.
- **P2 · Strip honesto**: Validate compara el gsh del artefacto contra el gsh del snapshot en vivo y, si difiere, muestra «artefacto vencido» en rojo/ámbar con ambos gsh cortos — nunca verde por un archivo viejo. Restore sin hardcode (muestra su display real recortado). Criterios: todo estado ≠ verde se marca.
- **P3 · Etapas con denominadores**: etiquetas llanas numeradas, leyenda de ventana («conteos sobre los eventos cargados, no totales»), y CHECK renombrada a lo que es (controles de sesión) para que nadie la confunda con el validate. La evidencia de validate/batería vive en el strip (P2), no en la estela de sesión.
- **P4 · Rechazos traducidos**: los 8 códigos reales más frecuentes (de la BD: IMPACTO_INCOMPLETO 84, BATTERY_LOG_REUTILIZADO 33, RUTA_PROTEGIDA 31, IMPACTO_TRANSITIVO 31, BATTERY_EXIGIDA 20, IMPACTO_EXIGIDO 19, IMPACTO_INVISIBLE 17, NO_JSON 16) con explicación llana de qué faltó. Ruta de spec recortada a nombre de archivo; `desconocido:x@x` se muestra como «sin agente declarado».
- **P5 · Ecosistema mejorado, derivado**: el strip y una línea de historia derivan de fuentes vivas (snapshot + métricas + PACKAGE_FINAL corregido): validate 72/72 con gsh actual o vencido declarado, batería 97/97, y la frase de mejora anclada a changesets reales (#2091–#2102 citables en la estela). Nada de números tecleados a mano.
- **P6 · Diagrama Archify nuevo** (workflow): «Del pedido a la verdad» para leer sin saber nada — pedido → pared (rechaza mentiras con motivo) → copia de prueba (batería 97) → puerta (sello + hash) → verificación (72 checks + faro) → historia firmada → molde/hijo. En `estado/ARCHIFY_234/tgd-camino-v62.html`.
- **P7 · Texto rancio fuera**: glosario/ayuda sin número congelado («cada check del gate», denominador vivo), y la línea BATERIA de PACKAGE_FINAL corregida (#2097 familias en paralelo, #2098–#2102).

Verificación de la aplicación: `node --check` en cada archivo tocado, E2E en navegador sobre 7431/#/flow (strip honesto, etapas por defecto, un rechazo traducido), validate del taller tras gobernar, y batería completa al cierre del lote.
