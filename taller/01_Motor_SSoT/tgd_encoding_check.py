#!/usr/bin/env python3
# Autoriza: ADR-HQ-ENCODING-CHECK (deteccion temprana de falsos negativos por encoding)
# -*- coding: utf-8 -*-
# Cabecera de conexiones: filesystem -> arbol a escanear (solo lectura);
# tgd_common -> canon (rutas posix de los hallazgos); re/codecs stdlib. No escribe.
"""tgd_encoding_check.py — caza problemas de encoding antes de que mientan.

Un falso negativo clasico: verificar un marcador con acentos sobre un texto
leido con otro codec y concluir «no esta» cuando si esta. Este escaneo
recorre el arbol y marca, por archivo: BOM UTF-16, UTF-8 invalido, bytes
nulos, caracteres de reemplazo (U+FFFD) y patrones tipicos de mojibake
(UTF-8 decodificado como Latin-1: Ã¡, â€...). Sale con codigo 1 si hay
hallazgos: es una puerta temprana, usable en scripts y en la bateria (P41).

Uso: python -B 01_Motor_SSoT/tgd_encoding_check.py [ruta] [--json]
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as _C

_SKIP_DIRS = {"node_modules", ".git", "__pycache__", "target", "venv_juez", "venv", ".venv"}
_EXTS = {".py", ".mjs", ".js", ".json", ".md", ".css", ".html", ".toml", ".yml", ".yaml", ".txt"}
# Patrones construidos por codepoints: el propio detector no debe contener
# los literales que busca (auto-deteccion). Ã¡ = U+00C3 U+00A1, etc.
_MOJIS = ["".join(chr(c) for c in (195, 161)), "".join(chr(c) for c in (195, 169)),
          "".join(chr(c) for c in (195, 173)), "".join(chr(c) for c in (195, 179)),
          "".join(chr(c) for c in (195, 186)), "".join(chr(c) for c in (195, 177)),
          "".join(chr(c) for c in (195, 145)), "".join(chr(c) for c in (226, 8364)),
          "".join(chr(c) for c in (194, 191)), "".join(chr(c) for c in (194, 161))]
_REPL = chr(0xFFFD)
# Los propios detectores contienen los patrones buscados por diseno: fuera.
_SELF = {"tgd_encoding_check.py", "encoding_scan.mjs"}


def escanear(raiz):
    hashes = []
    for root, dirs, files in os.walk(raiz):
        dirs[:] = [d for d in dirs if d not in _SKIP_DIRS and not d.startswith(".")]
        for nombre in sorted(files):
            if nombre in _SELF or os.path.splitext(nombre)[1].lower() not in _EXTS:
                continue
            ruta = os.path.join(root, nombre)
            rel = _C.canon(os.path.relpath(ruta, raiz))
            try:
                datos = open(ruta, "rb").read()
            except OSError as e:
                hashes.append({"archivo": rel, "tipo": "ilegible", "detalle": str(e)[:120]})
                continue
            if datos[:2] in (b"\xff\xfe", b"\xfe\xff"):
                hashes.append({"archivo": rel, "tipo": "bom_utf16",
                               "detalle": "BOM UTF-16: el lector UTF-8 vera basura o nada"})
                continue
            if b"\x00" in datos:
                hashes.append({"archivo": rel, "tipo": "bytes_nulos",
                               "detalle": f"{datos.count(bytes([0]))} byte(s) NUL en archivo de texto"})
                continue
            try:
                texto = datos.decode("utf-8")
            except UnicodeDecodeError as e:
                hashes.append({"archivo": rel, "tipo": "utf8_invalido",
                               "detalle": f"byte invalido en posicion {e.start}: {e.reason}"})
                continue
            n_repl = texto.count(_REPL)
            if n_repl:
                hashes.append({"archivo": rel, "tipo": "mojibake_reemplazo",
                               "detalle": f"{n_repl} caracter(es) de reemplazo U+FFFD"})
            for patron in _MOJIS:
                n = texto.count(patron)
                if n:
                    hashes.append({"archivo": rel, "tipo": "mojibake_patron",
                                   "detalle": f"patron {patron!r} x{n} (posible doble encoding)"})
                    break
    return hashes


def main():
    ap = argparse.ArgumentParser(description="detecta problemas de encoding en el arbol (falsos negativos)")
    ap.add_argument("ruta", nargs="?", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    hallazgos = escanear(a.ruta)
    if a.json:
        print(json.dumps({"ruta": a.ruta, "hallazgos": hallazgos, "total": len(hallazgos)},
                         ensure_ascii=False, indent=1))
    else:
        if not hallazgos:
            print(f"[ENCODING] limpio: 0 hallazgos en {a.ruta}")
        else:
            print(f"[ENCODING] {len(hallazgos)} hallazgo(s) en {a.ruta}:")
            for h in hallazgos:
                print(f"  {h['archivo']}: {h['tipo']} — {h['detalle']}")
    return 1 if hallazgos else 0


if __name__ == "__main__":
    sys.exit(main())
