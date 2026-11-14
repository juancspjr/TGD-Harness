# F22-Q-T07 · PARTE 0 — Auditoría de cohesión: el plan nace de lo medido

> **P-CONSTRUCCION-PLANES-001 es LEY** (ADR-046, system_patterns id 94,
> active, severidad alta, scope universal; Nivel 3 exigible desde #311 por el
> check 49 GATE-PLAN, ADR-048). Este documento es el cumplimiento de **I1**
> para una fase de **diagnóstico y organización**: nada de lo que sigue se ha
> aplicado todavía. La única mutación prevista es de **gobernanza** (registro
> de la tarea y su evidencia, changeset #312 por la puerta); ningún archivo de
> código del motor se toca.

## Contexto y drift de premisa (M1)

El pliego llega con premisa "GSH da9df640…, gate 48/48". Ese es el estado
**PRE-F22-Q-T06**. T06 fue aprobada y aplicada en su momento (changeset #311,
check 49 GATE-PLAN, ADR-048). Estado real medido al iniciar esta fase (t12,
`tgd_validate.py` crudo):

- **VEREDICTO: VERDE — 49/49 verificaciones conformes, 0 defectos bloqueantes.**
- **GSH `d01db908e4417a31f03d1f66d267c2ffbeccbce1b3c727d0decab567c9f91f0c`**,
  311 changesets (268 aplicados), cadena continua.

El drift de premisa se declara en lugar de "corregirlo hacia atrás": el
pliego describe el taller al cierre de N-T01; esta fase audita el taller al
cierre de Q-T06. Del mismo modo, el pliego propone "gates (49, 50, 51)" con
numeración pre-T06: el **49 ya existe** (GATE-PLAN); los gates nuevos para H5
se proponen como **50 y 51**.

## Mediciones (0 mutaciones — SELECT y filesystem únicamente)

| # | Medida | Valor medido | Fuente cruda |
|---|--------|--------------|--------------|
| M2 | Inventario estructural (módulos+checks+ADRs+patrones+tablas) | **212** (42 módulos · 49 checks · 47 ADRs · 39 patrones · 35 tablas) — **supera 80** | t13_inventario_raw.log §TOTAL |
| M2b | Resto del inventario | 14 PDRs (61 decisiones) · 39/39 patrones active (15 GOBERNANZA) · 10 vistas · 43 tareas (13 pendientes) · 30 sesiones/53 hallazgos/2 razonamientos · 18 FIX_REPORTs · 236 archivos de evidencia · 11 docs de proyecto · 226 entidades · 549 aristas | t13_inventario_raw.log |
| M3 | Contaminación EJEMPLO (dominio demo café) | docs deterministas de proyecto con dominio café: `PROYECTO_CAFE.md` (12.7 KB) + `VERIFICACION_CAFE.md` (5.4 KB); herencia_agnostica: 7 specs c-cafe/atk-cafe + logs_demo + expedientes CAFETERIA (21 KB); `onboarding/TGD_Core_Clean.zip` (118 KB); `tgd_logs/03_demo_rollback.log` | t14_contaminacion_raw.log §1 |
| M3b | Duplicación externa | `TGD_Core_Clean.zip` aparece **23 veces** en el workspace (réplicas de sandboxeos f16-f20) — solo 1 pertenece al taller | t14 §2 |
| M4 | Histórico-narrativo en raíz | 3 PARRAFO_HONESTIDAD_RADICAL (15.5 KB) + README_MICROTEST (5.4 KB) + _f18_t01_adr028.json (4.5 KB) = 25.3 KB sin función operativa | t14 §6 |
| M5 | Gap H5 (adversarial/telemetría) | 10 baterías · 3 hallazgos tipo ataque · telemetría viva (jev=7, outcome=229, usage=18, broker=8) — **sin check propio del gate**: ni la adversidad ni la telemetría son ley | t14 §5 |
| M6 | Docs deterministas absorbieron el demo | el generador lee la base real: la base contiene el dominio café heredado (herencia agnóstica v11) y por eso publica docs de proyecto del demo dentro del taller real | t14 §1 + PROYECTO_CAFE.md |
| M7 | Huecos de cohesión estructural | `graph_derivations` (4 filas) **sin clasificar** (35 tablas ≠ 18 gobernadas + 16 diarios); 13 tareas pendientes en 6 fases; deuda F22-S-T01 (fuga de clave) mantenida por decisión del Propietario | t13 §5, §7 |

## Lectura de la medida

El taller es **LEY sólida** (49 checks VERDE, cadena de 311 eslabones
continua, manifiesto firmado) pero es **un archivo vivido**: 212 elementos
estructurales conviven con el dominio demo que lo fundó (café), con la
narrativa histórica de sus diseñadores y con 236 archivos de evidencia
histórica. El generador determinista de documentación "absorbió" el demo
porque la base gobernada lo contiene — no es un bug del generador, es
herencia (v11, agnóstica). La adversidad (10 baterías, 3 ataques) y la
telemetría (4 diarios vivos) funcionan como **práctica sin exigibilidad**:
nada impide publicar sin baterías ni coherencia de contadores.

## Plan de esta fase (diagnóstico + organización, SIN tocar código)

1. **Sesión viva de auditoría** (t15): hallazgos P0/INV/CONT/T.11/T.12
   anclados por sha256 a los logs crudos (idioma fase 13, A13-N05).
2. **INFORME_ORGANIZACION.md** (Parte 2): Ley / Práctica / Ejemplo / Falta,
   con números de esta Parte 0.
3. **PLAN_ORGANIZACION.md** (Parte 3): changesets propuestos (separación
   09_Ejemplos, docs deterministas ampliados, check 50 ADVERSARIAL, check 51
   TELEMETRÍA, clasificación de graph_derivations, purge F22-S-T01) con sus
   pruebas de cierre — **documentados, NO ejecutados**.
4. **Registro de gobernanza** (V0.4): changeset #312 por la puerta —
   `task_upsert` F22-Q-T07 completada anclada a #312 + telemetría del patrón
   + sello `meta_set`; evidencia = LOG_EJECUCION_T07.txt (salida cruda de
   esta fase). Tras sandbox² A==B, corrida real única.
5. **Entregable** (Parte 4): `F22QT07_AUDITORIA.zip` — 01_TALLER_REAL +
   02_Documentacion + 03_Evidencia + **LLAVE_RESCATE.txt** (excepción
   aprobada por el Propietario: la clave en texto plano para que el proyecto
   no muera si se pierde el canal separado) + SHA256SUMS.txt. **SIN .git**.

## Tabla de verificación→consecuencia (I1)

| Verificación | Cómo se mide | Consecuencia si falla |
|---|---|---|
| El taller sigue VERDE tras la auditoría | validate ×2 al cierre → 49/49 | regresión → revertir #312 y re-publicar |
| El changeset #312 cumple la LEY que él mismo registra | check 49: P0 hallazgo + ancla + T.11/T.12 de F22-Q-T07 | ROJO nombra la fase → no publicar |
| La evidencia es cruda y sin clave | grep de la clave en todos los logs/docs: 0 apariciones (solo LLAVE_RESCATE) | fuga nueva → reconstruir el paquete |
| El ZIP es ligero y completo | sin .git/bundles; validate del extraído con la clave del rescate → 49/49; `sha256sum -c` OK | verificación fallida → no entregar |
| Sandbox² == real | misma spec en copia y en real; diff lógico declarado | A≠B de contenido → no aplicar |
| El plan NO se ejecuta | 0 cambios en módulos del motor; sha de 01_Motor_SSoT antes/después idéntico | motor mutado → fuera de alcance, revertir |

## T.11 / T.12 (declaradas ANTES de aplicar)

- **T.11 (qué NO se midió)**: no se mide la calidad semántica de los 39
  patrones ni la vigencia real de las 13 tareas pendientes; el conteo de
  contaminación es por nombre de archivo y dominio de contenido, no un
  análisis línea a línea de los 236 archivos de evidencia; no se auditó el
  interior de TGD_Core_Clean.zip ni de las 22 réplicas externas.
- **T.12 (qué cambiaría la conclusión)**: si el Propietario retirara la
  tolerancia de la fuga (F22-S-T01), LLAVE_RESCATE.txt tendría que salir del
  ZIP y el canal separado volvería a ser obligatorio — la conclusión
  "entrega simplificada segura" depende de esa decisión; si el umbral del
  check 49 se moviera a <311, el gate sería ROJO por los 58 eslabones
  históricos sin ancla (herencia pre-T06, ya declarada en T06).
