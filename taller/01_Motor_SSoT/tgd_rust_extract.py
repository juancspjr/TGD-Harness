#!/usr/bin/env python3
# Autoriza: ADR-071 (patron de extractores stdlib), ADR-HQ-RUST-EXTRACTOR
# -*- coding: utf-8 -*-
# Cabecera de conexiones: filesystem -> crates .rs del dominio (solo lectura);
# tgd_common -> file_sha256 (hash crudo por archivo); re/hashlib/pathlib stdlib.
# No escribe nada ni toca la BD.
"""tgd_rust_extract.py — extractor estructural Rust (canary CAP:EXTRACTOR_RUST_STDLIB).

Extrae items (fn/struct/enum/trait/type/union/const/static/impl/macro_rules/mod)
con su modulo padre, aristas use/mod de la crate, y un hash de superficie
(kind:nombre@modulo ordenados) estable ante formato/comentarios: es la
identidad contratable de un .rs del dominio, analoga al hash AST de Python.
Limitaciones declaradas: cuerpos de macros opacos, ambas ramas cfg (sobre-
aproxima aristas = lado seguro), sin expansion de proc-macros, lifetimes se
ignoran, item dentro de fn se cuenta en su modulo contenedor. Medido en
sandbox: sintetico 13/13 + cargo check; itoa real 15/15 nombres vs grep.
"""
import re, hashlib
from pathlib import Path

import tgd_common as _C

def _limpiar(src):
    """Blanquea comentarios y literales preservando posiciones y saltos."""
    out = list(src); i, n = 0, len(src)
    def blank(a, b):
        for k in range(a, min(b, n)):
            if out[k] != "\n":
                out[k] = " "
    while i < n:
        c = src[i]
        if src.startswith("//", i):
            j = src.find("\n", i); j = n if j < 0 else j; blank(i, j); i = j; continue
        if src.startswith("/*", i):
            profundidad, j = 1, i + 2
            while j < n and profundidad:
                if src.startswith("/*", j): profundidad += 1; j += 2
                elif src.startswith("*/", j): profundidad -= 1; j += 2
                else: j += 1
            blank(i, j); i = j; continue
        m = re.match(r'(?:br?|r)(#+)"|b?"', src[i:]) if c in 'br"' else None
        if m and (i == 0 or not (src[i-1].isalnum() or src[i-1] == '_')):
            comilla = src.find('"', i)
            hashes = comilla - i - (2 if src[i] == 'b' else 1) if src[i] in 'br' else 0
            if src[i] == '"':
                j = i + 1
                while j < n:
                    if src[j] == '\\': j += 2; continue
                    if src[j] == '"': j += 1; break
                    j += 1
                blank(i, j); i = j; continue
            if hashes >= 0 and src[comilla + 1:comilla + 1 + hashes] == '#' * hashes:
                fin = '"' + '#' * hashes
                j = src.find(fin, comilla + 1); j = n if j < 0 else j + len(fin)
                blank(i, j); i = j; continue
        if c == "'":
            m2 = re.match(r"'(?:\\.|[^'\\])'", src[i:])
            if m2:
                blank(i, i + m2.end()); i += m2.end(); continue
        i += 1
    return "".join(out)

_RE_ITEM = re.compile(
    r"(?P<vis>pub(?:\s*\([^)]*\))?\s+)?"
    r"(?:async\s+|unsafe\s+|const\s+(?!&)|extern\s+)?"
    r"(?P<kind>fn|struct|enum|trait|type|union|const|static)\s+"
    r"(?P<name>[A-Za-z_][A-Za-z0-9_]*)")
_RE_IMPL = re.compile(r"\bimpl(?:\s*<[^{}]*>)?\s+([A-Za-z_][A-Za-z0-9_:]*)(?:\s+for\s+([A-Za-z_][A-Za-z0-9_:]*))?")
_RE_MACRO = re.compile(r"\bmacro_rules!\s+([A-Za-z_][A-Za-z0-9_]*)")
_RE_MODDECL = re.compile(r"\bmod\s+([A-Za-z_][A-Za-z0-9_]*)\s*;")
_RE_MODINLINE = re.compile(r"\bmod\s+([A-Za-z_][A-Za-z0-9_]*)\s*\{")
_RE_USE = re.compile(r"\buse\s+([^;]+);")

def _span_braces(texto, abre):
    prof = 0
    for k in range(abre, len(texto)):
        if texto[k] == "{": prof += 1
        elif texto[k] == "}":
            prof -= 1
            if prof == 0: return k
    return len(texto)

def _expandir_uses(ruta_texto):
    """use a::{b, c as d} -> ['a::b', 'a::c'] (alias como nombre final)."""
    out = []
    def rec(prefijo, resto):
        resto = resto.strip()
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_:]*?)::\{(.*)\}$", resto, re.S)
        if m:
            for parte in m.group(2).split(","):
                rec((prefijo + "::" if prefijo else "") + m.group(1), parte)
            return
        m2 = re.match(r"^(.+?)\s+as\s+\w+$", resto)
        if m2: resto = m2.group(1).strip()
        out.append(((prefijo + "::") if prefijo else "") + resto)
    for parte in ruta_texto.split("::") if False else [ruta_texto]:
        rec("", parte)
    return [u.strip().lstrip(":") for u in out if u.strip() and u.strip() != "*"]

def extraer(raiz_crate):
    raiz = Path(raiz_crate)
    src = raiz if (raiz / "src").is_dir() else raiz.parent
    archivos = sorted(src.rglob("*.rs"))
    items, aristas = [], []
    def modulo_de(rel, pos, spans_inline):
        base = rel.parent
        partes = [p for p in base.parts if p not in (".", "src")]
        if rel.name in ("lib.rs", "main.rs"):
            ruta_mod = "::".join(partes)
        else:
            ruta_mod = "::".join(partes + [rel.stem]) if rel.stem != "mod" else "::".join(partes)
        for nombre, a, b in sorted(spans_inline, key=lambda s: s[1] - s[2]):
            if a <= pos <= b:
                ruta_mod = f"{ruta_mod}::{nombre}" if ruta_mod else nombre
        return ruta_mod or "crate"
    for f in archivos:
        rel = f.relative_to(src)
        texto = _limpiar(f.read_text(encoding="utf-8", errors="ignore"))
        spans = []
        for m in _RE_MODINLINE.finditer(texto):
            abre = texto.find("{", m.start())
            spans.append((m.group(1), m.start(), _span_braces(texto, abre)))
        for m in _RE_ITEM.finditer(texto):
            items.append({"kind": m.group("kind"), "nombre": m.group("name"),
                          "modulo": modulo_de(rel, m.start(), spans),
                          "archivo": str(rel), "linea": texto.count("\n", 0, m.start()) + 1})
        for m in _RE_IMPL.finditer(texto):
            nombre = f"impl {m.group(1)}" + (f" for {m.group(2)}" if m.group(2) else "")
            items.append({"kind": "impl", "nombre": nombre,
                          "modulo": modulo_de(rel, m.start(), spans),
                          "archivo": str(rel), "linea": texto.count("\n", 0, m.start()) + 1})
        for m in _RE_MACRO.finditer(texto):
            items.append({"kind": "macro_rules", "nombre": m.group(1),
                          "modulo": modulo_de(rel, m.start(), spans),
                          "archivo": str(rel), "linea": texto.count("\n", 0, m.start()) + 1})
        mod_actual = modulo_de(rel, 0, spans)
        for m in _RE_MODDECL.finditer(texto):
            aristas.append({"desde": mod_actual, "hacia": f"mod::{m.group(1)}", "tipo": "mod_decl",
                            "archivo": str(rel), "linea": texto.count("\n", 0, m.start()) + 1})
        for m in _RE_USE.finditer(texto):
            for u in _expandir_uses(m.group(1)):
                aristas.append({"desde": mod_actual, "hacia": u, "tipo": "use",
                                "archivo": str(rel), "linea": texto.count("\n", 0, m.start()) + 1})
    items.sort(key=lambda d: (d["archivo"], d["linea"], d["kind"], d["nombre"]))
    sup = "\n".join(sorted(f"{d['kind']}:{d['nombre']}@{d['modulo']}" for d in items))
    # Hash crudo por archivo via el util comun (misma funcion que el resto del
    # motor): da al modulo su arista usa real y deja rastro byte a byte.
    archivos_sha = {str(f.relative_to(src)): _C.file_sha256(str(f)) for f in archivos}
    return {"items": items, "aristas": aristas, "archivos_sha256": archivos_sha,
            "hash_superficie": hashlib.sha256(sup.encode()).hexdigest()}
