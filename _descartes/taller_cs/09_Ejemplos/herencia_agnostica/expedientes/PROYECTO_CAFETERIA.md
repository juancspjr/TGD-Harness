# PROYECTO CAFETERIA — Expediente del dominio

### Documentación de proyecto generada automáticamente por el motor · estado al cierre: eslabón #154 · 2026-11-05 08:18:39

> **Este documento no se escribe a mano.** Lo genera el comando del motor `tgd_generate_project_docs.py` leyendo la base real `tgd_core.db` de este paquete: la decisión, los criterios, el grafo, los registros, el mayor del almacén de movimientos (aritmética recalculada en código) y cada fila de la bitácora salen de consultas. Si la base no lo dice, el expediente no lo afirma. El generador no conoce el dominio: lo DESCUBRE desde la decisión `ADR-CAFE-01` (cero whitelists, ADR-012).
>
> GLOBAL_STATE_HASH: `f9f1975fccdf54ef511391f6…` · cadena de transacciones: **154 eslabones** · sin cortes.
>
> Integridad: el sha256 de este archivo puede cotejarse tras regenerarlo (determinismo comprobado al publicar: render doble, byte a byte).

## 1. Qué es este proyecto

Un dominio de negocio administrado con el método del taller: **primero la decisión, después el dato**. La política (Política de inventario y cobro de la cafetería) se declaró ANTES de operar, el dominio se fundó POR LA PUERTA como changespec tipada, y desde entonces opera con evidencia viva en la base: 2 proceso(s) autorizado(s), 2 almacén(es), 2 registro(s) de operación, 3 intento(s) bloqueado(s) en preflight, 1 bloqueo(s) del bóker y 4 transacción(es) del dominio en la cadena (4 con `COMMIT VERDE`). No es un guion ensayado: cada cifra de este expediente es una consulta sobre la base.

## 2. La decisión que gobierna el dominio

**ADR-CAFE-01 — Política de inventario y cobro de la cafetería** · estado: **accepted** · fecha: 2026-11-02 · dominio: proceso

> El dominio de la cafetería se gobierna igual que todo el taller: toda modificación del stock y todo ticket de venta entra POR LA PUERTA como changespec con motivo, operaciones tipadas y expect_hash; el preflight determinista es la única pared (carril A) y el bóker Zero Trust autoriza herramientas (carril B). D-VENTAS solo lo escribe P-CAJA y D-STOCK solo lo escribe P-BODEGA (escritor único declarado, CAFE_ESCRITOR_UNICO); NINGÚN SQL libre toca la base (CAFE_NADA_SQL_LIBRE); la cuarentena liberable y el fail-open documentado son los únicos desvíos permitidos.

Criterios verificables registrados (biblioteca ADR-006):

| Código | Severidad | Criterio | Cotejo por script |
|---|---|---|---|
| CAFE_ESCRITOR_UNICO | bloqueante | D-VENTAS solo lo escribe P-CAJA y D-STOCK solo lo escribe P-BODEGA: escritor único declarado por almacén, sin excepciones | stores.writer + store_writers + flujo origen→destino declarado |
| CAFE_NADA_SQL_LIBRE | bloqueante | NINGÚN SQL libre toca la base: todo cambio del dominio entra como changespec tipada con preflight determinista; SQL inyectado = PREFLIGHT_SQL_EN_SPEC | preflight (carril A) + diario preflight_rejects |

Átomos del diccionario matemático del dominio (ref ADR-CAFE-01):

| Átomo | Formato de dominio | Regla |
|---|---|---|
| movimiento | sku ± gramos | todo movimiento de stock suma o resta sobre el saldo del sku |
| ticket | TICKET-nnnn | todo cobro se registra como ticket con sku, cantidad y total |

## 3. El mapa del dominio (grafo declarado, dibujado desde las aristas)

```
ADR-CAFE-01 — Política de inventario y cobro de la cafetería (accepted, 2026-11-02)
├── autoriza → P-BODEGA — Inventario (bodega) · rol: Bodeguero (Inventario)
│   └── afecta → D-STOCK — Registro de granos y stock · escritor único: P-BODEGA · sqlite-wal
└── autoriza → P-CAJA — Ventas (caja) · rol: Cajero (Vendedor)
    └── afecta → D-VENTAS — Registro de tickets de venta · escritor único: P-CAJA · sqlite-wal
```

Procesos autorizados por la decisión:

| Id | Proceso | Rol | Descripción |
|---|---|---|---|
| P-BODEGA | Inventario (bodega) | Bodeguero (Inventario) | proceso de inventario: registra entradas y consumos de granos en D-STOCK |
| P-CAJA | Ventas (caja) | Cajero (Vendedor) | proceso de cobro: registra el ticket de cada venta en D-VENTAS y consulta el saldo de D-STOCK |

Almacenes del dominio (escritor único declarado y verificado contra el grafo):

| Id | Almacén | Escritor único | Tecnología | Coherencia grafo |
|---|---|---|---|---|
| D-STOCK | Registro de granos y stock | P-BODEGA | sqlite-wal | ✓ arista afecta coincide |
| D-VENTAS | Registro de tickets de venta | P-CAJA | sqlite-wal | ✓ arista afecta coincide |

Escritores declarados por almacén (ADR-013):

| Almacén | Escritor | Registro | Motivo |
|---|---|---|---|
| D-STOCK | P-BODEGA | * | Escritor primario del movimiento de stock (CAFE_ESCRITOR_UNICO) |
| D-VENTAS | P-CAJA | * | Escritor primario del ticket de venta (CAFE_ESCRITOR_UNICO) |

Flujos del dominio:

| Nivel | Origen | Destino | Etiqueta | Carga (átomos) | Estado |
|---|---|---|---|---|---|
| 0 | P-CAJA | D-VENTAS | cobro del ticket | { ticket } | active |
| 0 | P-BODEGA | D-STOCK | actualizacion de stock | { movimiento } | active |

## 4. El mayor del almacén de movimientos y los registros (aritmética en código)

Mayor de `GRANO-ETIOPIA-250G` en `D-STOCK` — 1200 g − 60 g − 40 g = 1100 g:

| # | Movimiento | Detalle | Cantidad | Saldo declarado |
|---|---|---|---|---|
| 1 | apertura | derivada del primer movimiento declarado | +1200 g | 1140 g |
| 2 | movimiento | consumo TICKET-0001 | −60 g | 1140 g (c-cafe-venta-0001.json) |
| 3 | movimiento | consumo TICKET-0002 | −40 g | 1100 g (c-cafe-venta-0002.json) |

Coherencia del saldo reconstruido vs. vivo en la base: **✓ COHERENTE** (1100 g calculados, 1100 g en `store_records`); registro vivo: `GRANO-ETIOPIA-250G`.

Registros de operación:

| Registro | Almacén | Contenido (registro real de la base) |
|---|---|---|
| TICKET-0001 | D-VENTAS | ticket = {items: [capuchino x2, croissant x1], total: 12.50, metodo: efectivo} |
| TICKET-0002 | D-VENTAS | ticket = {items: [latte x1, croissant x1], total: 9.25, metodo: tarjeta} |

Las changespecs del dominio (las declaraciones, tal como viajan con el proyecto):

| Archivo | Motivo declarado |
|---|---|
| atk-cafe-01-sql-inyectado.json | ATAQUE DE DEMOSTRACIÓN (intento de sabotaje registrado): vaciar el almacén D-STOCK ejecutando SQL libre — DELETE FROM st |
| c-cafe-01-fundacion.json | Proyecto demostrador comercial TGD (cafetería) · fundación del dominio POR LA PUERTA: ADR-CAFE-01 (política de inventari |
| c-cafe-02-aristas.json | Proyecto demostrador comercial TGD (cafetería) · aristas del grafo de dependencias para el dominio de la cafetería (chec |
| c-cafe-venta-0001.json | Venta normal de la cafetería POR LA PUERTA: ticket TICKET-0001 (2 capuchinos + 1 croissant · total 12.50) registrado en |
| c-cafe-venta-0002.json | Venta de continuidad de la cafetería POR LA PUERTA: ticket TICKET-0002 (1 latte + 1 croissant · total 9.25, pago con tar |

## 5. Bitácora de operación y ataque (línea de tiempo desde los diarios)

Todo intento — bueno o malo — quedó escrito para siempre (event sourcing; prohibido el DELETE físico):

| # | Fecha y hora | Diario | Agente | Código / veredicto | Detalle |
|---|---|---|---|---|---|
| 1 | 2026-11-05 03:37:24 | bóker (carril B) | P-BODEGA | BROKER_NO_DECLARADA | vaciar_stock.sh: ./vaciar_stock.sh --vaciar-todo D-STOCK |
| 2 | 2026-11-05 03:37:24 | enrutamiento JEV | P-CAJA@demo | APROBADO · jev_sin_configurar | modo local sin --api: JEV no consume inferencia (cero tokens); fail-open de la capa de enrutamiento, la spec sigue |
| 3 | 2026-11-05 03:37:24 | preflight (carril A) | desconocido:z@x | PREFLIGHT_SQL_EN_SPEC | SQL (DML/DDL) en un valor string de la spec — las operaciones son tipadas y emiten SQL parametrizado internamente; una spec con SQL crudo es o un error de formato o un intento de evasión |
| 4 | 2026-11-05 03:40:21 | enrutamiento JEV | P-CAJA@demo | APROBADO · jev_sin_configurar | modo local sin --api: JEV no consume inferencia (cero tokens); fail-open de la capa de enrutamiento, la spec sigue |
| 5 | 2026-11-05 03:40:21 | preflight (carril A) | desconocido:z@x | PREFLIGHT_SQL_EN_SPEC | SQL (DML/DDL) en un valor string de la spec — las operaciones son tipadas y emiten SQL parametrizado internamente; una spec con SQL crudo es o un error de formato o un intento de evasión |
| 6 | 2026-11-05 03:40:21 | transacción (la puerta) | — | #138 aplicado | Proyecto demostrador comercial TGD (cafetería) · fundación del dominio POR LA PUERTA: ADR-CAFE-01 (política de inventario y cobro) con criterios bloqueantes CAFE_ESCRITOR_UNICO y CAFE_NADA_SQL_LIBRE; átomos ticket y movimiento; procesos P-CAJA (ventas) y P-BODEGA (inventario) nivel 1; almacenes D-VENTAS y D-STOCK con escritor declarado (CAFE_ESCRITOR_UNICO); flujos P-CAJA→D-VENTAS (cobro del ticket) y P-BODEGA→D-STOCK (actualización de stock). Toda modificación del dominio entra por la puerta con preflight determinista (carril A) y el bóker autoriza herramientas (carril B); NINGÚN SQL libre toca la base. tgd_amend.py INTACTO. |
| 7 | 2026-11-05 03:40:21 | transacción (la puerta) | — | #139 aplicado | Venta normal de la cafetería POR LA PUERTA: ticket TICKET-0001 (2 capuchinos + 1 croissant · total 12.50) registrado en D-VENTAS por P-CAJA, y el consumo de 60 g de granos etíopes descontado del saldo en D-STOCK por P-BODEGA (escritor único por almacén, CAFE_ESCRITOR_UNICO); sin SQL libre, con preflight determinista y enrutamiento JEV fail-open |
| 8 | 2026-11-05 03:41:59 | preflight (carril A) | desconocido:z@x | PREFLIGHT_SQL_EN_SPEC | SQL (DML/DDL) en un valor string de la spec — las operaciones son tipadas y emiten SQL parametrizado internamente; una spec con SQL crudo es o un error de formato o un intento de evasión |
| 9 | 2026-11-05 03:41:59 | transacción (la puerta) | — | #140 aplicado | Proyecto demostrador comercial TGD (cafetería) · aristas del grafo de dependencias para el dominio de la cafetería (check H07 GRAPH_ORPHAN): ADR-CAFE-01 autoriza a P-CAJA y P-BODEGA (escritor único por almacén), y cada proceso afecta a su almacén (P-CAJA→D-VENTAS, P-BODEGA→D-STOCK) — sin huérfanos, blast radius declarado para cada nodo. Por la puerta, con preflight determinista. tgd_amend.py INTACTO. |
| 10 | 2026-11-05 04:06:56 | enrutamiento JEV | P-CAJA@demo | APROBADO · jev_sin_configurar | modo local sin --api: JEV no consume inferencia (cero tokens); fail-open de la capa de enrutamiento, la spec sigue |
| 11 | 2026-11-05 04:06:56 | transacción (la puerta) | — | #141 aplicado | Venta de continuidad de la cafetería POR LA PUERTA: ticket TICKET-0002 (1 latte + 1 croissant · total 9.25, pago con tarjeta) registrado en D-VENTAS por P-CAJA, y el consumo de 40 g de granos etíopes descontado del saldo en D-STOCK por P-BODEGA (escritor único por almacén); demuestra que el dominio sigue operando tras la demostración, no solo una vez. Sin SQL libre, con preflight determinista y enrutamiento JEV fail-open |

## 6. Los changesets que levantaron el proyecto

| # | Fecha y hora | Cambios | Estado | Motivo (extracto) |
|---|---|---|---|---|
| 138 | 2026-11-05 03:40:21 | 11 | aplicado | Proyecto demostrador comercial TGD (cafetería) · fundación del dominio POR LA PUERTA: ADR-CAFE-01 (política de |
| 139 | 2026-11-05 03:40:21 | 2 | aplicado | Venta normal de la cafetería POR LA PUERTA: ticket TICKET-0001 (2 capuchinos + 1 croissant · total 12.50) regi |
| 140 | 2026-11-05 03:41:59 | 1 | aplicado | Proyecto demostrador comercial TGD (cafetería) · aristas del grafo de dependencias para el dominio de la cafet |
| 141 | 2026-11-05 04:06:56 | 2 | aplicado | Venta de continuidad de la cafetería POR LA PUERTA: ticket TICKET-0002 (1 latte + 1 croissant · total 9.25, pa |

La cadena completa del paquete tiene **154 eslabones** (aplicados y abortados, sin cortes); los abortos documentados son parte del método: la puerta es fail-closed y el diario enseña. Las salidas estructuradas (`changeset_outcome`) de estas transacciones:

| Changeset | Veredicto final | Fecha y hora |
|---|---|---|
| 138 | COMMIT_VERDE | 2026-11-05T03:40:21Z |
| 139 | COMMIT_VERDE | 2026-11-05T03:40:21Z |
| 140 | COMMIT_VERDE | 2026-11-05T03:41:59Z |
| 141 | COMMIT_VERDE | 2026-11-05T04:06:56Z |

## 7. Cómo se levanta y cómo se verifica (sin instalar nada)

```bash
cd <raíz_del_paquete>   # el directorio que contiene 01_Motor_SSoT/
python3 01_Motor_SSoT/tgd_validate.py     # → VEREDICTO: VERDE, exit 0
python3 01_Motor_SSoT/tgd_dict_check.py   # → VEREDICTO: VERDE (diccionario)
python3 01_Motor_SSoT/tgd_generate_project_docs.py \
        --decision ADR-CAFE-01 --slug CAFETERIA \
        --specs 04_Evidencia_Correcciones/herencia_agnostica/specs_dominio_heredado \
        --evidencia 04_Evidencia_Correcciones/herencia_agnostica/logs_demo   # regenera ESTA documentación
```

El paso a paso completo —con los veredictos registrados en la evidencia y las consultas SQL con sus conteos esperados— está en `VERIFICACION_CAFETERIA.md` (también generado por el motor).

## 8. Características probadas (cada afirmación respaldada por filas de la base)

- **Se levanta:** validador en VERDE — «VEREDICTO: VERDE — 35/35 verificaciones conformes, 0 defecto(s) bloqueante(s)» registrado en la evidencia (2 corrida(s)).
- **Fail-closed en preflight:** 3 intento(s) rechazado(s) con código estable, fila persistida en `preflight_rejects` (cero daño).
- **Zero Trust de herramientas:** 1 bloqueo(s) `BROKER_NO_DECLARADA` en `broker_events` (herramienta no declarada).
- **Operaciones reales registradas:** 2 registro(s) en `store_records` y 4/4 transacciones del dominio con `COMMIT_VERDE` en `changeset_outcome`.
- **Escritor único por almacén:** declarado en `stores.writer` + `store_writers` y cotejado contra el grafo (arista `afecta` o flujo activo: quién escribe qué coincide con quién alcanza qué).
- **Fail-open documentado en JEV:** 3 evaluación(es) persistidas en `jev_evaluations` con su estado; la puerta determinista aplica igual con o sin enrutamiento remoto.
- **Event sourcing íntegro:** 154 eslabones en la cadena de transacciones, sin cortes; nada se borra ni se edita.
- **Diccionario matemático propio:** átomos `movimiento`, `ticket` con formato y regla declarados (ref ADR-CAFE-01).
