# Extracción del histórico fuera del proyecto (2026-12-09)

Instrucción del Propietario: la historia es historia; extraerla a un punto manejable fuera del proyecto, sin tocar `taller\` gobernado ni entregas con recibo.

## Movimientos (rename en el mismo volumen, sin recopia)

| origen | destino | archivos | bytes |
|---|---|---:|---:|
| `C:\Users\juancarlos\TGD\sandbox\` | `C:\Users\juancarlos\TGD_HISTORICO\sandbox-20261209\` | 93.133 | 917.965.578 |
| `C:\Users\juancarlos\TGD\custodia\sandbox\` | `C:\Users\juancarlos\TGD_HISTORICO\custodia-sandbox-20261209\` | 8.944 | 490.169.153 |

Conteos medidos antes y después: **idénticos** (archivos y suma de tamaños). Verificado con `os.walk` en ambos extremos.

## Qué NO se movió
- `TGD\custodia\` (catálogos, censos, zips de resguardo): custodia vigente, se queda.
- `taller\instalador\`, `taller\08_Hijo\`, `herramientas_externas\`: espejos/fotos, intactos; se documentan como fotos en `TGD\AGENTS.md`.
- Entregas con recibo (ZIP v40/233): intactas en su sitio.

## Efecto verificado
- `Test-Path TGD\sandbox` y `TGD\custodia\sandbox` = False tras el movimiento.
- GSH gobernado intacto: `01632451…` antes y después; `tgd_validate.py --sin-diario` VERDE 72/72 en 12,57 s tras la extracción.
- Índice y constancia: `C:\Users\juancarlos\TGD_HISTORICO\README_HISTORICO.md` y el mapa rápido de `TGD\AGENTS.md`.

Nota: scripts históricos de `estado\` que citan rutas `sandbox\` relativas quedan como evidencia de su época; consultarlos desde la nueva ruta.
