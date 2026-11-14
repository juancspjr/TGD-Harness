# PARRAFO_HONESTIDAD_RADICAL_DISENADOR_8.md

Yo, Diseñador 8, declaro con radicalidad: implementé la Fase 8 sobre una línea
base que verifiqué yo mismo antes de tocar nada (33/33, GSH y HMAC y los 6
valores del canal externo coinciden), y el trabajo NO salió limpio a la
primera — no lo maquillé, lo documenté todo.

**Lo que falló en MI trabajo, con nombres y changesets.** El primer intento
del changeset #83 abortó por el gate de absorción: había añadido 3 funciones a
`tgd_common.py`, que estaba EXACTO en su límite de 30 exports, y el contrato
F13 me lo devolvió (33 > 30). El rollback de ese intento dejó además un lock
de checkpoint que tuve que diagnosticar y limpiar; el abort quedó a la vista
en el diario, como manda la casa. Volví a dividir el módulo (`tgd_telemetry.py`),
que era exactamente lo que el plan maestro §3.2.6 me había advertido que
haría falta. La misma historia se repitió con la batería: el archivo unificado
dio 57869B > 48000B y dividí `tgd_battery_f8.py` (precedente #41). El límite
de contrato me gobernó TRES veces en una fase; eso no es vergüenza, es el
sistema funcionando sobre su propio autor.

**Defectos que encontré en mi propia implementación antes de publicar** (la
cláusula que el Auditor 8 aplicó contra el Diseñador 7.5, aplicada contra mí):
D8-01 — el filtro de longitud de `--explica` medía sobre la consulta con
`strip()`, de modo que una consulta de solo espacios pasaba el filtro y
degeneraba exactamente igual que 'A' (la rama que A8-D2 persigue); D8-02 — la
op `pattern_usage_log` abortaba con el código genérico
`USAGE_CAMPO_INESPERADO` en vez del específico `USAGE_VEREDICTO_JUEZ` cuando
el agente falsificaba el veredicto, porque el check de claves corría antes que
la regla solo-juez; D8-03 — mi PRUEBA P23.11 tenía la aritmética equivocada
((5·0.5+0)/15 es 0.1667, no 0.25): estaba validando mi expectativa y no el
motor; D8-04 — el hook del juez en el path de abort crasheaba contra tablas
que aún no existían (bases pre-V4). Los cuatro corregidos con changeset
propio y prueba que los cubre.

**Desviaciones del plan maestro, declaradas antes de codificar.** El DDL del
plan omitía 'PENDING' en el CHECK de `veredicto_final` aunque su propia regla
§3.2.4 exige que la fila nazca PENDING — el plan era inejecutable tal cual; lo
corregí en ADR-019 §1c. La aritmética del plan (63 disparadores / 21 tablas)
no contaba la tabla hermana `changeset_outcome` que su propia §3.3 recomienda:
la decisión quedó tomada y razonada en ADR-019 §1e (66/22). Ninguna de las dos
se maquilló: viven en la enmienda, en el changeset y en este párrafo.

**Lo que NO hice y qué queda abierto.** No entrené nada, no exporté dataset,
no instalé --push ni nada parecido: 30 patrones y 3 filas de uso son un
catálogo con tres eventos, no un dataset (lo dice el propio informe de
viabilidad que el Auditor endosó). La telemetría no resuelve la identidad de
operador (DEUDA-H23, límite ⑤b declarado); NEW-06 es sustantivo solo tras
onboarding (DEUDA-H24); el piso ε es determinista por semilla para que la
batería sea reproducible (DEUDA-H25); y declaro una cuarta: los unittests
Bayesianos de P23.11 corren sobre copias, como toda la batería (DEUDA-H26).
La masa crítica (≥500 patrones, ≥5.000 eventos, ≥3 proyectos) sigue siendo
una hipótesis medible y NO alcanzada: hoy el sistema SABE cuánto le falta,
que era exactamente el punto de instrumentar antes de entrenar.

**La verdad antes que el código.** La enmienda ADR-019 se comiteó (changeset
#82) ANTES que cualquier línea del motor de la fase; cada edición de motor
llevó su `contract_sync` en el mismo changeset; los 33 checks previos quedaron
intactos y el validador subió a 34 aditivamente; RI-8 se re-ejecutó adaptada
del Auditor 8 y da 4/4. Cuando el Auditor 9 venga a romper mi trigger con SQL
suelto, a falsificar telemetría de agente y a dobles-logs, encontrará código
estable con nombre, no silencio.
