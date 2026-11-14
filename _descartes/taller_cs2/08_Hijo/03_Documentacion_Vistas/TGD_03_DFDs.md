# TGD — Diagramas de Flujo de Datos y Diccionario de Datos

> Vista generada automáticamente desde `tgd_core.db` (ADR-010). Las figuras .mermaid acompañan a este documento en `mermaid/` (junto a esta vista) y su render exitoso valida que cada fuente parsea y cierra.
>
> GLOBAL_STATE_HASH: `a53f14a9d59e9e0d633f6ee5d5df7349eb016234f1686c114ec975d9659d3c19` · 12 rutas activas en figuras · 12 rutas activas en diccionario · 5 átomos · 1 registros de almacén

## Nivel 0 — el taller y su contexto

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart TB


    classDef proc fill:#EFF6FF,stroke:#3B82F6,stroke-width:1.5px
    classDef store fill:#F0FDF4,stroke:#10B981,stroke-width:1.5px
    classDef ent fill:#FFF7ED,stroke:#F59E0B,stroke-width:1.5px

```

### Nodos del nivel

| Elemento | Tipo | Nombre / regla que impone |
|---|---|---|

### Flujos del nivel

| Flujo | Composición | Origen → destino |
|---|---|---|

## Nivel 1 — procesos cardinales y almacenes estructurales

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart TB
    ACTA1[("Actas del juez")]
    GATE1["Gate de cambios"]
    GOB1["Gobierno documental"]
    JUEZ1["Juez del veredicto"]
    REG1[("Registro canónico")]

    JUEZ1 -->|"acta firmada"| ACTA1
    GATE1 -->|"acta sin firmar"| JUEZ1
    GOB1 -->|"documentos gobernados"| REG1

    classDef proc fill:#EFF6FF,stroke:#3B82F6,stroke-width:1.5px
    classDef store fill:#F0FDF4,stroke:#10B981,stroke-width:1.5px
    classDef ent fill:#FFF7ED,stroke:#F59E0B,stroke-width:1.5px
    class GATE1,GOB1,JUEZ1 proc;
    class ACTA1,REG1 store;

```

### Nodos del nivel

| Elemento | Tipo | Nombre / regla que impone |
|---|---|---|
| ACTA1 | almacén | Actas del juez — escritor: JUEZ1 |
| GATE1 | proceso | Gate de cambios — Puerta de enmiendas: toda escritura del SSoT pasa por tgd_amend |
| GOB1 | proceso | Gobierno documental — Escribe y mantiene el registro canónico del SSoT |
| JUEZ1 | proceso | Juez del veredicto — Validador: emite el veredicto y su diario |
| REG1 | almacén | Registro canónico — escritor: GOB1 |

### Flujos del nivel

| Flujo | Composición | Origen → destino |
|---|---|---|
| acta firmada | `documento` | JUEZ1 → ACTA1 |
| acta sin firmar | `documento` | GATE1 → JUEZ1 |
| documentos gobernados | `documento` | GOB1 → REG1 |

## Nivel 2 — la aduana (P2) y el gate (P6), con el juez P8

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart TB
    COLA1[("Cola humana de decisiones")]
    COT1["Cotejo de objeciones"]
    DER1[("Derivados del SSoT")]
    ENT_PROPIETARIO(["Propietario"])
    EVI1[("Evidencia de fases")]
    GEN1["Generador de expediente"]
    GOB1["Gobierno documental"]
    GRAF1[("Grafo de derivaciones")]
    MUL1["Producción del adoptante"]
    NOT1["Notificador de pausa"]
    OPS1["Operación del adoptante"]
    PUB1["Publicador de vistas"]
    REG2[("Diario operativo")]
    REG3[("Archivo de entregables")]
    SIN1["Sincronizador del grafo"]

    COT1 -->|"cola humana de decisiones"| COLA1
    PUB1 -->|"derivados publicados"| DER1
    MUL1 -->|"entregables producidos"| REG3
    GOB1 -->|"evidencia de fases"| EVI1
    GRAF1 -->|"grafo sincronizado"| SIN1
    OPS1 -->|"movimiento operativo"| REG2
    NOT1 -->|"notificación de pausa"| ENT_PROPIETARIO
    ENT_PROPIETARIO -->|"objeciones + disenso"| COT1
    GEN1 -->|"readme_regenerado"| PUB1

    classDef proc fill:#EFF6FF,stroke:#3B82F6,stroke-width:1.5px
    classDef store fill:#F0FDF4,stroke:#10B981,stroke-width:1.5px
    classDef ent fill:#FFF7ED,stroke:#F59E0B,stroke-width:1.5px
    class COT1,GEN1,GOB1,MUL1,NOT1,OPS1,PUB1,SIN1 proc;
    class COLA1,DER1,EVI1,GRAF1,REG2,REG3 store;
    class ENT_PROPIETARIO ent;

```

### Nodos del nivel

| Elemento | Tipo | Nombre / regla que impone |
|---|---|---|
| COLA1 | almacén | Cola humana de decisiones — escritor: COT1 |
| COT1 | proceso | Cotejo de objeciones — Cotejo de objeciones y disenso del Propietario contra el registro antes de cerrar: sin disenso evaluado no hay veredicto |
| DER1 | almacén | Derivados del SSoT — escritor: PUB1 |
| ENT-PROPIETARIO | humano | Decididor humano final (voz y voto) |
| EVI1 | almacén | Evidencia de fases — escritor: GOB1 |
| GEN1 | proceso | Generador de expediente — tgd_generate_project_docs: expediente del sistema desde el SSoT |
| GOB1 | proceso | Gobierno documental — Escribe y mantiene el registro canónico del SSoT |
| GRAF1 | almacén | Grafo de derivaciones — escritor: SIN1 |
| MUL1 | proceso | Producción del adoptante — Artefactos y entregables del dominio del adoptante |
| NOT1 | proceso | Notificador de pausa — Notifica pausas y bloqueos que requieren decisión humana |
| OPS1 | proceso | Operación del adoptante — Procesos del dominio del adoptante |
| PUB1 | proceso | Publicador de vistas — tgd_generate_views + tgd_manifest: publicación atómica UNA corrida |
| REG2 | almacén | Diario operativo — escritor: OPS1 |
| REG3 | almacén | Archivo de entregables — escritor: MUL1 |
| SIN1 | proceso | Sincronizador del grafo — Mantiene el grafo de derivaciones coherente con el SSoT |

### Flujos del nivel

| Flujo | Composición | Origen → destino |
|---|---|---|
| cola humana de decisiones | `documento` | COT1 → COLA1 |
| derivados publicados | `documento` | PUB1 → DER1 |
| entregables producidos | `pieza` | MUL1 → REG3 |
| evidencia de fases | `documento` | GOB1 → EVI1 |
| grafo sincronizado | `documento` | GRAF1 → SIN1 |
| movimiento operativo | `movimiento` | OPS1 → REG2 |
| notificación de pausa | `documento` | NOT1 → ENT-PROPIETARIO |
| objeciones + disenso | `documento` | ENT-PROPIETARIO → COT1 |
| readme_regenerado | `documento` | GEN1 → PUB1 |

## Nivel 3 — el corazón del ciclo de agentes (P4.1–P4.3)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart TB


    classDef proc fill:#EFF6FF,stroke:#3B82F6,stroke-width:1.5px
    classDef store fill:#F0FDF4,stroke:#10B981,stroke-width:1.5px
    classDef ent fill:#FFF7ED,stroke:#F59E0B,stroke-width:1.5px

```

### Nodos del nivel

| Elemento | Tipo | Nombre / regla que impone |
|---|---|---|

### Flujos del nivel

| Flujo | Composición | Origen → destino |
|---|---|---|

## Diccionario de datos — elementos elementales (§7)

| Elemento | Formato o dominio | Regla que lo gobierna | Ref |
|---|---|---|---|
| `ELEM-VEREDICTO-PAUSA` | veredicto del juez con estado PAUSA: bloquea commit y notifica (fail-closed) | en PAUSA el commit se bloquea y el propietario recibe la notificación | ADR-100 |
| `PAUSA` | estado de pausa del juez: {motivo, notificación} | PAUSA bloquea el commit y notifica al propietario (fail-closed) | None |
| `documento` | documento gobernado del SSoT | todo documento del registro canónico lleva su decisión de Nivel 1 | None |
| `movimiento` | movimiento operativo | operación del dominio del adoptante con sello y SLA | None |
| `pieza` | entregable producido | artefacto producido con resguardo | None |

## Registros de almacén (§9)

| Almacén | Registro | Composición |
|---|---|---|
| ACTA1 | `ACTA-V3` | `{"raiz_firmada": "raiz_merkle_evidencia", "entrada_evidencia": "04_Evidencia_Correcciones/", "fase": "V3", "tipo": "hijo_agnostico"}` |

## Literales de dominio

`documento`, `movimiento`, `pieza`

## Almacenes D1–D9

### ACTA1 — Actas del juez

- Tecnología: None · Escritor primario: **JUEZ1** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Diario del juez: outcomes y actas firmadas

### COLA1 — Cola humana de decisiones

- Tecnología: None · Escritor primario: **COT1** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Preguntas al Propietario pendientes de decisión

### DER1 — Derivados del SSoT

- Tecnología: None · Escritor primario: **PUB1** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Vistas y documentación generada — reconstruible 100% desde EVI1 (regenerado por generate_views/docs)

### EVI1 — Evidencia de fases

- Tecnología: None · Escritor primario: **GOB1** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Evidencia VIVA y estable de fases (logs, jsons, actas) — fuente única de reconstrucción del almacén derivado

### GRAF1 — Grafo de derivaciones

- Tecnología: None · Escritor primario: **SIN1** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Aristas del sistema (deriva/afecta/autoriza)

### REG1 — Registro canónico

- Tecnología: None · Escritor primario: **GOB1** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Almacén de documentos gobernados (SSoT)

### REG2 — Diario operativo

- Tecnología: None · Escritor primario: **OPS1** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Movimientos del dominio del adoptante

### REG3 — Archivo de entregables

- Tecnología: None · Escritor primario: **MUL1** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Entregables y artefactos producidos

## Escritores declarados por almacén (ADR-013, H08)

| Almacén | Escritor | Registro | Motivo |
|---|---|---|---|
| ACTA1 | JUEZ1 | `ACTA-V3` | el juez firma el acta, no el gate (F07) |
| COLA1 | COT1 | `objeciones + disenso` | el cotejo deposita los conflictos humanos |
| DER1 | PUB1 | `documento` | el publicador deposita los derivados |
| EVI1 | GOB1 | `documento` | gobierno documental deposita la evidencia |
| REG1 | GOB1 | `documento` | escritor primario del registro canónico |
| REG2 | OPS1 | `movimiento` | escritor primario del diario operativo |
| REG3 | MUL1 | `pieza` | escritor primario del archivo de entregables |

## Fan-out de flujos por proceso (límite 8, H12)

| Proceso | Vecinos por flujos activos | Estado |
|---|---|---|
| COT1 | 2 | dentro del límite |
| GATE1 | 1 | dentro del límite |
| GEN1 | 1 | dentro del límite |
| GOB1 | 2 | dentro del límite |
| JUEZ1 | 2 | dentro del límite |
| MUL1 | 1 | dentro del límite |
| NOT1 | 1 | dentro del límite |
| OPS1 | 1 | dentro del límite |
| PUB1 | 2 | dentro del límite |
| SIN1 | 1 | dentro del límite |

## Reglas de integridad del diccionario

| Código | Criterio | Cotejo |
|---|---|---|

