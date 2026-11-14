# F22-Q-V8.3 · LEEME de continuidad

## Qué es este paquete
El estado final del taller tras V8.3 («de la portabilidad probada al ecosistema
que guía»): GSH dba8b25e84486fab… · validate VERDE 54/54 ×2 · changesets
#474-#488 · 44 contratos · el hito Windows/Linux registrado como criterio.

## Cómo continuar la próxima sesión (sandbox reciclado)
1. `unzip PAQUETE_COMPLETO_V8_3.zip -d /tmp/v84/work/`
2. `export TGD_CLAVE_RAIZ=$(cat <raíz del paquete>/LLAVES/LLAVE_PADRE.txt | grep -oE '[0-9a-f]{64}' | head -1)`
3. `cd <raíz>` y `python3 01_Motor_SSoT/tgd_validate.py` → VERDE 54/54 · GSH dba8b25e…
   (HIJO-VERIFIED resuelve SIN env: el hijo viaja dentro del paquete/08_Hijo)
4. **El cierre de sesión LO HACE LA FUNCIÓN, no el agente a mano**:
   `python3 06_Herramientas_Auditor/tgd_cierre_sesion.py --fase F22-Q-V8.4 --resguardo <dir>`
   (interrumpible y reanudable: C0 estado · C1 lo-no-visto · C2 vistas+índice+estado+manifiesto
   · C3 unión sin mojibake · C4 validate ×2 · C5 paquete con GSH zip==vivo · C6 resguardo
   · C7 acta + CANDIDATOS_V_NEXT.json)
5. La fase siguiente nace de `CANDIDATOS_V_NEXT.json` (6 candidatos con evidencia,
   hipótesis, prueba, coste, 3 cotas y prioridad) — no de la memoria del agente.

## Herramientas nuevas del ecosistema (todas en 06_Herramientas_Auditor/)
- `tgd_unificar_vistas.py` — unión determinista con detección de mojibake (exit 0/1/2)
- `tgd_cierre_sesion.py` — cierre reanudable de 8 etapas con checkpoint
- `tgd_router_intencion.py` — «quiero absorber esta normativa PDF» → flujo U4, ops
  reales (AST), comandos, checks, errores probables (5/5 CONFORME)

## Pendientes declarados (sin amnistía)
- EVIDENCIA_ANCLA_ROTA Windows: re-corrido del Propietario con ESTE paquete (criterio de V8.3)
- 12 anti-patrones a system_patterns por pattern_upsert (specs dedicadas)
- Secuencia 3-5 roles del bloque G (fontanería probada: cadena/autoeval/doble)
- Calidad del LLM: NO_VERIFICADO — condición: entorno con modelo disponible
- Hash AST entre Python 3.11/3.13/3.15 (solo 3.12 aquí)
