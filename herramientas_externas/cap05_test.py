# -*- coding: utf-8 -*-
"""OBJ 2 · los cuatro lados de CAP-05 (FN, FP, FP2, ANTI-AMNISTIA) en copia."""
import json, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "CAP05"
sys.path.insert(0, str(D / "01_Motor_SSoT"))
import os
os.chdir(D)
import tgd_common as C
import tgd_capability_check as K

def patron():
    conn = C.connect(readonly=True)
    cur = conn.cursor()
    try:
        cur.execute("BEGIN")
        ok, det = K.check_cap_05(cur)
        cur.execute("COMMIT")
        return ok, det
    finally:
        C.cerrar_lector(conn)

base = patron()
print("BASE (estado actual):", base)

def escribir(sql, params=()):
    conn = C.connect()
    try:
        C.abrir_sesion_escritura(conn)
        conn.execute(sql, params)
        C.cerrar_sesion_escritura(conn)
    finally:
        C.checkpoint_cerrado(conn)

# FN: criterio NUEVO en un changeset APLICADO sin contraejemplo
escribir("INSERT INTO changeset_spec (changeset_id, spec_sha256, spec_json, ts) VALUES (9001,'x',?,'2026-11-16')",
         (json.dumps({"operations": [{"op": "criteria_insert", "criteria": [{"code": "CRIT-FN"}]}]}),))
fn = patron()
# restaurar
escribir("DELETE FROM changeset_spec WHERE changeset_id=9001")
# FP: spec ABORTADA con criterio nuevo sin contraejemplo -> ignorada
escribir("INSERT INTO changesets (id, ts, motivo, state_hash_before, state_hash_after, cambios, estado, agente_id) "
         "VALUES (9002,'2026-11-16','abortado de prueba','x','x','0','abortado','t')")
escribir("INSERT INTO changeset_spec (changeset_id, spec_sha256, spec_json, ts) VALUES (9002,'x',?,'2026-11-16')",
         (json.dumps({"operations": [{"op": "criteria_insert", "criteria": [{"code": "CRIT-FP"}]}]}),))
fp = patron()
escribir("DELETE FROM changeset_spec WHERE changeset_id=9002")
escribir("DELETE FROM changesets WHERE id=9002")
# ANTI-AMNISTIA: el criterio EXISTE pero su changeset esta abortado
escribir("INSERT INTO changesets (id, ts, motivo, state_hash_before, state_hash_after, cambios, estado, agente_id) "
         "VALUES (9003,'2026-11-16','abortado de prueba','x','x','0','abortado','t')")
escribir("INSERT INTO changeset_spec (changeset_id, spec_sha256, spec_json, ts) VALUES (9003,'x',?,'2026-11-16')",
         (json.dumps({"operations": [{"op": "criteria_insert", "criteria": [{"code": "CRIT-084-1"}]}]}),))
anti = patron()
escribir("DELETE FROM changeset_spec WHERE changeset_id=9003")
escribir("DELETE FROM changesets WHERE id=9003")
res = {"base": {"ok": base[0], "detalle": base[1][:120]},
       "FN": {"expected": "ROJO", "ok": fn[0], "detalle": fn[1][:140]},
       "FP": {"expected": "VERDE", "ok": fp[0], "detalle": fp[1][:140]},
       "ANTI": {"expected": "VERDE (criterio EJECUTADO)", "ok": anti[0], "detalle": anti[1][:140]}}
res["veredicto"] = {"FN_rojo": fn[0] is False, "FP_verde": fp[0] is True, "ANTI_ok": anti[0] is True}
os.chdir(R)
(R / "estado" / "CAP05_LADOS.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
