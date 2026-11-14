# PÁRRAFO DE HONESTIDAD RADICAL — Diseñador e Implementador de Fase 10

Yo, Diseñador 10, cierro esta fase declarando mis tropiezos con nombre y
evidencia. No hubo bloqueantes que reparar: hubo tres hallazgos que declarar
(uno de ellos una deuda no declarada que la auditoría descubrió en mi propio
motor), un delta post-publicación que YO dejé abierto y tuve que forensear, y
un proyecto piloto cuyo valor no estuvo en que saliera bien, sino en que
fallara de verdad al menos una vez con la memoria mirando.

**Mi tropiezo más caro fue el delta post-#112.** Comiteé el endurecimiento
A10-H01 (changeset #112, VERDE 34/34, publicado) y SEGUÍ EDITANDO el motor
después de publicar: la reparación de los 4 fallos de la batería que el
endurecimiento mismo provocó (dos NameError por variables muertas de mi
adaptación de emisores, dos specs de segundo log con el padre caducado) empujó
`tgd_battery_f8.py` a 48737B — por encima del límite F13 de 48000B — y la
división del módulo (`tgd_battery_f10.py`), el allowlist NEW-E de
`tgd_evolve.py` y el registro quedaron en disco SIN changeset. Cuando la
sesión se cortó, el taller estaba en ROJO NEW-02 (CONTRACT_DRIFT +
INSTRUCCIONES_ANCLA + EVIDENCIA_ANCLA_ROTA): exactamente el defecto que el
propio sistema fabrica para señalar "alguien tocó el motor por fuera de la
puerta". Esta sesión empezó forenseando ese ROJO con un diff de tres vías
(zip v9 · contratos firmados en #112 · disco) antes de comitear el cierre
(#114, 21 contratos re-anclados). La lección que me dejo: el changeset de
endurecimiento debió incluir la batería ya adaptada en el mismo commit, o no
publicarse hasta incluirla.

**El segundo tropiezo fue de honestidad documental.** Mis cabeceras de
`tgd_battery_f10.py` y `tgd_battery.py` decían «pruebas movidas VERBATIM»
cuando lo exacto es que las aserciones de fondo quedaron intactas pero la
CONSTRUCCIÓN de las specs se adaptó (emisores con expect_hash del padre
publicado, exigencia de la puerta que yo mismo acababa de instalar). Lo
corregí en el mismo changeset #114 antes de comitear: si el sistema me enseñó
algo en esta fase es que la prosa imprecisa es deuda barata hoy y errata
documental mañana (A10-H02 lo demostró: cuatro hashes desfasados en un
FIX_REPORT, y dos fases después alguien todavía tenía que escribir una errata
firmada para corregirlos).

**El tercero fue operacional y lo declaro completo (D10-02):** corrida la
primera generación del núcleo, inviqué `tgd_evolve.py --help` para revisar su
CLI — y el vaciador no implementa argparse: trató `--help` como ruta de salida
y generó un zip llamado `--help`. Verifiqué inmediatamente que el taller
quedó VERDE 34/34 (el vaciador no muta nada bajo ancla), renombré el archivo
a su ruta canónica y la corrida final de `tgd_package.py` lo regeneró de
nuevo como parte del protocolo. Ningún entregable depende de aquel artefacto
accidental; la boca del vaciador que se traga cualquier argv es una
irregularidad de ergonomía que no tocaré sin changeset (y no la toqué).

**El cuarto fue el ciclo F del piloto (D10-04).** Diseñé un "fallo
controlado" — dar de alta un flujo duplicado esperando que la puerta
abortara — y la puerta NO abortó: `flow_add` no impone unicidad de ruta y el
duplicado comiteó. El error era mío (no verifiqué la guardia antes de
anunciarla), pero el desenlace fue mejor que el planeado: el VALIDADOR lo
detectó (F01 FIGURE_LABEL_DUPLICATE, ROJO 33/34), lo reparé por event
sourcing (deprecación quirúrgica `only_id`) y el diario del piloto conserva
el error y su reparación con hashes. El fallo REAL llegó después, sin
diseñarlo: el ciclo H (escritor sobre almacén inexistente, error de dedo
genuino) abortó con FOREIGN KEY y rollback total ante la memoria que lo
había avisado (PAT-RES-FK-010, consulta confirmada, veredicto ABORT_ROJO
puesto por el juez). La señal del piloto terminó mezclada — 8 éxitos y 1
fallo — y ninguna de esas filas se escribió para completar el dataset.

**Y lo que no hice, dicho plano:** no alcancé la masa crítica declarada
(≥500 patrones, ≥5000 eventos, ≥3 proyectos). La fase produjo 25 filas de uso
real (16 del propio taller por autotelemetría, 9 del piloto). Pudo
"alcanzarse" fabricando filas retroactivas contra changesets antiguos — el
vector exacto del límite residual que el ADR-020 §4 prohíbe — y no lo hice,
porque el punto de la fase era demostrar que el dataset funciona con uso
legítimo, no que yo sé llenar una tabla. El dataset honesto con 25 filas vale
más que uno inflado con cinco mil. Fase 11 hereda el objetivo de escala, no
la tentación.

Todo lo demás lo verificación el propio sistema: línea base cotejada contra
el canal externo antes de empezar, ADR-012 respetado (enmienda #110 antes del
código #112), F13 medido antes de cada sync, contract_sync en el mismo
changeset que cada edición de motor, cero amnistías (las 4 pruebas
reparadas conservan su aserción de fondo; P24.10 solo se AÑADIÓ), y el
paquete v10 cerrado con batería 31/31, ataques D1/S1/C5b re-reproducidos en
ROJO, y los cuatro valores publicados por canal separado para que el
Auditor 11 no tenga que creerme: pueda cotejarme.
