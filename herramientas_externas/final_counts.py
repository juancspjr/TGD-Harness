# -*- coding: utf-8 -*-
"""Cifras finales para el reporte (solo lectura)."""
import json, sqlite3
from pathlib import Path

T = Path(r"C:\Users\juancarlos\TGD\taller")
x = sqlite3.connect("file:" + (T / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
q = lambda s, *a: x.execute(s, a).fetchone()[0]
out = {
    "gsh": q("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'"),
    "max": q("SELECT MAX(id) FROM changesets"),
    "aplicados": q("SELECT COUNT(*) FROM changesets WHERE estado='aplicado'"),
    "abortados": q("SELECT COUNT(*) FROM changesets WHERE estado='abortado'"),
    "criterios": q("SELECT COUNT(*) FROM criteria"),
    "ejecutado": q("SELECT COUNT(*) FROM criteria WHERE contraejemplo_estado='EJECUTADO'"),
    "capacidades": q("SELECT COUNT(*) FROM capabilities"),
    "contratos": q("SELECT COUNT(*) FROM contracts"),
    "deudas": q("SELECT COUNT(*) FROM debts WHERE estado!='cerrada'"),
    "deuda_o2": [tuple(r) for r in x.execute("SELECT id, estado, substr(motivo,1,60) FROM debts WHERE id='O2-PRUEBA-DECISIVA'")],
    "cs_554": [tuple(r) for r in x.execute("SELECT id, estado, substr(state_hash_after,1,16) FROM changesets WHERE id IN (554,555) ORDER BY id")],
    "criterios_088": [tuple(r) for r in x.execute("SELECT code, contraejemplo_estado FROM criteria WHERE code LIKE 'CRIT-088-%' ORDER BY code")],
}
x.close()
print(json.dumps(out, ensure_ascii=False, indent=1))
