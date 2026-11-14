# F0 · ACTA de descubrimiento read-only — F22-Q-V8.6

Corrida: **primera** (no existían salidas F0_* previas en `estado\`).
Fecha de medición: 2026-11-14. GSH vivo: `c5e8ed8dfe1b3f5328cc1af6e8e6e40c5d477a2e8f53b811267e462d7789d112`.
Línea de base de integridad (antes de F0): `tgd_core.db` sha256 `fa4fee357bfdc13d98e1d910d47fa482f9bc871d0a36fff39033d229a70d9d7b`, `defect_log` = 48,930 filas, `changesets` = 521.

## PASO 0 · Ancla del harness (read-only, sobre taller)
- `python -B 06_Herramientas_Auditor\tgd_agents_card.py --check nucleo` → `VERDE NUCLEO: tarjeta conforme (ADR-072)`, exit 0.
- `python -B 06_Herramientas_Auditor\tgd_agents_card.py --check stale` → `VERDE STALE: tarjeta conforme (ADR-072)`, exit 0.
- **El harness está sano.** Se continúa.

## F0-01 · Identidad y estado
- GSH `c5e8…`; eslabones **521 = 444 aplicados + 77 abortados**.
- Contratos **44** · criterios **207** · decisiones **82 (todas accepted)** · patrones activos **42**.
- Tareas: 228 completada · **17 pendiente** · 5 saltada_con_declaracion.
- Deudas: 19 declarada · 11 revisada · 15 cerrada.
- Disparadores: **109** totales = 105 `trg_guard_*` + 3 `trg_broker_*` + 1 `trg_jev_evaluador_distinto`.
- Últimos 12 changesets: ver `estado\F0_01_ESTADO.json` (ids 510–521, fase F22-Q-V8.5/V8.6).

### validate — hallazgo principal (medido en copia sandbox, NO sobre taller)
`tgd_validate.py` **ESCRIBE** (abre conexión rw y hace 54 `registrar_defecto` + `UPDATE TX_OWNER`; ver `tgd_validate.py:866-878`). Por eso **no se ejecutó sobre taller**; se ejecutó en `sandbox\f0_probe` (copia byte-a-byte, DB idéntica `fa4fee35`).

- **VEREDICTO: ROJO — 53/54 · 1 defecto bloqueante · exit 1.**
- El ROJO es **NEW-02**:
  `EVIDENCIA_ANCLA_ROTA: la evidencia estable (FIX_REPORTs, changespecs, logs históricos) ≠ firmada — la historia de remediación se reescribió tras la publicación (vector NEW-A) sin re-firmar`.

> Nota: en la fase de descubrimiento previa (misma mañana) validate daba VERDE 54/54. El estado mutó entre medias (la BD creció: `defect_log` pasó de 48,822 → 48,930). Hoy NEW-02 está ROJO de verdad.

## F0-02 · Inventario canónico único (discrepancia resuelta)
- **Denominador exacto del árbol: 133 .py** (excl. `__pycache__`): `01_Motor_SSoT` 44 · `04_Evidencia_Correcciones/onboarding` 1 · `06_Herramientas_Auditor` 17 + `kit_dominios` 6 · `07_Mecanismos_Dominio` 6 · `08_Hijo` 53 (47+6) · `09_Ejemplos` 6.
- Origen de cada cifra previa:
  - **74** = catalogo_tgd.py: .py excluyendo `__pycache__` y excluyendo zona hijo+ejemplo (44+1+23+6).
  - **55** = invocables (tiene `__main__` o `add_argument`) dentro de esos 74 (definición de catalogo, líneas 20/32).
  - **60** = ERRATA del informe 2 (conteo mal cerrado por su autor; no corresponde a ninguna definición).
  - **133** = todo .py del árbol (denominador).
  - **73** = órganos del harness: motor 44 + auditor 23 + mecanismos 6 (excluye el .py de evidencia y las zonas hijo/ejemplos).
  - **68** = archivos .py con `add_argument` en todo el árbol (incl. hijo/ejemplos/evidencia).
- **Ops de la puerta por AST = 28** (de `tgd_amend.py` + `tgd_telemetry.py`), coincide con la tarjeta.
- **Dormidos (catalogo: invocable y 0 refs en código y 0 en BD) = 5**: `tgd_router_intencion.py`, `tgd_sugeridor_patrones.py`, `tgd_trigger_engine.py`, `tgd_view_progreso.py`, `validar_json_v2.py` (todos en `06_Herramientas_Auditor`).

## F0-03 · Clasificación POR COMPORTAMIENTO (copia desechable)
Método: sha256 de cada archivo de `sandbox\f0_probe` antes/después de cada flag. Resultado:
- **READ_ONLY (0 mutaciones):** `tgd_agents_card --check stale`, `tgd_router_intencion`, `tgd_sugeridor_patrones --sugerir`, `tgd_scanner_contexto --mostrar`, `tgd_trigger_engine --estado`, `tgd_trigger_engine --cotejo-trg01`, `tgd_view_progreso`, `tgd_unificar_vistas --verificar`.
- **ESCRIBE_ANCLADO:** `tgd_validate` (defect_log +54 + TX_OWNER). No se ejecutó sobre taller; documentado por lectura de código.
- Defecto colateral: `tgd_router_intencion <peticion> --json` devuelve exit 1 con `KeyError: 'router_conforme'` (crash en la ruta, sin mutar nada).

## F0-04 · Ley y exigibilidad
- Criterios **207**: contienen "SELECT" **17**; **6 son SQL ejecutable** de verdad (los 6 son `COUNT(*)` SIN umbral → vacuos); **11 contienen "SELECT" solo en prosa/híbrido** (3 referencian la tabla inexistente `modulos`; el resto tiene prefijos `sql:`/`re:` o SQL embebido en frases).
- Vacuos (clasificación curada):
  - `LIKE '%'` sin sentido: **CRIT-066-1**.
  - `COUNT(*)` ejecutable sin umbral: **CRIT-064-1, CRIT-064-2, CRIT-065-1, CRIT-066-2, CRIT-067-1**.
  - Prosa/híbrido no ejecutable: **USO_RETROACTIVO_CONVERGENTE, F16-NO-FARM, CRIT-068-1, CRIT-068-2, CRIT-070-1, CRIT-083-1, CRIT-083-2, CRIT-083-5, DIARY_FROM_READONLY_PASS, F21-IMPACTO**.
  - Referencia tabla inexistente: **C-MULTIMEDIA_USB-MOD-10, -ACT, -CICLO** (`modulos`).
- **Cadena del ancla COINCIDE:** sha256 del bloque invariante (con marcadores BEGIN/END) = `a8db680bddc78f20b1b1d95e4502e7f81a1fea90f3b1152213216772223cfdd1` == `ssot_meta.AGENTS_NUCLEO_ANCLA` == footer de AGENTS.md.
- Leyes recientes (ADR-064…ADR-072) y sus criterios: ver `estado\F0_04_LEY.json`. No toda ley tiene criterio ejecutable: ADR-064/065/066/067 nacen con criterios `COUNT(*)` sin umbral (vacuos).

## F0-05 · Integridad y anclas
- Claves del `STATE_MANIFEST.json`: top `[generated_at, ssot, anclajes, informativo_no_ancla, ultimo_veredicto_por_hallazgo, como_verificar, firma]`; `anclajes` con `global_state_hash, application_id, trigger_inventory_sha256, contratos, vistas, tablas_gobernadas, changesets, publicaciones, diarios, evidencia, pliego, herramientas`.
- Disparadores por alcance: **109 total = 105 guard + 3 broker + 1 jev** (no "X no Y"; ambos con distinto denominador).
- **Brecha trigger_journal: 181** (último evaluado #340 vs eslabón actual #521). `dictamen: F22QT12F3_PARTE_0.md §2`.
- Duplicados: **1 copia de AGENTS.md** (`taller\AGENTS.md`, sha `335be693…`); **4 copias de `tgd_domain_runner.py`** (todas sha `e5ac2268…`): `06_Herramientas_Auditor\`, `06_Herramientas_Auditor\kit_dominios\`, `07_Mecanismos_Dominio\`, `08_Hijo\07_Mecanismos_Dominio\`.
- **Separador nativo en contracts/views/dependencies = 0** (ninguna clave con `\ ~ | ; · € ¶`).
- **NEW-02 EVIDENCIA_ANCLA_ROTA — causa real (corregida en P01, verificada llamando la función real `_hash_evidencia_estable()`):** calcula 252 claves vs 254 firmadas: (a) colisión de mayúsculas `LOG_EJECUCION_T11ADV.txt` / `log_ejecucion_t11adv.txt` (mismo archivo en Windows; `os.walk` entrega una sola grafía); (b) `LOG_EJECUCION_T11ADV.txt` reescrito (`6c6e03d4…`→`ca7ecd56…`); (c) `log_sandbox_t11adv.txt` ausente con esa grafía. La hipótesis de autofirma del manifiesto quedó **REFUTADA**: la copia histórica en `04_Evidencia_Correcciones/STATE_MANIFEST.json` (`9c89f54a…`) está intacta.

## F0-06 · Brechas y candidatos
- Deudas por estado real del enum: 19 declarada · 11 revisada · 15 cerrada.
- **17 tareas pendientes** (lista completa en `estado\F0_06_BRECHAS.json`).
- `CANDIDATOS_V_NEXT.json`: **6 candidatos** (fase_origen F22-Q-V8.5): DEUDA-V8-HISTORIA-NULL, DEUDA-V82-AVISOS-H7, CRITERIO-VACUO CRIT-066-1, + 3 más (ver JSON).
- Contraste con la tarjeta (bloque derivado):
  - Tarjeta dice «Tareas vivas: 0» → BD tiene **17 pendientes** (tarjeta rancia en ese campo).
  - Tarjeta dice «Disparadores: 109» → correcto (total SQLite), y NEW-01 cuenta 105 guard (ambos reales, distinto alcance).
  - Cobertura: la tarjeta declara check 54 examina «66 de ~601» (ventana contratable ADR-069).

## NO_VERIFICADO
- `exit code` real de `tgd_validate` sobre taller: no se midió (no se ejecutó sobre taller para no escribir defect_log); se midió en copia (exit 1, ROJO 53/54).
- Causa raíz del `KeyError: 'router_conforme'` en `tgd_router_intencion` (crash observado, no diagnosticado).
- Por qué `LOG_EJECUCION_T11.txt` fue reescrito tras la publicación (no se investigó quién/por qué).

## Declaración de cierre
**F0 fue read-only. El core no fue escrito.** El taller quedó byte-idéntico al inicio: `tgd_core.db` sha256 `fa4fee35…` y `defect_log` = 48,930 filas (verificado al cerrar). El registro en la BD se hará en la fase que aplique, citando los hashes de `F0_SHA256SUMS.txt` por evidencia.
