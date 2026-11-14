# VERIFICACION F22QT05_BOVEDA — Cómo se levanta y cómo se comprueba

### Documentación de proyecto generada automáticamente por el motor · estado al cierre: eslabón #304 · 2026-11-08 04:28:19

> Guía de verificación del paquete, generada por `tgd_generate_project_docs.py` desde la misma base que el expediente. Cada comando y cada conteo esperado de esta guía se derivó del estado real al generarla: si al ejecutarlos ve otra cosa, la base cambió (y esta documentación lo delata).
>
> GLOBAL_STATE_HASH al generar: `3a560d3b477700ae98ddc258…`.

## 1. Levantamiento del sistema (Python 3, sin instalar nada)

```bash
cd <raíz_del_paquete>   # el directorio que contiene 01_Motor_SSoT/
python3 01_Motor_SSoT/tgd_validate.py     # → VEREDICTO: VERDE, exit 0
python3 01_Motor_SSoT/tgd_dict_check.py   # → VEREDICTO: VERDE (diccionario)
```

## 2. Regenerar esta documentación (la prueba de generación automática)

```bash
cd <raíz_del_paquete>   # el directorio que contiene 01_Motor_SSoT/
cp 05_Documentacion_Proyecto/PROYECTO_F22QT05_BOVEDA.md /tmp/copia_proyecto.md
cp 05_Documentacion_Proyecto/VERIFICACION_F22QT05_BOVEDA.md /tmp/copia_verificacion.md
python3 01_Motor_SSoT/tgd_generate_project_docs.py \
        --decision ADR-046 --slug F22QT05_BOVEDA \
        --specs ../../../../../../tmp/f22qt05/specs_real_b
diff 05_Documentacion_Proyecto/PROYECTO_F22QT05_BOVEDA.md /tmp/copia_proyecto.md
diff 05_Documentacion_Proyecto/VERIFICACION_F22QT05_BOVEDA.md /tmp/copia_verificacion.md
```

La documentación de proyecto es una **función pura de la base**: el generador comprueba su propio determinismo (render doble, byte a byte) antes de publicar. Si la base no cambió, ambos diff son vacíos; si cambió, los hashes y contadores se mueven y el diff lo delata. Nadie edita estos documentos a mano: se regeneran.

## 3. Consultas SQL directas sobre la base (sqlite3 o cualquier lector)

```sql
SELECT title, estado, fecha FROM decisions WHERE id='ADR-046';                -- 1 fila(s): la decisión del dominio
SELECT id, name, rol FROM processes WHERE id IN ('P4.3');                     -- 1 fila(s): procesos autorizados
SELECT id, ts, cambios, estado FROM changesets WHERE motivo LIKE '%ADR-046%' OR motivo LIKE '%P4.3%' OR motivo LIKE '%P6.1%';-- 1 fila(s): eslabones del dominio
```

## 5. Qué respalda la base a este dominio (evidencia por diario)

### Transacciones del dominio (la puerta) y su veredicto estructurado

| # | Fecha y hora | Estado | Veredicto final | Motivo (extracto) |
|---|---|---|---|---|
| 303 | 2026-11-08 04:28:19 | aplicado | COMMIT_VERDE | F22-Q-T05 (T02, taller real (aplicación aprobada)): BÓVEDA del patrón P-CONSTRUC |
