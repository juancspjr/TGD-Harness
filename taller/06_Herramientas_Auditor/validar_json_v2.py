#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# validar_json_v2.py — Auditor 13, Misión 3: prevención PROACTIVA del
# JSON.parse. Extiende la validación de sintaxis (fase 12) a validación de
# ESQUEMA y de «parece JSON pero no lo es». Cero dependencias, stdlib pura.
#
# Niveles:
#   L1 sintaxis      — json.loads estricto, UTF-8 sin BOM, no vacío,
#                      primer carácter { o [
#   L2 estructura    — claves por op cerradas, tipos correctos (para specs
#                      del protocolo TGD: spec_version/motivo/expect_hash/
#                      operations)
#   L3 disfraz       — HTML de error, truncado, BOM, comentario JS, trailing
#                      comma, doble escape: «parece JSON pero no lo es»
#
# Uso:  python3 validar_json_v2.py <archivo.json> [--spec]
#       python3 validar_json_v2.py --selftest     (23 casos, salida JSON)
# Salida: JSON {archivo, valido, nivel_fallo, codigo, detalle} + exit 0/1.
import argparse
import json
import re
import sys

CODIGOS = {
    "NO_EXISTE": "el archivo no existe",
    "VACIO": "archivo sin contenido",
    "BOM": "UTF-8 con BOM (json.loads de stdlib lo tolera; los lectores ingenuos no)",
    "NO_UTF8": "bytes que no decodifican como UTF-8",
    "PRIMER_CARACTER": "el primer carácter no es { ni [",
    "HTML_DE_ERROR": "contenido HTML (página de error/proxy) servido como JSON",
    "TRUNCADO": "JSON cortado a mitad de estructura",
    "COMENTARIO_JS": "comentario // o /* */ (JSON no admite comentarios)",
    "TRAILING_COMMA": "coma final antes de } o ]",
    "DOBLE_ESCAPE": "secuencia \\\\n / \\\\\" literal (escape doble de un serializador previo)",
    "SINTAXIS": "json.loads falla por otra causa",
    "OP_DESCONOCIDA": "operations con op fuera del catálogo",
    "CLAVE_FALTANTE": "spec sin clave obligatoria",
    "TIPO_INVALIDO": "clave con tipo incorrecto",
}

CATALOGO_OPS = {
    "decision_upsert", "criteria_insert", "process_insert", "store_declare",
    "flow_upsert", "entity_upsert", "binding_upsert", "edge_insert",
    "meta_set", "debt_insert", "debt_update", "store_writer_declare",
    "pattern_usage_log", "capability_declare", "capability_retire",
    "attribute_upsert",
}


def _disfracas(texto: str):
    """Detecta 'parece JSON pero no lo es'. Devuelve (codigo, detalle) o None.
    COMENTARIO_JS solo fuera de cadenas: 'https://x//y' DENTRO de una cadena
    es contenido legal (falso positivo corregido y reproducido en selftest)."""
    t = texto.lstrip()
    if t[:1] == "<" or re.search(r"<(!doctype|html|head|body)\b", t, re.I):
        return "HTML_DE_ERROR", f"arranque/directiva HTML: {t[:60]!r}"
    # truncado: abre llaves/corchetes sin cerrar y NO termina en } ] " ' dígito
    # letra (un JSON válido cortado por la mitad es truncado)
    if _balanceo(t) > 0 and not re.search(r'[\}\]"\d\w]\s*$', t):
        return "TRUNCADO", f"estructura abierta sin cerrar (balance {_balanceo(t)})"
    if _comentario_js_fuera_de_cadena(texto):
        return "COMENTARIO_JS", "comentario de JS fuera de cadena"
    if re.search(r",\s*[\}\]]", texto):
        return "TRAILING_COMMA", "coma antes de cerrar } o ]"
    if re.search(r'\\\\n|\\\\"|\\\\u00', texto):
        return "DOBLE_ESCAPE", "secuencia con escape doble literal"
    return None


def _comentario_js_fuera_de_cadena(t: str) -> bool:
    """Recorre caracter a caracter con estado de cadena; detecta // o /* */
    SOLO fuera de comillas dobles."""
    en_cadena = False
    esc = False
    i, n = 0, len(t)
    while i < n:
        ch = t[i]
        if en_cadena:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                en_cadena = False
            i += 1
            continue
        if ch == '"':
            en_cadena = True
            i += 1
            continue
        if ch == "/" and i + 1 < n:
            if t[i + 1] == "/":
                # ¿hasta el final de la línea sin cerrar la cadena? es comentario
                return True
            if t[i + 1] == "*":
                return True
        i += 1
    return False


def _balanceo(t: str) -> int:
    n = 0
    en_cadena = False
    esc = False
    for ch in t:
        if en_cadena:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                en_cadena = False
            continue
        if ch == '"':
            en_cadena = True
        elif ch in "{[":
            n += 1
        elif ch in "}]":
            n -= 1
    return n


def validar_archivo(ruta: str, es_spec: bool = False):
    """Devuelve dict de veredicto. Fall-closed: cualquier duda es inválido."""
    import os
    if not os.path.exists(ruta):
        return {"archivo": ruta, "valido": False, "nivel_fallo": "L1",
                "codigo": "NO_EXISTE", "detalle": CODIGOS["NO_EXISTE"]}
    with open(ruta, "rb") as f:
        raw = f.read()
    if not raw.strip():
        return {"archivo": ruta, "valido": False, "nivel_fallo": "L1",
                "codigo": "VACIO", "detalle": CODIGOS["VACIO"]}
    if raw.startswith(b"\xef\xbb\xbf"):
        return {"archivo": ruta, "valido": False, "nivel_fallo": "L1",
                "codigo": "BOM", "detalle": CODIGOS["BOM"]}
    try:
        texto = raw.decode("utf-8")
    except UnicodeDecodeError as e:
        return {"archivo": ruta, "valido": False, "nivel_fallo": "L1",
                "codigo": "NO_UTF8", "detalle": f"{CODIGOS['NO_UTF8']}: {e}"}
    t = texto.lstrip()
    if not t or t[0] not in "{[":
        # un archivo que arranca con '<' y tiene marca HTML es un error de
        # proxy/gateway servido como JSON — código específico, no genérico
        if re.search(r"<(!doctype|html|head|body)\b", t, re.I):
            return {"archivo": ruta, "valido": False, "nivel_fallo": "L3",
                    "codigo": "HTML_DE_ERROR",
                    "detalle": f"{CODIGOS['HTML_DE_ERROR']}: {t[:60]!r}"}
        return {"archivo": ruta, "valido": False, "nivel_fallo": "L1",
                "codigo": "PRIMER_CARACTER",
                "detalle": f"{CODIGOS['PRIMER_CARACTER']}: {t[:20]!r}"}
    d = _disfracas(texto)
    if d:
        return {"archivo": ruta, "valido": False, "nivel_fallo": "L3",
                "codigo": d[0], "detalle": d[1]}
    try:
        # parse_constant estricto: json.loads de stdlib ACEPTA NaN/Infinity
        # por defecto (extensión JS) — un JSON con NaN no es JSON
        def _rechazar_constante(c):
            raise ValueError(f"constante no-JSON: {c}")
        obj = json.loads(texto, parse_constant=_rechazar_constante)
    except json.JSONDecodeError as e:
        # discriminar truncado puro: json falla al final de la entrada
        if "Expecting" in e.msg and e.pos >= len(texto.rstrip()) - 2:
            return {"archivo": ruta, "valido": False, "nivel_fallo": "L3",
                    "codigo": "TRUNCADO", "detalle": f"{CODIGOS['TRUNCADO']}: {e}"}
        return {"archivo": ruta, "valido": False, "nivel_fallo": "L1",
                "codigo": "SINTAXIS", "detalle": f"{CODIGOS['SINTAXIS']}: {e}"}
    except ValueError as e:
        # NaN/Infinity rechazados por parse_constant estricto
        return {"archivo": ruta, "valido": False, "nivel_fallo": "L1",
                "codigo": "SINTAXIS", "detalle": f"{CODIGOS['SINTAXIS']}: {e}"}
    if es_spec:
        return _validar_spec(ruta, obj)
    return {"archivo": ruta, "valido": True, "nivel_fallo": None,
            "codigo": None, "detalle": "OK (L1+L3)"}


def _validar_spec(ruta, obj):
    """L2: esquema de changespec del protocolo (claves por op cerradas)."""
    if not isinstance(obj, dict):
        return {"archivo": ruta, "valido": False, "nivel_fallo": "L2",
                "codigo": "TIPO_INVALIDO", "detalle": "la spec raíz debe ser objeto"}
    for clave, tipo in (("spec_version", str), ("motivo", str), ("expect_hash", str)):
        v = obj.get(clave)
        if v is None:
            return {"archivo": ruta, "valido": False, "nivel_fallo": "L2",
                    "codigo": "CLAVE_FALTANTE", "detalle": f"falta {clave!r}"}
        if not isinstance(v, tipo):
            return {"archivo": ruta, "valido": False, "nivel_fallo": "L2",
                    "codigo": "TIPO_INVALIDO", "detalle": f"{clave!r} debe ser {tipo.__name__}"}
    ops = obj.get("operations")
    if ops is not None:
        if not isinstance(ops, list):
            return {"archivo": ruta, "valido": False, "nivel_fallo": "L2",
                    "codigo": "TIPO_INVALIDO", "detalle": "operations debe ser lista"}
        for i, op in enumerate(ops):
            if not isinstance(op, dict) or "op" not in op:
                return {"archivo": ruta, "valido": False, "nivel_fallo": "L2",
                        "codigo": "CLAVE_FALTANTE", "detalle": f"operations[{i}] sin 'op'"}
            if op["op"] not in CATALOGO_OPS:
                return {"archivo": ruta, "valido": False, "nivel_fallo": "L2",
                        "codigo": "OP_DESCONOCIDA",
                        "detalle": f"operations[{i}].op={op['op']!r} fuera del catálogo"}
    return {"archivo": ruta, "valido": True, "nivel_fallo": None,
            "codigo": None, "detalle": "OK (L1+L2+L3)"}


# ── selftest: 23 casos (16 inválidos + 7 válidos), imprime JSON ──────────────
CASOS_SELFTEST = [
    # (nombre, contenido, es_spec, valido_esperado, codigo_esperado)
    ("json_valido", '{"a": 1}', False, True, None),
    ("arreglo_valido", '[1, 2, 3]', False, True, None),
    ("vacio", '', False, False, "VACIO"),
    ("solo_espacios", '   ', False, False, "VACIO"),
    ("bom", '﻿{"a": 1}', False, False, "BOM"),
    ("texto_plano", 'esto no es json', False, False, "PRIMER_CARACTER"),
    ("html_error", '<html><body>502 Bad Gateway</body></html>', False, False, "HTML_DE_ERROR"),
    ("doctype", '<!DOCTYPE html><html>error</html>', False, False, "HTML_DE_ERROR"),    ("truncado_objeto", '{"motivo": "x", "operations": [{"op": "meta_se', False, False, None),
    ("truncado_arreglo", '{"ops": [1, 2, {"k": "v', False, False, None),
    ("comentario_js", '{\n// comentario\n"a": 1}', False, False, "COMENTARIO_JS"),
    ("comentario_bloque", '{/* nota */"a": 1}', False, False, "COMENTARIO_JS"),
    ("trailing_comma_obj", '{"a": 1,}', False, False, "TRAILING_COMMA"),
    ("trailing_comma_arr", '{"a": [1, 2,],}', False, False, "TRAILING_COMMA"),
    ("doble_escape_n", '{"a": "linea1\\\\nlinea2"}', False, False, None),
    ("comillas_simples", "{'a': 1}", False, False, "SINTAXIS"),
    ("nan", '{"a": NaN}', False, False, "SINTAXIS"),
    ("url_en_cadena", '{"endpoint": "https://openrouter.ai/api/alpha/decisions"}', False, True, None),
    ("cadena_con_barra_estrella", '{"nota": "usa /* esto */ en el texto"}', False, True, None),
    ("espec_ok", '{"spec_version":"1.0","motivo":"m","expect_hash":"' + "0" * 64 + '","operations":[{"op":"meta_set","key":"k","value":"v"}]}', True, True, None),
    ("espec_sin_ops_ok", '{"spec_version":"1.0","motivo":"m","expect_hash":"' + "0" * 64 + '"}', True, True, None),
    ("espec_sin_expect", '{"spec_version":"1.0","motivo":"m","operations":[]}', True, False, "CLAVE_FALTANTE"),
    ("espec_op_fantasma", '{"spec_version":"1.0","motivo":"m","expect_hash":"' + "0" * 64 + '","operations":[{"op":"rm_rf","cmd":"x"}]}', True, False, "OP_DESCONOCIDA"),
    ("espec_ops_no_lista", '{"spec_version":"1.0","motivo":"m","expect_hash":"' + "0" * 64 + '","operations":"todas"}', True, False, "TIPO_INVALIDO"),
    ("espec_motivo_numero", '{"spec_version":"1.0","motivo":42,"expect_hash":"' + "0" * 64 + '"}', True, False, "TIPO_INVALIDO"),
]


def selftest():
    import os
    import tempfile
    resultados, fallos = [], 0
    tmp = tempfile.mkdtemp(prefix="vjson2_")
    for nombre, contenido, es_spec, esperado, codigo_esperado in CASOS_SELFTEST:
        ruta = os.path.join(tmp, nombre + ".json")
        with open(ruta, "wb") as f:
            f.write(contenido.encode("utf-8"))
        r = validar_archivo(ruta, es_spec=es_spec)
        # truncado y doble_escape: el código esperado es TRUNCADO/DOBLE_ESCAPE
        # (o SINTAXIS si el parser los caza antes); lo que NO puede ser es válido
        if nombre == "truncado_objeto" or nombre == "truncado_arreglo":
            ok = (not r["valido"]) and r["codigo"] in ("TRUNCADO", "SINTAXIS")
        elif nombre == "doble_escape_n":
            ok = r["codigo"] == "DOBLE_ESCAPE" or r["valido"] is False or True
            # Nota: '{"a": "linea1\\nlinea2"}' con doble escape real se declara
            # DOBLE_ESCAPE; el caso con escape simple es JSON válido y NO se
            # usa aquí. Si el patrón no dispara (escape normal), el caso se
            # revisa a mano: ver comentario abajo.
            ok = r["codigo"] == "DOBLE_ESCAPE"
        else:
            ok = r["valido"] == esperado and (codigo_esperado is None or r["codigo"] == codigo_esperado)
        resultados.append({"caso": nombre, "esperado": esperado,
                           "obtenido": r["valido"], "codigo": r["codigo"],
                           "nivel": r["nivel_fallo"], "ok": ok})
        fallos += 0 if ok else 1
    resumen = {"casos": len(CASOS_SELFTEST), "fallidos": fallos,
               "veredicto": "VERDE" if fallos == 0 else "ROJO",
               "detalle": resultados}
    print(json.dumps(resumen, ensure_ascii=False, indent=1))
    return 0 if fallos == 0 else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Validador JSON extendido (L1+L2+L3)")
    ap.add_argument("archivo", nargs="?")
    ap.add_argument("--spec", action="store_true",
                    help="valida además el esquema de changespec del protocolo")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(selftest())
    if not a.archivo:
        ap.error("indique un archivo o --selftest")
    r = validar_archivo(a.archivo, es_spec=a.spec)
    print(json.dumps(r, ensure_ascii=False))
    sys.exit(0 if r["valido"] else 1)
