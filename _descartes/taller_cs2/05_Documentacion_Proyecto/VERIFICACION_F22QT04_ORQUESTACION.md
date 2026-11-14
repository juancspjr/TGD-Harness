# VERIFICACION F22QT04_ORQUESTACION — Cómo se levanta y cómo se comprueba

### Documentación de proyecto generada automáticamente por el motor · estado al cierre: eslabón #301 · 2026-11-08 03:15:47

> Guía de verificación del paquete, generada por `tgd_generate_project_docs.py` desde la misma base que el expediente. Cada comando y cada conteo esperado de esta guía se derivó del estado real al generarla: si al ejecutarlos ve otra cosa, la base cambió (y esta documentación lo delata).
>
> GLOBAL_STATE_HASH al generar: `a2dabf1cd9b0cd9a5c0036f9…`.

## 1. Levantamiento del sistema (Python 3, sin instalar nada)

```bash
cd <raíz_del_paquete>   # el directorio que contiene 01_Motor_SSoT/
python3 01_Motor_SSoT/tgd_validate.py     # → VEREDICTO: VERDE, exit 0
python3 01_Motor_SSoT/tgd_dict_check.py   # → VEREDICTO: VERDE (diccionario)
```

## 2. Regenerar esta documentación (la prueba de generación automática)

```bash
cd <raíz_del_paquete>   # el directorio que contiene 01_Motor_SSoT/
cp 05_Documentacion_Proyecto/PROYECTO_F22QT04_ORQUESTACION.md /tmp/copia_proyecto.md
cp 05_Documentacion_Proyecto/VERIFICACION_F22QT04_ORQUESTACION.md /tmp/copia_verificacion.md
python3 01_Motor_SSoT/tgd_generate_project_docs.py \
        --decision ADR-043 --slug F22QT04_ORQUESTACION \
        --specs ../../../../../../tmp/f22qt04r/specs
diff 05_Documentacion_Proyecto/PROYECTO_F22QT04_ORQUESTACION.md /tmp/copia_proyecto.md
diff 05_Documentacion_Proyecto/VERIFICACION_F22QT04_ORQUESTACION.md /tmp/copia_verificacion.md
```

La documentación de proyecto es una **función pura de la base**: el generador comprueba su propio determinismo (render doble, byte a byte) antes de publicar. Si la base no cambió, ambos diff son vacíos; si cambió, los hashes y contadores se mueven y el diff lo delata. Nadie edita estos documentos a mano: se regeneran.

## 3. Consultas SQL directas sobre la base (sqlite3 o cualquier lector)

```sql
SELECT title, estado, fecha FROM decisions WHERE id='ADR-043';                -- 1 fila(s): la decisión del dominio
SELECT id, name, rol FROM processes WHERE id IN ('P4.1', 'P4.2');             -- 2 fila(s): procesos autorizados
SELECT id, name, writer FROM stores WHERE id IN ('D4/C1', 'D4/C2', 'D4/C3');  -- 3 fila(s): almacenes del dominio
SELECT registro, composicion FROM store_records WHERE store_id='D4/C1';       -- 3 fila(s): registros de operación
SELECT id, ts, cambios, estado FROM changesets WHERE motivo LIKE '%ADR-043%' OR motivo LIKE '%P4.1%' OR motivo LIKE '%P4.2%' OR motivo LIKE '%D4/C1%' OR motivo LIKE '%D4/C2%' OR motivo LIKE '%D4/C3%';-- 4 fila(s): eslabones del dominio
```

## 5. Qué respalda la base a este dominio (evidencia por diario)

### Transacciones del dominio (la puerta) y su veredicto estructurado

| # | Fecha y hora | Estado | Veredicto final | Motivo (extracto) |
|---|---|---|---|---|
| 103 | 2026-11-04 03:10:12 | aplicado | COMMIT_VERDE | Fase 9 · changeset #103 · FIX A9-D06: ENMIENDA a ADR-014 — nuevo límite declarad |
| 290 | 2026-11-08 03:15:42 | aplicado | COMMIT_VERDE | F22-Q-T04 (Q-T04-02, REAL): ADR-043 recupera la orquestación secuencial DECLARAD |
| 291 | 2026-11-08 03:15:42 | aplicado | COMMIT_VERDE | F22-Q-T04 03 (REAL): ALTER aditivo broker_events +actor_tipo/+rol/+pasada/+id_pa |
| 294 | 2026-11-08 03:15:44 | aplicado | COMMIT_VERDE | F22-Q-T04 06 (REAL): simulación orquestación 4 roles × 2 pasadas con JSON acumul |
