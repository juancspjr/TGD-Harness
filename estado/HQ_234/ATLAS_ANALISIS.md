# Atlas · qué era, qué cambió y para qué sirve ahora (2026-12-11)

Vista: `http://127.0.0.1:7431/#/atlas` · Datos: grafo real de la BD
(1241 nodos · 1711 aristas medidos vía `/api/graph?scope=padre`).

## El problema (medido en el código anterior)

- El inspector mezclaba entrantes y salientes en **una lista plana truncada
  a 12** (`edges.slice(0,12)`): sin dirección no se sabe si un nodo
  *depende de* otro o es al revés. Para un cambio, eso es justo lo que
  hay que saber.
- No existía el **impacto transitivo**: cuántos nodos quedan alcanzados
  si este nodo cambia (un hub como `tgd_contract_scan.py` tiene 15
  dependientes directos y 182 en cadena).
- La búsqueda solo filtraba el canvas: había que encontrar el nodo a
  ojo para abrir su ficha. Sin enlace directo por nodo.
- La procedencia citaba «validate 70/70» (rancio; hoy son 72 checks).

## Lo que el agente necesitaba y no tenía

La **obligación ya existía** en la puerta: `tgd_preflight` rechaza toda
spec cuyo `impacto.nodos` no sea la respuesta completa del grafo
(ADR-031). Lo que faltaba era el **camino rápido y obligatorio de
cumplirla antes de escribir nada**: el agente debía reconstruir el
impacto a mano (consultas SQL ad-hoc, lentas y omitibles).

## Lo introducido (gobernado)

1. **`tgd_deps.py`** (#2148): `python3 -B 01_Motor_SSoT/tgd_deps.py <nodo>`
   responde en **0,18s** (medido, mediana de 3) con INFERIORES
   (de qué depende), SUPERIORES (quién depende de él: directas +
   transitivas — eso va entero en `impacto.nodos`) y HORIZONTALES
   (co-dependientes). Idéntico al SQL directo en 3 nodos de prueba;
   nodo inexistente → exit 2 con candidatos. Solo lectura.
2. **Tarjeta de arranque** (`tgd_agents_card.py`, regenerada en #2148):
   la sección Comandos ordena correr `tgd_deps` **antes** de escribir
   la spec. Cadena obligatoria resultante:
   tarjeta → `tgd_deps` (0,2s) → spec con impacto completo → pared de
   preflight que rechaza lo incompleto. Sin atajo: saltear el paso 1
   solo hace el paso 3 más lento, no evitable.
3. **Inspector del Atlas por dirección** (#2155): `depsOf()` en el
   frontend clasifica salientes/entrantes/transitivos/horizontales
   con la **misma semántica que el CLI** — verificado contra el grafo
   real: `tgd_battery.py` da 8 salientes, 13 entrantes y 182
   transitivos en **ambas** superficies. Botón **«para el agente»**
   que copia el comando `tgd_deps.py <nodo>`.
4. **Abrir por teclado y por enlace**: Enter en la búsqueda enfoca y
   abre el nodo; `#/atlas?nodo=<id>` abre directo en ese nodo
   (p. ej. para pegar en una tarea o en el chat con el agente).

## Uso recomendado

- **Agente, antes de tocar un archivo:** `tgd_deps.py <archivo>` y
  citar sus SUPERIORES en el impacto. Si el nodo no existe, el exit 2
  con candidatos evita inventar nombres.
- **Persona revisando un cambio:** abrir `#/atlas?nodo=<archivo>` y
  mirar «dependen de él» + transitivos: ese es el radio de explosión.
- **Enlace en tareas/issues:** el deep-link lleva al nodo exacto, no
  a «el mapa en general».

## Qué falta (declarado, no escondido)

- Las familias f15/f16 no aparecen en la telemetría de tiempos del
  panel de batería (sus segundos figuran ~0 por la caché de corrida):
  el Atlas sí las muestra como nodos, pero su coste no se ve por prueba.
- `depsOf` en el navegador trabaja sobre las aristas cargadas en la
  vista (todas las capas del payload del grafo); el CLI trabaja sobre
  la BD completa. Hoy coinciden en el nodo probado (182=182); si el
  gateway alguna vez pagina el grafo, habrá que re-validar el cruce.
- El dominio Rust en el Atlas espera al extractor de
  `RUST_DOMAIN_EVAL.md` (prototipo medido, sin aplicar).
