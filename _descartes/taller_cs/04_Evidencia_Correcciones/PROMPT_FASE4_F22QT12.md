# PROMPT_FASE4_F22QT12.md · FASE 4 de F22-Q-T12
**Formulación de la indicación del Propietario (2026-11-09) según
P-FORMULA-PROMPT-EJECUCION-001** (prompt estructurado en 6 secciones; origen
F22-Q-T09-I/T10, ref ADR-050; disparador: dictamen expreso del Propietario
recibido en la conversación). La indicación original: «Si estoy de acuerdo
con esta secuencia, emito el dictamen: "Dictamen: procede la FASE 4 (T.10
ancla extendida con battery_proof, T.11 docs deterministas, T.12 hijo
actualizado y ZIP final). Ejecutar PROMPT_FASE4_F22QT12."»

## Contexto-Rol

Agente ejecutor del taller TGD (taller_v13) bajo separación
proponente/evaluador/ejecutor (ADR-050). Estado medido al formular
(2026-11-09, esta sesión): FASE 3 cerrada y completa; GSH `cfc262e6…` con 339
eslabones (291 aplicados / 48 abortados); gate VERDE 51/51 ×2 + estabilidad
×2; motor de 43 contratos byte-intacto (huella 8b5e11a0…); motor de triggers
anti-cascada operando en 06_Herramientas_Auditor con journal idempotente por
changeset; hijo T11-ADV vigente en cierre/ (microtest 9/9). FASE 4 es la
primera fase de T12 que MUTA el motor: la ley ADR-051 aplica en su extensión
completa (batería ANTES del commit + contract_sync + battery_proof).

## Consulta-Tarea

Ejecutar la FASE 4 en tres entregables nombrados por el dictamen, con su
precondición heredada (Parte 0 con mediciones + dictamen del agente antes de
construir):
1. **T.10 · ancla extendida con battery_proof:** extender el perímetro de
   NEW-02 a 06_Herramientas_Auditor (herramientas + registro + journal bajo
   firma) mediante el changeset de motor #340 con la ley ADR-051 íntegra
   (mutación de tgd_manifest.py + tgd_checks_v2.py + tgd_evolve.py,
   contract_sync y battery_proof de tgd_battery_f16.py corrida antes del
   commit), con la entrada de whitelist NEW-E del orquestador (precedente
   F22-Q-T08) que desbloquea la regeneración del hijo.
2. **T.11 · docs deterministas:** verificación medida (grep de timestamps = 0
   en los artifacts de 06_; biyección de vistas en el cierre; docs de la fase
   solo con valores medidos) — no prosa.
3. **T.12 · hijo actualizado y ZIP final:** regenerar el núcleo hijo con el
   motor post-#340 (evolve + microtest 9/9 + fail-closed + anti-fuga, clave
   nueva SOLO por canal separado), actualizar cierre/hijo_estado.json, y
   entregar el ZIP final del taller + informe PDF + evidencia en download/.

## Ordenamiento

Con la ontología del dominio (jerarquía probatoria: medición reproducible >
hallazgo citado > declaración): (1) Parte 0 con cinco mediciones reales y
dictamen FAVORABLE CONDICIONADO antes de tocar código; (2) la enmienda
(ADR-053) viaja EN el changeset, la batería corre ANTES del commit; (3) forma
de las ops copiada del precedente #337 (entity/dependency/task + impacto
declarado + contract_sync:true); (4) sandbox² A==B antes que la corrida REAL
única; (5) cierre por el orquestador (dogfood) que re-ancla el journal
evaluado; (6) hijo después del cierre (su motor origen debe ser el post-#340).

## Especificaciones

Prohibiciones duras de esta fase:
- NO commitear la mutación de motor sin batería f16 4/4 registrada ANTES del
  commit y battery_proof en la spec (ley ADR-051, check 51; fail-closed).
- NO excluir el journal del ancla de herramientas (la anti-cascada de FASE 3
  lo hace económico; excluirlo sería degradar la deuda T.11 en vez de cerrarla).
- NO regenerar el hijo antes del cierre de #340 (el núcleo copia el motor
  origen: debe ser el mutado y verificado) ni sin microtest 9/9.
- NO escribir la clave del hijo en archivo, zip, DB, log ni informe: SOLO el
  canal separado de la conversación; anti-fuga por grep medido.
- NO timestamps ni valores no medidos en los artifacts que quedan bajo ancla
  (docs deterministas, T.11).
- NO invocación de CLIs del motor sin argparse (lección CAL); sin argumentos
  solo ayuda.
- NO escribir evidencia después de la firma final del cierre (anti-trampa
  T11-ADV, ya codificada en el orquestador).

## Criterios de Calidad

Negativas demostrables y criterios de aceptación:
- N-F4-1: copia con trigger_journal.json adulterado tras la publicación →
  validate ROJO con HERRAMIENTAS_ANCLA_ROTA nombrado.
- N-F4-2: copia con una herramienta firmada borrada → validate ROJO.
- T-economía: tras el cierre, re-evaluar el changeset ya registrado → journal
  byte-idéntico → validate sigue VERDE (el ancla no rompe la economía).
- Batería f16 4/4 CONFORME con [CONFORME] en el log anclado como proof.
- Cierre: VERDE 51/51 ×2 + estabilidad ×2 post-firma; check 51 con la
  mutación #340 cubierta (TRG-01 la verifica en el dogfood).
- Hijo: microtest 9/9, 0 filas de datos del padre, fail-closed sin clave,
  ancla VACÍA de herramientas legítima, 0 fugas de la clave nueva.
- Determinismo: sandbox² A==B con GSH idéntico tras #340; docs de 06_ sin
  timestamps (grep = 0).
- Este prompt: las 6 secciones presentes y verificables (regex del patrón).

## Formato de Respuesta

Entregables tipados de la fase (verificados contra su contenido real antes
del reporte final):
- `PROMPT_FASE4_F22QT12.md` — este documento (markdown, 6 secciones).
- `F22QT12F4_PARTE_0.md` — Parte 0 local con las 5 mediciones y el dictamen
  (markdown, en `04_Evidencia_Correcciones/`).
- `f22qt12f4_bateria_f16.log` — proof de la batería (corrida ANTES del
  commit, [CONFORME] ×4, anclado por el cierre).
- `pruebas_f22qt12f4.json` + `FIX_REPORT_F22QT12F4.json` — pruebas fuertes
  con negativas e informe de la fase.
- Motor mutado: tgd_manifest.py / tgd_checks_v2.py / tgd_evolve.py
  (re-anclados por contract_sync en #340).
- Hijo: `cierre/hijo/TGD_Core_Evolution/` + `TGD_Core_Evolution.zip` +
  `hijo_estado.json` actualizado + microtest log.
- ZIP final del taller + informe PDF + entregables legibles en `download/`.
- Reporte final al Propietario con el dictamen citado, la economía medida y
  la clave nueva del hijo SOLO en el canal de la conversación.
