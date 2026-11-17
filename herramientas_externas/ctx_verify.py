# -*- coding: utf-8 -*-
"""RECUPERAR CONTEXTO · solo lectura: contrasta el estado persistido con el SSoT."""
import json, sqlite3
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
x = sqlite3.connect("file:" + (T / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)

def one(q, *a):
    try:
        r = x.execute(q, a).fetchone()
        return r[0] if r else None
    except Exception as e:
        return f"ERR:{e}"

out = {}
out["gsh"] = one("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'")
out["max_changeset"] = one("SELECT MAX(id) FROM changesets")
out["ultimo_aplicado"] = one("SELECT id || ':' || substr(state_hash_after,1,16) FROM changesets "
                             "WHERE estado='aplicado' ORDER BY id DESC LIMIT 1")
out["changesets_aplicados"] = one("SELECT COUNT(*) FROM changesets WHERE estado='aplicado'")
out["changesets_abortados"] = one("SELECT COUNT(*) FROM changesets WHERE estado='abortado'")
out["criterios"] = one("SELECT COUNT(*) FROM criteria")
out["criterios_ejecutado"] = one("SELECT COUNT(*) FROM criteria WHERE contraejemplo_estado='EJECUTADO'")
out["capacidades"] = one("SELECT COUNT(*) FROM capabilities")
out["contratos"] = one("SELECT COUNT(*) FROM contracts")
out["deudas_abiertas"] = one("SELECT COUNT(*) FROM debts WHERE estado='abierta'") if one(
    "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name='debts'") else "N/A"
out["stores_cap"] = one("SELECT COUNT(*) FROM stores WHERE id LIKE 'cap:%'")
out["preflight_rejects"] = one("SELECT COUNT(*) FROM preflight_rejects")
out["ultimos_rejects"] = [tuple(r) for r in x.execute(
    "SELECT id, code, substr(ruta_spec,1,50) FROM preflight_rejects ORDER BY id DESC LIMIT 3")]
out["ultimos_changesets"] = [tuple(r) for r in x.execute(
    "SELECT id, estado, substr(state_hash_after,1,16), substr(motivo,1,50) FROM changesets "
    "ORDER BY id DESC LIMIT 4")]
x.close()

cp = json.loads((R / "estado" / "CHECKPOINT_VERAZ.json").read_text(encoding="utf-8"))
out["checkpoint"] = {"gsh": cp.get("gsh"), "max": cp.get("max_changeset"),
                     "capacidades": cp.get("capacidades"), "criterios": cp.get("criterios"),
                     "ejecutado": cp.get("criterios_ejecutado"), "contratos": cp.get("contratos"),
                     "deudas": cp.get("deudas_abiertas"), "validate": cp.get("validate")}
out["reconciliacion"] = {
    "gsh_igual": out["gsh"] == cp.get("gsh"),
    "max_igual": out["max_changeset"] == cp.get("max_changeset"),
    "criterios_igual": out["criterios"] == cp.get("criterios"),
    "capacidades_igual": out["capacidades"] == cp.get("capacidades"),
    "contratos_igual": out["contratos"] == cp.get("contratos"),
    "deudas_igual": out["deudas_abiertas"] == cp.get("deudas_abiertas"),
}
print(json.dumps(out, ensure_ascii=False, indent=1))
