# H-Q · cierre F22-Q-V61 (escritura gobernada, patrón, registro, cobertura)

GSH vivo: `bf62e1ad1a3a86c224b8d49c69cb4d50f78c8ebd7041df67bcff056e19281556`
Validate: **VERDE 71/71** (`estado/VALIDATE_HQ12.json`)
Faro: **0.9809 · VERDE** (`estado/HQ_234/regresiones/faro_final3.json`)
Batería: **97/97 conformes** (`estado/BATERIA_HQ_POSTDICT.log`, sha256
`b7dd95deb7fd24d15fe788f18521103d5fe985673ab73e44e69fb927e2168fb2`; copia
anclada por #2018 como `BATERIA_HQ_UI_PRE.log`)
Build: `estado/EMPAQUETADO_N/tgd_fresco_bf62e1ad1a3a.zip` · sha256
`5aafb8033a873ade…` · reconstrucción reproducible (`BUILD.json`) ·
**NO es entrega**: sin recibo externo nuevo (OBS-1 / prohibición 9).

## Veredictos

- **H-Q1 (cazar/escribir fuera de la puerta) · CERRADO.** `TALLER_WRITE_GOVERNED`
  compara los 63 archivos de `10_Frontend` contra la baseline gobernada en
  `store_records` (#1988) más correcciones `file:<ruta>` con sha y changeset.
  Copias de batería NO aplican. Negativa controlada: escritura directa en
  `10_Frontend/README.md` → `estado/HQ_234/NEGATIVA_VALIDATE.json`
  **ROJO 70/71**, detalle `1 archivo(s) con delta sin changeset:
  10_Frontend/README.md`.
- **H-Q2 (corregir o revertir, nunca amnistiar) · CERRADO.** El delta se
  gobernó por la puerta en #2011 (`store_record_upsert
  file:10_Frontend/README.md` con sha `22fd5009…` + changeset + batería), no
  se borró el hallazgo. #2012 añadió la arista de la decisión; #2013 retiró el
  contrato duplicado del check; #2016 decayó las aristas obsoletas. Tras cada
  corrección se volvió a validar; cierre VERDE 71/71.
- **H-Q3 (etapa agnóstica de análisis de patrones) · CERRADO.**
  `GET /api/patterns?scope=parent` expone los pasos (propuesta → extracción
  AST → validación → revalidación → absorción) con censo vivo: 12 formas, 8
  propuestas, 12 validaciones. La etapa no copia el dominio del padre.
- **H-Q4 (registro inteligible con evidencia de invocación) · CERRADO con
  distinción honesta.** `GET /api/registry?scope=parent`: resumen
  `gobernadas 23 · instaladas 21 · usadas 16 · entorno 8 · instrumentados 26 ·
  no instrumentados 5 · probados_ahora 3 · sin_evidencia_uso 0 · sin_contrato 13`.
  `invocaciones: 0`: ninguna skill/MCP se declara «usado» sin
  `timestamp + sha` de invocación parseada. Instalado ≠ usado ≠ instrumentado.
- **H-Q5 (nivel 2 con cobertura total de procesos) · CERRADO.**
  `GET /api/process-coverage?scope=parent`:
  `declarados 40 · mostrados 40 · aristas de proceso 12 de 1614 · flujos 113`.
  Sin subconjunto dibujado a mano: las aristas se derivan de
  `dependencies`/`flows`.
- **H-Q6 (cierre reproducible) · CERRADO.** Validate 71/71, batería **97/97
  fresca al GSH vivo**, faro 0.9809 y build reproducible. El timeout previo
  no era un colgado de f16 (aislado: 6/6 en ~30 s): era el límite de 900 s del
  shell. La batería intermedia dio 93/97 porque `tgd_dict_check.py` estaba
  modificado sin `contract_sync` y la copia no podía firmar el manifiesto;
  #2017 gobernó ese cambio y la corrida limpia dio 97/97. `GATE_CHECKS_2017.json`
  y `PACKAGE_FINAL.out` están re-anclados al GSH vivo.

## Cadena gobernada (todo por `tgd_preflight → tgd_amend --expect-hash`)

| changeset | contenido |
|---|---|
| #1988 | baseline `tgd_taller_write` (63 hashes) |
| #1994 | ADR-HQ-CHECK, capability, contratos, entidades, aristas, flujo, tareas |
| #1995 | corrección de 6 ROJOS: token de flujo, writer, nodo huérfano, OBS-2 y evidence adversarial |
| #2002 / #2009 | árbitro de patrones: marca y re-extrae forma con drift de hash |
| #2010 | forma gobernada de `entity_retire` + re-anclaje del extractor |
| #2011 | negativa gobernada (sha del delta + changeset + batería) |
| #2012 | arista `autoriza` de la decisión del delta |
| #2013 | retiro del contrato duplicado; módulo propio `tgd_taller_write_gate.py` |
| #2016 | deprecación de las dos aristas `usa` del módulo retirado |
| #2017 | exención de registros JSON estructurados en la amnistía §9 (`contract_sync`), con batería 97/97 fresca |
| #2018 | cuatro archivos de UI/gateway gobernados por sha: zona horaria, fuente única de necesidades, branches completos, diff honesto y regex de batería |

Abortos leídos como spec: #1989–#1993, #1996–#2001, #2003–#2008, #2014/#2015,
el reintento de #2017 por `PREFLIGHT_BATTERY_LOG_AUSENTE`, y
los reintentos de #2011/#2012 por `PREFLIGHT_BATTERY_LOG_REUTILIZADO`,
`TASK_CHANGESET_NO_APLICADO`, `RUTA_PROTEGIDA` y límites de contrato. Cada aborto
se corrigió con una spec nueva, nunca con reintento ciego del mismo par.

## Incidentes y deudas declaradas

1. **Verificación insuficiente (H-O)**: `estado/HO_234/HO.json` documenta el
   hallazgo «leyendo estado…» por `/api/session?limit=8000`; se midió 879 ms
   con 6 pruebas y se admitió como verificación insuficiente, no se ocultó.
2. **ROJO adversarial autoinfligido (#2012)**: la spec declaró un módulo
   contratado sin enlazar `battery_proof` al estado. No se amnistió: se retiró
   el contrato duplicado que lo hacía visible (#2013) y se deprecaron las
   aristas obsoletas (#2016), con decisión, hallazgo `test` y batería anclada.
   La batería fresca intermedia (93/97) se debió a `tgd_dict_check.py` sin
   `contract_sync`, no a una regresión funcional; #2017 la gobernó y la
   corrida limpia dio 97/97.
3. **E2E parciales**: `hm_measure.mjs` choca con el checkbox deshabilitado de
   `N-DRILL-EDAD` (guard read-only: correcto, no se fuerza); `hl_measure.mjs`
   da `ECONNRESET` intermitente del gateway; `ho_measure.mjs` primer intento
   5/6 (`H_O5` falso por build stale) y reintento_timeout de UI. El build ya
   está fresco y reproducible; los e2e se reportan **NO_VERIFICADOS**, no VERDE.
4. **H-G4/H-G5 siguen abiertas**: backup con contraseña/HSM y custodia externa
   de la llave del hijo no resueltas.
5. **H-C5a tokens/costo inactivo por D-3**; skills/MCP «no instrumentados»
   salvo evidencia estructurada de invocación.

## Regla sostenida

SSoT de solo lectura desde la UI: los cambios pedidos por chat/UI entran por
`/api/intake/chat` como propuestas, nunca como escritura directa. Toda escritura
en `taller/` se compara contra baseline gobernada; sin changeset queda ROJO
hasta gobernarse con spec + `battery_proof` o revertirse y registrarse como
incidente.

## Seguimiento de la UI observada por el usuario (cierre #2018)

- **Zona horaria**: `ui/ui.mjs` ya usa `Intl.DateTimeFormat` con la zona
  detectada por el navegador (`America/Caracas` en este equipo); la UI muestra
  `inactiva · último artefacto hace N s · America/Caracas` y el reloj se
  recalcula cada segundo en el cliente. La fecha `2026-12-04 23:27` era real
  (UTC de una negativa antigua), no un desfase de zona.
- **Necesidades**: el tablero ya proyecta `needs.json` + `needs.observation.json`
  en una sola fuente: 14 tarjetas (7 propuesta, 1 en puerta, 0 aplicada,
  6 verificada). Aplicada queda vacía porque no hay tareas activas: no se inventa.
  La negativa que antes se mostraba como "último paso" ya se conserva en los
  pasos pero no cuenta como avance.
- **Branches**: el timeline usa el catálogo completo (`snap.branches`, 524)
  en vez del recorte a 600 eventos; se pintan 40. Las fechas siguen siendo
  las reales del último razonamiento registrado (2026-12-04): no hay branches
  nuevos y no se inventan.
- **Antes/después**: los eventos de sesión/propuesta muestran su procedencia
  real (`id`, `tipo`, `fuente`, `sha`) y los hallazgos muestran `antes/después`
  de `audit_findings`. La lista de incidentes reconstruibles sí existe (80 en
  la vista).
- **Batería en Auditoría**: el parser acepta `BATERIA` y `BATERÍA`; el check
  `ADVERSARIAL-VERIFIED` pasa a GREEN leyendo el sha real de
  `estado/PACKAGE_FINAL.out`. No se fuerza verde: solo se normaliza el acento.
- **e2e**: `hl` 12/12; `hm` con heurística UX 1/1 y único `H_M3`
  NO_VERIFICADO porque la puerta no ha declarado viabilidad de ninguna
  necesidad (no se fabrica un plan); `ho` con build reproducible y paquete
  fresco, con verdicts sujetos a carreras SSE ya documentadas;
  `encoding_scan` VERDE, 0 mojibake. Evidencia: `estado/HQ_234/regresiones/ui_fix.json`.

## Escalamiento pendiente del Propietario

`estado/ESCALAMIENTO_PROPIETARIO_HQ.md` solicita decisión escrita sobre
H-G4 (backup cifrado/HSM), H-G5 (custodia externa de la llave hija) y H-C5a
(telemetría de tokens/coste con contrato). Mientras no haya respuesta, siguen
en **NO_VERIFICADO**; el agente no inventa contraseña, llave ni número de uso.

## Auditoría externa tratada como hipótesis (cierre #2059/#2060)

- **Hipótesis «faro 0.0 / batería desalineada»**: refutada en el estado vivo
  (faro 0.9809, batería y juez al GSH actual). Era un eco de `FARO_HA.json`,
  artefacto histórico mezclado con copias de diagnóstico.
- **AGENTS stale**: sí era real. Se regeneró el bloque derivado y se re-firmó
  con C2 (firma+MANIFEST); `AGENTS-CONFORME`, `STALE`, `NUCLEO` y `DOMINIO`
  en VERDE. El mensaje «sin BLOQUE_DERIVADO» salía de invocar el check desde
  la raíz del workspace en vez de `taller`.
- **Nivel 2 sin ramas**: causa real, `audit_reasoning` no tiene `process_id`;
  524 branches globales, 0 atribuibles a los 11 procesos N2. No se inventó
  ninguna relación: la UI muestra el censo y `sin vínculo declarado`, y N2
  deriva `autoriza` de los módulos `implementa` con `refs_nivel1` reales.
- **Correcciones documentales por la puerta**: PROMO_HUB 24→28 reglas y
  eliminación del script `fixtures.mjs` inexistente en tres `package.json`.
- **Deudas**: 9 abiertas y 2 techos del faro no se cerraron: sus condiciones
  son externas (llave/HSM/contrato Node) o permanentes. Detalle en
  `estado/DEUDAS_Y_RIESGOS_234.md`. Propuestas citadas: `estado/PROPUESTAS_CONSUMO.json`.
