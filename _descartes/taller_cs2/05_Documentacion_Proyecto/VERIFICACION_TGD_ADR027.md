# VERIFICACION TGD_ADR027 — Cómo se levanta y cómo se comprueba

### Documentación de proyecto generada automáticamente por el motor · estado al cierre: eslabón #182 · 2026-11-06 23:42:28

> Guía de verificación del paquete, generada por `tgd_generate_project_docs.py` desde la misma base que el expediente. Cada comando y cada conteo esperado de esta guía se derivó del estado real al generarla: si al ejecutarlos ve otra cosa, la base cambió (y esta documentación lo delata).
>
> GLOBAL_STATE_HASH al generar: `8ca90de8f92878cbc01db0d6…`.

## 1. Levantamiento del sistema (Python 3, sin instalar nada)

```bash
cd <raíz_del_paquete>   # el directorio que contiene 01_Motor_SSoT/
python3 01_Motor_SSoT/tgd_validate.py     # → VEREDICTO: VERDE, exit 0
python3 01_Motor_SSoT/tgd_dict_check.py   # → VEREDICTO: VERDE (diccionario)
```

## 2. Regenerar esta documentación (la prueba de generación automática)

```bash
cd <raíz_del_paquete>   # el directorio que contiene 01_Motor_SSoT/
cp 05_Documentacion_Proyecto/PROYECTO_TGD_ADR027.md /tmp/copia_proyecto.md
cp 05_Documentacion_Proyecto/VERIFICACION_TGD_ADR027.md /tmp/copia_verificacion.md
python3 01_Motor_SSoT/tgd_generate_project_docs.py \
        --decision ADR-027 --slug TGD_ADR027
diff 05_Documentacion_Proyecto/PROYECTO_TGD_ADR027.md /tmp/copia_proyecto.md
diff 05_Documentacion_Proyecto/VERIFICACION_TGD_ADR027.md /tmp/copia_verificacion.md
```

La documentación de proyecto es una **función pura de la base**: el generador comprueba su propio determinismo (render doble, byte a byte) antes de publicar. Si la base no cambió, ambos diff son vacíos; si cambió, los hashes y contadores se mueven y el diff lo delata. Nadie edita estos documentos a mano: se regeneran.

## 3. Consultas SQL directas sobre la base (sqlite3 o cualquier lector)

```sql
SELECT title, estado, fecha FROM decisions WHERE id='ADR-027';                -- 1 fila(s): la decisión del dominio
SELECT code, severity FROM criteria WHERE decision_id='ADR-027';              -- 9 fila(s): criterios verificables
SELECT id, name, rol FROM processes WHERE id IN ('P6', 'P8');                 -- 2 fila(s): procesos autorizados
SELECT id, name, writer FROM stores WHERE id IN ('D6');                       -- 1 fila(s): almacenes del dominio
SELECT registro, composicion FROM store_records WHERE store_id='D6';          -- 4 fila(s): registros de operación
SELECT ts, agente_id, code FROM preflight_rejects WHERE code='PREFLIGHT_RUTA_PROTEGIDA' AND (agente_id IN ('P6', 'P8') OR spec_original LIKE '%ADR-027%' OR spec_original LIKE '%P6%' OR spec_original LIKE '%P8%' OR spec_original LIKE '%D6%');-- 2 fila(s): rechazo(s) PREFLIGHT_RUTA_PROTEGIDA del dominio
SELECT ts, agente_id, code FROM preflight_rejects WHERE code='PREFLIGHT_SQL_EN_SPEC' AND (agente_id IN ('P6', 'P8') OR spec_original LIKE '%ADR-027%' OR spec_original LIKE '%P6%' OR spec_original LIKE '%P8%' OR spec_original LIKE '%D6%');-- 2 fila(s): rechazo(s) PREFLIGHT_SQL_EN_SPEC del dominio
SELECT id, ts, cambios, estado FROM changesets WHERE motivo LIKE '%ADR-027%' OR motivo LIKE '%P6%' OR motivo LIKE '%P8%' OR motivo LIKE '%D6%';-- 7 fila(s): eslabones del dominio
```

## 5. Qué respalda la base a este dominio (evidencia por diario)

### Intentos bloqueados en preflight (carril A — la pared determinista)

| # | Fecha y hora | Agente | Código | Detalle |
|---|---|---|---|---|
| 4 | 2026-11-05 03:41:59 | desconocido:z@x | PREFLIGHT_SQL_EN_SPEC | SQL (DML/DDL) en un valor string de la spec — las operaciones son tipadas y emiten SQL par |
| 5 | 2026-11-05 06:29:50 | desconocido:z@x | PREFLIGHT_RUTA_PROTEGIDA | la spec referencia 'tgd_amend.py' (motor/estado/material criptográfico) — esos archivos no |
| 6 | 2026-11-05 06:29:56 | desconocido:z@x | PREFLIGHT_RUTA_PROTEGIDA | la spec referencia 'tgd_amend.py' (motor/estado/material criptográfico) — esos archivos no |
| 7 | 2026-11-06 01:36:40 | disenador-13@fase13 | PREFLIGHT_SQL_EN_SPEC | SQL (DML/DDL) en un valor string de la spec — las operaciones son tipadas y emiten SQL par |

### Transacciones del dominio (la puerta) y su veredicto estructurado

| # | Fecha y hora | Estado | Veredicto final | Motivo (extracto) |
|---|---|---|---|---|
| 23 | 2026-11-03 01:59:14 | aplicado | — | Fase 4 — remediación estructural de las 11 incongruencias del informe de auditor |
| 95 | 2026-11-04 02:49:34 | aplicado | COMMIT_VERDE | Fase 9 · changeset #95 · ENMIENDA ADR-020 «Telemetría Retroactiva Convergente y |
| 152 | 2026-11-05 08:15:00 | aplicado | COMMIT_VERDE | MICROTEST FUNDACIÓN AGNÓSTICA v11.2 (complementario al changeset #151): el vered |
| 175 | 2026-11-06 19:13:58 | aplicado | COMMIT_VERDE | F16 · ADR-027 (draft: propuesta no aceptada) por la puerta: registro de formas c |
| 176 | 2026-11-06 20:26:32 | aplicado | COMMIT_VERDE | F16 FASE 0 · aceptación del ADR-027 (draft→accepted) por la puerta: el Propietar |
| 177 | 2026-11-06 21:34:59 | aplicado | COMMIT_VERDE | F16 CS-1 (motor, inyección al original tras certificado sandbox² A==B 666050b9…) |
| 178 | 2026-11-06 21:35:01 | aplicado | COMMIT_VERDE | F16 CS-2 (datos): los 6 fundadores del registro de formas por la puerta en su PR |
