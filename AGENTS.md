# AGENTS.md · Workspace TGD

Este es el WORKSPACE (libre). El proyecto gobernado vive en `taller\`.

ANTES de hacer NADA:
1. Lee `taller\AGENTS.md` — la ley anclada en 3 bloques
   (invariante / derivado / dominio). Es la única fuente de verdad.
2. Lee `estado\HQ_234\CONTEXTO.md` — contexto de la siguiente sesión
   (estado certificado, playbook y trampas ya cazadas) y
   `estado\HANDOFF_234.json`.
3. Para DIAGNOSTICAR usa solo herramientas read-only
   (`tgd_validate.py`, `tgd_proceso.py`, `tgd_agents_card.py --check *`
   con la raíz en `taller\`).
4. Escribir dentro de `taller\` SOLO por
   `tgd_preflight.py` → `tgd_amend.py --expect-hash <GSH>`, con ensayo
   previo en copia (sandbox por slice). Nada a mano. Los checks y
   anclas abortan el atajo.

## Estado vivo (medido al cierre 2026-12-13, sesión DSH)

- GSH `aebae40b6ffd1d157797d5e6174f18e41c850aac2b605abb9910c56cc26f87cd`
  (changeset 2614) · validate **73/73 VERDE** · batería **118/118** en el
  paquete completo serial (workers=1, determinista; el paralelo midió
  interferencia del snapshot compartido: 117/118 y 107/118).
- Molde vigente: **molde43** (#2614, génesis REAL50 73/73 sin encender
  hijos). Zip instalable listo en disco: `TGD_Audit_Package_v6.zip`
  (28.090.727 B, sha256 `a20737de6a4e…`), posterior al último molde —
  `paquete_listo` en OK. Toda actualización de motor/frontend exige
  molde + reempaquetado.
- **Detección DSH incorporada** (#2607-#2614): la vista Harness reconoce
  DeepSeek Harness (dsh) con sus 29 plugins del perfil escaneados
  (`bundles:N`), sin degradar OpenCode (cadena de procesos simétrica);
  `expand()` acotado eliminó el bloqueo >120 s de logs DSH (48 ms).
  La batería P27.11 quedó hermética a la llave ambiental (#2610) y las
  decisiones con fecha fija errónea se corrigieron por sustitutas
  (#2612; 650 decisiones, 0 sin fecha). JEV: `OPENROUTER_API_KEY` se
  propaga solo en memoria al relanzar el gateway (panel sin cuelgue:
  `/api/status` 148 ms en caliente; `/api/session` ~3 s sigue como
  deuda nombrada de pintura progresiva). Dataset vigente: **DATASET_v11**.
- Checklist del proceso (`01_Motor_SSoT\tgd_proceso.py`): incluye
  `paquete_listo`, `herencia_molde` (97/97) y **`cotejo_registro`** —
  el punto único que coteja todo cambio visible contra su registro
  (último changeset vs último hallazgo, sha gobernado del frontend
  vivo y techos con excepción declarada) **antes de seguir**.
- **Patrones**: el Registro muestra la tabla completa — 92 patrones de
  la BD agrupados por categoría (GOBERNANZA 68 + dominio/otros 24) con
  estado/éxitos/usos y censo real, más el vault de diseño (30) aparte.
  Un patrón activo ya está absorbido; seleccionarlo solo crea una
  propuesta de análisis (nada se aplica sin la puerta).
- **¿Son necesarios todos los procesos?** Auditoría medida en
  `estado\HQ_234\AUDITORIA_NECESIDAD.md` (ADR-HQ-AUDITORIA-NECESIDAD #2580):
  núcleo necesario en uso; periferia cara, poco ejercitada o dormida declarada.
  Forense ampliada en `AUDITORIA_FORENSE.md` (#2581): el cuello es `_copia()`
  (120 llamadas/batería); el 94 % del diario VERDE no aporta novedad pero está
  anclado al manifiesto. Toda poda futura sigue **PAT-PROC-PODA-001**.
  Optimización aplicada (#2582, molde30): `_copia` híbrida (zips enlazados +
  copia real en paralelo, 32 hipótesis medidas en `OPTIMIZACION_CUANTIADA.md`)
  — FINAL40 en 905 s vs 1.546 s con la misma batería 118/118.
  Pool de copias con reset (#2584 + FIXLIB #2586/#2588, molde33): FINAL43 en
  **672 s** con los 118 casos intactos (dos abortos fail-closed en el camino,
  corregidos por la puerta sin empaquetar nada roto).
  Auto-cuestionario (#2590, `AUTOAUDITORIA.md`): 15 preguntas respondidas con
  evidencia — el hijo sigue en molde29 sin heredar aún la optimización; el
  dataset v8 sirve pero está congelado y sin entrenar (NO_MEDIDO).
- **Eventos vivos**: decisiones y checks vuelven a aparecer en Sesión y
  Flujo — se alimentan de la tabla `decisions` y del último `FINAL*.log`
  real, con representantes garantizados en la ventana (nada retirado).
  Alertas honestas (#2593): la evidencia vieja no pinta rojo eterno y los
  `PREFLIGHT_*` se rotulan rechazo esperado al iterar. Enlaces profundos
  (#2594): desde un evento se llega al expediente/nodo exacto.
- **Sesión/Auditoría**: denominadores siempre visibles. Sesión declara
  visibles/ventana/construidos frente al histórico en BD (`totales_db`);
  Auditoría declara reconstruibles visibles, total en BD (2.855+) y
  último hallazgo registrado. Nada se borró: la ventana es el límite
  pedido (600/paginación 60), no pérdida de datos.
- **Sin caché vieja ni datos viejos**: `/api/status` publica `ui_build` y la
  SPA recarga duro sola al cambiar el código (sin Ctrl+F5); la cobertura va
  cacheada por GSH exacta (fría ~1,4 s, caliente 2 ms, nunca rancia); si el
  SSE se corta, la chrome declara «SIN VIVO» con la antigüedad de los datos.
- **Panel Motor completo**: timeouts con reintentar en secciones lentas,
  cancelar el paquete en curso, historial de acciones en
  `estado\HQ_234\ACCIONES_HISTORIAL.jsonl` y asistente de hijo fresco
  (génesis en staging, sin encender el hijo). Atlas declara capas =
  nodos derivados vs decisiones en BD; el tour no reaparece tras refrescar.
- **Actualización automática y por script**: refresco suave cada 30 s en
  todas las vistas (con guardas: foco/drawer/pestaña) y panel
  «Mantenimiento por script» en la Vista Motor — botones validar,
  proceso+cotejo, limpiar copias, regenerar vistas y **generar el paquete
  completo** (job asíncrono con estado, verificado en vivo con FINAL35).
  Auditoría por módulo:
  `estado\HQ_234\AUDITORIA_FRONTEND_MODULOS.md`.
- **Sandbox y limpieza**: el sandbox corre en copia antes de cada slice
  (esas copias en TEMP son su evidencia). La limpieza de copias viejas
  es con `tgd_proceso.py --limpiar-copias` (umbral **≥1 día**; inventario con
  todos los prefijos propios —incl. `tgd_broker`, `p28_`, `p29_`— solo TEMP,
  nunca el proyecto); las del día se limpian al cumplirlo. Los techos de tamaño/excepciones son
  **declarados por archivo** en `tgd_contract_scan.py` y F09 verifica
  cada módulo contra su techo declarado — excepción declarada no es
  pase silencioso (medido: 6 sobre el default, 6 declarados, 0 sin declarar).
- Dataset vigente registrado: `DATASET_v11` en `ssot_meta` (2421 specs únicas, Δ0 al cierre 2026-12-13).

## Diferidos por orden expresa (no tocar sin orden nueva)

- Hijo real (`C:\Users\juancarlos\TGD_NUEVO_PROYECTO`) **en molde39**
  (validate 73/73 en su raíz, llave nueva en destino; respaldos
  prev_20261212 / prev_molde26 / prev_molde29 / prev_molde34 intactos) y
  **sin encender**: reinstalarlo a molde43 y arrancarlo esperan orden expresa
  (al cierre 2026-12-13 el proceso lo vigila en `herencia_hijo` 100/101:
  atrás solo `tgd_battery_f11d.py`, declarado).
- Dataset: **DATASET_v11 vigente** (2421 únicas al exportar 2026-12-13;
  `dataset_vigente` avisa si el rezago supera 10 specs).
- Drill de custodia H-G5 y triage del git-tree sucio (~7.600 entradas
  fuera de `taller\`).
- Hijos existentes no heredan solos: nacen actualizados solo los nuevos
  desde el molde.

Zonas del workspace: ver ESTRUCTURA.md.
Fuente de verdad: taller\02_Base_Datos\tgd_core.db y el MANIFEST ancla.

Mapa rápido (no confundir espejos con el vivo):
- Vivo: `taller\01_Motor_SSoT\` + `taller\10_Frontend\` + la BD. Todo lo demás en
  `taller\instalador\`, `taller\08_Hijo\` y `herramientas_externas\` son FOTOS.
- Histórico fuera del proyecto: `C:\Users\juancarlos\TGD_HISTORICO\sandbox-20261209\`
  (93.133 archivos) y `custodia-sandbox-20261209\` (8.944). La historia es historia:
  se consulta ahí, no se trabaja desde la raíz.
- `estado\` es evidencia/inventario, NO es SSoT. Las propuestas no consumidas
  viven en `estado\PROPUESTAS_FRONTEND\` (ver `estado\PROPUESTAS_CONSUMO.json`).

Herramientas de análisis instaladas (fuera de taller): Archify
(`~/.agents/skills/archify`, diagramas + Code Analysis) y Rust Anything 5.2.0
(`~/.cargo/bin/rust-anything.exe`, migración a Rust con record/diff/gate).
