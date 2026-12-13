# TGD — Diagramas de Flujo de Datos y Diccionario de Datos

> Vista generada automáticamente desde `tgd_core.db` (ADR-010). Las figuras .mermaid acompañan a este documento en `mermaid/` (junto a esta vista) y su render exitoso valida que cada fuente parsea y cierra.
>
> GLOBAL_STATE_HASH: `aebae40b6ffd1d157797d5e6174f18e41c850aac2b605abb9910c56cc26f87cd` · 101 rutas activas en figuras · 101 rutas activas en diccionario · 170 átomos · 90 registros de almacén

## Nivel 0 — el taller y su contexto

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart TB
    D_STOCK[("Registro de granos y stock")]
    D_VENTAS[("Registro de tickets de venta")]
    E1(["Cliente"])
    E2(["Propietario"])
    E3(["Autoridad externa"])
    E4(["Ecosistema técnico"])
    P_BODEGA["Inventario (bodega)"]
    P_CAJA["Ventas (caja)"]
    TGD(["TGD (el taller)"])

    TGD -->|"actas · reportes de conflicto · deudas y waivers"| E2
    P_BODEGA -->|"actualizacion de stock"| D_STOCK
    E3 -->|"ancla con frescura"| TGD
    E4 -->|"artefactos capturados con hash"| TGD
    P_CAJA -->|"cobro del ticket"| D_VENTAS
    TGD -->|"contratos y grafo vía adaptadores"| E4
    TGD -->|"código + documentación deterministas"| E1
    E2 -->|"decisiones firmadas · enmiendas aprobadas"| TGD
    TGD -->|"raíz Merkle a anclar"| E3
    TGD -->|"rechazo con motivo exacto"| E1
    E1 -->|"requerimientos validados"| TGD

    classDef proc fill:#EFF6FF,stroke:#3B82F6,stroke-width:1.5px
    classDef store fill:#F0FDF4,stroke:#10B981,stroke-width:1.5px
    classDef ent fill:#FFF7ED,stroke:#F59E0B,stroke-width:1.5px
    class P_BODEGA,P_CAJA,TGD proc;
    class D_STOCK,D_VENTAS store;
    class E1,E2,E3,E4 ent;

```

### Nodos del nivel

| Elemento | Tipo | Nombre / regla que impone |
|---|---|---|
| D-STOCK | almacén | Registro de granos y stock — escritor: P-BODEGA |
| D-VENTAS | almacén | Registro de tickets de venta — escritor: P-CAJA |
| E1 | entidad externa | Entrega requerimientos solo en el formato estricto validado; lo que no valida se rechaza con motivo exacto (ADR-005) |
| E2 | entidad externa | Resuelve puntos humanos declarados; firma waivers y enmiendas constitucionales (PDR-006); escribe la resolución firmada en D9 (ADR-013) |
| E3 | entidad externa | Ancla raíces Merkle con frescura máxima; un ancla vencido no respalda nada (ADR-002) |
| E4 | entidad externa | Provee lenguajes y servicios; se accede solo por adaptadores con contrato (ADR-008) |
| P-BODEGA | proceso | Inventario (bodega) — proceso de inventario: registra entradas y consumos de granos en D-STOCK |
| P-CAJA | proceso | Ventas (caja) — proceso de cobro: registra el ticket de cada venta en D-VENTAS y consulta el saldo de D-STOCK |
| TGD | rol | El taller completo actuando como un proceso único frente al mundo: frontera del sistema en el nivel 0 (E1↔TGD, TGD↔E2/E3/E4). Declarado en el SSoT para retirar la whitelist hardcodeada del validador y del generador de vistas (pseudo-nodo, auditoría fase 4). |

### Flujos del nivel

| Flujo | Composición | Origen → destino |
|---|---|---|
| actas · reportes de conflicto · deudas y waivers | `acta + { reporte_conflicto } + { deuda } + { waiver }` | TGD → E2 |
| actualizacion de stock | `{ movimiento }` | P-BODEGA → D-STOCK |
| ancla con frescura | `ts_ancla + max_age` | E3 → TGD |
| artefactos capturados con hash | `{ artefacto }` | E4 → TGD |
| cobro del ticket | `{ ticket }` | P-CAJA → D-VENTAS |
| contratos y grafo vía adaptadores | `{ contrato_archivo } + { arista }` | TGD → E4 |
| código + documentación deterministas | `{ contrato_archivo } + { registro_decision } + { entrada_evidencia } + raiz_firmada` | TGD → E1 |
| decisiones firmadas · enmiendas aprobadas | `decision_humana + firma_humana + { registro_decision · estado_registro = accepted }` | E2 → TGD |
| raíz Merkle a anclar | `sha256_hex + firma_ed25519 + key_id` | TGD → E3 |
| rechazo con motivo exacto | `codigo_defecto + regla + cita_localizable` | TGD → E1 |
| requerimientos validados | `{ regla }` | E1 → TGD |

## Nivel 1 — procesos cardinales y almacenes estructurales

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart TB
    D1[("Tríada documental")]
    D2[("Requerimientos canónicos y matriz de cobertura")]
    D3[("Almacén de contratos")]
    D4[("Cachés de contexto (C1 tabla · C2 herramientas · C3 testeo)")]
    D5[("Evidencia append-only (JSONL · Merkle)")]
    D6[("Registro de veredictos y deudas")]
    D7[("Grafo de impacto (nodos · aristas tipadas)")]
    D8[("Índice SQLite de la evidencia (WAL · Repository)")]
    E1(["Cliente"])
    E2(["Propietario"])
    E3(["Autoridad externa"])
    P_FRONTEND["Superficie local gobernada"]
    P_FRONTEND_HARNESS["DetecciÃ³n de harness"]
    P_FRONTEND_INTAKE["Intake documentoâ†’propuesta"]
    P_FRONTEND_PROY["ProyecciÃ³n read-only"]
    P_FRONTEND_REG["Registro aditivo"]
    P1["Gobierno documental"]
    P2["Motor de compatibilidad"]
    P3["Contratos y sincronización"]
    P4["Flujo de subagentes"]
    P5["Evidencia y anclaje"]
    P6["Gate determinista"]
    P7["Publicación y acta"]
    P8["Juez independiente"]
    P9["Generador de README"]
    REGISTRO_SSOT_META(["Registro de metadatos de estado"])

    P_FRONTEND_INTAKE -->|"FRONTEND · intake → puerta"| P4
    REGISTRO_SSOT_META -->|"FRONTEND Â· SSoT â†’ proyecciÃ³n"| P_FRONTEND_PROY
    E1 -->|"FRONTEND Â· documento â†’ intake"| P_FRONTEND_INTAKE
    P_FRONTEND_HARNESS -->|"FRONTEND Â· harness â†’ registro"| P_FRONTEND_REG
    P_FRONTEND_INTAKE -->|"FRONTEND Â· intake â†’ puerta"| P4
    P_FRONTEND_PROY -->|"FRONTEND Â· proyecciÃ³n â†’ registro"| P_FRONTEND_REG
    P_FRONTEND -->|"FRONTEND Â· superficie â†’ harness"| P_FRONTEND_HARNESS
    P_FRONTEND -->|"FRONTEND Â· superficie â†’ intake"| P_FRONTEND_INTAKE
    P_FRONTEND -->|"FRONTEND Â· superficie â†’ proyecciÃ³n"| P_FRONTEND_PROY
    P_FRONTEND -->|"FRONTEND Â· superficie â†’ registro"| P_FRONTEND_REG
    D2 -->|"RC cubiertos o cubribles"| P1
    P7 -->|"acta + README"| E2
    P8 -->|"acta firmada por el juez"| D6
    P6 -->|"acta sin firmar"| P8
    E3 -->|"ancla con frescura"| P5
    D1 -->|"autorizan"| P3
    P4 -->|"cambios de código + contexto"| P6
    P4 -->|"claims + artefactos"| P5
    P5 -->|"claims al acta"| P7
    D8 -->|"consulta del índice"| P6
    D4 -->|"contexto del predecesor"| P4
    D3 -->|"contrato vigente"| P4
    P3 -->|"contratos nuevos o sincronizados"| D3
    D1 -->|"criterios a cotejar"| P6
    D6 -->|"deudas"| P7
    E1 -->|"docs externos"| P2
    P1 -->|"enmiendas → documentos vigentes"| D1
    P7 -->|"entrega"| E1
    P3 -->|"estructura al grafo"| D7
    P5 -->|"evidencia firmada"| D5
    D7 -->|"grafo sincronizado"| P4
    P5 -->|"hashes a indexar"| D8
    D7 -->|"impacto a invalidar"| P4
    P6 -->|"notificación de pausa"| E2
    P5 -->|"raíz a anclar"| E3
    P9 -->|"readme_regenerado → acta"| P7
    P2 -->|"reportes de conflicto"| E2
    E2 -->|"resolución firmada"| P2
    D5 -->|"respaldo"| P6
    D3 -->|"símbolos y características"| P9

    classDef proc fill:#EFF6FF,stroke:#3B82F6,stroke-width:1.5px
    classDef store fill:#F0FDF4,stroke:#10B981,stroke-width:1.5px
    classDef ent fill:#FFF7ED,stroke:#F59E0B,stroke-width:1.5px
    class P_FRONTEND,P_FRONTEND_HARNESS,P_FRONTEND_INTAKE,P_FRONTEND_PROY,P_FRONTEND_REG,P1,P2,P3,P4,P5,P6,P7,P8,P9 proc;
    class D1,D2,D3,D4,D5,D6,D7,D8 store;
    class E1,E2,E3,REGISTRO_SSOT_META ent;

```

### Nodos del nivel

| Elemento | Tipo | Nombre / regla que impone |
|---|---|---|
| D1 | almacén | Tríada documental — escritor: P1 |
| D2 | almacén | Requerimientos canónicos y matriz de cobertura — escritor: P2.3 |
| D3 | almacén | Almacén de contratos — escritor: P3 |
| D4 | almacén | Cachés de contexto (C1 tabla · C2 herramientas · C3 testeo) — escritor: P4 |
| D5 | almacén | Evidencia append-only (JSONL · Merkle) — escritor: P5 |
| D6 | almacén | Registro de veredictos y deudas — escritor: P8 |
| D7 | almacén | Grafo de impacto (nodos · aristas tipadas) — escritor: P3 |
| D8 | almacén | Índice SQLite de la evidencia (WAL · Repository) — escritor: P5 |
| E1 | entidad externa | Entrega requerimientos solo en el formato estricto validado; lo que no valida se rechaza con motivo exacto (ADR-005) |
| E2 | entidad externa | Resuelve puntos humanos declarados; firma waivers y enmiendas constitucionales (PDR-006); escribe la resolución firmada en D9 (ADR-013) |
| E3 | entidad externa | Ancla raíces Merkle con frescura máxima; un ancla vencido no respalda nada (ADR-002) |
| P-FRONTEND | proceso | Superficie local gobernada — Proyecta el SSoT en vivo, recibe documentaciÃ³n y altas como propuestas, detecta el harness y sirve de instrumento de auditorÃ­a; no escribe la BD |
| P-FRONTEND-HARNESS | proceso | DetecciÃ³n de harness — Proceso/entorno/configs â†’ harness activo; adaptadores CLI sin MCP; instaladoâ‰ usado |
| P-FRONTEND-INTAKE | proceso | Intake documentoâ†’propuesta — DocumentaciÃ³n citada â†’ reglas, entidades y gaps M0â€“M4; salida = propuesta fuera del SSoT |
| P-FRONTEND-PROY | proceso | ProyecciÃ³n read-only — BD readOnly+query_only â†’ gateway â†’ SSE â†’ UI; cada nÃºmero con check y artefacto |
| P-FRONTEND-REG | proceso | Registro aditivo — Capacidades, skills, MCP, plugins y CLI: censo instalado-vs-usado; contrato+negativa+ADR |
| P1 | proceso | Gobierno documental — Redacta y versiona la tríada; consume enmiendas aprobadas y produce documentos vigentes con identidad y firma |
| P2 | proceso | Motor de compatibilidad — Absorbe documentos externos del cliente y produce requerimientos canónicos con matriz de cobertura y cola de conflictos |
| P3 | proceso | Contratos y sincronización — Genera el contrato de cada archivo nuevo, sincroniza contratos tras cada cambio y proyecta la estructura al grafo D7 |
| P4 | proceso | Flujo de subagentes — Ejecuta el ciclo secuencial: buscar y depositar, absorber y ampliar, diseñar-ejecutar-revisar; produce cambios y contextos |
| P5 | proceso | Evidencia y anclaje — Colecta claims con artefactos, construye el árbol Merkle, firma y ancla; indexa los hashes en D8 y produce la prueba verificable |
| P6 | proceso | Gate determinista — Coteja todo contra los documentos vigentes; emite VERDE, ROJO o PAUSA; bloquea desvíos y ejecuciones no autorizadas |
| P7 | proceso | Publicación y acta — Cierra el ciclo con acta reconciliada, README regenerado y, en Modo Build, el empaquetado del propio taller |
| P8 | proceso | Juez independiente — Firma el acta del ciclo tras verificar que el veredicto del gate está respaldado por la evidencia citada |
| P9 | proceso | Generador de README — Recorre archivos y contratos, lee símbolos y características, los relaciona con la documentación fundacional y autogenera el README del proyecto tras cada cambio estructural |
| REGISTRO:SSOT_META | almacén lógico | Nodo de registro (ADR-033-REG): agrupa las claves de ssot_meta para que cada una tenga procedencia en el grafo de impacto; no aporta autoridad semantica. |

### Flujos del nivel

| Flujo | Composición | Origen → destino |
|---|---|---|
| FRONTEND · intake → puerta | `criterio_verificable + estado_registro` | P-FRONTEND-INTAKE → P4 |
| FRONTEND Â· SSoT â†’ proyecciÃ³n | `sha256_hex + estado_registro` | REGISTRO:SSOT_META → P-FRONTEND-PROY |
| FRONTEND Â· documento â†’ intake | `documento_cliente + regla + cita_localizable` | E1 → P-FRONTEND-INTAKE |
| FRONTEND Â· harness â†’ registro | `rol_agente + tipo_nodo` | P-FRONTEND-HARNESS → P-FRONTEND-REG |
| FRONTEND Â· intake â†’ puerta | `criterio_verificable + estado_registro` | P-FRONTEND-INTAKE → P4 |
| FRONTEND Â· proyecciÃ³n â†’ registro | `tipo_nodo + id_nodo` | P-FRONTEND-PROY → P-FRONTEND-REG |
| FRONTEND Â· superficie â†’ harness | `rol_agente + tipo_nodo` | P-FRONTEND → P-FRONTEND-HARNESS |
| FRONTEND Â· superficie â†’ intake | `documento_cliente + cita_localizable` | P-FRONTEND → P-FRONTEND-INTAKE |
| FRONTEND Â· superficie â†’ proyecciÃ³n | `sha256_hex + estado_registro` | P-FRONTEND → P-FRONTEND-PROY |
| FRONTEND Â· superficie â†’ registro | `tipo_nodo + id_nodo` | P-FRONTEND → P-FRONTEND-REG |
| RC cubiertos o cubribles | `{ cruce_cobertura · estado_cobertura = [ cubierto · cubrible ] }` | D2 → P1 |
| acta + README | `acta + readme_regenerado` | P7 → E2 |
| acta firmada por el juez | `acta` | P8 → D6 |
| acta sin firmar | `acta` | P6 → P8 |
| ancla con frescura | `ts_ancla + max_age` | E3 → P5 |
| autorizan | `{ ref_nivel1 }` | D1 → P3 |
| cambios de código + contexto | `diff + { entrada_contexto }` | P4 → P6 |
| claims + artefactos | `{ claim + artefacto + sha256_hex }` | P4 → P5 |
| claims al acta | `{ claim }` | P5 → P7 |
| consulta del índice | `{ indice_evidencia }` | D8 → P6 |
| contexto del predecesor | `{ entrada_contexto } + { entrada_herramientas }` | D4 → P4 |
| contrato vigente | `contrato_archivo + version` | D3 → P4 |
| contratos nuevos o sincronizados | `{ contrato_archivo }` | P3 → D3 |
| criterios a cotejar | `{ criterio_verificable }` | D1 → P6 |
| deudas | `{ deuda }` | D6 → P7 |
| docs externos | `documento_cliente` | E1 → P2 |
| enmiendas → documentos vigentes | `{ registro_decision · estado_registro = accepted }` | P1 → D1 |
| entrega | `{ contrato_archivo } + { registro_decision } + raiz_firmada` | P7 → E1 |
| estructura al grafo | `{ nodo } + { arista }` | P3 → D7 |
| evidencia firmada | `{ entrada_evidencia } + raiz_firmada` | P5 → D5 |
| grafo sincronizado | `sha256_hex + fecha_iso` | D7 → P4 |
| hashes a indexar | `{ indice_evidencia } + raiz_indizada` | P5 → D8 |
| impacto a invalidar | `{ arista · tipo_arista = afecta }` | D7 → P4 |
| notificación de pausa | `codigo_defecto + severidad + id_registro` | P6 → E2 |
| raíz a anclar | `sha256_hex + firma_ed25519 + key_id` | P5 → E3 |
| readme_regenerado → acta | `readme_regenerado` | P9 → P7 |
| reportes de conflicto | `{ reporte_conflicto }` | P2 → E2 |
| resolución firmada | `decision_humana + firma_humana` | E2 → P2 |
| respaldo | `{ entrada_evidencia }` | D5 → P6 |
| símbolos y características | `{ simbolo } + { conexion }` | D3 → P9 |

## Nivel 2 — la aduana (P2) y el gate (P6), con el juez P8

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart TB
    D1[("Tríada documental")]
    D2[("Requerimientos canónicos y matriz de cobertura")]
    D3[("Almacén de contratos")]
    D5[("Evidencia append-only (JSONL · Merkle)")]
    D6[("Registro de veredictos y deudas")]
    D9[("Cola de revisión humana")]
    E1(["Cliente"])
    E2(["Propietario"])
    P1["Gobierno documental"]
    P2_1["Extracción"]
    P2_2["Canonización"]
    P2_3["Cruce de cobertura"]
    P4["Flujo de subagentes"]
    P6_1["Cotejo"]
    P6_2["Veredicto"]
    P6_3["Registro"]
    P7["Publicación y acta"]
    P8["Juez independiente"]
    paquete_listo["paquete_listo"]

    P6_2 -->|"PAUSA: enmienda primero"| P1
    E1 -->|"PDF · normativa · política"| P2_1
    P2_3 -->|"RC a enmendar"| P1
    P2_2 -->|"RC obligatoriedad"| P2_3
    P8 -->|"acta firmada por el juez"| D6
    P6_3 -->|"acta sin firmar"| P8
    D9 -->|"cola humana"| E2
    P2_3 -->|"conflictos + opciones"| D9
    D3 -->|"contratos"| P6_1
    D3 -->|"contratos"| P2_3
    D1 -->|"criterios vigentes"| P6_1
    D1 -->|"decisiones vigentes"| P2_3
    P6_1 -->|"defectos con código"| P6_2
    D6 -->|"deudas + waivers"| P6_3
    P4 -->|"diff del ciclo"| P6_1
    P6_2 -->|"enmienda pendiente"| P1
    P2_3 -->|"matriz cubierto·cubrible·conflicto"| D2
    P6_2 -->|"notificación de pausa"| E2
    paquete_listo -->|"paquete_instalable"| P7
    P2_1 -->|"reglas extraídas"| P2_2
    D9 -->|"resolución aplicada"| P2_3
    D5 -->|"respaldo de claims"| P6_1
    P6_2 -->|"veredicto"| P6_3

    classDef proc fill:#EFF6FF,stroke:#3B82F6,stroke-width:1.5px
    classDef store fill:#F0FDF4,stroke:#10B981,stroke-width:1.5px
    classDef ent fill:#FFF7ED,stroke:#F59E0B,stroke-width:1.5px
    class P1,P2_1,P2_2,P2_3,P4,P6_1,P6_2,P6_3,P7,P8,paquete_listo proc;
    class D1,D2,D3,D5,D6,D9 store;
    class E1,E2 ent;

```

### Nodos del nivel

| Elemento | Tipo | Nombre / regla que impone |
|---|---|---|
| D1 | almacén | Tríada documental — escritor: P1 |
| D2 | almacén | Requerimientos canónicos y matriz de cobertura — escritor: P2.3 |
| D3 | almacén | Almacén de contratos — escritor: P3 |
| D5 | almacén | Evidencia append-only (JSONL · Merkle) — escritor: P5 |
| D6 | almacén | Registro de veredictos y deudas — escritor: P8 |
| D9 | almacén | Cola de revisión humana — escritor: P2.3 |
| E1 | entidad externa | Entrega requerimientos solo en el formato estricto validado; lo que no valida se rechaza con motivo exacto (ADR-005) |
| E2 | entidad externa | Resuelve puntos humanos declarados; firma waivers y enmiendas constitucionales (PDR-006); escribe la resolución firmada en D9 (ADR-013) |
| P1 | proceso | Gobierno documental — Redacta y versiona la tríada; consume enmiendas aprobadas y produce documentos vigentes con identidad y firma |
| P2.1 | proceso | Extracción — Documento externo → reglas extraídas con cita localizable |
| P2.2 | proceso | Canonización — Reglas extraídas → requerimientos canónicos numerados con obligatoriedad |
| P2.3 | proceso | Cruce de cobertura — RC + tríada + contratos → matriz |
| P4 | proceso | Flujo de subagentes — Ejecuta el ciclo secuencial: buscar y depositar, absorber y ampliar, diseñar-ejecutar-revisar; produce cambios y contextos |
| P6.1 | proceso | Cotejo — Diff del ciclo + documentos vigentes + contratos → lista de defectos con código estable |
| P6.2 | proceso | Veredicto — Defectos + deudas + waivers firmados → VERDE, ROJO o PAUSA |
| P6.3 | proceso | Registro — Veredicto + evidencia del ciclo → acta con firma del juez y entrada en el registro de veredictos |
| P7 | proceso | Publicación y acta — Cierra el ciclo con acta reconciliada, README regenerado y, en Modo Build, el empaquetado del propio taller |
| P8 | proceso | Juez independiente — Firma el acta del ciclo tras verificar que el veredicto del gate está respaldado por la evidencia citada |
| paquete_listo | proceso | paquete_listo — El zip instalable |

### Flujos del nivel

| Flujo | Composición | Origen → destino |
|---|---|---|
| PAUSA: enmienda primero | `codigo_defecto + { registro_decision · estado_registro = draft }` | P6.2 → P1 |
| PDF · normativa · política | `documento_cliente` | E1 → P2.1 |
| RC a enmendar | `{ rc · estado_cobertura = cubrible }` | P2.3 → P1 |
| RC obligatoriedad | `{ rc · grado_obligatoriedad }` | P2.2 → P2.3 |
| acta firmada por el juez | `acta` | P8 → D6 |
| acta sin firmar | `acta` | P6.3 → P8 |
| cola humana | `{ entrada_revision }` | D9 → E2 |
| conflictos + opciones | `{ reporte_conflicto · opcion_resolucion }` | P2.3 → D9 |
| contratos | `{ contrato_archivo }` | D3 → P2.3 · D3 → P6.1 |
| criterios vigentes | `{ criterio_verificable }` | D1 → P6.1 |
| decisiones vigentes | `{ registro_decision · estado_registro = accepted }` | D1 → P2.3 |
| defectos con código | `{ defecto }` | P6.1 → P6.2 |
| deudas + waivers | `{ deuda } + { waiver }` | D6 → P6.3 |
| diff del ciclo | `diff` | P4 → P6.1 |
| enmienda pendiente | `codigo_defecto + { registro_decision · estado_registro = draft }` | P6.2 → P1 |
| matriz cubierto·cubrible·conflicto | `{ cruce_cobertura }` | P2.3 → D2 |
| notificación de pausa | `codigo_defecto + severidad + id_registro` | P6.2 → E2 |
| paquete_instalable | `{ paquete }` | paquete_listo → P7 |
| reglas extraídas | `{ regla }` | P2.1 → P2.2 |
| resolución aplicada | `decision_humana + firma_humana` | D9 → P2.3 |
| respaldo de claims | `{ entrada_evidencia }` | D5 → P6.1 |
| veredicto | `veredicto` | P6.2 → P6.3 |

## Nivel 3 — el corazón del ciclo de agentes (P4.1–P4.3)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#EFF6FF","primaryBorderColor":"#3B82F6","primaryTextColor":"#1E293B","lineColor":"#94A3B8","fontSize":"14px","fontFamily":"sans-serif"}}}%%
flowchart TB
    C1[("C1 — tabla de contexto")]
    C2[("C2 — caché de herramientas")]
    C3[("C3 — caché de testeo")]
    P4_1["Constructor (Arquitecto)"]
    P4_2["Constructor ejecutor"]
    P4_3["Revisor adversarial"]
    P5["Evidencia y anclaje"]
    P6["Gate determinista"]
    P6_1["Cotejo"]
    d_comentarios[("comentarios")]
    d_efectos[("efectos")]
    d_enlaces[("enlaces")]
    d_generico_fuentes[("fuentes_generico")]
    d_items[("items")]
    d_media[("media")]
    d_metricas[("metricas")]
    d_modulos[("modulos")]
    d_multimedia_usb_fuentes[("fuentes_multimedia_usb")]
    d_perfiles[("perfiles")]
    d_promo_hub_fuentes[("fuentes_promo_hub")]
    d_secciones[("secciones")]
    d_sitio[("sitio")]
    d_sustituciones[("sustituciones")]
    entrada_del_ciclo(["entrada del ciclo"])
    p_comentarios["comentarios"]
    p_efectos["efectos"]
    p_enlaces["enlaces"]
    p_generico_fuentes["fuentes_generico"]
    p_items["items"]
    p_media["media"]
    p_metricas["metricas"]
    p_modulos["modulos"]
    p_multimedia_usb_fuentes["fuentes_multimedia_usb"]
    p_perfiles["perfiles"]
    p_promo_hub_fuentes["fuentes_promo_hub"]
    p_secciones["secciones"]
    p_sitio["sitio"]
    p_sustituciones["sustituciones"]

    p_generico_fuentes -->|"F-GENERICO-FUENTES"| d_generico_fuentes
    p_items -->|"F-GENERICO-items"| d_items
    p_multimedia_usb_fuentes -->|"F-MULTIMEDIA_USB-FUENTES"| d_multimedia_usb_fuentes
    p_modulos -->|"F-MULTIMEDIA_USB-modulos"| d_modulos
    p_promo_hub_fuentes -->|"F-PROMO_HUB-FUENTES"| d_promo_hub_fuentes
    p_comentarios -->|"F-PROMO_HUB-comentarios"| d_comentarios
    p_efectos -->|"F-PROMO_HUB-efectos"| d_efectos
    p_enlaces -->|"F-PROMO_HUB-enlaces"| d_enlaces
    p_media -->|"F-PROMO_HUB-media"| d_media
    p_metricas -->|"F-PROMO_HUB-metricas"| d_metricas
    p_perfiles -->|"F-PROMO_HUB-perfiles"| d_perfiles
    p_secciones -->|"F-PROMO_HUB-secciones"| d_secciones
    p_sitio -->|"F-PROMO_HUB-sitio"| d_sitio
    p_sustituciones -->|"F-PROMO_HUB-sustituciones"| d_sustituciones
    P4_1 -->|"búsquedas + consulta exacta"| C1
    P4_2 -->|"cambios de código"| P6
    P4_3 -->|"claims + artefactos"| P5
    entrada_del_ciclo -->|"consigna"| P4_1
    C1 -->|"contexto absorbido"| P4_2
    P4_2 -->|"diagnósticos nuevos"| C2
    P4_2 -->|"diseño del test"| P4_3
    P4_3 -->|"objeciones + disenso"| P6_1
    C2 -->|"qué ya corrió"| P4_1
    P4_2 -->|"registra impacto del test"| C3
    C3 -->|"selección de qué re-ejecutar"| P4_2
    P6 -->|"veredicto del turno"| P4_1

    classDef proc fill:#EFF6FF,stroke:#3B82F6,stroke-width:1.5px
    classDef store fill:#F0FDF4,stroke:#10B981,stroke-width:1.5px
    classDef ent fill:#FFF7ED,stroke:#F59E0B,stroke-width:1.5px
    class P4_1,P4_2,P4_3,P5,P6,P6_1,p_comentarios,p_efectos,p_enlaces,p_generico_fuentes,p_items,p_media,p_metricas,p_modulos,p_multimedia_usb_fuentes,p_perfiles,p_promo_hub_fuentes,p_secciones,p_sitio,p_sustituciones proc;
    class C1,C2,C3,d_comentarios,d_efectos,d_enlaces,d_generico_fuentes,d_items,d_media,d_metricas,d_modulos,d_multimedia_usb_fuentes,d_perfiles,d_promo_hub_fuentes,d_secciones,d_sitio,d_sustituciones store;
    class entrada_del_ciclo ent;

```

### Nodos del nivel

| Elemento | Tipo | Nombre / regla que impone |
|---|---|---|
| C1 | almacén (partición de D4) | C1 — tabla de contexto |
| C2 | almacén (partición de D4) | C2 — caché de herramientas |
| C3 | almacén (partición de D4) | C3 — caché de testeo |
| P4.1 | proceso | Constructor (Arquitecto) — Ejecuta búsquedas y diagnósticos, deposita resultados con la consulta exacta; diseña el test y lo entrega al ejecutor |
| P4.2 | proceso | Constructor ejecutor — Lee la tabla de contexto, solo ejecuta lo genuinamente nuevo, corre el test diseñado y registra su impacto |
| P4.3 | proceso | Revisor adversarial — Absorbe el contexto acumulado, revisa la ejecución y el diseño, objeta con evidencia; su disenso se registra en el acta |
| P5 | proceso | Evidencia y anclaje — Colecta claims con artefactos, construye el árbol Merkle, firma y ancla; indexa los hashes en D8 y produce la prueba verificable |
| P6 | proceso | Gate determinista — Coteja todo contra los documentos vigentes; emite VERDE, ROJO o PAUSA; bloquea desvíos y ejecuciones no autorizadas |
| P6.1 | proceso | Cotejo — Diff del ciclo + documentos vigentes + contratos → lista de defectos con código estable |
| d_comentarios | almacén | comentarios — escritor: p_comentarios |
| d_efectos | almacén | efectos — escritor: p_efectos |
| d_enlaces | almacén | enlaces — escritor: p_enlaces |
| d_generico_fuentes | almacén | fuentes_generico — escritor: p_generico_fuentes |
| d_items | almacén | items — escritor: p_items |
| d_media | almacén | media — escritor: p_media |
| d_metricas | almacén | metricas — escritor: p_metricas |
| d_modulos | almacén | modulos — escritor: p_modulos |
| d_multimedia_usb_fuentes | almacén | fuentes_multimedia_usb — escritor: p_multimedia_usb_fuentes |
| d_perfiles | almacén | perfiles — escritor: p_perfiles |
| d_promo_hub_fuentes | almacén | fuentes_promo_hub — escritor: p_promo_hub_fuentes |
| d_secciones | almacén | secciones — escritor: p_secciones |
| d_sitio | almacén | sitio — escritor: p_sitio |
| d_sustituciones | almacén | sustituciones — escritor: p_sustituciones |
| entrada del ciclo | entidad externa | La consigna que abre el turno de P4.1 (PDR-001): frontera del ciclo de agentes en el nivel 3. Declarada en el SSoT para retirar la whitelist hardcodeada del validador (pseudo-nodo, auditoría fase 4). |
| p_comentarios | proceso | comentarios — proceso de ingesta de comentarios |
| p_efectos | proceso | efectos — proceso de ingesta de efectos |
| p_enlaces | proceso | enlaces — proceso de ingesta de enlaces |
| p_generico_fuentes | proceso | fuentes_generico — proceso de adquisición M1: ancla las fuentes del dominio generico por sha256 |
| p_items | proceso | items — proceso de ingesta de items |
| p_media | proceso | media — proceso de ingesta de media |
| p_metricas | proceso | metricas — proceso de ingesta de metricas |
| p_modulos | proceso | modulos — proceso de ingesta de modulos |
| p_multimedia_usb_fuentes | proceso | fuentes_multimedia_usb — proceso de adquisición M1: ancla las fuentes del dominio multimedia_usb por sha256 |
| p_perfiles | proceso | perfiles — proceso de ingesta de perfiles |
| p_promo_hub_fuentes | proceso | fuentes_promo_hub — proceso de adquisición M1: ancla las fuentes del dominio promo_hub por sha256 |
| p_secciones | proceso | secciones — proceso de ingesta de secciones |
| p_sitio | proceso | sitio — proceso de ingesta de sitio |
| p_sustituciones | proceso | sustituciones — proceso de ingesta de sustituciones |

### Flujos del nivel

| Flujo | Composición | Origen → destino |
|---|---|---|
| F-GENERICO-FUENTES | `generico_fuente_sha256 + generico_fuente_clase` | p_generico_fuentes → d_generico_fuentes |
| F-GENERICO-items | `items_item + items_valor + items_umbral` | p_items → d_items |
| F-MULTIMEDIA_USB-FUENTES | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` | p_multimedia_usb_fuentes → d_multimedia_usb_fuentes |
| F-MULTIMEDIA_USB-modulos | `modulos_modulo + modulos_ciclo + modulos_estado` | p_modulos → d_modulos |
| F-PROMO_HUB-FUENTES | `promo_hub_fuente_sha256 + promo_hub_fuente_clase` | p_promo_hub_fuentes → d_promo_hub_fuentes |
| F-PROMO_HUB-comentarios | `comentarios_id + comentarios_seccion_id + comentarios_texto + comentarios_estado` | p_comentarios → d_comentarios |
| F-PROMO_HUB-efectos | `efectos_id + efectos_nombre + efectos_activo + efectos_fallback` | p_efectos → d_efectos |
| F-PROMO_HUB-enlaces | `enlaces_id + enlaces_seccion_id + enlaces_url + enlaces_plataforma` | p_enlaces → d_enlaces |
| F-PROMO_HUB-media | `media_id + media_seccion_id + media_archivo + media_titularidad` | p_media → d_media |
| F-PROMO_HUB-metricas | `metricas_id + metricas_pagina + metricas_lcp + metricas_inp` | p_metricas → d_metricas |
| F-PROMO_HUB-perfiles | `perfiles_id + perfiles_rol + perfiles_edad_confirmada` | p_perfiles → d_perfiles |
| F-PROMO_HUB-secciones | `secciones_id + secciones_titulo + secciones_publicada + secciones_orden` | p_secciones → d_secciones |
| F-PROMO_HUB-sitio | `sitio_id + sitio_nombre + sitio_mayor_edad + sitio_vista_compartible` | p_sitio → d_sitio |
| F-PROMO_HUB-sustituciones | `sustituciones_id + sustituciones_media_id + sustituciones_admin_id + sustituciones_fecha` | p_sustituciones → d_sustituciones |
| búsquedas + consulta exacta | `{ entrada_contexto }` | P4.1 → D4/C1 |
| cambios de código | `diff` | P4.2 → P6 |
| claims + artefactos | `{ claim + artefacto + sha256_hex }` | P4.3 → P5 |
| consigna | `{ registro_decision } + { rc } + diff` | entrada del ciclo → P4.1 |
| contexto absorbido | `{ entrada_contexto }` | D4/C1 → P4.2 |
| diagnósticos nuevos | `{ entrada_herramientas }` | P4.2 → D4/C2 |
| diseño del test | `{ criterio_verificable }` | P4.2 → P4.3 |
| objeciones + disenso | `{ objecion }` | P4.3 → P6.1 |
| qué ya corrió | `{ clave_caché }` | D4/C2 → P4.1 |
| registra impacto del test | `{ entrada_testeo }` | P4.2 → D4/C3 |
| selección de qué re-ejecutar | `{ entrada_testeo · estado_test = [ probation · active ] }` | D4/C3 → P4.2 |
| veredicto del turno | `veredicto + { defecto }` | P6 → P4.1 |

## Diccionario de datos — elementos elementales (§7)

| Elemento | Formato o dominio | Regla que lo gobierna | Ref |
|---|---|---|---|
| `CAP:EXTRACTOR_CSV_STDLIB` | herramienta | extractor stdlib csv → CONTRACT_SCHEMA v1 · contratos 1/1 · neg CSV_DESCUADRE cazada · estado probación | ADR-071 |
| `CAP:EXTRACTOR_JSON_STDLIB` | herramienta | extractor stdlib json → CONTRACT_SCHEMA v1 · contratos 190/190 · neg JSON_MALFORMADO cazada · estado probación | ADR-071 |
| `CAP:EXTRACTOR_MARKDOWN_STDLIB` | herramienta | extractor stdlib markdown → CONTRACT_SCHEMA v1 · contratos 60/60 · neg MD_ENCODING cazada · estado probación | ADR-071 |
| `FRONTEND-AGNOSTIC` | regla_negocio | El frontend no codifica dominio: lee entidades, procesos, flujos y decisiones de la BD; se instala con el hijo y usa sus puertos. | ADR-FRONTEND-233 |
| `FRONTEND-CHECK` | regla_negocio | Cada nÃºmero se muestra con su check y su artefacto; sin check no se muestra. La procedencia incluye sha256 del artefacto. | ADR-FRONTEND-233 |
| `FRONTEND-CWV` | regla_negocio | Presupuesto medido: LCP < 2500 ms, INP < 200 ms, CLS < 0.1, contraste >= 4.5, placeholders = 0, fps mediano >= 30; si falla, se rechaza la implementaciÃ³n. | ADR-FRONTEND-233 |
| `FRONTEND-INSTALL` | regla_negocio | El hijo se instala con un comando desde instalador/nucleo: modo fresco (semilla) o -Restaurar (estado evolucionado 53/53); la llave nace en el destino y no viaja; el frontend arranca con --profile child en 7432/7434. | ADR-FRONTEND-233 |
| `FRONTEND-PORTS` | regla_negocio | Puertos 7431/7433 (padre) y 7432/7434 (hijo), bind 127.0.0.1; nunca 3000/5173/8080/8000; start verifica libres antes de abrir. | ADR-FRONTEND-233 |
| `FRONTEND-PROPUESTA` | regla_negocio | Intake y altas producen PROPUESTAS en estado/PROPUESTAS_FRONTEND; solo entran por preflight â†’ amend --expect-hash. | ADR-FRONTEND-233 |
| `FRONTEND-READONLY` | regla_negocio | La UI y el gateway no escriben la BD gobernada: abren readOnly+query_only; POST /api/mutate responde 405 READONLY_MUTACION_RECHAZADA. | ADR-FRONTEND-233 |
| `FRONTEND-SUPPLY` | regla_negocio | Toda herramienta/skill/MCP/plugin/CLI exige contrato (pin o sha256), negativa y ADR accepted; sin eso la propuesta se rechaza con SUPPLY_CHAIN_*. | ADR-FRONTEND-233 |
| `N-COBERTURA` | necesidad | GET /api/process-coverage 40/40 procesos ? 12 aristas de 1625 ? 113 flujos ? 524 ramas ? condici?n: censo con denominador; sin atribuci?n de ramas por texto | ADR-HQ-NEC-COBERTURA-2063 |
| `N-CONTRATOS-DOMINIO` | necesidad | 90 contratos AST .py; 0 .mjs; DEUDA-FRONTEND-NODE-CONTRACT declarada ? condici?n: no cerrar hasta contrato AST para Node o adaptador Python | ADR-HQ-NEC-CONTRATOS-DOMINIO-2063 |
| `N-DRILL-EDAD` | necesidad | El backup puede existir con un drill antiguo sin que se vea: la UI muestra días desde el drill más nuevo, alerta ROJA >90 días y el sha256 del artefacto. Fuente: deliverables · estado/HG_DRILL_*.json · ANCLA_EXTERNA_*.json. | ADR-HQ-DRILL-FRESH |
| `N-EVIDENCIA-FRESCA` | necesidad | m?trica restore: d?as desde HG_DRILL m?s nuevo + sha256 del artefacto; alerta >90 verificada con fecha simulada ? condici?n: drill vencido debe mostrarse ROJO, nunca verde | ADR-HQ-NEC-EVIDENCIA-FRESCA-2063 |
| `N-HANDOFF` | necesidad | Una sesión nueva debe arrancar con handoff vigente y presupuesto de contexto declarado; si faltan, el estabilizador alerta y la alerta desaparece al corregir. Fuente: AGENTS.md, HANDOFF_*, CIERRE_*, harness.config.json. | ADR-NECESIDAD-HANDOFF-1979 |
| `N-IMPACTO` | necesidad | preflight APROBADO con bloque impacto {nodos,no_visibles,nodos_transitivos}; aristas declaradas ? condici?n: spec sin impacto no pasa | ADR-HQ-NEC-IMPACTO-2063 |
| `N-NEGATIVAS` | necesidad | GET /api/session by_kind.negative=272; preflight_rejects=30; negative visible en UI ? condici?n: badge con censo y enlace al evento real | ADR-HQ-NEC-NEGATIVAS-2063 |
| `N-OBS-ALERTAS` | necesidad_observacion | Las alertas configurables deben mostrar banner in-page siempre y notificacion del navegador solo con permiso; una alerta que no dispara debe marcarse ROJA. | ADR-OBSERVACION-234 |
| `N-OBS-BRANCHES` | necesidad_observacion | Las decisiones se deduplican por finding/paso/tipo/contenido; cada branch debe mostrar razon, artefacto y opciones; sin razon se marca 'decision sin justificacion'. | ADR-OBSERVACION-234 |
| `N-OBS-CHECKS` | necesidad_observacion | Cada check visible debe llevar artefacto, sha, timestamp y edad; sin corrida reciente se marca sin datos, nunca verde. | ADR-OBSERVACION-234 |
| `N-OBS-DIFF` | necesidad_observacion | El comparador debe mostrar hash antes/despues, operaciones y checks; si no hay snapshots de archivos, debe declarar 'sin evidencia de archivos completos'. | ADR-OBSERVACION-234 |
| `N-OBS-EXPORT` | necesidad_observacion | El export debe incluir eventos, checks, negativas, decisiones y diffs con manifiesto y sha;超限 50 MB se rechaza; la reimportacion debe conservar el orden. | ADR-OBSERVACION-234 |
| `N-OBS-RELOJ` | necesidad_observacion | Si no hay artefactos nuevos en 30 s, la vista debe decir 'sesion inactiva' y fechar el historico; el reloj del gateway no se presenta como actividad del agente. | ADR-OBSERVACION-234 |
| `N-PUERTOS` | necesidad | /api/healthy ok en 7433; check:ports con 7431/7433 padre y 7436/7438 hijo ? condici?n: puerto ocupado/prohibido aborta | ADR-HQ-NEC-PUERTOS-2063 |
| `alcance` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `alternativa` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `archivo_afectado` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `autoridad` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `bandera_obsoleta` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `caducidad` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `ciclo` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `cita_localizable` | documento + página · sección · línea | la cita se resuelve contra el documento externo | ADR-005 |
| `claim` | enunciado + { artefacto } + firma_ed25519 | afirmación con respaldo verificable; sin evidencia es intención, no hecho | ADR-002 |
| `clave_caché` | id_entrada + consulta_exacta + fecha_iso | la clave re-obtiene la entrada de C2 (CACHE_KEY_AMBIGUOUS) | ADR-007 |
| `codigo_defecto` | MAYÚSCULAS_ESTABLES | código público e inmutable; declara severidad | ADR-006 |
| `comentarios_estado` | texto | columna estado de la tabla de ingesta comentarios del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `comentarios_id` | texto | columna id de la tabla de ingesta comentarios del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `comentarios_moderador` | texto | columna moderador de la tabla de ingesta comentarios del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `comentarios_origen` | texto | columna origen de la tabla de ingesta comentarios del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `comentarios_seccion_id` | texto | columna seccion_id de la tabla de ingesta comentarios del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `comentarios_texto` | texto | columna texto de la tabla de ingesta comentarios del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `consecuencias` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `consulta_exacta` | texto + hash de parámetros | la clave re-obtiene la entrada almacenada | ADR-007 |
| `contexto` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `cotejo_por_script` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `decision` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `decision_humana` | opción elegida + alcance + motivo | toda decisión humana es evento firmado | PDR-006 |
| `diff` | diferencia del ciclo + { ruta_archivo } | el gate coteja el diff contra los documentos vigentes | ADR-006 |
| `disenso` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `documento_cliente` | PDF · normativa · política | solo en el formato estricto validado; lo demás se rechaza | ADR-005 |
| `dominio` | [arquitectura · proceso · flujo de datos] | clase de la tríada a la que pertenece el registro | ADR-001 |
| `dueño` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `efectos_activo` | texto | columna activo de la tabla de ingesta efectos del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `efectos_fallback` | texto | columna fallback de la tabla de ingesta efectos del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `efectos_id` | texto | columna id de la tabla de ingesta efectos del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `efectos_nombre` | texto | columna nombre de la tabla de ingesta efectos del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `enlaces_adulto` | texto | columna adulto de la tabla de ingesta enlaces del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `enlaces_https` | texto | columna https de la tabla de ingesta enlaces del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `enlaces_id` | texto | columna id de la tabla de ingesta enlaces del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `enlaces_plataforma` | texto | columna plataforma de la tabla de ingesta enlaces del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `enlaces_publico` | texto | columna publico de la tabla de ingesta enlaces del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `enlaces_seccion_id` | texto | columna seccion_id de la tabla de ingesta enlaces del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `enlaces_url` | texto | columna url de la tabla de ingesta enlaces del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `estado_cobertura` | [cubierto · cubrible · en_conflicto] | salida del cruce P2.3 | ADR-005 |
| `estado_registro` | [draft · accepted · superseded · retired] | alfabeto cerrado de cuatro estados | ADR-001 |
| `estado_test` | [probation · active · dormant · retired] | ciclo de vida declarado por test | PDR-003 |
| `evidencia` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `fecha_ingreso` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `fecha_iso` | AAAA-MM-DD | toda marca temporal de registro usa esta forma | ADR-001 |
| `firma` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `firma_ed25519` | 64 bytes + key_id | criptográfica o no existe | ADR-002 |
| `firma_humana` | firma_ed25519 con clave del propietario | nadie firma en nombre del humano | PDR-006 |
| `firma_juez` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `generico_fuente_clase` | markdown · csv · json · inline | clase de la fuente adquirida por M1 (dominio generico) | ADR-T14-GENERICO-001 |
| `generico_fuente_sha256` | 64 hex (sha256) | ancla criptográfica de fuente adquirida por M1 (dominio generico) | ADR-T14-GENERICO-001 |
| `grado_obligatoriedad` | [obligatorio · recomendado · informativo] | lo fija la fuente citada, no el sistema | ADR-005 |
| `herramienta` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `id_acta` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `id_entrada` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `id_nodo` | identificador estable del nodo | el nodo no cambia de identidad al cambiar de contenido | ADR-004 |
| `id_nodo_destino` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `id_nodo_origen` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `id_rc` | RC-nnn | único por documento externo; todo RC tiene cobertura clasificada | ADR-005 |
| `id_registro` | ADR-nnn · PDR-nnn | numeración monotónica sin huecos ni reuso | ADR-001 |
| `id_test` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `invalidacion` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `items_item` | texto | columna item de la tabla de ingesta items del dominio generico | ADR-T14-GENERICO-001 |
| `items_umbral` | texto | columna umbral de la tabla de ingesta items del dominio generico | ADR-T14-GENERICO-001 |
| `items_valor` | texto | columna valor de la tabla de ingesta items del dominio generico | ADR-T14-GENERICO-001 |
| `key_id` | identificador | resuelve a clave, rol y ventana de validez | ADR-002 |
| `limite_exports` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `limite_tamano` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `max_age` | ventana de frescura declarada | un ancla vencido no respalda nada | ADR-002 |
| `media_alt` | texto | columna alt de la tabla de ingesta media del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `media_archivo` | texto | columna archivo de la tabla de ingesta media del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `media_consentimiento` | texto | columna consentimiento de la tabla de ingesta media del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `media_id` | texto | columna id de la tabla de ingesta media del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `media_licencia` | texto | columna licencia de la tabla de ingesta media del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `media_publicada` | texto | columna publicada de la tabla de ingesta media del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `media_seccion_id` | texto | columna seccion_id de la tabla de ingesta media del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `media_titularidad` | texto | columna titularidad de la tabla de ingesta media del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `metricas_cls` | texto | columna cls de la tabla de ingesta metricas del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `metricas_id` | texto | columna id de la tabla de ingesta metricas del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `metricas_inp` | texto | columna inp de la tabla de ingesta metricas del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `metricas_lcp` | texto | columna lcp de la tabla de ingesta metricas del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `metricas_pagina` | texto | columna pagina de la tabla de ingesta metricas del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `modo_operacion` | [operacion · build] | todo ciclo declara su modo | PDR-005 |
| `modulos_ciclo` | texto | columna ciclo de la tabla de ingesta modulos del dominio multimedia_usb | ADR-T14-MULTIMEDIA_USB-001 |
| `modulos_estado` | texto | columna estado de la tabla de ingesta modulos del dominio multimedia_usb | ADR-T14-MULTIMEDIA_USB-001 |
| `modulos_modulo` | texto | columna modulo de la tabla de ingesta modulos del dominio multimedia_usb | ADR-T14-MULTIMEDIA_USB-001 |
| `movimiento` | sku ± gramos | todo movimiento de stock suma o resta sobre el saldo del sku | ADR-CAFE-01 |
| `multimedia_usb_fuente_clase` | markdown · csv · json · inline | clase de la fuente adquirida por M1 (dominio multimedia_usb) | ADR-T14-MULTIMEDIA_USB-001 |
| `multimedia_usb_fuente_sha256` | 64 hex (sha256) | ancla criptográfica de fuente adquirida por M1 (dominio multimedia_usb) | ADR-T14-MULTIMEDIA_USB-001 |
| `nombre` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `objecion` | hallazgo adversarial + evidencia | el disenso se registra en el acta, no se borra | PDR-002 |
| `opcion_resolucion` | alternativa + alcance + consecuencia | el conflicto viaja con opciones, jamás con decisión ya tomada | ADR-005 |
| `paquete` | zip posterior al molde | el paquete instalable se regenera tras cada actualizacion y alimenta la publicacion (P7) | ADR-HQ-PAQ-FLUJO |
| `parametro` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `perfiles_edad_confirmada` | texto | columna edad_confirmada de la tabla de ingesta perfiles del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `perfiles_id` | texto | columna id de la tabla de ingesta perfiles del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `perfiles_rol` | texto | columna rol de la tabla de ingesta perfiles del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `plazo` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `promo_hub_fuente_clase` | markdown · csv · json · inline | clase de la fuente adquirida por M1 (dominio promo_hub) | ADR-T14-PROMO_HUB-001 |
| `promo_hub_fuente_sha256` | 64 hex (sha256) | ancla criptográfica de fuente adquirida por M1 (dominio promo_hub) | ADR-T14-PROMO_HUB-001 |
| `readme_regenerado` | salida del generador de README | se regenera tras cada cambio estructural; no se escribe a mano | PDR-005 |
| `reemplaza_a` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `reemplazado_por` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `ref_nivel1` | id_registro | toda autorización cita su documento del Nivel 1 | ADR-000 |
| `regla` | enunciado normativo + cita_localizable | toda regla extraída cita su origen exacto | ADR-005 |
| `remediacion` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `resultado` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `rol_agente` | [constructor · hacker · auditor_dominio · auditor_ia · admin] | cinco roles adversariales con mandato propio | PDR-002 |
| `ruta_archivo` | ruta relativa al taller | lleva línea de cabecera con sus conexiones | ADR-003 |
| `ruta_destino` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `salida` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `secciones_id` | texto | columna id de la tabla de ingesta secciones del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `secciones_orden` | texto | columna orden de la tabla de ingesta secciones del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `secciones_publicada` | texto | columna publicada de la tabla de ingesta secciones del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `secciones_tipo` | texto | columna tipo de la tabla de ingesta secciones del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `secciones_titulo` | texto | columna titulo de la tabla de ingesta secciones del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `severidad` | [bloqueante · advertencia] | solo la bloqueante impide la integración | ADR-006 |
| `sha256_hex` | 64 caracteres hexadecimales | se recalcula con el algoritmo público, no se declara | ADR-002 |
| `sitio_estado` | texto | columna estado de la tabla de ingesta sitio del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `sitio_id` | texto | columna id de la tabla de ingesta sitio del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `sitio_mayor_edad` | texto | columna mayor_edad de la tabla de ingesta sitio del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `sitio_nombre` | texto | columna nombre de la tabla de ingesta sitio del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `sitio_politica_cookies` | texto | columna politica_cookies de la tabla de ingesta sitio del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `sitio_politica_privacidad` | texto | columna politica_privacidad de la tabla de ingesta sitio del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `sitio_vista_compartible` | texto | columna vista_compartible de la tabla de ingesta sitio del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `sla` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `sustituciones_admin_id` | texto | columna admin_id de la tabla de ingesta sustituciones del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `sustituciones_consentimiento` | texto | columna consentimiento de la tabla de ingesta sustituciones del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `sustituciones_fecha` | texto | columna fecha de la tabla de ingesta sustituciones del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `sustituciones_id` | texto | columna id de la tabla de ingesta sustituciones del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `sustituciones_media_id` | texto | columna media_id de la tabla de ingesta sustituciones del dominio promo_hub | ADR-T14-PROMO_HUB-001 |
| `texto_del_criterio` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `ticket` | TICKET-nnnn | todo cobro se registra como ticket con sku, cantidad y total | ADR-CAFE-01 |
| `tipo` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `tipo_arista` | [autoriza · implementa · valida · afecta · deriva] | aristas tipadas y cerradas; no hay aristas libres | ADR-004 |
| `tipo_de_conexion` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `tipo_media` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `tipo_nodo` | [documento · código · test · skill · rc] | cinco tipos cerrados de nodo del grafo | ADR-004 |
| `ts_ancla` | token RFC 3161 · etiqueta firmada | frescura dentro del max_age declarado | ADR-002 |
| `ts_sincronizado` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `turno` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `ubicacion_en_fuente` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `ultima_ejecucion_vigente` | token estructural ?9 | campo estructural de registro declarado como ?tomo ?7; no altera flujos ni composiciones | ADR-H11-1230 |
| `veredicto` | [VERDE · ROJO · PAUSA] | solo el gate lo emite, y es función pura de los almacenes | ADR-006 |
| `version` | entero monotónico por contrato | el contrato vigente es el de mayor versión | ADR-003 |

## Registros de almacén (§9)

| Almacén | Registro | Composición |
|---|---|---|
| D-STOCK | `GRANO-ETIOPIA-250G` | `movimiento = {resta: 40g, saldo: 1100g, motivo: consumo TICKET-0002}` |
| D-VENTAS | `TICKET-0001` | `ticket = {items: [capuchino x2, croissant x1], total: 12.50, metodo: efectivo}` |
| D-VENTAS | `TICKET-0002` | `ticket = {items: [latte x1, croissant x1], total: 9.25, metodo: tarjeta}` |
| D1 | `criterio_verificable` | `codigo_defecto + texto_del_criterio + cotejo_por_script` |
| D1 | `registro_decision` | `id_registro + fecha_iso + estado_registro + dominio + contexto + decision + { alternativa } + consecuencias + { criterio_verificable } + ( reemplaza_a ) + ( reemplazado_por )` |
| D2 | `cruce_cobertura` | `id_rc + ref_nivel1 + estado_cobertura + ( reporte_conflicto )` |
| D2 | `rc` | `id_rc + cita_localizable + grado_obligatoriedad` |
| D2 | `reporte_conflicto` | `id_rc + ubicacion_en_fuente + { opcion_resolucion }` |
| D3 | `conexion` | `ruta_destino + tipo_de_conexion` |
| D3 | `contrato_archivo` | `ruta_archivo + limite_tamano + limite_exports + { simbolo } + { conexion } + { ref_nivel1 } + version + ts_sincronizado` |
| D3 | `simbolo` | `nombre + tipo + ( firma )` |
| D4/C1 | `entrada_contexto` | `id_entrada + rol_agente + turno + consulta_exacta + resultado + fecha_iso` |
| D4/C2 | `entrada_herramientas` | `clave_caché + herramienta + { parametro } + salida + fecha_iso + bandera_obsoleta` |
| D4/C3 | `entrada_testeo` | `id_test + { archivo_afectado } + ultima_ejecucion_vigente + estado_test` |
| D5 | `ancla` | `ts_ancla + autoridad + max_age` |
| D5 | `artefacto` | `ruta_archivo + sha256_hex` |
| D5 | `entrada_evidencia` | `id_entrada + claim + { artefacto } + firma_ed25519 + fecha_iso + ( invalidacion )` |
| D5 | `raiz_firmada` | `sha256_hex + firma_ed25519 + key_id + ancla` |
| D6 | `acta` | `id_acta + ciclo + veredicto + { defecto } + { deuda } + { waiver } + raiz_firmada + { entrada_evidencia } + firma_juez + ( disenso )` |
| D6 | `defecto` | `codigo_defecto + severidad + evidencia` |
| D6 | `deuda` | `codigo_defecto + dueño + remediacion + plazo + firma` |
| D6 | `waiver` | `alcance + caducidad + firma_humana` |
| D7 | `arista` | `id_nodo_origen + id_nodo_destino + tipo_arista` |
| D7 | `nodo` | `id_nodo + tipo_nodo + ( ref_nivel1 ) + ( ruta_archivo ) + ( id_rc )` |
| D8 | `indice_evidencia` | `id_entrada + sha256_hex + fecha_iso + key_id + ( ruta_artefacto )` |
| D8 | `raiz_indizada` | `sha256_hex + ts_ancla + firma_ed25519` |
| D8 | `ruta_artefacto` | `ruta_archivo + sha256_hex + tipo_media` |
| D9 | `entrada_revision` | `id_rc + ubicacion_en_fuente + { opcion_resolucion } + fecha_ingreso + sla + estado_revision` |
| D9 | `estado_revision` | `[ pendiente · resuelto · escalado ]` |
| d_generico_fuentes | `1ff13cb1d9d214a346f1d942b85ba5afc3e4693bd33357f33a9e56a9014df37e` | `generico_fuente_sha256 + generico_fuente_clase` |
| d_multimedia_usb_fuentes | `06207f6297e1ef5f27c76a125b35317f19a03fa6e95e19023b7492d49d9ee705` | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` |
| d_multimedia_usb_fuentes | `65c94a866b178be00fbb56c2ad4ed21484f5a5b418696fbc46f39ae7c9bc518e` | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` |
| d_multimedia_usb_fuentes | `7ce594086098ea86c58b1047ba1f09db05dde4f88933f925a001ca282e9468f3` | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` |
| d_multimedia_usb_fuentes | `9966f5933b0698220ccb84f63041f49ed868eb7493880635fe0619866ce303f7` | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` |
| d_multimedia_usb_fuentes | `d1736e060c0c8851208c1ad79309e61b754e7dc48350d080ab212755269a9ee7` | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` |
| d_multimedia_usb_fuentes | `db3ec25aadc44345dcbfd6001e2792f8cce9ca2f84ad0017f23647e7feab50d4` | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` |
| d_multimedia_usb_fuentes | `e670ba6d8ec74a5bc65c19037ae59338aa23a6cdf734c17a43e4f5259fcf93f7` | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` |
| d_promo_hub_fuentes | `1581ba52da8dc9124edaf34355ee1d41cdd9d6a9b40e835e736d6b5c26b66a7c` | `promo_hub_fuente_sha256 + promo_hub_fuente_clase` |
| d_promo_hub_fuentes | `466f296612c00f3bd3faf1288024b2311963fec16dae0b3fe7f3030f93742737` | `promo_hub_fuente_sha256 + promo_hub_fuente_clase` |
| d_promo_hub_fuentes | `515eae7066d6ebc476f20e69d17dc52778d69cd0a0da0c88ca27736620dbce98` | `promo_hub_fuente_sha256 + promo_hub_fuente_clase` |
| d_promo_hub_fuentes | `6d4781ca6de11b654846249823678e4418c6966965a7e41222348511f816857a` | `promo_hub_fuente_sha256 + promo_hub_fuente_clase` |
| d_promo_hub_fuentes | `6d783bfe81040f8276f7709dad26a9775c01ac83a2d96edb5f8375762359552a` | `promo_hub_fuente_sha256 + promo_hub_fuente_clase` |
| d_promo_hub_fuentes | `a3e8deb3d1aceaf15dc59922e7f3538bbdb81632b863766096a89024d119757f` | `promo_hub_fuente_sha256 + promo_hub_fuente_clase` |
| d_promo_hub_fuentes | `d20c914e323f1f0e143343ae7012652a7da2424af6d066dff43c6354a862c2c0` | `promo_hub_fuente_sha256 + promo_hub_fuente_clase` |
| d_promo_hub_fuentes | `e66eeb921485ff6fab2a2f7d49d63ed950c8579cbf1d984c1e410553eac5c799` | `promo_hub_fuente_sha256 + promo_hub_fuente_clase` |
| d_promo_hub_fuentes | `f220777b6e5c73bc915a1efda94e2f3ee8411c746024b3ba3f0889772b39145e` | `promo_hub_fuente_sha256 + promo_hub_fuente_clase` |
| tgd_taller_write | `BASELINE` | `{"cs": 1988, "files": {"10_Frontend/ABRIR.cmd": "22e1323145546dff6949eb8a96cbd57ea2030ff194af7a5eebf441349af9a965", "10_Frontend/README.md": "d319a35c390723e128d8df6f9b052f50bb2d015204286c74cb3322c832bb16f6", "10_Frontend/adapters.json": "79da1f7a954fafc754755ba254dc37c3d8b4fa39e72f8b0768ab0fc5eabf34c2", "10_Frontend/backup.source.json": "0f3ea9370ecb8ea470e55fb57a835d11c6e9d788ee503c1d826cd478cc17df6a", "10_Frontend/gateway/adapters.mjs": "c622c9f8fc457180232af8b4d5466f6877f6c5072a38c36be9b98e7ede13e453", "10_Frontend/gateway/backup.mjs": "a7940056779e154d2c5026389d6c944291e98dc374f525b975e926e2de54116f", "10_Frontend/gateway/catalog.mjs": "d436b8956f194c9c170f6d32984642fa8c3b5a9644798c66f824876a2c190652", "10_Frontend/gateway/db.mjs": "96cf6b663919066973f94d1af5cc8c994d5c7cca1b370d4975f900e0795941f1", "10_Frontend/gateway/files.mjs": "4925cf78aa3045e65ecb0d439d294acd9bd5ba64b2b568c0fd7b18e1d369aaa2", "10_Frontend/gateway/harness.mjs": "78a5dca89f50a7f856de4471626cc09370d236094d55d459a867882594e9d5b7", "10_Frontend/gateway/hierarchy.mjs": "bae6c867216d80b84afe8f4860f941e52ee4097d76c17a21df12013973874435", "10_Frontend/gateway/intake.mjs": "ae6ccd8da66fc6f25279345b07790eebeeb19a317a6b13595e4af05a002a46ae", "10_Frontend/gateway/interpretations.mjs": "e5526168d3791fb34a26230751847dc8206f2ff315961e195f6be19aa42f6000", "10_Frontend/gateway/invocations.mjs": "161d677aa433ba98a09c1168c4fbeb9fd3a2e20d5b76f3fd3d7aea33b8b5e332", "10_Frontend/gateway/needs_state.mjs": "1234b053149379aa84124c4c7cbf44865ca5c36fc35b9937f95627cc6c0746a0", "10_Frontend/gateway/registry.mjs": "0f1b20d24e118249469475cb45d835a24dfa0941c1a20f310b154521cc52369e", "10_Frontend/gateway/server.mjs": "76db0e9609dbdf0aebd589c6cabb0890cba2a5d8865ea34f7415eb0a061a8d70", "10_Frontend/gateway/session.mjs": "59752bae96591869abccb19f972ca4bc5eac2fcb662ad060b7ee284444752248", "10_Frontend/gateway/text.mjs": "622d92f71b76f4fd2cb73280bcdd9e85b1919979ded8e6aed1e2f2382082afbf", "10_Frontend/gateway/zip.mjs": "592ad13f73fcb615f03f7c2e3f82c0de9c1976719c88a62571ce34180a444ff2", "10_Frontend/harness.config.json": "991054b5581bccd017b125517e86ffdf04fc01a3cc9a010f0936049b66622e46", "10_Frontend/needs.json": "ac8e488df3238828496ee973bbcae8cda815db4d9e313b71943a1fd39ad2d9a3", "10_Frontend/needs.observation.json": "acf34756eacfb975106959f34be721f4df41b51b2d9419b50702a1243daf693d", "10_Frontend/package.json": "f9bc3fd2de5773b992269a328d284465fe63244e99b9f91d4bdad0729555a364", "10_Frontend/ports.json": "b3aa13c3e0f1e6a7e96a3c29b5d8f7b71ad4e2f379009ccde15e99cd48a0bff2", "10_Frontend/start.mjs": "4a08de76602d0dab84ce5f8c70ab2c0368f056e3599b192a217687d557a3272a", "10_Frontend/tools/audit_measure.mjs": "71c42f263ff15f6b598345f77c2326ebbdb832cec06111486f79e304cb761538", "10_Frontend/tools/check.mjs": "5cc8fc046f85706672f3b329218e6bbaf9859b902c9b16c069d8412ab14c7902", "10_Frontend/tools/encoding_scan.mjs": "a2227d6f493e084b99a3057f881eef1de11ba4bc5306cd16314794a4e9483c41", "10_Frontend/tools/harness_measure.mjs": "15d957455b82d34b8bc864cb61c20016ed8c76401a50289ef4ab5d5be6d98f0a", "10_Frontend/tools/harness_negative.mjs": "610df00cdea026111d6709b1712679bae654d246274bfb146c2b4ba3220877f6", "10_Frontend/tools/hierarchy_negative.mjs": "87a4abe1b512fa76ffb56e6f603b68b7edd5194dd7fa8ffe3c68a7983e1fee1e", "10_Frontend/tools/instalar_autostart.ps1": "a391a42c1efb90b8b90139f0a33bc28904ba6aa35dc28516155918ade663abb0", "10_Frontend/tools/intake_measure.mjs": "0975fe7c2d6796d2b9cd959e5563f5ddaebac865626d2e4bb6ac973b7b0eb492", "10_Frontend/tools/interpretations.mjs": "df3219fe1a7e77f3a5873909a2583b49aac78fd8cf686ffabfb746a74e574646", "10_Frontend/tools/measure_cwv.mjs": "11842b65a267990aebccc86cccb989b76fd6775c4a046f064eb8b8ba39a6c50f", "10_Frontend/tools/needs_measure.mjs": "ddfd97fde953e7e2b014878085d3d121aa71d850adb4568c9ea5949239ce54eb", "10_Frontend/tools/registry_measure.mjs": "6c2945e1904a65800f1dcb535afe6894c2bf5dea57ee0a86860ca5e48c1a8def", "10_Frontend/tools/style_audit.mjs": "1e8f7b0a4926e0f89a6d5154a5333d4d8eda3795df1a60edc90031f2f4404f7d", "10_Frontend/tools/upload_negative.mjs": "6f8e2ba9026cdc44f23a0b5461af22a07253060060c6284e2586a8eb15cbffe1", "10_Frontend/ui/api.mjs": "44acad81ef0e7033ce16f217e215d5e8a7903b089d84583dba4cfebb2ea1eb5b", "10_Frontend/ui/app.mjs": "7189f5460d04b0a3564fa7dd526cfe93eb725148795bdf7ce58f225a151f71e2", "10_Frontend/ui/diagram.mjs": "da69c0790a184a926cc629a7a8f93abf6d963a010b9993bd7f3c0ca83ce48b0d", "10_Frontend/ui/glossary.mjs": "9191c53716ca71332d9e673fd042a20b7b4ad1a2add8e7cfee29bddb137237b1", "10_Frontend/ui/graph.mjs": "a135e0bb85f6f75183d2123045f881732c4154f5ccb7a15033c81dbc01bfc5c2", "10_Frontend/ui/guides.mjs": "caee31634f91bef823e9f708f909be06ac9f8720c12d69db8348a2cfb5fa9817", "10_Frontend/ui/help.mjs": "915f8b74de649442744a793c07b2ad6855c30dd2c3a755764a34db9830abcfda", "10_Frontend/ui/hierarchy.mjs": "31f084b69420e76a77999aa6bd4b3226ac5576bfa055e7d8f87fd3a1bf217baa", "10_Frontend/ui/index.html": "3694c9556b0a2ee926f05751b36b6a8626e61c5fadb26ff76178453bfbba74ae", "10_Frontend/ui/onboarding.mjs": "beec8999ef8c6e4e7051c6196d91c83d59bb6b45e13d9351837d5bc2d5356b41", "10_Frontend/ui/perf.mjs": "f624fc36476b0d3d1ac90515514edce8e4024c4a2b4d6c4975f691cab9269659", "10_Frontend/ui/server.mjs": "7e69affb126bbe04d429fd3197512e8fa6af733eb637379e24d64cfffb880c56", "10_Frontend/ui/session.css": "6aeb16ac75155c90a5d731b9756678119b071ae189bbed6b75180134cdea3568", "10_Frontend/ui/styles.css": "ab754de48de6a095a5e968375cbbe323bcd4c0568afb18047123ac6dc5828ff7", "10_Frontend/ui/timeline.mjs": "7d541ba04120cc7cff77d54ee9d5493f65e4dd059697c558faa4e2317da7daa5", "10_Frontend/ui/ui.mjs": "b0d32d4b85da5cf687a5284da9da25026505888fb6d2e3d75f2d634e5bc9fbfe", "10_Frontend/ui/views/atlas.mjs": "6e9dd792863ef36bca2dcbeb5cdb4bfabb643a9ec1fa10df156110c184c812a9", "10_Frontend/ui/views/audit.mjs": "97df5dd85552101088c35bfeeef031c51d9100c45d9de731ef4b2f62fee96121", "10_Frontend/ui/views/flow.mjs": "68cf04922fa792d360255d66fd3f128cc0bd64b50466bc55471c779bd5ec4a2c", "10_Frontend/ui/views/harness.mjs": "837dafa1e5a955df0ddb02ab5b804bd25ce7c7118e3a854f373d35a1814623fa", "10_Frontend/ui/views/intake.mjs": "76b18c396f473806e644edd40be50f808540925ea4c972ba7d8a2b990082cf1e", "10_Frontend/ui/views/registry.mjs": "0963b5fa85885d3d56bd77088b96964cb1090f10c6a67c2c95ed482ddb69b4c1", "10_Frontend/ui/views/session.mjs": "48e4748791c3c05e5ddf87f7595242ad35264ed3137ff2c9b3d4fa18f96a0920"}, "nota": "Cubre UI/gateway/tools; motor por F09, BD por H02/NEW-02, vistas por H01.", "schema": "TGD_TALLER_WRITE_BASELINE_V1", "scope": "10_Frontend"}` |
| tgd_taller_write | `file:09_PROMO_HUB/README.md` | `{"sha256": "d28066d445e9f4eae219019f6a75096f0ba3d354a9f9f2557f3b4a54e6d64bcc", "changeset_id": 2059, "motivo": "24?28 reglas, alineado con el descriptor y #1864", "ref_decision": "ADR-HQ-AUDIT-FIX"}` |
| tgd_taller_write | `file:09_PROMO_HUB/descriptor_promo_hub_csv.json` | `{"sha256": "8e351a99400091fdd079414396802dd7790af65b12d73b5cae7ef0cc56541823", "changeset_id": 2059, "motivo": "t?tulo/descripci?n/nota 24?28 reglas", "ref_decision": "ADR-HQ-AUDIT-FIX"}` |
| tgd_taller_write | `file:10_Frontend/README.md` | `{"sha256": "22fd50090265bce4115a61d7f1385780378083d8ae3ffd24353dac6dcc3220b7", "changeset_id": 2011, "motivo": "Negativa controlada H-Q: escritura directa cazada como ROJO y gobernada por la puerta", "ref_decision": "ADR-HQ-DELTA-GOB"}` |
| tgd_taller_write | `file:10_Frontend/adapters.json` | `{"sha256": "d6fc7940d18f8b1d7878ded213cef2fbe8882a664f2660e6b93c48c345adc18c", "changeset_id": 2608, "motivo": "Slice DSHDET #2607 gobernado (cierre TALLER_WRITE_GOVERNED)", "ref_decision": "ADR-HQ-DSHDET-GOBIERNO"}` |
| tgd_taller_write | `file:10_Frontend/gateway/adapters.mjs` | `{"sha256": "d17a58dcfbcf2282931081a661507ad6fc84e5e92c2a52ca7006075288062dca", "changeset_id": 2608, "motivo": "Slice DSHDET #2607 gobernado (cierre TALLER_WRITE_GOVERNED)", "ref_decision": "ADR-HQ-DSHDET-GOBIERNO"}` |
| tgd_taller_write | `file:10_Frontend/gateway/catalog.mjs` | `{"sha256": "84d2919d08b5861b43e01c4e2454792ab54122b51170ed1c13e1621df5284f3c", "changeset_id": 0, "motivo": "cache de grafo por GSH en el gateway (desde_cache declarado)", "ref_decision": "ADR-HQ-GRAFO-CACHE"}` |
| tgd_taller_write | `file:10_Frontend/gateway/harness.mjs` | `{"sha256": "950042903642c7279734b456e83cffbbb04300fe71a8b4e6c4d7ca559bfac22d", "changeset_id": 2613, "motivo": "Slice PLUGINS gobernado (deteccion escanea bundles del perfil DSH)", "ref_decision": "ADR-HQ-DSH-PLUGINS-SCAN"}` |
| tgd_taller_write | `file:10_Frontend/gateway/needs_state.mjs` | `{"sha256": "0db49db4dc3ad91fdf5fe688aa6f0ec050780aa54cc643c9785a252a597c5515", "changeset_id": 2022, "motivo": "historial usa sha de la evidencia de cada necesidad (o del changeset), no el sha global del plan; expone edge y evidencia", "ref_decision": "ADR-HQ-DRILL-FRESH"}` |
| tgd_taller_write | `file:10_Frontend/gateway/registry.mjs` | `{"sha256": "c270cf96631d83ddee2c7cae7d9bd290cf3eec6ec2590a3c6d51d9ae8a22889b", "changeset_id": 2064, "motivo": "/api/proposals deriva solo campos declarados; ausencia = sin dato declarado", "ref_decision": "ADR-HQ-FRONTEND-CICLO"}` |
| tgd_taller_write | `file:10_Frontend/gateway/server.mjs` | `{"sha256": "f8ceec0d3e559be345e6b4b6d3c013eef5c03079ff0d27c5d6d2f473ad9bfd04", "changeset_id": 0, "motivo": "dataset vigente por numero de version (v10 > v9) en el gateway", "ref_decision": "ADR-HQ-DATASET-VIGENTE"}` |
| tgd_taller_write | `file:10_Frontend/gateway/session.mjs` | `{"sha256": "5098d969397fa14c6dc68e2fa3d8c0cf924a480c1dfda97ab00094577de7aaf6", "changeset_id": 0, "motivo": "cache de sesion por huella BD/WAL/outbox (tope 30s) en vez de TTL fijo 2s", "ref_decision": "ADR-HQ-RESPIRA2"}` |
| tgd_taller_write | `file:10_Frontend/package.json` | `{"sha256": "c042add1371dd288374b685d60e4808e2df122540a3fa59392c35aaecf35fa2f", "changeset_id": 2059, "motivo": "quitar script fixtures.mjs inexistente", "ref_decision": "ADR-HQ-AUDIT-FIX"}` |
| tgd_taller_write | `file:10_Frontend/tools/audit_measure.mjs` | `{"sha256": "35dcfa304ad6dc1dda598498698dad5b080226b27491505873ee76f10db4f6db", "changeset_id": 2269, "motivo": "raiz del workspace derivada sin literal de maquina (B7)", "ref_decision": "ADR-HQ-CHECK54-TOTAL"}` |
| tgd_taller_write | `file:10_Frontend/tools/encoding_scan.mjs` | `{"sha256": "9339372715edb27fb3a0ebd2f033bf0714da284878fa9c799776bf891b6a8f76", "changeset_id": 2269, "motivo": "raiz del workspace derivada sin literal de maquina (B7)", "ref_decision": "ADR-HQ-CHECK54-TOTAL"}` |
| tgd_taller_write | `file:10_Frontend/tools/harness_measure.mjs` | `{"sha256": "3f40d0d871205f08509f106be66217436b61261dc6dc7ebe6cbd6d69f0dd22c4", "changeset_id": 2269, "motivo": "raiz del workspace derivada sin literal de maquina (B7)", "ref_decision": "ADR-HQ-CHECK54-TOTAL"}` |
| tgd_taller_write | `file:10_Frontend/tools/harness_negative.mjs` | `{"sha256": "f1b67ab2dcbd3cb92f3e9eb32936687c370417498a448d146e90e9b36d055a41", "changeset_id": 2269, "motivo": "raiz del workspace derivada sin literal de maquina (B7)", "ref_decision": "ADR-HQ-CHECK54-TOTAL"}` |
| tgd_taller_write | `file:10_Frontend/tools/hierarchy_negative.mjs` | `{"sha256": "bec94428316da7fb7be4bb8cb294a8861c78343fd75611650c7cbb046aec91fc", "changeset_id": 2269, "motivo": "raiz del workspace derivada sin literal de maquina (B7)", "ref_decision": "ADR-HQ-CHECK54-TOTAL"}` |
| tgd_taller_write | `file:10_Frontend/tools/intake_measure.mjs` | `{"sha256": "829a5d5176e5f0117283adc15fd9a307dc34a9d797b54746baeb7b5c4d2ebf34", "changeset_id": 2269, "motivo": "raiz del workspace derivada sin literal de maquina (B7)", "ref_decision": "ADR-HQ-CHECK54-TOTAL"}` |
| tgd_taller_write | `file:10_Frontend/tools/interpretations.mjs` | `{"sha256": "32120ff4ace9e7c8e39114e25fe1c711061ace660658086acdd11571808e92b9", "changeset_id": 2269, "motivo": "raiz del workspace derivada sin literal de maquina (B7)", "ref_decision": "ADR-HQ-CHECK54-TOTAL"}` |
| tgd_taller_write | `file:10_Frontend/tools/measure_cwv.mjs` | `{"sha256": "c48bfb8a98bb54ee557c6adcec2ce9cf6063565bc222dad0dd2961d87be3cba7", "changeset_id": 2269, "motivo": "raiz del workspace derivada sin literal de maquina (B7)", "ref_decision": "ADR-HQ-CHECK54-TOTAL"}` |
| tgd_taller_write | `file:10_Frontend/tools/needs_measure.mjs` | `{"sha256": "cc9751bc34e84399f592e5400372bdf19a2dd743df80ddc91bd4f690521183a0", "changeset_id": 2269, "motivo": "raiz del workspace derivada sin literal de maquina (B7)", "ref_decision": "ADR-HQ-CHECK54-TOTAL"}` |
| tgd_taller_write | `file:10_Frontend/tools/registry_measure.mjs` | `{"sha256": "362c2e3e3a0015332045eca81d736a0583542a8c236f8161b9c1005db64c9929", "changeset_id": 2269, "motivo": "raiz del workspace derivada sin literal de maquina (B7)", "ref_decision": "ADR-HQ-CHECK54-TOTAL"}` |
| tgd_taller_write | `file:10_Frontend/tools/style_audit.mjs` | `{"sha256": "28a1970e01ae24c0a7a6858be3493c977fb7c409bc525df3e820a3892aba16af", "changeset_id": 2269, "motivo": "raiz del workspace derivada sin literal de maquina (B7)", "ref_decision": "ADR-HQ-CHECK54-TOTAL"}` |
| tgd_taller_write | `file:10_Frontend/tools/upload_negative.mjs` | `{"sha256": "6228594fa57f0933b923b6dff0a13d2f6a19dd9ee198e794c9812ac423b6c1d2", "changeset_id": 2269, "motivo": "raiz del workspace derivada sin literal de maquina (B7)", "ref_decision": "ADR-HQ-CHECK54-TOTAL"}` |
| tgd_taller_write | `file:10_Frontend/ui/api.mjs` | `{"sha256": "a64487762df6fe63a7b7786c9f04c7eba2556ba9966e73724105b89916ac852a", "changeset_id": 0, "motivo": "timeout por defecto 25s en api.get", "ref_decision": "ADR-HQ-RESPIRA"}` |
| tgd_taller_write | `file:10_Frontend/ui/app.mjs` | `{"sha256": "bed6ca30b614dd8f028b85b7b85789ffadc6b6cc7cef39acf54b825a8406f9ca", "changeset_id": 0, "motivo": "chrome sin vivo reintentando hace Xs aun sin primer status (no 'conectando...' eterno)", "ref_decision": "ADR-HQ-RESPIRA2"}` |
| tgd_taller_write | `file:10_Frontend/ui/glossary.mjs` | `{"sha256": "8f5eafb4aba655c0f08d4be278dbb5f6e0c19b662a90aadead4559bf99304fac", "changeset_id": 2104, "motivo": "baseline correcta: glosario sin denominador congelado", "ref_decision": "ADR-HQ-FLOW-BASELINE"}` |
| tgd_taller_write | `file:10_Frontend/ui/graph.mjs` | `{"sha256": "122569aecdd337407a3e61c0a3f04a8c8af808e4bf1bb3967e8e41cd1ada4291", "changeset_id": 2064, "motivo": "hit-test de aristas en Atlas", "ref_decision": "ADR-HQ-FRONTEND-CICLO"}` |
| tgd_taller_write | `file:10_Frontend/ui/help.mjs` | `{"sha256": "5233b65f6625d40ce4a39fe93d25126409ca3986927501f7f5d859aba48f7246", "changeset_id": 2146, "motivo": "ejemplos Bueno/Malo de bateria con denominador vigente 100 (100/100 y 99/100)", "ref_decision": "ADR-HQ-BATOPT-FRONTEND"}` |
| tgd_taller_write | `file:10_Frontend/ui/hierarchy.mjs` | `{"sha256": "3ed55aaf17c420fcc284b572575343e615d78f5b0943bd45dfd1223a94595866", "changeset_id": 2064, "motivo": "N1 lleva composicion/sha/fecha/enlace declarados", "ref_decision": "ADR-HQ-FRONTEND-CICLO"}` |
| tgd_taller_write | `file:10_Frontend/ui/styles.css` | `{"sha256": "0b68992b9aa38ca85eae67ccb9a21d3b62bc4d32bf8501d3ccfbcfcbd87237d4", "changeset_id": 2179, "motivo": "reg-table/pat-table con layout fijo y wrap en celdas (sin solape de la columna id)", "ref_decision": "ADR-HQ-REGISTRO-DATASET"}` |
| tgd_taller_write | `file:10_Frontend/ui/ui.mjs` | `{"sha256": "9c2c75f194f1efb2314f0d6fbb5cd88043fd069d65e69f590bf3e07f92e3e733", "changeset_id": 2169, "motivo": "metricDrawer muestra el detalle de procedencia de la metrica cuando existe", "ref_decision": "ADR-HQ-SESION-FLUJO"}` |
| tgd_taller_write | `file:10_Frontend/ui/views/atlas.mjs` | `{"sha256": "fdc7de01b900efa23df029691d5f51ae07eca3cccb35a186c386523a754f9bd5", "changeset_id": 0, "motivo": "grafo con timeout/aviso 8s/reintentar en vez de espera infinita", "ref_decision": "ADR-HQ-GRAFO-CACHE"}` |
| tgd_taller_write | `file:10_Frontend/ui/views/audit.mjs` | `{"sha256": "2d88b995dc0b595796799e4baf663a6830784db72d09c146ea6c0ffea23e20b1", "changeset_id": 0, "motivo": "parametros incidente/metrica/negativa del hash al montar: abre expediente, drawer o seccion", "ref_decision": "ADR-HQ-ENLACE-PROCEDENCIA"}` |
| tgd_taller_write | `file:10_Frontend/ui/views/flow.mjs` | `{"sha256": "7df820d7f7e06a26d6d9a062879029100214b168e0ec0c727ec3a45ce4a71d44", "changeset_id": 0, "motivo": "una sola mirada por defecto: titulo claro, botones en llano y tabla Procesos dentro del plano tecnico", "ref_decision": "ADR-HQ-MIRADA-UNA"}` |
| tgd_taller_write | `file:10_Frontend/ui/views/harness.mjs` | `{"sha256": "352f80b207c67f04550c684509b2f1816721185b5c46a0b8d472e593b9e2e9e0", "changeset_id": 2613, "motivo": "Slice PLUGINS gobernado (deteccion escanea bundles del perfil DSH)", "ref_decision": "ADR-HQ-DSH-PLUGINS-SCAN"}` |
| tgd_taller_write | `file:10_Frontend/ui/views/motor.mjs` | `{"sha256": "4e2ff1517022944d9d39c457b6498a2db97196adef92ecaf2ed72a21c24ddee4", "changeset_id": 0, "motivo": "boton probar hijo fresco en el panel de acciones", "ref_decision": "ADR-HQ-HIJO-ASISTENTE"}` |
| tgd_taller_write | `file:10_Frontend/ui/views/registry.mjs` | `{"sha256": "8373f8a74945cc1c654ed0edb133f4e7d28462e1f71a73c728112c56b82933b4", "changeset_id": 0, "motivo": "patrones con aviso de tardanza y boton reintentar", "ref_decision": "ADR-HQ-TIMEOUT-RETRY"}` |
| tgd_taller_write | `file:10_Frontend/ui/views/session.mjs` | `{"sha256": "27e97c17fb922d676eb6b552ff54733e03e276cc6053acbb949210dfe7488575", "changeset_id": 0, "motivo": "guarda anti-solape de cargas + error visible con reintento por pulso", "ref_decision": "ADR-HQ-RESPIRA"}` |
| tgd_taller_write | `file:instalador/nucleo/10_Frontend/package.json` | `{"sha256": "c042add1371dd288374b685d60e4808e2df122540a3fa59392c35aaecf35fa2f", "changeset_id": 2059, "motivo": "quitar script fixtures.mjs inexistente", "ref_decision": "ADR-HQ-AUDIT-FIX"}` |
| tgd_taller_write | `file:taller/10_Frontend/ui/glossary.mjs` | `{"sha256": "8f5eafb4aba655c0f08d4be278dbb5f6e0c19b662a90aadead4559bf99304fac", "changeset_id": 2103, "motivo": "glosario sin denominador congelado (70 checks rancio fuera)", "ref_decision": "ADR-HQ-FLOW-CLARO"}` |
| tgd_taller_write | `file:taller/10_Frontend/ui/help.mjs` | `{"sha256": "1572b7834fbff01bf4ae6b219b7ebbecfc14c801ab005224e4c633b9e0bc5f43", "changeset_id": 2103, "motivo": "ayuda sin denominador congelado; ejemplo bueno sin cifra fija", "ref_decision": "ADR-HQ-FLOW-CLARO"}` |
| tgd_taller_write | `file:taller/10_Frontend/ui/views/flow.mjs` | `{"sha256": "b0630f1bcc54cdd6e9175f3bb2c3d76c05c1405f351ebf7e10312d7ec694d6eb", "changeset_id": 2103, "motivo": "flow por defecto = etapas en llano; strip con artefacto vencido declarado; restore sin hardcode; rechazos traducidos y ruta recortada", "ref_decision": "ADR-HQ-FLOW-CLARO"}` |

## Literales de dominio

`PAUSA`, `ROJO`, `VERDE`, `WHITELIST_ANTI_HARDCODEO`, `WHITELIST_ANTI_HARDCODEO_JS`, `accepted`, `active`, `admin`, `advertencia`, `afecta`, `arquitectura`, `auditor_dominio`, `auditor_ia`, `autoriza`, `bloqueante`, `build`, `buscador_pull_puro_cs79`, `cierre_oleada_e_memoria`, `comentarios`, `constructor`, `cubierto`, `cubrible`, `código`, `deriva`, `detector_sin_literal`, `documento`, `dormant`, `draft`, `efectos`, `en_conflicto`, `enlaces`, `escalado`, `fix_compilador_disparador`, `fix_explica_arg`, `fix_pre_final`, `fixes_p23`, `fixes_p23_finales`, `flujo de datos`, `fuentes_generico`, `fuentes_multimedia_usb`, `fuentes_promo_hub`, `hacker`, `implementa`, `informativo`, `items`, `media`, `metricas`, `migracion_v3_1_patron_id`, `migracion_v3_1_regularizada`, `modulos`, `new_j_reparado_p22`, `obligatorio`, `oleada_a_new_k_aplicada`, `oleada_c_cierre_reanclaje`, `oleadas_d_y_e_aplicadas`, `operacion`, `pendiente`, `perfiles`, `probation`, `proceso`, `rc`, `recomendado`, `resuelto`, `retired`, `secciones`, `semilla_fail_closed_h1`, `sitio`, `skill`, `superseded`, `sustituciones`, `test`, `valida`

## Almacenes D1–D9

### D-STOCK — Registro de granos y stock

- Tecnología: sqlite-wal · Escritor primario: **P-BODEGA** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de inventario de la cafetería (carril A: toda fila entra por changespec con preflight)

### D-VENTAS — Registro de tickets de venta

- Tecnología: sqlite-wal · Escritor primario: **P-CAJA** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de tickets de la cafetería (carril A: toda fila entra por changespec con preflight)

### D1 — Tríada documental

- Tecnología: markdown+json · Escritor primario: **P1** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Documentos del Nivel 1 con identidad y firma. Escritor: P1, solo a través de una enmienda aceptada (LEVEL1_DIRECT_WRITE). Lectores: todos.

### D2 — Requerimientos canónicos y matriz de cobertura

- Tecnología: sqlite-wal · Escritor primario: **P2.3** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- RCs con cita localizable y matriz de cobertura. Ningún RC queda sin estado (CANON_REQ_UNMAPPED); todo conflicto produce reporte con opciones.

### D3 — Almacén de contratos

- Tecnología: sqlite-wal · Escritor primario: **P3** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Contratos por archivo con límites, símbolos, conexiones y refs al Nivel 1. El contrato refleja el archivo o es CONTRACT_DRIFT.

### D4 — Cachés de contexto (C1 tabla · C2 herramientas · C3 testeo)

- Tecnología: sqlite-wal · Escritor primario: **P4** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Tres particiones con escritor único por partición y lectura del sucesor. Invalidación nacida del grafo D7 (CACHE_STALE).

### D4/C1 — Tabla de contexto

- Tecnología: sqlite-wal · Escritor primario: **P4.1** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Resultados de búsqueda con la consulta exacta que los produjo. Escritor: quien busca.

### D4/C2 — Caché de herramientas

- Tecnología: sqlite-wal · Escritor primario: **P4.2** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Qué búsquedas y diagnósticos ya corrieron, con qué entradas y qué salida. Escritor: quien ejecuta diagnósticos nuevos.

### D4/C3 — Caché de testeo

- Tecnología: sqlite-wal · Escritor primario: **P4.2** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Qué archivos afecta cada test, incluida documentación. Escritor: quien ejecuta tests; la lee el selector del ciclo siguiente.

### D5 — Evidencia append-only (JSONL · Merkle)

- Tecnología: jsonl-merkle · Escritor primario: **P5** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Solo crece; invalidación quirúrgica con registro del motivo. Hoja: sha256 sobre bytes canonizados JCS. La evidencia primaria permanece JSONL por razones criptográficas. Fuente única de reconstrucción (enmienda F05): el índice D8 se recalcula completo desde este almacén; D5 es la verdad, D8 el índice.

### D6 — Registro de veredictos y deudas

- Tecnología: sqlite-wal · Escritor primario: **P8** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Actas que reconcilian claims, defectos, deudas y waivers del ciclo, con firma de un juez distinto del constructor y disenso registrado. (Enmienda F11: el acta incluye raiz_firmada + { entrada_evidencia }: cada veredicto cita la raíz Merkle de la evidencia que lo respalda; un acta sin respaldo citado es INDEX_AS_TRUTH.) (Enmienda ADR-013 por H08: D6 tiene dos escritores legítimos declarados — P6.3 primario para el registro del veredicto y P8 para el acta firmada; la tabla store_writers lleva el multiconjunto exacto writer-registro.)

### D7 — Grafo de impacto (nodos · aristas tipadas)

- Tecnología: sqlite-wal · Escritor primario: **P3** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Grafo de impacto semántico. GraphFlow es proyección consultable, jamás dueño (GRAPH_SYNC_STALE). Nodo aislado o ciclo no justificado: defecto.

### D8 — Índice SQLite de la evidencia (WAL · Repository)

- Tecnología: sqlite-wal · Escritor primario: **P5** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Indexa los hashes de D5 para que el cotejo no relea el JSONL completo. Nunca es fuente de verdad (INDEX_ROOT_MISMATCH, INDEX_AS_TRUTH). Regla ruta-hash para binarios. Esquema homologado con D5 (enmienda F05): todo índice D8 es reconstruible al 100% desde el JSONL primario entrada a entrada; los artefactos binarios siguen la misma regla ruta-hash (ruta_archivo + sha256_hex) en ambos almacenes, de modo que D8 no contiene ningún campo que D5 no pueda volver a producir.

### D9 — Cola de revisión humana

- Tecnología: sqlite-wal · Escritor primario: **P2.3** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Persiste los conflictos y objeciones que exigen decisión humana: cada entrada es un reporte_conflicto con opciones, fecha de ingreso, SLA y estado (pendiente, resuelto, escalado). Escritor único: P2.3 (y el gate para objeciones bloqueantes); la vacuna solo el propietario (PDR-006). Sin este almacén la revisión humana es una promesa en prosa; con él, HUMAN_REVIEW_PENDING y HUMAN_SLA_EXPIRED operan sobre filas contables.

### d_comentarios — comentarios

- Tecnología: sqlite · Escritor primario: **p_comentarios** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de ingesta comentarios (dominio promo_hub)

### d_efectos — efectos

- Tecnología: sqlite · Escritor primario: **p_efectos** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de ingesta efectos (dominio promo_hub)

### d_enlaces — enlaces

- Tecnología: sqlite · Escritor primario: **p_enlaces** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de ingesta enlaces (dominio promo_hub)

### d_generico_fuentes — fuentes_generico

- Tecnología: sqlite · Escritor primario: **p_generico_fuentes** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de fuentes ancladas por M1 (dominio generico): un registro por sha256

### d_items — items

- Tecnología: sqlite · Escritor primario: **p_items** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de ingesta items (dominio generico)

### d_media — media

- Tecnología: sqlite · Escritor primario: **p_media** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de ingesta media (dominio promo_hub)

### d_metricas — metricas

- Tecnología: sqlite · Escritor primario: **p_metricas** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de ingesta metricas (dominio promo_hub)

### d_modulos — modulos

- Tecnología: sqlite · Escritor primario: **p_modulos** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de ingesta modulos (dominio multimedia_usb)

### d_multimedia_usb_fuentes — fuentes_multimedia_usb

- Tecnología: sqlite · Escritor primario: **p_multimedia_usb_fuentes** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de fuentes ancladas por M1 (dominio multimedia_usb): un registro por sha256

### d_perfiles — perfiles

- Tecnología: sqlite · Escritor primario: **p_perfiles** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de ingesta perfiles (dominio promo_hub)

### d_promo_hub_fuentes — fuentes_promo_hub

- Tecnología: sqlite · Escritor primario: **p_promo_hub_fuentes** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de fuentes ancladas por M1 (dominio promo_hub): un registro por sha256

### d_secciones — secciones

- Tecnología: sqlite · Escritor primario: **p_secciones** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de ingesta secciones (dominio promo_hub)

### d_sitio — sitio

- Tecnología: sqlite · Escritor primario: **p_sitio** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de ingesta sitio (dominio promo_hub)

### d_sustituciones — sustituciones

- Tecnología: sqlite · Escritor primario: **p_sustituciones** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de ingesta sustituciones (dominio promo_hub)

### tgd_taller_write — Escrituras gobernadas de taller

- Tecnología: json · Escritor primario: **P-HQ-WRITE-CHECK** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- Baseline y correcciones file:<ruta> con sha+changeset

## Escritores declarados por almacén (ADR-013, H08)

| Almacén | Escritor | Registro | Motivo |
|---|---|---|---|
| D-STOCK | P-BODEGA | `*` | Escritor primario del movimiento de stock (CAFE_ESCRITOR_UNICO) |
| D-VENTAS | P-CAJA | `*` | Escritor primario del ticket de venta (CAFE_ESCRITOR_UNICO) |
| D1 | P1 | `*` | Escritor ÚNICO total de D1: régimen reforzado F08, sin segundas entradas (ADR-013) |
| D2 | P2 | `*` | Escritor primario: volcado RC + conflictos del motor de compatibilidad (N03/ADR-013) |
| D2 | P2.3 | `escritor_unico` | #737 |
| D2 | P2.3 | `matriz_cobertura` | Matriz cubierto·cubrible·conflicto escrita por el cruce de cobertura (nivel 2) — escritor legítimo declarado (N03) |
| D3 | P3 | `*` | Escritor primario: contratos generados y sincronizados por AST |
| D4 | P4 | `*` | Escritor primario: cachés de contexto del flujo de subagentes |
| D4/C1 | P4.1 | `*` | Escritor primario: tabla de contexto (búsquedas + consulta exacta, nivel 3) |
| D4/C2 | P4.2 | `*` | Escritor primario: caché de herramientas (diagnósticos nuevos, nivel 3) |
| D4/C3 | P4.2 | `*` | Escritor primario: caché de testeo (registra impacto del test, nivel 3) |
| D5 | P5 | `*` | Escritor primario: evidencia append-only |
| D6 | P6 | `veredicto` | Nivel 1: flujo 'veredicto VERDE·ROJO·PAUSA' (P6 → D6) — escritor legítimo declarado (H08) |
| D6 | P6.3 | `*` | Escritor primario: registro del veredicto y deudas del ciclo (H08/ADR-013) |
| D6 | P8 | `acta` | Acta firmada por el juez (P8 → D6, niveles 1 y 2, corrección F07) — segundo escritor legítimo declarado (H08) |
| D6 | P8 | `escritor_unico` | #737 |
| D7 | P3 | `*` | Escritor primario: grafo de impacto sincronizado |
| D8 | P5 | `*` | Escritor primario: índice SQLite de la evidencia (D5 -deriva-> D8) |
| D9 | E2 | `escritor_unico` | #737 |
| D9 | E2 | `resolucion_firmada` | Resolución firmada del propietario (E2 → D9, corrección F12) — escritor legítimo declarado (N03) |
| D9 | P2.3 | `*` | Escritor primario: conflictos + opciones en la cola humana (N03/ADR-013) |
| D9 | P2.3 | `escritor_unico` | #738 |
| d_comentarios | p_comentarios | `*` | escritor primario: ingesta de comentarios por M1 (dominio promo_hub) |
| d_efectos | p_efectos | `*` | escritor primario: ingesta de efectos por M1 (dominio promo_hub) |
| d_enlaces | p_enlaces | `*` | escritor primario: ingesta de enlaces por M1 (dominio promo_hub) |
| d_generico_fuentes | p_generico_fuentes | `*` | escritor primario: anclas de fuentes M1 (dominio generico) |
| d_items | p_items | `*` | escritor primario: ingesta de items por M1 (dominio generico) |
| d_media | p_media | `*` | escritor primario: ingesta de media por M1 (dominio promo_hub) |
| d_metricas | p_metricas | `*` | escritor primario: ingesta de metricas por M1 (dominio promo_hub) |
| d_modulos | p_modulos | `*` | escritor primario: ingesta de modulos por M1 (dominio multimedia_usb) |
| d_multimedia_usb_fuentes | p_multimedia_usb_fuentes | `*` | escritor primario: anclas de fuentes M1 (dominio multimedia_usb) |
| d_perfiles | p_perfiles | `*` | escritor primario: ingesta de perfiles por M1 (dominio promo_hub) |
| d_promo_hub_fuentes | p_promo_hub_fuentes | `*` | escritor primario: anclas de fuentes M1 (dominio promo_hub) |
| d_secciones | p_secciones | `*` | escritor primario: ingesta de secciones por M1 (dominio promo_hub) |
| d_sitio | p_sitio | `*` | escritor primario: ingesta de sitio por M1 (dominio promo_hub) |
| d_sustituciones | p_sustituciones | `*` | escritor primario: ingesta de sustituciones por M1 (dominio promo_hub) |
| tgd_taller_write | P-HQ-WRITE-CHECK | `*` | H08: el escritor real por flujo activo es P-HQ-WRITE-CHECK; se declara y se fija como primario del almacén |

## Fan-out de flujos por proceso (límite 8, H12)

| Proceso | Vecinos por flujos activos | Estado |
|---|---|---|
| P-BODEGA | 1 | dentro del límite |
| P-CAJA | 1 | dentro del límite |
| P-FRONTEND | 4 | dentro del límite |
| P-FRONTEND-HARNESS | 2 | dentro del límite |
| P-FRONTEND-INTAKE | 3 | dentro del límite |
| P-FRONTEND-PROY | 3 | dentro del límite |
| P-FRONTEND-REG | 3 | dentro del límite |
| P-HQ-WRITE-CHECK | 1 | dentro del límite |
| P1 | 4 | dentro del límite |
| P2 | 2 | dentro del límite |
| P2.1 | 2 | dentro del límite |
| P2.2 | 2 | dentro del límite |
| P2.3 | 6 | dentro del límite |
| P3 | 3 | dentro del límite |
| P4 | 7 | dentro del límite |
| P4.1 | 4 | dentro del límite |
| P4.2 | 5 | dentro del límite |
| P4.3 | 3 | dentro del límite |
| P5 | 6 | dentro del límite |
| P6 | 8 | dentro del límite |
| P6.1 | 6 | dentro del límite |
| P6.2 | 4 | dentro del límite |
| P6.3 | 3 | dentro del límite |
| P7 | 6 | dentro del límite |
| P8 | 3 | dentro del límite |
| P9 | 2 | dentro del límite |
| p_comentarios | 1 | dentro del límite |
| p_efectos | 1 | dentro del límite |
| p_enlaces | 1 | dentro del límite |
| p_generico_fuentes | 1 | dentro del límite |
| p_items | 1 | dentro del límite |
| p_media | 1 | dentro del límite |
| p_metricas | 1 | dentro del límite |
| p_modulos | 1 | dentro del límite |
| p_multimedia_usb_fuentes | 1 | dentro del límite |
| p_perfiles | 1 | dentro del límite |
| p_promo_hub_fuentes | 1 | dentro del límite |
| p_secciones | 1 | dentro del límite |
| p_sitio | 1 | dentro del límite |
| p_sustituciones | 1 | dentro del límite |
| paquete_listo | 1 | dentro del límite |

## Reglas de integridad del diccionario

| Código | Criterio | Cotejo |
|---|---|---|
| `STORE_WRITER_UNDECLARED` | todo almacén declara escritor primario no nulo Y todo escritor real por flujos activos tiene fila en store_writers | chequeo 3 de tgd_dict_check.py y check H08 de tgd_validate.py: writers declarados vs writers por flujos |
| `DICT_ATOM_UNDEFINED` | todo token de composiciones de flujos activos está definido (elemento, registro o literal) | chequeo 2 de tgd_dict_check.py con el parser del motor |
| `DICT_DRIFT` | toda ruta activa del diccionario flows está dibujada en la figura de su nivel | chequeo 1 de tgd_dict_check.py a nivel de RUTA (multiconjunto exacto, H04/H05) |
| `DICT_FLOW_MISSING` | toda ruta (nivel, etiqueta, origen, destino) dibujada en figura tiene su entrada activa en el diccionario flows | chequeo 1 de tgd_dict_check.py a nivel de RUTA (multiconjunto exacto, H04/H05) |
| `FIGURE_LABEL_DUPLICATE` | ninguna ruta (nivel, etiqueta, origen, destino) aparece dos veces activa en figure_labels | chequeo 1 de tgd_dict_check.py: multiconjunto de rutas sin repeticiones (H04) |
| `FIGURE_ROUTE_MISSING` | toda entrada del diccionario de flujos tiene TODAS sus rutas dibujadas en la figura de su nivel | chequeo 1 de tgd_dict_check.py: diferencia de multiconjuntos flows - figure_labels vacía (H05) |
| `PROCESS_FANOUT_EXCEEDED` | ningún proceso supera 8 vecinos por flujos activos (límite del propio sistema: un proceso que necesita más de 8 vecinos son dos) | chequeo 4 de tgd_dict_check.py: contar vecinos únicos por proceso contra el límite |

