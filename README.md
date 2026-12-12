# TGD — Gobernanza de datos para talleres auditables

> **Generado el 2026-12-12** por `estado/HQ_234/regenerar_readme.py` desde la BD viva.
> Si cualquier cifra diverge de la BD, manda la BD: re-corre el script.

TGD es un taller gobernado: una sola base SQLite es la fuente de verdad, todo
cambio entra por la puerta (`tgd_preflight.py → tgd_amend.py --expect-hash`),
y cada changeset deja spec, veredicto y prueba encadenados por hash.

## Estado vivo (al generar)

- **GSH**: `aedf035bdc0e0f5bcdc47e1301020132ee465c181590d6e96457a80d1474d34f`
- **Changesets**: 2583 (2430 aplicados)
- **Decisiones aceptadas**: 614 (219 pre-firma, marcadas — ver ventana B2)
- **Deudas declaradas abiertas**: 15
- **Revisiones B3 registradas**: 110 hallazgos revisados uno a uno (con JEV)
- **Dataset vigente registrado**: DATASET_v8 (formato jsonl, gsh af3779960ff1…)
- **Molde vigente**: ADR-HQ-MOLDE-SYNC-V62
- **Ultima bateria FINAL**: `BATERIA_V62_FINAL40.log` en `estado/HQ_234/`

## Como se trabaja aqui

- La ley anclada vive en `taller/AGENTS.md` (3 bloques: invariante / derivado / dominio).
- Antes de tocar un nodo: `taller/01_Motor_SSoT/tgd_deps.py <nodo>` y `tgd_cobertura.py`/`tgd_proceso.py`.
- Todo slice es atomico: hipotesis → sandbox en copia → preflight → amend → validate VERDE → re-medicion.
- La superficie del motor es la vista **Motor** (http://127.0.0.1:7431/#/motor): estado, cobertura, dataset.

## Mapa rapido

- Vivo: `taller/01_Motor_SSoT/` + `taller/10_Frontend/` + la BD (`taller/02_Base_Datos/tgd_core.db`).
- Molde instalador: `taller/instalador/nucleo/` (los hijos nuevos nacen con el motor vigente; los existentes no heredan solos).
- Evaluaciones: `estado/HQ_234/` (`AUDITORIA_CALIDAD.md`, `PLAN_ADAPTATIVO_CALIDAD.md`, `DATASET_HIPOTESIS.md`).
- Historia fuera del proyecto: `C:\Users\juancarlos\TGD_HISTORICO\` (se consulta, no se trabaja desde la raiz).
