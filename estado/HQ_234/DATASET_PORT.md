# DatasetPort · puerto gobernado, federación por hijo y ocupación firmada (diseño)

Fecha: 2026-12-11 · Estado: **diseño listo, implementación por slices**
(la evaluación que lo origina: mensaje del Propietario con auditoría
independiente del corpus; salud medida en `DATASET_EVAL.md`).

## 1. El puerto (hexagonal, como el resto del sistema)

```
            ┌────────────────────────────┐
            │   DatasetPort (núcleo)     │
            │  · registro de versiones   │
            │  · política de split       │
            │  · constructor de ejemplos │
            │  · deduplicación           │
            └─────────────┬──────────────┘
        adaptadores       │        adaptadores
  ┌───────────────────────┼────────────────────────┐
  │ JSONL (hoy, v2)       │ Postgres (mañana)      │ WHO (window)
  │ tgd_dataset_health.py │ mismo manifiesto      │ ocupación firmada
  └───────────────────────┴────────────────────────┘
```

- **Núcleo puro** (sin BD ni disco): decide qué es un ejemplo válido
  (entrada/contexto/salida/provenance/split), deduplica por `spec_sha256`,
  aplica la política de split temporal y de descontaminación. Hoy vive
  dentro de `tgd_dataset_health.py`; al crecer, se extrae a un módulo
  `tgd_dataset_core.py` sin tocar los adaptadores.
- **Adaptadores**: el exportador JSONL actual; el día que exista,
  un adaptador Postgres con el **mismo manifiesto** (gsh, sha por archivo,
  filtros, split) — cambiar de almacén no cambia el contrato.
- **Nadie entrena sobre archivos sueltos**: se entrena sobre *versiones
  registradas* (`estado/DATASET_vN/` + manifiesto encadenado por gsh).
  Cada fila declara su procedencia de etiqueta: **puerta** (changeset),
  **batería** (caso adversarial), **juez externo** (recibo JEV) o
  **caso plantado** (P41/P42/P43…) — la circularidad queda declarada y
  medible, no escondida.

## 2. Federado por hijo (igual que el trabajo)

Cada hijo exporta **su** dataset con el mismo manifiesto (su propio GSH).
El taller canónico registra las versiones hijas y las compone: tres
proyectos con el mismo esquema son tres fuentes del mismo benchmark, y
el split puede ser **por proyecto** además de temporal — la única forma
de medir si un modelo aprendió a gobernar o memorizó *este* taller.
La herencia ya viaja: el módulo y su caso P43 van en el molde (#2177/#2180).

## 3. Ocupación firmada (arregla el hueco de identidad en origen)

Hoy `agente_id` viene vacío en el 99,1% de los changesets históricos
(2160/2180 medidos): no se puede aprender nada por actor ni atribuir
decisiones. Dos piezas, en orden:

1. **Ya gobernado en la fuente (esta tanda)**: el tooling de gobierno
   (`govern_slice.run`) fija `TGD_AGENTE_ID` por defecto al invocar el
   amend, y el amend ya persistía ese campo (`agente_id` del changeset).
   Todo changeset nuevo nace atribuido; el histórico queda como está
   (no se rellena: sería fabricar atribución).
2. **Declaración de ocupación (slice siguiente, diseño cerrado)**:
   la spec podrá traer `ocupacion: {actor, lane, conjunto:[nodos], vence_ts}`.
   - `actor`: identidad firmada del agente (del entorno, no del texto).
   - `conjunto`: nodos que el trabajo toca (los mismos de `impacto.nodos`).
   - `lane`: carril de trabajo (p. ej. `frontend`, `motor`, `docs`).
   - `vencimiento`: la declaración expira; vencida, deja de contar.
   El motor la persiste en `ssot_meta` (registro vivo, fuera del GSH) y
   preflight la usa para detectar **solapes duros** (mismo nodo, lanes
   distintos, vigentes a la vez) → rechazo con código propio. Con esto,
   el dataset futuro nace con atribución, solapes etiquetados de forma
   natural (declaración contra declaración) y contexto de base por
   construcción — **la misma pieza sirve al despachador por declaraciones
   y al dataset** (benchmark de solape: pares de specs con su
   clasificación disjunto/lane/duro reconstruible desde declaraciones).

## 4. Orden de ejecución propuesto (atómico, verificable)

1. ✅ Salud + export v1 (D1, #2176) y dedup v2 (D2, #2178).
2. ✅ Ejemplos con contexto/provenance/split + descontaminación asertada (D3, #2181).
3. ✅ Atribución en origen (tooling con `TGD_AGENTE_ID`, esta tanda).
4. Ocupación firmada (slice siguiente): campo en spec + persistencia +
   chequeo de solape en preflight + caso de batería (declara A, declara B
   solapada → rechazo; declara B disjunta → pasa).
5. Benchmark de solape sobre el registro de ocupaciones (tras el 4).
6. Adaptador Postgres solo cuando un volumen real lo exija (hoy: no).

## Veredicto

La materia prima ya existe y es rara (trazabilidad completa por ejemplo,
no sintetizable a posteriori). Lo que faltaba era convertirla en ejemplos
con contexto, splits honestos e identidad — eso es exactamente lo que
las piezas 1-3 de este diseño ya hacen y la 4 completa.
