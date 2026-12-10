# Cierre de bucle F0–F7 · 2026-12-07

Todo MEDIDO salvo donde se dice NO_MEDIDO. Escrituras en `taller/` solo por `tgd_preflight → tgd_amend --expect-hash`.

## F0 · Tabla de sincronización (re-derivada al inicio)

GSH vivo inicial: `1c37ecb9d7456a48f27d3fab8e4cb2dab08c54cf379c46cccaa4339b3fc37dc8`

| capa | GSH / fecha | clase |
|---|---|---|
| validate / faro / view_progreso / AGENTS derivado / PACKAGE cert / BUILD / HANDOFF.gsh / HQ.gsh | `1c37ecb9…`, validate 72/72, faro 0.9809 motivos `[]`, stale VERDE | SINCRONIZADA |
| HANDOFF cabecera (fecha 2026-12-05, validate 70/70, 7 abiertas) | vivo: 2026-12-07 · VERDE 72/72 · 6 abiertas | DEUDA |
| HQ lista de incidentes | mezclaba resueltos y deudas externas | DEUDA |
| ZIP v40 con recibo externo, `FARO_HA.json`, `HC3_NEG/` | GSH propios, no se reescriben | HISTÓRICA_POR_DISEÑO |
| git: 8545 entradas (7542 fuera de taller, 918 otro_taller, 84 motor, 1 frontend) | sin commit | DEUDA |
| H-G4/H-G5/H-C5a, DEUDA-FRONTEND-NODE-CONTRACT | llave/HSM/contrato AST Node | DEUDA |

Detalle: `estado/HQ_234/F0_TABLA.md`.

## F1 · Cabeceras corregidas por la puerta

- #2062 `ADR-HQ-HANDOFF-HEAD` + `meta_set` de fecha/validate/censo. Renglón añadido con changeset y fecha; **bloque `siguiente` original intacto**.
- HANDOFF vivo: `fecha=2026-12-07`, `validate=VERDE 72/72`, `abiertas=6`, `correccion.changeset_id=2062`.
- HQ vivo: `veredicto.validate=VERDE 72/72`, `cerrado=true` con nota «H-Q cerrado; deudas externas no cerradas», incidentes separados en resueltos/DEUDA.
- GSH de ambos artefactos re-anclado al vivo tras #2063: `ede0b906…`.

## F2 · Seis necesidades ejecutadas

#2063, 31 operaciones. Para cada una: decisión accepted, entidad, arista `autoriza`, elemento `necesidad`, tarea con evidencia condicionada; negativa declarada en el texto de la decisión (si evidencia o condición falla, vuelve a abierta) y `battery_proof`.

| necesidad | veredicto | condición de cierre medida |
|---|---|---|
| N-NEGATIVAS | viable | 272 negativas + 30 rechazos visibles con sha |
| N-COBERTURA | viable | 40/40 procesos, 12 aristas de 1625, 113 flujos, 524 ramas |
| N-EVIDENCIA-FRESCA | viable | días desde HG_DRILL + sha; >90 → ROJO |
| N-IMPACTO | viable | preflight con bloque impacto; sin impacto no pasa |
| N-PUERTOS | viable | /api/healthy y check:ports |
| N-CONTRATOS-DOMINIO | viable_con_condicion | **NO cerrar** hasta contrato AST Node; DEUDA se mantiene |

Outbox medido tras #2063: `abiertas=0`, `historial=14`, 6 nuevas en `abordada · #2063 · sha ede0b906…`. Ninguna se cerró por decreto.

## F3 · Incidentes

- `BATERIA_HQ_FRESH.log` vacío (exit 143) — resuelto/documentado: batería vigente `BATERIA_HQ_R15B.log` 97/97, sha `00ec3e1e…`.
- E2E hm/hl/ho parciales — resuelto: `ext_ui_verify.mjs` corregido (finally/catch, timeout 15 s), reintento 36,58 s.
- H-G4/H-G5/H-C5a — **NO cerrables sin clave externa**; escalados en `estado/ESCALAMIENTO_PROPIETARIO_HQ.md`.

## F4 · Git (solo censo, SIN commit)

Totales: 8545 entradas; 84 en `01_Motor_SSoT` (41 con `M`), 1 en `10_Frontend`, 918 en otro `taller/`, 7542 fuera de taller. Propuesta por capas (NO ejecutada sin autorización explícita): (1) motor modificado, (2) frontend, (3) evidencias/estado, (4) dejar ZIP y artefactos históricos como están.

## F5 · Entrega

`BUILD.json` sha `ba2611be…` es **LOCAL reproducible**, `delivery=NO_VERIFICADO sin recibo externo`. No se llama entrega. `HO.json` y `BUILD.json` conservados.

## F6 · Verificación final

GSH `ede0b9067d083ffa1c6797b6d23f337007498d43c238a41226f4c01a40b03a6b`:

- validate ×2: **VERDE 72/72**, `toctou=false` en ambas.
- faro: **0.9809 · VERDE**, `hard_gate.motivos=[]`.
- batería: **97/97** al GSH vivo (`BATERIA_HQ_R15B.log`).
- `AGENTS_STALE`: VERDE; `AGENTS-CONFORME`: VERDE.
- build reproducible, sha `ba2611be…`.

## F7 · Parada

No apareció ROJO nuevo; el GSH cambió solo por changesets #2062 y #2063; la tabla F0 final tiene una sola clase SINCRONIZADA con un solo GSH vivo (`ede0b906…`). Sin reintento ciego.
