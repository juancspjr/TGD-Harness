#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: filesystem -> D5_EVIDENCIA.jsonl/D5_ROOT.json; sqlite3 -> lectura de specs.
"""Merkle RFC 6962 para D5 con pruebas de inclusión y raíz publicada."""
import hashlib
import json
from pathlib import Path

import tgd_canon as CANON


class MerkleError(RuntimeError):
    pass


def _split(n):
    k = 1
    while k * 2 < n:
        k *= 2
    return k


def leaf_hash(entrada):
    return hashlib.sha256(b"\x00" + CANON.canonical_bytes(entrada)).digest()


def node_hash(izquierda, derecha):
    return hashlib.sha256(b"\x01" + izquierda + derecha).digest()


def root(hojas):
    if not hojas:
        raise MerkleError("D5_ROOT_AUSENTE: árbol vacío")
    if len(hojas) == 1:
        return hojas[0]
    k = _split(len(hojas))
    return node_hash(root(hojas[:k]), root(hojas[k:]))


def prueba(hojas, indice):
    if indice < 0 or indice >= len(hojas):
        raise MerkleError("D5_INDICE_FUERA")
    if len(hojas) == 1:
        return []
    k = _split(len(hojas))
    if indice < k:
        return prueba(hojas[:k], indice) + [root(hojas[k:])]
    return prueba(hojas[k:], indice - k) + [root(hojas[:k])]


def _raiz_desde_ruta(n, indice, ruta, hoja):
    if n == 1:
        return hoja if not ruta else None
    if not ruta:
        return None
    k = _split(n)
    if indice < k:
        izquierda = _raiz_desde_ruta(k, indice, ruta[:-1], hoja)
        return node_hash(izquierda, ruta[-1]) if izquierda is not None else None
    derecha = _raiz_desde_ruta(n - k, indice - k, ruta[:-1], hoja)
    return node_hash(ruta[-1], derecha) if derecha is not None else None


def verificar_prueba(entrada, indice, ruta, raiz, n_hojas):
    calculada = _raiz_desde_ruta(n_hojas, indice, ruta, leaf_hash(entrada))
    return calculada == raiz


def construir(entradas):
    if not isinstance(entradas, list) or not entradas:
        raise MerkleError("D5_ROOT_AUSENTE: sin hojas reales")
    hojas = [leaf_hash(e) for e in entradas]
    raiz = root(hojas)
    return {"algoritmo": "RFC6962", "canonizacion": "JCS-RESTRINGIDO-V1",
            "n_hojas": len(hojas), "raiz": raiz.hex(),
            "pruebas": [{"indice": i, "ruta": [h.hex() for h in prueba(hojas, i)]}
                        for i in range(len(hojas))]}


def verificar(receipt, entradas):
    problemas = []
    if not entradas:
        return ["D5_ROOT_AUSENTE"]
    try:
        esperado = construir(entradas)
    except Exception as exc:
        return [str(exc)]
    if receipt.get("raiz") != esperado["raiz"]:
        problemas.append("ROOT_MISMATCH")
    if receipt.get("n_hojas") != len(entradas):
        problemas.append("D5_N_HOJAS_DISTINTO")
    for i, entrada in enumerate(entradas):
        if i >= len(receipt.get("pruebas", [])):
            problemas.append(f"D5_PROOF_AUSENTE:{i}")
            continue
        ruta = [bytes.fromhex(h) for h in receipt["pruebas"][i]["ruta"]]
        if not verificar_prueba(entrada, i, ruta, bytes.fromhex(receipt["raiz"]), len(entradas)):
            problemas.append(f"D5_PROOF_INVALIDA:{i}")
    return problemas


def sincronizar(conn, ruta_evidencia, ruta_raiz):
    filas = []
    for changeset_id, spec_sha, antes, despues in conn.execute(
            "SELECT changeset_id,spec_sha256,state_hash_before,state_hash_after "
            "FROM changeset_spec JOIN changesets ON changesets.id=changeset_spec.changeset_id "
            "ORDER BY changeset_id"):
        filas.append({"tipo":"changespec","changeset":changeset_id,
                      "spec_sha256":spec_sha,"gsh_antes":antes,"gsh_despues":despues})
    if not filas:
        raise MerkleError("D5_ROOT_AUSENTE: sin specs reales")
    receipt = construir(filas)
    Path(ruta_evidencia).write_text(
        "".join(json.dumps(f,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n" for f in filas),
        encoding="utf-8")
    Path(ruta_raiz).write_text(json.dumps(receipt,ensure_ascii=False,indent=1),encoding="utf-8")
    return receipt
