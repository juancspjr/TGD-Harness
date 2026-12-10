# F0 · Tabla de sincronización (re-derivada 2026-12-07)

GSH vivo de referencia: `1c37ecb9d7456a48f27d3fab8e4cb2dab08c54cf379c46cccaa4339b3fc37dc8`

| capa | GSH / fecha medido | clase | evidencia |
|---|---|---|---|
| validate | `1c37ecb9…` · VERDE 72/72 · toctou=false | SINCRONIZADA | `tgd_validate.py --json --sin-diario` |
| faro | `1c37ecb9…` · 0.9809 · motivos `[]` | SINCRONIZADA | `tgd_faro.py --json --resumen` |
| view_progreso | `1c37ecb9…` · 2061 eslabones · 90 contratos · 319/319 criteria→ADR | SINCRONIZADA | `tgd_view_progreso.py` |
| AGENTS.md bloque derivado | `1c37ecb9…` · 2061 (1917 aplicados · 144 abortados) | SINCRONIZADA | `AGENTS.md` + `tgd_agents_card.py --check stale` VERDE |
| PACKAGE_FINAL.out certificado | `1c37ecb9…` · BATERIA 97/97 con log `BATERIA_HQ_R15B.log` | SINCRONIZADA | líneas `GSH_CERTIFICADO` y `BATERIA` |
| BUILD.json | `1c37ecb9…` · sha `64ea8c3c…` · NO_VERIFICADO sin recibo | SINCRONIZADA | `estado/EMPAQUETADO_N/BUILD.json` |
| HANDOFF_234.json · `gsh` | `1c37ecb9…` | SINCRONIZADA | campo `gsh` |
| HANDOFF_234.json · cabecera | fecha `2026-12-05` · validate `70/70` · siguiente `7 abiertas` | DEUDA | campos rancios; vivo es `2026-12-07` · `VERDE 72/72` · `6 abiertas` |
| HQ.json · `gsh` / validate | `1c37ecb9…` · `VERDE 72/72` | SINCRONIZADA | campos `gsh`, `veredicto.validate` |
| HQ.json · lista `incidentes` | batería/E2E ya resueltos; H-G4/H-G5/H-C5a abiertas | DEUDA | lista no distingue resuelto de DEUDA |
| ZIP `TGD_Frontend_233.zip` | recibo externo v40 · GSH `1ff541c6…` (ciclo 233) | HISTÓRICA_POR_DISEÑO | sha `688c8098…` = `RECIBO_GITHUB_V40_233.json` |
| `FARO_HA.json`, `estado/HC3_NEG/` | snapshots de diagnóstico con GSH propio | HISTÓRICA_POR_DISEÑO | no mezclar con `estado/` compartido |
| git | 8542 entradas `git status --short`; 85 bajo `taller/10_Frontend` o `01_Motor_SSoT` | DEUDA | censo F4; sin commit sin autorización |
| H-G4 / H-G5 / H-C5a | llave/HSM/telemetría externa | DEUDA | escalado al Propietario |
| DEUDA-FRONTEND-NODE-CONTRACT | 90 contratos `.py`, 0 `.mjs` | DEUDA | condición: contrato AST Node o adaptador Python |

Regla aplicada: una sola GSH `1c37ecb9…` en las capas SINCRONIZADA; las DEUDA se nombran con comando y salida; no se reescriben entregas ni artefactos históricos; no se sincroniza GSH de hijo con padre.
