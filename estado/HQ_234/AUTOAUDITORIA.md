# Auto-cuestionario · calidad, beneficios y deudas (medido el 2026-12-12)

Preguntas que el Propietario pidió hacerse en voz alta, respondidas con la
evidencia del propio sistema en la mano. Registrado por la puerta como
ADR-HQ-AUTOAUDITORIA (#2584+). «No medido» se escribe cuando es no medido.

## Q1 · ¿Se ejecutó la mejora con calidad, optimización, amplitud y capacidades?

Sí, y medible: batería **118/118** idéntica en veredictos antes y después, en
tres paquetes consecutivos (FINAL39 1.546 s → FINAL40 905 s → FINAL43 672 s,
**−56,5 %**), validate **73/73** tras cada slice, cobertura sin_runner=0
(319 criterios), 97 módulos. La amplitud no bajó: ningún check ni caso se
retiró; lo que bajó fue el coste de copiarlos.

## Q2 · ¿El hijo las hereda?

**Todavía no.** El hijo real está actualizado al **molde29** (validate 73/73
en su raíz, medido hoy), que NO incluye la híbrida de copias ni el pool
(molde30+): en su `tgd_battery.py` no existen ni `_POOL_COPIAS` ni los hilos
(marcadores medidos: pool/hilos/zips_link ausentes; 92/101 ficheros de motor
idénticos al núcleo33, difieren justo los 9 de batería/contrato). Los hijos
heredan **al nacer** desde el molde vigente (molde33 en el zip FINAL43): para
que el hijo actual tenga la optimización hay que reinstalarlo (respaldo +
INSTALAR + validate), como se hizo de molde26 a molde29. No se ejecutó en
esta tanda porque nadie lo ordenó hoy; el procedimiento está probado.

## Q3 · ¿Se logró una limpieza del sandbox segura?

Sí, con prueba de no-daño: la limpieza solo toca directorios TEMP con prefijo
propio (`tgd_adversarial_`, `tgd_snap_`, `tgd_evid_`, `tgd_broker`, `p28_`,
`p29_`) de ≥1 día. Ejecutada hoy: 50 copias borradas (y 99+103+29+25+16+7 en
tandas previas). Tras cada limpieza: validate **73/73 VERDE**, cotejo con
delta frontend **0/34**, y `git status taller/` con **0 entradas**: el
proyecto ni se enteró. Quedan 2.659 copias de hoy (<1 día) que se limpiarán
al cumplir el día, por diseño.

## Q4 · ¿Sirve el dataset?

Para lo que está probado: **sí como corpus gobernado**. DATASET_v8 vigente y
registrado en `ssot_meta` (2.265 specs exportadas, 29 duplicadas excluidas,
8 rutas de máquina redactadas → 0 tras la aserción, split temporal
1.812/453, formatos jsonl/json/csv, manifiesto con sha por fichero).
Benchmark sin entrenar medido hoy: mayoría ciega **1,25 % de falsos verdes**
(6/480).
Para lo que no está probado: **ningún modelo se ha entrenado con él** — su
utilidad de entrenamiento es NO_MEDIDA. Y está **congelado**: la exportación
v8 cubre specs hasta el 2026-12-12 05:53 (changeset 2006 de corte); la BD ya
lleva 2.425 specs y 160+ no están en la v8. Exportar una v9 es un clic del
panel Motor, pero nadie lo ha hecho hoy.

## Q5 · ¿Se perdió amplitud con la optimización?

No: la batería ejecutó los **mismos 118 casos con los mismos veredictos**
(la prueba es el paquete completo, no una muestra). Lo rechazado quedó
rechazado con evidencia (evidencia enlazada corrompe el snapshot — demostrado;
copia mínima rompe validate — 68/73 medido).

## Q6 · ¿El pool puede contaminar un caso con el resulto del anterior?

El riesgo es real y está acotado por diseño: reset por stat contra el
snapshot (reales que difieren se recopian, enlaces des-enlazados se
re-enlazan, **BD siempre recopiada**, extras del caso borrados) + guardián
por stat de los enlaces en los workers + fallback a borrado total ante
cualquier excepción. Verificado en 3 procesos frescos con mutaciones de BD,
ficheros y motor. Residuo honesto: una escritura in-place sobre un enlace a
través de un camino que no pase por `_escribible` corrompería el snapshot —
el guardián lo caza en el mismo caso (fail-closed), no en silencio; y el
pool atrapó en FINAL41/42 dos defectos míos antes de empaquetar nada.

## Q7 · ¿Los botones de mantenimiento debilitaron la gobernanza?

No: ejecutan la whitelist de herramientas gobernadas (argv fijos, sin input,
sin SQL), quedan en el historial auditable, y el guard read-only de la BD
sigue intacto (todo POST ajeno recibe 405). La prueba de fuego: dos paquetes
abortaron fail-closed con el pool roto y **nada se empaquetó**.

## Q8 · ¿La UI muestra la verdad o cosmética?

Muestra denominadores y declara sus ventanas: Sesión hoy trae
decision=3/check=3 en ventana (antes 0/0) con totales en BD visibles;
Flujo ya no declara un falso «vencido» porque su validate lee la sesión viva
de la BD; la cobertura se cachea por GSH exacta (nunca rancia) y la chrome
declara la hora de los datos y alarma «SIN VIVO» si el canal muere. Lo que
sigue siendo foto: la capa de decisiones del Atlas (585 derivados vs 628 en
BD) — ahora declarada en la leyenda, no oculta.

## Q9 · ¿El día a día es más rápido o solo el paquete?

El paquete/batería: sí (−56 %). El trabajo diario de slices: validate sigue
~10 s, el snapshot de rehearsal sigue frío por slice (~5 s medido), regen
~22 s ×2. La ganancia diaria real es de frescura (refresco suave, recarga por
cambio de código, cobertura en 2 ms) más que de cómputo.

## Q10 · ¿Crecieron las capacidades declaradas con la tanda?

Las capacidades gobernadas siguen 22 COMPLETA/23 — los botones de UI no son
capacidades nuevas declaradas, son superficie sobre herramientas existentes.
La capacidad real creció en uso (acciones, hijo fresco, pool), no en el
registro contable. Deuda honesta: si se quiere contabilidad fina, las
acciones deberían declararse como capacidades; hoy no lo están.

## Q11 · ¿Se podó algo?

Cero podas ejecutadas en toda la tanda (solo limpieza de TEMP, que no es poda
de sistema). El patrón PAT-PROC-PODA-001 quedó registrado y sin estrenar:
su primer uso sería la poda del diario con reanclaje o la limpieza de raíz,
ambas esperando su slice con prueba.

## Q12 · ¿Se limpió la raíz?

No. Inventariada y clasificada (35 zips viejos = 463 MB, 98 `spec_*.json`,
backups duplicados), pero nada se movió ni borró: sigue esperando su slice
de workspace con verificación de referencias por fichero.

## Q13 · ¿Qué NO está medido todavía?

- Entrenamiento real con el dataset (utilidad de aprendizaje).
- El hijo encendido (latencia, uso diario, su UI en 7432/7434).
- Snapshot compartido entre procesos (ahorro estimado ~5 s/proceso).
- Reutilización de `__pycache__` vivo en el snapshot (parte de O09/O10).
- A/B concluyente copytree vs hardcopy con ≥5 repeticiones (varianza alta).
- Qué checks concretos dispararon alguna vez (el diario no descompone).
- Segunda actor real para el solape (prevalencia sigue en 0 por diseño).

## Q14 · ¿Qué deuda nueva se creó optimizando?

- Techo de `tgd_battery.py` subido dos veces (64.000 → 71.000 B) y exports
  38 → 42, siempre declarado en la misma slice.
- Complejidad del pool + wrappers por módulo en 8 ficheros (el impuesto de
  mantener 111 liberaciones coherentes).
- Dos abortos de paquete consumidos como lección (FINAL41/42), con su
  evidencia en el historial.

## Q15 · Síntesis: ¿es el sistema mejor que al empezar el día?

Sí en lo medible: batería −56 % con idénticos veredictos, hijo actualizado y
válido en su raíz, eventos y tira de Flujo vivos, botones auditables,
frescura automática. No en simplicidad: hay más piezas y más superficie que
vigilar. La ganancia es de velocidad y de verdad visible; el precio es
complejidad declarada. Esa es la respuesta completa, sin champán.
