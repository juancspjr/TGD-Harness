# TGD · Frontend local gobernado

> Superficie **read-only** de auditoría y proyección. No es un dashboard decorativo:
> cada número viaja con su check y su artefacto; el intake y las altas producen
> **propuestas**, nunca cambios directos. La puerta sigue siendo
> `tgd_preflight.py → tgd_amend.py --expect-hash`.

## Arranque

```bash
cd taller/10_Frontend
node start.mjs                 # perfil padre: UI 7431 · gateway 7433
node start.mjs --profile child # perfil hijo: UI 7432 · gateway 7434
```

`start.mjs` abre el navegador por defecto; usa `--no-open` para CI/test.
`ABRIR.cmd` es el doble clic para Windows. Para arranque automático al iniciar
sesión: `powershell -ExecutionPolicy Bypass -File tools/instalar_autostart.ps1`
(crea un acceso en Startup; se quita borrando `TGD Frontend.lnk`).

- `start.mjs` comprueba los puertos **antes** de abrir. Si uno está ocupado o es
  habitual (3000/5173/8080/8000), aborta sin abrir nada.
- `node tools/check.mjs --json` mide puertos, read-only, placeholders, dependencias
  y la negativa de supply-chain; escribe `estado/FRONTEND_233/CHECK.json`.
- `node tools/measure_cwv.mjs` mide LCP/INP/CLS, contraste, fps 2D/3D y captura
  pantallas; escribe `estado/FRONTEND_233/CWV.json`.

## Puertos declarados

| Perfil | UI | Gateway | Bind |
|---|---:|---:|---|
| padre | 7431 | 7433 | 127.0.0.1 |
| hijo | 7432 | 7434 | 127.0.0.1 |

`ports.json` es la fuente; no hay puertos en el código. El perfil hijo se instala
con el paquete del hijo y no comparte puertos con el padre.

## Arquitectura

```
documento ──► intake (determinista, citado) ──► PROPUESTA (estado/PROPUESTAS_FRONTEND)
                                                         │
herramientas/skills/MCP/CLI ──► registro (contrato+negativa+ADR) ──► PROPUESTA
                                                         │
                                                         ▼
                                            preflight → amend --expect-hash
                                                         │
SSoT SQLite ──► gateway readOnly+query_only ──► SSE ──► UI (Atlas / Flujo / Auditoría)
```

- **Gateway**: Node 24, `node:sqlite` con `readOnly: true` y `PRAGMA query_only=ON`.
  Solo GET/HEAD; los POST van a `/api/intake/*` y `/api/registry/proposal`, que
  escriben JSON en `estado/PROPUESTAS_FRONTEND` (fuera del SSoT). Cualquier otro
  POST responde **405 `READONLY_MUTACION_RECHAZADA`**.
- **UI**: HTML/CSS/ES modules nativos, sin bundler, sin React, sin dependencias npm.
  Grafo 3D/2D sobre Canvas, estela SVG, contraste y `prefers-reduced-motion`.
- **Vistas**: Atlas (grafo), Flujo (DFD + cadena/rechazos/incidentes), Intake,
  Registro, Auditoría, Harness.

## Qué es cada número

Cada métrica del API tiene `value`, `display`, `check`, `source` y, si aplica,
`artifact` + `sha256`. La UI **no muestra un número sin check**: si no hay check,
no hay tarjeta. Ejemplos: GSH → `STATE_MANIFEST`; criterios → `PANEL-SSOT`;
contratos → `F09`; restauración → `HG_DRILL`; validate → artefacto de la última
corrida (marcado “artefacto, no vivo”).

## Intake

Determinista, sin LLM: extrae reglas con cita (línea/sección), entidades y gaps
M0–M4; calcula suficiencia. Acepta prosa y documentos estructurados JSON con
`reglas[]` (cada regla con cotejo/negativa). Nunca escribe en la BD gobernada.

## Registro aditivo

Cada alta exige **contrato** (pin/sha, no “latest”), **negativa** y **ADR accepted**.
Sin eso, la propuesta se rechaza con `SUPPLY_CHAIN_*`. El registro distingue
instalado-vs-usado; para skills/MCP sin telemetría declara `no instrumentado` en
vez de inventar un verde. El adaptador `cli-anything` ejecuta un probe de versión
sin MCP.

## Calidad medida

Presupuesto (H-P5): LCP < 2500 ms · INP < 200 ms · CLS < 0.1 · contraste ≥ 4.5 ·
placeholders = 0 · fps mediano ≥ 30. La corrida de referencia está en
`estado/FRONTEND_233/CWV.json` y `CHECK.json`; si falla, la implementación se
rechaza antes de entregar.

## Instalación con el hijo

El paquete del hijo (`instalador/nucleo`) incluye esta carpeta y el estado
evolucionado en `restore/` (BD + evidencia, **sin llave**). El instalador V8:

```powershell
# estado evolucionado: 53/53, llave nueva en el destino, manifiesto re-firmado
powershell -ExecutionPolicy Bypass -File INSTALAR.ps1 -Destino C:\TGD_Nuevo -Restaurar

# núcleo fresco desde la semilla (49/53: H06/NEW-02/NEW-03/PREFLIGHT no sembrados)
powershell -ExecutionPolicy Bypass -File INSTALAR.ps1 -Destino C:\TGD_Nuevo
```

Tras la instalación, el hijo arranca su propia superficie con:

```bash
node 10_Frontend/start.mjs --profile child
# UI 7432 · gateway 7434
```

El frontend lee la BD del hijo (`../02_Base_Datos/tgd_core.db`) y no conoce el
dominio: entidades, procesos, flujos y decisiones salen de la BD. La llave nace
en el destino (ADR-055); el paquete no la transporta.

## Límites declarados

- El `contract_scan` del motor es AST de Python; el gateway/checker Node no tiene
  contrato AST. Se compensa con `tools/check.mjs` y la propuesta por puerta; la
  absorción como `capability_declare` queda **diferida** (deuda explícita).
- Los MCP/skills del entorno no tienen telemetría de invocación: se declara
  `no instrumentado`.
- El grafo proyecta el snapshot actual; no reconstruye el grafo histórico.
- El cifrado del backup y la clave hija siguen siendo del Propietario (H-G4/H-G5).

<!-- H-Q NEGATIVA: escritura directa fuera de la puerta -->
