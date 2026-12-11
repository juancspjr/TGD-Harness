# Dataset para entrenamiento · inventario, salud y mejoras (2026-12-11)

El taller ya construyó, casi sin nombrarlo, un corpus de entrenamiento
gobernado. Este documento lo inventaria, mide su salud y propone cómo
mejorarlo. La herramienta es `tgd_dataset_health.py` (slices E1/P1/D1):
audita en solo lectura y exporta depurado con manifiesto.

## El recurso existente (medido hoy en la BD)

| Fuente | Filas | Qué enseña | Salud medida |
|---|---:|---|---|
| `changeset_spec` | 2011 | Pares entrada→resultado: la spec completa que entró por la puerta (input) con su changeset aplicado/abortado (output) | 0 ilegibles |
| `audit_reasoning` | 2145 pasos / 525 hallazgos | Trazas de razonamiento tipadas (considerada/ejecutada/…) = supervisión paso a paso | 0 pasos vacíos |
| `jev_receipts_v2` | 81 | Etiquetas de juez externo: score/confidence/banda/orientación con sha de petición y respuesta | 0 sin modelo servido |
| `jev_evaluations` | 13 | Camino legacy (fallos declarados incluidos: sin configurar, http_error) | 0 inconsistentes |
| `preflight_rejects` | 338 | Negativos etiquetados por código (qué se rechazó y por qué) | 0 sin spec_sha256 |
| `pattern_proposals` | 569 | Preferencias: propuestas aceptadas/rechazadas con motivo | 0 sin estado |
| `audit_findings` | 2514 | Hipótesis/comando/salida/veredicto (antes/después abreviados por tamaño en la exportación) | **110 sin veredicto (4,4%) — único ruido real** |
| `changesets` | 2175 | La cadena aplicada/abortada como etiqueta final de cada spec | 2024 aplic. / 151 abort. |

## Por qué está estructurado así (conclusiones de las pruebas anteriores)

La estructura no fue casualidad de almacenamiento: cada tabla nació de una
exigencia de auditoría y por eso sirve para entrenar:

1. **Las specs se persisten íntegras** (`changeset_spec`, desde A10-redo)
   porque el diario debía ser verificable — y eso convierte cada
   changeset en un par (spec → aplicado/abortado) listo para aprender
   qué propuestas pasan la puerta y cuáles no.
2. **El razonamiento se guarda por pasos tipados** (no un párrafo suelto)
   porque el gate exige Parte 0 + T.11/T.12 — y eso es supervisión
   intermedia etiquetada, no texto libre.
3. **Los rechazos guardan código + detalle + sha de spec** porque «el no
   queda registrado» — y eso es un dataset de negativos con causa.
4. **JEV persiste recibo con sha de petición/respuesta** porque el
   advisory debía ser auditable — y eso son etiquetas de riesgo con
   confianza, ni generadas ni inventadas.
5. **Las propuestas de patrones guardan motivo de rechazo**: la
   preferencia (aceptada/rechazada y por qué) es exactamente la señal
   que un modelo de patrones necesita.

En síntesis: la gobernanza ya era, sin proponérselo, el procedimiento de
construcción del dataset. Lo que faltaba era **medirlo y exportarlo**.

## Salud y ruido (medido, no supuesto)

- **Ruido total: 110 filas en 1 clase** — hallazgos sin veredicto (4,4% de
  `audit_findings`): se excluyen de la exportación, no se rellenan.
- El resto de fuentes: **0 ruido** en sus campos clave (ilegibles, pasos
  vacíos, recibos sin modelo, rechazos sin sha, propuestas sin estado).
- La exportación v1 (`estado/DATASET_v1/`, generada tras depurar) deja:
  specs 2011, razonamiento 2145, recibos 81, evaluaciones 13, rechazos 338,
  hallazgos 2404, propuestas 569 — con manifiesto y sha por archivo.

## Mejoras propuestas para el dataset (en orden)

1. **Deduplicar por `spec_sha256`** antes de entrenar (specs repetidas en
   reintentos/idempotencia inflarían su peso); exportar con clave única.
2. **Partición temporal** (entrena con lo anterior a una fecha, valida con
   lo posterior) para medir generalización real, no memorización.
3. **Descontaminación**: las specs contienen rutas de máquina y textos del
   proyecto — uso interno; antes de cualquier uso externo, barrido de
   secretos/rutas (el detector de encoding E1 es el primer filtro análogo).
4. **Balanceo aplicado/abortado** (2024/151 + 338 rechazos): el negativo es
   escaso y valioso; no diluirlo en el positivo.
5. **Cerrar el ruido en origen**: los 110 hallazgos sin veredicto merecen
   una pasada que los etiquete o los retire con motivo (nunca rellenar).
6. **Versionar cada exportación** (manifiesto con GSH + sha encadenado):
   un dataset sin versión es una opinión; con manifiesto es evidencia.
7. **Herencia automática verificada**: el módulo viaja en el molde y su
   caso P43 corre en cada batería — un hijo nuevo hereda la salud del
   dataset, no solo el código (verificado en la génesis REAL8/9).

## Límites declarados

- `antes`/`despues` de hallazgos se excluyen de la exportación por tamaño
  (queda su hash); los cuerpos completos de specs de rechazo se incluyen
  solo vía su sha en `rechazos_preflight` (el spec_original completo es
  campo interno, no exportado en v1).
- La salud mide forma (completitud, ilegibilidad, contradicciones), no la
  corrección semántica de cada etiqueta: eso lo audita el juez/gate.
- Nada de esto entrena nada todavía: es preparar el recurso con calidad
  demostrable para cuando se autorice el uso.
