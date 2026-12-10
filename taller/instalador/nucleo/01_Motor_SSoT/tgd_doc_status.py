#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> tgd_core.db (lectura); filesystem -> documentación y estado/DOC_STATUS.json.
"""Estado de documentación operativa derivado del GSH vivo.

No edita documentos. Clasifica ACTUAL/HISTORICO_DECLARADO/STALE_SIN_DECLARAR/
SIN_GSH/AUSENTE y publica SHA por archivo para que ningún manual stale se
presente como certeza actual.
"""
import datetime
import hashlib
import json
import re
from pathlib import Path

import tgd_common as C

RAIZ = Path(C.BASE_DIR).parents[1]
T = Path(C.BASE_DIR).parents[0]
DB = T / "02_Base_Datos" / "tgd_core.db"
OUT = RAIZ / "estado" / "DOC_STATUS.json"
HEX = re.compile(r"\b[0-9a-f]{64}\b")
DOCS = (
    "taller/README_AUDITOR.md", "taller/README_MICROTEST.md", "taller/MAPA_PROYECTO.json",
    "taller/vistas_unificadas.md", "taller/05_Documentacion_Proyecto/TGD_ESTADO_CAPACIDADES.md",
    "taller/05_Documentacion_Proyecto/PROYECTO_TGD_ADR027.md",
    "taller/05_Documentacion_Proyecto/PROYECTO_F22QT04_ORQUESTACION.md",
    "taller/05_Documentacion_Proyecto/PROYECTO_F22QT05_BOVEDA.md",
    "taller/05_Documentacion_Proyecto/PROYECTO_ADR-048.md",
    "taller/08_Hijo/MANUAL_AGENTE.md", "taller/08_Hijo/SKILL_TGD_AGENTE_AGNOSTICO.md",
)


def generar():
    x = C.connect(readonly=True)
    try:
        gsh = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
        conocidos = {r[0] for r in x.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado'")}
    finally:
        C.cerrar_lector(x)
    filas = []
    for rel in DOCS:
        p = RAIZ / rel
        if not p.is_file():
            filas.append({"ruta": rel, "estado": "AUSENTE", "sha256": None, "gsh": []})
            continue
        raw = p.read_bytes()
        try:
            txt = raw.decode("utf-8")
        except UnicodeDecodeError:
            txt = raw.decode("utf-16", errors="replace")
        hashes = sorted(set(HEX.findall(txt)))
        historico = "HISTORICO" in txt.upper() or "HISTÓRICO" in txt.upper()
        if gsh in hashes:
            estado = "ACTUAL"
        elif historico:
            estado = "HISTORICO_DECLARADO"
        elif hashes and any(h in conocidos for h in hashes):
            estado = "STALE_SIN_DECLARAR"
        else:
            estado = "SIN_GSH"
        filas.append({"ruta": rel, "estado": estado, "sha256": hashlib.sha256(raw).hexdigest(),
                      "bytes": len(raw), "gsh": hashes})
    out = {"gsh_vivo": gsh, "generado": datetime.datetime.now().isoformat(timespec="seconds"),
           "regla": "ACTUAL solo si contiene el GSH vivo; cualquier otro estado no certifica el presente",
           "documentos": filas,
           "resumen": {e: sum(1 for f in filas if f["estado"] == e)
                       for e in sorted({f["estado"] for f in filas})}}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out
