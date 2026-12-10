# Frontend y flujo en vivo · plan cíclico F0–F6 (2026-12-07)

Todo MEDIDO salvo la sección NO_MEDIDO. Escrituras en `taller/` solo por `tgd_preflight → tgd_amend --expect-hash`. Un solo changeset de frontend: **#2064**.

## 1 · F0 · Tabla de re-derivación

GSH antes de la sesión de lectura: `ede0b9067d083ffa1c6797b6d23f337007498d43c238a41226f4c01a40b03a6b`; GSH después de la lectura: **idéntico**.

| capa | medición | clase |
|---|---|---|
| validate ×2 | VERDE 72/72, `toctou=false`, GSH `ede0b906…` en ambas | SINCRONIZADA |
| faro | 0.9809 · VERDE · `hard_gate.motivos=[]` | SINCRONIZADA |
| agents_card stale/nucleo/dominio | los tres VERDE | SINCRONIZADA |
| view_progreso | GSH `ede0b906…`, 2061 eslabones, 90 contratos, 319 criteria | SINCRONIZADA |
| UI files | 7 `ui/views/*.mjs`, 16 `gateway/*.mjs`, 154 propuestas (6 `viabilidad-2061-*`, 00:15 del 12-07) | SINCRONIZADA |
| endpoints (7433) | health 200/1434 B/65 ms; session 200/1.071 MB/304 ms; hierarchy 200/496 kB/75 ms; flows 200/29 kB/12 ms; needs/state 200/12 kB/92 ms; proposals 200/31 kB/47 ms | SINCRONIZADA |
| UI 7431 | `/api/*` 404 (16 B): es superficie estática, no gateway | SINCRONIZADA |
| SSE 10 s | 3 eventos: `hello` 1, `session` 2 — actividad real | SINCRONIZADA |
| reproduce 10 s | `0 eventos en el set`, `pulse=0`, etiqueta `reproducción · filtro sin eventos · no es en vivo` | SINCRONIZADA (síntoma de código) |
| hijos 7432/7434/7436/7438 | sin `LISTEN`; health declarado en JSON, no medible | DEUDA / NO_MEDIDO |

H0 confirmada: la BD está sana; los síntomas vienen del código (panel `hidden`, etapas como contadores, ausencia de payload en el detalle, filtro sin propuestas/decisiones/checks). H0' refutada.

## 2 · Tabla de hipótesis

| id | recomendada | alternativa | 3 cotas | coste | refutación | decisión |
|---|---|---|---|---|---|---|
| H0 | síntomas por código, BD sana | BD desfasada | (a) validate 72/72 y GSH único; (b) faro 0.9809 motivos `[]`; (c) endpoints con datos reales | 0 changesets | si validate/faro ROJOS, parar | **H0 confirmada** |
| H1 | tabla de propuestas con campos derivados solo si declarados | mostrar huecos sin nombre | (a) 154 hoy vs 148 en el censo fechado; (b) 4 con cita; (c) `registry.mjs` solo 4 campos y `audit.mjs` no consumía `/api/proposals` | 1 changeset | si no se deriva sin inventar, columna NO_DISPONIBLE | **H1 adoptada** |
| H2 | líneas = aristas derivadas reales, no explicadas; etapas `hidden`/contadores | residuo de render viejo | (a) pestañas L41-44, panel L102; (b) `KIND_FILL` sin `cluster`/`referencia`; (c) `/api/hierarchy` da cluster/process/module/decision/file/symbol | 1 changeset | si al recargar con datos iguales desaparecen, corregir render | **H2 confirmada** |
| H3 | detalle de arista existe pero le falta payload/sha/tiempo/enlace; Atlas no selecciona aristas | payload inexistente en datos | (a) `flows.composicion` existe en `/api/flows`; (b) L508 ya la muestra; (c) `_points` solo nodos | 1 changeset | si `/api/flows` no trae composición, decir `sin payload nombrado` | **H3 confirmada** |
| H4 | movimiento real por SSE; si no hay eventos, banner inactivo | solo histórico fechado | (a) SSE 3 eventos/10 s; (b) `/api/session` con ts+sha; (c) 40/40 procesos y 12 aristas | 1 changeset | si 0 eventos en 10 s, NO activar animación | **H4 con condición 4.5** |
| H5 | hijo heredó frontend, tarjeta ausente y puertos duplicados | herencia manual | (a) INSTALL 53/53 GSH `46191dcf`; (b) hijo.json `13aed216` 49/53; (c) solo 7431/7433 escuchan | 0 changesets (declaración) | si arranque en vivo falla, NO_MEDIDO | **NO_MEDIDO en vivo; deuda declarada** |

## 3 · Proof del changeset #2064

- spec: `estado/SPEC_HQ_FRONTEND_CICLO.json` · sha `b0e17a150712b62a…`
- preflight: **APROBADO** (`spec_sha256 d2267bb70bbfa696…`, impacto 12 nodos)
- amend: **COMMIT** · 9 operaciones (1 decisión, 1 arista, 6 `store_record_upsert`, 1 tarea)
- GSH antes `ede0b9067d083ffa1c6797b6d23f337007498d43c238a41226f4c01a40b03a6b` → después `b460852d0eecca3e6bcb446073819a3e2afc7cc997e77dddac89871d2718f026`
- `battery_proof.log = BATERIA_220_FINAL4.log` (NO `BATERIA_222_FINAL4.log`). Su conteo real es **88/97**, aunque el spec lo etiquetó `97/97`: fue una **re-ancladura** con conteo erróneo, **no una re-ejecución**. Corregido por #2065 y #2067 (ver sección final).

Archivos gobernados (sha anclado en `store_records`): `gateway/registry.mjs`, `ui/views/audit.mjs`, `ui/hierarchy.mjs`, `ui/views/flow.mjs`, `ui/graph.mjs`, `ui/views/atlas.mjs`.

## 4 · Pantallas/artefactos nuevos

| ruta | sha |
|---|---|
| `estado/FRONTEND_234/e2e/FRONTEND_CICLO_verify.mjs` | `bb9bb00f1ddf4bd6…` |
| `estado/HQ_234/regresiones/F0_reproduce.json` | `2c8135e067a03138…` |
| `estado/HQ_234/FRONTEND_CICLO.json` | `f53904c44c8daac5…` |
| `estado/HIJOS_PUERTOS.md` | `fc5e5ce81456d096…` |

Verificación en vivo (16,47 s ≤60): **80 filas** de propuestas en la tabla (tope de vista), columna sha `52f09efe…`, etapa `PROPUESTA`, condición declarada; detalle de arista con `composición/payload`, `sha`, `timestamp`, `enlace` — ausencias dichas, no inventadas; 7 etapas visibles con enlace al evento; chip `JERARQUIA_MONOTONA`.

## 5 · NO_MEDIDO

- `health` HTTP del hijo: ningún proceso escucha en 7432/7434/7436/7438; los JSON solo lo declaran.
- Arrancar el hijo o tocar sus llaves/GSH: sin autorización; no se hizo.
- Selección de arista en Atlas por hit-test: implementada en `graph.mjs` y derivada en `atlas.mjs`; no se ejecutó un clic automatizado sobre el Canvas, así que su verificación visual queda NO_MEDIDO (el código pasa `node --check` y la vista carga).
- Mojibake `â†’` en etiquetas de flujo heredadas: presente en datos vivos; no corregido en este ciclo por presupuesto de 1 changeset. Queda como deuda declarada.

## 6 · F6 · Verificación final

GSH `b460852d0eecca3e6bcb446073819a3e2afc7cc997e77dddac89871d2718f026`:
- validate ×2 **VERDE 72/72**, `toctou=false`; faro **0.9809** motivos `[]`; stale/nucleo/dominio VERDE; `contract_scan --verificar` **VERDE, 0 drift**.
- **Batería RE-EJECUTADA** (no solo re-anclada): sandbox previo `py_compile=0`, `P28 7/7`, `P29–P34 6/6`; corrida completa **97/97**, log `BATERIA_HQ_CLEAN.log`, sha `86163d43f2b1e144bf1e793108f707cd6fc20ad96917f41b823ed6ab0035a8dc`, ejecutada al GSH `b460852d…`.
- Corrección gobernada: #2065 registra la divergencia y ancla la corrida fresca; #2067 crea decisión sucesora `ADR-HQ-BAT-REAL-2` que corrige el texto `97/99` → `97/97`. GSH final `cf1cf092…`.
- build reproducible sha `7c1115611bfc14f1…` (pre-corrección), `delivery=NO_VERIFICADO` (no se llama entrega).
- Sin commit de git (no hay autorización); ZIP y artefactos históricos intactos.
- Sin ROJO nuevo, sin reintento ciego, sin sincronización de GSH hijo/padre.
