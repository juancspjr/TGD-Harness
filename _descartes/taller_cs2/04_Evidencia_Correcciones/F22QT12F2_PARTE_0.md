# F22QT12F2_PARTE_0.md · Parte 0 local de F22-Q-T12 · FASE 2 (mini-diagnóstico)
**Precondición ordenada por el Propietario (2026-11-09):** «Antes de construir
el scanner y el sugeridor, ejecuta un mini-diagnóstico de FASE 2 (Parte 0
local) que mida: [inventario MCP real · patrones con semantic_rules · costo de
un ciclo de sugerencia · negativa de herramienta inexistente]. Ese diagnóstico
debe terminar con un dictamen tuyo antes de que el agente construya nada. Sin
dictamen, no hay FASE 2.»

## 1 · Las cuatro mediciones (todas reales, ninguna asumida)

**M1 · Inventario MCP real.** Configs MCP: ninguno (6 ubicaciones estándar
sondeadas: ~/.cursor/mcp.json, ~/.claude.json, ~/.claude/mcp.json,
~/.config/claude/mcp.json, .mcp.json del proyecto — ninguna existe).
Variables de entorno MCP: ninguna. Procesos MCP vivos: 0. **Total: 0
servidores MCP detectables.** Lo que SÍ existe y quedó verificado por sondas
reales (CLI --help, os.listdir, sqlite3 URI ro): **27 entradas** — 8 comandos
del CLI z-ai (chat, vision, tts, asr, image, image-edit, image-search, video,
async-result, function → 10 subcomandos en ayuda, 8 capturados por el patrón
de líneas), 18 skills con SKILL.md, y 1 acceso de solo lectura a tgd_core.db.

**M2 · Patrones con semantic_rules.** El total de patrones hoy es **42** (no
39: esa era la cifra del inventario T07; fases posteriores añadieron
patrones — deriva declarada, las conclusiones no cambian). Con
semantic_rules: **8** (confirmado), todos GOBERNANZA. Medición más fuerte:
los cotejos SQL de las reglas de los 8 patrones se EJECUTARON contra la DB
en modo lectura y **8/8 pasan** — no solo existen: son consultables hoy.

**M3 · Costo de un ciclo de sugerencia** (medido, no estimado de oídas):
- Ciclo por REGLAS (prototipo real: cargar registro + 8 patrones + ejecutar
  cotejos + ordenar): **1.1 ms/ciclo (media de 20 corridas), 0 tokens,
  determinista.**
- Ciclo con LLM (UNA llamada real `z-ai chat` con carga representativa de
  ~873 chars): **945 ms · 327 tokens entrada / 56 salida.** Y el hallazgo
  empírico crítico: la propia respuesta del LLM citó las herramientas
  `["agent-browser", "vision"]` — ids que NO existen en el registro (los
  reales son `skill:agent-browser` y `cli:z-ai:vision`). Referencia difusa
  en un solo disparo, de fabricación propia del modelo.

**M4 · Negativa obligatoria (herramienta inexistente).** Hoy NO existe
guarda alguna en el taller: nada consume propuestas de herramientas (ese es
exactamente el hueco que FASE 2 llena). El prototipo del validador contra
registro rechazó la propuesta con `mcp__buscador__herramienta_inexistente`
(HERRAMIENTA_NO_REGISTRADA, error nombrado) y aceptó la contrapositiva con
3 herramientas reales. El comportamiento exigido está demostrado; falta
instalarlo como componente permanente.

## 2 · DICTAMEN DEL AGENTE (gate de la precondición)

**DICTAMEN: FAVORABLE CONDICIONADO — procedo a construir la FASE 2, bajo
cinco condiciones vinculantes que este dictamen fija como diseño:**

1. **Scanner de registro por sonda, no de catálogo asumido.** El scanner
   registra SOLO lo que una sonda real confirma en el entorno (hoy: 8 CLI +
   18 skills + 1 DB ro; MCP=0 declarado como medición, no como ausencia
   vergonzosa). Un scanner MCP-assumed sobre este entorno habría nacido
   vacío o ficticio; el diseño por sonda es correcto HOY y sigue siendo
   correcto si mañana aparecen servidores MCP (la sonda los encontraría).
2. **Sugeridor determinista por reglas.** Motor de cotejos SQL sobre los 8
   patrones con semantic_rules (8/8 ejecutables, medido): 1.1 ms y 0 tokens
   por ciclo. El valor del sugeridor está en la verificación, no en la
   elocuencia.
3. **Capa LLM difurada (deuda declarada, no defecto).** El costo medido
   (945 ms + 327/56 tokens POR CICLO) y la referencia difusa observada en
   la llamada real (ids fuera de registro en disparo único) hacen que la
   capa LLM NO entre en esta fase. Si una fase posterior la integra, DEBE
   pasar por el mismo validador fail-closed contra el registro — la
   condición 4 es innegociable.
4. **Validador contra registro como componente obligatorio.** La negativa
   N-F2-1 (herramienta no registrada → ABORT con error nombrado y exit != 0)
   es ley interna del sugeridor, no una opción de configuración.
5. **Herramientas fuera del core, motor byte-idéntico.** Opción B vigente:
   scanner y sugeridor viven en 06_Herramientas_Auditor/. Ninguno de los 43
   contratos del motor se toca (huella base del motor medida:
   8b5e11a017b17be2…, se re-verifica al cierre). Sin contract_sync ni
   battery_proof porque la ley ADR-051 gobierna mutaciones de motor y esta
   fase no muta ninguno — ausencia MEDIDA por huella, no asumida.

## 3 · Riesgos residuales declarados (T.11/T.12)

- **Perímetro de ancla no cubre las herramientas** (T.11): NEW-02 ancla
  04_Evidencia_Correcciones, el pliego y los contratos del motor;
  06_Herramientas_Auditor queda FUERA del perímetro (precedente medido:
  validar_json_v2.py vive ahí desde el changeset 162 sin ancla). Un drift
  de las herramientas de auditor sería invisible al manifiesto. Deuda
  declarada; su remediación (extender el ancla a 06_) es decisión de una
  fase posterior, no de esta.
- **Cobertura del sugeridor = 8/42** (T.11): solo los patrones con reglas
  son sugeribles; los otros 34 no tienen cotejo ejecutable. El sugeridor
  declara su alcance, no lo disimula.
- **MCP=0 hoy** (T.12): las capacidades MCP del diseño no son testeables in
  vivo en este entorno; la negativa se demostró por prototipo. Si el
  entorno cambia, la sonda del scanner lo medirá.
- La identidad externa del evaluador distinto sigue sin verificación
  criptográfica (techo permanente del diseño, ADR-050).

## 4 · Qué cambiaría la conclusión del dictamen

- Si M2 hubiera dado 0 patrones consultables, el sugeridor no tendría
  sustrato: dictamen DESFAVORABLE con rediseño (primero enriquecer reglas).
- Si M4 hubiera mostrado que el motor ya consume propuestas de
  herramientas, FASE 2 sería una remediación de una guarda existente, no
  una construcción nueva — el alcance cambiaría.
- Si M3-a hubiera costado >1 s (reglas caras), el ciclo por reglas perdería
  su ventaja y habría que repensar el motor de sugerencia.
Ninguna de las tres se dio: las mediciones sostienen el FAVORABLE
CONDICIONADO.
