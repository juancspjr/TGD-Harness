# Evaluación · Frontend para hijos: React / Astro / Svelte / Solid / Vue, Modern Web Guidance, A2UI y Liquid Glass/Xcode agéntico

Fecha: 2026-12-11 · Fuentes vivas consultadas: Context7 (docs oficiales
React/Astro/Svelte/Vue/Solid) y web oficial (Chrome for Developers,
a2ui.org, Apple WWDC26). Prototipo: `estado/BATOPT_EXP/sandbox_frontproto.py`.
**Nada migrado en el frontend del taller** (sigue vanilla sin build, por diseño);
esto evalúa las opciones para **perfiles de hijo** y deja el patrón abierto.

## Modern Web Guidance (Google Chrome) — adoptado como criterio

Skill oficial de Chrome para agentes (v1.0, 2026-11): «MANDATORY: Execute
FIRST for all HTML/CSS and clientside JS tasks». Se instala con
`npx modern-web-guidance@latest install`; su CLI se probó en esta máquina
(`search "responsive data table"` devolvió guías reales; `retrieve
"responsive-table"` recuperó la guía completa). Sus evals publicadas
reportan +37 puntos porcentuales de adherencia a buenas prácticas web
frente a agentes sin la guía (Chrome/Firefox/Edge, datos Baseline).

**Aplicado ya, medido**: slice #2163 llevó sus tablas a la guía
(caption, región con tabindex, `scope`, sticky, container queries),
con contraste antes/después registrado. Recomendación: que todo slice
frontend futuro declare en su spec qué guías consultó (search→retrieve)
como parte de la evidencia — es el equivalente web de `tgd_deps`.

## A2UI (Agent-to-User Interface) — el patrón que ya vivimos, formalizado

Protocolo abierto de Google (v1.0 estable, spec 2026-06-08): el agente
emite JSON en streaming (`createSurface`, `updateComponents`,
`updateDataModel`, `deleteSurface`, llamadas a funciones tipadas por
catálogo) y el renderer dibuja componentes nativos; transporte agnóstico
(MCP/A2A/AG-UI/SSE). Es, en esencia, lo que TGD ya hace a su manera:
superficies (Flujo/Atlas/paneles) alimentadas por artefactos del agente
con datos declarados y sin-dato honesto.

Encaje evaluado: A2UI sirve como **contrato de renderer para hijos**
(cada hijo publica su catálogo de componentes; el agente compone la
superficie dentro de límites verificables) sin tocar el motor. No se
adopta como dependencia hoy: primero se gobierna el extractor/catálogo
por perfil, igual que Rust/Go.

## Frameworks (para perfiles de hijo, no para el taller)

| Framework | Modelo (docs vivas) | Build | Lectura para el extractor | Uso razonable en un hijo |
|---|---|---|---|---|
| **React** | Componentes + hooks; Virtual DOM | Sí (bundler) | Componentes `fn`/`const` en mayúscula + hooks `use*` contables por regex/AST ligero | Apps ricas interactivas; ecosistema mayor; coste de build/cadena de suministro |
| **Astro** | Server-first, islas interactivas, salida `static` por defecto (docs oficiales) | Sí (build estático) | Frontmatter + tags de componentes usados e imports | Sitios de contenido/docs con islas; mínimo JS por defecto |
| **Svelte 5** | Compilador a JS vanilla; runas `$state/$props/$derived` (docs: transforman a señales `$.state/$.get/$.set`) | Sí (compilación por archivo) | Runas y `$props()` son marcas textuales estables | UI reactiva con poco runtime; compilación por archivo facilita el extractor |
| **SolidJS** | DOM real sin Virtual DOM, reactividad fina (`createSignal`, efectos) | Sí (compilación JSX) | Primitivas `create*` contables; componentes como funciones | Rendimiento fino sin VDOM; API parecida a React (migración conceptual) |
| **Vue 3** | SFC con Composition API; `defineProps`, `computed/ref` | Sí (SFC compiler) | `defineProps`/`defineEmits` + script setup | Adopción progresiva; un `.vue` = una unidad declarativa clara |

**Prototipo medido** (`sandbox_frontproto.py`, muestras por construcción):
un contador stdlib por framework encontró los componentes/hooks/runas
esperados en los 5 (React 2/2, Svelte runas 2, Vue props+ref/computed,
Astro tags+imports, Solid createSignal/Effect). Limitación honesta: sin
AST real, JSX complejo degrada; el patrón correcto es el de Rust/Go
(extractor por framework con límites declarados), no regex universal.

## Xcode agéntico + Liquid Glass — ámbito Apple, no web

- **Liquid Glass** (WWDC26): el nuevo lenguaje de diseño de Apple
  (materiales translúcidos, difusión de contenido, bordes oscurecidos;
  en Xcode 27 la migración es obligatoria al recompilar). Es **diseño
  nativo de Apple/SwiftUI**, no una tecnología web: en un hijo web solo
  cabe como referencia visual (glassmorphism en CSS), nunca como
  dependencia. Su lectura para TGD es la misma puerta: si un hijo declara
  dominio Apple/Swift, su extractor y su guía visual son los propios de
  ese perfil.
- **Xcode agéntico** (Xcode 26.3→27): agentes dentro del editor con
  herramientas de preview/simulador, MCP, plugins con skills y
  especialistas (SwiftUI, accesibilidad, tamaños) integrados; el agente
  trabaja con plan, ve diffs y artefactos. Es el análogo de nuestro
  ciclo tarjeta→deps→puerta para el dominio Apple: la gobernanza de un
  hijo Swift se apoyaría en el mismo patrón (extractor + criterios +
  batería), apoyándose en las skills del propio Xcode.

## Recomendación (puerta abierta, sin imponer nada al taller)

1. **El taller no migra**: su UI vanilla sin build es parte de su
   identidad (sin cadena de suministro JS, servida tal cual). Los
   frameworks se evalúan **por perfil de hijo**.
2. **Patrón único para cualquier stack futuro**: el hijo declara en
   `DOMINIO_EXTRAER_RAICES` su raíz y lenguaje (`rust`, `go`, y mañana
   `tsx-react`, `vue`, `svelte`, `astro`, `solid`, `swift`…); cada
   lenguaje = un extractor `tgd_<lang>_extract.py` + capacidad en
   probación + caso de batería. El ancla (#2162) ya hace el resto
   (contratos, grafo, drift, Atlas).
3. **Modern Web Guidance como criterio obligatorio** de todo slice
   frontend (buscar guías antes de escribir UI), igual que `tgd_deps`
   para dependencias.
4. **A2UI como contrato de renderer** cuando un hijo quiera superficies
   generadas por agentes: catálogo propio del hijo, mensajes v1.0,
   render nativo del stack elegido. Evaluar con un hijo real antes de
   gobernarlo.
5. **Liquid Glass/Xcode**: solo aplican si un hijo declara dominio
   Apple/Swift; para web quedan como referencia visual opcional.

### Veredicto en una línea
El taller no necesita un framework; necesita que **cualquier** framework
de un hijo entre por la misma puerta (extractor + capacidad + ancla),
con Modern Web Guidance rigiendo la calidad web y A2UI disponible como
contrato agente→superficie cuando un dominio lo requiera.
