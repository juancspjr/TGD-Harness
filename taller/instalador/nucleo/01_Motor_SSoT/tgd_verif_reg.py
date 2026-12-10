#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""N5 · registro append-only de verificaciones (fuera de la copia desechable).

Campos por entrada: paso, codigo, comando, salida_sha256, ventana, ts_utc,
gsh_antes, gsh_despues, changeset_id, ubicacion, lado, profundidad, denominador.
Cadena: cada entrada lleva prev_sha y entry_sha (sha256 del JSON canonico sin
entry_sha). Guarda fail-closed: guard --paso N exige la entrada N-1; ausencia o
corrupcion abortan con codigo. Bootstrap: la entrada 0 se siembra con motivo
declarado (el changeset instalador no tiene entrada previa).
"""
# Cabecera de conexiones: filesystem -> registro/VERIFICACIONES.jsonl (append-only,
# fuera de la copia desechable); ninguno -> sqlite3. Autoriza: ADR-112 (B: enforcement).
import argparse
import datetime
import hashlib
import json
import os
import re
from pathlib import Path

REG = Path(__file__).resolve().parents[2] / "registro" / "VERIFICACIONES.jsonl"
CAMPOS = ("paso", "codigo", "comando", "salida_sha256", "ventana", "ts_utc",
          "gsh_antes", "gsh_despues", "changeset_id", "ubicacion", "lado",
          "profundidad", "denominador")


class RegError(Exception):
    def __init__(self, code, detalle):
        self.code = code
        self.detalle = detalle
        super().__init__(f"{code}: {detalle}")


def _canon(d):
    return json.dumps(d, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _sha(d):
    return hashlib.sha256(_canon(d).encode("utf-8")).hexdigest()


def _leer():
    if not REG.is_file():
        raise RegError("VERIF_REG_AUSENTE", f"no existe {REG}")
    entradas = []
    for i, linea in enumerate(REG.read_text(encoding="utf-8").splitlines(), 1):
        if not linea.strip():
            continue
        try:
            e = json.loads(linea)
        except ValueError:
            raise RegError("VERIF_REG_CORRUPTA", f"linea {i} no es JSON")
        if not isinstance(e, dict):
            raise RegError("VERIF_REG_CORRUPTA", f"linea {i} no es objeto")
        entradas.append(e)
    if not entradas:
        raise RegError("VERIF_REG_AUSENTE", "registro vacio")
    return entradas


def _verificar(entradas):
    prev = "GENESIS"
    for i, e in enumerate(entradas):
        if e.get("paso") != i:
            raise RegError("VERIF_REG_CADENA_ROTA", f"paso {e.get('paso')} en linea {i + 1}")
        if e.get("prev_sha") != prev:
            raise RegError("VERIF_REG_CADENA_ROTA", f"prev_sha roto en paso {i}")
        h = e.get("entry_sha")
        d = {k: v for k, v in e.items() if k != "entry_sha"}
        if h != _sha(d):
            raise RegError("VERIF_REG_CORRUPTA", f"entry_sha no coincide en paso {i}")
        prev = h
    return True


def guard(paso):
    try:
        p = int(paso)
    except (ValueError, TypeError):
        raise RegError("VERIF_REG_PASO_INVALIDO", f"verif_paso no es entero: {paso!r}")
    e = _leer()
    _verificar(e)
    if e[-1]["paso"] != p - 1:
        raise RegError("VERIF_REG_PREVIA_AUSENTE",
                       f"paso {p} exige la entrada {p - 1}; ultima={e[-1]['paso']}")
    return True


def _ok(**kw):
    print(json.dumps({"ok": True, **kw}, ensure_ascii=False))
    return 0


def _fail(exc):
    print(json.dumps({"ok": False, "code": exc.code, "detalle": exc.detalle}, ensure_ascii=False))
    return 1


def cmd_verify(_a):
    try:
        e = _leer()
        _verificar(e)
        return _ok(entradas=len(e), ultimo=e[-1]["paso"], ultimo_sha=e[-1]["entry_sha"])
    except RegError as exc:
        return _fail(exc)


def cmd_guard(a):
    try:
        if a.paso == 0 and not REG.is_file():
            return _ok(paso=0, bootstrap="registro ausente: bootstrap permitido")
        e = _leer()
        _verificar(e)
        if a.paso == 0:
            raise RegError("VERIF_REG_YA_INICIADO", "el registro ya tiene entradas")
        if e[-1]["paso"] != a.paso - 1:
            raise RegError("VERIF_REG_PREVIA_AUSENTE",
                           f"paso {a.paso} exige la entrada {a.paso - 1}; ultima={e[-1]['paso']}")
        return _ok(paso=a.paso, previo=e[-1]["paso"], previo_sha=e[-1]["entry_sha"])
    except RegError as exc:
        return _fail(exc)


def cmd_bootstrap(a):
    try:
        if REG.is_file() and REG.read_text(encoding="utf-8").strip():
            raise RegError("VERIF_REG_YA_INICIADO", "el registro ya existe")
        REG.parent.mkdir(parents=True, exist_ok=True)
        e = {"paso": 0, "codigo": "BOOTSTRAP-VERIF-REG",
             "comando": f"python {Path(__file__).as_posix()} bootstrap --motivo ...",
             "salida_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
             "ventana": a.ventana, "ts_utc": a.ts_utc or datetime.datetime.now(
                 datetime.timezone.utc).isoformat(timespec="seconds"),
             "gsh_antes": a.gsh, "gsh_despues": a.gsh, "changeset_id": a.changeset_id,
             "ubicacion": REG.as_posix(), "lado": "ANTI", "profundidad": "0",
             "denominador": a.motivo, "bootstrap": a.motivo, "prev_sha": "GENESIS"}
        e["entry_sha"] = _sha(e)
        REG.write_text(json.dumps(e, ensure_ascii=False) + "\n", encoding="utf-8")
        return _ok(paso=0, entry_sha=e["entry_sha"])
    except RegError as exc:
        return _fail(exc)


def _resolver_salida(salida, sha_esperado=None):
    """El append no depende del cwd: resuelve la salida contra cwd, R, taller,
    estado y 04_Evidencia; si hay sha declarado prefiere el candidato cuyo
    contenido coincide (misma clase que AUDIT-LOGPATH); si no existe, aborta
    con codigo (no FileNotFound)."""
    base = Path(str(salida))
    raiz = Path(__file__).resolve().parents[2]
    cands = [base, raiz / base, raiz / "taller" / base,
             raiz / "estado" / base.name,
             raiz / "taller" / "04_Evidencia_Correcciones" / base.name]
    vivas = [c for c in cands if c.is_file()]
    if sha_esperado:
        for c in vivas:
            if hashlib.sha256(c.read_bytes()).hexdigest() == str(sha_esperado):
                return c
        raise RegError("VERIF_REG_SALIDA_SHA",
                       f"ningun candidato de {salida!r} coincide con el sha declarado")
    if vivas:
        return vivas[0]
    raise RegError("VERIF_REG_SALIDA_AUSENTE",
                   f"no existe la salida {salida!r} en cwd/R/taller/estado/04_Evidencia")


def _verificar_identidad_cierre(ruta, changeset_id):
    """Un cierre es inmutable y ligado a SU changeset: CIERRE_<n>.json exige
    n == changeset_id y el campo `changeset` del JSON también. Cierra la clase
    del #656, que sobrescribió CIERRE_655 con el cierre del 656 (la ruta era un
    literal copiado y el registro no cotejaba identidad)."""
    ruta = Path(ruta)
    nombre = ruta.name
    if nombre.startswith("CIERRE_") and nombre.endswith(".json"):
        n = nombre[len("CIERRE_"):-len(".json")]
        if not n.isdigit() or str(int(n)) != str(changeset_id):
            raise RegError(
                "VERIF_REG_CIERRE_NID",
                f"{nombre} no corresponde a --changeset-id {changeset_id}: el nombre "
                "del cierre se deriva del changeset, no se copia")
    if ruta.suffix.lower() != ".json":
        return
    try:
        d = json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return
    if isinstance(d, dict) and d.get("changeset") is not None:
        if str(d["changeset"]) != str(changeset_id):
            raise RegError(
                "VERIF_REG_CIERRE_CHANGESET",
                f"{ruta.name} declara changeset {d['changeset']} y se registra como "
                f"{changeset_id}: un cierre no cambia de identidad")


def cmd_append(a):
    try:
        e = _leer()
        _verificar(e)
        paso = e[-1]["paso"] + 1
        if a.paso is not None and int(a.paso) != paso:
            raise RegError("VERIF_REG_PASO_FUERA_DE_SECUENCIA",
                           f"esperado {paso}, pedido {a.paso}")
        if a.salida:
            ruta = _resolver_salida(a.salida, a.salida_sha256)
            _verificar_identidad_cierre(ruta, a.changeset_id)
            sha = hashlib.sha256(ruta.read_bytes()).hexdigest()
        else:
            sha = a.salida_sha256
        if not sha:
            raise RegError("VERIF_REG_SALIDA_AUSENTE", "falta --salida o --salida-sha256")
        n = {"paso": paso, "codigo": a.codigo, "comando": a.comando,
             "salida_sha256": sha, "ventana": a.ventana,
             "ts_utc": a.ts_utc or datetime.datetime.now(datetime.timezone.utc).isoformat(
                 timespec="seconds"),
             "gsh_antes": a.gsh_antes, "gsh_despues": a.gsh_despues,
             "changeset_id": a.changeset_id, "ubicacion": a.ubicacion, "lado": a.lado,
             "profundidad": a.profundidad, "denominador": a.denominador,
             "prev_sha": e[-1]["entry_sha"]}
        n["entry_sha"] = _sha(n)
        with open(REG, "a", encoding="utf-8") as f:
            f.write(json.dumps(n, ensure_ascii=False) + "\n")
        return _ok(paso=paso, entry_sha=n["entry_sha"])
    except RegError as exc:
        return _fail(exc)


def main():
    ap = argparse.ArgumentParser(description="registro append-only de verificaciones")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("verify")
    g = sub.add_parser("guard")
    g.add_argument("--paso", type=int, required=True)
    b = sub.add_parser("bootstrap")
    b.add_argument("--motivo", required=True)
    b.add_argument("--ventana", default="2026-11-18 · instalacion")
    b.add_argument("--gsh", required=True)
    b.add_argument("--changeset-id", default="0")
    b.add_argument("--ts-utc", default="")
    p = sub.add_parser("append")
    p.add_argument("--paso", default=None)
    p.add_argument("--codigo", required=True)
    p.add_argument("--comando", required=True)
    p.add_argument("--salida", default=None)
    p.add_argument("--salida-sha256", default=None)
    p.add_argument("--ventana", required=True)
    p.add_argument("--ts-utc", default="")
    p.add_argument("--gsh-antes", required=True)
    p.add_argument("--gsh-despues", required=True)
    p.add_argument("--changeset-id", required=True)
    p.add_argument("--ubicacion", required=True)
    p.add_argument("--lado", required=True)
    p.add_argument("--profundidad", required=True)
    p.add_argument("--denominador", required=True)
    a = ap.parse_args()
    return {"verify": cmd_verify, "guard": cmd_guard, "bootstrap": cmd_bootstrap,
            "append": cmd_append}[a.cmd](a)


if __name__ == "__main__":
    raise SystemExit(main())
