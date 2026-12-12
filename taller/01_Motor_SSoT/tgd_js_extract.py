#!/usr/bin/env python3
# Autoriza: ADR-071 (patron de extractores stdlib), ADR-HQ-JS-EXTRACTOR
# -*- coding: utf-8 -*-
# Cabecera de conexiones: filesystem -> fuentes .mjs/.js del dominio (solo lectura);
# tgd_common -> file_sha256 (hash crudo por archivo); re/hashlib/pathlib stdlib.
# No escribe nada ni toca la BD.
"""tgd_js_extract.py — extractor estructural JavaScript (canary CAP:EXTRACTOR_JS_STDLIB).

Espejo de tgd_rust_extract/tgd_go_extract para el dominio del frontend:
items (funcion/clase/constante/export/ruta) con su modulo, aristas de
import/export-from entre archivos del dominio, y un hash de superficie
(kind:nombre@modulo ordenados) estable ante formato/comentarios: es la
identidad contratable de una superficie .mjs/.js, analoga al hash AST de
Python. Las rutas /api/ se leen de los literales ANTES de blanquear strings
(son las aristas hacia el gateway). Limitaciones declaradas: regex/plantillas
con ${} se capturan por prefijo, imports dinamicos con expresion no numerada
no se resuelven, JSX/TS no soportados (el dominio gobernado es .mjs/.js),
sin resolucion de paquetes externos (quedan como nombre tal cual).
"""
import hashlib
import re
from pathlib import Path

import tgd_common as _C

_RE_RUTA = re.compile(r"""['"`](\/api\/[A-Za-z0-9/_$-]*)""")
_RE_IMPORT = re.compile(
    r"""\bimport\s+(?:[^'"]*?\s+from\s+)?['"]([^'"]+)['"]"""
    r"""|\bexport\s+(?:\*|\{[^}]*\})\s+from\s+['"]([^'"]+)['"]"""
    r"""|\bimport\s*\(\s*['"]([^'"]+)['"]\s*\)""")
_RE_DECL = re.compile(
    r"\b(?:async\s+)?function\s*\*?\s*([A-Za-z_$][A-Za-z0-9_$]*)"
    r"|\bclass\s+([A-Za-z_$][A-Za-z0-9_$]*)"
    r"|\b(?:const|let|var)\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*=")
_RE_EXPORT_NAMED = re.compile(r"\bexport\s+(?:async\s+)?(?:function\s*\*?\s*|class\s+|const\s+|let\s+|var\s+)([A-Za-z_$][A-Za-z0-9_$]*)")
_RE_EXPORT_LIST = re.compile(r"\bexport\s*\{([^}]*)\}")


def _limpiar(src):
    """Blanquea comentarios y literales preservando posiciones y saltos."""
    out = list(src); i, n = 0, len(src)

    def blank(a, b):
        for k in range(a, min(b, n)):
            if out[k] != "\n":
                out[k] = " "
    while i < n:
        if src.startswith("//", i):
            j = src.find("\n", i); j = n if j < 0 else j; blank(i, j); i = j; continue
        if src.startswith("/*", i):
            j = src.find("*/", i + 2); j = n if j < 0 else j + 2; blank(i, j); i = j; continue
        c = src[i]
        if c in "\"'`":
            j = i + 1
            while j < n:
                if src[j] == "\\":
                    j += 2; continue
                if src[j] == c:
                    j += 1; break
                if c != "`" and src[j] == "\n":
                    break
                j += 1
            blank(i, j); i = j; continue
        i += 1
    return "".join(out)


def _resolver(origen_rel, destino):
    """Ruta de import relativa normalizada contra el archivo origen (posix)."""
    if not destino.startswith("."):
        return destino
    base = Path(origen_rel).parent
    partes = []
    for seg in (base / destino).parts:
        if seg == "..":
            if partes:
                partes.pop()
        elif seg not in (".", ""):
            partes.append(seg)
    ruta = "/".join(partes)
    if not re.search(r"\.(mjs|js)$", ruta):
        ruta += ".mjs"
    return ruta


def extraer(raiz_dominio):
    raiz = Path(raiz_dominio)
    archivos = sorted([p for p in raiz.rglob("*") if p.suffix in (".mjs", ".js")
                       and "node_modules" not in p.parts and "__pycache__" not in p.parts])
    items, aristas = [], []
    for f in archivos:
        rel = f.relative_to(raiz)
        rel_s = rel.as_posix()
        modulo = rel_s.rsplit(".", 1)[0]
        original = f.read_text(encoding="utf-8", errors="ignore")
        for m in _RE_RUTA.finditer(original):
            ruta = m.group(1).rstrip("/")
            items.append({"kind": "ruta", "nombre": ruta, "modulo": modulo,
                          "archivo": rel_s, "linea": original.count("\n", 0, m.start()) + 1})
        for m in _RE_IMPORT.finditer(original):
            destino = m.group(1) or m.group(2) or m.group(3)
            aristas.append({"desde": modulo, "hacia": _resolver(rel_s, destino), "tipo": "import",
                            "archivo": rel_s, "linea": original.count("\n", 0, m.start()) + 1})
        limpio = _limpiar(original)
        for m in _RE_DECL.finditer(limpio):
            nombre = m.group(1) or m.group(2) or m.group(3)
            kind = "funcion" if m.group(1) else ("clase" if m.group(2) else "constante")
            items.append({"kind": kind, "nombre": nombre, "modulo": modulo,
                          "archivo": rel_s, "linea": limpio.count("\n", 0, m.start()) + 1})
        for m in _RE_EXPORT_NAMED.finditer(limpio):
            items.append({"kind": "export", "nombre": m.group(1), "modulo": modulo,
                          "archivo": rel_s, "linea": limpio.count("\n", 0, m.start()) + 1})
        for m in _RE_EXPORT_LIST.finditer(limpio):
            for parte in m.group(1).split(","):
                nombre = parte.strip().split(" as ")[-1].strip()
                if nombre:
                    items.append({"kind": "export", "nombre": nombre, "modulo": modulo,
                                  "archivo": rel_s, "linea": limpio.count("\n", 0, m.start()) + 1})
    items.sort(key=lambda d: (d["archivo"], d["linea"], d["kind"], d["nombre"]))
    sup = "\n".join(sorted(f"{d['kind']}:{d['nombre']}@{d['modulo']}" for d in items))
    archivos_sha = {str(f.relative_to(raiz)): _C.file_sha256(str(f)) for f in archivos}
    return {"items": items, "aristas": aristas, "archivos_sha256": archivos_sha,
            "hash_superficie": hashlib.sha256(sup.encode()).hexdigest()}
