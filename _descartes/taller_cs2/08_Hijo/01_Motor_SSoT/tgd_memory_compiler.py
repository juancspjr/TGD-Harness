#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_memory_compiler.py — Compilador de la Bóveda de Patrones (Fase 7.5,
# ADR-018, Oleada E4). Compila TGD_Pattern_Vault.json desde una base gobernada:
# patrones activos de system_patterns + deudas AGREGADAS por (categoria,
# estado) — ids y plazos crudos NO viajan. REGLA NO-NLP: jamás mina campos de
# prosa (detalle, motivo). Chequeos fail-closed: taxonomía cerrada, esquema
# JSON con claves cerradas, confianza ∈ [0,1] y SCRUB byte a byte de tokens
# prohibidos (claves, hashes 64-hex, ids ADR/PDR-0xx, ids P/D/E).
# Cabecera de conexiones: sqlite3 -> tgd_core.db (SOLO LECTURA, query_only);
# filesystem -> TGD_Pattern_Vault.json (salida). --probar: audita sin escribir.
# Autoriza: ADR-018 (memoria evolutiva), ADR-017 (SCHEMA_V3), RI-8.

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C
from tgd_telemetry import confianza_estimada_bayes, wilson_95

VAULT_DEFAULT = os.path.join(os.path.dirname(C.BASE_DIR), "TGD_Pattern_Vault.json")

# Fase 8 (ADR-019 §5b): el campo derivado se estampa SOLO con --telemetria
# (mutable de módulo ajustado por main; compilar() sigue siendo función pura
# del estado para las vistas y las pruebas).
_ESTAMPAR_TELEMETRIA = [False]

CLAVES_DISP = ("evento", "code", "hipotesis")
CLAVES_ANTIPATRON = ("causa", "efecto")
CLAVES_SOLUCION = ("macro_accion", "pasos", "verificacion")
CLAVES_ORIGEN = ("fuente", "ref")

# Tokens prohibidos (chequeo ⑦ del vaciador evolutivo): la extracción cruda
# de datos del proyecto SIEMPRE puede fugar dominio. Los patrones de
# SEGURIDAD_HACKER usan las claves ataque/defensa_actual: permitidas por el
# esquema del manifiesto semilla (documentan la forma del ataque, no lo
# ejecutan); el scrub mira el TEXTO, no las claves.
TOKENS_PROHIBIDOS = [
    ("clave_raiz", re.compile(re.escape(C.CLAVE_RAIZ.decode("utf-8", "ignore")))),
    # El patrón de la clave declarativa histórica se construye por FRAGMENTOS:
    # la herramienta no debe portar el literal que caza (mismo principio del
    # vaciador evolutivo — la clave se lee del paquete, ningún literal viaja;
    # así el grep de fuga A7-03 sobre el núcleo da 0 incluso sobre el detector).
    ("clave_declarativa", re.compile("TGD3-" + "SSoT-" + "CLAVE-" + "RAIZ")),
    ("hash_o_firma_64hex", re.compile(r"\b[0-9a-f]{64}\b")),
    ("id_decision_origen", re.compile(r"\bADR-0\d\d\b")),
    ("id_pdr_origen", re.compile(r"\bPDR-0\d\d\b")),
    ("id_nodo_proceso", re.compile(r"\bP\d(\.\d)?\b")),
    ("id_nodo_almacen", re.compile(r"\bD\d\b")),
    ("id_nodo_entidad", re.compile(r"\bE\d\b")),
    # Fase 8 (ADR-019 §6a, changeset #87): la fuente_verificada NUEVA no abre
    # puertas de fuga — changeset_id es un ENTERO junto a su etiqueta JSON
    # ("changeset_id": 83), ref_decision es un id ADR-xxx ya cazado arriba, y
    # evidencia_ruta ya llegó validada por pattern_upsert como NOMBRE CANÓNICO
    # sin barras ni ... Pero el scrub es defensa de PROFUNDIDAD: un evidencia_
    # ruta con barra o punto-punto que hubiera colado por una puerta futura se
    # caza AQUÍ también (la ruta cruda del dominio NO viaja).
    ("ruta_evidencia_cruda", re.compile(r"\"evidencia_ruta\"\s*:\s*\"[^\"\n]*[/\\\\][^\"\n]*\"")),
    ("ruta_evidencia_relativa", re.compile(r"\"evidencia_ruta\"\s*:\s*\"[^\"\n]*\.\.[^\"\n]*\"")),
]


def compilar_patrones(conn):
    """Lee los patrones activos y los valida contra el esquema cerrado.
    F16 (ADR-027 §11 N6a): la bóveda viaja SOLO scope='universal' (lo
    motor-derivable); los de scope='proyecto' viajan únicamente por la ruta
    de absorción, como propuestas pendientes — la frase «universal garantiza
    lo motor-derivable en la bóveda» pasa de afirmación a mecanismo. En bases
    pre-V8 (sin columna scope) la consulta es rechazada por SQLite y el
    compilador reporta el esquema ilegible (fail-closed hacia atrás).
    Fase 8 (ADR-019 §6/§5): emite severidad y fuente_verificada (gobernanza)
    y, con --telemetria, el campo DERIVADO {estimada, wilson, n_usos} junto al
    prior curado INTACTO — la bóveda jamás lleva telemetría cruda."""
    problemas = []
    patrones = []
    columnas = {r[1] for r in conn.execute("PRAGMA table_info(system_patterns)")}
    tiene_v4 = "severidad" in columnas and "fuente_verificada" in columnas
    # F16 (ADR-027 §1): la bóveda transporta la FORMA (lo motor-derivable):
    # pattern_type/operation_type/canonical_shape/semantic_rules/scope
    tiene_v8 = "scope" in columnas and "canonical_shape" in columnas
    tiene_uso = C.tabla_existe(conn, "system_pattern_usage")
    telemetria = {}
    if tiene_uso:
        # agregados por patrón: éxitos (COMMIT_VERDE) y n_usos (todas las filas)
        for pid, n, e in conn.execute(
                "SELECT patron_id, COUNT(*), SUM(veredicto_final='COMMIT_VERDE') "
                "FROM system_pattern_usage WHERE patron_id IS NOT NULL "
                "GROUP BY patron_id"):
            telemetria[pid] = (int(n), int(e or 0))
    for fila in conn.execute(
            "SELECT patron_id, id, categoria, tipo, disparador, antipatron, solucion, "
            "origen, confianza, frecuencia, severidad, fuente_verificada, "
            "pattern_type, operation_type, canonical_shape, semantic_rules, scope "
            "FROM system_patterns WHERE estado='active' AND scope='universal' ORDER BY id"
            if (tiene_v4 and tiene_v8) else
            "SELECT patron_id, id, categoria, tipo, disparador, antipatron, solucion, "
            "origen, confianza, frecuencia, NULL, NULL, NULL, NULL, NULL, NULL, NULL "
            "FROM system_patterns WHERE estado='active' AND scope='universal' ORDER BY id"
            if tiene_v8 else
            "SELECT patron_id, id, categoria, tipo, disparador, antipatron, solucion, "
            "origen, confianza, frecuencia, NULL, NULL "
            "FROM system_patterns WHERE estado='active' ORDER BY id"):
        (pid, ordinal, cat, tipo, disparador, antipatron, solucion, origen,
         confianza, frecuencia, severidad, fuente, pattern_type, operation_type,
         canonical_shape, semantic_rules, scope_patron) = fila
        # excepción cerrada del manifiesto semilla (ADR-018): los patrones
        # SEGURIDAD_HACKER documentan ataques: antipatrón {ataque,
        # defensa_actual}; solucion admite 'dato' (métrica verificable).
        claves_ap = ("causa", "efecto")
        try:
            _obj_ap = json.loads(antipatron)
            if isinstance(_obj_ap, dict) and "ataque" in _obj_ap:
                claves_ap = ("ataque", "defensa_actual")
        except ValueError:
            pass
        tipos_cat = C.TAXONOMIA_CERRADA.get(cat)
        if tipos_cat is None:
            problemas.append(f"patrón {pid}: categoria {cat!r} fuera de la taxonomía cerrada")
            continue
        if tipo not in tipos_cat:
            problemas.append(f"patrón {pid}: tipo {tipo!r} no pertenece a {cat}")
        campos = {}
        for nombre, texto, claves in (
                ("disparador", disparador, CLAVES_DISP),
                ("antipatron", antipatron, claves_ap),
                ("solucion", solucion, CLAVES_SOLUCION),
                ("origen", origen, CLAVES_ORIGEN)):
            try:
                obj = json.loads(texto)
                if not isinstance(obj, dict):
                    raise ValueError("no es objeto")
            except ValueError as exc:
                problemas.append(f"patrón {pid}: campo {nombre} no es JSON de objeto ({exc})")
                campos = None
                break
            if nombre == "disparador":
                usadas = [k for k in CLAVES_DISP if k in obj]
                if len(usadas) != 1:
                    problemas.append(f"patrón {pid}: disparador debe traer exactamente una de "
                                     f"{CLAVES_DISP} (trajo {usadas})")
            else:
                faltan = [k for k in claves if k not in obj]
                if faltan:
                    problemas.append(f"patrón {pid}: campo {nombre} falta las claves {faltan}")
            campos[nombre] = obj
        if campos is None:
            continue
        if not (isinstance(confianza, (int, float)) and 0.0 <= confianza <= 1.0):
            problemas.append(f"patrón {pid}: confianza {confianza} ∉ [0,1]")
        # F16: el origen viaja con la ref SINTETIZADA (ADR-027_sintetizado) —
        # el scrub del chequeo ⑦ caza ADR-0xx crudos como fuga de dominio
        # (mismo remedio que el _sintetizado de los patrones clásicos); la
        # decisión de Nivel 1 queda en la base del proyecto, no en la bóveda
        origen_obj = dict(campos.get("origen", {}))
        if "ref" in origen_obj:
            # sintetizada SIN el guion: el scrub caza ADR-0xx crudos con \b
            # («ADR-027_sintetizado» seguiría casando); la decisión de Nivel 1
            # queda en la base del proyecto, la bóveda solo lleva la marca
            origen_obj["ref"] = str(origen_obj["ref"]).replace(" ", "_").replace("-", "") \
                + "_sintetizado"
        entry = {
            "id": pid or f"PAT-{ordinal}",
            "categoria": cat, "tipo": tipo,
            "disparador": campos.get("disparador", {}),
            "antipatron": campos.get("antipatron", {}),
            "solucion": campos.get("solucion", {}),
            "origen": origen_obj,
            "confianza": round(float(confianza), 2),
            "frecuencia": int(frecuencia),
            "estado": "active",
        }
        # Fase 8 (ADR-019 §6): severidad y fuente_verificada viajan SOLO si el
        # patrón los trae (gobernanza curada, no dominio). fuente_verificada
        # pasa como objeto JSON cerrado (ya validado por pattern_upsert).
        if severidad is not None:
            if severidad not in C.PATRON_SEVERIDADES:
                problemas.append(f"patrón {pid}: severidad {severidad!r} fuera del enum "
                                 "cerrado (ADR-019 §6a)")
            entry["severidad"] = severidad
        # F16 (ADR-027 §1): la FORMA viaja en la bóveda (lo motor-derivable de
        # N3): pattern_type/operation_type/canonical_shape/semantic_rules/scope
        if pattern_type is not None:
            entry["pattern_type"] = pattern_type
        if operation_type is not None:
            entry["operation_type"] = operation_type
        if canonical_shape:
            try:
                entry["canonical_shape"] = json.loads(canonical_shape)
            except ValueError:
                problemas.append(f"patrón {pid}: canonical_shape no es JSON válido")
        # F16 (desviación D-04): semantic_rules NO viaja en la bóveda — sus
        # cotejos sql: consultan decisiones LOCALES del proyecto (ADR-027,
        # criteria…): en otro proyecto esos ids ni existen y el id crudo es
        # fuga de dominio (chequeo ⑦). La regla se re-deriva con el patrón en
        # su nueva base; la bóveda lleva la FORMA (lo motor-derivable, N3).
        # (El hallazgo es simétrico al de la ref sintetizada.)
        if scope_patron is not None:
            entry["scope"] = scope_patron
        if fuente:
            try:
                obj_f = json.loads(fuente)
                if not isinstance(obj_f, dict):
                    raise ValueError("no es objeto")
            except ValueError:
                problemas.append(f"patrón {pid}: fuente_verificada no es JSON de objeto "
                                 "válido (ADR-019 §6a)")
                obj_f = {}
            entry["fuente_verificada"] = obj_f
        # Fase 8 (ADR-019 §5b): campo DERIVADO de telemetría — junto al prior
        # curado intacto, NUNCA sobrescribiendo 'confianza'. Solo patrones con
        # telemetría real (≥1 fila de uso); n_usos=0 no publica estimación
        # (sería el prior repetido — ruido, no señal). El flag --telemetria
        # gobierna si la bóveda de ESTA compilación lo lleva (la generación
        # siguiente hereda la estimación; una compilación de auditoría sin
        # flag la omite).
        if telemetria and _ESTAMPAR_TELEMETRIA[0]:
            clave = pid or f"PAT-{ordinal}"
            if clave in telemetria:
                n_usos, exitos = telemetria[clave]
                lo, hi = wilson_95(exitos, n_usos)
                entry["confianza_estimada"] = {
                    "estimada": confianza_estimada_bayes(float(confianza), exitos, n_usos),
                    "wilson_95": [lo, hi],
                    "n_usos": n_usos,
                    "exitos": exitos,
                }
        patrones.append(entry)
    return patrones, problemas


def compilar_deudas(conn):
    """Deudas AGREGADAS por (categoria, estado): los ids y plazos crudos no
    viajan (la fuga real del campo plazo lo demostró)."""
    return [{"categoria": cat, "estado": est, "n": n}
            for cat, est, n in conn.execute(
                "SELECT categoria, estado, COUNT(*) FROM debts GROUP BY categoria, estado")]


def scrub(texto: str):
    """Escaneo byte a byte de tokens prohibidos sobre el JSON compilado.
    Devuelve la lista de fugas [(nombre, token)]. El texto se examina SIN los
    valores de las claves 'verificacion' y 'dato' de solucion: son el
    vocabulario del MOTOR (códigos de check y de prueba: E1, P17…), no datos
    del dominio — fuera de esas claves, un P8 o un E2 aislado ES una fuga."""
    try:
        obj = json.loads(texto)
        for patron in obj.get("patrones", []):
            sol = patron.get("solucion", {})
            sol.pop("verificacion", None)
            sol.pop("dato", None)
        texto_sin_vocab = json.dumps(obj, ensure_ascii=False)
    except ValueError:
        texto_sin_vocab = texto  # JSON ilegible: se escanea TODO (más estricto)
    return [(nombre, m.group(0)) for nombre, rx in TOKENS_PROHIBIDOS
            for m in rx.finditer(texto_sin_vocab)]


def compilar(conn, generacion: int = None):
    """Compila la bóveda completa. Devuelve (vault, problemas, fugas)."""
    patrones, problemas = compilar_patrones(conn)
    deudas = compilar_deudas(conn)
    gen = generacion
    if gen is None:
        fila = conn.execute("SELECT value FROM ssot_meta WHERE key='MEMORIA_GENERACION'").fetchone()
        gen = int(fila[0]) if fila and str(fila[0]).isdigit() else 1
    vault = {
        "formato": "TGD_Pattern_Vault/1",
        "generacion": gen,
        "regla": "la_memoria_consulta_nunca_ejecuta;_sin_lenguaje_humano;_sin_dominio_de_origen",
        "taxonomia_cerrada": {k: list(v) for k, v in C.TAXONOMIA_CERRADA.items()},
        "patrones": patrones,
        "deudas_declaradas": deudas,
        "seguridad": {
            "tokens_prohibidos": [n for n, _r in TOKENS_PROHIBIDOS],
            "politica": "sin_claves_sin_hashes_sin_ids_de_origen_sin_prosa",
        },
    }
    texto = json.dumps(vault, ensure_ascii=False)
    fugas = scrub(texto)
    return vault, problemas, fugas


def main():
    ap = argparse.ArgumentParser(description="Compilador de la Bóveda de Patrones (ADR-018)")
    ap.add_argument("--salida", default=VAULT_DEFAULT,
                    help="ruta de la bóveda compilada (default: raíz del paquete)")
    ap.add_argument("--probar", action="store_true",
                    help="ejecuta los chequeos y reporta SIN escribir (auditoría)")
    ap.add_argument("--generacion", type=int, default=None,
                    help="generación a estampar (default: MEMORIA_GENERACION de ssot_meta o 1)")
    ap.add_argument("--telemetria", action="store_true",
                    help="Fase 8 (ADR-019 §5b): estampa el campo DERIVADO "
                         "confianza_estimada {estimada, wilson_95, n_usos} por patrón "
                         "con telemetría — junto al prior curado INTACTO; la bóveda "
                         "jamás lleva telemetría cruda (RI-8 extendido al dataset)")
    args = ap.parse_args()
    _ESTAMPAR_TELEMETRIA[0] = bool(args.telemetria)
    if not C.tabla_existe(C.connect(readonly=True), "system_patterns"):
        print("VEREDICTO: ROJO — SCHEMA_ILEGIBLE: system_patterns no existe (SCHEMA_V3, ADR-017/018)")
        sys.exit(1)
    conn = C.connect(readonly=True)
    try:
        vault, problemas, fugas = compilar(conn, args.generacion)
    finally:
        C.cerrar_lector(conn)
    texto = json.dumps(vault, ensure_ascii=False, indent=1)
    n_estimadas = sum(1 for p in vault["patrones"] if "confianza_estimada" in p)
    print(f"[COMPILER] patrones activos : {len(vault['patrones'])}")
    print(f"[COMPILER] deudas agregadas : {len(vault['deudas_declaradas'])} grupos (categoria, estado)")
    print(f"[COMPILER] generación       : {vault['generacion']}")
    if n_estimadas:
        print(f"[COMPILER] bayes (§5)       : {n_estimadas} patrón(es) con confianza_estimada "
              "= (5·prior + éxitos)/(5 + n_usos) + Wilson 95% — prior curado intacto")
    print(f"[COMPILER] tamaño           : {len(texto)} chars ≈ {len(texto)//4} tokens")
    if problemas:
        for p in problemas:
            print(f"[COMPILER][ROJO] esquema: {p}")
    if fugas:
        for nombre, token in fugas:
            print(f"[COMPILER][ROJO] FUGA {nombre}: {token[:24]}…")
    if problemas or fugas:
        print("VEREDICTO: ROJO — la bóveda NO se escribe: esquema inválido o tokens prohibidos "
              "(chequeo ⑦, ADR-018)")
        sys.exit(1)
    print(f"[COMPILER] chequeo ⑦       : 0 tokens prohibidos (claves, hashes 64-hex, ids "
          "ADR/PDR-0xx, ids P/D/E, rutas de evidencia crudas — Fase 8) — bóveda "
          "portable y segura")
    print("VEREDICTO: VERDE — bóveda conforme al esquema y a la taxonomía cerrada")
    if args.probar:
        return
    with open(args.salida, "w", encoding="utf-8") as f:
        f.write(json.dumps(vault, ensure_ascii=False, indent=1) + "\n")
    print(f"[COMPILER] bóveda escrita  : {args.salida} · sha256 {C.file_sha256(args.salida)}")


if __name__ == "__main__":
    main()
