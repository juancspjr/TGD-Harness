# -*- coding: utf-8 -*-
# Cabecera de conexiones: filesystem -> estado/CIERRE_<nid>.json (O_EXCL).
"""Escritura canónica de cierres: ruta derivada del changeset y NUNCA sobrescribe.

Deuda HISTORIA-CIERRE-655: el cierre del #656 se escribió en la ruta del #655
porque el script copiado conservaba el literal. Este helper cierra la clase:
CIERRE_<nid>.json, con changeset == nid, creado con O_EXCL.
"""
import hashlib
import json
import os
from pathlib import Path


class CierreError(Exception):
    pass


def ruta_cierre(nid, estado_dir):
    return Path(estado_dir) / f"CIERRE_{int(nid)}.json"


def escribir_cierre(nid, datos, estado_dir):
    """Escribe CIERRE_<nid>.json si no existe. Idempotente solo con bytes iguales."""
    nid = int(nid)
    if not isinstance(datos, dict) or str(datos.get("changeset")) != str(nid):
        raise CierreError(
            f"CIERRE_IDENTIDAD: datos.changeset={datos.get('changeset') if isinstance(datos, dict) else None} "
            f"!= nid={nid}")
    p = ruta_cierre(nid, estado_dir)
    p.parent.mkdir(parents=True, exist_ok=True)
    crudo = (json.dumps(datos, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    if p.exists():
        actual = p.read_bytes()
        if actual == crudo:
            return p, hashlib.sha256(actual).hexdigest()
        raise CierreError(
            f"CIERRE_INMUTABLE: {p.name} ya existe y difiere; la historia no se reescribe "
            f"(sha actual {hashlib.sha256(actual).hexdigest()[:12]}, nuevo "
            f"{hashlib.sha256(crudo).hexdigest()[:12]})")
    try:
        fd = os.open(str(p), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    except FileExistsError as exc:
        raise CierreError(f"CIERRE_INMUTABLE: {p.name} nació en carrera") from exc
    with os.fdopen(fd, "wb") as f:
        f.write(crudo)
    return p, hashlib.sha256(crudo).hexdigest()


def verificar_casas(cierre, inventario, supersede=None, base_dir=None):
    """#735 · cotejo cierre↔inventario con delta DECLARADO (conteo + archivos)."""
    cc = cierre.get("casas") or {}
    a = {"total": cc.get("total"), "en_casa": cc.get("en_casa"),
         "excepcion_declarada": cc.get("excepciones"),
         "fuera_de_casa": cc.get("fuera"), "sin_clase": cc.get("historicos")}
    b = {k: inventario.get(k) for k in a}
    if a == b:
        return True, "cierre.casas == inventario"
    d = (supersede or {}).get("delta") or {}
    if (supersede and supersede.get("casas") == a and supersede.get("inventario") == b
            and d.get("total") == b["total"] - a["total"]
            and d.get("en_casa") == b["en_casa"] - a["en_casa"]
            and b["total"] > a["total"]):
        for x in d.get("archivos", []):
            p = (Path(base_dir) / x["archivo"]) if base_dir else None
            if p is not None and not p.exists():
                return False, "DELTA_ARCHIVO_AUSENTE " + x["archivo"]
        return True, "delta declarado %d/%d" % (d["total"], d["en_casa"])
    return False, "CIERRE_CASAS_DIVERGENTE %s != %s sin supersede" % (a, b)
