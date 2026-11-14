# 09_Ejemplos — material de EJEMPLO, no core operativo

Esta carpeta contiene el material de demostración e historia del taller que
NO forma parte del core operativo (ADR-049, F22-Q-T08):

- `docs_cafe/` — expedientes del dominio demo café (PROYECTO/VERIFICACION):
  herencia v11 absorbida por el generador determinista; el dominio sigue
  vivo en la base gobernada, los expedientes se conservan como ejemplo de
  cómo el generador documenta un dominio onboardeado.
- `herencia_agnostica/` — la demo de herencia agnóstica v11.1 (specs
  c-cafe/atk-cafe, logs y expedientes): cómo un núcleo sin dominio absorbió
  un proyecto café sin aprender "café".
- `logs_demo/` — log del rollback del demo (evidencia de la fase 2).
- `historia/` — párrafos del diseñador, specs históricas (cs_*, spec_adr027),
  logs de empaquetado y scripts_f13: la historia previa a la gobernanza v13.

Regla de la casa: nada de esto lo lee el motor (0 referencias verificadas
por grep en 01_Motor_SSoT/*.py — F22QT08_PARTE_0.md). Si un futuro cambio
necesita alguno de estos archivos, SALE de aquí por changeset con su
análisis de impacto, como cualquier otra mutación del taller.
