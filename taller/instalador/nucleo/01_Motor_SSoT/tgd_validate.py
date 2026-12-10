#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_validate.py - motor de validacion forense.
# Cabecera de conexiones: sqlite3 -> tgd_core.db (ro; TX_OWNER).
# Autoriza: ADR-006/010/015/017/018.

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C
from tgd_dict_check import parse_composicion
from tgd_checks_v2 import (check_pattern_conformance, check_h01, check_h02, check_f01_v2, check_h06, check_h07,
                           check_h08, check_new01, check_new02, check_new03,
                           check_phase_completion_honesty, check_agents_nucleo, check_impact_evidence)
# Reconciliacion del dataset: en tgd_preflight.py (F13).
from tgd_preflight import check_evidencia_completa
import tgd_obs  # F22-I (ADR-038): checks OBS-1/2/3 (límite F13, precedente PREFLIGHT)
import tgd_connections_check  # F22-M-02 (C09): check 44 CONNECTIONS_DECLARED (límite F13)
import tgd_panel_check  # 62 PANEL-SSOT
import tgd_diagnostic_check  # F22-Q-T04 (Q-T04-09): checks 45/46/47 práctica→gate C07 (límite F13)


def q1(cur, sql, args=()):
    fila = cur.execute(sql, args).fetchone()
    return fila[0] if fila else None


# ── Fase 7.5 (ADR-017): el nombre vive en la base ──

def _bind(cur, clave):
    """Valor activo de un binding de dominio; None si no está sembrado."""
    return C.bindings_activos(cur.connection).get(clave)


def check_f02(cur):
    """F02 · Átomo huérfano: REGLA GENERAL (fase 7.5, ADR-017 paso 5): todo átomo
    usado en composiciones activas debe estar definido en elements. La instancia
    histórica ('clave_caché' como literal cableado) queda eliminada: la regla
    general ya vive en DFD-1 + dict_check (DICT_ATOM_UNDEFINED). Menos código,
    misma matemática, cero dominio cableado."""
    validos = {a for (a,) in cur.execute("SELECT id FROM elements WHERE estado='active'")}
    validos |= {r for (r,) in cur.execute("SELECT DISTINCT registro FROM store_records")}
    validos |= {l for (l,) in cur.execute("SELECT literal FROM domain_literals")}
    huerfanos = []
    for fid, nivel, etiqueta, comp in cur.execute(
            "SELECT id, nivel, etiqueta, composicion FROM flows WHERE estado='active'"):
        comps, lits = parse_composicion(comp)
        for tok in comps + lits:
            if tok not in validos:
                huerfanos.append(f"#{fid} [nivel {nivel}] \"{etiqueta}\": token {tok}")
    ok = not huerfanos
    return ok, ("todo token usado en flujos activos está definido (átomo §7, registro de "
                "almacén o literal del dominio); 0 huérfanos"
                if ok else "tokens usados sin definir: " + "; ".join(sorted(set(huerfanos)))
                + " (regla general DICT_ATOM_UNDEFINED; dict_check la coteja por ruta)")


def check_f03(cur):
    """F03 · Bypass MCP vs Skill. EL VERBO ES LA REGLA (fase 7.5): el vocabulario
    del contrato (MCP, Gate de Absorción) permanece en código; la DECISIÓN que
    lo declara llega por binding (decision_absorcion)."""
    dec = _bind(cur, "decision_absorcion")
    ok = False
    if dec:
        fila = cur.execute(
            "SELECT id FROM decisions WHERE (decision_txt LIKE '%MCP%' OR nota_enmienda LIKE '%MCP%') "
            "AND (decision_txt LIKE '%Gate de Absorción%' OR nota_enmienda LIKE '%Gate de Absorción%') "
            "AND estado='accepted' AND id=?", (dec,)).fetchone()
        ok = fila is not None
    return ok, (f"cerrado: {dec} declara que todo MCP con capacidad pasa por el Gate de Absorción"
                if ok else "agujero abierto: la decisión anclada (binding decision_absorcion) no "
                "obliga a los MCP a pasar el Gate de Absorción (la skill entra por protocolo, "
                "el MCP por la puerta de atrás)")


def check_f04(cur):
    """F04 · Ceguera de GraphFlow: fail-closed declarado. El verbo (GRAPH_SYNC_STALE,
    'todos los tests') es la regla; la decisión y el criterio llegan por binding."""
    dec = _bind(cur, "decision_grafo")
    crit_code = _bind(cur, "criterio_fail_closed")
    ok = False
    if dec and crit_code:
        fila = cur.execute(
            "SELECT id FROM decisions WHERE decision_txt LIKE '%GRAPH_SYNC_STALE%' "
            "AND decision_txt LIKE '%todos los tests%' AND estado='accepted' AND id=?",
            (dec,)).fetchone()
        crit = q1(cur, "SELECT COUNT(*) FROM criteria WHERE code=?", (crit_code,))
        ok = fila is not None and crit >= 1
    return ok, (f"fail-closed declarado en {dec} con criterio {crit_code}: si el grafo no valida, corren TODOS los tests"
                if ok else "la decisión anclada (bindings decision_grafo/criterio_fail_closed) no declara qué pasa si el grafo falla: ante la duda el sistema debe correr más tests, no menos")


def check_f05(cur):
    """F05 · El almacén derivado es reconstruible desde su fuente. Relación pura:
    ambos declaran reconstrucción + arista deriva en el grafo. Nombres por binding."""
    fuente = _bind(cur, "almacen_evidencia")
    derivado = _bind(cur, "almacen_derivado")
    ok = False
    if fuente and derivado:
        d_fuente = q1(cur, "SELECT description FROM stores WHERE id=?", (fuente,))
        d_derivado = q1(cur, "SELECT description FROM stores WHERE id=?", (derivado,))
        dep = q1(cur, "SELECT COUNT(*) FROM dependencies WHERE origen=? AND destino=? "
                      "AND tipo_arista='deriva' AND COALESCE(estado,'active')='active'",
                 (fuente, derivado))
        ok = (bool(d_fuente) and bool(d_derivado)
              and "reconstru" in d_fuente.lower() and "reconstru" in d_derivado.lower()
              and dep >= 1)
    return ok, (f"homologados: {fuente} declara ser fuente única de reconstrucción, {derivado} "
                f"declara reconstruible y el grafo lleva la arista {fuente} -deriva-> {derivado}"
                if ok else f"el almacén derivado ({derivado or 'sin binding'}) no es reconstruible "
                f"100% desde su fuente ({fuente or 'sin binding'}): falta la declaración recíproca "
                "y la arista de derivación en el grafo")


def check_f06(cur):
    """F06 · Despliegue N1: quién llena el registro inicial para el gate de absorción."""
    dec = _bind(cur, "decision_despliegue")
    ok = False
    if dec:
        fila = cur.execute(
            "SELECT id FROM decisions WHERE decision_txt LIKE '%N1%' "
            "AND (decision_txt LIKE '%registro inicial%' OR decision_txt LIKE '%registro de skills%') "
            "AND estado='accepted' AND id=?", (dec,)).fetchone()
        ok = fila is not None
    return ok, (f"definido en {dec}: el registro inicial de skills y decisiones se llena en N0/N1 antes de encender el gate"
                if ok else "la decisión anclada (binding decision_despliegue) no define quién llena el registro de skills/decisiones: gate sin entrada es lámpara sin enchufe")


def check_f07(cur):
    """F07 · Juez vs Gate: quien calcula el veredicto ≠ quien lo firma, con flujos
    activos gate→juez y juez→acta. Relación pura; nodos por binding."""
    gate = _bind(cur, "proceso_gate")
    juez = _bind(cur, "proceso_juez")
    acta = _bind(cur, "almacen_acta")
    ok = False
    if gate and juez and acta:
        a = q1(cur, "SELECT COUNT(*) FROM flows WHERE estado='active' AND origen=? AND destino=?",
               (gate, juez))
        d = q1(cur, "SELECT COUNT(*) FROM flows WHERE estado='active' AND origen=? AND destino=?",
               (juez, acta))
        ok = a >= 1 and d >= 1
    return ok, (f"el juez {juez} existe con sus flujos: {gate} → {juez} (acta sin firmar) y "
                f"{juez} → {acta} (acta firmada). El Gate calcula, el Juez firma"
                if ok else f"flujos del juez incompletos (bindings proceso_gate/proceso_juez/"
                "almacen_acta): el acta la 'firmaría' el propio gate — AUTHOR_EQUALS_JUDGE estructural")


def check_f08(cur):
    """F08 · Escritura ilegal: el registro canónico tiene escritor único y ningún
    flujo ajeno escribe en él. Relación pura; nodos por binding."""
    registro = _bind(cur, "almacen_registro_canonico")
    escritor = _bind(cur, "proceso_escritor_unico")
    if not registro or not escritor:
        return False, ("bindings almacen_registro_canonico/proceso_escritor_unico sin sembrar "
                       "(DOMINIO_SIN_ANCLAR lo reporta NEW-04)")
    ilegales = cur.execute(
        "SELECT nivel, etiqueta, origen FROM flows WHERE estado='active' AND destino=? "
        "AND origen <> ? ORDER BY id", (registro, escritor)).fetchall()
    ok = not ilegales
    det = (f"todas las escrituras a {registro} salen de {escritor} (escritor único respetado)"
           if ok else
           "; ".join(f"[nivel {n}] \"{e}\" ({o} → {registro})" for n, e, o in ilegales)
           + " — escritura fuera del proceso de gobierno documental (DOUBLE_WRITE / LEVEL1_DIRECT_WRITE)")
    return ok, det


def check_f09(cur):
    """F09 · Caja negra de contratos: herramienta exacta (AST) que genera los contratos."""
    import tgd_contract_scan as _SCAN
    _derivas = _SCAN.verificar(cur.connection, C.BASE_DIR, log=lambda *_a, **_k: None)
    n = q1(cur, "SELECT COUNT(*) FROM contracts WHERE generador='ast'")
    ok = n >= 1 and not _derivas
    return ok, (f"{n} contrato(s) generado(s) por tgd_contract_scan.py (AST de Python: ast.parse + walk), con hash de código y refs al Nivel 1"
                if ok else "ADR-003 promete 'contrato generado automáticamente' sin nombrar la herramienta: promesa sin ejecutor es caja negra (0 contratos AST)")


def check_f10(cur):
    """F10 · Huérfano README: el generador del índice dinámico tiene proceso con
    flujo hacia el publicador. Relación pura; nodos por binding."""
    generador = _bind(cur, "proceso_generador_readme")
    publicador = _bind(cur, "proceso_publicador")
    ok = False
    if generador and publicador:
        flujo = q1(cur, "SELECT COUNT(*) FROM flows WHERE estado='active' AND origen=? "
                       "AND destino=?", (generador, publicador))
        ok = flujo >= 1
    return ok, (f"el generador {generador} existe con su flujo {generador} → {publicador} "
                "(README regenerado ingresa al acta/publicación)"
                if ok else "el proceso generador del README (bindings proceso_generador_readme/"
                "proceso_publicador) no tiene su flujo: readme_regenerado cae del cielo")


def check_f11(cur):
    """F11 · Acta sin evidencia: el acta cita la raíz firmada y las entradas de
    evidencia que la respaldan. Relación pura; nodos por binding."""
    acta = _bind(cur, "almacen_acta")
    registro = _bind(cur, "registro_acta")
    ok = False
    if acta and registro:
        comp = q1(cur, "SELECT composicion FROM store_records WHERE store_id=? AND registro=?",
                  (acta, registro))
        ok = bool(comp) and "raiz_firmada" in comp and "entrada_evidencia" in comp
    return ok, (f"el acta ({acta}/{registro}) incluye evidencia ( raiz_firmada + {{ entrada_evidencia }} ): cada veredicto cita la raíz Merkle y las entradas que lo respaldan"
                if ok else "el acta anclada (bindings almacen_acta/registro_acta) no lleva la raíz de la evidencia: un veredicto sin respaldo citado es INDEX_AS_TRUTH")


def check_f12(cur):
    """F12 · Cola humana con almacén: la revisión humana persiste. Nodos por binding."""
    cola = _bind(cur, "almacen_cola_humana")
    ok = False
    if cola:
        d = q1(cur, "SELECT COUNT(*) FROM stores WHERE id=?", (cola,))
        flujo = q1(cur, "SELECT COUNT(*) FROM flows WHERE estado='active' AND destino=?", (cola,))
        ok = d >= 1 and flujo >= 1
    return ok, (f"el almacén {cola} (cola de revisión humana) existe con flujos que lo alimentan"
                if ok else "la cola de revisión humana (binding almacen_cola_humana) no tiene almacén: los conflictos no persisten en ningún sitio (HUMAN_REVIEW_PENDING no opera sobre nada)")


def check_f13(cur):
    """F13 · Límite de fan-out: los contratos declaran límite con criterio verificable."""
    dec = _bind(cur, "decision_limites_contrato")
    crit_code = _bind(cur, "criterio_fanout")
    ok = False
    if dec and crit_code:
        txt = q1(cur, "SELECT decision_txt FROM decisions WHERE id=?", (dec,))
        crit = q1(cur, "SELECT COUNT(*) FROM criteria WHERE code=? AND decision_id=?",
                  (crit_code, dec))
        ok = bool(txt) and "fan-out" in txt and crit >= 1
    return ok, (f"{dec} declara límite máximo de fan-out con criterio {crit_code}"
                if ok else "la decisión anclada (bindings decision_limites_contrato/"
                "criterio_fanout) no acota el fan-out: un archivo puede arrastrar medio "
                "proyecto sin que ningún cotejo lo note")


def check_f14(cur):
    """F14 · Pausa invisible: la PAUSA por desvío notifica al propietario por flujo activo."""
    notificador = _bind(cur, "proceso_notificador_pausa")
    propietario = _bind(cur, "entidad_propietario")
    ok = False
    if notificador and propietario:
        flujo = q1(cur, "SELECT COUNT(*) FROM flows WHERE estado='active' "
                       "AND etiqueta='notificación de pausa' AND origen=? AND destino=?",
                   (notificador, propietario))
        ok = flujo >= 1
    return ok, (f"la pausa por desvío emite 'notificación de pausa' ({notificador} → {propietario}): el propietario se entera en el acto"
                if ok else "el flujo de PAUSA bloquea el commit pero no notifica al propietario "
                "(bindings proceso_notificador_pausa/entidad_propietario): pausa invisible = "
                "sistema detenido sin que nadie sepa por qué")


def check_a01(cur):
    """A01 · Bucle infinito del test: ¿el test es efímero o código de producto?"""
    dec = _bind(cur, "decision_tests_efimeros")
    if cur.execute(
            "SELECT value FROM ssot_meta WHERE key='SEMILLA_ORIGEN_SHA256'").fetchone() \
            and not cur.execute(
                "SELECT value FROM ssot_meta WHERE key='PERFIL_EXIGIR_DOMINIO'").fetchone():
        # Perfil agnóstico sin opt-in: el binding sembrado es placeholder de
        # génesis; el dominio de testing lo declara el proyecto y, con
        # PERFIL_EXIGIR_DOMINIO=1, este check aplica completo.
        return True, (f"A01: NO_APLICA perfil agnostico (binding={dec!r} sembrado; "
                      "el dominio de testing lo declara el proyecto)")
    ok = False
    if dec:
        fila = cur.execute(
            "SELECT id FROM decisions WHERE decision_txt LIKE '%efímero%' "
            "AND estado='accepted' AND id=?", (dec,)).fetchone()
        ok = fila is not None
    return ok, (f"resuelto en {dec}: los tests del propio gate son efímeros (se regeneran por ciclo, no son código de producto) y el gate se prueba con un doble en memoria"
                if ok else "la decisión anclada (binding decision_tests_efimeros) no define quién testea al testeador: ciclo sin caso base")


def check_a02(cur):
    """A02 · Carrera del grafo: el lector se bloquea hasta el flujo de sincronización."""
    grafo = _bind(cur, "almacen_grafo")
    sincronizador = _bind(cur, "proceso_sincronizador")
    ok = False
    if grafo and sincronizador:
        flujo = q1(cur, "SELECT COUNT(*) FROM flows WHERE estado='active' "
                       "AND etiqueta='grafo sincronizado' AND origen=? AND destino=?",
                   (grafo, sincronizador))
        ok = flujo >= 1
    return ok, (f"el turno de lectura exige el flujo 'grafo sincronizado' ({grafo} → {sincronizador}): el lector se bloquea hasta la sincronización"
                if ok else "la lectura del grafo (bindings almacen_grafo/proceso_sincronizador) "
                "no tiene barrera de sincronización: se puede consumir un grafo a medio "
                "actualizar (carrera de lectura)")


def check_a03(cur):
    """A03 · Cuello de botella humano: SLA y fallback ante conflicto."""
    dec = _bind(cur, "decision_sla")
    crit_code = _bind(cur, "criterio_sla")
    if cur.execute(
            "SELECT value FROM ssot_meta WHERE key='SEMILLA_ORIGEN_SHA256'").fetchone() \
            and not cur.execute(
                "SELECT value FROM ssot_meta WHERE key='PERFIL_EXIGIR_DOMINIO'").fetchone():
        return True, (f"A03: NO_APLICA perfil agnostico (bindings sembrados "
                      f"dec={dec!r} crit={crit_code!r}; SLA y fallback los "
                      "declara el proyecto)")
    ok = False
    if dec and crit_code:
        fila = cur.execute(
            "SELECT id FROM decisions WHERE decision_txt LIKE '%SLA%' "
            "AND (decision_txt LIKE '%72 horas%' OR decision_txt LIKE '%fallback%') "
            "AND estado='accepted' AND id=?", (dec,)).fetchone()
        crit = q1(cur, "SELECT COUNT(*) FROM criteria WHERE code=?", (crit_code,))
        ok = fila is not None and crit >= 1
    return ok, (f"resuelto en {dec}: SLA para conflictos, con escalado y decaimiento del flujo (no del sistema) y criterio {crit_code}"
                if ok else "la decisión anclada (bindings decision_sla/criterio_sla) no declara "
                "plazo ni fallback: un solo conflicto sin respuesta congela el proyecto entero")


def check_a04(cur):
    """A04 · Gate ciego a objeciones: el cotejo recibe objeciones y disenso como
    insumo obligatorio, con criterio."""
    cotejo = _bind(cur, "proceso_cotejo")
    crit_code = _bind(cur, "criterio_gate_objeciones")
    ok = False
    if cotejo and crit_code:
        flujo = q1(cur, "SELECT COUNT(*) FROM flows WHERE estado='active' "
                       "AND etiqueta='objeciones + disenso' AND destino=?", (cotejo,))
        desc = q1(cur, "SELECT description FROM processes WHERE id=?", (cotejo,))
        crit = q1(cur, "SELECT COUNT(*) FROM criteria WHERE code=?", (crit_code,))
        ok = flujo >= 1 and bool(desc) and "objeciones" in desc and crit >= 1
    return ok, (f"las objeciones entran a {cotejo} como insumo obligatorio, con criterio {crit_code}: sin disenso evaluado no hay veredicto"
                if ok else "el cotejo anclado (bindings proceso_cotejo/criterio_gate_objeciones) "
                "no exige las objeciones: el gate puede ponerse VERDE sin mirar la oposición")


# ── Fase 7.5: NEW-04 y NEW-05 ──

def check_new04(cur):
    """NEW-04 · DOMINIO_ANCLADO (ADR-017, Oleada C — NEW-F): todo check de dominio
    tiene sus bindings requeridos sembrados y activos (fail-closed: falta → ROJO
    DOMINIO_SIN_ANCLAR); cada valor resuelve a un nodo EXISTENTE del tipo
    declarado; cada ref_decision existe y está accepted. La estructura pura que
    vigila la configuración: el veredicto no depende de QUE el proyecto se llame
    como el taller, sino de que SU configuración esté completa y resuelva."""
    conn = cur.connection
    problemas = []
    if not C.tabla_existe(conn, "domain_bindings"):
        return False, ("DOMINIO_SIN_ANCLAR: la tabla domain_bindings no existe — el proyecto "
                       "debe sembrar su configuración de dominio (Paso 2½ de la Skill, ADR-017)")
    filas = {clave: (valor, tipo, ref) for clave, valor, tipo, ref in cur.execute(
        "SELECT clave, valor, tipo_valor, ref_decision FROM domain_bindings WHERE estado='active'")}
    for check_id, claves in sorted(C.BINDINGS_REQUERIDOS.items()):
        for clave in claves:
            if clave not in filas:
                problemas.append(f"DOMINIO_SIN_ANCLAR: falta el binding '{clave}' exigido por "
                                 f"{check_id} — sembrar la configuración de dominio (Paso 2½)")
    for clave, (valor, tipo, ref) in sorted(filas.items()):
        tabla_col = C.TIPO_VALOR_TABLA.get(tipo)
        if tabla_col is None:
            problemas.append(f"DOMINIO_SIN_ANCLAR: binding '{clave}' con tipo_valor {tipo!r} "
                             "fuera del enum declarado")
            continue
        tabla, col = tabla_col
        if cur.execute(f"SELECT 1 FROM {tabla} WHERE {col}=?", (valor,)).fetchone() is None:
            problemas.append(f"DOMINIO_SIN_ANCLAR: binding '{clave}' → {valor!r} no existe en "
                             f"{tabla} ({tipo}): el nombre debe resolver a un nodo real del proyecto")
        if not ref or cur.execute("SELECT 1 FROM decisions WHERE id=? AND estado='accepted'",
                                  (ref,)).fetchone() is None:
            problemas.append(f"DOMINIO_SIN_ANCLAR: binding '{clave}' sin ref_decision aceptada — "
                             "todo valor de dominio nace con autorización de Nivel 1")
    ok = not problemas
    det = (" · ".join(problemas)) if problemas else (
        f"dominio anclado: {len(filas)} bindings activos cubren los "
        f"{sum(len(v) for v in C.BINDINGS_REQUERIDOS.values())} requeridos por los "
        f"{len(C.BINDINGS_REQUERIDOS)} checks de dominio; cada valor resuelve a un nodo "
        "existente del tipo declarado y cada ref_decision está accepted")
    return ok, det


def check_new05(cur):
    """NEW-05 · MEMORIA_ANCLADA (ADR-018, Oleada E — META-7): si el proyecto
    heredó memoria (MEMORIA_GENERACION ≥ 1), la memoria está anclada:
    system_patterns existe con ≥1 patrón activo, taxonomía cerrada, JSON de
    disparador/antipatrón/solución válido, confianza ∈ [0,1] y
    MEMORIA_ORIGEN_SHA256 presente. La memoria consulta, nunca ejecuta: este
    check NO evalúa el CONTENIDO de los patrones (RI-8: ningún patrón amnistía
    nada), solo su estructura y procedencia."""
    import json
    conn = cur.connection
    gen = q1(cur, "SELECT value FROM ssot_meta WHERE key='MEMORIA_GENERACION'")
    if gen is None or not str(gen).isdigit() or int(gen) < 1:
        return True, ("sin memoria heredada declarada (MEMORIA_GENERACION ausente o 0): el "
                      "proyecto nació de un núcleo sin bóveda o no corrió el Paso 2¾ — el check "
                      "es sustantivo solo cuando hay generación declarada")
    problemas = []
    activos = []
    if not C.tabla_existe(conn, "system_patterns"):
        problemas.append("MEMORIA_ANCLA_ROTA: MEMORIA_GENERACION ≥ 1 pero system_patterns no existe")
    else:
        activos = cur.execute(
            "SELECT id, categoria, tipo, disparador, antipatron, solucion, origen, confianza "
            "FROM system_patterns WHERE estado='active'").fetchall()
        if not activos:
            problemas.append("MEMORIA_ANCLA_ROTA: MEMORIA_GENERACION ≥ 1 pero no hay patrones activos")
        for (pid, cat, tipo, disparador, antipatron, solucion, origen, confianza) in activos:
            tipos_cat = C.TAXONOMIA_CERRADA.get(cat)
            if tipos_cat is None:
                problemas.append(f"MEMORIA_ANCLA_ROTA: patrón {pid} categoria {cat!r} fuera de la "
                                 "taxonomía cerrada (ADR-018)")
            elif tipo not in tipos_cat:
                problemas.append(f"MEMORIA_ANCLA_ROTA: patrón {pid} tipo {tipo!r} no pertenece a {cat}")
            for campo in (disparador, antipatron, solucion, origen):
                try:
                    obj = json.loads(campo)
                    if not isinstance(obj, dict):
                        raise ValueError("no es objeto")
                except ValueError:
                    problemas.append(f"MEMORIA_ANCLA_ROTA: patrón {pid} tiene un campo no-JSON "
                                     f"válido ({campo[:40]}…)")
                    break
            if not (isinstance(confianza, (int, float)) and 0.0 <= confianza <= 1.0):
                problemas.append(f"MEMORIA_ANCLA_ROTA: patrón {pid} confianza {confianza} ∉ [0,1]")
    if q1(cur, "SELECT value FROM ssot_meta WHERE key='MEMORIA_ORIGEN_SHA256'") in (None, ""):
        problemas.append("MEMORIA_ANCLA_ROTA: falta MEMORIA_ORIGEN_SHA256 — la cadena de "
                         "procedencia del conocimiento (META-4 extendido) exige el hash de la "
                         "bóveda heredada")
    ok = not problemas
    det = (" · ".join(problemas)) if problemas else (
        f"memoria anclada (generación {int(gen)}): {len(activos)} patrones activos con taxonomía "
        "cerrada, esquema JSON válido, confianza ∈ [0,1] y origen hash presente — la memoria "
        "consulta, nunca ejecuta (RI-8)")
    return ok, det


# ── Fase 8 (ADR-019): NEW-06 USO_GOBERNADO — verificación 34, ADDITIVA ──────

def check_new06(cur):
    """NEW-06 · USO_GOBERNADO (ADR-019, fase 8): la telemetría de la memoria es
    estructuralmente válida y coherente con el diario de transacciones:
      1. SCHEMA_VERSION ≥ 4 ⇒ las tablas system_pattern_usage y
         changeset_outcome existen con sus columnas y CHECKs (en bases v3
         legítimas el check es VERDE estructural: la instrumentación nació con
         V4; una base v4 SIN las tablas es ROJO USO_TABLA_FALTANTE).
      2. UNIQUE(patron_id, changeset_id) sin violaciones (redundante con el
         DDL: el juez no confía, coteja).
      3. Todo patron_id de uso resuelve a un patrón real (active o retired:
         USO_PATRON_FANTASMA).
      4. Cero filas PENDING sobre changesets ya cerrados (la telemetría no
         contradice al diario: USO_PENDIENTE_INCOHERENTE).
      5. proyecto_id casa 8 hex [0-9a-f] y no contiene tokens prohibidos del
         chequeo ⑦ (USO_PROYECTO_INVALIDO).
      6. Denominador sin huecos: todo changeset ≥ el changeset de adopción de
         V4 tiene fila changeset_outcome (USO_DENOMINADOR_HUECO) y el n_usos
         del outcome coincide con las filas de uso reales de ese changeset
         (USO_NUSOS_DESINCRONIZADO).
    Este check NO evalúa contenido de patrones (RI-8) ni amnistía nada: los 33
    checks previos quedan intactos."""
    import re as _re
    conn = cur.connection
    v = q1(cur, "SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'")
    try:
        v = int(v) if v is not None else 0
    except (TypeError, ValueError):
        v = 0
    if v < 4:
        return True, ("sin instrumentación declarada (SCHEMA_VERSION "
                      f"{v if v else 'ausente'} < 4): la telemetría nació con V4 "
                      "(ADR-019) — el check es sustantivo solo en bases V4+")
    problemas = []
    for tabla in ("system_pattern_usage", "changeset_outcome"):
        if not C.tabla_existe(conn, tabla):
            problemas.append(f"USO_TABLA_FALTANTE: la base declara SCHEMA_VERSION 4 pero "
                             f"{tabla} no existe — DROP TABLE es DDL no guardado (A13b)")
    if problemas:
        return False, " · ".join(problemas)
    # 2 · UNIQUE sin violaciones
    dup = cur.execute(
        "SELECT patron_id, changeset_id, COUNT(*) c FROM system_pattern_usage "
        "GROUP BY patron_id, changeset_id HAVING c > 1").fetchall()
    if dup:
        problemas.append(f"USO_DOUBLE_LOG: {len(dup)} par(es) (patrón, changeset) repetidos "
                         f"(ej. {dup[0][0]} / #{dup[0][1]}) — el DDL lo impide: fila "
                         "retirada de la tabla (evento destructivo)")
    # 3 · patrones fantasma
    fantasmas = cur.execute(
        "SELECT DISTINCT u.patron_id FROM system_pattern_usage u WHERE NOT EXISTS "
        "(SELECT 1 FROM system_patterns p WHERE p.patron_id = u.patron_id)").fetchall()
    if fantasmas:
        problemas.append(f"USO_PATRON_FANTASMA: telemetría de patrones inexistentes: "
                         f"{', '.join(f[0] for f in fantasmas[:5])}")
    # 4 · PENDING sobre changeset ya cerrado
    pendientes = cur.execute(
        "SELECT u.changeset_id FROM system_pattern_usage u JOIN changesets c "
        "ON c.id = u.changeset_id WHERE u.veredicto_final = 'PENDING'").fetchall()
    if pendientes:
        problemas.append(f"USO_PENDIENTE_INCOHERENTE: {len(pendientes)} fila(s) de uso "
                         f"PENDING sobre changeset(es) ya cerrados (ej. #{pendientes[0][0]}) "
                         "— la telemetría contradice al diario del juez")
    # 5 · proyecto_id 8-hex sin tokens prohibidos
    mal_proy = cur.execute(
        "SELECT DISTINCT proyecto_id FROM system_pattern_usage "
        "WHERE proyecto_id NOT GLOB '[0-9a-f][0-9a-f][0-9a-f][0-9a-f]"
        "[0-9a-f][0-9a-f][0-9a-f][0-9a-f]'").fetchall()
    mal_proy += cur.execute(
        "SELECT DISTINCT proyecto_id FROM changeset_outcome "
        "WHERE proyecto_id NOT GLOB '[0-9a-f][0-9a-f][0-9a-f][0-9a-f]"
        "[0-9a-f][0-9a-f][0-9a-f][0-9a-f]'").fetchall()
    if mal_proy:
        problemas.append(f"USO_PROYECTO_INVALIDO: proyecto_id no es hash 8-hex anónimo: "
                         f"{', '.join(sorted({m[0] for m in mal_proy})[:5])} (chequeo ⑦)")
    # 6 · denominador sin huecos desde la adopción V4 (primer outcome) y
    #     n_usos cotejado con las filas de uso reales
    primer_outcome = q1(cur, "SELECT MIN(changeset_id) FROM changeset_outcome")
    if primer_outcome is not None:
        huecos = cur.execute(
            "SELECT c.id FROM changesets c WHERE c.id >= ? AND NOT EXISTS "
            "(SELECT 1 FROM changeset_outcome o WHERE o.changeset_id = c.id) "
            "ORDER BY c.id LIMIT 3", (primer_outcome,)).fetchall()
        if huecos:
            problemas.append(f"USO_DENOMINADOR_HUECO: changesets cerrados sin fila de "
                             f"outcome desde la adopción V4 (ej. #{huecos[0][0]}): la "
                             "no-consulta debe ser telemetría visible (R3a)")
        desinc = cur.execute(
            "SELECT o.changeset_id, o.n_usos, (SELECT COUNT(*) FROM system_pattern_usage u "
            "WHERE u.changeset_id = o.changeset_id) real FROM changeset_outcome o "
            "WHERE o.n_usos <> (SELECT COUNT(*) FROM system_pattern_usage u "
            "WHERE u.changeset_id = o.changeset_id) LIMIT 3").fetchall()
        if desinc:
            problemas.append(f"USO_NUSOS_DESINCRONIZADO: outcome.n_usos ≠ filas de uso "
                             f"(ej. #{desinc[0][0]}: {desinc[0][1]} ≠ {desinc[0][2]}) — el "
                             "motor recalcula, no declara (ADR-002)")
        # coherencia de veredicto del outcome contra el estado real del changeset
        incoherente = cur.execute(
            "SELECT o.changeset_id, o.veredicto_final, c.estado FROM changeset_outcome o "
            "JOIN changesets c ON c.id = o.changeset_id WHERE "
            "(c.estado = 'aplicado' AND o.veredicto_final != 'COMMIT_VERDE') OR "
            "(c.estado = 'abortado' AND o.veredicto_final = 'COMMIT_VERDE') LIMIT 3").fetchall()
        if incoherente:
            problemas.append(f"USO_VEREDICTO_INCOHERENTE: outcome contradice al diario "
                             f"(ej. #{incoherente[0][0]}: {incoherente[0][2]} pero "
                             f"{incoherente[0][1]}) — el juez ya habló (NEW-06.4)")
    ok = not problemas
    if ok:
        n_uso = q1(cur, "SELECT COUNT(*) FROM system_pattern_usage") or 0
        n_out = q1(cur, "SELECT COUNT(*) FROM changeset_outcome") or 0
        det = (f"uso gobernado (V4): {n_uso} fila(s) de telemetría sin dobles logs, sin "
               f"patrones fantasma, sin PENDING coherentes-con-diario, proyecto_id 8-hex "
               f"anónimo; denominador {n_out} outcome(s) sin huecos con n_usos recalculado "
               "— la telemetría consulta, el juez firma (RI-8, ADR-019)")
    else:
        det = " · ".join(problemas)
    return ok, det


# ── Los 5 filtros de validación del DFD (aplicados a cada nivel) ──
def filtro_entrada(cur):
    """¿Cada flecha tiene átomo definido en el diccionario? (delega en la gramática §6)."""
    atomos = {a for (a,) in cur.execute("SELECT id FROM elements WHERE estado='active'")}
    registros = {r for (r,) in cur.execute("SELECT DISTINCT registro FROM store_records")}
    literales = {l for (l,) in cur.execute("SELECT literal FROM domain_literals")}
    validos = atomos | registros | literales
    mal = []
    for fid, nivel, etiqueta, comp in cur.execute(
            "SELECT id, nivel, etiqueta, composicion FROM flows WHERE estado='active'"):
        comps, lits = parse_composicion(comp)
        for tok in comps + lits:
            if tok not in validos:
                mal.append(f"#{fid}[n{nivel}]")
    ok = not mal
    return ok, ("todas las composiciones de flujos activos usan átomos, registros o literales definidos" if ok
                else "tokens sin definir en: " + ", ".join(sorted(set(mal))))


def filtro_salida(cur):
    """¿Cada artefacto/proceso tiene un almacén o proceso que se hace cargo? ¿No hay huérfanos?
    Los nodos de frontera se declaran en la tabla entities desde la fase 4."""
    nodos = {r[0] for r in cur.execute("SELECT id FROM processes")}
    nodos |= {r[0] for r in cur.execute("SELECT id FROM stores")}
    entidades = _ids_entidades(cur)
    usados = {r[0] for r in cur.execute("SELECT DISTINCT origen FROM flows WHERE estado='active'")}
    usados |= {r[0] for r in cur.execute("SELECT DISTINCT destino FROM flows WHERE estado='active'")}
    usados -= entidades
    huerfanos = sorted(nodos - usados)
    ok = not huerfanos
    return ok, ("todo proceso y todo almacén participa en al menos un flujo activo (cero huérfanos)" if ok
                else "nodos sin ningún flujo que se haga cargo: " + ", ".join(huerfanos))


def filtro_estado(cur):
    """Si un proceso falla, ¿el sistema falla cerrado o abierto?"""
    # fail-closed exige: regla GraphFlow (F04) + pausa con notificación (F14) + veredicto PAUSA existe
    f04, _ = check_f04(cur)
    f14, _ = check_f14(cur)
    elemento = _bind(cur, "elemento_veredicto")
    pausa = 0
    if elemento:
        pausa = q1(cur, "SELECT COUNT(*) FROM elements WHERE id=? AND formato_dominio LIKE '%PAUSA%'",
                   (elemento,))
    ok = f04 and f14 and pausa >= 1
    return ok, ("fail-closed garantizado: grafo dudoso ⇒ corren todos los tests; desvío ⇒ PAUSA con commit bloqueado y notificación al propietario" if ok
                else "fail-open residual: el grafo puede fallar en silencio y la pausa no notifica — ante la duda el sistema debe detenerse, no seguir")


def _ids_entidades(cur):
    """Ids declarados en entities (tabla v2, ADR-012/ADR-015): decae a vacío en
    siembras pre-v2 reproducibles."""
    try:
        return {r[0] for r in cur.execute("SELECT id FROM entities")}
    except Exception:
        return set()


def filtro_secuencia(cur):
    """¿El orden de dependencias está estrictamente definido? (toda flecha une nodos existentes)."""
    nodos = {r[0] for r in cur.execute("SELECT id FROM processes")}
    nodos |= {r[0] for r in cur.execute("SELECT id FROM stores")}
    nodos |= _ids_entidades(cur)
    rotos = []
    for fid, nivel, etiqueta, o, d in cur.execute(
            "SELECT id, nivel, etiqueta, origen, destino FROM flows WHERE estado='active'"):
        if o not in nodos or d not in nodos:
            rotos.append(f"#{fid}[n{nivel}] {o}→{d}")
    ok = not rotos
    return ok, ("toda flecha activa une nodos declarados (procesos, almacenes o entidades del SSoT): el orden es verificable" if ok
                else "flechas con extremos inexistentes: " + "; ".join(rotos))


def filtro_responsabilidad(cur):
    """¿Hay dos procesos haciendo lo mismo? ¿Quién tiene la última palabra?"""
    dup = cur.execute(
        "SELECT LOWER(name), COUNT(*) c FROM processes GROUP BY LOWER(name) HAVING c > 1").fetchall()
    # última palabra sobre el registro canónico: exactamente un escritor (binding)
    registro = _bind(cur, "almacen_registro_canonico")
    escritores = cur.execute(
        "SELECT origen, COUNT(DISTINCT nivel || '|' || etiqueta) c FROM flows "
        "WHERE estado='active' AND destino=? GROUP BY origen",
        (registro or "\0-nulo-\0",)).fetchall()
    unica = len(escritores) == 1
    # acta: quien calcula (gate) ≠ quien firma (juez) — F07 binding-driven
    f07, _ = check_f07(cur)
    ok = not dup and unica and f07
    det = []
    det.append("sin procesos duplicados" if not dup else "duplicados: " + ", ".join(f"{n} x{c}" for n, c in dup))
    if registro:
        det.append(f"escritor único de {registro}: {escritores[0][0]}" if unica
                   else "escritores de " + registro + ": " + ", ".join(f"{o}({c})" for o, c in escritores))
    else:
        det.append("almacen_registro_canonico sin sembrar (NEW-04 lo reporta)")
    det.append("última palabra del veredicto: juez distinto del gate que calcula" if f07 else "la última palabra la tiene quien calcula")
    return ok, "; ".join(det)


def _spec_ancla_visible(cur):
    """F22-L (ADR-039 §3): espejo de solo lectura de la verificación que
    NEW-02 hace del ancla diarios.changeset_spec — existe y coincide con el
    hash_tabla de la tabla completa. Sin ella: SPEC_SIN_ANCLA/SPEC_ANCLA_ROTA
    (el detalle del ROJO real lo emite NEW-02)."""
    import json as _json39
    import os as _os39
    conn = cur.connection
    ruta = _os39.path.join(_os39.path.dirname(C.DB_PATH), "STATE_MANIFEST.json")
    if not _os39.path.exists(ruta):
        return True, "SPEC-ANCLA: sin manifiesto publicado (NEW-02 lo exige)"
    man = _json39.load(open(ruta, encoding="utf-8"))
    fspec = man.get("anclajes", {}).get("diarios", {}).get("changeset_spec", {})
    if not fspec:
        return False, ("SPEC_SIN_ANCLA: el manifiesto no ancla changeset_spec "
                       "(re-publicar con tgd_manifest.py — F22-L, ADR-039 §3)")
    real = C.hash_tabla(conn, "changeset_spec", "changeset_id")
    if real != fspec.get("sha256"):
        return False, ("SPEC_ANCLA_ROTA: changeset_spec ≠ firmado — spec "
                       "persistida reescrita sin re-firmar (A10-redo)")
    return True, (f"SPEC-ANCLA: diario de specs firmado · sha256 "
                  f"{real[:16]}… ({C.tabla_existe(conn, 'changeset_spec') and conn.execute('SELECT COUNT(*) FROM changeset_spec').fetchone()[0]} specs)")


def _tasks_check(cur):
    """F22-L (ADR-039 §2): delega en tgd_tasks_check.check_tasks
    (precedente tgd_obs.py: implementación fuera del validador)."""
    import tgd_tasks_check as _tc39
    return _tc39.check_tasks(cur)


def check_schema_monotona(cur):
    """SCHEMA_VERSION_MONOTONA (A12-N01, check 36 — enmienda ADR-017 de fase
    12, implementado en fase 13): la versión del esquema declarada en
    ssot_meta solo SUBE, jamás baja. (1) La declarada actual es >= la máxima
    versión vista en el diario (los eslabones con telemetría registran
    version_motor; el prefijo más confiable es el propio ssot_meta: si la
    base declara una versión MENOR que la de cualquier eslabón previo, hubo
    downgrade). (2) El caso AT-13 vivo: fijar SCHEMA_VERSION a un valor menor
    y correr una sesión legítima deja la versión en el MÁXIMO (la migración
    ancla solo si es mayor — criterio F12-SCHEMA-MONOTONA de fase 12); si la
    fila declarada es menor que la máxima migración soportada por el propio
    motor (SCHEMA_VERSION_SOPORTADA), alguien la pisó hacia abajo POR FUERA
    de la puerta: ROJO. Fail-closed: sin fila SCHEMA_VERSION es ROJO (toda
    base v2+ la tiene)."""
    conn = cur.connection
    declarada_raw = cur.execute(
        "SELECT value FROM ssot_meta WHERE key='SCHEMA_VERSION'").fetchone()
    if declarada_raw is None:
        return False, ("SCHEMA_VERSION ausente en ssot_meta — toda base v2+ lleva la fila "
                       "(META-5/ADR-017); una base sin versión declarada no es verificable "
                       "(fail-closed)")
    try:
        declarada = int(declarada_raw[0])
    except (TypeError, ValueError):
        return False, (f"SCHEMA_VERSION ilegible: {declarada_raw[0]!r} — fail-closed")
    soportada = C.SCHEMA_VERSION_SOPORTADA
    if declarada > soportada:
        return False, (f"la base declara esquema v{declarada} y este motor soporta hasta "
                       f"v{soportada} (SCHEMA_FUTURE_REJECTED ya lo bloquea al abrir; "
                       "un validate que llega aquí leyó una base futura: inconsistencia)")
    if declarada < soportada:
        # legítimo SOLO si es una base vieja legítima migrándose... pero este
        # es el VALIDADOR del taller: la versión declarada menor que la que
        # el propio motor soporta e introduce significa downgrade post-puerta
        # (AT-13: en v11 la migración pisaba 5→3→4 en cada abrir_tx). La
        # excepción legítima es el núcleo recién nacido (SCHEMA_V4 de
        # fundación, ADR-019) — se distingue por su changeset único de
        # fundación.
        n_cs = cur.execute("SELECT COUNT(*) FROM changesets").fetchone()[0]
        if n_cs > 1:
            return False, (f"SCHEMA_VERSION declarada v{declarada} < v{soportada} que este "
                           "motor introduce: la versión fue pisoteada hacia abajo o la base "
                           "no terminó su migración (downgrade vivo, AT-13) — re-migrar por "
                           "la puerta o usar el motor de la versión de la base")
    return True, (f"versión de esquema monótona: declarada v{declarada}, motor soporta hasta "
                  f"v{soportada}; las migraciones anclan la versión solo si es mayor "
                  "(criterio F12-SCHEMA-MONOTONA, enmienda ADR-017 fase 12; check 36 de "
                  "fase 13, A12-N01)")


CHECKS = [
    ("F01", "[CUMPLIMIENTO] Matemática del diccionario a nivel RUTA (H04/H05)", check_f01_v2),
    ("F02", "[CUMPLIMIENTO] Átomo huérfano: regla general (todo átomo usado está definido)", check_f02),
    ("F03", "[DECLARACION] Bypass de seguridad MCP vs Skill (binding decision_absorcion)", check_f03),
    ("F04", "[DECLARACION] Ceguera de GraphFlow (fail-closed, bindings)", check_f04),
    ("F05", "[DECLARACION] Almacén derivado reconstruible desde su fuente (bindings)", check_f05),
    ("F06", "[DECLARACION] Despliegue N1: quién llena el registro inicial (binding)", check_f06),
    ("F07", "[DECLARACION] Juez independiente en el DFD (bindings gate/juez/acta)", check_f07),
    ("F08", "[DECLARACION] Escritura ilegal al registro canónico (bindings)", check_f08),
    ("F09", "[CUMPLIMIENTO] Caja negra de contratos (generador AST)", check_f09),
    ("F10", "[DECLARACION] Huérfano README (proceso generador, bindings)", check_f10),
    ("F11", "[DECLARACION] Acta sin hash de la evidencia (bindings)", check_f11),
    ("F12", "[DECLARACION] Cola humana sin almacén (binding)", check_f12),
    ("F13", "[DECLARACION] Límite de fan-out declarado con criterio (bindings)", check_f13),
    ("F14", "[DECLARACION] Pausa invisible (notificación al propietario, bindings)", check_f14),
    ("A01", "[DECLARACION] Bucle infinito del test (efímero vs producto, binding)", check_a01),
    ("A02", "[DECLARACION] Carrera del grafo (bloqueo del lector, bindings)", check_a02),
    ("A03", "[DECLARACION] Cuello de botella humano (SLA/fallback, bindings)", check_a03),
    ("A04", "[DECLARACION] Gate ciego a objeciones (bindings)", check_a04),
    ("H01", "[CUMPLIMIENTO] Vistas editadas a mano (tabla views + regeneración)", check_h01),
    ("H02", "[CUMPLIMIENTO] SSOT_META_STALE + cadena changesets + guard TX_OWNER", check_h02),
    ("H06", "[CUMPLIMIENTO] Dependencias con extremos declarados, sin ciclos (DEP_ENDPOINT_UNDECLARED)", check_h06),
    ("H07", "[CUMPLIMIENTO] Grafo sin huérfanos (GRAPH_ORPHAN, ADR-004)", check_h07),
    ("H08", "[CUMPLIMIENTO] Escritores declarados vs reales (store_writers)", check_h08),
    ("NEW-01", "[CUMPLIMIENTO] Guard total + token TX_OWNER + sello application_id (ADR-015)", check_new01),
    ("NEW-02", "[CUMPLIMIENTO] Manifiesto firmado: HMAC antes de leer, anclas contra la DB (ADR-015)", check_new02),
    ("NEW-03", "[CUMPLIMIENTO] Coherencia de publicaciones: n_publicadas/n_rutas_distintas vs registro vivo (NEW-C, fase 6)", check_new03),
    ("NEW-04", "[DECLARACION] DOMINIO_ANCLADO: bindings requeridos sembrados, activos y resolviendo (ADR-017, fase 7.5)", check_new04),
    ("NEW-05", "[CUMPLIMIENTO] MEMORIA_ANCLADA: si MEMORIA_GENERACION ≥ 1, system_patterns estructuralmente válida (ADR-018, fase 7.5)", check_new05),
    ("NEW-06", "[CUMPLIMIENTO] USO_GOBERNADO: telemetría V4 válida y coherente con el diario (ADR-019, fase 8)", check_new06),
    ("PREFLIGHT", "[CUMPLIMIENTO] PREFLIGHT_EVIDENCE_COMPLETA: dataset de intentos peligrosos jsonl ↔ tabla espejo (ADR-010 fase 11, #119/#120)", check_evidencia_completa),
    ("DFD-1", "[CUMPLIMIENTO] Filtro ENTRADA: átomo por flecha", filtro_entrada),
    ("DFD-2", "[CUMPLIMIENTO] Filtro SALIDA: cero huérfanos", filtro_salida),
    ("DFD-3", "[DECLARACION] Filtro ESTADO: fail-closed (bindings)", filtro_estado),
    ("DFD-4", "[CUMPLIMIENTO] Filtro SECUENCIA: flechas entre nodos declarados", filtro_secuencia),
    ("DFD-5", "[DECLARACION] Filtro RESPONSABILIDAD: sin duplicados, última palabra definida (bindings)", filtro_responsabilidad),
    ("MONO", "[CUMPLIMIENTO] SCHEMA_VERSION_MONOTONA: la versión del esquema solo sube, jamás baja (A12-N01, enmienda ADR-017 fase 12)", check_schema_monotona),
    # F22-I (ADR-038): observabilidad — el taller se verifica contra sus
    # entregas, el grafo contra su fuente y el diario contra el conteo real.
    # Implementación en tgd_obs.py (límite F13 de ESTE archivo — precedente
    # PREFLIGHT/tgd_preflight.py de fase 11); el veredicto es del validador.
    ("OBS-1", "[CUMPLIMIENTO] DELIVERED == RUNNING: el taller coincide con el último ZIP entregado registrado (ADR-038 §OBS-1)", tgd_obs.check_obs1_delivered_running),
    ("OBS-2", "[CUMPLIMIENTO] DERIVATION == REALITY: graph_derivations recomputado contra contracts y el grafo real (ADR-038 §OBS-2)", tgd_obs.check_obs2_derivation_reality),
    ("OBS-3", "[CUMPLIMIENTO] INTENT == SUCCESS: conteo POST-commit del diario vs grafo, no rowcount (ADR-038 §OBS-3)", tgd_obs.check_obs3_intent_success),
    ("HONESTY", "[CUMPLIMIENTO] Sin desviaciones graves ni tareas fantasma al cerrar fase (F14 T4)", check_phase_completion_honesty),
    ("PATTERN", "[CUMPLIMIENTO] PATTERN_CONFORMANCE: conformidad de forma post-umbral — 3 códigos ROJO + grandfathering (F16, ADR-027 §3)", check_pattern_conformance),
    # F22-L (ADR-039): el gap R.5 de F22-K se cierra en NEW-02 (ancla
    # changeset_spec); este check lo hace VISIBLE en el veredicto y el
    # detalle del manifiesto lo explica — la firma HMAC ya lo cubría por
    # anclajes.diarios.changeset_spec desde la re-publicación de F22-L.
    ("SPEC-ANCLA", "[CUMPLIMIENTO] SPEC_DIARIO_ANCLADO: el diario de specs (changeset_spec) está firmado en el manifiesto — A10-redo sobre spec_json es ROJO (F22-L, ADR-039 §3; gap medido en F22-K R.5.3)", _spec_ancla_visible),
    # F22-L (ADR-039 §2): gobernanza de tareas exigible en el validador.
    # Implementación en tgd_tasks_check.py (precedente tgd_obs.py).
    ("TALLER_WRITE_GOVERNED", "[CUMPLIMIENTO] Delta sin changeset en taller/ = ROJO (H-Q)", tgd_diagnostic_check.check_taller_write_governed),
    ("TASKS", "[CUMPLIMIENTO] TASKS_GOBERNANZA: tareas sin huérfanas, completadas con evidencia, saltos con motivo, horizonte p1 declarado (F22-L, ADR-039 §2)", _tasks_check),
    # F22-M-02 (C09, ADR-039 §3-bis): el gate EXIGE conexiones declaradas —
    # toda implementación nueva (post-umbral #257) declara productor→
    # consumidores→gate; la brecha capacidad↔gate se vuelve visible (índice)
    # y exigible (este check). Implementación en tgd_connections_check.py
    # (límite F13 de ESTE archivo — precedente tgd_obs.py/tgd_tasks_check.py).
    ("CONN-DECLARED", "[CUMPLIMIENTO] CONNECTIONS_DECLARED: toda implementación nueva declara conexiones productor→consumidores→gate; índice CONNECTIONS_INDEX coherente con los lectores SQL reales (F22-M-02 · C09, ADR-039 §3-bis)", tgd_connections_check.check_connections),
    # F22-Q-T04 (Q-T04-09): familia práctica→gate de C07 (patrón ADR-039).
    # Renumeración: 44=CONN-DECLARED, 45/46/47 desde aquí.
        ("CICLO-7-PUERTAS", "[CUMPLIMIENTO] CICLO-7-PUERTAS: toda fase F22-Q-V8 con changesets aplicados declara >=4 filas en audit_reasoning (G0..G6); el ciclo sin registro es ROJO (V8 T-014 · ADR-063)", tgd_diagnostic_check.check_ciclo_7_puertas),
    ("CERTEZA-SIN-NULL", "[CUMPLIMIENTO] CERTEZA-SIN-NULL: ningun hallazgo con resultado/veredicto null o vacio; null = NO_VERIFICADO = ROJO (V8 T-015 · ADR-063)", tgd_diagnostic_check.check_certeza_sin_null),
    ("DIAG-VERIFIED", "[CUMPLIMIENTO] DIAGNOSTIC_VERIFIED: toda fase de diagnóstico/simulación post-umbral declara ≥1 hallazgo T.11/T.12 (qué no medí / qué cambiaría la conclusión) en audit_findings (F22-Q-T04 · C50-C53)", tgd_diagnostic_check.check_diagnostic_verified),
    ("FIX-REPORTED", "[CUMPLIMIENTO] FIX_REPORTED: todo FIX_REPORT visible está declarado y verificable; publicar sin reporte es ROJO (F22-Q-T04 · C49)", tgd_diagnostic_check.check_fix_reported),
    ("HIJO-VERIFIED", "[CUMPLIMIENTO] HIJO-VERIFICADO: el núcleo hijo evolutivo existe, micro-test 9/9 registrado, estado coherente y fail-closed con clave propia (F22-Q-T04 · C42-C44)", tgd_diagnostic_check.check_hijo_verificado),
    ("PARED-PUERTA", "[CUMPLIMIENTO] PARED-PUERTA-CONFORMES: formas y rutas declaradas por la pared == fuente única de la puerta; drift nombrado por op (F22-N-T01 · H2, ADR-047)", tgd_diagnostic_check.check_pared_puerta_conformes),
    # F22-Q-T06: Nivel 3 del patrón P-CONSTRUCCION-PLANES-001 (LEY, ADR-046)
    # — la práctica del plan (Parte 0, cierre por changeset, no-medibles)
    # es exigible por el gate desde el umbral 311 (ADR-048, esta fase).
    # F22-Q-T10: Nivel 3 del patrón P-INTEGRIDAD-DECISION-001 (LEY, ADR-050)
    # — la práctica de la separación de funciones (ADR-044 en JEV) es exigible
    # por el gate desde el umbral 316 para decisions/tasks/cadena.
    ("INTEGRIDAD-DECISION", "[CUMPLIMIENTO] INTEGRIDAD-DECISION: toda decisión crítica post-umbral con proponente≠evaluador, tareas reservadas no cerradas por el agente y evidencia no autorreferencial (F22-Q-T10 · ADR-050)", tgd_diagnostic_check.check_integridad_decision),
    ("GATE-PLAN", "[CUMPLIMIENTO] GATE-PLAN: toda fase post-umbral con changesets aplicados declara Parte 0 como hallazgo y cada eslabón queda anclado a una tarea completada de su fase; specs de plan sin Parte 0 o sin prueba de cierre son ROJO (F22-Q-T06 · ADR-046/ADR-048)", tgd_diagnostic_check.check_gate_plan),
    # F22-Q-T11-ADV: LEY de la adversarialidad (ADR-051) — la práctica de
    # correr baterías del motor antes de publicar es exigible por el gate
    # desde el umbral 319: mutación de motor sin batería registrada = ROJO.
    ("ADVERSARIAL-VERIFIED", "[CUMPLIMIENTO] ADVERSARIAL-VERIFIED: toda mutación de motor post-umbral (drift de contrato declarado) tiene corrida de batería registrada en audit_findings con battery_proof {bateria, log} anclado y CONFORME; drift real sin changeset que lo declare = ROJO (F22-Q-T11-ADV · ADR-051)", tgd_diagnostic_check.check_adversarial_verified),
    # F22-Q-V8.2 (ADR-069): una puerta atrapa la clase entera de hardcoding
    # que los modelos de IA generan — 12 clases AST con ventana declarada.
    ("ANTI-HARDCODEO", "[CUMPLIMIENTO] 54 · ANTI-HARDCODEO: ninguna constante de ruta absoluta de máquina, sep nativo hacia clave de BD, backslash en literal-ruta, open() sin ancla ni encoding, comando POSIX-only sin guarda, dominio en el core o credencial hex64 en el código vivo; la historia es inventario y la whitelist vive en el SSoT con motivo (F22-Q-V8.2 · ADR-069 · CRIT-069-1..4)", tgd_diagnostic_check.check_54),
]

CHECKS.append(("AGENTS-NUCLEO", "[CUMPLIMIENTO] AGENTS-NUCLEO: sha256 del bloque invariante == ancla (ADR-072)", check_agents_nucleo))
CHECKS.append(("IMPACT-EVIDENCE", "[CUMPLIMIENTO] IMPACT-EVIDENCE: contexto, impacto y cobertura sin gaps", check_impact_evidence))
CHECKS.extend(tgd_diagnostic_check.CHECKS_CAP)
CHECKS.extend(tgd_diagnostic_check.CHECKS_ADV)
CHECKS.append(("PANEL-SSOT", "62 · PANEL-SSOT: mapa vigente == SSoT (GSH y cifras); copia = NO_APLICA", tgd_panel_check.check_62))


def main():
    # F22-Q-V62 · ADR-HQ-VALIDATE-SOLO: --solo ID[,ID...] corre un subconjunto
    # declarado de CHECKS (la batería adversarial lo usa por caso: busca UN
    # defecto, no los 72). Sin --solo el comportamiento es idéntico al histórico;
    # el denominador del veredicto refleja siempre lo corrido (sin flag: 72).
    _solo = None
    _argv = sys.argv[1:]
    if "--solo" in _argv:
        _solo = set(_argv[_argv.index("--solo") + 1].split(","))
    elif any(a.startswith("--solo=") for a in _argv):
        _solo = set(next(a for a in _argv if a.startswith("--solo=")).split("=", 1)[1].split(","))
    if _solo is not None:
        _desconocidos = _solo - {c[0] for c in CHECKS}
        if _desconocidos:
            print(f"ERROR: --solo con checks desconocidos: {sorted(_desconocidos)}")
            sys.exit(2)
    # Cotejo: conexión de SOLO LECTURA (PRAGMA query_only, H02/ADR-015).
    conn = C.connect(readonly=True)
    cur = conn.cursor()
    # Fase 5 (TOCTOU, A8 — handoff del Auditor 5): transacción de lectura para
    # que todos los checks compartan UN único snapshot. En WAL el lector en
    # transacción no bloquea escritores ni ve sus commits (BEGIN funciona con
    # query_only); sin esto, cada sentencia relee el estado vigente y un commit
    # concurrente a mitad de corrida produce un veredicto que mezcla estados.
    cur.execute("BEGIN")
    # Fase 7.5 (META-5, fail-closed hacia adelante): una base de un motor FUTURO
    # se rechaza ANTES de emitir veredicto alguno.
    C.verificar_version_esquema(conn)
    h = C.state_hash(conn)
    print("=" * 78)
    print("TGD · tgd_validate.py — auditoría forense del SSoT (fase 8: hallazgos + filtros DFD "
          "+ H01–H08 + NEW-01/02/03 + NEW-04 DOMINIO_ANCLADO + NEW-05 MEMORIA_ANCLADA "
          "+ NEW-06 USO_GOBERNADO — binding-driven, ADR-017/018/019)")
    print(f"GLOBAL_STATE_HASH: {h}")
    print("=" * 78)
    rojos = 0
    # Fase 5 (P1.8, DIARIO-JUEZ-FALSO-ROJO — handoff del Auditor 5): el diario se
    # escribe con los resultados YA CALCULADOS de este pase de solo lectura; la
    # sesión de escritura de abajo solo envuelve los INSERT.
    resultados = []
    _seleccion = [c for c in CHECKS if _solo is None or c[0] in _solo]
    for cid, nombre, fn in _seleccion:
        try:
            ok, detalle = fn(cur)
        except Exception as exc:  # el propio cotejo falla ⇒ fail-closed
            ok, detalle = False, f"error del cotejo ({type(exc).__name__}: {exc}) — se cuenta como ROJO"
        estado = "VERDE" if ok else "ROJO"
        rojos += 0 if ok else 1
        resultados.append((cid, ok, detalle))
        print(f"[{estado}] {cid:6s} {nombre}")
        print(f"         {detalle}")
    cur.execute("COMMIT")
    # Fase 5 (TOCTOU, A8): recalcular el hash FUERA del snapshot. Si el estado
    # mutó durante la corrida, el hash impreso arriba no corresponde a lo que
    # leyeron los checks y el veredicto no es confiable → ROJO explícito
    # STATE_CHANGED_MID_VALIDATION (fail-closed: se re-ejecuta y listo).
    h_fin = C.state_hash(conn)
    toctou = h_fin != h
    print("=" * 78)
    if toctou:
        print("[ROJO] TOCTOU   STATE_CHANGED_MID_VALIDATION · el estado mutó durante la validación")
        print(f"         hash al inicio {h[:16]}… ≠ hash final {h_fin[:16]}…: el hash impreso puede no "
              "corresponder a lo leído — el veredicto se emite en ROJO; re-ejecutar")
    veredicto = "VERDE" if (rojos == 0 and not toctou) else "ROJO"
    print(f"VEREDICTO: {veredicto} — {len(_seleccion) - rojos}/{len(_seleccion)} verificaciones conformes, "
          f"{rojos} defecto(s) bloqueante(s)" + (", 1 mutación concurrente (TOCTOU)" if toctou else ""))
    if "--json" in sys.argv:
        import json as _j
        print(_j.dumps({"veredicto": veredicto, "n_conformes": len(_seleccion) - rojos,
                        "n_total": len(_seleccion), "rojos": [c for c, ok, _ in resultados if not ok],
                        "gsh": h, "toctou": toctou}, ensure_ascii=False))
    tgd_diagnostic_check.emitir(resultados, h, toctou)
    C.cerrar_lector(conn)
    if "--sin-diario" in sys.argv:
        print("[MEDICION] --sin-diario: diario no escrito (defect_log intacto)")
        sys.exit(0 if veredicto == "VERDE" else 1)
    # Event sourcing: la observación queda en el diario (fuera del hash de estado).
    # Guard total (ADR-015): defect_log también está protegido; la escritura del
    # veredicto entra con sesión de motor (token TX_OWNER) en su conexión designada.
    conn_w = C.connect()
    try:
        C.abrir_sesion_escritura(conn_w)
        for cid, ok, detalle in resultados:
            C.registrar_defecto(conn_w, cid, "FORENSIC_AUDIT" if not ok else "AUDIT_OK",
                                detalle[:400], "ROJO" if not ok else "VERDE")
        if toctou:
            C.registrar_defecto(conn_w, "TOCTOU", "STATE_CHANGED_MID_VALIDATION",
                                f"el estado mutó durante la validación ({h[:16]}… → {h_fin[:16]}…): "
                                "el hash impreso puede no corresponder a lo leído — re-ejecutar", "ROJO")
        tgd_diagnostic_check.sellar_checkpoint(conn_w, h, toctou)
        C.cerrar_sesion_escritura(conn_w)
    except Exception:
        conn_w.rollback()
        raise
    finally:
        C.checkpoint_cerrado(conn_w)
    sys.exit(0 if veredicto == "VERDE" else 1)


if __name__ == "__main__":
    # Fase 5 (VALIDADOR-SIN-VEREDICTO-TRAZA, A12/A13 — handoff del Auditor 5):
    # ante un esquema malformado o cualquier fallo no previsto, el validador
    # imprime SIEMPRE una línea VEREDICTO (fail-closed estructurado) en vez de
    # un traceback: un pipeline que busque 'VEREDICTO:' encuentra el fallo y el
    # código de salida; el crash desnudo era un fail-closed accidental.
    try:
        main()
    except SystemExit:
        raise
    except Exception as exc:
        print(f"VEREDICTO: ROJO — esquema ilegible: {type(exc).__name__}: {exc}")
        sys.exit(1)
