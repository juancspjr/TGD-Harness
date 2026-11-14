# F22QT12F4_PARTE_0.md · Parte 0 local de F22-Q-T12 · FASE 4
**Dictamen del Propietario (2026-11-09):** «Dictamen: procede la FASE 4
(T.10 ancla extendida con battery_proof, T.11 docs deterministas, T.12 hijo
actualizado y ZIP final). Ejecutar PROMPT_FASE4_F22QT12.»

## 1 · Las cinco mediciones (todas reales, sobre el taller en GSH cfc262e6…)

**M1 · El perímetro de ancla hoy y el margen de los contratos.** NEW-02 firma
la evidencia estable de 04_Evidencia_Correcciones (236 archivos tras el cierre
de FASE 3), el pliego del auditor y los 43 contratos del motor;
**06_Herramientas_Auditor queda FUERA** con 6 archivos (4 herramientas .py —
validar_json_v2, scanner, sugeridor, motor de triggers — más
registro_herramientas.json y trigger_journal.json): la deuda T.11 declarada
por FASE 2 §3 («un drift de las herramientas de auditor sería invisible al
manifiesto») sigue viva. Margen de contrato F13 para los módulos a mutar
(techo 57344 B): tgd_checks_v2.py 53724 B en disco → **3620 B de margen**;
tgd_manifest.py 21063 B → 36281 B; tgd_evolve.py 29476 B → 27868 B. La
mutación cabe sin dividir módulos (el precedente de división F13 no aplica).

**M2 · Por qué el hijo no se puede regenerar hoy (medido, no asumido).**
`tgd_evolve.py` REHÚSA con `RuntimeError: NEW-E: rastro del taller en
tgd_orchestrator.py: 'ADR-015' — el núcleo es universal`. La whitelist NEW-E
tiene 42 entradas; el único módulo del motor no cubierto es precisamente
`tgd_orchestrator.py`, nacido en la FASE 1 de T12 (posterior a la última
regeneración del hijo, hecha por T11-ADV). Escaneo del orquestador completo:
solo citas ADR-0xx normativas en cabecera (Autoriza:), **cero ids de nodos**
del proyecto — la ofensa es exactamente la que la entrada de whitelist resuelve,
con el precedente F22-Q-T08/ADR-048 (módulos nacidos tras la última
regeneración que citan ADRs normativos en cabecera, como el resto del motor).

**M3 · El hijo actual.** Regenerado por T11-ADV (2026-11-08): motor con los
checks 50/51, bóveda con 12 patrones universales, micro-test 9/9, fail-closed
verificado (check 47 HIJO-VERIFICADO en VERDE). No trae el orquestador (no
existía en su motor origen) ni la FASE 2/3 del T12. Su clave vive solo en el
canal separado; el identificador sha256 de la clave viaja en hijo_estado.json.

**M4 · Docs deterministas (T.11).** Los datos vivos de 06_ son deterministas
hoy: grep medido sobre registro_herramientas.json y trigger_journal.json →
**0 claves ts/timestamp/fecha** (el journal nació sin timestamps por diseño
FASE 3; el registro por sonda de FASE 2). Las vistas de
03_Documentacion_Vistas se regeneran byte a byte por el motor en cada cierre
(precedente F17: entregable 05_Documentacion_Determinista con diff_reflejo;
el cierre de FASE 3 cerró con VERDE ×2 sobre la biyección de vistas). Con T.10,
registro y journal pasan a estar BAJO FIRMA: los docs de datos quedan sellados
y su drift se vuelve ROJO nombrado.

**M5 · La economía del ancla extendido (la medición que decide el diseño).**
El journal es anclable porque la anti-cascada de FASE 3 (ley c.5) lo hace
**idempotente por changeset**: re-evaluar lo ya registrado no toca el archivo
(medido en N-F3-1: byte-idéntico). Por eso el costo marginal de extender el
ancla es: (a) evaluación repetida post-cierre → 0 cambios → ancla estable →
VERDE; (b) evaluación de un changeset NUEVO (el cierre de la fase siguiente)
→ 4 entradas → re-publicación, que ya corre en cada cierre — costo marginal
cero. La convergencia no es coincidencia: **la anti-cascada de FASE 3 es la
precondición que hace económico el ancla extendido de FASE 4**. Sin ella,
cada --evaluar rompería el ancla y T.10 habría que degradarlo a
«herramientas-solo» excluyendo el journal.

## 2 · DICTAMEN DEL AGENTE

**DICTAMEN: FAVORABLE CONDICIONADO — procedo con FASE 4 bajo cinco
condiciones vinculantes:**

1. **c.1 · Un solo changeset de motor, con la ley íntegra.** #340 muta
   exactamente tres módulos contratados (tgd_manifest.py: publica
   `anclajes.herramientas`; tgd_checks_v2.py: función `_hash_herramientas()`
   + cotejo NEW-02; tgd_evolve.py: entrada de whitelist del orquestador),
   con impacto declarado, `contract_sync: true` y `battery_proof`
   {tgd_battery_f16.py, log} corrida ANTES del commit — la ley ADR-051 sin
   atajos, con el precedente #337 como forma.
2. **c.2 · Ancla de herramientas SIN exclusiones.** Los 6 archivos de
   06_Herramientas_Auditor viajan bajo firma (herramientas + registro +
   journal). En el núcleo hijo y en el core limpio (tgd_sanitize) el ancla
   VACÍA es legítima y se coteja igual ({} == {}, precedente del ancla de
   evidencia). `__pycache__`/`.pyc` quedan fuera (artefacto regenerable, no
   declaración).
3. **c.3 · La whitelist se gana con precedente, no con excepción.** La
   entrada de tgd_orchestrator.py cita el precedente F22-Q-T08/ADR-048 y viaja
   en el mismo changeset #340: la regeneración del hijo (T.12) exige el motor
   corriendo de nuevo, y la entrada es la única ofensa NEW-E medida (M2).
4. **c.4 · Docs deterministas verificados, no declarados.** T.11 se cierra
   con medición: grep de timestamps en los artifacts anclados de 06_ (0),
   diff_reflejo de vistas vacío en el cierre (biyección NEW-C), y los docs de
   esta fase (Parte 0, PROMPT, FIX_REPORT) solo con valores medidos por el
   motor o por script persistido.
5. **c.5 · Negativas demostrables.** N-F4-1: adulterar el journal anclado en
   una copia → ROJO HERRAMIENTAS_ANCLA_ROTA. N-F4-2: borrar una herramienta
   firmada → ROJO. T-economía: re-evaluar un changeset ya registrado tras el
   cierre → journal byte-idéntico → validate sigue VERDE (la prueba de que el
   ancla extendido no rompe la economía). La ventana honesta queda declarada:
   evaluar un changeset NUEVO tras el cierre rompe el ancla hasta la
   re-publicación — igual que toda evidencia del taller, no una excepción.

**Orden de ejecución** (la enmienda antes que el código, la ley antes que el
commit): Parte 0 (este documento) → PROMPT_FASE4_F22QT12 → seat de los tres
módulos → sandbox² A==B (batería + puerta + cierre) → REAL: instalar seat →
batería f16 ANTES del commit → sesión + hallazgos → spec #340 → preflight →
amend → --evaluar @340 (dogfood: TRG-01 verifica el proof del propio #340) →
cierre orquestador (VERDE ×2 + estabilidad ×2) → hijo regenerado + microtest
9/9 + anti-fuga → ZIP final.

## 3 · Riesgos residuales declarados (T.11/T.12)

- La evaluación de un changeset nuevo tras un cierre rompe transitoriamente
  el ancla de herramientas hasta la re-publicación (honestidad del diseño,
  igual que el growth de evidencia estable; el ritmo de fases lo absorbe).
- El ancla extendido cubre 04_ + pliego + 06_; el resto del árbol (09_Ejemplos,
  otros directorios del taller) sigue fuera del perímetro — declarado, no
  maquillado.
- `__pycache__` de 06_ queda excluido del ancla (regenerable): un ataque que
  ponga código en un .pyc de 06_ sería invisible al manifiesto (vector
  residual declarado; mitigación: los .pyc no se ejecutan como herramientas
  por las CLIs documentadas).
- El costo de tgd_evolve + microtest del hijo (~minutos, medido por
  precedente T11-ADV con timeout 900/600 s) no se re-midió en esta fase hasta
  correrlo; se declarará el real en el FIX_REPORT.
- La clave del hijo nueva se entrega SOLO por canal separado (conversación);
  su identificador sha256 viaja en hijo_estado.json. Anti-fuga por grep
  medido sobre cierre/ y logs.
- Identidad del evaluador distinto sin verificación criptográfica (techo
  permanente, ADR-050).

## 4 · Qué NO se midió y qué cambiaría la conclusión

- No se mide el costo de regenerar el hijo hasta ejecutarlo (estimado por
  precedente, no por corrida — se medirá en vivo y se declarará).
- No se mide la robustez del ancla VACÍA del núcleo hasta que el propio evolve
  la publique en su staging (la corrida del hijo lo prueba o lo declara).
- Qué cambiaría la conclusión: si la batería f16 sobre el motor mutado no
  diera 4/4, la mutación no se committea (fail-closed del dictamen); si el
  margen de checks_v2 resultara insuficiente, el cotejo migraría a un módulo
  propio con división F13 (no cabe: margen 3620 B medido); si el microtest del
  hijo diera regresión, el hijo NO se instala y el ZIP final se entrega con el
  hijo vigente + la deuda nombrada.
