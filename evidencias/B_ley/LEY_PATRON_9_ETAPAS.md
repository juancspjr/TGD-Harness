# LEY DEL PATRÓN DE 9 ETAPAS · ADR-071 · F22-Q-V8.4 S2

**Qué decide esta ley:** cada fase del taller recorre las 9 etapas L1→L9 y
cada etapa tiene un criterio fallable con código propio — validado por la
herramienta de auditoría `06_Herramientas_Auditor/tgd_ley9_check.py` sobre el
expediente de la fase. Nada de esto vive en el motor: es ley + criterios +
herramienta, aplicados por la puerta.

## Las 9 etapas (criterio · negativa que la prueba)

| Etapa | Criterio | Negativa armada | Código ROJO |
|---|---|---|---|
| **L1 Diagnóstico** | read-only + hipótesis antes de medir | fase sin Parte 0, sin hipótesis | `LEY9_L1_SIN_PARTE0` |
| **L2 Alternativas** | ≥2 hipótesis con descarte medido | 1 sola hipótesis | `LEY9_L2_MONOHIPOTESIS` |
| **L3 Sandbox²** | dos copias frescas, original intacto | 1 copia + original tocado | `LEY9_L3_ORIGINAL_TOCADO` |
| **L4 Camino feliz** | la positiva funciona | positiva falla | `LEY9_L4_POSITIVA_FALLA` |
| **L5 Multi-área** | ≥1 ataque por las 7 áreas | solo 2 áreas cubiertas | `LEY9_L5_AREA_DESCUBIERTA` |
| **L6 Parada medida** | residual < ε AND piso completo | residual 0.96 (hoy) | `LEY9_L6_PARADA_PREMATURA` |
| **L7 Ejecutor** | GSH original == GSH sandbox | GSH divergente | `LEY9_L7_GSH_DIVERGENTE` |
| **L8 Alto alcance** | componente COMPLETO probado | solo la spec | `LEY9_L8_SOLO_SPEC` |
| **L9 Continuidad** | checkpoint + plan versionado | sin checkpoint | `LEY9_L9_SIN_CONTINUIDAD` |

**Batería sandbox²:** 11 corridas (1 positiva + 9 negativas + 1 limpia
intercalada) — resultado en `LEY9_BATERIA.json`. La negativa L6 es la
**propiísima sesión**: residual medido 0.96 ≥ ε=0.02 → la ley RECHAZA la
parada hoy — y eso es lo correcto (el criterio falla de verdad).

## Por la puerta: spec changeset preparada

`SPEC_LEY9.json` (decision_upsert ADR-071 + criteria_insert ×9 con cotejo
ejecutable por herramienta). Se aplica con preflight → amend sobre el taller
canary, en F8 del cierre.
