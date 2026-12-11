#!/usr/bin/env python3
# Autoriza: ADR-071 (patron de extractores stdlib), ADR-HQ-GO-EXTRACTOR
# -*- coding: utf-8 -*-
# Cabecera de conexiones: filesystem -> modulos Go del dominio (solo lectura);
# tgd_common -> file_sha256 (hash crudo por archivo); re/hashlib/pathlib stdlib.
# No escribe nada ni toca la BD.
"""tgd_go_extract.py — extractor estructural Go (canary CAP:EXTRACTOR_GO_STDLIB).

Items a profundidad 0: func, metodos (Receiver).Name, type <kw> Name,
const/var (sueltos y en bloque). Aristas import (grupo o simple, con
alias/_/.), clasificadas std/interno (prefijo del modulo en go.mod)/externo.
Hash de superficie kind:nombre@paquete ordenado, estable ante comentarios.
Limitaciones declaradas: build tags se recorren todos (sobre-aproxima, lado
seguro), cgo opaco, funciones anonimas no son items, generics por nombre base.
Medido en sandbox: sintetico 9/9 exacto; fixtures reales 16/17 nombres vs
regex independiente (diferencias explicadas); compilacion NO_MEDIDA (sin
toolchain Go en esta maquina).
"""
import re, hashlib
from pathlib import Path

import tgd_common as _C

def _limpiar(src):
    out = list(src); i, n = 0, len(src)
    def blank(a, b):
        for k in range(a, min(b, n)):
            if out[k] != "\n": out[k] = " "
    while i < n:
        c = src[i]
        if src.startswith("//", i):
            j = src.find("\n", i); j = n if j < 0 else j; blank(i, j); i = j; continue
        if src.startswith("/*", i):
            j = src.find("*/", i + 2); j = n if j < 0 else j + 2; blank(i, j); i = j; continue
        if c == "`":
            j = src.find("`", i + 1); j = n if j < 0 else j + 1; blank(i, j); i = j; continue
        if c == '"':
            j = i + 1
            while j < n:
                if src[j] == '\\': j += 2; continue
                if src[j] == '"': j += 1; break
                j += 1
            # conservar el literal de import: no blanquear comillas simples de path
            i = j; continue
        if c == "'":
            m = re.match(r"'(?:\\.|[^'\\])'", src[i:])
            if m: blank(i, i + m.end()); i += m.end(); continue
        i += 1
    return "".join(out)

_RE_PKG = re.compile(r"^\s*package\s+([A-Za-z_]\w*)", re.M)
_RE_FUNC = re.compile(r"^func\s+(?:\(([^)]*)\)\s*)?([A-Za-z_]\w*)\s*(?:\[|\()", re.M)
_RE_TYPE = re.compile(r"^type\s+([A-Za-z_]\w*)\s+(\[|struct\b|interface\b|func\b|[A-Za-z_])", re.M)
_RE_CONSTVAR = re.compile(r"^(const|var)\s+([A-Za-z_]\w*)", re.M)
_RE_BLOQUE = re.compile(r"^(const|var)\s*\(", re.M)
_RE_IMPORT1 = re.compile(r'^import\s+(?:([A-Za-z_]\w*|\.|_)\s+)?"([^"]+)"', re.M)
_RE_IMPORTGRP = re.compile(r"import\s*\((.*?)\)", re.S)
_RE_IMPORTLINE = re.compile(r'^\s*(?:([A-Za-z_]\w*|\.|_)\s+)?"([^"]+)"', re.M)

def _profundidades(texto):
    prof = [0] * (len(texto) + 1)
    d = 0
    for i, ch in enumerate(texto):
        prof[i] = d
        if ch == "{": d += 1
        elif ch == "}": d -= 1
    prof[len(texto)] = d
    return prof

def extraer(raiz):
    raiz = Path(raiz)
    go_mod = raiz / "go.mod"
    modulo = None
    if go_mod.is_file():
        m = re.search(r"^module\s+(\S+)", go_mod.read_text(encoding="utf-8", errors="ignore"), re.M)
        modulo = m.group(1) if m else None
    items, aristas = [], []
    for f in sorted(raiz.rglob("*.go")):
        rel = f.relative_to(raiz)
        crudo = f.read_text(encoding="utf-8", errors="ignore")
        texto = _limpiar(crudo)
        prof = _profundidades(texto)
        mp = _RE_PKG.search(texto)
        pkg = mp.group(1) if mp else "?"
        def linea(pos): return texto.count("\n", 0, pos) + 1
        for m in _RE_FUNC.finditer(texto):
            if prof[m.start()] != 0: continue
            recv = (m.group(1) or "").strip()
            if recv:
                base = recv.split()[-1].lstrip("*").split("[")[0]
                nombre = f"({base}).{m.group(2)}"; kind = "method"
            else:
                nombre, kind = m.group(2), "func"
            items.append({"kind": kind, "nombre": nombre, "paquete": pkg,
                          "archivo": str(rel), "linea": linea(m.start())})
        for m in _RE_TYPE.finditer(texto):
            if prof[m.start()] != 0: continue
            items.append({"kind": "type", "nombre": m.group(1), "paquete": pkg,
                          "archivo": str(rel), "linea": linea(m.start())})
        for m in _RE_CONSTVAR.finditer(texto):
            if prof[m.start()] != 0: continue
            items.append({"kind": m.group(1), "nombre": m.group(2), "paquete": pkg,
                          "archivo": str(rel), "linea": linea(m.start())})
        for bm in _RE_BLOQUE.finditer(texto):
            abre = texto.find("(", bm.start())
            cierra = texto.find(")", abre)
            for lm in re.finditer(r"^\s*([A-Za-z_]\w*)", texto[abre:cierra], re.M):
                items.append({"kind": bm.group(1), "nombre": lm.group(1), "paquete": pkg,
                              "archivo": str(rel), "linea": linea(abre + lm.start())})
        imports = []
        for m in _RE_IMPORT1.finditer(texto):
            imports.append(m.group(2))
        for gm in _RE_IMPORTGRP.finditer(texto):
            imports += [mm.group(2) for mm in _RE_IMPORTLINE.finditer(gm.group(1))]
        for ruta in imports:
            interno = bool(modulo and (ruta == modulo or ruta.startswith(modulo + "/")))
            aristas.append({"desde": pkg, "hacia": ruta, "tipo": "import",
                            "clase": "interno" if interno else ("std" if "." not in ruta.split("/")[0] else "externo"),
                            "archivo": str(rel)})
    items.sort(key=lambda d: (d["archivo"], d["linea"], d["kind"], d["nombre"]))
    sup = "\n".join(sorted(f"{d['kind']}:{d['nombre']}@{d['paquete']}" for d in items))
    archivos_sha = {str(f.relative_to(raiz)): _C.file_sha256(str(f))
                    for f in sorted(raiz.rglob("*.go"))}
    return {"items": items, "aristas": aristas, "modulo": modulo,
            "archivos_sha256": archivos_sha,
            "hash_superficie": hashlib.sha256(sup.encode()).hexdigest()}
