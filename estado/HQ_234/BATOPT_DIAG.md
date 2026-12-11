# BATOPT · Diagnóstico de tiempos de la batería — qué es redundante y qué se puede optimizar ganando calidad

Fecha: 2026-12-10 · Alcance: **solo diagnóstico y experimentos en copias** (`estado/BATOPT_EXP/`).
**Nada aplicado al motor.** Ningún archivo de `taller/` fue modificado. Cada cifra dice su comando.

Pregunta del Propietario: la última mejora (#2107–#2137) no movió la pared de la batería
(1046,0s en FINAL8, dentro de la banda histórica 985–1082s). ¿Qué se puede optimizar para
bajar el tiempo **sin perder calidad, mejor aumentándola**? ¿Qué procesos son redundantes?

## Resumen en una frase

Las mejoras anteriores abarataron el **interior de las funciones de validate** (11s→8,4s),
pero la batería gasta su pared en **copiar el árbol entero por prueba, lanzar un intérprete
nuevo por operación atómica y correr 8 workers sobre 4 núcleos**. El coste interno de los
checks es una minoría del tiempo de cada prueba: por eso la pared no se movió.

## 1 · Anatomía medida de FINAL8 (sin re-correr: artefacto existente)

- `11_pruebas_activas_v7_5.json` (corrida FINAL8): suma de segundos por prueba **7027,1s**,
  mediana 62,6s, máx 281,1s (P26.6), 15 pruebas >120s, 55 >60s. Pared 1046,0s con **workers=8**.
- La máquina tiene **4 núcleos** (`os.cpu_count()=4`). La corrida FINAL8 usó 8 workers
  (explícito del lanzador; el default por núcleos de `tgd_package.py` es `min(8, cpu)=4`).
- Las 10 pruebas de familia (P28.01–04, P29–P34) figuran con 0,0s en el pool porque su
  tiempo se gastó **antes**, en la pre-fase de familias (ver R4).
- Árbol `taller/`: 2152 archivos, 87.634.117 B. BD: 42.913.792 B. Motor: 258 archivos.
  Evidencia: 1081 archivos / 14,5 MB — viaja en cada copia aunque la mayoría de casos
  solo muta la BD o un archivo.

## 2 · Experimentos en copias (estado/BATOPT_EXP/, logs junto a cada script)

### E0 · Conteo dinámico por prueba — `exp0_counts.py`, `exp0b_counts.py`

Una prueba típica de la batería **no** gasta su tiempo en el ataque: lo gasta en preparar
el escenario. Contadores monkeypatch sobre `correr`/`_copia`/`_validar`, serial sin contención:

| Prueba | Pared serial | `_copia()` | Subprocesos | Resto (ataque en sí) |
|---|---|---|---|---|
| P01 | 18,4s | 1 × 7,6s (41%) | 3 × 9,6s (52%) | 1,3s |
| P06 | 6,7s | 1 × 4,2s (63%) | 2 × 1,6s | 0,8s |
| P09 | 5,4s | 1 × 3,1s (57%) | 1 × 1,5s | 0,8s |
| P26.12 | 12,3s | 1 × 10,9s (**89%**) | 1 × 0,2s | 1,1s |
| P27.13 | 37,6s | 1 × 3,0s | 10 × 33,4s (**89%**) | 1,2s |

Los 5 casos conformes (`ok=True`). La varianza de `_copia()` entre corridas es enorme
(2,9–10,9s observados en E2/E0): el coste dominante es también el más ruidoso, lo que
contamina cualquier medición de tiempos de la batería (objetivo TGD: evidencia repetible).

### E1 · Arranque de intérprete vs in-process — `exp1_startup.py` (+ `exp1_inproc.py`)

Sobre una copia desechable, `--solo F09`:

- `python -c pass`: mediana 0,051s · `import tgd_validate`: **0,369s** (una vez por subproceso).
- validate `--solo F09` en subproceso: mediana **2,182s**.
- Mismo check in-process (importa una vez, conexión nueva por repetición): 1,377s la primera
  vez (puebla cachés), **0,301–0,379s** las siguientes. Veredicto y detalle idénticos.
- **Ahorro por iteración tras importar una vez: ≈1,87s en checks clase F09.**

El subproceso repaga por caso: intérprete + import del motor (~0,42s) + conexión/validación
de manifiesto + hash de contratos. La estimación histórica «~310 subprocesos por batería»
cuadra con E0 (17 subprocesos en 5 pruebas muestreadas ≈ 3,4/prueba).

### E2 · Copia del árbol vs hardlinks — `exp2_copy.py`

- `_copia()` actual (`shutil.copytree` de 87 MB + pycache + zips): mediana **4,915s**
  (ts: 6,332 / 2,878 / 7,279 / 3,498).
- Backup sqlite de la BD sola (42 MB, API `backup`): mediana **0,24s**.
- Árbol por **hardlinks NTFS** (todo enlazado excepto BD por backup y `__pycache__` real,
  con los extras de `_copia()`: zips hermanos, excepción, registro): mediana **1,477s**
  (ts: 1,391–1,51 — varianza 5× menor que copytree).
- `validate --solo F09` dentro de la hardcopy: **VERDE** en 2,24s (mismo veredicto).
- **Peligro demostrado**: escribir in-place (`open('w')`) sobre un archivo enlazado corrompe
  el snapshot compartido (origen sacrificial pasó de `ORIGINAL` a `MUTADO`). Con el protocolo
  **unlink-first** (borrar el enlace y escribir archivo nuevo solo en los archivos que el
  caso va a mutar; BD y `__pycache__` siempre copias reales), el snapshot quedó intacto
  (mismo sha antes/después sobre un `.md` real de la hardcopy) y la copia mutó aislada.

### E3 · Escala de workers (subconjunto fijo de 6 pruebas, veredictos idénticos) — `exp3_workers.py`

| workers | Pared | CPU total (suma) |
|---|---|---|
| 1 | 49,3s | 49,0s |
| **2** | **35,2s** | 65,7s |
| 4 | 44,7s | 137,5s |
| 8 | 42,5s | 232,6s |

Más workers **no** paralelizan este trabajo: lo multiplican. Con 8 workers el CPU total se
infló ×4,7 por contención de disco/antivirus sobre copias e intérpretes simultáneos.
La corrida FINAL8 usó workers=8 sobre 4 núcleos. (Subconjunto de 6; extrapolar a las 97 es
NO_MEDIDO — ver §5.)

### E4 · Huecos de detección y coste de casos nuevos — `exp4_newcases.py`

- **Caché AST firmada (H2, #2137)**: sin dir de caché 2,85s (F09 subproceso, VERDE);
  con dir+clave frío 2,40s (90 entradas), caliente 2,02s; **entrada manipulada
  (`ast='0'*64`) → mismo VERDE** (HMAC detecta y recomputa); clave errónea → mismo VERDE
  (miss). La batería no tiene **ningún caso** de tamper de caché (la única mención de
  `AST_CACHE` en `tgd_battery*.py` es el `setdefault` del dir en parallel:49-51).
- **Check 61 UTC-EXPLICITO**: 0 menciones en `tgd_battery*.py` (sin caso adversarial).
  Plantado en copia (`fromisoformat(...).timestamp()` naive en `tgd_cache.py`):
  subproceso → **ROJO** (2,0s, rc=1); in-process → `ok=False` con detalle
  `tgd_cache.py:144: ...fromisoformat...` (fn 1,3s la primera vez en frío, 0,18–0,20s repetida).
- **TOCTOU**: 0 menciones en la batería (la detección existe en validate; ningún caso la ejerce).

## 3 · Procesos redundantes observados (con evidencia)

- **R1 · Copia integral por prueba.** Cada prueba copia 87 MB / 2152 archivos para mutar
  la BD o 1 archivo. 41–89% de la pared en las muestras E0. El snapshot ya es una copia
  desechable: las copias de ataque podrían ser ramas hardlink de él (E2).
- **R2 · Un intérprete nuevo por operación atómica.** Los snippets `_py(...)` ejecutan
  operaciones de BD de una línea vía `python -c` fresco (import + conexión por op):
  ~190 sitios `_py/_correr` entre los módulos de batería; en P27.13 son el 89% de la pared.
- **R3 · Validate completo donde la aserción es de un check.** Sitios `_validar(copia)` sin
  `solo` en `tgd_battery.py:949,989,1018` y los dos validate completos del caso P33/árbitro
  en `tgd_battery_f16.py:222,248` (la fase intermedia sí usa `--solo PATTERN` en :233).
  Cada completo cuesta ~8,5s; un `--solo` del check asertado, 0,3–2,2s. (Donde la aserción
  es VERDE-total, p. ej. el ciclo P27.13, el completo es **correcto y no se toca**.)
- **R4 · Pre-fase de familias con el pool ocioso.** f15+f16 corren en hilos antes del pool
  (~128–184s histórica f16) mientras 0 workers trabajan. Es serialización pura:
  ~15–18% de la pared FINAL8 sin paralelismo útil.
- **R5 · Workers=8 sobre 4 núcleos.** Medido en E3: empeora la pared y multiplica el CPU.
  Además multiplica la varianza (spikes de copia), degradando la repetibilidad de la evidencia.
- **R6 · Re-pagar lo ya pagado entre subprocesos.** Cada validate en subproceso repaga
  import (0,37s), conexión, hash de contratos y parseo AST que el proceso anterior ya hizo;
  la caché en memoria (árbol compartido #2115) muere con cada subproceso. La caché
  persistente H2 compensa solo parte (E4-A: 2,85→2,02s en F09).
- **R7 · Fixtures duplicados por módulo.** f15 y f16 redefinen su propio `_copia(tag)` y
  `_correr(...)` en vez de compartir los de `tgd_battery` (mantenimiento redundante; riesgo
  de deriva entre copias de familias y del pool).
- **R8 · El mecanismo más caro para las pruebas del bóker (P26.*).** 10 de las 15 pruebas
  >120s de FINAL8 son P26.x: cada escenario de token ejecuta el ciclo completo
  (nace→usa→muere→dataset) con subproceso por operación. La cobertura es distinta por
  escenario (no sobra aserción), pero el **mecanismo** se repite íntegro por escenario.

No redundante (se conserva a propósito): el control baseline VERDE antes del ataque dentro
de cada caso (es lo que da significado al ROJO posterior), la copia desechable por caso
como concepto (aislamiento), y validate completo donde se aserta el total.

## 4 · Optimizaciones propuestas (ordenadas por evidencia/riesgo, todas experimentales)

Todas requieren su slice por la puerta con sandbox² de equivalencia si el Propietario las
aprueba; aquí solo están demostradas en copias.

1. **Workers por defecto = 2 en esta máquina (o `cpu//2`), sin tocar código de pruebas.**
   E3: 35,2s vs 42,5s (W8) en el subconjunto, veredictos idénticos, y menos timeouts falsos
   (la familia f16 ya murió una vez por timeout bajo contención, #2092). Calidad: mejora la
   *medición* (menos NO_MEDIDO por contención). Costo de adopción: una constante + re-corrida.
2. **Hardcopy con protocolo unlink-first** (sustituye al `copytree` de `_copia()`):
   BD siempre por backup sqlite (0,24s), `__pycache__` siempre copia real, resto hardlinks;
   todo archivo que un caso vaya a mutar se des-enlaza antes de escribir (helper
   `copia_escribible(ruta)`). Ahorro medido: 4,9s→1,5s por copia y varianza 5× menor.
   **Guardián obligatorio**: caso nuevo que muta in-place sobre enlace y exige snapshot
   intacto (la fuga de E2 como negativa permanente). Sin ese caso, no adoptar.
3. **Worker persistente por prueba con `_py` in-process**: el worker importa el motor de la
   copia una vez por prueba y ejecuta los snippets como código en su proceso (cwd= copia,
   conexiones cerradas por op), en vez de `python -c` por op. Ahorro: ≥0,37s de
   import+arranque por op (190 sitios) y, en checks, ~1,9s por validate (E1).
   **Controles nuevos que suben la calidad**: cada lote de worker arranca con baseline del
   check VERDE y termina re-verificando baseline VERDE; si difiere, el lote es **INVÁLIDO**
   (fail-closed, no CONFORME). Hoy ese control de contaminación entre casos es gratis por
   aislamiento de subproceso; con worker persistente hay que construirlo — y construido,
   detecta una clase de fallo (contaminación de estado) que hoy ni se puede observar.
4. **Solapar familias con el pool bajo un semáforo global de procesos** (total ≤2–3
   concurrentes en esta máquina): elimina R4 sin repetir el crash por timeout medido
   a workers=8. Las familias dejan de ser pre-fase y pasan a ser pruebas P28/P29–P34
   normales con tiempo real en el JSON (hoy figuran 0,0s: telemetría ciega).
5. **Auditoría R3 sitio a sitio**: convertir a `--solo <check asertado>` los validate
   completos cuya aserción sea de un solo check (equivalencia sandbox por sitio: mismo
   veredicto del check + detalle). En f16/árbitro, las fases 0/2 pueden ser `--solo PATTERN`
   si la aserción es «no peor que la base en PATTERN», conservando un completo solo al cierre.
6. **Telemetría de la propia batería** (calidad de medición, objetivo TGD central):
   contar y publicar por prueba `_copia` ejecutadas, subprocesos lanzados y su tiempo
   (como E0) dentro del JSON de resultados. Cuesta ~20 líneas en el arnés; convierte cada
   corrida futura en evidencia de dónde va el tiempo sin experimentos ad-hoc.

### Casos nuevos que aumentan detección (presupuesto liberado por las anteriores)

Con in-process, un micro-caso cuesta 0,2–0,5s (E1/E4) en vez de 2–8s en subproceso:
cabrán decenas en el tiempo liberado. Candidatos con hueco medido:

- **UTC-EXPLICITO plantado** (check 61, 0 casos hoy): prototipo E4-B ya demuestra ROJO.
- **Tamper de caché AST + clave errónea** (superficie #2137 sin caso): prototipo E4-A.
- **TOCTOU**: mutar la BD concurrentemente durante un validate largo exige declarar
  `toctou` y ROJO (diseño; prototipo no ejecutado → NO_MEDIDO).
- **Contaminación entre casos del worker** y **fuga hardlink→snapshot** como negativas
  guardianas de las optimizaciones 2 y 3.
- Mapa de cobertura por check: de los 72 checks, solo 8 aparecen nombrados en
  `--solo/_validar` en la batería (H01, H02, NEW-01, NEW-02, CHECKPOINTS, PREFLIGHT,
  HONESTY, PATTERN); el resto se ejerce solo incidentalmente vía validate completo en
  ciclos. Una pasada de negativas dirigidas por check (plantar el defecto que cada check
  nombra) es el mayor aumento de detección disponible — y con micro-casos in-process
  cuesta segundos, no minutos.

## 5 · Proyección (modelo declarado, NO_MEDIDO en corrida completa)

Modelo sobre FINAL8 (pared 1046s, suma 7027 worker-s, W8/4 núcleos):

- Workers 2: ratio subconjunto E3 = 35,2/42,5 ≈ 0,83 → ~870s.
- Hardcopy: −3,4s CPU/copia × ~100–160 copias estimadas (conteo exacto = propuesta 6)
  ≈ −350…−550 CPU-s ≈ −180…−280s de pared a paralelismo efectivo ~2.
- In-process `_py`/validate: las muestras E0 atribuyen 52–89% de su pared a subprocesos;
  capturar solo la mitad de ese coste en el total ≈ −150…−250s de pared.
- Solape familias: hasta ~−100s si f16 deja de preceder al pool.

Combinado plausible: **1046s → ~450–650s con los mismos 97 casos** (35–55% menos), y aun
así quedando presupuesto para +30–40 micro-casos nuevos en ~15–25s. Es una extrapolación
con supuestos declarados, no una promesa: la prueba sería una corrida FINAL9 en copias
del arnés (sin tocar el motor) comparando por-prueba contra FINAL8.

## 6 · Qué NO hacer (trampas de calidad medidas o conocidas)

- **Hardlinks ingenuos**: la fuga de E2 corrompe el snapshot en silencio (falsos VERDEs/ROJOs
  según el caso). Solo con unlink-first + caso guardián.
- **Worker persistente sin controles baseline**: la contaminación entre casos pasaría
  inadvertida; el control INVÁLIDO es requisito, no ornamento.
- **`--solo` donde la aserción es VERDE-total**: degradaría la amplitud (ley vigente).
- **Más workers «por si acaso»**: medido peor en pared, CPU y varianza (E3).
- **Tocar denominadores** (97 casos, 72 checks): la ganancia debe venir del mecanismo,
  nunca de correr menos verificación.

## 7 · Artefactos de este diagnóstico

- Scripts y logs: `estado/BATOPT_EXP/exp0_counts.py`, `exp0b_counts.py`, `exp1_startup.py`,
  `exp1_inproc.py`, `exp2_copy.py`, `exp3_workers.py`, `exp4_newcases.py` (+ `.log` de cada uno).
- Este informe: `estado/HQ_234/BATOPT_DIAG.md`.
- Estado del motor: intacto (experimentos solo sobre copias temporales vía `B._copia()`).
  Para adoptar cualquier punto: slice por la puerta (sandbox² → preflight → amend → regen →
  batería de equivalencia), en el orden 1 → 6 → 2 → 3 → 5 → 4 propuesto arriba.
