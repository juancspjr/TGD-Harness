# Auditoría de necesidad · ¿son necesarios todos los procesos y ciclos?

Pregunta del Propietario (2026-12-12): «el motor son muchos procesos… honestamente,
¿todos esos procesos y ciclos corriendo son necesarios?». Respuesta medida el
mismo día, registrada por la puerta como ADR-HQ-AUDITORIA-NECESIDAD. Sin recortes
ejecutados: clasificar no es podar.

## Inventario y coste (medido)

- **Motor**: 97 módulos Python · **validate: 73 checks** (~10 s la pasada completa)
  · **batería: 118 casos** · **proceso: 17 filas** (15 sin pendiente + encoding y
  limpieza nombrados) · BD con 2.579 changesets (36 de molde, 1,4 %).
- **Coste por ciclo completo**: paquete FINAL39 **1.546 s** de batería dentro
  (medido en el historial de acciones); regen ~22 s ×2 por slice; génesis de
  molde ~35 s; validate ~10 s. Una tanda como la de hoy (27 slices) consumió
  esa pila decenas de veces.
- **Cobertura nominal**: de 97 módulos, 38 con caso nominal directo, 36 por
  clausura y 23 entrypoint — es decir, la mayoría se prueba *indirectamente*.
  De 319 criterios: 101 con emisor, 70 vía cotejo, 80 históricos, 34 normativos,
  34 de dominio dormido. Solo 5 checks tienen variante `--solo`.

## Uso real (telemetría, no opinión)

- `defect_log`: 76.768 filas VERDE contra 1.566 ROJO — el diario es sobre todo
  ruido de confirmación (y su columna code no descompone por check: no se puede
  saber qué checks dispararon desde ahí; esa es en sí una carencia de medida).
- Patrones: **12 de 92** con éxitos registrados; usos en 5 patrones (26 filas).
- Capacidades: 22 COMPLETA de 23; en Registro, usadas con evidencia 16.
- JEV: 192 recibos; su uso fuerte fueron las 110 revisiones B3 (una vez).
- `cache_access`: 21 accesos — caché poblada pero apenas ejercitada.
- `checkpoint_artifacts`: **0 filas** (dormida por diseño, #2542).
- Solape real: prevalencia de duros **0** (la guarda previene; nunca hubo choque).
- `preflight_rejects`: 362 — la pared sí trabaja (rechaza de verdad).
- Encoding: baseline de 13 hallazgos declarada y aún sin limpiar.
- Excepciones vivas en `exception_registry`: 18.

## Clasificación honesta

**Necesario y en uso** (quitarlo rompe evidencia o la puerta): preflight→amend
con `--expect-hash`; F09 (contratos AST); los checks de cadena/firma/ancla/
drift/escritura-gobernada; el sandbox por slice (esta misma semana cazó dos
veces el conjunto de ocupación y un H9 en vivo); los 118 ataques de batería;
dataset deduplicado/decontaminado; `cotejo_registro`.

**Necesario pero caro** (valor real, coste alto; optimizar frecuencia, no retirar):
la batería completa en cada paquete (1.546 s); molde+génesis en cada cambio de
frontend; regen doble por slice; la institución de FINALes numerados (39).

**Útil con uso bajo medido**: patrones (12/92 con éxito), caché de selección
(21 accesos), JEV como segundo revisor (brilló en B3; en el día a día, poco).

**Dormido declarado** (no finge uso): `checkpoint_artifacts`, solape
multi-actor (espera un segundo actor real), drill de custodia (vencido,
diferido por orden), baseline de encoding.

**Ceremonia revisable**: 6 de las 17 filas del proceso son recordatorios INFO
que no miden nada (prompt, plan atómico, sandbox, revisión de tests,
suficiencia, rechazos); el diario con 76.768 VERDE; y en general una
arquitectura **evidencia-maximalista** que creció capa a capa, cada una tras un
incidente real (H9, génesis rojas REAL19/20, títulos duplicados ×4…), sin una
poda periódica que se pregunte qué sigue ganando su coste.

## Respuesta directa

No: no todos son igualmente necesarios. El núcleo de gobernanza es necesario y
está en uso; la periferia es cara, poco ejercitada o está dormida, y convive
con ceremonias que sobrevivieron a su motivo. El sistema no es mínimo: es
máximo en evidencia. Si algún día se poda, la evidencia para hacerlo ya existe
arriba (uso real + coste por capa); podar sin ella sería otra ceremonia.
