# Candidatos de algoritmo · secuencia gobernada (2026-12-09)

Regla por candidato: huella/sandbox antes → edición mínima semántico-idéntica → igualdad verificada → `spec → preflight → amend --expect-hash` con `contract_sync` si aplica → regeneración (vistas/índice/estado/tarjeta/firma/manifiesto/mapa) → validate cronometrado. Batería completa solo al final del lote. Parada ante cualquier divergencia: revertir leyendo el aborto como spec.

| # | candidato | estado | medición clave |
|---|---|---|---|---|
| C1 | check_54 una pasada BFS + H3 sin `ast.dump(fun)` | HECHO #2075 | huella idéntica `80457347…`; 3,36 → 1,65 s |
| C2 | checkpoints bisect + excepción de techo (60000/72) autorizada | HECHO #2076 | `verificar_cobertura` 1,33 s → ~1,3–2,0 s (total dominado por hashes; unidad 0,17 → 0,02 s); equivalencia 300 trials |
| C3 | árbitro: caché de texto/árbol por módulo | HECHO #2077 | formas idénticas; frío 0,61 → 0,20 s |
| C4 | ADV: findings cargados una vez (sustituir LIKE ×4 por changeset) | HECHO #2079 | barrido 1914 cids: 1,64 → 0,68 s; conteos idénticos 1914/1914 |
| C5 | `extraer_contrato`: caché de `locales` por directorio | HECHO #2078 (con C6) | listdir ×90 era 0,058 s: ganancia pequeña, declarada |
| C6 | `check_utc_explicito`: reutilizar árboles cacheados de contract_scan | HECHO #2078 | utc aislado 0,56 → 0,16 s en caliente |
| C7 | Port Rust con `rust-anything` | PIPELINE PROBADO, NO EMBARCADO | ver abajo |

Ya aplicados antes de esta secuencia: caché AST #2068, OBS-3 batch #2069, tarjeta derivada #2074.

Gobernanza de techos: `tgd_checkpoints.py` quedó en 58.052/60.000 B y 71/72 exports tras la excepción declarada en #2076 (autorización del Propietario 2026-12-09). Ningún otro archivo debe acercarse a su techo sin declararlo en la spec.

## C7 · Rust Anything: pipeline probado, port no embarcado (2026-12-10)

Entorno: rustup minimal + `cargo install rust-anything --locked` (v5.2.0, 9m 58s). El paquete npm `win32-x64` no existe (404). Todo el trabajo en **copia** `estado/RUST_PORT/motor/`; nada en `taller/`.

- `analyze`: 91 unidades (53 Ready / 34 Caution / 4 Blocked). Su ranking es por portabilidad, no por calor.
- `profile` sobre `validate` real (39.917 ms bajo cProfile): `check_54` 31 %, `ast_sha256` 24 %, checkpoints 12 %, adversarial 11 %.
- `bridge` eligió `validar_limites` y dejó `ast_sha256` en Python ("reads the environment: os.path.abspath"). Con wrapper público `sha_ruta` en la copia, el puente lo aceptó y `record` grabó 4 casos reales (3 rutas + 1 ausente).
- `validar_limites` portado: **gate PASSED** (fmt/clippy/test/behavior 7/7/held-out) tras espejar tipos de error TypeError por tipo JSON. **Bench: 4,8× más lento** (3769 vs 788 ns/call): el cruce PyO3 domina en funciones triviales. La propia herramienta: "Do not ship this unit for speed".
- Portar `sha_ruta` de verdad exige un parser compatible con el AST de CPython bit a bit (tipos de nodo y campos de `_valor_ast_estable`, incluidos `type_params`/`is_lazy`): proyecto dedicado de varias sesiones, con `record/diff/gate` como oráculo por archivo. Declarado NO_MEDIDO hasta ejecutarlo; no se integra nada en `taller/` por esta vía sin un bench que gane incluyendo el puente, probado con la máquina en silencio.

Conclusión Rust: el cuello ya se atacó en Python (cachés + batching: validate 18,9 → ~11–12 s). Rust queda como siguiente proyecto acotado sobre el núcleo AST, no como reescritura general.

## Cierre del lote (2026-12-10)

- Batería completa **RE-EJECUTADA 97/97** tras #2068/#2069/#2075/#2076/#2077/#2078/#2079: log `BATERIA_HQ_ALGO2.log`, sha `98da34d841f8ff6dd131c8bf9ee67d77cb59035e9b046013a04720f0775e67f1`.
- Validate ×2 final: **VERDE 72/72** (10,78 s / 10,84 s), `toctou=false`; faro **0.9809** motivos `[]`; build reproducible sha `dbecc8c8…` (NO entrega).
- GSH final: `380d6629a8d4d8eae3f0f21216af2516660f5042c8f04838350115b63c578d09`.
- Histórico fuera del proyecto: `TGD_HISTORICO\sandbox-20261209\` (93.133) y `custodia-sandbox-20261209\` (8.944), conteos idénticos; ver `HISTORICO_FUERA.md`.
- Rust (C7): pipeline probado en copia (`record/diff/gate` verdes en `validar_limites`), bench **4,8× peor** → no embarcado. El port del núcleo AST (`sha_ruta` grabado con casos reales) queda como proyecto dedicado siguiente, con `bench` en máquina tranquila como puerta de entrada.


## Lote V62 · batería por subconjunto + molde vivo (2026-12-10)

- #2080 `tgd_validate.py --solo` (default 72 intacto; excepción de techo 60000 declarada). #2081–#2083 migración
  de la batería por caso (P01/P06–P15, P24.7-H02, P25.18-PREFLIGHT, familias HONESTY/PATTERN); los sitios que
  asertan VERDE total quedan FULL por diseño. #2084 micro-test vivo reparado (revisores ADR-MT-F11 + E3c en
  operación PARED-SQL-PROSA). #2085 derivar_grafo FK-seguro + micro-test autocontenido (Parte 0/T.11 en bases
  frescas); #2086–#2089 árbitro por formas stale. #2090 molde del instalador refrescado al motor vivo
  (hijo fresco 61/72; deuda DEUDA-MOLDE-VIVO-72; instalación fail-closed verificada en staging).
- Batería completa RE-EJECUTADA dos veces tras la migración (97/97): pared 1021 s y **903,8 s** final
  (log `BATERIA_V62_FINAL2.log`, sha `cecde06e8db5710fdcd3fb1ddd498bf9be4c9e764686739b2b5753faa19590ae`); suma por test 7826→5413 s (−31 %), mediana 66→44 s,
  tests >120 s: 23→8. La pared anterior (~22 min) era derivada por timestamps; declarar el rango, no un número único.
- Validate final ×2: VERDE 72/72 (~10,7 s), GSH `67349a3dac12c9c6e37a0ab40757b4119c95b57afb8999e6b9625a58dbac740e`. Detalle del diagnóstico en `estado/HQ_234/BATERIA_DIAG_2.md`.


## Cierre mejoras + deudas (2026-12-10, tras el lote V62)

- #2091 extraer-tree (1,36→0,92 s, huellas 89/90), #2092 familias solapadas (sandbox 5/5, 208 s),
  #2093 workers=núcleos (A/B 238→225 s sin regresión). Pycache de snapshot: descartado por medido (0,37 s/validate).
- #2095 checks de perfil agnóstico (AGENTS-NUCLEO NO_APLICA declarado con SEMILLA+MANUAL; HIJO-VERIFIED
  verifica la raíz real del hijo) — en el taller sin cambio de exigencia; excepción de techo para
  tgd_checks_v2.py declarada. #2094 abortó por ese techo y quedó registrado como abortado.
- #2096 molde génesis v2: manifiesto publicado de verdad, entrega ZIP en el padre (OBS-1), dataset
  reconciliado con reset de secuencia, vistas/manifiesto finales, ADAPTER_MIGRADOS en fundación.
  Hijo fresco **68/72**: solo quedan A01/A03/CAP-01/CAP-05 (dominio propio, sin plantillas).
- Batería final RE-EJECUTADA post-mejoras: 97/97 (log `BATERIA_V62_FINAL3.log`, sha `31eac41c050038c9ec9fec205d380a76b754716245fe1c041a6cf61d15894a4d`).
  GSH `9703da7902150754677788ad88cc6e1795d5d4ce4e136336644587dbccf64770`.


## Cierre mejoras + deudas (2026-12-10, tras el lote V62)

- #2091 extraer-tree (1,36→0,92 s, huellas 89/90), #2092 familias solapadas (sandbox 5/5, 208 s),
  #2093 workers=núcleos (A/B 238→225 s sin regresión). Pycache de snapshot: descartado por medido (0,37 s/validate).
- #2095 checks de perfil agnóstico (AGENTS-NUCLEO NO_APLICA declarado con SEMILLA+MANUAL; HIJO-VERIFIED
  verifica la raíz real del hijo) — en el taller sin cambio de exigencia; excepción de techo para
  tgd_checks_v2.py declarada. #2094 abortó por ese techo y quedó registrado como abortado.
- #2096 molde génesis v2: manifiesto publicado de verdad, entrega ZIP en el padre (OBS-1), dataset
  reconciliado con reset de secuencia, vistas/manifiesto finales, ADAPTER_MIGRADOS en fundación.
  Hijo fresco **68/72**: solo quedan A01/A03/CAP-01/CAP-05 (dominio propio, sin plantillas).
- Batería final RE-EJECUTADA post-mejoras: 97/97 (log `BATERIA_V62_FINAL4.log`, sha `e1394a5c4d667af64af5ca68b0ee3dec4c0095cd28cd4a4ace936d7a60fd9718`).
  GSH `30bc615167505669f8c93bd7f17dbf556bbf014853e01ba2b04d426a5eb9f9de`.


## Cierre mejoras + deudas (2026-12-10, tras el lote V62)

- #2091 extraer-tree (1,36→0,92 s, huellas 89/90), #2092 familias solapadas (sandbox 5/5, 208 s),
  #2093 workers=núcleos (A/B 238→225 s sin regresión). Pycache de snapshot: descartado por medido (0,37 s/validate).
- #2095 checks de perfil agnóstico (AGENTS-NUCLEO NO_APLICA declarado con SEMILLA+MANUAL; HIJO-VERIFIED
  verifica la raíz real del hijo) — en el taller sin cambio de exigencia; excepción de techo para
  tgd_checks_v2.py declarada. #2094 abortó por ese techo y quedó registrado como abortado.
- #2096 molde génesis v2: manifiesto publicado de verdad, entrega ZIP en el padre (OBS-1), dataset
  reconciliado con reset de secuencia, vistas/manifiesto finales, ADAPTER_MIGRADOS en fundación.
  Hijo fresco **68/72**: solo quedan A01/A03/CAP-01/CAP-05 (dominio propio, sin plantillas).
- Batería final RE-EJECUTADA post-mejoras: 97/97 (log `BATERIA_V62_FINAL5.log`, sha `0af1a800d88560d6e348159d7562ab8a9d40ddc56dfe8e46b1a2fc3e23cc306f`).
  GSH `226c2d2e45684430675bc1de9f10dc92425cd7fbabcf9b0236f0892f3f482500`.


## Cierre mejoras + deudas (2026-12-10, tras el lote V62)

- #2091 extraer-tree (1,36→0,92 s, huellas 89/90), #2092 familias solapadas (sandbox 5/5, 208 s),
  #2093 workers=núcleos (A/B 238→225 s sin regresión). Pycache de snapshot: descartado por medido (0,37 s/validate).
- #2095 checks de perfil agnóstico (AGENTS-NUCLEO NO_APLICA declarado con SEMILLA+MANUAL; HIJO-VERIFIED
  verifica la raíz real del hijo) — en el taller sin cambio de exigencia; excepción de techo para
  tgd_checks_v2.py declarada. #2094 abortó por ese techo y quedó registrado como abortado.
- #2096 molde génesis v2: manifiesto publicado de verdad, entrega ZIP en el padre (OBS-1), dataset
  reconciliado con reset de secuencia, vistas/manifiesto finales, ADAPTER_MIGRADOS en fundación.
  Hijo fresco **68/72**: solo quedan A01/A03/CAP-01/CAP-05 (dominio propio, sin plantillas).
- Batería final RE-EJECUTADA post-mejoras: 97/97 (log `BATERIA_V62_FINAL6.log`, sha `8e1dfb65176a40d0fb036662b2192d6b9957f53101e38fa4a23cf6acef7ea45a`).
  GSH `90fae7e1de282618ea2dff419bbab5c121a58b88ffde8ac0f2fa1e234bbfa8c8`.


## Cierre mejoras + deudas (2026-12-10, tras el lote V62)

- #2091 extraer-tree (1,36→0,92 s, huellas 89/90), #2092 familias solapadas (sandbox 5/5, 208 s),
  #2093 workers=núcleos (A/B 238→225 s sin regresión). Pycache de snapshot: descartado por medido (0,37 s/validate).
- #2095 checks de perfil agnóstico (AGENTS-NUCLEO NO_APLICA declarado con SEMILLA+MANUAL; HIJO-VERIFIED
  verifica la raíz real del hijo) — en el taller sin cambio de exigencia; excepción de techo para
  tgd_checks_v2.py declarada. #2094 abortó por ese techo y quedó registrado como abortado.
- #2096 molde génesis v2: manifiesto publicado de verdad, entrega ZIP en el padre (OBS-1), dataset
  reconciliado con reset de secuencia, vistas/manifiesto finales, ADAPTER_MIGRADOS en fundación.
  Hijo fresco **68/72**: solo quedan A01/A03/CAP-01/CAP-05 (dominio propio, sin plantillas).
- Batería final RE-EJECUTADA post-mejoras: 97/97 (log `BATERIA_V62_FINAL7.log`, sha `afddc0ef0c901637f1753945b489255f9a042a16c145d8187901361e5a3058fb`).
  GSH `d00fb3fd16f4397d575e02742fc299c4a2dbbc3fa38278fb8405b1f27970ea5b`.


## Cierre mejoras + deudas (2026-12-10, tras el lote V62)

- #2091 extraer-tree (1,36→0,92 s, huellas 89/90), #2092 familias solapadas (sandbox 5/5, 208 s),
  #2093 workers=núcleos (A/B 238→225 s sin regresión). Pycache de snapshot: descartado por medido (0,37 s/validate).
- #2095 checks de perfil agnóstico (AGENTS-NUCLEO NO_APLICA declarado con SEMILLA+MANUAL; HIJO-VERIFIED
  verifica la raíz real del hijo) — en el taller sin cambio de exigencia; excepción de techo para
  tgd_checks_v2.py declarada. #2094 abortó por ese techo y quedó registrado como abortado.
- #2096 molde génesis v2: manifiesto publicado de verdad, entrega ZIP en el padre (OBS-1), dataset
  reconciliado con reset de secuencia, vistas/manifiesto finales, ADAPTER_MIGRADOS en fundación.
  Hijo fresco **68/72**: solo quedan A01/A03/CAP-01/CAP-05 (dominio propio, sin plantillas).
- Batería final RE-EJECUTADA post-mejoras: 97/97 (log `BATERIA_V62_FINAL8.log`, sha `f9e0f2e139726572dd9306bf85891a2e8340196ec607de8cc08f94f46433428a`).
  GSH `7de57412eb31050c7db910ba1a5acc483c70c3b1c8df638ad865d282dab75533`.
