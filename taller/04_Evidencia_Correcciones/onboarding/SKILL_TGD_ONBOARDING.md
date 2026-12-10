# SKILL · Onboarding del Núcleo TGD Evolutivo (TGD_Core_Evolution)

Instrucciones para el agente LLM (o el ingeniero) que instala este núcleo en un
proyecto nuevo. Léelas completas antes de tocar nada: el núcleo es fail-closed
y rehusa antes que mentir.

## Qué es esto

Un núcleo de gobernanza "Trust-then-Verify" con **memoria evolutiva**: motor
completo (validador de 34 verificaciones, puerta de enmiendas, generación de
vistas, manifiesto firmado, batería adversarial), **bóveda de patrones**
(`TGD_Pattern_Vault.json`: la experiencia condensada de los proyectos
anteriores en JSON puro, sin un solo dato de dominio), **herramientas de
memoria** (`tgd_memory.py`, `tgd_memory_compiler.py`, `tgd_evolve.py`) y base
de datos vacía con clave raíz nueva (aleatoria, exclusiva de este núcleo).

Qué NO incluye: los datos del proyecto anterior (nombres, decisiones, nodos,
claves) ni sus herramientas de siembra (`tgd_init.py` NO EXISTE aquí y no
debes buscar equivalentes: la única puerta de siembra legítima es el Paso 2 y
el Paso 2½). La bóveda viaja con SABIDURÍA (antipatrón → solución), no con
datos: cada patrón es JSON con claves cerradas y origen verificable. Tampoco
incluye caché de consultas: las cachés C1/C2/C3 (ADR-007) son almacenes del
MODELO del taller, no del motor — el Buscador reprocesa la bóveda en cada
consulta por diseño (determinismo y simplicidad, ADR-014 ⑤f).

**Regla de oro de la memoria:** la memoria consulta, nunca ejecuta. Sugiere
macro-acciones; jamás muta estado por su cuenta, jamás participa del
veredicto. Ningún patrón puede amnistiar un check: si un check da ROJO, se
corrige el defecto, no se consulta la memoria para justificarlo.

## Paso 0 · Requisitos

- Python 3.10+ (solo stdlib: sqlite3, hashlib, hmac, json). Sin dependencias.
- La clave raíz NUEVA se entrega en `TGD_Core_Clean.zip.key` (canal separado;
  NO viaja en el zip). Expórtala: `export TGD_CLAVE_RAIZ="$(cat
  TGD_Core_Clean.zip.key)"`. Es la raíz de firma de TODO. Si la pierdes no
  podrás re-firmar nada. El código NO contiene la clave (v17, ADR-022): sin
  `TGD_CLAVE_RAIZ` el motor no arranca (fail-closed).

## Paso 1 · Instalar y constatar el estado de origen

```bash
unzip TGD_Core_Clean.zip -d <tu_proyecto>/
cd <tu_proyecto>/TGD_Core_Clean
python3 01_Motor_SSoT/tgd_validate.py
```

Esperado: VEREDICTO ROJO global (sin datos), con `[VERDE] NEW-01`,
`[VERDE] NEW-02`, `[VERDE] NEW-03` (raíz de confianza) y ROJO en los checks
de datos hasta tu onboarding. Si NEW-01/02/03 da ROJO, el núcleo llegó
mutado: no lo uses. Verifica además por un canal separado el
`NUCLEO_ORIGEN_SHA256` que te dio quien te entregó el zip
(`sha256sum TGD_Core_Evolution.zip`): sin ese cotejo externo, todo lo demás
es re-firmable (⑤b).

## Paso 2 · Sembrar TUS datos (solo transacciones atómicas)

NUNCA escribas en la base sin sesión del motor (el guard total aborta
cualquier SQL ajeno, NEW-01). La cara pública del taller tiene DOS carriles
(enmienda ADR-010 de fase 11): el **carril A** escribe el SSoT con una
changespec por `tgd_preflight.py → tgd_amend.py`; el **carril B** usa
herramientas externas por el Bóker de Permisos `tgd_broker.py` (ver el
apartado «Herramientas externas» al final de esta Skill). Este paso es del
carril A: una changespec de **operaciones nombradas** (registro cerrado — el
siguiente ejemplo es EJECUTABLE: cópialo tal cual y adapta los valores):

```json
{
  "spec_version": "1.0",
  "expect_hash": "<GLOBAL_STATE_HASH impreso por el Paso 1>",
  "motivo": "fundación de <tu_proyecto>: decisiones, procesos y almacenes",
  "operations": [
    {"op": "decision_upsert", "id": "ADR-100", "domain": "arquitectura",
     "title": "Registro canónico del proyecto", "estado": "accepted",
     "decision_txt": "La fuente única de verdad de <tu_proyecto> es relacional…"},
    {"op": "process_insert", "id": "GOB1", "level": 1, "name": "Gobierno documental",
     "description": "Escribe y mantiene el registro canónico"},
    {"op": "store_insert", "id": "REG1", "name": "Registro canónico",
     "writer": "GOB1", "description": "Almacén de documentos gobernados"},
    {"op": "flow_add", "nivel": 1, "etiqueta": "documentos gobernados",
     "composicion": "documento", "origen": "GOB1", "destino": "REG1"},
    {"op": "dependency_add", "edges": [
      {"origen": "REG1", "destino": "ADR-100", "tipo_arista": "deriva"}]}
  ]
}
```

```bash
python3 01_Motor_SSoT/tgd_preflight.py fundacion.json   # carril A: pared pedagógica (fase 11)
python3 01_Motor_SSoT/tgd_amend.py fundacion.json       # puerta interna (intacta)
```

El **preflight** valida el sobre y las operaciones ANTES de tocar la puerta,
rechaza con código estable (`PREFLIGHT_*`) devolviendo el formato esperado y
un ejemplo mínimo, y persiste CADA rechazo en el Dataset de Intentos
Peligrosos (`04_Evidencia_Correcciones/preflight_rejected.jsonl` + tabla
espejo `preflight_rejects`: cero pérdida de datos de comportamiento). Exit 0
APROBADO (con avisos) · 1 RECHAZADO · 2 ERROR_PREFLIGHT. Llamar directo a
`tgd_amend.py` sigue siendo SEGURO (todas sus guardias siguen ahí) pero deja
de ser el camino documentado: pierdes la pedagogía y el dataset, no la
seguridad.

Operaciones válidas (registro cerrado; una desconocida aborta TODO):
`decision_upsert · criteria_insert · process_insert · process_amend ·
store_insert · store_amend · element_insert · store_record_upsert ·
literal_insert · flow_add · flow_set · flow_route_add · label_deprecate ·
dependency_add · dependency_deprecate · contract_sync ·
store_writer_declare · entity_upsert · debt_insert · debt_update ·
meta_set · bindings_upsert · pattern_upsert`.

## Paso 2½ · Sembrar TU dominio (los nombres, no las reglas)

El validador no conoce TU proyecto: cada check de dominio lee de la tabla
`domain_bindings` QUÉ nodos cumplen cada rol (el invariante vive en el
código; el nombre vive en la base). Sembrar TU configuración es una
changespec con `bindings_upsert` — las claves requeridas cubren los 16
checks de dominio (la lista completa con tipo y significado vive en
`tgd_common.BINDINGS_REQUERIDOS`):

```json
{"op": "bindings_upsert", "bindings": [
  {"clave": "almacen_registro_canonico", "valor": "REG1", "tipo_valor": "almacen",
   "descripcion": "Registro canónico documental", "ref_decision": "ADR-100"},
  {"clave": "proceso_escritor_unico", "valor": "GOB1", "tipo_valor": "proceso",
   "descripcion": "Escritor único del registro canónico", "ref_decision": "ADR-100"}
]}
```

Sin este paso el veredicto se queda en ROJO `DOMINIO_SIN_ANCLAR` (NEW-04,
fail-closed): cada valor debe existir en SU tabla (proceso→processes,
almacen→stores, decision→decisions, criterio→criteria, entidad→entities,
elemento→elements, registro→store_records) y cada `ref_decision` debe ser
una decisión accepted.

## Paso 2¾ · Sembrar TU memoria (la herencia)

**Prerrequisito (A9-D02, fase 9): antes de sembrar crea TU decisión accepted
que autoriza heredar la memoria** (p. ej. `ADR-MEM-107` «Adopción de la
memoria evolutiva heredada») y siémbra con `--semilla --autoriza <tu-ADR>`.
El default `ADR-018` solo aplica si numeraste tu decisión igual; sin una
decisión accepted local, la puerta rehusa con `SIEMBRA_RECHAZADA`
(fail-closed: es la regla PATTERN_ORIGEN_GOBERNADO aplicada a la herencia —
la memoria del núcleo nace autorizada por TU Nivel 1, no por defecto).

```bash
python3 01_Motor_SSoT/tgd_memory.py --semilla --autoriza <tu-ADR>
```

Siembra en `system_patterns` los patrones de la bóveda heredada (vía puerta
de enmienda, validados) y ancla en `ssot_meta`:
`MEMORIA_GENERACION` (= generación de la bóveda + 1) y
`MEMORIA_ORIGEN_SHA256` (hash de la bóveda que heredaste — la cadena de
procedencia del conocimiento, generación por generación). Tras la siembra,
NEW-05 (MEMORIA_ANCLADA) se vuelve sustantivo: sin memoria estructuralmente
válida, el veredicto es ROJO.

## Paso 2⅞ · La regla de oro del `expect_hash`

El `expect_hash` de tu spec es el hash del **PADRE PUBLICADO** — el
`state_hash_after` del último changeset APLICADO —, que NORMALMENTE coincide
con el `GLOBAL_STATE_HASH` que imprime el validador. **EXCEPCIÓN:** tras un
abort con telemetría confirmada, o tras un commit que cerró filas de
telemetría, el validador imprime el dump recalculado (más adelantado) y la
puerta exige el padre. Si obtienes `STATE_OUTDATED` dos veces seguidas, lee
el hash del mensaje de error de la puerta («el estado actual es …») o
consulta:

```sql
SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1
```

## Paso 2¾½ · Constatar la idempotencia y conocer la telemetría (Fase 8)

```bash
python3 01_Motor_SSoT/tgd_memory.py --semilla    # OTRA VEZ
```

Esperado: `{"modo":"semilla","estado":"YA_SEMBRADA","patrones_activos":N,
"memoria_generacion":"G",…}` con **exit 0** — la re-siembra es IDEMPOTENTE
(reintentos de onboarding, cortes de luz a mitad del Paso 2¾: puedes repetir
el paso sin miedo). Antes de la Fase 8 esta rama crasheaba con un traceback
(defecto A8-D1 del Auditor 8); hoy responde JSON puro.

La memoria de este núcleo es **instrumentada** (ADR-019): cada patrón que
consultas puede dejar UNA fila de telemetría por (patrón, changeset), con el
veredicto que el JUEZ pone al cerrar tu changeset (COMMIT_VERDE / ABORT_ROJO
/ ABORT_ESTADO) — nunca tú. Para registrar la consulta de una spec REAL:

```bash
python3 01_Motor_SSoT/tgd_memory.py --pre cambio.json --confirmar-consulta
```

El flag NO escribe nada por sí solo: delega a la puerta de enmienda
(`tgd_amend.py`, op `pattern_usage_log`) la fila PENDING del changeset que
aplicarás después. Solo cuentan los avisos dentro del tope (un dump amplio
NO es telemetría: ADR-019 §4). Sin el flag, el comportamiento es el de
siempre. RI-8 sigue intacta: la memoria consulta, nunca ejecuta; jamás
participa del veredicto ni puede amnistiar un check.

## Paso 3 · Publicar vistas y manifiesto (protocolo atómico, UNA corrida)

```bash
python3 01_Motor_SSoT/tgd_generate_views.py   # registra las publicaciones y LUEGO renderiza
python3 01_Motor_SSoT/tgd_manifest.py         # firma el manifiesto del estado actual
```

La publicación es ATÓMICA y funciona en UNA corrida desde el primer ciclo:
`tgd_generate_views` registra primero las publicaciones en la tabla `views`
y renderiza después, de modo que los contadores de `TGD_07` nacen ya vivos
(la puerta del manifiesto rehusa `STALE_PUBLICATION` si el disco no es la
regeneración exacta del estado actual).

## Paso 4 · Validar y entregar

```bash
python3 01_Motor_SSoT/tgd_validate.py                   → VERDE 34/34
python3 01_Motor_SSoT/tgd_dict_check.py                 → VERDE
python3 01_Motor_SSoT/tgd_contract_scan.py --verificar  → VERDE, 0 drifts
python3 01_Motor_SSoT/tgd_package.py --solo-pruebas     → batería adversarial (cifra dinámica)
```

Cuando entregues el paquete a un tercero, dale además por un CANAL SEPARADO
los CUATRO valores externos: `GLOBAL_STATE_HASH`, el digest de la firma del
`STATE_MANIFEST.json`, el sha256 del zip y el **sha256 de la bóveda**
(`sha256sum TGD_Pattern_Vault.json`). Sin el canal separado, todo lo anterior
es re-firmable por quien tenga el motor (límite ⑤b).

## Paso 4½ · El expediente de TU proyecto (documentación automática, heredada)

El núcleo nace (desde v11.1) con la capacidad que el proyecto demostrador
comercial descubrió operando un dominio real: la documentación de proyecto
se GENERA desde el SSoT, no se escribe a mano. Dile qué decisión gobierna tu
dominio y el motor descubre todo lo demás (procesos autorizados, almacenes,
flujos, registros, diarios, changesets) leyendo la base:

```bash
python3 01_Motor_SSoT/tgd_generate_project_docs.py \
        --decision <ID_DE_TU_DECISION> \
        [--slug NOMBRE] [--specs DIR_DE_TUS_SPECS] [--evidencia DIR_DE_TUS_LOGS]
```

Publica `05_Documentacion_Proyecto/PROYECTO_<slug>.md` (el expediente:
decisión, criterios, mapa del dominio, mayor del almacén de movimientos con
aritmética recalculada, bitácora desde los diarios) y `VERIFICACION_<slug>.md`
(la guía: comandos de levantamiento y consultas SQL con el conteo exacto de
filas que cada una debe devolver). El generador es AGNÓSTICO: cero código de
dominio — funciona para cualquier decisión sembrada en tu base, y comprueba
su propio determinismo (render doble, byte a byte) antes de publicar. Si la
base no lo dice, el expediente no lo afirma.

## El Modo Build: el Buscador (pull, no push)

La memoria es un **Buscador bajo demanda**: el agente pregunta, no se le
inyecta. **No existe modo `--push` ni inyección automática** de patrones en el
contexto del agente — ningún patrón entra en tu ventana de contexto a menos
que lo pidas explícitamente.

**REGLA DE CONSULTA OBLIGATORIA (disciplinar, no mecánica):** antes de aplicar
CUALQUIER changespec, el agente DEBE consultar el buscador:

```bash
python3 01_Motor_SSoT/tgd_memory.py --pre cambio.json
```

Devuelve en JSON puro los **3-5 patrones más relevantes** para esa spec,
rankeados por `confianza × frecuencia` (si casan menos, devuelve menos; los
descartados se cuentan en `descartados`). El agente los lee y decide. Si NO lo
hace, **el motor no lo bloquea** (la memoria no ejecuta, no participa del
veredicto ni del gate) — pero el agente **pierde la ventaja de la experiencia
heredada** y repite errores que proyectos anteriores ya pagaron. El coste de
saltarse la consulta lo paga quien la salta, no el sistema.

- **Antes de actuar** (por cada changespec): `--pre` como arriba. La frase
  "he detectado que…" la compones TÚ a partir del JSON; la memoria nunca emite
  lenguaje.
- **Al fallar** (aborto o check ROJO):
  `python3 01_Motor_SSoT/tgd_memory.py --explica E-FK` — devuelve los
  patrones cuya macro-acción aplica, con sus verificaciones. Corrige el
  defecto; la memoria no amnistía nada (RI-8).
- **Al aprender** (patrón nuevo de TU proyecto): grábalo con
  `pattern_upsert` en una changespec (esquema JSON validado, taxonomía
  cerrada de 7 categorías, `ref_decision` obligatoria). Sin prosa, sin ids
  de TU dominio en el campo origen.
- **Al legar** (fin del proyecto):
  `python3 01_Motor_SSoT/tgd_evolve.py` — compila la bóveda v2 (heredados +
  propios, generación +1 anclada por hash), vacía los datos y produce TU
  `TGD_Core_Evolution.zip`: el siguiente proyecto nace sabiendo más.

## Herramientas externas: declaración y uso vía bóker (carril B, fase 11)

Fuera del carril de specs, un agente puede tener razones legítimas para
ejecutar un comando, un script o un MCP (regenerar una vista, correr el
validador, operar un grafo declarado). Ese uso NO se prohíbe: se Gobierna con
el **Bóker de Permisos Zero Trust** (`tgd_broker.py`, enmienda ADR-010 de
fase 11). Nada está permitido por defecto; todo está permitido si está
declarado ante el gate y autorizado por decisión accepted.

1. **Declarar** (una sola vez, POR LA PUERTA): una changespec con
   `capability_declare` (autoriza: TU decisión accepted) + `store_insert`
   del almacén `cap:<archivo>` + `store_record_upsert` de su contrato
   operativo (comandos permitidos, recursos, `destructivo`,
   `reconstruccion`, `entorno`). El asistente
   `python3 01_Motor_SSoT/tgd_broker.py declarar --herramienta <archivo>`
   imprime la spec lista para editar y aplicar por `tgd_amend.py`: el bóker
   JAMÁS escribe permisos (los consulta del SSoT).
2. **Usar**: `tgd_broker.py solicitar --herramienta <archivo> --comando "<cmd>"`
   coteja declaración → autorización viva → contrato → rutas excluidas →
   recuperación si es destructivo, y emite un **token temporal de ejecución**
   (TTL 60 s, monouso, acotado a comando y agente);
   `tgd_broker.py ejecutar --token <tok> --comando "<cmd>"` corre UNA vez en
   el entorno declarado (copia del árbol; red solo si el contrato la declara).
3. **Invariable**: `tgd_core.db` productiva, el motor y el material
   criptográfico son `BROKER_RUTA_EXCLUIDA` SIEMPRE — quien necesita escribir
   el SSoT usa su changespec por el carril A, como todos. Un comando
   destructivo solo pasa con `destructivo: true` declarado + `reconstruccion`
   verificada (snapshot ANTES de ejecutar, registrado); si falta:
   `BROKER_DESTRUCTIVO_SIN_RECUPERACION`. Todo bloqueo Y toda ejecución
   aprobada dejan fila en el dataset (`broker_events` + jsonl): la auditoría
   de quién ejecutó qué y cuándo es una query.

## Reglas innegociables

1. **Gate de absorción (ADR-011/ADR-013):** antes de absorber CUALQUIER
   herramienta externa (MCP, plugin, skill del entorno) declárala con
   `capability_declare` en una changespec (tabla `contracts` con
   `generador='capability_declare'` y `refs_nivel1` citando la decisión
   accepted que la naturaliza tras probación en sandbox). Sin autorización
   declarada, el cotejo de contratos la reporta (ABSORPTION_GATE_BYPASS).
2. **Transacciones atómicas:** escribir fuera de sesión del motor aborta en
   la base; una sesión colgante (TX_OWNER ≠ '') bloquea la publicación.
3. **Fail-closed:** un ROJO se corrige arreglando datos o código, NUNCA
   editando el diario del juez, la tabla views, el manifiesto o la bóveda —
   todos están anclados por firma y la reescritura sin re-firmar es ROJO.
4. **Sin números a mano:** cada cifra que declares se recalcula desde la
   base; declararla es un defecto (ADR-002).
5. **El validador no se edita para pasar:** si un check te molesta, el camino
   es una enmienda documentada con changeset, no un parche al check.
6. **La memoria no ejecuta:** si un patrón te sugiere algo que "resuelve" un
   check, es una amnistía encubierta — no lo apliques y repórtalo (RI-8).
