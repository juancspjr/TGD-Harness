# AGENTS.md · Workspace TGD

Este es el WORKSPACE (libre). El proyecto gobernado vive en `taller\`.

ANTES de hacer NADA:
1. Lee `taller\AGENTS.md` — la ley anclada en 3 bloques
   (invariante / derivado / dominio). Es la única fuente de verdad.
2. Para DIAGNOSTICAR usa solo herramientas read-only
   (`tgd_validate.py`, `tgd_agents_card.py --check *`).
3. Escribir dentro de `taller\` SOLO por
   `tgd_preflight.py` → `tgd_amend.py --expect-hash <GSH>`.
   Nada a mano. Los checks y anclas abortan el atajo.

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