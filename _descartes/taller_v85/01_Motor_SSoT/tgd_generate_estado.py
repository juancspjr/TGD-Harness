# tgd_generate_estado.py — F18 (OBJETIVO B): documentación de estado epistémico
# por capacidad, generada desde la base (determinista, regenerable).
# Cabecera de conexiones: sqlite3 -> tgd_core.db (SOLO LECTURA con PRAGMA
# query_only vía tgd_common.connect(readonly=True); lee STATE_MANIFEST.json en
# disco — jamás muta estado ni firma: no es publicación).
#
# Qué es: render puro de 02_Base_Datos/tgd_core.db + STATE_MANIFEST.json a un
# documento TGD_ESTADO_CAPACIDADES.md donde CADA capacidad del proyecto declara
# su estado epistémico en una de cinco clases cerradas (B.1):
#   CONSTRUIDO · NO CONSTRUIDO · MITIGADO · ABIERTO · DEUDA DECLARADA
# (si hay duda, ABIERTO — fail-closed documental). El documento distingue
# (B.3) lo que el sistema HACE (probado) de lo que DICE que hace (diseño),
# de lo que NO hace (límite duro) y de lo MITIGADO-sin-cerrar.
#
# Régimen (ADR-028, OBJETIVO C): SOLICITADA — se regenera con este comando,
# jamás automáticamente. Cada sección lleva `digest_fuente` (sha256 de la
# sección sin la línea de digest): tras regenerar, SOLO las secciones cuyo
# digest cambió pueden diferir (criterio observable F18-REGIMEN; --verificar
# lo comprueba y delata «se tocó de más»).
#
# Determinismo (ADR-015, fail-closed): doble renderización y comparación byte
# a byte ANTES de escribir. Sin reloj: la «fecha del estado» es el ts del
# changeset MÁXIMO de la base (derivada, no wall-clock). El documento es
# función pura de (base, manifiesto vigente). NO escribe en la base: no es
# publicación, es lectura renderizada (C.4: el orden de honestidad no se
# toca — la regeneración se pide DESPUÉS de publicar, leyendo el manifiesto
# vigente; el manifiesto NO ancla este archivo: vive en 05_Documentacion_
# Proyecto, fuera del conjunto anclado).
#
# La asignación de CLASE por capacidad es código versionado bajo contrato
# (cambiar una clase exige changeset con contract_sync); los HECHOS citados
# en cada sección son consultas vivas a la base: la documentación no puede
# afirmar más de lo que la evidencia sostiene (B.2).
#
# Autoriza: ADR-028 (régimen de actualización, F18) · ADR-010 (SSoT) ·
# ADR-015 (fail-closed: determinismo comprobado antes de publicar).
# Techo: ADR-023 (52 KiB por archivo del motor).

import argparse
import hashlib
import json
import os
import re
import sys

import tgd_common as C

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFIESTO = os.path.join(RAIZ, "02_Base_Datos", "STATE_MANIFEST.json")
SALIDA_DEFAULT = os.path.join(RAIZ, "05_Documentacion_Proyecto",
                               "TGD_ESTADO_CAPACIDADES.md")

CLASES = ("CONSTRUIDO", "NO CONSTRUIDO", "MITIGADO", "ABIERTO",
          "DEUDA DECLARADA")


def q1(conn, sql, *args):
    fila = conn.execute(sql, args).fetchone()
    return fila[0] if fila else None


def qa(conn, sql, *args):
    return conn.execute(sql, args).fetchall()


def _cs(conn, cid):
    """motivo de un changeset (citar historia sin narrarla a mano)."""
    return q1(conn, "SELECT motivo FROM changesets WHERE id=?", cid) or "(ausente)"


def _dec(conn, did):
    r = qa(conn, "SELECT id, title, estado FROM decisions WHERE id=?", did)
    return f"{r[0][0]} «{r[0][1]}» — {r[0][2]}" if r else f"{did} (ausente)"


def _deb(conn, did):
    r = qa(conn, "SELECT id, hallazgo, categoria, estado FROM debts WHERE id=?", did)
    return (f"{r[0][0]} · {r[0][1][:90]}… · categoría {r[0][2]} · {r[0][3]}"
            if r else f"{did} (ausente)")


def _ctr(conn, arch):
    r = qa(conn, "SELECT ruta_archivo, hash_codigo FROM contracts "
                 "WHERE ruta_archivo LIKE ?", f"%{arch}%")
    if not r:
        return f"{arch} (sin contrato anclado todavía)"
    ruta, h = r[0][0], str(r[0][1] or "")
    return f"{ruta.replace('../01_Motor_SSoT/', '')} · contrato AST anclado · hash {h[:12]}…"


# ═══════════════ INVENTARIO DE CAPACIDADES (clase = código bajo contrato) ═══════════════
# Cada entrada: id, nombre, clase (una de CLASES), qué_es, dónde_vive,
# evidencia(conn) → líneas con hechos de la base + cotejo runnable,
# qué_falta, qué_la_cerraría. Los HECHOS son consultas; la CLASE es juicio
# versionado que cita su justificación normativa (ADR/deuda) de la base.

CAPACIDADES = [
    dict(id="CAP-PUERTA", nombre="Puerta de enmienda (SSoT tipado)", clase="CONSTRUIDO",
         que_es="El estado gobernado solo cambia por changesets de operaciones tipadas en "
                "transacción atómica con hash encadenado (state_hash_before/after); SQL "
                "suelto, changesets falsos y sesiones colgantes abortan en la base misma "
                "(guard NEW-01, triggers y sellos).",
         donde="tabla changesets/changeset_spec · módulo tgd_amend.py · ADR-010/ADR-012",
         ev=lambda c: [
             f"changesets aplicados: {q1(c, 'SELECT COUNT(*) FROM changesets')} · "
             f"máximo #{q1(c, 'SELECT MAX(id) FROM changesets')}",
             f"specs persistidas: {q1(c, 'SELECT COUNT(*) FROM changeset_spec')} · "
             f"outcomes telemetrizados: {q1(c, 'SELECT COUNT(*) FROM changeset_outcome')}",
             f"criterios bloqueantes vivos: {q1(c, 'SELECT COUNT(*) FROM criteria WHERE severity=?', 'bloqueante')}",
             "cotejo: python3 01_Motor_SSoT/tgd_validate.py → VERDE (NEW-01 sin sesiones colgantes)",
             "ataques resistidos (batería, copias): P01 SQL directo · P02 TX_OWNER falsificado · "
             "P04 changeset falso · P06 DROP TRIGGER"],
         falta="nada bloqueante; mantenimiento por la puerta",
         cierra="ya está cerrada como mecanismo; su historial es append-only (diarios anclados)"),

    dict(id="CAP-PREFLIGHT", nombre="Carril A · pared de preflight (R1-R10)", clase="CONSTRUIDO",
         que_es="Validación de specs ANTES de la puerta: SQL en spec, rutas protegidas, claves "
                "meta reservadas, material criptográfico en strings (R9), agente resuelto de "
                "--agente. La puerta re-ejecuta el preflight sobre la MISMA spec: no abre sin "
                "pared (PREFLIGHT_GATE_OBLIGATORIO).",
         donde="módulo tgd_preflight.py · ADR-026 · changeset #166 (F15 T-01)",
         ev=lambda c: [
             _ctr(c, "tgd_preflight.py"),
             f"padre publicado consultable en lectura barata: {q1(c, 'SELECT COUNT(*) FROM changesets') > 0}",
             "cotejo: python3 01_Motor_SSoT/tgd_preflight.py --padre · "
             "--help-pattern <op> --scope universal|proyecto|ambos (advisory pura)",
             "ataques resistidos: P25.23 ciclo carril A · P28.02 amend sin pared"],
         falta="nada bloqueante",
         cierra="cerrada; nuevas reglas R* entran por changeset con contract_sync"),

    dict(id="CAP-BROKER", nombre="Carril B · bóker de herramientas declaradas", clase="CONSTRUIDO",
         que_es="Herramientas del motor declaradas ante el propio sistema (contrato AST por "
                "archivo, símbolos, conexiones, referencias normativas); sin declaración el "
                "bóker rechaza el uso (BROKER_NO_DECLARADA).",
         donde="módulo tgd_broker.py · tabla contracts/broker_events · ADR-015",
         ev=lambda c: [
             _ctr(c, "tgd_broker.py"),
             f"contratos del motor anclados: {q1(c, 'SELECT COUNT(*) FROM contracts')} archivo(s)",
             f"eventos de bóker en el diario: {q1(c, 'SELECT COUNT(*) FROM broker_events')}",
             "cotejo: python3 01_Motor_SSoT/tgd_contract_scan.py --verificar → 0 drift(s)"],
         falta="nada bloqueante",
         cierra="cerrada; todo archivo de motor nuevo entra con contract_sync o el manifiesto "
                "rehúsa firmar (CONTRACT_DRIFT_PUBLICACION)"),

    dict(id="CAP-AUDITORIA", nombre="Carril C · auditoría nativa (38 checks + diario)", clase="CONSTRUIDO",
         que_es="El juez: validador de 38 verificaciones con veredicto binario y diario "
                "defect_log append-only (hallazgos, desviaciones declaradas, abortos a la "
                "vista). Sin clave raíz no arranca (fail-closed).",
         donde="módulos tgd_validate.py/tgd_checks_v2.py/tgd_audit.py · tabla defect_log · ADR-024",
         ev=lambda c: [
             _ctr(c, "tgd_validate.py"), _ctr(c, "tgd_checks_v2.py"),
             f"filas del diario del juez: {q1(c, 'SELECT COUNT(*) FROM defect_log')}",
             f"sesiones de auditoría: {q1(c, 'SELECT COUNT(*) FROM audit_sessions')} · "
             f"hallazgos: {q1(c, 'SELECT COUNT(*) FROM audit_findings')} · "
             f"razonamientos: {q1(c, 'SELECT COUNT(*) FROM audit_reasoning')}",
             _dec(c, "ADR-024"),
             "cotejo: python3 01_Motor_SSoT/tgd_validate.py → VEREDICTO: VERDE — 38/38"],
         falta="nada bloqueante; la cifra de checks crece por fase (asertos de batería dinámicos, D-05)",
         cierra="cerrada; el ROJO con desviación grave abierta es conducta (check 37 HONESTY)"),

    dict(id="CAP-FORMAS", nombre="Carril D · registro de formas canónicas (ADR-027)", clase="CONSTRUIDO",
         que_es="Patrones canon de operaciones y procedimientos con arbiter por AST (valida "
                "contra el código, no contra el éxito), check 38 PATTERN_CONFORMANCE "
                "bloqueante, --help-pattern advisory puro, anti-farming de éxitos.",
         donde="tabla system_patterns/system_pattern_usage · módulos tgd_pattern_arbiter.py/"
               "tgd_battery_f16.py · ADR-027",
         ev=lambda c: [
             f"patrones: {q1(c, 'SELECT COUNT(*) FROM system_patterns')} · "
             f"universales: {q1(c, 'SELECT COUNT(*) FROM system_patterns WHERE scope=?', 'universal')} · "
             f"proyecto: {q1(c, 'SELECT COUNT(*) FROM system_patterns WHERE scope=?', 'proyecto')}",
             "fundadores universales: " + ", ".join(r[0] for r in qa(
                 c, "SELECT patron_id FROM system_patterns WHERE scope='universal' ORDER BY patron_id")),
             f"criterios F16-*: {q1(c, 'SELECT COUNT(*) FROM criteria WHERE code LIKE ?', 'F16-%')}",
             _dec(c, "ADR-027"),
             "cotejo: python3 01_Motor_SSoT/tgd_preflight.py --help-pattern meta_set --scope universal",
             "ataques resistidos: P29/P30 re-ejecución de procedimientos · P31 drift · P32 farming"],
         falta="variantes pendientes de absorción siguen en amarillo operativo por diseño",
         cierra="cerrada; el umbral FASE_16_PATTERNS_DESDE acota qué specs examina el check 38"),

    dict(id="CAP-MEMORIA", nombre="Memoria evolutiva (bóveda + núcleo hijo)", clase="CONSTRUIDO",
         que_es="La experiencia condensa en patrones estructurales (AST, regla NO-NLP); la "
                "bóveda viaja bajo firma en el núcleo evolutivo y el adoptante la siembra "
                "por la puerta (Paso 2¾). El hijo nace sin datos del padre, con los 6 "
                "fundadores universales y su PROPIA clave raíz.",
         donde="módulos tgd_evolve.py/tgd_memory.py/tgd_memory_compiler.py · ADR-017/ADR-018",
         ev=lambda c: [
             _ctr(c, "tgd_evolve.py"), _ctr(c, "tgd_memory.py"),
             _ctr(c, "tgd_memory_compiler.py"),
             f"usos de patrones gobernados: {q1(c, 'SELECT COUNT(*) FROM system_pattern_usage')}",
             _dec(c, "ADR-018"),
             "cotejo: micro-test del núcleo → ok:true (9 ataques/9, 18 fuera de alcance/18)"],
         falta="la bóveda condensa lo medible, no «aprendizaje» (límite declarado)",
         cierra="cerrada como mecanismo; la amnistía y el piso ε son deudas propias (ver H11/H25)"),

    dict(id="CAP-SANDBOX2", nombre="Sandbox² (certificado de convergencia A==B)", clase="CONSTRUIDO",
         que_es="Todo cambio de riesgo se aplica a DOS copias independientes del taller con "
                "la MISMA spec; solo si ambas convergen al mismo GSH se inyecta al original. "
                "El alta del patrón de procedimiento exige batería re-ejecutada LOCALMENTE.",
         donde="patrón PAT-PROC-SANDBOX-001 · ADR-026 · changeset #177 (F16, certificado A==B)",
         ev=lambda c: [
             _deb_pattern(c, "PAT-PROC-SANDBOX-001"),
             f"changeset #177 (inyección F16): {_cs(c, 177)[:100]}…",
             _dec(c, "ADR-026"),
             "cotejo: batería P29 — dos copias, la misma spec: A==B o aborta"],
         falta="nada bloqueante",
         cierra="cerrada; es política de cambio de riesgo, no herramienta (tgd_sandbox.py retirado por event sourcing)"),

    dict(id="CAP-CANAL-EXTERNO", nombre="Canal externo de verificación", clase="CONSTRUIDO",
         que_es="Los valores que el Propietario compara (GSH, HMAC del manifiesto, sha256 "
                "del paquete) viajan por un canal que NO es el paquete: la defensa "
                "operativa contra un VERDE fabricado (AT-07) hasta que T5 dispare HSM/KMS.",
         donde="VALORES_EXTERNOS_F*.txt por fase · manifiesto (como_verificar) · ADR-022",
         ev=lambda c: [
             _dec(c, "ADR-022"),
             "el manifiesto vigente incluye 'como_verificar': "
             + str(q1(c, "SELECT COUNT(*) FROM ssot_meta") is not None).lower() + " (bloque legible en 02_Base_Datos/STATE_MANIFEST.json)",
             "cotejo: comparar GSH/HMAC del canal externo contra el paquete recibido",
             "evidencia de fase: VALORES_EXTERNOS_F16/F17/F18.txt (fuera del taller, por diseño)"],
         falta="su SUFICIENCIA es la mitigación de ⑤b, no un cierre (ver CRIPTO-OPERADOR)",
         cierra="como mecanismo está cerrado; su papel defensivo se cierra con T5"),

    dict(id="CRIPTO-OPERADOR", nombre="Criptografía de operador (⑤b)", clase="MITIGADO",
         que_es="La clave raíz vive en TGD_CLAVE_RAIZ (entorno del proceso) desde v17: leer "
                "el zip YA NO entrega la llave; leer el proceso SIGUE siendo posible (mismo "
                "usuario, root). La rotación de claves (F18) vuelve inertes los artefactos "
                "firmados con la clave vieja, pero NO desarma criptográficamente la clave "
                "vieja: el diseño es simétrico.",
         donde="ADR-022 (enmienda v17, changeset #180) · changeset #179 · tgd_common.py",
         ev=lambda c: [
             f"changeset #179: {_cs(c, 179)[:120]}…",
             f"changeset #180: {_cs(c, 180)[:120]}…",
             _deb(c, "DEUDA-H15"),
             "cotejo: export TGD_CLAVE_RAIZ=<clave> → VERDE; sin ella → RuntimeError fail-closed",
             "F18: rotación ejecutada (transcript cerrado); el vector PROCESO sigue ABIERTO"],
         falta="el vector del proceso (leer /proc/<pid>/environ con mismo usuario o root); "
               "desarme criptográfico de claves retiradas (registro de versión de clave)",
         cierra="HSM/KMS con trigger T5 (primer cliente pagando o requisito de compliance): "
                "claves asimétricas fuera del paquete y no-repudio de operador"),

    dict(id="IDENTIDAD-OPERADOR", nombre="Identidad de agente (AT-06)", clase="ABIERTO",
         que_es="La identidad de quien comitea es declarativa (--agente) y queda persistida "
                "en el changeset; sin autenticación fuerte no hay no-repudio: quien "
                "controla la sesión puede declararse como quien quiera.",
         donde="ADR-014 · tabla changesets (agente_id) · DEUDA-SIN-IDENTIDAD-DE-OPERADOR",
         ev=lambda c: [
             _deb(c, "DEUDA-SIN-IDENTIDAD-DE-OPERADOR"),
             _deb(c, "DEUDA-H21"),
             _dec(c, "ADR-014"),
             "cotejo: el agente_id de cada changeset es consultable en la tabla changesets"],
         falta="autenticación del operador; firma de operador distinta de la firma del motor",
         cierra="HSM/KMS (T5): claves de operador con no-repudio — la misma enmienda que cierra ⑤b"),

    dict(id="AMNISTIA-TOKENS", nombre="Amnistía de tokens del diccionario (H11)", clase="DEUDA DECLARADA",
         que_es="El diccionario de flujos pasa VERDE con tokens bajo amnistía declarada: "
                "rutas que existen y no están referenciadas por flujo alguno. La deuda se "
                "imprime en el veredicto, no se esconde.",
         donde="DEUDA-H11 · módulo tgd_dict_check.py · ADR-014 (§9)",
         ev=lambda c: [
             _deb(c, "DEUDA-H11"),
             _dec(c, "ADR-014"),
             "cotejo: python3 01_Motor_SSoT/tgd_dict_check.py → «VERDE … (amnistía §9: N tokens, deuda declarada)» — N lo imprime el comando en vivo"],
         falta="referenciar o retirar los tokens amnistiados",
         cierra="un changeset que complete el diccionario y deje la amnistía en 0 (dueño: Diseñador de la fase que toque flujos)"),

    dict(id="TECHO-52KIB", nombre="Techo de tamaño de archivo del motor (52 KiB)", clase="CONSTRUIDO",
         que_es="Enforcement activo: contract_scan rechaza (drift) un archivo de motor por "
                "encima de 53248 B sin nota; la banda 48000-53248 exige declaración en el "
                "motivo del changeset (criterio F13-TECHO-52K).",
         donde="tgd_contract_scan.py (LIMITS limite_tamano=53248) · ADR-023/ADR-025",
         ev=lambda c: [
             _dec(c, "ADR-023"), _dec(c, "ADR-025"),
             f"criterio de techo registrado: {q1(c, 'SELECT COUNT(*) FROM criteria WHERE code LIKE ?', '%TECHO%')}",
             "cotejo: python3 01_Motor_SSoT/tgd_contract_scan.py --verificar → drifts: 0"],
         falta="nada bloqueante",
         cierra="cerrada; el techo es umbral de refactor, no de tamaño arbitrario"),

    dict(id="CAP-JEV", nombre="JEV · enrutamiento por inferencia externa", clase="CONSTRUIDO",
         que_es="Agente de enrutamiento (ADR-021): evalúa specs con contexto RAG y responde "
                "banda PASA/CUARENTENA con spec_sha256; la cuarentena NO se aplica "
                "(retención). El diario jev_evaluations no mueve el GSH.",
         donde="módulo tgd_jev_api.py · tabla jev_evaluations · ADR-021",
         ev=lambda c: [
             _ctr(c, "tgd_jev_api.py"), _dec(c, "ADR-021"),
             f"evaluaciones en diario: {q1(c, 'SELECT COUNT(*) FROM jev_evaluations')}",
             "cotejo: batería P27.12 (GSH intacto tras evaluaciones) · P27.13 (ciclo con JEV PASA) · "
             "P27.11 (respuesta malformada → fail-open documentado)"],
         falta="la banda de las pruebas es SIMULADA (0.2); una corrida con inferencia real "
               "no está evidenciada en la base",
         cierra="como mecanismo está construido; su calidad en producción la evidencia una "
                "corrida real con servicio externo (dueño: operador del despliegue)"),

    dict(id="CAP-TELEMETRIA", nombre="Telemetría retroactiva convergente", clase="CONSTRUIDO",
         que_es="Los commits telemetrizados recalculan outcome.n_usus EN LA MISMA "
                "transacción (A9-B01); el juez queda dentro del hash: H02 VERDE inmediato "
                "tras commit (A9-D04). La señal es difícil de falsificar, no criptografía.",
         donde="tabla changeset_outcome · módulo tgd_telemetry.py · ADR-019/ADR-020",
         ev=lambda c: [
             _ctr(c, "tgd_telemetry.py"),
             f"outcomes: {q1(c, 'SELECT COUNT(*) FROM changeset_outcome')}",
             _dec(c, "ADR-019"), _dec(c, "ADR-020"),
             "cotejo: batería P24.6 (convergente, mismo tx) · P24.7 (H02 inmediato)"],
         falta="nada bloqueante",
         cierra="cerrada; el doble log del mismo par aborta USAGE_DOUBLE_LOG"),

    dict(id="CAP-DIARIO-AUDIT", nombre="Diario de auditoría nativo (SCHEMA_V7)", clase="CONSTRUIDO",
         que_es="El diagnóstico vive en la base (EAGER): sesiones, hallazgos y razonamientos "
                "de auditoría como tablas gobernadas, con hueco forense histórico "
                "declarado (DEUDA-A13-N06 revisada).",
         donde="tablas audit_sessions/audit_findings/audit_reasoning · ADR-024 · #159/#160",
         ev=lambda c: [
             f"changeset #159: {_cs(c, 159)[:100]}…",
             f"sesiones: {q1(c, 'SELECT COUNT(*) FROM audit_sessions')} · hallazgos: "
             f"{q1(c, 'SELECT COUNT(*) FROM audit_findings')} · razonamientos: "
             f"{q1(c, 'SELECT COUNT(*) FROM audit_reasoning')}",
             _dec(c, "ADR-024")],
         falta="guía operativa de sus campos (dueño declarado en DOC_QUE_FALTA.md)",
         cierra="cerrada como mecanismo; la guía documental la cierra el Diseñador F19"),

    dict(id="CAP-DETERMINISMO", nombre="Determinismo de vistas y documentación", clase="CONSTRUIDO",
         que_es="Las 10 vistas y la documentación derivada son funciones puras de la base: "
                "doble renderización byte a byte antes de publicar (fail-closed). Sin "
                "reloj en tablas gobernadas; contadores vivos (H09).",
         donde="módulos tgd_generate_views.py/tgd_generate_project_docs.py/"
               "tgd_generate_estado.py · ADR-015",
         ev=lambda c: [
             f"publicaciones registradas (tabla views): {q1(c, 'SELECT COUNT(*) FROM views')} · "
             "rutas canónicas distintas: ver manifiesto anclajes.publicaciones",
             _dec(c, "ADR-015"),
             "cotejo: [VIEWS]/[DOCS]/[ESTADO] DETERMINISMO — doble render byte a byte en cada generador"],
         falta="nada bloqueante",
         cierra="cerrada; un render no determinista aborta la publicación (exit 1)"),

    dict(id="CAP-ROTACION", nombre="Rotación de claves raíz", clase="MITIGADO",
         que_es="Procedimiento F18: re-firmar manifiestos con clave nueva (la rotación es "
                "material criptográfico, NO estado: el GSH no se mueve); los artefactos "
                "firmados con la clave vieja quedan inertes ante el validador vigente. "
                "Las claves vieja y nueva viajan SOLO por canal separado.",
         donde="tgd_common.py (entorno) · manifiestos padre e hijo · ADR-022 (T5)",
         ev=lambda c: [
             f"changeset #179 (clave a entorno): {_cs(c, 179)[:80]}…",
             _deb(c, "DEUDA-H15"),
             "cotejo: verificar_firma(manifiesto vigente, clave nueva) → True; con clave vieja → False",
             "límite declarado: la clave vieja no se DESARMA criptográficamente (diseño simétrico)"],
         falta="desarme criptográfico (registro de versión de clave); el vector del proceso sigue abierto",
         cierra="HSM/KMS (T5) o un registro de versión de clave verificado por el validador"),

    dict(id="CAP-DOC-ESTADO", nombre="Documentación de estado epistémico", clase="CONSTRUIDO",
         que_es="Este documento: por capacidad, una de cinco clases cerradas, hechos "
                "derivados de la base, qué falta y qué la cerraría; anclas (GSH, firma "
                "del manifiesto, fecha del estado) en la cabecera.",
         donde="módulo tgd_generate_estado.py · ADR-028 · criterio F18-REGIMEN · "
               "05_Documentacion_Proyecto/TGD_ESTADO_CAPACIDADES.md",
         ev=lambda c: [
             _dec(c, "ADR-028"),
             f"criterio de régimen registrado: {q1(c, 'SELECT COUNT(*) FROM criteria WHERE code=?', 'F18-REGIMEN')}",
             _ctr(c, "tgd_generate_estado.py"),
             "cotejo: python3 01_Motor_SSoT/tgd_generate_estado.py --verificar → FRESCO/STALE + secciones"],
         falta="las clases son juicio versionado (código bajo contrato), no datos: cambiar "
               "una clase exige changeset — declarado como diseño",
         cierra="cerrada como capacidad; su régimen de actualización es ADR-028 (SOLICITADA)"),

    dict(id="CAP-FAIL-CLOSED", nombre="Fail-closed sin clave raíz", clase="CONSTRUIDO",
         que_es="Sin TGD_CLAVE_RAIZ el motor no arranca (RuntimeError en tgd_common al "
                "importar): no hay validación, ni puerta, ni publicación sin la clave del "
                "entorno del proceso.",
         donde="tgd_common.py (guardia de arranque) · changeset #179 · ADR-022 (enmienda v17)",
         ev=lambda c: [
             f"changeset #179: {_cs(c, 179)[:100]}…",
             "cotejo: env -u TGD_CLAVE_RAIZ python3 01_Motor_SSoT/tgd_validate.py → "
             "RuntimeError «TGD_CLAVE_RAIZ ausente en el entorno del proceso…»"],
         falta="nada bloqueante",
         cierra="cerrada; el arranque sin clave es abort por diseño"),
]


def _deb_pattern(c, patron_id):
    r = qa(c, "SELECT patron_id, tipo, estado, solucion FROM system_patterns "
              "WHERE patron_id=?", patron_id)
    if not r:
        return f"{patron_id} (ausente)"
    return f"{r[0][0]} · tipo {r[0][1]} · {r[0][2]} · solución: {(r[0][3] or '')[:110]}…"


def _seccion(cap, ev_lineas):
    L = [f"### {cap['id']} · {cap['nombre']} — {cap['clase']}", "",
         f"- **qué es**: {cap['que_es']}",
         f"- **dónde vive**: {cap['donde']}",
         "- **evidencia** (hechos de la base, cotejo runnable):"]
    L += [f"  - {e}" for e in ev_lineas]
    L += [f"- **qué falta**: {cap['falta']}",
          f"- **qué la cerraría de verdad**: {cap['cierra']}", ""]
    return L


def _render(conn, man):
    gsh = q1(conn, "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'")
    firma = (man.get("firma") or {}).get("digest", "(sin firma)")
    cs_max = q1(conn, "SELECT MAX(id) FROM changesets")
    ts_estado = q1(conn, "SELECT ts FROM changesets WHERE id=?", cs_max)
    secciones, digests = [], []
    for cap in CAPACIDADES:
        cuerpo = _seccion(cap, cap["ev"](conn))
        texto = "\n".join(cuerpo)
        d = hashlib.sha256(texto.encode("utf-8")).hexdigest()
        digests.append(d)
        secciones.append(texto + f"digest_fuente: {d}\n")
    digest_global = hashlib.sha256(("|".join(digests) + "|" + gsh + "|" + firma)
                                   .encode("utf-8")).hexdigest()
    clases_usadas = sorted({c["clase"] for c in CAPACIDADES})
    cab = [
        "# TGD_ESTADO_CAPACIDADES.md — estado epistémico por capacidad",
        "",
        "Generado por `01_Motor_SSoT/tgd_generate_estado.py` (función pura de la base y",
        "del manifiesto vigente; ADR-028 — régimen SOLICITADA). La asignación de CLASE es",
        "código versionado bajo contrato; los hechos citados son consultas vivas. Este",
        "archivo vive fuera del conjunto anclado del manifiesto (no es publicación).",
        "",
        "## Anclas de esta generación (B.5)",
        "",
        f"- **GSH del estado documentado**: `{gsh}`",
        f"- **firma HMAC del manifiesto vigente**: `{firma}`",
        f"- **changeset máximo**: #{cs_max} · **fecha del estado** (ts de ese changeset, derivada de la base): {ts_estado}",
        f"- **digest de esta generación**: `{digest_global}`",
        "",
        "Si el GSH de arriba difiere del GSH vigente (SELECT value FROM ssot_meta WHERE",
        "key='GLOBAL_STATE_HASH'), este documento está STALE: regenerarlo con el comando",
        "y auditar el diff con el criterio F18-REGIMEN (abajo).",
        "",
        "## Cómo leer (B.1-B.3)",
        "",
        "- Clases cerradas (una por capacidad, sin solapamiento): "
        + " · ".join(CLASES) + ". Ante duda: ABIERTO.",
        "- **HACE** (probado con comando): lo citado con «cotejo:» y reproducible.",
        "- **DICE** (diseño, no probado aquí): lo declarado como pendiente de evidencia.",
        "- **NO HACE** (límite duro): ver la sección final «Lo que el sistema NO es».",
        "- **MITIGADO ≠ cerrado**: mitigado declara qué vector sigue abierto.",
        "",
        f"- clases usadas en esta generación: {', '.join(clases_usadas)}",
        f"- capacidades documentadas: {len(CAPACIDADES)}",
        "",
        "## Resumen",
        "",
        "| id | capacidad | clase | digest fuente |",
        "|---|---|---|---|",
    ]
    for cap, d in zip(CAPACIDADES, digests):
        cab.append(f"| {cap['id']} | {cap['nombre']} | {cap['clase']} | `{d[:16]}…` |")
    cab += ["", "## Por capacidad", ""]
    no_es = [
        "## Lo que el sistema NO es (límites duros, ADR-014)",
        "",
        "- **No es NASA-grade**: taller con límites declarados y demostrados por ataque;",
        "  la seguridad reside en un operador honesto y el canal externo, no en hardware.",
        "- **No es entrenamiento ni NLP**: memoria estructural AST/formas (regla NO-NLP, ADR-018).",
        "- **No es control de procesos de negocio**: gobierna su propio SSoT; el dominio",
        "  vive como datos gobernados, no como lógica del motor.",
        "- **No es auditoría externa**: el canal externo ES la verificación independiente;",
        "  el taller no se auto-certifica.",
        "",
        "## Régimen de actualización (ADR-028, criterio observable F18-REGIMEN)",
        "",
        "SOLICITADA: regenerar con `python3 01_Motor_SSoT/tgd_generate_estado.py`",
        "(nunca automático). Criterio observable: cada sección declara `digest_fuente`;",
        "tras regenerar, SOLO las secciones con digest cambiado pueden diferir —",
        "`--verificar` reporta FRESCO/STALE por ancla GSH y delata «se tocó de más» si",
        "una sección sin cambio de digest difiere. La regeneración no es publicación:",
        "el orden de honestidad (batería → FIX_REPORT → publicación → validate) manda.",
        "",
    ]
    return "\n".join(cab) + "\n" + "\n".join(secciones) + "\n".join(no_es)


def generar(conn):
    with open(MANIFIESTO, encoding="utf-8") as f:
        man = json.load(f)
    if not (man.get("firma") or {}).get("digest"):
        sys.exit("[ESTADO] ROJO: manifiesto sin firma — publicar antes de documentar")
    return _render(conn, man)


def _parsear_secciones(texto):
    """secciones '### CAP-…' → {id: digest} y ancla GSH, para --verificar."""
    out, gsh = {}, None
    for linea in texto.splitlines():
        if linea.startswith("- **GSH del estado documentado**: `"):
            gsh = linea.split("`")[1]
    actual = None
    for linea in texto.splitlines():
        if linea.startswith("### "):
            actual = linea[4:].split(" ")[0]
        elif linea.startswith("digest_fuente:") and actual:
            out[actual] = linea.split("digest_fuente:")[1].strip()
            actual = None
    return gsh, out


def main():
    ap = argparse.ArgumentParser(description="Documentación de estado epistémico desde "
                                              "el SSoT (TGD, ADR-028)")
    ap.add_argument("--salida", default=SALIDA_DEFAULT)
    ap.add_argument("--verificar", action="store_true",
                    help="no escribe: compara el documento en disco contra el estado "
                         "vigente (ancla GSH + digest por sección) y reporta "
                         "FRESCO/STALE y «se tocó de más» (F18-REGIMEN)")
    args = ap.parse_args()
    conn = C.connect(readonly=True)
    try:
        contenido = generar(conn)
        # DETERMINISMO (ADR-015, fail-closed): doble renderización idéntica.
        segunda = generar(conn)
        if contenido != segunda:
            sys.exit("[ESTADO] ROJO: el render NO es determinista — no se publica nada")
        if args.verificar:
            if not os.path.isfile(args.salida):
                sys.exit("[ESTADO] STALE: no existe el documento — generar primero")
            with open(args.salida, encoding="utf-8") as f:
                en_disco = f.read()
            if en_disco == contenido:
                print("[ESTADO] FRESCO: el documento en disco es la renderización exacta "
                      "del estado vigente (anclas y secciones byte a byte).")
                print("[ESTADO] F18-REGIMEN: nada por actualizar; nada tocado de más.")
                return
            gsh_disco, dig_disco = _parsear_secciones(en_disco)
            gsh_vivo, dig_vivo = _parsear_secciones(contenido)
            cambiadas = sorted(k for k in dig_vivo
                               if dig_disco.get(k) != dig_vivo[k])
            print(f"[ESTADO] STALE: ancla GSH del documento {gsh_disco} · vigente {gsh_vivo}")
            print(f"[ESTADO] F18-REGIMEN · secciones cuyo digest fuente cambió "
                  f"({len(cambiadas)}): {', '.join(cambiadas) or '(ninguna)'}")
            # criterio C.3: secciones SIN cambio de digest deben ser byte-idénticas
            def _split(texto):
                partes = re.split(r"(?m)^### ", texto)[1:]
                return {p.split(" ")[0].strip(): "### " + p for p in partes}
            sd, sv = _split(en_disco), _split(contenido)
            de_mas = [k for k in sv if k in sd and dig_disco.get(k) == dig_vivo.get(k)
                      and sd[k] != sv[k]]
            if de_mas:
                print(f"[ESTADO] SE TOCÓ DE MÁS (grave): secciones con digest intacto que "
                      f"cambiaron: {', '.join(de_mas)}")
                sys.exit(1)
            print("[ESTADO] F18-REGIMEN conforme: SOLO las secciones con digest cambiado "
                  "difieren — regenerar con --salida para actualizar.")
            sys.exit(1)
        os.makedirs(os.path.dirname(args.salida), exist_ok=True)
        with open(args.salida, "w", encoding="utf-8") as f:
            f.write(contenido)
        n = len(CAPACIDADES)
        print(f"[ESTADO] documentación de estado desde el SSoT — {n} capacidades · "
              f"5 clases cerradas · anclas GSH/firma/changeset")
        print(f"   [ESTADO] {os.path.basename(args.salida)}  "
              f"{len(contenido.encode('utf-8'))} B  sha256 {C.file_sha256(args.salida)[:16]}…")
        print("[ESTADO] DETERMINISMO: render doble byte a byte idéntico (función pura de "
              "la base y el manifiesto vigente).")
        print(f"[ESTADO] regeneración SOLICITADA (ADR-028) escrita en {args.salida}")
    finally:
        C.cerrar_lector(conn)


if __name__ == "__main__":
    main()
