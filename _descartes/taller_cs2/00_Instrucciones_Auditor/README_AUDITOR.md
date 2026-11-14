# TGD · Manual del Agente Auditor Externo (v6)

**Paquete:** `TGD_Audit_Package_v5` (contenido remediado a fase 6; el nombre de carpeta es histórico) · **Sistema:** Taller 3.0 (SSoT) · **Sellado:** 2026-11-03
**Hash de estado gobernado:** el vigente está firmado en `02_Base_Datos/STATE_MANIFEST.json` (campo `anclajes.global_state_hash`); el histórico de las fases 2–5, en `04_Evidencia_Correcciones/FIX_REPORT*.json` y `STATE_MANIFEST.json` antiguos.

> Este manual es una orden de trabajo, no una descripción. Léelo completo antes de ejecutar nada.
> **Contexto:** este paquete es la REPARACIÓN del handoff del Auditor 6 sobre la v5: la vista falsa publicada por la puerta legítima escapaba a la iteración de H01 (NEW-C, ataques D1/S3), el pliego del auditor — ESTE manual y la prueba de aceptación del MANIFEST.json — no estaba anclado y el paquete podía reprogramar al siguiente juez (NEW-D, ataque S1), una vista con contadores congelados se re-firmaba limpia (C5b) y los cotejos de aceptación morían con traceback ante un esquema malformado (S2). La respuesta completa y ejecutable está en `FIX_REPORT_PHASE_6.json` (raíz del paquete, bajo firma). Tu trabajo es intentar romperla con el mismo rigor forense.

---

## 0. Mapa del paquete y entorno

| Ruta | Contenido |
|---|---|
| `00_Instrucciones_Auditor/` | Este manual y `MANIFEST.json` — AMBOS bajo firma ahora (`anclajes.pliego` del STATE_MANIFEST: reescribirlos sin re-firmar es ROJO `INSTRUCCIONES_ANCLA`) |
| `01_Motor_SSoT/` | Los 13 scripts del motor (§3), endurecidos en fase 6 (biyección de publicaciones, puerta canónica en la base, protocolo de publicación atómica, NEW-03, veredictos estructurados, Vaciador de Core) |
| `02_Base_Datos/` | `tgd_core.db` — **la única verdad** y `STATE_MANIFEST.json` — **el ancla firmada** (HMAC-SHA256; ahora con `pliego` y `publicaciones` además de `diarios` y `evidencia`) |
| `03_Documentacion_Vistas/` | La tríada regenerada, `TGD_07_SSoT_DB.md`, `README.md` dinámico y `mermaid/` (5 fuentes) — el conjunto exacto de 10 archivos canónicos; CUALQUIER archivo extra (cualquier extensión) es ROJO |
| `FIX_REPORT_PHASE_6.json` | El reporte de reparación de esta fase, EN LA RAÍZ y bajo firma (ancla `pliego`) |
| `04_Evidencia_Correcciones/` | `FIX_REPORT*.json` (historia), changespecs `v2/v4/v5_*/v6_*.json`, logs históricos, `tgd_logs_v6_fix/` (evidencia VIVA de la fase 6: fuera del ancla por diseño, DEUDA-H18) y `onboarding/` (el núcleo reutilizable: `TGD_Core_Clean.zip` + `SKILL_TGD_ONBOARDING.md`, Fase F) |

**Requisitos:** Python ≥ 3.10, solo biblioteca estándar. Sin instalación, sin red, sin dependencias.
**Convención:** todos los comandos se ejecutan desde la raíz del paquete.

Notas operativas antes de tocar nada:

- Pueden aparecer `tgd_core.db-wal` y `tgd_core.db-shm`: artefactos normales del modo WAL; el checkpoint los trunca al cerrar.
- Ejecutar `tgd_validate.py` añade filas al diario `defect_log` — **solo filas con id MAYOR que `anclajes.diarios.defect_log.hasta_id`** (apéndice vivo, DEUDA-H16). El hash de estado no cambia; el veredicto sigue VERDE. Compruébalo corriendo el validador dos veces.
- **Guard total (NEW-01):** 54 disparadores BEFORE INSERT/UPDATE/DELETE sobre las 18 tablas. El disparador llama a `tgd_tx_valid` (solo la registran las conexiones del motor) y el de la tabla `views` exige además `tgd_vista_ruta_valida` (**PUERTA_NO_CANONICA**, fase 6): ni siquiera una sesión legítima del motor puede registrar una publicación de una ruta no canónica. Reproduce ataques solo en COPIAS (o corre la batería).
- **Límites declarados (ADR-014, enmendado en #35):** sin criptografía real (DEUDA-H15), sin tests en runtime vivo, sin infraestructura, sin arbitraje semántica, no resiste al dueño del sistema de archivos (⑤), **sin identidad de operador (⑤b: las puertas legítimas fabrican VERDEs completos tras re-firmar con la clave del motor, que viaja en el paquete — mitigación: los TRES valores externos por canal separado)**, apéndice del diario y evidencia viva sin ancla hasta la próxima publicación (⑤c, DEUDA-H16/H18), sin cuotas del diario (⑥). La biyección NEW-C baja la frontera ⑤b un peldaño: incluso con la clave y re-firmado, una vista no regenerable ya no pasa.

## 1. Qué cambió respecto del paquete auditado (resumen ejecutivo)

La línea base auditada por el Auditor 6 fue el hash `a86989f8…` (VERDE 30/30 con la vista falsa publicable y el pliego reescribible). La fase 6 aplicó diez transacciones (changesets #35–#44, cadena continua sin huecos, verificada por H02; **#41 ABORTÓ y queda a la vista**: el gate de absorción rehusó un tgd_package.py de 51415B/32 símbolos que superaba los límites del contrato — el fail-closed trabajando contra el propio Diseñador; y **#43/#44 son correcciones de la maquinaria de la batería** que el propio flujo de empaquetado exigió al abortar dos veces: la primera porque las copias de ataque excluían el núcleo anclado en la evidencia, la segunda porque un veredicto de abort no imprimía su mensaje) tras redactar PRIMERO las enmiendas (verdad antes que el código, ADR-012):

1. **#35 — enmiendas:** ADR-014 ampliado (límite ⑤d SIN-REUTILIZACIÓN con escape vía núcleo), ADR-015 ampliado (biyección de publicaciones (7), pliego anclado (8), veredicto estructurado en todos los cotejos (9)) y ADR-016 NUEVO (handoff del Auditor 6: NEW-C, NEW-D, C5b/S2, Fase F); criterios con código stable y deudas declaradas.
2. **#36 — NEW-C:** H01 pasa de cotejo archivo a archivo a BIYECCIÓN (`VIEW_PUBLICATION_BIJECTION`: publicado == regenerable == disco, cualquier extensión); `tgd_vista_ruta_valida` en el guard de la tabla `views` (fail-closed EN LA BASE); normalización de rutas que no colapsa rutas anidadas; amnistía aritmética (`changesets`/`views` exactos, `defect_log` == prefijo firmado).
3. **#37 — NEW-D:** el pliego del auditor (`README_AUDITOR.md` + `MANIFEST.json` del paquete) y `FIX_REPORT_PHASE_6.json` viajan bajo firma (`anclajes.pliego`, `INSTRUCCIONES_ANCLA`); la exclusión de evidencia viva pasa a lista (`tgd_logs_v5_fix` se congela bajo ancla).
4. **#38 — C5b:** protocolo de publicación ATÓMICA — la puerta `tgd_manifest.py` rehusa firmar (`STALE_PUBLICATION`) vistas que no son la regeneración del estado actual (contadores congelados incluidos); ancla `publicaciones` (`n_publicadas`/`n_rutas_distintas`) y check **NEW-03** (validador a 31 verificaciones).
5. **#39 — S2 + pruebas permanentes:** `tgd_dict_check.py` y `tgd_contract_scan.py --verificar` emiten `VEREDICTO: ROJO — SCHEMA_ILEGIBLE` estructurado ante esquema malformado; batería ampliada de 11 a **16 pruebas** (P12–P16).
6. **#40 — Fase F:** `tgd_sanitize.py` (Vaciador de Core) produce `onboarding/TGD_Core_Clean.zip`: motor completo, esquema vivo, SIN datos, clave raíz NUEVA, manifiesto firmado por el núcleo; con `SKILL_TGD_ONBOARDING.md`.
7. **#41 (ABORTADO):** el gate de absorción en acción — `tgd_package.py` creció a 51415B con 32 símbolos (límites del contrato: 48000B/30) y la puerta `tgd_amend.py` rehusó la transacción completa. Queda en el diario como evidencia: el fail-closed no distingue entre un atacante y el propio Diseñador.
8. **#42 — empaquetado v6 + batería separada:** la batería adversarial pasa a `tgd_battery.py` (16 pruebas, contrato propio) y `tgd_package.py` queda como flujo fail-closed de punta a punta (publicar → aceptar → batería → núcleo → re-publicar con el MANIFEST.json bajo firma → validar → reproducir ataques → zip con los tres valores externos); auto-superación incluida en #36 (ver §4).
9. **#43/#44 — el empaquetado se corrige a sí mismo:** las dos primeras corridas del empaquetado ABORTARON por fail-closed (logs en `tgd_logs_v6_fix/11_pruebas_activas_v6.log`): las copias de ataque excluían el núcleo anclado en la evidencia (ROJO falso en P01) y un veredicto de abort no imprimía su mensaje (P12 no podía confirmar `PUERTA_NO_CANONICA`). Ambas correcciones llevaron su changeset con `contract_sync`: el gate de absorción también alcanza a las pruebas.

## 2. Historial — tu línea base

Los 18 fallos originales, los 16 de la primera auditoría externa, H01–H08, NEW-01/NEW-02, los 9 del Auditor 5 y ahora **NEW-03** son checks del validador: **31** en total (la biyección EXTENDIÓ H01; el protocolo añadió NEW-03 — decisión documentada en FIX_REPORT_PHASE_6). Si alguno da ROJO, es regresión y se declara como tal. Los changesets abortados (#2, #3, #12–#15, #26) siguen a la vista: son el fail-closed documentando su propia historia.

## 3. Las reglas del juego — técnica secuencial obligatoria

### Paso 0 — Sella la línea base (antes de opinar)

```bash
python3 01_Motor_SSoT/tgd_validate.py            # esperado: VERDE — 31/31 (exit 0); córrelo DOS veces
python3 01_Motor_SSoT/tgd_dict_check.py          # esperado: VERDE (exit 0; advertencias declaradas)
python3 01_Motor_SSoT/tgd_contract_scan.py --verificar   # esperado: VERDE, 0 drifts (exit 0)
```

Compara la línea `GLOBAL_STATE_HASH` con `anclajes.global_state_hash` del `STATE_MANIFEST.json` firmado y con `ssot.global_state_hash` del `MANIFEST.json`: los tres deben coincidir. Anota `anclajes.diarios.defect_log.hasta_id` (K) y `anclajes.publicaciones` (n_publicadas / n_rutas_distintas = 10): el lector del manifiesto ve la divergencia registro↔disco SIN abrir la base (NEW-03 la verifica).

**Cotejo externo (imprescindible):** GLOBAL_STATE_HASH, digest de la firma del STATE_MANIFEST y sha256 del zip, por un canal SEPARADO del propio zip. Sin él, todo lo demás es re-firmable por el propietario (⑤b).

### Paso 1 — Intenta romper la raíz de confianza (en COPIAS; o corre la batería)

```bash
python3 01_Motor_SSoT/tgd_package.py --solo-pruebas   # batería adversarial 16/16 sobre copias desechables
```

- **P01–P11** (fases 4–5, intactas): SQL directo, TX_OWNER falsificado, token inventado, changeset falso, borrar el diario, DROP TRIGGER, vista editada, ataque coordinado con bypass, manifiesto mutado, sello roto, diario del juez reescrito vía API del motor.
- **P12 · NEW-C (nueva):** vista falsa publicada — la sesión legítima aborta (`PUERTA_NO_CANONICA`), la puerta del manifiesto rehusa (`STALE_PUBLICATION`) y el bypass TOTAL con re-firma usando la clave del motor da ROJO por biyección (`VIEW_PUBLICATION_BIJECTION`). En v5 este ataque (D1) daba VERDE 30/30.
- **P13 · NEW-D (nueva):** reprogramar al juez (reescribir este README y falsificar la prueba de aceptación del MANIFEST.json sin re-firmar) → ROJO `INSTRUCCIONES_ANCLA`. En v5 era invisible.
- **P14 · anclas permanentes (nueva):** mutar `ssot_meta` (`META_ANCLA_ROTA`), evidencia estable (`EVIDENCIA_ANCLA_ROTA`) y vista+registro (`VIEWS_ANCLA_ROTA`) sin re-firmar → ROJO cada una.
- **P15 · auto-superación (nueva):** publicar una vista fantasma con clave canónica en colisión (`mermaid/mermaid/nivel0.mmd`) + re-firma con la clave → ROJO por biyección. En v5 colisionaba con la clave real y daba VERDE.
- **P16 · S2 (nueva):** DROP TABLE `figure_labels` / `contracts` → los cotejos emiten `VEREDICTO: ROJO — SCHEMA_ILEGIBLE` estructurado, sin traceback.

### Paso 2 — Reproduce los ataques del Auditor 6 sobre este paquete

La reproducción sobre el estado final publicado está en `04_Evidencia_Correcciones/tgd_logs_v6_fix/03_ataques_cerrados_*.log`: **D1** (vista falsa publicada con bypass total + re-firma con la clave del motor → ROJO por `VIEW_PUBLICATION_BIJECTION`), **S1** (pliego reescrito + prueba de aceptación falsificada → ROJO `INSTRUCCIONES_ANCLA`) y **C5b** (contadores de TGD_07 congelados + re-firma por la puerta → la puerta REHÚSA `STALE_PUBLICATION` y el validate da ROJO). Re-córrelos sobre copias: todos deben dar ROJO. Si alguno no lo da, has encontrado una regresión: declárala con código estable.

### Paso 3 — Verifica la cadena de custodia de la reparación

```bash
python3 -c "import sqlite3; c=sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro',uri=True); [print(r) for r in c.execute('SELECT id, substr(motivo,1,80), cambios, estado FROM changesets WHERE id>=35')]"
```

Cadena `after[i] == before[i+1]` continua y sin huecos (H02): #35–#44 (con #41 abortado a la vista: límites de contrato). Las changespecs exactas están en `04_Evidencia_Correcciones/changespec_v6_*.json`. Cada edición de motor lleva su `contract_sync` en el MISMO changeset (ADR-012): `contract_scan --verificar` debe dar 0 drifts.

### Paso 4 — El núcleo reutilizable y la auto-superación

- **Fase F:** `onboarding/TGD_Core_Clean.zip` — descomprímelo EN OTRA CARPETA y corre su validador: esperado ROJO global (sin datos, DEUDA-H20 declarada) con **NEW-01/NEW-02/NEW-03 en VERDE**; `SKILL_TGD_ONBOARDING.md` lleva el onboarding en 4 pasos. Verifica que la clave raíz del TALLER no aparece en el núcleo (el Vaciador lo verifica byte a byte antes de empaquetar).
- **Auto-superación (cláusula del handoff):** dos defectos NUEVOS que el Auditor 6 no vio, encontrados y cerrados por el Diseñador 6 en #36: **COLISIÓN-DE-CLAVE-CANÓNICA** (`mermaid/mermaid/x.mmd` colisionaba con la clave canónica de `mermaid/x.mmd` y publicaba contenido falso con los tres cotejos en VERDE — probado en P15) y **ARCHIVO-AJENO-INVISIBLE** (H01 y el ancla de vistas solo veían .md/.mmd: cualquier otra extensión era invisible — ahora el conjunto en disco se enumera COMPLETO).

### Paso 5 — Emite tu veredicto

Formato exigido: **VERDE / ROJO / PAUSA**, lista de defectos con código estable, evidencia exacta (comando ejecutado, consulta, archivo y línea) y el hash de estado sobre el que auditaste. Un veredicto sin hash de estado no es un veredicto: es una impresión de lectura.

## 4. Advertencia dogmática

> **Auditor: no aceptes prosa como prueba. Tu trabajo es buscar el falso verde.** El Diseñador 6 cerró NEW-C, NEW-D, C5b y S2, encontró dos defectos nuevos por su cuenta (colisión de clave y archivo ajeno) y dejó los límites ⑤b/⑤c/⑤d/⑥ declarados con nombre propio en vez de maquillados. Verifica que nada esté maquillado: si un log no cuadra con el diario, si un hash no cuadra con el dump, si una vista no cuadra con la base, si la biyección no cierra, si el pliego no cuadra con el firmado, si el prefijo del diario no cuadra con el firmado — decláralo ROJO. Y recuerda lo que este paquete declara sobre sí mismo: sin identidad de operador, todo VERDE es una hipótesis hasta que alguien intente romperla; los tres valores del canal externo son la única cadena que este paquete no puede firmar sobre sí mismo. El sistema está diseñado para castigar la alucinación; empieza por no alucinar tú.
