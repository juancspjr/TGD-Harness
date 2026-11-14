# F22QT12F1_PARTE_0.md · Parte 0 local de F22-Q-T12 · FASE 1 (orquestador)
**Encargo (dictamen del Propietario 2026-11-09):** Opción B aprobada — el
orquestador vive DENTRO del core como módulo nuevo (tgd_orchestrator.py); el
scanner y el sugeridor viven FUERA (fases posteriores, no del motor).

## 1 · Qué se midió antes de diseñar

- La coreografía del cierre canónico quedó probada en el Paso 0 (y por el
  propio motor en sandbox): publicación atómica C5b (vistas frescas ANTES de
  cada firma o STALE_PUBLICATION), log de evidencia como evidencia firmada
  (los VERDE ×2 se capturan en silencio y se registran después), y firma
  final B con el log congelado (anti-trampa-T11-ADV).
- La ley del check 51 (ADR-051): todo changeset post-#319 que aterrice
  mutación de motor exige hallazgo tipo 'test' que lo cite + battery_proof
  {bateria, log} con [CONFORME] — un módulo nuevo contratado por
  contract_sync ES mutación de motor declarada.
- Límites de contrato del motor: 57344 B / 34 exports / 8 fanout — el módulo
  cabe (secuenciador puro: 1 conexión local máxima, sin escritura de tablas).

## 2 · Diseño elegido y alternativas descartadas

| Diseño | Veredicto |
|---|---|
| Módulo del core, secuenciador puro por subprocess, argparse obligatorio | ELEGIDO (Opción B dictada) |
| Orquestador FUERA del core (herramienta de auditor) | descartado: el cierre secuencia CLIs del motor; fuera no tendría contrato ni ley de drift |
| Biblioteca importable por validate (wiring interno) | descartado: acoplaría el validador a la coreografía que debe auditarlo |

El módulo NO escribe tablas: la puerta sigue siendo tgd_amend.py. Su
seguridad es fail-closed: clasifica los [ROJO] del validate inicial y aborta
si aparece CUALQUIER defecto no transitorio (NEW-02/H01 son los únicos ROJO
legítimos entre changeset y re-publicación) — «construir sobre ROJO está
prohibido» codificado como programa.

## 3 · Dogfood

La FASE 1 se cierra ejecutando el propio módulo (--cerrar-fase --fase
F22-Q-T12-F1): el orquestador que codifica el cierre canónico cierra su
propia fase. Si su coreografía no corre sobre el taller que lo crea, el
defecto sería del orquestador.

## 4 · Qué NO se midió (T.11/T.12) y qué cambiaría la conclusión

- La coreografía secuencia VERDE, no los produce: la semántica de cada
  check sigue siendo responsabilidad de tgd_validate.py.
- No se mide el costo por disparo de los 105 triggers (FASE 3).
- La identidad externa del evaluador distinto sigue sin verificación
  criptográfica (techo permanente del diseño, ADR-050).
- El scanner/sugeridor (fuera del core) no existen aún: esta fase NO mide
  su viabilidad, solo la del secuenciador.

## 5 · Reciclaje del sandbox (contexto heredado)

Esta fase se ejecuta tras la recuperación declarada en F22QT12_PARTE_0.md §7
(hallazgo F22QT12P0-REC): el baseline se restauró del paquete T11-ADV del
Propietario y el Paso 0 se re-ejecutó de forma determinista (GSH 6007fb53).
