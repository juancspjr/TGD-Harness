# LEEME · F22-Q-V8.4 Sesión 2

**Qué es:** ejecutor determinista de lo probado en S1, con la parada medida
por JEV (según el pliego). Taller canary: GSH `9cac859b4833969e555a052d…` · 509 eslabones
(16 de la fase) · validate VERDE 54/54 ×2 · paquete
`PAQUETE_COMPLETO_V8_4.zip` (sha `8153ba75…`) con GSH extraído == vivo e
`INSTALAR.ps1` + `VERIFICACION_WINDOWS.ps1` restaurados.

**La medición que gobierna todo (Bloque C):** el endpoint JEV real está
bloqueado por región aquí (401/403 medidos, 7 filas históricas
NO_DISPONIBLE). El eje quedó calibrado por canal análogo: 6/6
llamadas reales (z-ai chat, 2 criterios benigna-primera), fwd≈0.683 ·
inv≈0.383 — r1 NO complementario
(hallazgo honesto: el canal chat ≠ decisions-API). El endpoint real queda
NO_VERIFICADO aquí: **el fallback determinista manda** (Chao1 f1=18 →
N̂≈171 · mutation score 100% de lo conocido · parada RECHAZADA).

**Lo aplicado por la puerta (changesets 490→509):** ADR-071 ley 9 etapas +
9 criterios LEY9 · capabilities extractores stdlib (json/md/csv) · ventana
historia exenta · Parte 0 + T.11/T.12 + razonamiento G0..G6 · anclaje
auto-contenido de cada eslabón (patrón V8 #453) · cierre C0-C7 COMPLETO
(vistas regeneradas, manifiesto re-firmado, validate ×2, paquete, resguardo).

**Entregables:** AGENTS.md (firmada, check 7/7) · JEV_CALIBRACION.json ·
ORACULO_FALLBACK.json · LEY_PATRON_9_ETAPAS.md (12/12) ·
ATAQUE_DENOMINADOR.json (251/251 + cobertura 10.6→52.4%) ·
COVERAGE_MATRIX.json (cuota≠cobertura, 7 vacuos reales, 5 híbridos) ·
DEMO_COMPONENTE_COMPLETO.json (L1→L9) · EJECUTOR_DETERMINISTA.py
(cadena confirmada sobre taller vivo Y paquete extraído) ·
INFORME_V8_4_S2.pdf · ESTADO_PROGRESO_SESION2.json · CANDIDATOS_V_NEXT.json.

**Sesión 3 (requisitos):** re-corrido Windows del paquete V8_4 (GSH
`9cac859b…` esperado) · VERIFICACION_WINDOWS.ps1 (22 vectores W) · key JEV
operativa o el fallback sigue mandando · extractores externos como
capabilities empaquetadas.
