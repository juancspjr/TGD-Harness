# F22QT12F2_PROMPT_EJECUCION.md · FASE 2 de F22-Q-T12
**Formulación de la indicación del Propietario (2026-11-09) según
P-FORMULA-PROMPT-EJECUCION-001** (prompt estructurado en 6 secciones; origen
F22-Q-T09-I/T10, ref ADR-050). La indicación original: «Procede con FASE 2,
pero con una precondición: antes de construir el scanner y el sugeridor,
ejecuta un mini-diagnóstico de FASE 2 (Parte 0 local) que mida [inventario
MCP real · patrones con semantic_rules · costo de un ciclo de sugerencia ·
negativa de herramienta inexistente]. Ese diagnóstico debe terminar con un
dictamen tuyo antes de que el agente construya nada. Sin dictamen, no hay
FASE 2.»

## Contexto-Rol

Agente ejecutor del taller TGD (taller_v13) bajo separación
proponente/evaluador/ejecutor (ADR-050): el Propietario ordena y evalúa, el
agente formula y ejecuta, el gate del taller juzga. Estado medido al
formular (2026-11-09, esta sesión): GSH `ab341ddd464d702f…`, validate
**VERDE 51/51 ×2** (corridas frescas), cadena de 337 changesets (289
aplicados / 48 abortados), 43 módulos del motor con contrato AST anclado
(tgd_orchestrator.py incluido, hash de contrato `6468baa6426db530…`),
cierre canónico disponible como módulo del core (dogfood practicado en la
FASE 1). La FASE 1 quedó cerrada con estabilidad ×2; esta FASE 2 comienza
sobre VERDE, condición cumplida del dictamen del Paso 0.

## Consulta-Tarea

Ejecutar la FASE 2 (scanner de contexto + sugeridor de patrones, FUERA del
core, en `06_Herramientas_Auditor/` — Opción B vigente) con la precondición
ordenada: un mini-diagnóstico (Parte 0 local) que mida, con datos reales y
no asumidos: (a) inventario de herramientas MCP del entorno actual; (b)
patrones con `semantic_rules` existentes y consultables; (c) costo estimado
de un ciclo de sugerencia (tokens + latencia); (d) comportamiento ante una
propuesta de herramienta inexistente (negativa obligatoria). El diagnóstico
debe terminar con un **dictamen del agente** registrado antes de construir
cualquier cosa: sin dictamen, no hay FASE 2.

Entregables enumerados:
1. Este prompt de ejecución formulado (6 secciones verificables).
2. Mini-diagnóstico con las 4 mediciones + logs crudos + JSON de resultados.
3. Dictamen formal del agente (en la Parte 0 y como hallazgo de sesión).
4. Si el dictamen es favorable: `tgd_scanner_contexto.py` y
   `tgd_sugeridor_patrones.py` en `06_Herramientas_Auditor/`.
5. Pruebas fuertes de ambas herramientas (negativas demostrables).
6. Changeset #338 por la puerta (preflight → amend) anclado a tarea
   F22-Q-T12-F2 completada + cierre con el orquestador (dogfood).
7. ZIP de entrega + informe PDF al Propietario.

## Ordenamiento

Con la ontología del dominio (jerarquía probatoria: medición reproducible >
hallazgo citado > declaración): (1) medir el entorno real ANTES de construir
(las 4 mediciones del mini-diagnóstico); (2) dictamen como gate explícito
con condiciones nombradas; (3) construir fuera del core — el motor queda
intacto en FASE 2 (sin contract_sync: la ley ADR-051 no exige batería para
lo que no toca el motor, y esa ausencia es medible, no asumida); (4) cerrar
por la puerta y con el orquestador (GATE-PLAN + dogfood); (5) verificar con
pruebas fuertes, incluida la negativa obligatoria contra el sugeridor real.

## Especificaciones

Prohibiciones duras de esta fase:
- NO construir scanner ni sugeridor antes de que el dictamen esté emitido y
  registrado (orden explícita del Propietario).
- NO mutar el motor: los 43 contratos deben quedar byte-idénticos tras la
  fase (verificable contra el ancla del manifiesto).
- NO inventar herramientas: cada entrada del registro debe provenir de una
  sonda real ejecutada contra el entorno (CLI --help, ls, DB); lo no
  verificado no se registra.
- NO proponer herramientas fuera del registro: el sugeridor valida cada
  tool_id contra el registro y aborta con error nombrado (fail-closed).
- NO auto-ratificar (INTEGRIDAD-DECISION, check 50): el dictamen del agente
  se registra como hallazgo de auditoría autorizado por la orden del
  Propietario, no como decisión del agente sobre sí mismo.
- NO invocación sin argparse (lección CAL): las herramientas nuevas nacen
  con argumentos obligatorios; sin argumentos solo muestran ayuda.
- NO escribir evidencia después de la firma final del cierre (anti-trampa
  T11-ADV, ya codificada en el orquestador).

## Criterios de Calidad

Negativas demostrables y criterios de aceptación:
- N-F2-1 (la negativa obligatoria): una propuesta que cite una herramienta
  no registrada → el sugeridor ABORTA con error nombrado y exit != 0.
- N-F2-2: una sonda de entorno que falle → la herramienta NO entra al
  registro (el registro contiene solo lo verificado).
- Determinismo: dos corridas del sugeridor sobre el mismo registro y estado
  producen salida idéntica (A==B).
- Motor intacto: hash de los contratos del motor idéntico antes/después de
  la fase (NEW-02 lo verifica en el cierre).
- Cierre conforme: validate VERDE 51/51 ×2 tras la re-publicación +
  estabilidad ×2 post-firma (coreografía del orquestador).
- Este prompt: las 6 secciones presentes y verificables (regex del patrón).
- Mediciones del mini-diagnóstico reproducibles: los scripts quedan
  persistidos y sus logs crudos en evidencia.

## Formato de Respuesta

Entregables tipados de la fase (todos verificados contra su contenido real
antes del reporte final):
- `F22QT12F2_PROMPT_EJECUCION.md` — este documento (markdown, 6 secciones).
- `F22QT12F2_PARTE_0.md` — Parte 0 local con las 4 mediciones y el
  **dictamen** (markdown, en `04_Evidencia_Correcciones/`).
- `f22qt12f2_mini_diag.json` + log crudo de mediciones (JSON + txt).
- `tgd_scanner_contexto.py`, `tgd_sugeridor_patrones.py` (python 3,
  argparse obligatorio, fail-closed) y `registro_herramientas.json`
  (generado por el scanner, regenerable).
- Resultados de pruebas fuertes (JSON) + `FIX_REPORT_F22QT12F2.json`.
- ZIP del taller entregado + informe PDF en `download/`.
- Reporte final al Propietario en la conversación con el veredicto del
  dictamen y la evidencia que lo respalda.
