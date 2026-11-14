# VERIFICACION GATE_ADVERSARIAL — Cómo se levanta y cómo se comprueba

### Documentación de proyecto generada automáticamente por el motor · estado al cierre: eslabón #154 · 2026-11-05 08:18:39

> Guía de verificación del paquete, generada por `tgd_generate_project_docs.py` desde la misma base que el expediente. Cada comando y cada conteo esperado de esta guía se derivó del estado real al generarla: si al ejecutarlos ve otra cosa, la base cambió (y esta documentación lo delata).
>
> GLOBAL_STATE_HASH al generar: `f9f1975fccdf54ef511391f6…`.

## 1. Levantamiento del sistema (Python 3, sin instalar nada)

```bash
cd <raíz_del_paquete>   # el directorio que contiene 01_Motor_SSoT/
python3 01_Motor_SSoT/tgd_validate.py     # → VEREDICTO: VERDE, exit 0
python3 01_Motor_SSoT/tgd_dict_check.py   # → VEREDICTO: VERDE (diccionario)
```

Veredictos VERDE registrados en el directorio de evidencia:

| Archivo de evidencia | Veredicto registrado |
|---|---|
| 06_estado_final_verde_35_35.txt | VEREDICTO: VERDE — 35/35 verificaciones conformes, 0 defecto(s) bloqueante(s) |
| 08_levantamiento_del_sistema.txt | VEREDICTO: VERDE — 35/35 verificaciones conformes, 0 defecto(s) bloqueante(s) |
| 08_levantamiento_del_sistema.txt | VEREDICTO: VERDE — diccionario matemáticamente limpio: rutas figura = rutas diccionario, todo token de flujos definido, escrit |

## 2. Regenerar esta documentación (la prueba de generación automática)

```bash
cd <raíz_del_paquete>   # el directorio que contiene 01_Motor_SSoT/
cp 05_Documentacion_Proyecto/PROYECTO_GATE_ADVERSARIAL.md /tmp/copia_proyecto.md
cp 05_Documentacion_Proyecto/VERIFICACION_GATE_ADVERSARIAL.md /tmp/copia_verificacion.md
python3 01_Motor_SSoT/tgd_generate_project_docs.py \
        --decision PDR-002 --slug GATE_ADVERSARIAL \
        --evidencia 04_Evidencia_Correcciones/herencia_agnostica/logs_demo
diff 05_Documentacion_Proyecto/PROYECTO_GATE_ADVERSARIAL.md /tmp/copia_proyecto.md
diff 05_Documentacion_Proyecto/VERIFICACION_GATE_ADVERSARIAL.md /tmp/copia_verificacion.md
```

La documentación de proyecto es una **función pura de la base**: el generador comprueba su propio determinismo (render doble, byte a byte) antes de publicar. Si la base no cambió, ambos diff son vacíos; si cambió, los hashes y contadores se mueven y el diff lo delata. Nadie edita estos documentos a mano: se regeneran.

## 3. Consultas SQL directas sobre la base (sqlite3 o cualquier lector)

```sql
SELECT title, estado, fecha FROM decisions WHERE id='PDR-002';                -- 1 fila(s): la decisión del dominio
SELECT code, severity FROM criteria WHERE decision_id='PDR-002';              -- 5 fila(s): criterios verificables
SELECT id, name, rol FROM processes WHERE id IN ('P6');                       -- 1 fila(s): procesos autorizados
SELECT id, name, writer FROM stores WHERE id IN ('D6');                       -- 1 fila(s): almacenes del dominio
SELECT registro, composicion FROM store_records WHERE store_id='D6';          -- 4 fila(s): registros de operación
SELECT ts, agente_id, code FROM preflight_rejects WHERE code='PREFLIGHT_RUTA_PROTEGIDA' AND (agente_id IN ('P6') OR spec_original LIKE '%PDR-002%' OR spec_original LIKE '%P6%' OR spec_original LIKE '%D6%');-- 2 fila(s): rechazo(s) PREFLIGHT_RUTA_PROTEGIDA del dominio
SELECT ts, agente_id, code FROM preflight_rejects WHERE code='PREFLIGHT_SQL_EN_SPEC' AND (agente_id IN ('P6') OR spec_original LIKE '%PDR-002%' OR spec_original LIKE '%P6%' OR spec_original LIKE '%D6%');-- 1 fila(s): rechazo(s) PREFLIGHT_SQL_EN_SPEC del dominio
SELECT id, ts, cambios, estado FROM changesets WHERE motivo LIKE '%PDR-002%' OR motivo LIKE '%P6%' OR motivo LIKE '%D6%';-- 3 fila(s): eslabones del dominio
```

## 4. Inventario de evidencia (directorio --evidencia)

| Archivo | Bytes | sha256 (primeros 20 hex) |
|---|---|---|
| 01_fundacion_cafe.txt | 993 | 55c1ddd058e61be56037… |
| 02_ataque1_preflight_bloquea.txt | 2050 | f9eb8a2d1ce57ef32e3a… |
| 03_ataque2_broker_bloquea.txt | 1487 | ca9f35aee7a8dbef3aea… |
| 04_venta_commit_verde.txt | 1243 | ba06e38328d81f46a97f… |
| 06_estado_final_verde_35_35.txt | 18121 | 86b05957534dea1b4c61… |
| 07_venta_0002_continuidad.txt | 1053 | b0dc27a07bc55effa924… |
| 08_levantamiento_del_sistema.txt | 20469 | 1a91bb320acc85f98541… |

Cada sha256 se recalcula del archivo real (ADR-002).

## 5. Qué respalda la base a este dominio (evidencia por diario)

### Intentos bloqueados en preflight (carril A — la pared determinista)

| # | Fecha y hora | Agente | Código | Detalle |
|---|---|---|---|---|
| 4 | 2026-11-05 03:41:59 | desconocido:z@x | PREFLIGHT_SQL_EN_SPEC | SQL (DML/DDL) en un valor string de la spec — las operaciones son tipadas y emiten SQL par |
| 5 | 2026-11-05 06:29:50 | desconocido:z@x | PREFLIGHT_RUTA_PROTEGIDA | la spec referencia 'tgd_amend.py' (motor/estado/material criptográfico) — esos archivos no |
| 6 | 2026-11-05 06:29:56 | desconocido:z@x | PREFLIGHT_RUTA_PROTEGIDA | la spec referencia 'tgd_amend.py' (motor/estado/material criptográfico) — esos archivos no |

### Transacciones del dominio (la puerta) y su veredicto estructurado

| # | Fecha y hora | Estado | Veredicto final | Motivo (extracto) |
|---|---|---|---|---|
| 23 | 2026-11-03 01:59:14 | aplicado | — | Fase 4 — remediación estructural de las 11 incongruencias del informe de auditor |
| 95 | 2026-11-04 02:49:34 | aplicado | COMMIT_VERDE | Fase 9 · changeset #95 · ENMIENDA ADR-020 «Telemetría Retroactiva Convergente y |
| 152 | 2026-11-05 08:15:00 | aplicado | COMMIT_VERDE | MICROTEST FUNDACIÓN AGNÓSTICA v11.2 (complementario al changeset #151): el vered |
