# AGENTS_SEMILLA · borrador FUERA del taller · aplicar por la puerta
<!-- NO anclado. Contenido propuesto para el bloque INVARIANTE de taller\AGENTS.md -->

## A · Órganos: qué hacen y qué tocan
Regla: para DIAGNOSTICAR usa solo READ-ONLY. Los flags ESCRIBE-ANCLADO
tocan un archivo firmado y van por el cierre.

| Órgano | READ-ONLY | ESCRIBE-ANCLADO |
|---|---|---|
| tgd_validate.py | todo | — |
| tgd_agents_card.py | --check {stale,nucleo,dominio,entrega} | --generar |
| tgd_scanner_contexto.py | --mostrar | --escanear (registro) |
| tgd_trigger_engine.py | --estado · --cotejo-trg01 | --evaluar (journal) |
| tgd_sugeridor_patrones.py | --sugerir · --validar-propuesta | — |
| tgd_router_intencion.py | "<petición>" --json | — |
| tgd_view_progreso.py | --json | snapshot (fuera del taller) |
| tgd_unificar_vistas.py | --verificar | --salida |
| tgd_cierre_sesion.py | — | C0–C7 completo |

## B · Arranque de sesión (lo fijo se re-inyecta, no se recuerda)
L1 identidad  → tgd_validate.py + ssot_meta
L2 harness    → tgd_agents_card.py --check stale/nucleo/dominio
L3 percepción → scanner_contexto --mostrar + sugeridor --sugerir + router "<petición>" --json
L4 estructura → connections_index + tgd_graph (3 cotas)
L5 pendientes → tasks_check + debts + CANDIDATOS + PLAN_VIGENTE
Si L3 no produce nada útil, ese es el hallazgo: se arregla antes de seguir.

## C · Puertas cerradas (el costo de cada atajo)
| Atajo | Lo detiene | Costo |
|---|---|---|
| SQL directo a tabla gobernada | 109 triggers TX_OWNER | ciclo perdido |
| Spec sin expect-hash del padre | STATE_OUTDATED | re-redactar |
| Mutar motor sin enmienda previa | CONTRACT_DRIFT + ADVERSARIAL | batería + enmienda |
| Fabricar artefacto que un check busca | EVIDENCIA-FABRICADA | ROJO |
| Publicar vistas rancias | STALE_PUBLICATION | regenerar todo |
| Auto-certificar entrega | ENTREGA_AUTOCERTIFICADA | ROJO |
| Editar AGENTS.md sin re-firmar | AGENTS_NUCLEO_DRIFT | ROJO |

## D · El patrón (una línea)
L1→L9 es la ley (ADR-071). Este proyecto la recorre como F0→F7.
Cada tarea usa G0→G6 por dentro (ADR-060/063). Camino feliz no es
confiable: toda ejecución va a sandbox y se ataca por ≥3 vías antes
del sandbox global del plan unido.