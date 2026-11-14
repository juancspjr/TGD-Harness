# F22QT12F3_PARTE_0.md · Parte 0 local de F22-Q-T12 · FASE 3
**Indicación del Propietario (2026-11-09):** proceder con la FASE 3 (Triggers
Adversariales Automáticos) con tres exigencias heredadas del aprendizaje de
la FASE 2: (1) medir y declarar el costo real (tokens/latencia) de disparar
las baterías ante TRG-01 (mutación de motor), TRG-02 (gate ROJO), TRG-03
(fallo 3x del agente) y TRG-04 (herramienta nueva declarada); (2) mecanismo
anti-cascada: el journal debe registrar que un trigger ya se disparó para un
changeset específico, evitando bucles infinitos de re-evaluación; (3) nivel
de exigencia: si la medición demuestra que un trigger es demasiado costoso
para su beneficio, el dictamen podrá condicionarlo o degradarlo a «Nivel 2
(memoria)» en lugar de forzar una automatización que rompa la economía del
sistema. Veredicto FASE 2 recibido: APROBADO SIN RESERVAS.

## 1 · Las cuatro mediciones (todas reales, corridas sobre el taller)

**M1 · Costo de disparo de las baterías** (corridas reales, tokens = 0 en
todas por ser locales): runner tgd_battery.py (familias P01–P27): **39 ms,
silencioso** (no escribe evidencia — medido: sin archivos nuevos tras su
corrida). Batería f15 (P28, 4 pruebas sobre copias desechables): **733 ms**.
Batería f16 (P29–P32, 4 pruebas): **5111 ms** y **escribe
p29_f16_bateria.log en la carpeta de evidencia anclada** — ese es el costo
que casi nadie mide: el **costo de estado**. Tras el disparo el gate quedó
**ROJO 50/51 (NEW-02 EVIDENCIA_ANCLA_ROTA)**: cada disparo de f16 fuera de
ciclo exige una re-publicación del manifiesto (validate: 287 ms por corrida;
el ciclo completo de cierre, decenas de segundos). Suite completa:
**5.9 s + 1 log no anclado + 1 ROJO**.

**M2 · Conteo real de pruebas adversariales:** el «105 triggers» declarado
en la Parte 0 de T12 **no tiene fuente medible**. Conteo autorreal (del
propio runner importado + JSON de f15/f16): **95 + 4 + 4 = 103**. Deriva
declarada — exactamente como el «39» que resultó ser 42 en la FASE 2.
Ninguna conclusión cambia: el orden de magnitud y la economía son las mismas.

**M3 · Costo de los cotejos de los 4 triggers** (read-only contra la DB):
TRG-01 (verificación de cobertura de la ley ADR-051 con el criterio EXACTO
del check 51 del motor: specs post-#319 con impacto sobre módulos
contratados): **1.6 ms — 2/2 mutaciones cubiertas** (#322 y #337, con
battery_proof + log anclado + [CONFORME]). TRG-02 (detección de ROJO):
**287 ms** (una corrida de validate; o parse del estado ya conocido).
TRG-03 (rachas de abortos consecutivos por agente real): **0.3 ms — hoy
NINGUNA racha ≥3**; 320 changesets con agente NULL (legacy de la historia
pre-rol, excluido y declarado). TRG-04 (herramientas nuevas): **0.1 ms — 2
eventos EMITIDO históricos en el broker, registro FASE 2 con 29 entradas**.

**M4 · Anti-cascada (estado actual):** **no existe journal de disparos**:
nada en el taller registra que un trigger ya se disparó para un changeset —
el hueco que esta fase llena. Y la cascada no es teórica, quedó **demostrada
in vivo**: disparar la batería sobre el taller real escribe evidencia no
anclada → ROJO; un mecanismo que re-dispare ante ROJO entraría en bucle
porque cada disparo genera MÁS ROJO (el disparo es causa del defecto que lo
motivaría).

## 2 · DICTAMEN DEL AGENTE

**DICTAMEN: FAVORABLE CONDICIONADO — construyo el motor de triggers con
journal anti-cascada, bajo cinco condiciones vinculantes:**

1. **c.1 · TRG-01 permanece Nivel 1, pero ya está codificado como ley.** La
   mutación de motor YA dispara batería automáticamente desde ADR-051
   (check 51 + battery_proof ligado al changeset, corrida ANTES del commit):
   2 mutaciones reales en 338 changesets, 2/2 cubiertas. El motor de FASE 3
   **no re-dispara la batería: VERIFICA la cobertura** con el criterio
   exacto del motor (1.6 ms). Automatizar más aquí sería duplicar la puerta.
2. **c.2 · TRG-02 degradado a Nivel 2 (memoria).** Disparar baterías ante
   ROJO rompe la economía y **causa** cascada: cada disparo escribe
   evidencia no anclada → más ROJO (medido in vivo en M1/M4); y el ROJO
   transitorio (manifiesto añejo) se resuelve con la re-publicación que ya
   corre en cada cierre. El motor registra el ROJO en el journal y notifica;
   no dispara nada.
3. **c.3 · TRG-03 Nivel 2 (memoria).** Racha ≥3 abortos consecutivos por
   agente REAL (NULL legacy excluido, declarado): cotejo de 0.3 ms, hoy
   ninguna. Sin batería: una falla de agente no es un ataque al motor y las
   103 pruebas no prueban nada sobre ella — dispararlas sería teatro, no
   verificación.
4. **c.4 · TRG-04 Nivel 2 (memoria).** Vigilancia read-only (0.1 ms) de
   broker_events EMITIDO + registro de herramientas. La cobertura del motor
   ante herramientas nuevas ya la garantiza TRG-01 en el siguiente
   contract_sync.
5. **c.5 · Anti-cascada como ley del journal.** Clave (trigger,
   changeset_id): un trigger evaluado para un changeset **jamás se
   re-evalúa** para ese changeset. Journal determinista (sin timestamps,
   orden fijo) fuera del core (06_Herramientas_Auditor, Opción B); deuda
   T.11 declarada: vive fuera del perímetro de ancla de NEW-02, como
   validar_json_v2.py y las herramientas de FASE 2.

**La economía que sostiene el dictamen** (medida, no estimada): full-auto —
disparar la suite en cada changeset aplicado — costaría 290 × 5.9 s ≈ 29
minutos de CPU y 290 logs no anclados → 290 ciclos de re-publicación, para
capturar 2 mutaciones reales (0.7% de los changesets) **ya cubiertas por la
ley vigente**: 99.3% de desperdicio. El diseño aprobado: 1 trigger en
Nivel 1 (verificación de 1.6 ms; la batería la dispara la puerta, no el
motor de triggers) + 3 triggers en Nivel 2 (memoria, 0.1–0.3 ms cada uno).
Costo marginal por ciclo de evaluación: ~2 ms + 287 ms si toca leer el
gate. Tokens: 0 en todo el diseño — ninguna decisión de FASE 3 consume
LLM.

## 3 · Riesgos residuales declarados (T.11/T.12)

- El journal vive fuera del perímetro de ancla (T.11): un drift del journal
  sería invisible al manifiesto. Mitigación parcial: es determinista y
  regenerable por auditoría; remediación estructural = extender NEW-02 a
  06_ (decisión de fase posterior).
- TRG-03 con agente NULL legacy: 320 changesets sin agente_id no participan
  del conteo de rachas (declarado); si la historia se re-normalizara, el
  cotejo los incluiría.
- La medición de costo de f16 se tomó con el taller en estado post-#338; el
  costo escala con el tamaño del paquete (las pruebas atacan copias) —
  declarado como tendencia, no constante.
- La identidad externa del evaluador distinto sigue sin verificación
  criptográfica (techo permanente, ADR-050).
- Qué cambiaría la conclusión: si la suite costara <100 ms y no escribiera
  evidencia, full-auto sería defendible (no es el caso: 5.9 s + ROJO); si
  existiera journal previo, esta fase sería remediación y no construcción
  (no existe); si las mutaciones fueran >10% de los changesets, la economía
  de full-auto mejoraría (son 0.7%).

## 4 · Condiciones de ejecución (las negativas demostrables de la fase)

- N-F3-1 (anti-cascada): re-evaluar con el mismo changeset → 0 entradas
  nuevas, journal byte-idéntico, sin re-disparo (aunque la condición siga
  cierta).
- N-F3-2 (negativa TRG-01): una mutación sin proof/log (copia con el log
  borrado) → el cotejo reporta el gap con error nombrado y exit != 0.
- El motor de triggers jamás invoca baterías por sí mismo (c.1/c.2/c.3/c.4);
  la salida del engine lo declara en cada evaluación.
- Motor intacto: huella de los 43 contratos byte-idéntica antes/después.
