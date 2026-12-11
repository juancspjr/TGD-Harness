# TGD — Gobernanza de datos para talleres auditables

> **Cada número con su prueba. Cada cambio por la puerta.**
> Esta es la presentación humana del proyecto. La verdad vive en la base de
> datos (`taller/02_Base_Datos/tgd_core.db`) y en la interfaz local: si algo
> de este documento discrepa con la pantalla, manda la pantalla.

TGD es un taller de gobernanza: los datos, las decisiones y el código de un
proyecto quedan registrados en una base SQLite única (SSoT), y **nada cambia
sin pasar por una puerta** que revisa la propuesta antes de aplicarla.
El motor es Python (solo biblioteca estándar); la interfaz es local y de
solo lectura; los proyectos hijos nacen con el mismo motor y trabajan su
propio dominio (hoy: Python, Rust, Go; mañana, cualquier lenguaje o
framework que se enchufe por el mismo patrón).

## Arranque en 60 segundos

```bash
# 1) Comprobar la salud (validate es el juez; debe dar VERDE 72/72)
cd taller
python -B 01_Motor_SSoT/tgd_validate.py | tail -3

# 2) Antes de tocar nada: ¿de qué depende lo que voy a cambiar?
python -B 01_Motor_SSoT/tgd_deps.py <archivo-o-nodo>

# 3) Levantar la interfaz (UI 7431 · gateway 7433, perfil padre)
cd 10_Frontend
node start.mjs
#   http://127.0.0.1:7431/#/atlas    el mapa del grafo
#   http://127.0.0.1:7431/#/session  qué está pasando, con fuente
#   http://127.0.0.1:7431/#/flow     el camino de un cambio
#   http://127.0.0.1:7431/#/audit    cada número con su check
```

## La puerta (así entra todo cambio)

```
propuesta → tgd_deps (dependencias) → preflight (revisa) → amend --expect-hash (aplica)
                                                    ▲
              sandbox en copia (equivalencia) ────┘   batería + faro (prueban)
```

- **Sin puerta no hay cambio**: ni SQL directo sobre tablas gobernadas, ni
  archivos editados «a mano» en `taller/`.
- **El impacto se declara completo**: la spec debe citar a todos los nodos
  que dependen de lo que toca. `tgd_deps.py` lo calcula en ~0,2s
  (superiores / inferiores / horizontales).
- **Nada se amnistía**: un `ROJO` se corrige en su causa o queda declarado
  como deuda con dueño y motivo. Los abortos quedan registrados, no borrados.
- **La evidencia manda**: cada veredicto cita el artefacto y su sha256.
  Un número sin check no se muestra.

## Qué mirar en la pantalla (en 2 minutos)

| Vista | Para qué sirve |
|---|---|
| **Atlas** | El grafo vivo: busca un nodo y mira *de qué depende*, *quién depende de él* (directo y en cadena) y sus pares. El botón «para el agente» copia el comando de dependencias. Enlace directo: `#/atlas?nodo=<id>` |
| **Sesión** | Qué está pasando ahora, con fuente: eventos, etapas del flujo (nivel 1 y mapa nivel 2), decisiones, rechazos y métricas — incluida la configuración de JEV sin secretos |
| **Flujo** | El camino de un cambio paso a paso y la **batería adversarial**: cada prueba ataca una copia desechable y exige que la mentira dispare; las columnas *copias/subprocs.* muestran el coste real de cada caso |
| **Auditoría** | Cada número con su check y su artefacto: incidentes reconstruibles, negativas que disparan, glosario completo, razonamiento de cada prueba, necesidades y el censo de propuestas (paginado) |

## La batería y el faro (la parte honesta)

- **Batería adversarial**: 102 casos (al cierre de esta revisión; el número
  vivo está en la pantalla de Flujo). Cada caso ataca una **copia** del
  taller y debe dar ROJO por la causa exacta que nombra.
- **Faro (0.9809 publicable)**: índice compuesto con puerta dura — solo es
  «publicable» con validate, batería y juez **en el mismo GSH**. Por eso
  cada cambio nuevo lo deja en 0.0 hasta recertificar: no es una caída,
  es el certificado pidiendo su corrida. El procedimiento son ~15 min.
- **Sin tokens/coste**: no hay fuente gobernada de consumo de IA, así que
  la pantalla dice «sin dato» en vez de inventar números.

## Dominios: Python, Rust, Go… y la puerta abierta

El núcleo de gobernanza es Python, pero el **dominio** de cada hijo puede
ser otro lenguaje. El ancla por perfil (declarada por el propio hijo en su
puerta) contrata los archivos del dominio con un hash de superficie y los
deriva al grafo: desde entonces F09 vigila su drift, OBS-2 su derivación,
y Atlas/`tgd_deps` los ven como un nodo más.

Añadir un lenguaje o un framework (React, Astro, Svelte, Solid, Vue, Swift…)
es el mismo procedimiento de tres piezas, ya probado con Rust y Go:

1. un **extractor** `tgd_<lenguaje>_extract.py` (stdlib) que extrae items,
   aristas y hash de superficie;
2. una **capacidad declarada** en probación (`CAP:EXTRACTOR_<LANG>_STDLIB`);
3. un **caso de batería** permanente que dispara cuando el extractor deja de ver.

La UI de este taller es vanilla sin build, a propósito: ningún framework se
impone al núcleo; cada hijo elige el suyo por su perfil. Para el trabajo
web con agentes se usa **Modern Web Guidance** (skill oficial de Chrome)
como criterio, y **A2UI** queda evaluado como contrato agente→superficie
para hijos que quieran pantallas generadas. Detalle y límites en
`estado/HQ_234/FRONTEND_STACK_EVAL.md` y `RUST_DOMAIN_EVAL.md` /
`GO_DOMAIN_EVAL.md`.

## JEV (juicio externo consultivo)

Las decisiones pueden pedir un segundo parecer (`tgd_jev_api.py`):
proveedor/modelo/endpoint están **gobernados en la BD** (`JEV_PROVEEDOR`,
`JEV_MODELO`, `JEV_ENDPOINT`); la llave vive **solo en el entorno**
(`TGD_JEV_API_KEY` o `OPENROUTER_API_KEY`), jamás en archivos. Sin llave,
JEV responde `JEV_NO_DISPONIBLE` y la spec sigue —el piso determinista
(preflight) ya la validó—, pero ese «seguir» queda registrado, no disimulado.

## Estado vivo (foto al 2026-12-11 — verifica siempre en la UI)

- Grafo: ~1259 nodos (entidades, procesos, decisiones, referencias), aristas `usa` derivadas de contratos.
- Batería: 102/102 conformes · Validate: 72/72 VERDE · Faro: 0.9809 publicable.
- Hijos: el molde (`taller/instalador/nucleo`) está sincronizado con el motor
  vivo; el hijo real de prueba **no está arrancado** (sin orden del Propietario
  no se enciende ningún hijo).
- Documentación autogenerada (vistas del paquete): `taller/03_Documentacion_Vistas/`
  — ADRs, PDRs, DFDs y estado de la BD. Esta portada las resume; no las reemplaza.

## Límites declarados (sin maquillaje)

- El respaldo cifrado y la custodia de llaves son decisión del Propietario
  (riesgo aceptado registrado para el respaldo en claro; copia de custodia
  del hijo hecha, simulacro de restauración pendiente).
- El extractor Rust no expande macros ni proc-macros; el de Go no compila
  (sin toolchain en esta máquina) y recorre todos los build tags.
- El árbol git conserva miles de entradas históricas sin rastrear: la BD es
  el registro limpio; git es el transporte.

---
*La ley completa (9 prohibiciones, las 7 puertas, regla de parada) está firmada
en `taller/AGENTS.md`. La tarjeta de arranque la regenera
`06_Herramientas_Auditor/tgd_agents_card.py` en cada cierre.*
