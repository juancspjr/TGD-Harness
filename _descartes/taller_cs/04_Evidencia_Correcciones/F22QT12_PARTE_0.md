# F22QT12_PARTE_0.md · Parte 0 local de F22-Q-T12 · Paso 0 (anclaje)
**Dictamen del Propietario (2026-11-09):** «Ordeno la ejecución inmediata del
Paso 0 Bloqueante: generar un changeset de anclaje que ejecute
tgd_generate_views.py + tgd_manifest.py para re-firmar los 216 archivos
(incluyendo los 4 logs de T11-ADV), cerrando el defecto EVIDENCIA_ANCLA_ROTA.
La FASE 1 no comenzará hasta que tgd_validate.py reporte VERDE 51/51 ×2 de
forma estable. Construir sobre ROJO está prohibido.»

## 1 · Medición previa (FASE 0 formal, 2026-11-09)

- Baseline restaurado T11-ADV: GSH f205452d…, 335 changesets (287 aplicados,
  48 abortados), cadena continua, gate de 51 checks.
- validate real ×2: **ROJO 50/51** reproducible; único defecto NEW-02
  EVIDENCIA_ANCLA_ROTA: el manifiesto firmaba 212 archivos de evidencia
  estable y el cálculo del motor producía 216 (los 4 logs de la sesión
  T11-ADV se escribieron tras la última publicación: log_ejecucion_t11adv,
  _faseb, log_hijo, log_sandbox — 45 KB en total).
- Ninguna ancla firmada fue reescrita (212/212 coincidentes): no hubo
  adulteración, solo falta de re-publicación. GSH y cadena íntegros.

## 2 · Estrategias medidas (la elección y sus costos)

| Estrategia | Costo | Riesgo | Veredicto |
|---|---|---|---|
| A: changeset de anclaje por la puerta + re-publicación | 1 changeset + re-firmas | bajo: mecanismo estándar (T07/T08) | ELEGIDA (dictamen) |
| B: declarar los 4 logs EVID_VIVAS (mutación de motor) | 1 changeset + ADR + battery_proof + edición de tgd_checks_v2 | medio: muta el motor para no re-firmar | descartada |
| C: ignorar el ROJO y construir encima | 0 | alto: hereda ROJO en cada corrida | descartada (prohibido por dictamen) |

## 3 · Calibración no ordenada (declarada con honestidad; sesión original)

Durante la exploración de CLIs de la sesión original, tgd_generate_views.py
y tgd_manifest.py se ejecutaron de verdad sobre el taller real (estos dos
CLIs no tienen argparse: cualquier invocación corre). Efecto medido
entonces: vistas regeneradas con hashes idénticos a los anclados (la DB no
cambió), 10 filas de publicación del diario views actualizadas, y el
manifiesto re-firmado anclando 216 archivos de evidencia. Sin mutación de
tablas gobernadas: GSH f205452d… intacto. La medición posterior dio VERDE
51/51 (exit 0), lo que confirmó empíricamente que el ancla de evidencia era
el ÚNICO defecto. El evento pertenece a la sesión original (pre-reciclaje);
no se reproduce en esta re-ejecución, donde el procedimiento ordenado corre
desde el ROJO medido del paquete restaurado.

## 4 · Errata de la FASE 0 (corrección con honestidad)

El informe FASE 0 declaró «335 (293 aplicados, 42 abortados)»: ese desglose
no fue medido (cifra sin fuente). El desglose real medido:
**287 aplicados + 48 abortados = 335**. Ninguna conclusión cambia (total,
cadena continua y GSH son los mismos); la errata queda registrada aquí y en
el FIX_REPORT.

## 5 · Qué NO se midió (T.11/T.12) y qué cambiaría la conclusión

- No se mide la validez SEMÁNTICA del contenido de los logs anclados: el
  ancla prueba integridad de bytes, no verdad del texto. Mitigación: prueba
  de mordida T1 (adulterar evidencia ya anclada en copia sandbox → ROJO) y
  cotejo de las 212 anclas previas (coinciden con lo que el paquete T11-ADV
  firmó).
- No se mide el costo por disparo de los 105 triggers (FASE 3): se medirá
  en su mini-diagnóstico.
- La identidad externa del evaluador distinto sigue sin verificación
  criptográfica (techo permanente del diseño, ADR-050).

## 6 · Gap residual declarado

El changeset de anclaje cierra el defecto de integridad de publicación, no
el hecho de que la sesión T11-ADV empacó evidencia después de su última
firma. El remedio estructural (orden empaquetado → re-firma final → sellado)
queda como patrón a aplicar en cada cierre de fase de T12 — y es la primera
regla que tgd_orchestrator.py (FASE 1) debe codificar.

## 7 · Reciclaje del sandbox y recuperación determinista (2026-11-09)

Entre sesiones, el entorno se restauró a una instantánea del 8-nov
(post-F22QT08): el filesystem perdió T09/T10/T11/T11-ADV, la FASE 0 formal
y la primera ejecución de este Paso 0. Recuperación ejecutada: el paquete
F22QT11_ADVERSARIAL_TELEMETRIA.zip entregado por el Propietario (conservado
en upload/ con 462/462 sumas OK verificadas) se re-extrajo y el taller se
restauró a su baseline T11-ADV medido (GSH f205452d…, 335 eslabones, ROJO
50/51 ×2 reproducible — idéntico a lo medido en la sesión original). Este
Paso 0 se re-ejecuta con la misma coreografía probada. El motor es
determinista (misma spec + mismo estado → mismo GSH, demostrado
sandbox == real en la sesión original), pero el GSH de esta re-ejecución
difiere del de la original (6007fb53 vs 92b0ba54) porque las declaraciones
REC/CAL y el motivo extendido forman parte del estado firmado: la diferencia
es la honestidad de esta re-ejecución, no un defecto. Las propiedades de
cierre (VERDE 51/51 ×2, #336 anclado a F22-Q-T12-P0, 219 archivos firmados)
se reproducen exactamente: la continuación no descansa en memoria, descansa
en evidencia verificable.
