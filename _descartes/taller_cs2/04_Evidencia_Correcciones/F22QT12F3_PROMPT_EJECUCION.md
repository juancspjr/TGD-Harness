# F22QT12F3_PROMPT_EJECUCION.md · FASE 3 de F22-Q-T12
**Formulación de la indicación del Propietario (2026-11-09) según
P-FORMULA-PROMPT-EJECUCION-001** (prompt estructurado en 6 secciones; origen
F22-Q-T09-I/T10, ref ADR-050; disparador: fase de ejecución con mutación —
esta fase aplica el changeset #339 al taller real). La indicación original:
«Procede con FASE 3 (Triggers Adversariales Automáticos)… deberá medir y
declarar el costo (tokens/latencia) de disparar las baterías ante TRG-01
(mutación de motor), TRG-02 (gate ROJO), TRG-03 (fallo 3x del agente), TRG-04
(herramienta nueva declarada). El journal deberá registrar que un trigger ya
se disparó para un changeset específico, evitando bucles infinitos de
re-evaluación. Si la medición demuestra que un trigger es demasiado costoso
para su beneficio, el dictamen podrá condicionarlo o degradarlo a Nivel 2
(memoria). Veredicto FASE 2: APROBADO SIN RESERVAS.»

## Contexto-Rol

Agente ejecutor del taller TGD (taller_v13) bajo separación
proponente/evaluador/ejecutor (ADR-050). Estado medido al formular
(2026-11-09, esta sesión): FASE 2 cerrada y APROBADA SIN RESERVAS; GSH
`9603944909aa825e…` con 338 eslabones (290 aplicados / 48 abortados); el
gate estaba VERDE 51/51 ×2 al abrir la fase y pasó a ROJO 50/51 (NEW-02)
**como medición**: disparar f16 escribe evidencia no anclada — costo de
estado registrado en el mini-diagnóstico, a re-anclar en el cierre de esta
fase. 43 módulos del motor con contrato; scanner y sugeridor de FASE 2
instalados en 06_Herramientas_Auditor (fuera del core, Opción B).

## Consulta-Tarea

Ejecutar la FASE 3 con su precondición heredada: mini-diagnóstico (Parte 0
local) con mediciones reales de costo de disparo ante los 4 triggers +
conteo verificado de pruebas adversariales + estado del journal, terminando
en dictamen del agente ANTES de construir. Entregables enumerados:
1. Este prompt de ejecución formulado (6 secciones verificables).
2. Mini-diagnóstico con las 4 mediciones + logs crudos + JSON de resultados.
3. Dictamen formal con las degradaciones a Nivel 2 justificadas por economía
   medida.
4. `tgd_trigger_engine.py` en 06_Herramientas_Auditor con journal
   anti-cascada por (trigger, changeset).
5. Pruebas fuertes con negativas demostrables (re-evaluación imposible; gap
   de proof detectado).
6. Changeset #339 por la puerta (preflight → amend) anclado a tarea
   F22-Q-T12-F3 completada + cierre con el orquestador (dogfood), que
   re-ancla la evidencia de la fase y devuelve el gate a VERDE ×2 +
   estabilidad ×2.
7. ZIP de entrega + informe PDF al Propietario.

## Ordenamiento

Con la ontología del dominio (jerarquía probatoria: medición reproducible >
hallazgo citado > declaración): (1) medir el costo real de disparo ANTES de
construir; (2) dictamen como gate explícito con condiciones nombradas y
degradaciones justificadas por economía medida; (3) usar el criterio EXACTO
del motor (check 51) para TRG-01 en vez de inventar un criterio paralelo;
(4) construir fuera del core, motor byte-idéntico; (5) cerrar por la puerta
y con el orquestador; (6) verificar con negativas demostrables, incluida la
imposibilidad de re-evaluación y de cascada.

## Especificaciones

Prohibiciones duras de esta fase:
- NO construir el motor de triggers antes de que el dictamen esté emitido y
  registrado (precondición heredada de la FASE 2, orden del Propietario).
- NO mutar el motor: los 43 contratos deben quedar byte-idénticos (huella
  antes/después); sin contract_sync ni battery_proof por ley ADR-051 no
  aplicable (task_upsert puro, ausencia medida).
- El motor de triggers JAMÁS dispara baterías por sí mismo (condiciones
  c.1–c.4 del dictamen): la batería la dispara la puerta vía battery_proof;
  disparar ante ROJO está prohibido por causar cascada (medido in vivo).
- NO re-evaluar un trigger para un changeset ya registrado en el journal
  (anti-cascada, ley c.5): la re-evaluación debe ser imposible, no improbable.
- NO timestamps ni aleatoriedad en el journal: determinismo byte-idéntico
  (mismo estado → mismo journal).
- NO invocación sin argparse (lección CAL): sin argumentos solo ayuda.
- NO escribir evidencia después de la firma final del cierre (anti-trampa
  T11-ADV, ya codificada en el orquestador).

## Criterios de Calidad

Negativas demostrables y criterios de aceptación:
- N-F3-1 (anti-cascada): segunda evaluación con el mismo changeset → 0
  entradas nuevas, journal byte-idéntico, reporte de omitidos; la condición
  de TRG-02 puede seguir cierta y NO por eso se re-evalúa.
- N-F3-2 (negativa TRG-01): copia del taller con un log de proof borrado →
  el cotejo reporta el gap con error nombrado y exit != 0 (fail-closed).
- Cobertura TRG-01 = 2/2 mutaciones post-#319 con proof + log + [CONFORME]
  (criterio del motor, medido 1.6 ms).
- Motor intacto: huella de los 43 contratos idéntica antes/después.
- Cierre conforme: VERDE 51/51 ×2 tras la re-publicación + estabilidad ×2
  post-firma; la re-publicación re-ancla el log del disparo de medición y
  toda la evidencia de la fase.
- Este prompt: las 6 secciones presentes y verificables (regex del patrón).
- Mediciones reproducibles: scripts persistidos, logs crudos en evidencia.

## Formato de Respuesta

Entregables tipados de la fase (verificados contra su contenido real antes
del reporte final):
- `F22QT12F3_PROMPT_EJECUCION.md` — este documento (markdown, 6 secciones).
- `F22QT12F3_PARTE_0.md` — Parte 0 local con las 4 mediciones y el dictamen
  (markdown, en `04_Evidencia_Correcciones/`).
- `f22qt12f3_mini_diag.json` + `LOG_MINIDIAG_T12F3.txt` (JSON + txt crudos).
- `tgd_trigger_engine.py` y `trigger_journal.json` (python 3 + JSON
  determinista, en `06_Herramientas_Auditor/`).
- Resultados de pruebas fuertes (JSON) + `FIX_REPORT_F22QT12F3.json`.
- ZIP del taller entregado + informe PDF en `download/`.
- Reporte final al Propietario con el dictamen citado y su economía medida.
