# TGD — Diagramas de Flujo de Datos y Diccionario de Datos

> Vista generada automáticamente desde `tgd_core.db` (ADR-010). Las figuras .mermaid acompañan a este documento en `mermaid/` (junto a esta vista) y su render exitoso valida que cada fuente parsea y cierra.
>
> GLOBAL_STATE_HASH: `72b2ac6a722fc12e3fdc8382b0f0c6ab1ce86ce886bddec016c3f52b6b28c7e0` · 81 rutas activas en figuras · 81 rutas activas en diccionario · 46 átomos · 36 registros de almacén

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
    P1["Gobierno documental"]
    P2["Motor de compatibilidad"]
    P3["Contratos y sincronización"]
    P4["Flujo de subagentes"]
    P5["Evidencia y anclaje"]
    P6["Gate determinista"]
    P7["Publicación y acta"]
    P8["Juez independiente"]
    P9["Generador de README"]

    P2 -->|"RC + conflictos"| D2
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
    P6 -->|"veredicto VERDE·ROJO·PAUSA"| D6

    classDef proc fill:#EFF6FF,stroke:#3B82F6,stroke-width:1.5px
    classDef store fill:#F0FDF4,stroke:#10B981,stroke-width:1.5px
    classDef ent fill:#FFF7ED,stroke:#F59E0B,stroke-width:1.5px
    class P1,P2,P3,P4,P5,P6,P7,P8,P9 proc;
    class D1,D2,D3,D4,D5,D6,D7,D8 store;
    class E1,E2,E3 ent;

```

### Nodos del nivel

| Elemento | Tipo | Nombre / regla que impone |
|---|---|---|
| D1 | almacén | Tríada documental — escritor: P1 |
| D2 | almacén | Requerimientos canónicos y matriz de cobertura — escritor: P2 |
| D3 | almacén | Almacén de contratos — escritor: P3 |
| D4 | almacén | Cachés de contexto (C1 tabla · C2 herramientas · C3 testeo) — escritor: P4 |
| D5 | almacén | Evidencia append-only (JSONL · Merkle) — escritor: P5 |
| D6 | almacén | Registro de veredictos y deudas — escritor: P6.3 |
| D7 | almacén | Grafo de impacto (nodos · aristas tipadas) — escritor: P3 |
| D8 | almacén | Índice SQLite de la evidencia (WAL · Repository) — escritor: P5 |
| E1 | entidad externa | Entrega requerimientos solo en el formato estricto validado; lo que no valida se rechaza con motivo exacto (ADR-005) |
| E2 | entidad externa | Resuelve puntos humanos declarados; firma waivers y enmiendas constitucionales (PDR-006); escribe la resolución firmada en D9 (ADR-013) |
| E3 | entidad externa | Ancla raíces Merkle con frescura máxima; un ancla vencido no respalda nada (ADR-002) |
| P1 | proceso | Gobierno documental — Redacta y versiona la tríada; consume enmiendas aprobadas y produce documentos vigentes con identidad y firma |
| P2 | proceso | Motor de compatibilidad — Absorbe documentos externos del cliente y produce requerimientos canónicos con matriz de cobertura y cola de conflictos |
| P3 | proceso | Contratos y sincronización — Genera el contrato de cada archivo nuevo, sincroniza contratos tras cada cambio y proyecta la estructura al grafo D7 |
| P4 | proceso | Flujo de subagentes — Ejecuta el ciclo secuencial: buscar y depositar, absorber y ampliar, diseñar-ejecutar-revisar; produce cambios y contextos |
| P5 | proceso | Evidencia y anclaje — Colecta claims con artefactos, construye el árbol Merkle, firma y ancla; indexa los hashes en D8 y produce la prueba verificable |
| P6 | proceso | Gate determinista — Coteja todo contra los documentos vigentes; emite VERDE, ROJO o PAUSA; bloquea desvíos y ejecuciones no autorizadas |
| P7 | proceso | Publicación y acta — Cierra el ciclo con acta reconciliada, README regenerado y, en Modo Build, el empaquetado del propio taller |
| P8 | proceso | Juez independiente — Firma el acta del ciclo tras verificar que el veredicto del gate está respaldado por la evidencia citada |
| P9 | proceso | Generador de README — Recorre archivos y contratos, lee símbolos y características, los relaciona con la documentación fundacional y autogenera el README del proyecto tras cada cambio estructural |

### Flujos del nivel

| Flujo | Composición | Origen → destino |
|---|---|---|
| RC + conflictos | `{ rc } + { reporte_conflicto }` | P2 → D2 |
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
| veredicto VERDE·ROJO·PAUSA | `veredicto + { defecto }` | P6 → D6 |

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
    P8["Juez independiente"]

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
    P2_1 -->|"reglas extraídas"| P2_2
    D9 -->|"resolución aplicada"| P2_3
    E2 -->|"resolución firmada"| D9
    D5 -->|"respaldo de claims"| P6_1
    P6_2 -->|"veredicto"| P6_3
    P6_3 -->|"veredicto VERDE·ROJO·PAUSA"| D6

    classDef proc fill:#EFF6FF,stroke:#3B82F6,stroke-width:1.5px
    classDef store fill:#F0FDF4,stroke:#10B981,stroke-width:1.5px
    classDef ent fill:#FFF7ED,stroke:#F59E0B,stroke-width:1.5px
    class P1,P2_1,P2_2,P2_3,P4,P6_1,P6_2,P6_3,P8 proc;
    class D1,D2,D3,D5,D6,D9 store;
    class E1,E2 ent;

```

### Nodos del nivel

| Elemento | Tipo | Nombre / regla que impone |
|---|---|---|
| D1 | almacén | Tríada documental — escritor: P1 |
| D2 | almacén | Requerimientos canónicos y matriz de cobertura — escritor: P2 |
| D3 | almacén | Almacén de contratos — escritor: P3 |
| D5 | almacén | Evidencia append-only (JSONL · Merkle) — escritor: P5 |
| D6 | almacén | Registro de veredictos y deudas — escritor: P6.3 |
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
| P8 | proceso | Juez independiente — Firma el acta del ciclo tras verificar que el veredicto del gate está respaldado por la evidencia citada |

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
| reglas extraídas | `{ regla }` | P2.1 → P2.2 |
| resolución aplicada | `decision_humana + firma_humana` | D9 → P2.3 |
| resolución firmada | `decision_humana + firma_humana` | E2 → D9 |
| respaldo de claims | `{ entrada_evidencia }` | D5 → P6.1 |
| veredicto | `veredicto` | P6.2 → P6.3 |
| veredicto VERDE·ROJO·PAUSA | `veredicto + { defecto }` | P6.3 → D6 |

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
    d_modulos[("modulos")]
    d_multimedia_usb_fuentes[("fuentes_multimedia_usb")]
    entrada_del_ciclo(["entrada del ciclo"])
    p_modulos["modulos"]
    p_multimedia_usb_fuentes["fuentes_multimedia_usb"]

    p_multimedia_usb_fuentes -->|"F-MULTIMEDIA_USB-FUENTES"| d_multimedia_usb_fuentes
    p_modulos -->|"F-MULTIMEDIA_USB-modulos"| d_modulos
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
    class P4_1,P4_2,P4_3,P5,P6,P6_1,p_modulos,p_multimedia_usb_fuentes proc;
    class C1,C2,C3,d_modulos,d_multimedia_usb_fuentes store;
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
| d_modulos | almacén | modulos — escritor: p_modulos |
| d_multimedia_usb_fuentes | almacén | fuentes_multimedia_usb — escritor: p_multimedia_usb_fuentes |
| entrada del ciclo | entidad externa | La consigna que abre el turno de P4.1 (PDR-001): frontera del ciclo de agentes en el nivel 3. Declarada en el SSoT para retirar la whitelist hardcodeada del validador (pseudo-nodo, auditoría fase 4). |
| p_modulos | proceso | modulos — proceso de ingesta de modulos |
| p_multimedia_usb_fuentes | proceso | fuentes_multimedia_usb — proceso de adquisición M1: ancla las fuentes del dominio multimedia_usb por sha256 |

### Flujos del nivel

| Flujo | Composición | Origen → destino |
|---|---|---|
| F-MULTIMEDIA_USB-FUENTES | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` | p_multimedia_usb_fuentes → d_multimedia_usb_fuentes |
| F-MULTIMEDIA_USB-modulos | `modulos_modulo + modulos_ciclo + modulos_estado` | p_modulos → d_modulos |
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
| `cita_localizable` | documento + página · sección · línea | la cita se resuelve contra el documento externo | ADR-005 |
| `claim` | enunciado + { artefacto } + firma_ed25519 | afirmación con respaldo verificable; sin evidencia es intención, no hecho | ADR-002 |
| `clave_caché` | id_entrada + consulta_exacta + fecha_iso | la clave re-obtiene la entrada de C2 (CACHE_KEY_AMBIGUOUS) | ADR-007 |
| `codigo_defecto` | MAYÚSCULAS_ESTABLES | código público e inmutable; declara severidad | ADR-006 |
| `consulta_exacta` | texto + hash de parámetros | la clave re-obtiene la entrada almacenada | ADR-007 |
| `decision_humana` | opción elegida + alcance + motivo | toda decisión humana es evento firmado | PDR-006 |
| `diff` | diferencia del ciclo + { ruta_archivo } | el gate coteja el diff contra los documentos vigentes | ADR-006 |
| `documento_cliente` | PDF · normativa · política | solo en el formato estricto validado; lo demás se rechaza | ADR-005 |
| `dominio` | [arquitectura · proceso · flujo de datos] | clase de la tríada a la que pertenece el registro | ADR-001 |
| `estado_cobertura` | [cubierto · cubrible · en_conflicto] | salida del cruce P2.3 | ADR-005 |
| `estado_registro` | [draft · accepted · superseded · retired] | alfabeto cerrado de cuatro estados | ADR-001 |
| `estado_test` | [probation · active · dormant · retired] | ciclo de vida declarado por test | PDR-003 |
| `fecha_iso` | AAAA-MM-DD | toda marca temporal de registro usa esta forma | ADR-001 |
| `firma_ed25519` | 64 bytes + key_id | criptográfica o no existe | ADR-002 |
| `firma_humana` | firma_ed25519 con clave del propietario | nadie firma en nombre del humano | PDR-006 |
| `grado_obligatoriedad` | [obligatorio · recomendado · informativo] | lo fija la fuente citada, no el sistema | ADR-005 |
| `id_nodo` | identificador estable del nodo | el nodo no cambia de identidad al cambiar de contenido | ADR-004 |
| `id_rc` | RC-nnn | único por documento externo; todo RC tiene cobertura clasificada | ADR-005 |
| `id_registro` | ADR-nnn · PDR-nnn | numeración monotónica sin huecos ni reuso | ADR-001 |
| `key_id` | identificador | resuelve a clave, rol y ventana de validez | ADR-002 |
| `max_age` | ventana de frescura declarada | un ancla vencido no respalda nada | ADR-002 |
| `modo_operacion` | [operacion · build] | todo ciclo declara su modo | PDR-005 |
| `modulos_ciclo` | texto | columna ciclo de la tabla de ingesta modulos del dominio multimedia_usb | ADR-T14-MULTIMEDIA_USB-001 |
| `modulos_estado` | texto | columna estado de la tabla de ingesta modulos del dominio multimedia_usb | ADR-T14-MULTIMEDIA_USB-001 |
| `modulos_modulo` | texto | columna modulo de la tabla de ingesta modulos del dominio multimedia_usb | ADR-T14-MULTIMEDIA_USB-001 |
| `movimiento` | sku ± gramos | todo movimiento de stock suma o resta sobre el saldo del sku | ADR-CAFE-01 |
| `multimedia_usb_fuente_clase` | markdown · csv · json · inline | clase de la fuente adquirida por M1 (dominio multimedia_usb) | ADR-T14-MULTIMEDIA_USB-001 |
| `multimedia_usb_fuente_sha256` | 64 hex (sha256) | ancla criptográfica de fuente adquirida por M1 (dominio multimedia_usb) | ADR-T14-MULTIMEDIA_USB-001 |
| `objecion` | hallazgo adversarial + evidencia | el disenso se registra en el acta, no se borra | PDR-002 |
| `opcion_resolucion` | alternativa + alcance + consecuencia | el conflicto viaja con opciones, jamás con decisión ya tomada | ADR-005 |
| `readme_regenerado` | salida del generador de README | se regenera tras cada cambio estructural; no se escribe a mano | PDR-005 |
| `ref_nivel1` | id_registro | toda autorización cita su documento del Nivel 1 | ADR-000 |
| `regla` | enunciado normativo + cita_localizable | toda regla extraída cita su origen exacto | ADR-005 |
| `rol_agente` | [constructor · hacker · auditor_dominio · auditor_ia · admin] | cinco roles adversariales con mandato propio | PDR-002 |
| `ruta_archivo` | ruta relativa al taller | lleva línea de cabecera con sus conexiones | ADR-003 |
| `severidad` | [bloqueante · advertencia] | solo la bloqueante impide la integración | ADR-006 |
| `sha256_hex` | 64 caracteres hexadecimales | se recalcula con el algoritmo público, no se declara | ADR-002 |
| `ticket` | TICKET-nnnn | todo cobro se registra como ticket con sku, cantidad y total | ADR-CAFE-01 |
| `tipo_arista` | [autoriza · implementa · valida · afecta · deriva] | aristas tipadas y cerradas; no hay aristas libres | ADR-004 |
| `tipo_nodo` | [documento · código · test · skill · rc] | cinco tipos cerrados de nodo del grafo | ADR-004 |
| `ts_ancla` | token RFC 3161 · etiqueta firmada | frescura dentro del max_age declarado | ADR-002 |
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
| d_multimedia_usb_fuentes | `06207f6297e1ef5f27c76a125b35317f19a03fa6e95e19023b7492d49d9ee705` | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` |
| d_multimedia_usb_fuentes | `65c94a866b178be00fbb56c2ad4ed21484f5a5b418696fbc46f39ae7c9bc518e` | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` |
| d_multimedia_usb_fuentes | `7ce594086098ea86c58b1047ba1f09db05dde4f88933f925a001ca282e9468f3` | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` |
| d_multimedia_usb_fuentes | `9966f5933b0698220ccb84f63041f49ed868eb7493880635fe0619866ce303f7` | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` |
| d_multimedia_usb_fuentes | `d1736e060c0c8851208c1ad79309e61b754e7dc48350d080ab212755269a9ee7` | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` |
| d_multimedia_usb_fuentes | `db3ec25aadc44345dcbfd6001e2792f8cce9ca2f84ad0017f23647e7feab50d4` | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` |
| d_multimedia_usb_fuentes | `e670ba6d8ec74a5bc65c19037ae59338aa23a6cdf734c17a43e4f5259fcf93f7` | `multimedia_usb_fuente_sha256 + multimedia_usb_fuente_clase` |

## Literales de dominio

`PAUSA`, `ROJO`, `VERDE`, `WHITELIST_ANTI_HARDCODEO`, `accepted`, `active`, `admin`, `advertencia`, `afecta`, `arquitectura`, `auditor_dominio`, `auditor_ia`, `autoriza`, `bloqueante`, `build`, `buscador_pull_puro_cs79`, `cierre_oleada_e_memoria`, `constructor`, `cubierto`, `cubrible`, `código`, `deriva`, `detector_sin_literal`, `documento`, `dormant`, `draft`, `en_conflicto`, `escalado`, `fix_compilador_disparador`, `fix_explica_arg`, `fix_pre_final`, `fixes_p23`, `fixes_p23_finales`, `flujo de datos`, `fuentes_multimedia_usb`, `hacker`, `implementa`, `informativo`, `migracion_v3_1_patron_id`, `migracion_v3_1_regularizada`, `modulos`, `new_j_reparado_p22`, `obligatorio`, `oleada_a_new_k_aplicada`, `oleada_c_cierre_reanclaje`, `oleadas_d_y_e_aplicadas`, `operacion`, `pendiente`, `probation`, `proceso`, `rc`, `recomendado`, `resuelto`, `retired`, `semilla_fail_closed_h1`, `skill`, `superseded`, `test`, `valida`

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

- Tecnología: sqlite-wal · Escritor primario: **P2** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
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

- Tecnología: sqlite-wal · Escritor primario: **P6.3** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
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

### d_modulos — modulos

- Tecnología: sqlite · Escritor primario: **p_modulos** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de ingesta modulos (dominio multimedia_usb)

### d_multimedia_usb_fuentes — fuentes_multimedia_usb

- Tecnología: sqlite · Escritor primario: **p_multimedia_usb_fuentes** · escritores completos en «Escritores declarados por almacén» (H08, ADR-013)
- almacén de fuentes ancladas por M1 (dominio multimedia_usb): un registro por sha256

## Escritores declarados por almacén (ADR-013, H08)

| Almacén | Escritor | Registro | Motivo |
|---|---|---|---|
| D-STOCK | P-BODEGA | `*` | Escritor primario del movimiento de stock (CAFE_ESCRITOR_UNICO) |
| D-VENTAS | P-CAJA | `*` | Escritor primario del ticket de venta (CAFE_ESCRITOR_UNICO) |
| D1 | P1 | `*` | Escritor ÚNICO total de D1: régimen reforzado F08, sin segundas entradas (ADR-013) |
| D2 | P2 | `*` | Escritor primario: volcado RC + conflictos del motor de compatibilidad (N03/ADR-013) |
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
| D7 | P3 | `*` | Escritor primario: grafo de impacto sincronizado |
| D8 | P5 | `*` | Escritor primario: índice SQLite de la evidencia (D5 -deriva-> D8) |
| D9 | E2 | `resolucion_firmada` | Resolución firmada del propietario (E2 → D9, corrección F12) — escritor legítimo declarado (N03) |
| D9 | P2.3 | `*` | Escritor primario: conflictos + opciones en la cola humana (N03/ADR-013) |
| d_modulos | p_modulos | `*` | escritor primario: ingesta de modulos por M1 (dominio multimedia_usb) |
| d_multimedia_usb_fuentes | p_multimedia_usb_fuentes | `*` | escritor primario: anclas de fuentes M1 (dominio multimedia_usb) |

## Fan-out de flujos por proceso (límite 8, H12)

| Proceso | Vecinos por flujos activos | Estado |
|---|---|---|
| P-BODEGA | 1 | dentro del límite |
| P-CAJA | 1 | dentro del límite |
| P1 | 4 | dentro del límite |
| P2 | 3 | dentro del límite |
| P2.1 | 2 | dentro del límite |
| P2.2 | 2 | dentro del límite |
| P2.3 | 6 | dentro del límite |
| P3 | 3 | dentro del límite |
| P4 | 6 | dentro del límite |
| P4.1 | 4 | dentro del límite |
| P4.2 | 5 | dentro del límite |
| P4.3 | 3 | dentro del límite |
| P5 | 6 | dentro del límite |
| P6 | 9 | EXCEDIDO (deuda DEUDA-H12 declarada) |
| P6.1 | 6 | dentro del límite |
| P6.2 | 4 | dentro del límite |
| P6.3 | 3 | dentro del límite |
| P7 | 5 | dentro del límite |
| P8 | 3 | dentro del límite |
| P9 | 2 | dentro del límite |
| p_modulos | 1 | dentro del límite |
| p_multimedia_usb_fuentes | 1 | dentro del límite |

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

