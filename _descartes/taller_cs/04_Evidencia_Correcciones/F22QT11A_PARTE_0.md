# F22-Q-T11-ADV · FASE A · PARTE 0 — medición antes del plan (I1, ADR-046)

Directiva: elevar H5 a ley. FASE A = check 51 ADVERSARIAL-VERIFIED. El
dictamen del Evaluador Distinto («Gaps H5 confirmados. Procede registro +
ley de checks 51 y 52») llega como input de esta fase.

## M1 · El gap es real y medido
48 changesets con impacto declarado sobre módulos del motor; **0** con
corrida de batería o ataque registrado en `audit_findings` citándolos. La
afirmación del directivo se confirmó midiendo, no confiando.

## M2 · Recursos validados
10 baterías ✓ (f16 re-ejecutada 4/4 en esta sesión) · 3 hallazgos tipo
'ataque' ✓ (matiz: `resultado=REFUTADO` — la defensa aguantó, semántica
correcta) · 4 diarios vivos con guard ✓ (7/236/20/8; las cifras 229/18 del
directivo están desactualizadas) · PDR-041 accepted ✓ · ADR-051 libre ✓ ·
precedentes de umbral #311/#316 ✓ · límite F13 57344B con validate en
54134B — cabe sin dividir módulos · Bloque A pendiente no se toca ✓.

## M3 · Concepto verificado y corregido
- Disparador: **drift real de contrato** (hash de disco ≠ ancla), no
  `contract_sync=true` (las specs de datos puros #317/#318 también lo
  declaran — falso positivo medido).
- Regla: batería del motor corrida **antes** del commit con
  `battery_proof {bateria, log}` en la spec + hallazgo de batería en
  `audit_findings` + log bajo ancla NEW-02. La versión «≥1 ataque por fase»
  del borrador forzaba teatro; lo que se exige es la corrida de batería, no
  un ataque decorativo.

## M4-M6 · Diseño y plan
Check 51 en `tgd_diagnostic_check.py` con `UMBRAL_ADVERSARIAL=319`
(exigibilidad hacia adelante). La pared gana la clave `battery_proof` en
`SOBRE_CERRADO` y la exige ante drift real. Secuencia: ADR-051 → sandbox²
con negativas → corrida real única #319 → validate 51/51 ×2 → CIERRE FASE A
antes de FASE B.

## T.11 · Qué NO se midió
No se mide la CALIDAD semántica de la batería corrida (que sus pruebas
cubran el cambio específico — eso lo declara el agente en el motivo y lo
audita el evaluador); no se exige ataque por fase (diseño: la batería es la
prueba); la verificación del log es presencia de [CONFORME] y existencia
del archivo anclado, no re-ejecución en el gate (el gate no corre baterías:
las exige ejecutadas).

## T.12 · Qué cambiaría la conclusión
Si la pared NO abortara una mutación de motor sin battery_proof, la ley
sería papel (negativa en sandbox² lo demuestra antes del real). Si el check
51 no diera ROJO ante un hallazgo de batería con log sin CONFORME, la
verificación sería declarativa (negativa 2). Si el umbral fuera
retroactivo, la historia real (48 changesets sin batería) rompería el
taller en el primer validate — el umbral #319 protege la historia como los
precedentes #311/#316.
