# F22-Q-T11 · PARTE 0 — medición antes del plan (I1, ADR-046)

Directiva del Propietario: registrar **P-FORMULA-PROMPT-EJECUCION-001** en la
bóveda como **MEMORIA (Nivel 2)** — no como check del gate. Con el dictamen
previo de T10 («Gaps I1/I3/I5 confirmados por WP-6/c») como contexto: la
fórmula de 6 secciones del prompt es lo que hizo detectable la diferencia
proponente/evaluador/ejecutor que WP-6/c explotó cuando faltaba.

## M1 · El patrón no existe en la memoria gobernada
`SELECT COUNT(*) FROM system_patterns WHERE patron_id='P-FORMULA-PROMPT-EJECUCION-001'`
→ 0. La fórmula vive en los prompts de fase (práctica) y en el Informe 3 de
F22-Q-T09-I (propuesta), pero no en `system_patterns` (memoria).

## M2 · La práctica ya corre — medida con el regex del propio patrón
La `verificacion` declarada (`regex:6 secciones presentes en el prompt`)
aplicada sobre los prompts reales del taller:

| Prompt | Secciones I1-I6 |
| --- | --- |
| `PROMPT_EJECUTOR_F22QT08.md` | 6/6 |
| `PROMPT_EJECUTOR_F22QT10_INTEGRIDAD.md` | 6/6 |

## M3 · LEY ≠ MEMORIA (la distinción que preserva esta fase)
La regla de decisión: una regla entra al gate SOLO si el ESTADO la puede
verificar (columnas, hashes, filas — como el check 50 con la migración v12).
La fórmula del prompt NO deja huella verificable en el estado: su
verificación es un regex sobre un ARCHIVO de conversación, no una query
sobre la base. Por eso es MEMORIA: guía al agente que redacta prompts con
el campo `verificacion` documentando el cotejo, y su exigibilidad es la del
procedimiento registrado (NEW-06 USO_GOBERNADO al citarlo), no la del gate.
Inflar el gate con ella sería el antipatrón «regla no verificable» — el
mismo principio que `PREFLIGHT_OP_CLAVES_CERRADAS` aplica a las specs.

## M4 · El canal existe y está probado
`pattern_upsert` con `ref_decision` accepted: 59 usos históricos; la bóveda
tiene 11 patrones activos tras T10. `battery_proof {prueba, log}` con
`[CONFORME]` en el log es obligatorio para procedures (fail-closed).

## M5 · El motor no se muta
Cero parches: el registro es un cambio de DATOS puro por la puerta. El gate
sigue en 50 checks — la no-inflación es un resultado medible de la fase.

## M6 · Plan
Changeset único #318: `pattern_upsert` (patrón con `ref_decision: ADR-050`
— la LEY que autoriza la memoria; battery_proof sobre los 2 prompts 6/6) +
`task_upsert` F22-Q-T11 completada anclada a #318 + `contract_sync`.
Luego: re-publicación + regeneración del HIJO (la bóveda del núcleo viaja
con el patrón nuevo) + micro-test 9/9.

## T.11 · Qué NO se midió
No se mide que los prompts FUTUROS usen la fórmula (sin check, la memoria
guía pero no obliga — esa es la distinción); ni la calidad semántica de cada
sección (el regex cuenta secciones, no juzga su contenido); ni si la
propuesta original (Informe 3 de T09I) difiere de la versión registrada (la
directiva del Propietario ES la forma registrada).

## T.12 · Qué cambiaría la conclusión
Si el regex no rechazara un prompt sin las 6 secciones, la verificación
documentada del patrón sería papel — la batería lo demuestra en sandbox²
(prompt truncado → [NO-CONFORME]). Si ADR-050 no estuviera accepted, la
puerta ABORTA el registro (PATTERN_ORIGEN_GOBERNADO): la memoria exige su
LEY de origen viva.
