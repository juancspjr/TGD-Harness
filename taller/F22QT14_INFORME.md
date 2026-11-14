# F22-Q-T14 · INFORME FINAL — MECANISMOS DE ABSORCIÓN DE DOMINIOS EXTERNOS

**Estado del taller (padre):** VERDE 51/51 ×2 · GSH `6cbfa041429ac7bc…` · changeset #342 · motor byte-idéntico (huella `fd746f61…` medida antes/después de instalar los mecanismos).

## 1 · Qué se construyó (los mecanismos, no documentación)

Seis herramientas en `06_Herramientas_Auditor/` (patrón Opción B de T12F2 — el core `01_Motor_SSoT/` no se tocó; los 6 archivos quedaron bajo el ancla F4/ADR-053 firmado en el manifiesto):

| Mecanismo | Herramienta | Qué hace | Cuándo aplica |
|---|---|---|---|
| **M0** Diagnóstico adaptativo | `tgd_domain_diag.py` | Decide qué mecanismos requiere un dominio por PROPIEDADES del descriptor (tiene fuentes → M1; tiene patrones → M2; tiene reglas con cotejo → M3; siempre → M4). El NO requerido se declara **NO_REQUERIDO con razón** — no se infla | siempre (es el paso 1) |
| **M1** Adquisición | `tgd_domain_adapter.py` | Adquiere fuentes (archivo/CSV/JSON/Markdown/inline) y las **ancla por sha256** como hallazgos de auditoría; `http` declarada sin red → **NO_VERIFICADO honesto** (fail-closed: no se finge descarga) | el dominio requiere datos externos |
| **M2** Extracción de contratos | `tgd_domain_extractor.py` | Emite el **formato universal** de fila `contracts` (el del motor) desde **patrones del descriptor** (datos): símbolos, conexiones por co-presencia, refs, límites 57344B/34/8 con partición determinista | hay estructura que auditar |
| **M3** Runtime de cotejo | `tgd_criteria_runner.py` | **Ejecuta** las reglas (`cotejo_sql`) contra la ingesta en SQLite en memoria con **tipos declarados por columna**; REFUTADO bloqueante → abort del plan; evidencia = filas violadoras | hay reglas verificables |
| **M4** Evaluador de dominio | `tgd_domain_evaluator.py` | Formaliza quién valida la verdad causal: evaluador ≠ proponente, nivel de la jerarquía probatoria ADR-050, instrumentos citados → entidad/rol del grafo + binding | **siempre** |
| **RUNNER** Orquestador | `tgd_domain_runner.py` | Encadena M0→M4 y **genera la spec canónica** para la puerta (`tgd_amend`): decisions + criteria + processes/stores + store_writers + elements/literals (gramática §6) + flows + bindings + store_records de fuentes + aristas del enum + task anclada al changeset + impacto R13 | un dominio nuevo entra |

**El circuito completo, medido:** descriptor JSON → runner (M0-M4 + spec) → `tgd_preflight` (pared) → `tgd_amend` (puerta) → changeset → cierre orquestador (firma A/B) → validate ×2 VERDE. Toda absorción pasa por la puerta, sin excepciones (condición c.3).

## 2 · Pruebas (evidencia en `eval_f16/f22qt14/evidencia/`)

- **Caso de prueba USB (6 documentos):** 7 fuentes adquiridas → 28 contratos al formato universal → 3 reglas REPRODUCIDAS por M3 → spec de 23 ops → **changeset #341 por la puerta** → cierre VERDE 51/51 ×2 (CORRIDA_REAL_raw.log).
- **Negativas 9/9 CAZADAS** con código nombrado (NEGATIVAS_AB_raw.log): descriptor inválido, fuente ausente, clase sin patrones, regla REFUTADA (la verdad del dominio manda), SQL malformado, evaluador autoreferente, nivel probatorio inválido, + adaptividad (dominio declarativo puro → M1/M2/M3 NO_REQUERIDO).
- **A==B:** 6/6 archivos byte-idénticos entre dos corridas del runner sobre el mismo descriptor+contexto (journals y spec sin timestamps ni rutas).
- **Los 5 hijos** (HIJOS_raw.log + hijos_resumen.json): trading, biología celular, logística, atención al cliente y aeronáutica — cada uno con su negativa cazada, su changeset #343, su re-cierre VERDE 51/51 ×2 y **su clave propia** (fail-closed confirmado: un validate con la clave del hijo antes de re-firmar es ROJO de firma — comportamiento esperado).

## 3 · Matriz de criterios de éxito

| Criterio del pliego | Resultado | Evidencia |
|---|---|---|
| Un dominio nuevo se absorbe ejecutando los mismos mecanismos sin modificar el core | **SÍ — 5/5 dominios distintos con el MISMO runner** | hijos_resumen.json |
| El diagnóstico determina adaptativamente qué se necesita | **SÍ** — M0 por propiedades; NO_REQUERIDO con razón | NEGATIVAS N8 (M4-only) |
| Las reglas se EJECUTAN, no solo se declaran | **SÍ** — M3 cotejo_sql contra ingesta con tipos | NEGATIVAS N4/N5 |
| Evaluador formalizado y distinto del proponente | **SÍ** — M4 + ADR-050; techo criptográfico declarado | EVALUADOR_AUTORREFERENTE cazado |
| Todo reproducible: misma entrada → mismo GSH | **SÍ** — A==B byte-idéntico; specs deterministas | NEGATIVAS_AB_raw.log |

## 4 · Mecanismos EXISTENTES del motor: análisis de automatización

Qué tenía el taller antes de T14 y qué queda por automatizar (medido sobre el taller real):

| Mecanismo existente | Estado de automatización tras T14 | Qué falta |
|---|---|---|
| Puerta + pared (tgd_amend/preflight) | **automatizada** — el runner genera specs canónicas completas (11-23 ops) que pasan R1-R14 a la primera | specs de REMEDIACIÓN de motor (mutación de contracts) siguen manuales — exigen battery ADR-051 |
| Cierre canónico (tgd_orchestrator) | **automatizada** — invocada por los scripts de hijos/corrida | exige fase con nombre: el runner la normaliza (_fase_tag), pero el cierre del PROPONENTE sigue siendo invocación manual |
| Diario de auditoría (tgd_audit) | **semiautomatizada** — M1/M4 siembran hallazgos por sesión | la apertura de sesión y Parte 0/T.11/T.12 de fase los siembra el script invocador, no el runner |
| Scanner de entorno (tgd_scanner_contexto) | manual — registro por sonda, no conectado a M1 | integrarlo como clase 'sonda' de M1 (declarativo) |
| Sugeridor de patrones (tgd_sugeridor_patrones) | manual — consulta, no participa del runner | consultarlo en el plan de M0 (razones de NO_REQUERIDO enriquecidas) |
| Trigger engine + journal | manual — disparos declarados, corrida externa | orquestar sus corridas con el cierre (gate post-absorción) |
| Evolución de hijos (tgd_evolve) | **parcialmente sustituido** — T14 genera hijos CON dominio absorbido (evolve genera núcleos prístinos) | evolucionar tgd_evolve para sembrar el descriptor del dominio en el núcleo hijo |

## 5 · Deuda técnica vigente (la que el Propietario debe conocer)

- **Declaradas y vigentes del taller (24 entradas en `debts`, ninguna cerrada por T14):** DEUDA-F21-G1 (el grafo de impacto no cubre deudas/criterios/claves — medido en INV-1 T13), DEUDA-F20-H1 (GSH no cubre ssot_meta), DEUDA-F20-H2 (pared aprueba criteria como dict y la puerta como lista — lo tocamos de empírico), DEUDA-H22 (META-6), DEUDA-SIN-IDENTIDAD-DE-OPERADOR, DEUDA-F22L-TECHO-56K, entre otras.
- **Nuevas de T14:** (1) sin verificación criptográfica de la identidad del evaluador de dominio (techo ADR-050 heredado); (2) M2 sin medición sobre lenguajes compilables; (3) M1 sin adquisición http real (sin red); (4) sin juego de pruebas de M3 por tipo de columna (el bug TEXT de la remediación #342 lo habría cazado); (5) patrones de extracción por lenguaje como deuda data-driven (añadir lenguaje = añadir patrones al descriptor, no código).

## 6 · Lo que NO se hizo (límites del pliego respetados)

- No se modificó el motor (`01_Motor_SSoT/` byte-idéntico, huella `fd746f61…`).
- No se infló el gate: cero checks nuevos; los mecanismos son herramientas de `06_`.
- No se cerraron tareas del Bloque A.
- No se promete cobertura total: la identidad externa del evaluador sigue sin verificación criptográfica (techo ADR-050 declarado en dictamen y hallazgos T.11).
- No se construyó código de producción para el dominio USB: los descriptores y datos inline son material de prueba de mecanismos.

## 7 · Entrega

- `F22QT14_PADRE_TALLER.zip` — el taller con los mecanismos instalados y el dominio USB absorbido (GSH `6cbfa041429ac7bc…`, VERDE 51/51 ×2) + `LLAVE_RESCATE_F22QT14.txt` (clave raíz del padre).
- `F22QT14_HIJO_<dominio>.zip` ×5 — cada hijo con su dominio absorbido y su `LLAVE_HIJO` (clave propia por canal separado).
- `F22QT14_EVIDENCIA.zip` — logs crudos, mini_diag, dictamen, descriptores y scripts reproducibles.
