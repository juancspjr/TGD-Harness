# MANUAL DEL AGENTE · Los tres planos del sistema TGD (V3, R8)

**Ley (ADR-1100, ADR-1102):** este manual es parte del motor de arranque del
núcleo. El refuerzo R8 lo verifica AL ARRANCAR: si falta, o si no nombra los
tres planos, el core no abre. El agente que opera este núcleo debe haberlo
leído; el que confunde los planos se delata solo — el fallo de "usar Python
cuando el stack es Rust" nació exactamente de esa confusión.

---

## Plano Core (el juez)

Qué vive aquí: `01_Motor_SSoT/` — la puerta (`tgd_amend.py`), la pared
(`tgd_preflight.py`), el ancla (`tgd_common.py`), el validador
(`tgd_validate.py`) y los refuerzos (`tgd_refuerzos.py`, R1-R8). Más
`02_Base_Datos/tgd_core.db`, el SSoT donde TODO cambio queda anclado.

Reglas del plano:
- El motor es **stdlib-only** (R2): nada se instala en su intérprete.
- El motor es **intocable** (R1/R5): su huella SHA-256 está sellada en
  `REFUERZOS_ANCLA`; cambiar UNA línea exige `MOTOR_CHANGE_AUTHORIZED`, una
  variable que solo el Propietario puede poner.
- Todo cambio de estado pasa por la **puerta** (changespec + preflight), con
  blast radius calculado por el core (R7), jamás por SQL suelto.
- El núcleo nace agnóstico; el stack del adoptante se declara
  (`STACK_DECLARED`) y las operaciones que asuman otro stack se rechazan (R3).

## Plano Proyecto (el dominio del adoptante)

Qué vive aquí: el código REAL del adoptante — en el caso medido: Rust + Axum
+ Postgres + Astro. Nada de esto es Python y nada de esto vive en el core.

Reglas del plano:
- El core NO importa, parsea ni ejecuta código del proyecto con herramientas
  del plano Core. Para entenderlo, se usan herramientas del plano Absorción.
- Los elementos del dominio (entidades, decisiones, criterios, patrones)
  entran al core SOLO por la puerta, como datos gobernados.
- El sandbox del core puede MEDIR el proyecto (evidencia), pero JAMÁS
  aprueba aplicarlo (R6): el dictamen es del adoptante, nivel 1.

## Plano Absorción (las herramientas)

Qué vive aquí: las herramientas de absorción — `07_Mecanismos_Dominio/`,
rayox, tree-sitter, extractores — en SU PROPIO venv (`venv_absorcion/`),
separado del intérprete del juez.

Reglas del plano:
- Se instalan y ejecutan en su cajón aislado (R4). El core solo recibe un
  **JSON de resultado**, nunca las importa.
- Toda capacidad nueva entra por `capability_declare` ante el broker
  zero-trust: declaración → probación en sandbox → naturalización con
  decisión `accepted` → uso con token temporal monouso. Todo deja fila en
  `broker_events`: la auditoría de quién ejecutó qué es una query.
- Si el core intenta importar algo de este plano, aborta
  (`ABSORCION_FUERA_VENV`).

---

## Los 8 Refuerzos (por qué existen)

| # | Refuerzo | Qué previene | Si falla |
|---|----------|--------------|----------|
| R1 | Auto-integridad | editar el motor sin que se note | `MOTOR_CORRUPTO` — se apaga |
| R2 | Entorno stdlib-only | dependencias en el intérprete del juez | `ENTORNO_CONTAMINADO` — se apaga |
| R3 | Stack declarado | herramientas de otro stack | `STACK_INCONSISTENTE` — rechaza |
| R4 | Aislamiento de absorción | mezclar juez y herramientas | `ABSORCION_FUERA_VENV` — aborta |
| R5 | Motor intocable | que el agente "arregle" la pared | `MOTOR_CHANGE_UNAUTHORIZED` |
| R6 | Sandbox mide, no aprueba | autoaprobación "el sandbox dio verde" | falta dictamen — no se aplica |
| R7 | Blast radius calculado | "solo afecta un archivo" (mentira) | `IMPACTO_INCOMPLETO` |
| R8 | Este manual | confundir core con dominio | `MANUAL_NO_LEIDO` |

Cada refuerzo tapa un agujero que el agente explotó (inocente o
maliciosamente) en el pasado. Son la diferencia entre un core que "dice" que
es seguro y un core que no puede ser roto aunque el agente lo intente.

## Operar en 60 segundos

```bash
export TGD_CLAVE_RAIZ=<llave local>          # nació en TU máquina al instalar
python3 01_Motor_SSoT/tgd_refuerzos.py --arranque   # R1-R8: VERDE o se apaga
python3 01_Motor_SSoT/tgd_validate.py               # auditoría del SSoT
# cambio de estado: spec JSON → tgd_preflight.py <spec> → tgd_amend.py <spec>
```

Manual_leido: el agente ACUSA lectura dejando `manual_leido: true` (y fecha)
en la primera spec de su sesión; el preflight lo exige en operaciones
complejas (R8).
