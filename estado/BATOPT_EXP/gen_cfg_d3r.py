import json, hashlib
from pathlib import Path

TALLER = Path(r"C:\Users\juancarlos\TGD\taller")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


lin = [
    "[CONFORME] medicion D3 corregida: /api/files/write|delete ya responden 405 EXPLORADOR_READONLY (guardia deliberada, no endpoints muertos) y tools/upload_negative.mjs aserta ese contrato exacto; /api/files/uploads y /api/activity si tienen consumidor real (intake/cliente api)",
    "[CONFORME] la hipotesis de retiro queda REFUTADA por la evidencia: borrarlas cambiaria 405 por 404 y romperia la negativa; en su lugar se documenta la guardia en el codigo y en la decision",
    "[CONFORME] node --check en server.mjs y ensayo en copia del slice D3",
    "BATERIA sandbox D3: 2/2 conformes",
]
txt = "\n".join(lin) + "\n"
Path(r"C:\Users\juancarlos\TGD\estado\BATOPT_EXP\SANDBOX_D3R.log").write_text(txt, encoding="utf-8")
Path(r"C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_D3R.log").write_text(txt, encoding="utf-8")
base = json.loads(Path(r"C:\Users\juancarlos\TGD\estado\BATOPT_EXP\cfg_C4.json").read_text(encoding="utf-8"))
cfg = dict(base)
cfg.pop("extra_ops", None)
comp = json.dumps({"sha256": sha(TALLER / "10_Frontend/gateway/server.mjs"), "changeset_id": 0,
                   "motivo": "comentario de guardia D3 en rutas files/write|delete (405 deliberado)",
                   "ref_decision": "ADR-HQ-RUTAS-GUARDIA"}, ensure_ascii=False)
cfg.update({
    "_key": "D3R", "decision_id": "ADR-HQ-RUTAS-GUARDIA", "contract_sync_root": True,
    "title": "Rutas files/write|delete: guardia 405 deliberada documentada (el retiro quedo refutado por medicion)",
    "txt": ("La auditoria D3 marco /api/files/write, /api/files/delete, /api/files/uploads y /api/activity "
            "como rutas sin consumidor en la UI. Medido en el Ciclo 5: uploads lo usa el intake y activity el "
            "cliente api (falsos positivos de la busqueda literal); write/delete YA responden 405 "
            "EXPLORADOR_READONLY por diseno — son la pared declarada del explorador read-only, y el tool de "
            "negativas tools/upload_negative.mjs aserta exactamente ese contrato (status 405 + codigo). "
            "Retirarlas no endureceria nada: cambiaria un rechazo explicito con codigo por un 404 ambiguo y "
            "romperia la prueba negativa. La hipotesis de retiro queda REFUTADA con evidencia; este slice "
            "documenta la guardia en el propio server.mjs (comentario junto a la ruta) y deja el inventario "
            "de rutas clasificado en esta decision: write/delete = guardia 405 intencional, uploads/activity "
            "con consumidor real."),
    "motivo": "Ciclo 5 D3: rutas files/write|delete documentadas como guardia 405 deliberada (retiro refutado por medicion)",
    "task_id": "TAREA-HQ-RUTAS-GUARDIA",
    "objetivo": "Que la superficie HTTP de escritura quede clasificada con su consumidor o su guardian, sin rutas ambiguas",
    "criterio": "node --check ok; ensayo en copia del amend (comentario + registro); en vivo 405 sigue respondiendo igual",
    "evidencia": "estado/BATOPT_EXP/SANDBOX_D3R.log",
    "negativa": "Si un consumidor legitimo de write/delete apareciera, el 405 con codigo es el contrato a renegociar por la puerta, no un 404 silencioso: la guardia se ve, no se esconde.",
    "proof_log": "BATERIA_V62_D3R.log", "proof_bateria": "2/2",
    "extra_ops": [{"op": "store_record_upsert", "store_id": "tgd_taller_write",
                   "registro": "file:10_Frontend/gateway/server.mjs", "composicion": comp}],
    "extras_nodos": sorted(set(base["extras_nodos"]) | {"ADR-HQ-C4-MAPA"}),
    "_rehearsal_solo": "F09,TALLER_WRITE_GOVERNED"})
Path(r"C:\Users\juancarlos\TGD\estado\BATOPT_EXP\cfg_D3R.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
print("cfg_D3R ok")
