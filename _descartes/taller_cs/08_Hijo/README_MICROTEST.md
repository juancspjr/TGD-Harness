# README_MICROTEST — cómo leer la prueba de 5 minutos (tgd_microtest_f11.py)

Este archivo documenta el SUPUESTO de la fase de veredicto del micro-test,
para que un comprador no lea `ok: false` como "núcleo roto" cuando no lo es.
Viaja en la raíz de cada paquete (taller y núcleo) y bajo firma del manifiesto
(pliego, INSTRUCCIONES_ANCLA): reescribirlo sin re-firmar es ROJO. Verificar
su sha256 contra el canal externo de valores antes de confiar en él.

## QUÉ PRUEBA EL MICRO-TEST

Monta un sandbox desechable (red denegada, cero tokens, presupuesto 300 s)
sobre una copia del paquete donde corre, y ejecuta cinco fases:

1. **montaje** — copia prístina + detección de CONTEXTO (ver abajo).
2. **fundación** — un flujo empresarial real entra POR LA PUERTA (spec ->
   preflight -> commit verde del juez).
3. **ataques** — 9 intentos hostiles (E1–E6 + broker sin declaración B0),
   cada uno con su código de bloqueo esperado.
4. **constancia** — el hash de estado global del sandbox es IDÉNTICO antes y
   después de los ataques, y cada bloqueo dejó una línea en el dataset de
   rechazos.
5. **legítimo + veredicto** — un cambio legítimo por event sourcing commit
   verde, publicación atómica (vistas + manifiesto), y el validador del juez.

## EL SUPUESTO DE LA FASE DE VEREDICTO (v11.2)

El juez (tgd_validate.py) corre 35 checks. NO todos aplican a cualquier base:
19 de ellos exigen BINDINGS DE DOMINIO (procesos, almacenes, actas, colas
humanas… sembrados durante el onboarding de un proyecto real). Una base sin
dominio sembrado los tiene en ROJO por construcción. Por eso el veredicto es
CONSCIENTE DEL CONTEXTO, detectado con una LINEA BASE: el validador corre
sobre la copia PRISTINA (antes de la fundación) y lo que la base satisface
por sí sola define lo que se le exige al final.

- **contexto `onboardeado`** — la base tiene dominio sembrado (línea base
  VERDE completa). El veredicto exige el juez COMPLETO: VERDE 35/35 y exit 0.
  Caso de prueba reproducible: extraer el paquete del taller y correr
  `python3 01_Motor_SSoT/tgd_microtest_f11.py` → `ok: true`, contexto
  `onboardeado`, veredicto VERDE 35/35.

- **contexto `semilla`** — la base es un núcleo recién nacido: 0 decisiones,
  0 dominio (el dominio NO viaja en la fábrica: el núcleo nace sin datos del
  proyecto origen; se siembra en el onboarding). Los 19 checks de dominio
  quedan FUERA DE ALCANCE y se declaran en el scoreboard
  (`fuera_de_alcance`). Lo que SÍ se exige: que NINGUNO de los checks que la
  base satisface por sí sola — los de seguridad y estructura: manifiesto
  firmado y anclado (NEW-02), guard total / TX_OWNER / SSOT_META_STALE
  (NEW-01, H02), coherencia de publicaciones (NEW-03), memoria anclada
  (NEW-05), uso gobernado (NEW-06), grafo con extremos declarados y sin
  ciclos ni huérfanos (H06, H07), escritores declarados (H08), caja negra de
  contratos (F09), matemática del diccionario (F01, F02), filtros DFD de
  entrada/salida/secuencia (DFD-1, DFD-2, DFD-4), evidencia de preflight
  (PREFLIGHT) — se DEGRADEN tras el cambio legítimo. Caso de prueba
  reproducible: extraer el núcleo evolutivo y correr el micro-test →
  `ok: true`, contexto `semilla`, `verde: false` y `exit: 1` EXPECTABLES
  (sin dominio no hay 35/35), `regresion: []`.

- **contexto `parcial`** — la base tiene decisiones pero su línea base no es
  completa: mismo criterio de no-regresión sobre su propia línea base.

En resumen: en `semilla`, `ok: true` certifica exactamente "los 9 ataques
bloqueados + constancia + commits verdes + publicación atómica + cero
regresión de seguridad/estructura". NO certifica dominio (no hay), y NO es
un veredicto del juez completo. El scoreboard declara ambas cosas por su
propio nombre.

## CÓMO LEER `ok: false` (no es sinónimo de núcleo roto)

| Falsa lectura | Qué significa de verdad | Qué hacer |
| --- | --- | --- |
| `fundacion.commit: false` | La puerta rechazó la spec de fundación | Leer el ROJO del preflight: es un defecto real del motor |
| `ataques.bloqueados < 9` | Un ataque hostil NO fue bloqueado | Defecto real de seguridad: NO comprar |
| `constancia.identico: false` | El estado global mutó durante los ataques | Defecto real: fuga por alguna puerta |
| `legitimo.commit: false` | El camino legal no funciona | Defecto real del motor |
| `veredicto.regresion` no vacía | Un check de seguridad/estructura que la base satisfacía se degradó | Defecto real: identificar el check caído |
| `veredicto.ok: false` con `contexto: onboardeado` | La base con dominio NO da VERDE 35/35 | Defecto real del dominio o del motor |
| `veredicto.verde: false` con `contexto: semilla` y `regresion: []` | NADA: la semilla no tiene dominio por diseño | Leer este README: el ok del micro-test es el veredicto válido |

## EJECUCIÓN Y SALIDAS

- Desde la raíz del paquete (taller, núcleo o proyecto derivado):
  `python3 01_Motor_SSoT/tgd_microtest_f11.py`
- Resumen JSON por stdout; detalle completo en
  `04_Evidencia_Correcciones/microtest_scoreboard.json` (evidencia VIVA:
  se sobrescribe en cada corrida y queda fuera del ancla del manifiesto a
  propósito — corre y no firma).
- El scoreboard de la corrida de entrega (semilla y onboardeado) se entrega
  como log estable en `04_Evidencia_Correcciones/onboarding/` del taller.
