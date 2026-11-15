# C1 · MAPA DE CAPACIDADES (bidireccional, con evidencia)

GSH `833f1bd323fd48489b634349e506481d5c5a015377cb527dc6e2902d0ee54b08` · C0 `5f02a9b57d71…` · C0.5 `e51e8016b4ef…`

`estado` = taxonomía de gobernanza (8 estados). `funcional` = si el código opera, medido.

| ID | Capacidad | Capa | Estado (gob.) | Funcional | Crit. fallables | Módulos | Checks | Evidencia | Hueco |
|---|---|---|---|---|---:|---:|---:|---|---|
| C01 | flujos automáticos con intervención mínima | 4 | **SIN_JUEZ** | PARCIAL | 0/2 | 3 | 2 | orchestrator_help, trigger_estado | re-derivar criterios fallables (hoy 0/2); separacion de roles + jueces de contex |
| C02 | validación multi-elemento por tarea atómica | 1 | **SIN_JUEZ** | VERDE (1 ROJO PATTERN declarado) | 0/3 | 6 | 4 | dict_check | re-derivar criterios fallables (hoy 0/3); 34 checks sin denominador |
| C03 | ataques con medición de suficiencia | 4 | **SIN_JUEZ** | PARCIAL | 0/12 | 11 | 1 | jev_api_help | re-derivar criterios fallables (hoy 0/12); suficiencia JEV (residual<eps) no med |
| C04 | plan adaptativo por ciclo | 4 | **PARCIAL** | VERDE | 0/0 | 2 | 2 | orchestrator_help | re-derivacion adaptativa no medida |
| C05 | JEV como selector de rutas | 3 | **ROTA** | ROTA | 1/9 | 1 | 0 | jev_api_help | endpoint real + lector de gate |
| C06 | análisis de hipótesis | 1 | **SIN_JUEZ** | PARCIAL | 0/7 | 2 | 2 | audit_verificar | re-derivar criterios fallables (hoy 0/7); audit --verificar ROJO por logs de evi |
| C07 | sandbox | 1 | **SIN_JUEZ** | VERDE | 0/10 | 3 | 0 | — | re-derivar criterios fallables (hoy 0/10); sanitize sin --help verificable |
| C08 | implementación determinista con huella | 1 | **SIN_JUEZ** | VERDE | 0/23 | 4 | 3 | contract_verificar | re-derivar criterios fallables (hoy 0/23); ninguno medido |
| C09 | absorción de documentación de dominios | 3 | **DUPLICADA** | PARCIAL | 0/15 | 6 | 1 | domain_runner_help | deduplicar; extractores no-Python |
| C10 | grafos adaptativos por stack | 1 | **SIN_JUEZ** | VERDE | 0/4 | 1 | 3 | — | re-derivar criterios fallables (hoy 0/4); sin adaptadores por stack |
| C11 | documentación gestionada por modificación de archivos | 5 | **COMPLETA** | VERDE | 3/17 | 4 | 1 | unificar_verificar | ninguno medido |
| C12 | generador de paquetes Linux/Windows para dominios nuevos | 5 | **SIN_JUEZ** | PARCIAL | 0/2 | 1 | 2 | package_help | re-derivar criterios fallables (hoy 0/2); instalador Windows standalone no exist |
| C13 | multi-lenguaje | 3 | **DECLARADA** | AUSENTE | 0/15 | 0 | 2 | — | extractores/contratos no-Python |
| C14 | adquisición de skills/MCP/plugins/tools con registro permisivo | 3 | **SIN_JUEZ** | PARCIAL | 0/7 | 2 | 0 | scanner_mostrar, broker_help | re-derivar criterios fallables (hoy 0/7); broker P26 falla pre-existente; regist |
| C15 | gestión de decisiones | 1 | **SIN_JUEZ** | VERDE | 0/12 | 2 | 2 | — | re-derivar criterios fallables (hoy 0/12); 29 ADRs sin criterios |
| C16 | autoregeneración ante rompimiento | 4 | **ROTA** | ROTA | 0/5 | 3 | 1 | evolve_help | evolve rechaza el arbol por rastro ADR-069 |
| C17 | automejora del TGD | 4 | **ROTA** | ROTA | 0/28 | 3 | 0 | evolve_help, pattern_arbiter_help | evolve + formas |
| C18 | memoria de patrones agnósticos | 4 | **SIN_JUEZ** | PARCIAL | 0/25 | 3 | 2 | memory_help, pattern_arbiter_help | re-derivar criterios fallables (hoy 0/25); sembrar operation_type (fase propia) |
| C19 | memoria de proyecto | 4 | **SIN_JUEZ** | PARCIAL | 0/18 | 2 | 2 | memory_help, memory_compiler_help | re-derivar criterios fallables (hoy 0/18); sin evidencia de uso fresco |
| C20 | generador de harness/skills adaptativo por dominio | 5 | **DUPLICADA** | PARCIAL | 1/12 | 6 | 0 | domain_runner_help | generacion adaptativa no medida |
| C21 | gestión de cualquier arquitectura | 2 | **DECLARADA** | AUSENTE | 0/3 | 0 | 0 | — | adaptadores por arquitectura |
| C22 | sistema adversarial determinista | 4 | **SIN_JUEZ** | PARCIAL | 0/13 | 10 | 1 | — | re-derivar criterios fallables (hoy 0/13); P31 pre-existente; 25 fallas |
| C23 | orquestación y separación de roles con jueces de contexto acumulativo | 4 | **SIN_JUEZ** | AUSENTE | 0/7 | 1 | 0 | orchestrator_help | re-derivar criterios fallables (hoy 0/7); implementar roles + jueces de contexto |

## Bottom-up (función observada)

| ID | Capacidad observada | Capa | Estado | Módulos | Ventana |
|---|---|---|---|---:|---|
| BU01 | GATE_IMPLEMENTACION: preflight -> amend -> contract_sync | 1 | **COMPLETA** | 4 | 44/44 contratos; 523 eslabones |
| BU02 | NUCLEO_SSOT_GUARD: SSoT + guard + grafo + telemetria | 1 | **COMPLETA** | 6 | GSH 833f1bd3; guard 105 |
| BU03 | VALIDACION_FORENSE: 54 checks + diccionario + tareas | 1 | **PARCIAL** | 5 | 54/54 checks; dict VERDE |
| BU04 | BATERIA_ADVERSARIAL: 95 casos sobre copias | 4 | **PARCIAL** | 11 | 70/95 (lote) vs 69/95 (baseline) |
| BU05 | DOMINIO_ABSORCION: extractor + adapter + runner M0-M4 | 3 | **DUPLICADA** | 18 | 3 copias padre + 1 hijo |
| BU06 | MEMORIA_PATRONES_AUTOMEJORA: memoria + compilador + arbitro + evolve | 4 | **PARCIAL** | 4 | 42 patrones; 0 operation_type |
| BU07 | PROYECCION_DOCUMENTACION: vistas + estado + tarjeta | 5 | **COMPLETA** | 5 | 16/16 vistas |
| BU08 | ORQUESTACION_ROL: orquestador + cierre + init/restore | 4 | **PARCIAL** | 6 | roles declarados; sin codigo de rol |
| BU09 | EMPAQUETADO_ENTREGA: zip + manifiesto firmado | 5 | **COMPLETA** | 2 | zip ca5e3c95; GSH zip==vivo |
| BU10 | OBSERVABILIDAD_AUDITORIA: router + scanner + trigger + progreso + audit | 5 | **PARCIAL** | 10 | 6 dormidos (0 refs) |
| BU11 | ADAPTADORES_EXTERNOS: JEV + broker | 3 | **ROTA** | 2 | JEV 401/403; broker P26 fallas |

## Conexiones (derivadas de imports entre módulos)

- **C02** depende de: BU01, BU02, BU03, BU06, BU07, BU10, C04, C06, C08, C11, C15, C17, C18
- **C03** depende de: BU01, BU02, BU03, BU04, C02, C07, C08, C10, C22
- **C04** depende de: BU01, BU02, BU03, C02, C08
- **C05** depende de: BU02
- **C06** depende de: BU01, BU02, BU03, C02, C08
- **C07** depende de: BU01, BU02, BU03, BU04, C02, C03, C08, C22
- **C08** depende de: BU01, BU02, BU06, C10, C15, C17, C18
- **C09** depende de: BU05, C20
- **C10** depende de: BU02
- **C11** depende de: BU02
- **C12** depende de: BU02, BU04, C03, C07, C22
- **C14** depende de: BU02
- **C15** depende de: BU01, BU02, BU03, BU06, C02, C08, C10, C17, C18
- **C16** depende de: BU02
- **C17** depende de: BU01, BU02, BU10, C06, C08, C15
- **C18** depende de: BU01, BU02, BU10, C06, C08, C15
- **C19** depende de: BU02
- **C20** depende de: BU05, C09
- **C22** depende de: BU01, BU02, BU03, BU04, C02, C03, C07, C08, C10
