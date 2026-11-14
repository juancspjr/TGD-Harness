# AGENTS.md · Taller TGD · tarjeta de arranque (60 segundos)

> Firmada: 62b589d2824002d11561654c (hash completo anclado en 00_Instrucciones_Auditor/MANIFEST.json).
> Regla: reescribir esta tarjeta sin re-firmar el ancla = ROJO (ADR-015 §7).

## 0 · Dónde estoy

- Taller TGD (gobernanza de datos, SSoT SQLite + motor Python AST).
- GSH vivo: `dba8b25e84486fabcb6e43b6…` · eslabones: 488 (417 aplicados) · contratos
  AST: 44 · criterios: 193 · disparadores: 109.
- ¿Llave en entorno? `TGD_CLAVE_RAIZ` — sin ella el motor no arranca
  (fail-closed). Se restaura desde la llave de rescate del Propietario.

## 1 · Las 8 prohibiciones (ley vigente)

1. SQL directo sobre tablas gobernadas — todo por `tgd_amend.py`.
2. Fabricar el artefacto que un check busca.
3. Amnistiar un ROJO.
4. Ruta absoluta de máquina en entregables.
5. Reintento ciego ×3 del mismo code+spec.
6. `null` como VERDE.
7. VERDE sin denominador.
8. Normalizar un score fuera de rango para que pase.

## 2 · Cómo se inicia (restaurar por GSH, jamás por nombre)

1. Recuperar el durable del resguardo (`upload/`).
2. `unzip` → `python3 -B 01_Motor_SSoT/tgd_validate.py` → VERDE 54/54.
3. Confirmar GSH == ancla del paquete (STATE_MANIFEST.json).
4. Leer esta tarjeta + el snapshot anterior de progreso.
5. Extraer la copia canary de trabajo — el original NUNCA se toca directo.

## 3 · Cómo se cambia (7 puertas, enmienda antes del código)

G0 medir → G1 sandbox² → G2 plan → G3 implementar POR LA PUERTA →
G4 re-verificar → G5 aborto-leído-como-spec → G6 certeza.
La puerta: `tgd_preflight.py <spec.json>` → `tgd_amend.py <spec.json>
--expect-hash <GSH>` (28 ops tipadas abajo; la spec jamás lleva SQL).
Tres cotas de dependencia por tarea: superior/inferior/horizontal.

## 4 · Cómo se ataca (multi-área + parada medida)

- ≥1 ataque por área: identidad · bytes/encoding · **denominador** ·
  inventario · autoridad · dominio · empaquetado — armado y cazado por su
  código, con limpia intercalada.
- **Parada adversarial:** JEV con 2 criterios (benigna PRIMERA), piso
  confidence 0.60; con 3+ criterios → `JEV_SCORE_EJE_NO_BINARIO` (rechazo,
  jamás normalización). Oráculo caído → `NO_VERIFICADO` + fallback
  determinista manda: Chao1 `f1=0` AND mutation score 100%.
- ε = 0.02 (enmienda del Propietario).

## 5 · Cómo se cierra (ADR-057/070)

vistas → índice → estado → manifiesto → validate ×2 → snapshot →
paquete → resguardo `upload/` → commit. `tgd_cierre_sesion.py --fase <F>`.

## 6 · Cómo se interviene un ROJO (D1..D5)

| Clase | Acción |
|---|---|
| **D1 código** | parche por la puerta + batería de negativas |
| **D2 ley** | ADR por `decision_upsert` + criterio fallable |
| **D3 medición** | re-medir con ventana y método declarados |
| **D4 límite** | declarar techo con ataque medido |
| **D5 entorno** | declarar NO_VERIFICADO, fallback determinista |

## 7 · Superficie real (medida, con denominador)

- **28 ops de la puerta** (por AST de tgd_amend/tgd_telemetry):
  absorcion_abrir absorcion_cerrar bindings_upsert capability_declare capability_retire contract_sync criteria_insert debt_insert debt_update decision_upsert dependency_add dependency_deprecate element_insert entity_upsert flow_add flow_route_add flow_set label_deprecate literal_insert meta_set pattern_upsert pattern_usage_log process_insert store_amend store_insert store_record_upsert store_writer_declare task_upsert
- **54 checks del validate** — ANTI-HARDCODEO (54) examina 64 de
  601 archivos totales (VERDE_PARCIAL por diseño: ventana
  contratable; sin_extractor declarado, no escondido).
- Contratos AST: 44 Python de 130 `.py` del árbol.
- **NO existe aún:** extractores no-Python (catálogo dormido en V8.4),
  instalador Windows en el durable (viaja aparte), `jev_evaluations` real
  del endpoint (región bloqueada — ver JEV_CALIBRACION.json).

## Comandos (todos ejecutados o marcados NO_VERIFICADO)

- `python3 -B 01_Motor_SSoT/tgd_validate.py | tail -3` — descubrir la raíz y GSH
- `python3 -B 01_Motor_SSoT/tgd_preflight.py <spec.json>` — preflight de una spec
- `python3 -B 01_Motor_SSoT/tgd_amend.py <spec.json> --expect-hash <GSH>` — enmienda por la puerta
- `python3 -B 01_Motor_SSoT/tgd_battery.py` — batería del motor
- `python3 -B 06_Herramientas_Auditor/tgd_cierre_sesion.py --fase <F> --resguardo upload/` — cierre de sesión

> Fuente de verdad: la BD (`02_Base_Datos/tgd_core.db`), el motor
> (`01_Motor_SSoT/`) y este MANIFEST ancla. Esta tarjeta CONSULTA, no
> ejecuta (RI-8). sha256 de esta tarjeta: ver `00_Instrucciones_Auditor/
> MANIFEST.json → agents_md`.
