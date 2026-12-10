#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> tgd_core.db (ro) y filesystem ->
# estado/ANCLA_EXTERNA_<n>.json + 02_Base_Datos/STATE_MANIFEST.json (ro).
"""Ancla externa encadenada (H16, ADR-014 5b).

La cadena de bloques (H4) detecta la mutación interna; el ancla externa
detecta la reescritura de la cadena completa. Cada ancla liga, con la llave
padre que el Propietario tiene en mano, el GSH, el digest del manifiesto y la
cabeza de checkpoint. El archivo se publica por un canal SEPARADO del paquete:
sin esa publicación el ancla no prueba nada fuera del perímetro (H16 sigue
abierta). El ancla no rota ni copia la llave; solo firma HMAC con ella.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path

import tgd_common as C

RAIZ = Path(__file__).resolve().parents[1]
ESTADO = RAIZ.parent / "estado"
MANIFIESTO = RAIZ / "02_Base_Datos" / "STATE_MANIFEST.json"
KEY_ID = RAIZ.parent / "llaves" / "LLAVES" / "LLAVE_PADRE_ID.txt"
PREFIJO = "ANCLA_EXTERNA_"


def _canon(d):
    return json.dumps(d, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def _anclas():
    if not ESTADO.is_dir():
        return []
    out = []
    for p in sorted(ESTADO.glob(PREFIJO + "*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(d, dict) and isinstance(d.get("index"), int):
            out.append((d["index"], p, d))
    return sorted(out, key=lambda x: x[0])


def _key_id():
    try:
        return KEY_ID.read_text(encoding="utf-8").strip() or "LLAVE_PADRE"
    except OSError:
        return "LLAVE_PADRE"


def _firma(body):
    return C.firmar_manifiesto("ANCLA:" + _canon(body))


def crear(nota=""):
    conn = C.connect(readonly=True)
    try:
        gsh = conn.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
        head = conn.execute("SELECT seq, block_hash FROM checkpoint_blocks "
                            "ORDER BY seq DESC LIMIT 1").fetchone()
    finally:
        C.cerrar_lector(conn)
    man = json.loads(MANIFIESTO.read_text(encoding="utf-8"))
    digest = ((man.get("firma") or {}).get("digest") or "")
    prev = _anclas()
    index = (prev[-1][0] + 1) if prev else 0
    prev_sha = _sha_bytes(prev[-1][1].read_bytes()) if prev else "GENESIS"
    body = {
        "schema": "ANCLA_EXTERNA_V1",
        "index": index,
        "prev_sha": prev_sha,
        "gsh": gsh,
        "manifest_digest": digest,
        "checkpoint_seq": head[0] if head else None,
        "checkpoint_head": head[1] if head else None,
        "key_id": _key_id(),
        "ts": __import__("datetime").datetime.now(
            __import__("datetime").timezone.utc).isoformat(timespec="seconds"),
        "nota": str(nota)[:240],
    }
    out = {**body, "firma": _firma(body)}
    path = ESTADO / f"{PREFIJO}{index:04d}.json"
    ESTADO.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({
        "archivo": str(path),
        "sha256": _sha_bytes(path.read_bytes()),
        "gsh": gsh,
        "checkpoint_seq": body["checkpoint_seq"],
        "checkpoint_head": body["checkpoint_head"],
        "publicar": "canal SEPARADO del paquete; sin esta publicacion el ancla no prueba fuera del perimetro",
    }, ensure_ascii=False, indent=1))
    return 0


def verificar(path=None):
    anclas = _anclas()
    if not anclas:
        print(json.dumps({"ok": False, "detalle": "no hay anclas externas"}, ensure_ascii=False))
        return 1
    if path is None:
        path = anclas[-1][1]
    p = Path(path)
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "detalle": f"ancla ilegible: {exc}"}, ensure_ascii=False))
        return 1
    firma = d.get("firma")
    body = {k: v for k, v in d.items() if k != "firma"}
    checks = {"firma": firma == _firma(body)}
    if body.get("prev_sha") != "GENESIS":
        prev = [x for x in anclas if x[0] == body.get("index", -1) - 1]
        checks["cadena"] = bool(prev) and _sha_bytes(prev[-1][1].read_bytes()) == body.get("prev_sha")
    else:
        checks["cadena"] = body.get("index") == 0
    conn = C.connect(readonly=True)
    try:
        gsh = conn.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
        en_cadena = conn.execute(
            "SELECT 1 FROM changesets WHERE state_hash_after=? OR state_hash_before=? LIMIT 1",
            (body.get("gsh"), body.get("gsh"))).fetchone() is not None
        head = conn.execute("SELECT seq FROM checkpoint_blocks ORDER BY seq DESC LIMIT 1").fetchone()
        bloque = conn.execute("SELECT 1 FROM checkpoint_blocks WHERE seq=? AND block_hash=?",
                              (body.get("checkpoint_seq"), body.get("checkpoint_head"))).fetchone() is not None
    finally:
        C.cerrar_lector(conn)
    checks["gsh_en_cadena"] = en_cadena or body.get("gsh") == gsh
    checks["bloque_en_cadena"] = bloque
    checks["cabeza_no_retrocede"] = bool(head) and body.get("checkpoint_seq") is not None \
        and head[0] >= body["checkpoint_seq"]
    man = json.loads(MANIFIESTO.read_text(encoding="utf-8"))
    digest = ((man.get("firma") or {}).get("digest") or "")
    checks["manifiesto_actual"] = (body.get("gsh") != gsh) or (digest == body.get("manifest_digest"))
    ok = all(checks.values())
    print(json.dumps({"ok": ok, "archivo": p.name, "index": body.get("index"),
                      "gsh": body.get("gsh"), "checks": checks}, ensure_ascii=False, indent=1))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description="ancla externa encadenada (H16)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("crear")
    c.add_argument("--nota", default="")
    v = sub.add_parser("verificar")
    v.add_argument("--archivo", default=None)
    sub.add_parser("estado")
    args = ap.parse_args()
    if args.cmd == "crear":
        return crear(args.nota)
    if args.cmd == "verificar":
        return verificar(args.archivo)
    print(json.dumps([{"index": i, "archivo": p.name} for i, p, _ in _anclas()],
                     ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
