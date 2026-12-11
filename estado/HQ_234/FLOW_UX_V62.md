# Propuestas UX Flujo (analista frontend + gobernanza) — 2026-12-10

Criterio rector: **ningún número nuevo se teclea** — todo valor visible deriva de snapshot/métricas/artefactos vivos ya servidos por el gateway (`counts`, `check.artifact/sha256`, `display`), y toda etiqueta llana nombra su fuente. Lo que no se puede derivar, no se muestra como cifra.

| # | mejora | valor para quien no sabe nada | valor de gobernanza |
|---|---|---|---|
| U1 | Intro guiada en 3 preguntas en el panel de etapas (¿qué es esto? ¿cómo sé que es verdad? ¿y si miente?) | Orienta antes de enseñar el mapa; lenguaje de persona, no de sistema | Fija el contrato de lectura: evidencia con hash o no se afirma |
| U2 | Tarjetas del strip clicables a su evidencia + nombre de artefacto visible (`VALIDATE_FINAL_V62.json`) y sha en el título | Cada número se puede tocar y llegar a su prueba en un clic | Trazabilidad visible: número → artefacto → sha, sin rutas absolutas |
| U3 | Niveles del DFD con nombre llano (`N1 · Procesos`, `N2 · Procesos y módulos`…) conservando el id | El mapa técnico se lee sin diccionario previo | El id (N0..N3) sigue visible para auditoría; no se renombra el dato, solo la etiqueta |
| U4 | Tabla Procesos agrupada TGD vs otros dominios sembrados, con el criterio impreso (`P1…P9, FRONT` vs resto) | Deja de mezclar el proceso del taller con el ejemplo de bodega/caja | La clasificación es derivada del id y el criterio va escrito en la vista: auditable, no inventada |
| U5 | Etiquetas de evento en llano en la estela («cambio aplicado», «la pared dijo no», «control de sesión»…) | La película se entiende sin saber qué es un changeset | El detalle conserva código/hash/ruta recortada: la traducción no esconde la evidencia |
| U6 | Badge «N cambios sellados» con el total del snapshot | Magnitud real del sistema de un vistazo | Denominador total vivo (2104), no la ventana de la estela |
| U7 (descartada) | Contadores de etapas «totales» desde la BD en el cliente | — | **Descartada**: el gateway sirve ventana (limit); mostrar totales exigiendo otro endpoint es trabajo de backend fuera de esta tanda — se declara la ventana en la leyenda, que ya existe |

Fuera de alcance en esta tanda (declarado): tour de onboarding que tapa la cabecera (global, no de esta vista), backend del gateway (reinicio no necesario: todo es `ui/views/flow.mjs`), y totales de etapas por endpoint nuevo.
