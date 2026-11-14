# VERIFICACION ADR-048 — Cómo se levanta y cómo se comprueba

### Documentación de proyecto generada automáticamente por el motor · estado al cierre: eslabón #311 · 2026-11-08 09:55:29

> Guía de verificación del paquete, generada por `tgd_generate_project_docs.py` desde la misma base que el expediente. Cada comando y cada conteo esperado de esta guía se derivó del estado real al generarla: si al ejecutarlos ve otra cosa, la base cambió (y esta documentación lo delata).
>
> GLOBAL_STATE_HASH al generar: `d01db908e4417a31f03d1f66…`.

## 1. Levantamiento del sistema (Python 3, sin instalar nada)

```bash
cd <raíz_del_paquete>   # el directorio que contiene 01_Motor_SSoT/
python3 01_Motor_SSoT/tgd_validate.py     # → VEREDICTO: VERDE, exit 0
python3 01_Motor_SSoT/tgd_dict_check.py   # → VEREDICTO: VERDE (diccionario)
```

## 2. Regenerar esta documentación (la prueba de generación automática)

```bash
cd <raíz_del_paquete>   # el directorio que contiene 01_Motor_SSoT/
cp 05_Documentacion_Proyecto/PROYECTO_ADR-048.md /tmp/copia_proyecto.md
cp 05_Documentacion_Proyecto/VERIFICACION_ADR-048.md /tmp/copia_verificacion.md
python3 01_Motor_SSoT/tgd_generate_project_docs.py \
        --decision ADR-048 --slug ADR-048
diff 05_Documentacion_Proyecto/PROYECTO_ADR-048.md /tmp/copia_proyecto.md
diff 05_Documentacion_Proyecto/VERIFICACION_ADR-048.md /tmp/copia_verificacion.md
```

La documentación de proyecto es una **función pura de la base**: el generador comprueba su propio determinismo (render doble, byte a byte) antes de publicar. Si la base no cambió, ambos diff son vacíos; si cambió, los hashes y contadores se mueven y el diff lo delata. Nadie edita estos documentos a mano: se regeneran.

## 3. Consultas SQL directas sobre la base (sqlite3 o cualquier lector)

```sql
SELECT title, estado, fecha FROM decisions WHERE id='ADR-048';                -- 1 fila(s): la decisión del dominio
SELECT ts, agente_id, code FROM preflight_rejects WHERE code='PREFLIGHT_IMPACTO_INVISIBLE' AND (0 OR spec_original LIKE '%ADR-048%');-- 1 fila(s): rechazo(s) PREFLIGHT_IMPACTO_INVISIBLE del dominio
SELECT ts, agente_id, code FROM preflight_rejects WHERE code='PREFLIGHT_IMPACTO_TRANSITIVO_INCOMPLETO' AND (0 OR spec_original LIKE '%ADR-048%');-- 1 fila(s): rechazo(s) PREFLIGHT_IMPACTO_TRANSITIVO_INCOMPLETO del dominio
SELECT id, ts, cambios, estado FROM changesets WHERE motivo LIKE '%ADR-048%'; -- 1 fila(s): eslabones del dominio
```

## 5. Qué respalda la base a este dominio (evidencia por diario)

### Intentos bloqueados en preflight (carril A — la pared determinista)

| # | Fecha y hora | Agente | Código | Detalle |
|---|---|---|---|---|
| 50 | 2026-11-08 09:46:49 | agente@f22qt06 | PREFLIGHT_IMPACTO_INVISIBLE | impacto.nodos cita ['ADR-048'] que NO son nodos del grafo (procesos/almacenes/decisiones/e |
| 51 | 2026-11-08 09:47:37 | agente@f22qt06 | PREFLIGHT_IMPACTO_TRANSITIVO_INCOMPLETO | la clausura filtrada de lo que esta spec toca contiene ['tgd_amend.py', 'tgd_apply_change. |

### Transacciones del dominio (la puerta) y su veredicto estructurado

| # | Fecha y hora | Estado | Veredicto final | Motivo (extracto) |
|---|---|---|---|---|
| 311 | 2026-11-08 09:55:29 | aplicado | COMMIT_VERDE | F22-Q-T06 (Nivel 3 del patrón, taller real (aplicación aprobada)): el gate de la |
