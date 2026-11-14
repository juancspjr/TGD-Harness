#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_apply_change.py — Transacción atómica de cambios sobre el SSoT.
# O se hace todo, o no se hace nada: el conjunto completo de remediaciones de la
# auditoría (14 fallos + 4 fallas) se aplica dentro de UNA transacción SQLite;
# cualquier error (FK rota, límite de contrato excedido, check violado) hace
# rollback total y la base queda en su estado exacto de origen.
# Cabecera de conexiones: sqlite3 -> tgd_core.db (única escritora del taller);
# tgd_contract_scan.sincronizar (contratos AST dentro de la misma transacción).
# Autoriza: ADR-010 (SSoT), ADR-006 (el gate es el único camino a integrado),
# ADR-001 (enmienda: registro nuevo que complementa, no renumera).
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C
import tgd_contract_scan

# ════════════════════════════════════════════════════════════════════════════
# Helpers de cambio — figura y definición viajan juntas (TGD_03 §10),
# y nada se borra: todo cambio de flujo es deprecar + versionar (event sourcing).
# ════════════════════════════════════════════════════════════════════════════


def set_flow(cur, nivel, etiqueta, composicion, origen, destino, motivo):
    """Versiona un flujo: depreca las versiones activas previas (flujos Y etiquetas
    de figura con esa clave) e inserta la nueva en ambas tablas, misma ruta."""
    cur.execute(
        "UPDATE flows SET estado='deprecated', motivo=? WHERE nivel=? AND etiqueta=? AND estado='active'",
        (motivo, nivel, etiqueta))
    cur.execute(
        "UPDATE figure_labels SET estado='deprecated', motivo=? WHERE nivel=? AND etiqueta=? AND estado='active'",
        (motivo, nivel, etiqueta))
    cur.execute(
        "INSERT INTO flows (nivel, etiqueta, composicion, origen, destino) VALUES (?,?,?,?,?)",
        (nivel, etiqueta, composicion, origen, destino))
    cur.execute(
        "INSERT INTO figure_labels (nivel, etiqueta, origen, destino) VALUES (?,?,?,?)",
        (nivel, etiqueta, origen, destino))


def add_flow(cur, nivel, etiqueta, composicion, origen, destino):
    """Alta de flujo nuevo (sin versión previa): entra en diccionario y figura."""
    cur.execute(
        "INSERT INTO flows (nivel, etiqueta, composicion, origen, destino) VALUES (?,?,?,?,?)",
        (nivel, etiqueta, composicion, origen, destino))
    cur.execute(
        "INSERT INTO figure_labels (nivel, etiqueta, origen, destino) VALUES (?,?,?,?)",
        (nivel, etiqueta, origen, destino))


# ════════════════════════════════════════════════════════════════════════════
# REMEDIACIONES — una por hallazgo de la auditoría externa (F01..F14, A01..A04)
# más las dos decisiones de diseño que la transmutación exige documentar en el
# propio SSoT: F00 (ADR-010, el paradigma) e IA (PDR-011, el flujo de impacto).
# Todas firman (conn, cur) y solo emiten SQL dentro de la transacción del caller.
# ════════════════════════════════════════════════════════════════════════════


def remediar_f00(conn, cur):
    """F00 · La transmutación misma: ADR-010, Documentación como Código y SSoT."""
    cur.execute(
        "INSERT INTO decisions VALUES (?,?,?,?,?,?,?,?,?)",
        ("ADR-010", "arquitectura",
         "Documentación como Código y Fuente Única de Verdad (SSoT)",
         "accepted", "2026-11-02",
         "El modelo de documentos estáticos (PDFs/Markdown mantenidos a mano) queda retirado como "
         "fuente de verdad: declarar coherencia no la produce, y el falso verde de la tríada 2.0 "
         "(65 etiquetas contra 64 entradas declaradas 'cero defectos') es la prueba. Desde esta "
         "enmienda, la fuente única de verdad es la base relacional tgd_core.db (modo WAL, patrón "
         "Repository): tablas decisions, criteria, processes, stores, elements, store_records, "
         "domain_literals, flows, figure_labels, dependencies y contracts. Los documentos (ADRs, "
         "PDRs, DFDs, README) pasan a ser VISTAS generadas automáticamente desde la base por "
         "tgd_generate_views.py; editar una vista a mano es defecto bloqueante porque la mentira "
         "vuelve a entrar por ahí. Los agentes leen el SSoT únicamente por Truth-MCP, jamás los "
         "PDFs generados. Toda escritura entra por transacción atómica (tgd_apply_change.py) "
         "citando el hash de estado que el agente vio: si la base cambió mientras trabajaba, el "
         "guardado se rechaza con STATE_OUTDATED. El DELETE físico está prohibido: todo registro "
         "decae a deprecated o retired y su motivo queda en la fila (event sourcing). El hash de "
         "estado (GLOBAL_STATE_HASH, sha256 del dump canónico de las tablas gobernadas) se publica "
         "en STATE_MANIFEST.json con cada entrega.",
         "Enmienda fundacional del Taller 3.0: la propia auditoría que corrige la tríada vive en "
         "la base que la tríada describe. Toca ADR-000 (la jerarquía se mantiene; el Nivel 1 pasa "
         "a residir en la base), ADR-001 (los registros son filas con plantilla canónica) y "
         "ADR-009 (WAL y Repository ya estaban).", None, None))
    for code, crit, sev, cotejo in [
        ("VIEW_EDITED_BY_HAND", "ninguna vista (PDF/MD/mermaid) se edita a mano: se regenera desde el SSoT", "bloqueante",
         "comparar el sha256 de cada vista entregada contra la regeneración desde la base"),
        ("STATE_OUTDATED", "todo guardado cita el hash de estado que el agente vio; si difiere, se rechaza", "bloqueante",
         "aplicar dos veces con el mismo hash esperado: la segunda debe abortar"),
        ("DELETE_PHYSICAL", "ninguna tabla gobernada pierde filas por DELETE físico: deprecación con motivo", "bloqueante",
         "auditar el diario de transacciones: todo changeset es aplicado o abortado, nunca parcial"),
    ]:
        cur.execute("INSERT INTO criteria VALUES (?,?,?,?,?)", (code, "ADR-010", crit, sev, cotejo))
    cur.execute("INSERT INTO dependencies VALUES ('ADR-010','vistas','autoriza')")
    cur.execute("INSERT INTO dependencies VALUES ('ADR-010','ADR-000','deriva')")
    cur.execute("INSERT INTO dependencies VALUES ('ADR-010','ADR-001','deriva')")
    cur.execute("INSERT INTO dependencies VALUES ('ADR-010','ADR-009','deriva')")


def remediar_f01(conn, cur):
    """F01 · Matemática: la etiqueta 'enmienda pendiente' (nivel 2) gana su entrada."""
    add_flow(cur, 2, "enmienda pendiente",
             "codigo_defecto + { registro_decision · estado_registro = draft }", "P6.2", "P1")


def remediar_f02(conn, cur):
    """F02 · Átomo huérfano: clave_caché + los 4 colaterales de su clase entran a §7."""
    nuevos = [
        ("clave_caché", "id_entrada + consulta_exacta + fecha_iso", "la clave re-obtiene la entrada de C2 (CACHE_KEY_AMBIGUOUS)", "ADR-007"),
        ("claim", "enunciado + { artefacto } + firma_ed25519", "afirmación con respaldo verificable; sin evidencia es intención, no hecho", "ADR-002"),
        ("max_age", "ventana de frescura declarada", "un ancla vencido no respalda nada", "ADR-002"),
        ("opcion_resolucion", "alternativa + alcance + consecuencia", "el conflicto viaja con opciones, jamás con decisión ya tomada", "ADR-005"),
        ("ref_nivel1", "id_registro", "toda autorización cita su documento del Nivel 1", "ADR-000"),
    ]
    for e in nuevos:
        cur.execute("INSERT INTO elements (id, formato_dominio, regla, ref_decision) VALUES (?,?,?,?)", e)


def remediar_f03(conn, cur):
    """F03 · Bypass MCP vs Skill: enmienda ADR-011 que cierra el agujero."""
    cur.execute(
        "INSERT INTO decisions VALUES (?,?,?,?,?,?,?,?,?)",
        ("ADR-011", "arquitectura",
         "Equivalencia MCP-Skill: toda capacidad externa pasa por el Gate de Absorción",
         "accepted", "2026-11-02",
         "Un MCP que provee capacidad (herramienta, servicio o conocimiento) es, a efectos de gobierno, "
         "una skill: entra por el mismo protocolo de naturalización de PDR-004 — probación en sandbox, "
         "enmienda del Arquitecto que lo autoriza, validación adversarial, actualización de DFD y "
         "contratos, integración con evidencia firmada. Prohibido el bypass: contratar un MCP para "
         "esquivar el Gate de Absorción es el defecto ABSORPTION_GATE_BYPASS con la misma severidad "
         "que una skill sin autorización. Truth-MCP es el único MCP de lectura autorizado del SSoT: "
         "los agentes leen la DB por él y jamás los PDFs generados.",
         "Enmienda que cierra el agujero detectado por la auditoría externa (F03): ADR-008 declaraba "
         "adaptadores para el ecosistema pero no sometía los MCP a naturalización; PDR-004 hablaba "
         "de skills y dejaba la puerta trasera abierta a 'servicios'.", None, None))
    # El código ABSORPTION_GATE_BYPASS ya existe (PDR-004, skills): se refuerza,
    # no se duplica — un código estable es único por diseño (ADR-006).
    cur.execute(
        "UPDATE criteria SET criterion = criterion || ' (Enmienda ADR-011 por F03: incluye MCP — "
        "un MCP que provee capacidad es una skill a efectos de gobierno; contratarlo para esquivar "
        "el gate es el mismo defecto.)' WHERE code = 'ABSORPTION_GATE_BYPASS'")
    for code, crit, sev, cotejo in [
        ("MCP_UNAUTHORIZED", "ningún MCP provee capacidad sin enmienda aceptada que lo autorice en ese flujo", "bloqueante",
         "contrastar el registro de conexiones MCP contra las enmiendas aceptadas"),
        ("VIEW_READ_FROM_PDF", "ningún agente lee los PDFs generados: la lectura de verdad es por Truth-MCP sobre el SSoT", "bloqueante",
         "auditar los accesos registrados de los agentes contra la lista de vistas"),
    ]:
        cur.execute("INSERT INTO criteria VALUES (?,?,?,?,?)", (code, "ADR-011", crit, sev, cotejo))
    cur.execute("INSERT INTO dependencies VALUES ('ADR-011','D1','autoriza')")
    cur.execute("INSERT INTO dependencies VALUES ('ADR-011','P3','autoriza')")
    cur.execute("INSERT INTO dependencies VALUES ('ADR-011','ADR-008','deriva')")
    cur.execute("INSERT INTO dependencies VALUES ('ADR-011','PDR-004','deriva')")


def remediar_f04(conn, cur):
    """F04 · GraphFlow fail-closed: regla en PDR-003 + criterio GRAPH_FAIL_CLOSED."""
    cur.execute(
        "UPDATE decisions SET decision_txt = decision_txt || ' Regla fail-closed (enmienda por F04): "
        "si GraphFlow falla, no responde o su firma estructural no coincide con D7 (GRAPH_SYNC_STALE), "
        "NO se selecciona ningún subconjunto de tests: corren TODOS los tests del manifiesto con estado "
        "probation o active. Ante la duda el sistema es conservador: correr más tests, nunca menos.' "
        "WHERE id = 'PDR-003'")
    cur.execute(
        "INSERT INTO criteria VALUES (?,?,?,?,?)",
        ("GRAPH_FAIL_CLOSED", "PDR-003",
         "si el grafo no valida, la selección de tests es el conjunto completo (probation + active)",
         "bloqueante",
         "inyectar un fallo de GraphFlow y verificar que la selección ejecutada sea la suite completa"))


def remediar_f05(conn, cur):
    """F05 · D8 reconstruible desde D5: homologación ruta-hash + arista deriva."""
    cur.execute(
        "UPDATE stores SET description = description || ' Esquema homologado con D5 (enmienda F05): "
        "todo índice D8 es reconstruible al 100% desde el JSONL primario entrada a entrada; los "
        "artefactos binarios siguen la misma regla ruta-hash (ruta_archivo + sha256_hex) en ambos "
        "almacenes, de modo que D8 no contiene ningún campo que D5 no pueda volver a producir.' "
        "WHERE id = 'D8'")
    cur.execute(
        "UPDATE stores SET description = description || ' Fuente única de reconstrucción (enmienda F05): "
        "el índice D8 se recalcula completo desde este almacén; D5 es la verdad, D8 el índice.' "
        "WHERE id = 'D5'")
    cur.execute("INSERT OR IGNORE INTO dependencies VALUES ('D5','D8','deriva')")
    cur.execute(
        "INSERT OR IGNORE INTO criteria (code, decision_id, criterion, severity, cotejo) VALUES "
        "('D8_RECONSTRUCTIBLE','ADR-009','el índice D8 se reconstruye bit a bit desde D5 en un drill ejecutable',"
        "'bloqueante','corromper D8, correr el drill de reconstrucción y comparar hashes entrada a entrada')")


def remediar_f06(conn, cur):
    """F06 · N1: quién llena el registro inicial para el gate de absorción."""
    cur.execute(
        "INSERT INTO decisions VALUES (?,?,?,?,?,?,?,?,?)",
        ("PDR-008", "proceso", "Despliegue N1: registro inicial y arranque del gate de absorción",
         "accepted", "2026-11-02",
         "El registro inicial de skills y decisiones sobre el que opera el gate de absorción lo llena "
         "el Arquitecto Jefe en la fase N0 (acta de terreno firmada por el propietario) y se congela "
         "como línea base al entrar en N1: inventario de skills activas con su estado, registro de "
         "decisiones aceptadas y lista de MCP conectados. El gate se enciende solo contra esa línea "
         "base; toda adición posterior entra por enmienda (ADR-011), jamás por edición directa del "
         "registro. Sin acta de N0 firmada, N1 no arranca: gobernar sobre terreno desconocido está "
         "prohibido.",
         "Resuelve el hueco del mapa de despliegue (F06): TGD_04 exigía el gate en N1 sin declarar "
         "quién poblaban su entrada.", None, None))
    cur.execute(
        "INSERT INTO criteria VALUES (?,?,?,?,?)",
        ("N1_BASELINE_MISSING", "PDR-008",
         "el gate de absorción solo opera sobre un registro inicial congelado y firmado",
         "bloqueante",
         "verificar el hash de la línea base de N0 contra el registro que lee el gate en N1"))
    cur.execute("INSERT INTO dependencies VALUES ('PDR-008','D1','autoriza')")
    cur.execute("INSERT INTO dependencies VALUES ('PDR-008','P6','autoriza')")


def remediar_f07(conn, cur):
    """F07 · Juez independiente P8 en el DFD: el gate calcula, el juez firma."""
    cur.execute(
        "INSERT INTO processes VALUES (?,?,?,?,?,?)",
        ("P8", None, 1, "Juez independiente",
         "Firma el acta del ciclo tras verificar que el veredicto del gate está respaldado por la "
         "evidencia citada. Es identidad distinta del constructor (P4.x) y del propio gate (P6): "
         "quien calcula no firma. Su firma es la última palabra del veredicto (AUTHOR_EQUALS_JUDGE).",
         "Auditor de Dominio (identidad distinta del constructor)"))
    # Nivel 1 (vista cardinal): P6 → P8 → D6
    add_flow(cur, 1, "acta sin firmar", "acta", "P6", "P8")
    add_flow(cur, 1, "acta firmada por el juez", "acta", "P8", "D6")
    # Nivel 2 (detalle del gate): P6.3 entrega a P8; P8 firma en D6
    set_flow(cur, 2, "acta firmada por el juez", "acta", "P8", "D6",
             "F07: el acta la firma el Juez P8, no el gate (P6.3 → D6 directo era autor = juez)")
    add_flow(cur, 2, "acta sin firmar", "acta", "P6.3", "P8")


def remediar_f08(conn, cur):
    """F08 · Escritura ilegal: P2.3 y P6.2 no tocan D1; todo pasa por P1."""
    set_flow(cur, 2, "RC a enmendar", "{ rc · estado_cobertura = cubrible }", "P2.3", "P1",
             "F08: escritura ilegal en D1 — el RC cubrible se entrega a P1, que redacta la enmienda")
    set_flow(cur, 2, "PAUSA: enmienda primero",
             "codigo_defecto + { registro_decision · estado_registro = draft }", "P6.2", "P1",
             "F08: la pausa entrega la enmienda pendiente a P1 (gobierno documental), no escribe D1")


def remediar_f09(conn, cur):
    """F09 · Caja negra de contratos: herramienta exacta = AST. Genera los contratos."""
    cur.execute(
        "UPDATE decisions SET decision_txt = decision_txt || ' Herramienta designada (enmienda F09): "
        "el contrato inicial de cada archivo Python lo genera tgd_contract_scan.py usando el módulo "
        "ast del propio lenguaje (ast.parse + recorrido del árbol): símbolos top-level con firmas, "
        "conexiones locales por imports, referencias al Nivel 1 por la cabecera y límites acotados "
        "por contrato. Ningún contrato se escribe a mano: el que no sale del escáner es CONTRACT_DRIFT.' "
        "WHERE id = 'ADR-003'")
    directorio = os.path.dirname(os.path.abspath(__file__))
    tgd_contract_scan.sincronizar(conn, directorio)


def remediar_f10(conn, cur):
    """F10 · Huérfano README: P9, el agente generador del README dinámico, entra al DFD."""
    cur.execute(
        "INSERT INTO processes VALUES (?,?,?,?,?,?)",
        ("P9", None, 1, "Generador de README",
         "Recorre archivos y contratos, lee símbolos y características, los relaciona con la "
         "documentación fundacional y autogenera el README del proyecto tras cada cambio estructural. "
         "El README no se escribe a mano ni envejece (README_DRIFT, PDR-005).",
         "Constructor (Arquitecto)"))
    add_flow(cur, 1, "símbolos y características", "{ simbolo } + { conexion }", "D3", "P9")
    add_flow(cur, 1, "readme_regenerado → acta", "readme_regenerado", "P9", "P7")


def remediar_f11(conn, cur):
    """F11 · Acta con evidencia: el acta cita la raíz firmada y las entradas que la respaldan."""
    cur.execute(
        "UPDATE store_records SET composicion = "
        "'id_acta + ciclo + veredicto + { defecto } + { deuda } + { waiver } + raiz_firmada + "
        "{ entrada_evidencia } + firma_juez + ( disenso )' "
        "WHERE store_id = 'D6' AND registro = 'acta'")
    cur.execute(
        "UPDATE stores SET description = description || ' (Enmienda F11: el acta incluye raiz_firmada "
        "+ { entrada_evidencia }: cada veredicto cita la raíz Merkle de la evidencia que lo respalda; "
        "un acta sin respaldo citado es INDEX_AS_TRUTH.)' WHERE id = 'D6'")


def remediar_f12(conn, cur):
    """F12 · Cola humana con almacén propio: D9, con flujos completos de ida y vuelta."""
    cur.execute(
        "INSERT INTO stores VALUES (?,?,?,?,?)",
        ("D9", "Cola de revisión humana", "P2.3", "sqlite-wal",
         "Persiste los conflictos y objeciones que exigen decisión humana: cada entrada es un "
         "reporte_conflicto con opciones, fecha de ingreso, SLA y estado (pendiente, resuelto, "
         "escalado). Escritor único: P2.3 (y el gate para objeciones bloqueantes); la vacuna solo el "
         "propietario (PDR-006). Sin este almacén la revisión humana es una promesa en prosa; con él, "
         "HUMAN_REVIEW_PENDING y HUMAN_SLA_EXPIRED operan sobre filas contables."))
    cur.execute(
        "INSERT INTO store_records VALUES (?,?,?)",
        ("D9", "entrada_revision", "id_rc + ubicacion_en_fuente + { opcion_resolucion } + fecha_ingreso + sla + estado_revision"))
    cur.execute(
        "INSERT INTO store_records VALUES (?,?,?)",
        ("D9", "estado_revision", "[ pendiente · resuelto · escalado ]"))
    cur.execute("INSERT INTO domain_literals VALUES ('pendiente','estado_revision')")
    cur.execute("INSERT INTO domain_literals VALUES ('resuelto','estado_revision')")
    cur.execute("INSERT INTO domain_literals VALUES ('escalado','estado_revision')")
    set_flow(cur, 2, "conflictos + opciones", "{ reporte_conflicto · opcion_resolucion }", "P2.3", "D9",
             "F12: los conflictos persisten en D9 antes de notificar al propietario")
    add_flow(cur, 2, "cola humana", "{ entrada_revision }", "D9", "E2")
    set_flow(cur, 2, "resolución firmada", "decision_humana + firma_humana", "E2", "D9",
             "F12: la resolución del propietario entra por la cola D9, firmada")
    add_flow(cur, 2, "resolución aplicada", "decision_humana + firma_humana", "D9", "P2.3")
    cur.execute("INSERT INTO dependencies VALUES ('PDR-006','D9','autoriza')")


def remediar_f13(conn, cur):
    """F13 · Límite de fan-out en ADR-003."""
    cur.execute(
        "UPDATE decisions SET decision_txt = decision_txt || ' Límite de fan-out (enmienda F13): "
        "ningún contrato declara más de 8 conexiones salientes hacia otros archivos (limite_fanout = 8 "
        "en el almacén de contratos); excederlo es el defecto CONTRACT_FANOUT_EXCEEDED. Un archivo que "
        "necesita más de 8 vecinos no es un archivo: son dos, y el sincronizador lo exige dividir.' "
        "WHERE id = 'ADR-003'")
    cur.execute(
        "INSERT INTO criteria VALUES (?,?,?,?,?)",
        ("CONTRACT_FANOUT_EXCEEDED", "ADR-003",
         "ningún contrato excede su límite declarado de conexiones salientes",
         "advertencia",
         "contar las conexiones de cada contrato almacenado contra limite_fanout"))


def remediar_f14(conn, cur):
    """F14 · Pausa visible: la PAUSA notifica al propietario."""
    add_flow(cur, 2, "notificación de pausa", "codigo_defecto + severidad + id_registro", "P6.2", "E2")
    add_flow(cur, 1, "notificación de pausa", "codigo_defecto + severidad + id_registro", "P6", "E2")
    cur.execute(
        "UPDATE decisions SET decision_txt = decision_txt || ' (Enmienda F14: toda PAUSA por desvío "
        "emite notificación de pausa al propietario en el mismo evento que bloquea el commit: pausa "
        "invisible no existe.)' WHERE id = 'ADR-006'")


def remediar_a01(conn, cur):
    """A01 · Bucle infinito del test: test efímero + doble de referencia del gate."""
    cur.execute(
        "INSERT INTO decisions VALUES (?,?,?,?,?,?,?,?,?)",
        ("PDR-009", "proceso", "Tests del propio gate: efímeros, regenerados y con doble de prueba",
         "accepted", "2026-11-02",
         "Los cotejos que el gate ejecuta sobre artefactos ajenos son código de producto con "
         "contrato y tests propios. Los tests del propio gate son efímeros: se regeneran en cada "
         "ciclo a partir de los criterios vigentes del SSoT (un criterio, un caso), corren, y su "
         "evidencia queda en D5 sin quedar en la suite permanente. El caso base del regreso lo pone "
         "el doble: una implementación de referencia en memoria contra la cual se compara el veredicto "
         "del gate real (GATE_NONDETERMINISTIC). El gate no se prueba a sí mismo en producción: se "
         "prueba contra su doble en el ciclo, y un gate cuyo veredicto difiera del doble es ROJO "
         "bloqueante aunque todos los artefactos ajenos estén conformes.",
         "Resuelve A01 de la auditoría externa: definir si el test es efímero o producto y cómo se "
         "prueba el probador.", None, None))
    cur.execute(
        "INSERT INTO criteria VALUES (?,?,?,?,?)",
        ("GATE_DOUBLE_MISMATCH", "PDR-009",
         "el veredicto del gate coincide con el de su doble de referencia en memoria",
         "bloqueante",
         "correr gate y doble sobre el mismo estado y comparar veredictos, por ciclo"))
    cur.execute("INSERT INTO dependencies VALUES ('PDR-009','P6','autoriza')")
    cur.execute("INSERT INTO dependencies VALUES ('PDR-009','PDR-003','deriva')")


def remediar_a02(conn, cur):
    """A02 · Carrera del grafo: barrera de lectura D7 → P4 con firma estructural."""
    add_flow(cur, 1, "grafo sincronizado", "sha256_hex + fecha_iso", "D7", "P4")
    cur.execute(
        "UPDATE decisions SET decision_txt = decision_txt || ' Barrera de lectura (enmienda A02): el "
        "Agente B (P4.2) no inicia su turno hasta recibir el flujo grafo-sincronizado — la firma "
        "estructural del grafo emitida por P3 tras su sincronización; sin esa firma, el turno se "
        "bloquea (GRAPH_SYNC_STALE), no se lee a medias.' WHERE id = 'PDR-001'")


def remediar_a03(conn, cur):
    """A03 · Cuello de botella humano: SLA de 72 h con decaimiento del flujo, no del sistema."""
    cur.execute(
        "INSERT INTO decisions VALUES (?,?,?,?,?,?,?,?,?)",
        ("PDR-010", "proceso", "SLA de revisión humana: 72 horas, escalado y decaimiento del flujo",
         "accepted", "2026-11-02",
         "Toda entrada de D9 (cola de revisión humana) lleva un SLA de 72 horas. Vencido el plazo sin "
         "resolución del propietario: (1) el conflicto se marca escalado y se re-notifica; (2) el "
         "flujo que dependía de esa resolución decae a estado persistido y el resto del taller sigue "
         "operando con sus otros flujos — el sistema NO se congela entero; (3) el veredicto del ciclo "
         "afectado no puede ser VERDE mientras exista una entrada escalada ligada a él: el trabajo "
         "queda en PAUSA con deuda declarada, no en silencio. El fallback es de flujo, jamás de "
         "verdad: decaer no autoriza a nadie a resolver el conflicto en nombre del humano.",
         "Resuelve A03 de la auditoría externa: un solo conflicto sin respuesta no puede detener el "
         "taller completo.", None, None))
    cur.execute(
        "INSERT INTO criteria VALUES (?,?,?,?,?)",
        ("HUMAN_SLA_EXPIRED", "PDR-010",
         "toda entrada de D9 vencida está escalada, notificada y decae solo su flujo",
         "bloqueante",
         "cruzar la fecha_ingreso + sla de D9 contra el estado del flujo dependiente y el registro de notificaciones"))
    cur.execute("INSERT INTO dependencies VALUES ('PDR-010','D9','autoriza')")
    cur.execute("INSERT INTO dependencies VALUES ('PDR-010','PDR-006','deriva')")
    cur.execute("INSERT INTO dependencies VALUES ('PDR-010','PDR-007','deriva')")


def remediar_a04(conn, cur):
    """A04 · Gate ciego a objeciones: las objeciones entran a P6.1 como insumo obligatorio."""
    set_flow(cur, 3, "objeciones + disenso", "{ objecion }", "P4.3", "P6.1",
             "A04: las objeciones entran al cotejo P6.1, no al gate genérico")
    cur.execute(
        "UPDATE processes SET description = description || ' (Enmienda A04: P6.1 exige las objeciones "
        "de P4.3 como entrada obligatoria del cotejo: sin disenso evaluado no se emite veredicto.)' "
        "WHERE id = 'P6.1'")
    cur.execute(
        "INSERT INTO criteria VALUES (?,?,?,?,?)",
        ("GATE_BLIND_TO_OBJECTIONS", "PDR-002",
         "ningún veredicto se emite sin las objeciones del revisor adversarial evaluadas",
         "bloqueante",
         "cruzar las objeciones registradas del ciclo contra el conjunto de entradas del cotejo P6.1"))


def remediar_ia(conn, cur):
    """IA · Flujo de Impacto y Adaptación para cambios fuera de la documentación."""
    cur.execute(
        "INSERT INTO decisions VALUES (?,?,?,?,?,?,?,?,?)",
        ("PDR-011", "proceso", "Flujo de Impacto y Adaptación de cambios no documentados",
         "accepted", "2026-11-02",
         "Cuando un cambio se sale de la documentación — el hash del código difiere de su contrato "
         "(CONTRACT_DRIFT) o el diff trae estructura que ningún documento vigente autoriza "
         "(CODE_AHEAD_OF_DOCS) — el camino es único y determinista. Paso 1 · PAUSA: el gate bloquea "
         "el commit y emite notificación de pausa al propietario (enmienda F14): nada se integra por "
         "atropello. Paso 2 · Blast radius: consulta determinista del grafo dependencies desde el "
         "SSoT — nodos afectados directos y transitivos del cambio; cada impacto se resuelve o se "
         "declara deuda (IMPACT_UNRESOLVED); nada se descubre tarde ni a mano. Paso 3 · "
         "Clasificación: si una enmienda vigente cubre el cambio, se aplica por transacción atómica "
         "citando el hash esperado; si no lo cubre, entra la rama de Adaptación. Paso 4 · Adaptación: "
         "P1 redacta la enmienda primero (la verdad se escribe antes que el código), la validación "
         "adversarial la discute, P3 regenera los contratos con el escáner AST, el código se "
         "reescribe contra el documento actualizado, P6 re-coteja y P8 firma. Paso 5 · Cierre: "
         "veredicto con acta que cita la evidencia; si el propietario rechaza, el cambio muere en "
         "estado deprecated con deuda declarada, jamás en silencio. Regla que cierra el circuito: "
         "ningún cambio se acomoda editando el SSoT a mano; la única puerta es la transacción "
         "atómica con hash esperado, y saltársela es el defecto IMPACT_FLOW_BYPASSED.",
         "Responde el requisito 4 de la consulta del propietario: el mecanismo cuando el cambio se "
         "sale de la documentación.", None, None))
    cur.execute(
        "INSERT INTO criteria VALUES (?,?,?,?,?)",
        ("IMPACT_FLOW_BYPASSED", "PDR-011",
         "todo cambio no documentado entra por el flujo de Impacto y Adaptación, jamás por edición directa del SSoT",
         "bloqueante",
         "contrastar los cambios aplicados (changesets) contra las enmiendas que los autorizan"))
    cur.execute("INSERT INTO dependencies VALUES ('PDR-011','P1','autoriza')")
    cur.execute("INSERT INTO dependencies VALUES ('PDR-011','P3','autoriza')")
    cur.execute("INSERT INTO dependencies VALUES ('PDR-011','P6','autoriza')")
    cur.execute("INSERT INTO dependencies VALUES ('PDR-011','ADR-006','deriva')")
    cur.execute("INSERT INTO dependencies VALUES ('PDR-011','ADR-010','deriva')")


REMEDIACIONES = [
    ("F00", remediar_f00),
    ("F01", remediar_f01), ("F02", remediar_f02), ("F03", remediar_f03), ("F04", remediar_f04),
    ("F05", remediar_f05), ("F06", remediar_f06), ("F07", remediar_f07), ("F08", remediar_f08),
    ("F09", remediar_f09), ("F10", remediar_f10), ("F11", remediar_f11), ("F12", remediar_f12),
    ("F13", remediar_f13), ("F14", remediar_f14), ("A01", remediar_a01), ("A02", remediar_a02),
    ("A03", remediar_a03), ("A04", remediar_a04), ("IA", remediar_ia),
]


def aplicar(motivo: str, log=print):
    conn = C.connect()
    h0 = C.state_hash(conn)
    log(f"[TX] BEGIN IMMEDIATE · hash de estado inicial: {h0}")
    conn.execute("BEGIN IMMEDIATE")
    # ADR-015: sesión de motor — token TX_OWNER nonce:HMAC no adivinable y
    # reafirmación del sello de procedencia; el guard total exige el token.
    C.sellar_app_id(conn)
    conn.execute("UPDATE ssot_meta SET value=? WHERE key='TX_OWNER'", (C.nuevo_token_tx(),))
    try:
        cur = conn.cursor()
        n = 0
        for fid, fn in REMEDIACIONES:
            fn(conn, cur)
            n += 1
            log(f"[TX]   remediación {fid} aplicada · {fn.__doc__.strip().splitlines()[0]}")
        h1 = C.state_hash(conn)
        cur.execute(
            "INSERT INTO changesets (ts, motivo, state_hash_before, state_hash_after, cambios, estado) "
            "VALUES (datetime('now'), ?, ?, ?, ?, 'aplicado')",
            (motivo, h0, h1, n))
        cur.execute("UPDATE ssot_meta SET value = ? WHERE key = 'GLOBAL_STATE_HASH'", (h1,))
        conn.execute("UPDATE ssot_meta SET value='' WHERE key='TX_OWNER'")
        conn.commit()
        log(f"[TX] COMMIT · {n} remediaciones · hash de estado final: {h1}")
        C.checkpoint_cerrado(conn)
        return h0, h1, n
    except Exception as exc:
        conn.rollback()
        h_r = C.state_hash(conn)
        log(f"[TX] ROLLBACK TOTAL ({type(exc).__name__}: {exc})")
        log(f"[TX] hash tras rollback: {h_r}")
        log(f"[TX] ¿estado intacto? {'SÍ — nada se aplicó a medias' if h_r == h0 else 'NO — CORRUPCIÓN'}")
        try:
            # Guard total (ADR-015): el abort se registra con sesión propia.
            C.abrir_sesion_escritura(conn)
            conn.execute("INSERT INTO changesets (ts, motivo, state_hash_before, state_hash_after, cambios, estado) "
                         "VALUES (datetime('now'), ?, ?, ?, 0, 'abortado')", (f"ABORT: {exc}", h0, h0))
            C.cerrar_sesion_escritura(conn)
        finally:
            C.checkpoint_cerrado(conn)
        raise


def demo_rollback():
    """Prueba adversarial del Hacker: mutaciones + FK rota; el motor debe abortar todo."""
    conn = C.connect()
    h0 = C.state_hash(conn)
    print("[DEMO] Intento de corrupción: mutar D1, deprecar el átomo 'veredicto', crear proceso fantasma")
    print("       e insertar un criterio colgando de ADR-999 (decisión que no existe).")
    print(f"[DEMO] hash antes del intento: {h0}")
    conn.execute("BEGIN IMMEDIATE")
    try:
        cur = conn.cursor()
        cur.execute("UPDATE stores SET name = name || ' — MUTADO' WHERE id = 'D1'")
        cur.execute("UPDATE elements SET estado = 'deprecated' WHERE id = 'veredicto'")
        cur.execute("INSERT INTO processes VALUES ('PX', NULL, 1, 'Proceso fantasma', 'no debe existir', NULL)")
        cur.execute("INSERT INTO criteria VALUES ('FK_ROTA','ADR-999','criterio huérfano deliberado','bloqueante','nunca')")
        conn.commit()
        print("[DEMO] ¡FALLO DEL SISTEMA: el commit maligno pasó!")
    except Exception as exc:
        conn.rollback()
        h_r = C.state_hash(conn)
        print(f"[DEMO] El motor abortó el cambio completo: {type(exc).__name__}: {exc}")
        print(f"[DEMO] hash tras rollback : {h_r}")
        print(f"[DEMO] ¿estado intacto (hash idéntico al original)? {'SÍ — transacción atómica demostrada' if h_r == h0 else 'NO'}")
        mutado = conn.execute("SELECT name FROM stores WHERE id='D1'").fetchone()[0]
        veredicto = conn.execute("SELECT estado FROM elements WHERE id='veredicto'").fetchone()[0]
        fantasmas = conn.execute("SELECT COUNT(*) FROM processes WHERE id='PX'").fetchone()[0]
        fk = conn.execute("SELECT COUNT(*) FROM criteria WHERE code='FK_ROTA'").fetchone()[0]
        print(f"[DEMO]   D1.name          = {mutado!r} (sin ' — MUTADO')")
        print(f"[DEMO]   elements.veredicto = {veredicto!r} (sigue active)")
        print(f"[DEMO]   procesos fantasma  = {fantasmas} · criterios 'FK_ROTA' = {fk}")
        # Guard total (ADR-015): el registro del abort entra con sesión propia.
        C.abrir_sesion_escritura(conn)
        conn.execute("INSERT INTO changesets (ts, motivo, state_hash_before, state_hash_after, cambios, estado) "
                     "VALUES (datetime('now'), 'DEMO adversarial del Hacker: FK rota', ?, ?, 0, 'abortado')", (h0, h0))
        C.cerrar_sesion_escritura(conn)
    finally:
        C.checkpoint_cerrado(conn)


def main():
    ap = argparse.ArgumentParser(description="Transacción atómica de remediación del TGD")
    ap.add_argument("--motivo", default="Remediación de auditoría: 14 fallos + 4 fallas + 2 decisiones de diseño (TGD_06)")
    ap.add_argument("--expect-hash", default=None,
                    help="hash de estado que vio el agente; si difiere del actual, STATE_OUTDATED y no se toca nada")
    ap.add_argument("--demo-rollback", action="store_true",
                    help="inyecta una FK rota deliberada y demuestra el rollback total")
    args = ap.parse_args()
    if args.demo_rollback:
        demo_rollback()
        return
    if args.expect_hash:
        conn = C.connect()
        h_actual = C.state_hash(conn)
        C.checkpoint_cerrado(conn)
        if h_actual != args.expect_hash:
            print(f"[TX] STATE_OUTDATED · el agente trabajó sobre el hash {args.expect_hash}")
            print(f"[TX] estado actual de la base              : {h_actual}")
            print("[TX] guardado RECHAZADO: la DB cambió mientras el agente trabajaba. "
                  "Re-leer por Truth-MCP y reintentar (criterio STATE_OUTDATED, ADR-010).")
            sys.exit(3)
    aplicar(args.motivo)


if __name__ == "__main__":
    main()
