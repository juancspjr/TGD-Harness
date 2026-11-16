# -*- coding: utf-8 -*-
"""OBJ 2 · CAP-05 lados FN / FP / ANTI con changesets sinteticos bien formados."""
import json, os, sqlite3, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "CAP05"
sys.path.insert(0, str(D / "01_Motor_SSoT"))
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

def sesion(fn):
    conn = C.connect()
    try:
        C.abrir_sesion_escritura(conn)
        r = fn(conn)
        C.cerrar_sesion_escritura(conn)
        return r
    finally:
        try:
            C.checkpoint_cerrado(conn)
        except Exception:
            pass

def crear(cid, estado, code):
    def f(conn):
        conn.execute("DELETE FROM changeset_spec WHERE changeset_id=?", (cid,))
        conn.execute("DELETE FROM changesets WHERE id=?", (cid,))
        conn.execute("INSERT INTO changesets (id, ts, motivo, state_hash_before, state_hash_after, cambios, estado, agente_id) "
                     "VALUES (?,?,?,?,?,?,?,?)", (cid, "2026-11-16", f"prueba cap05 {estado}", "x", "x", "0", estado, "t"))
        conn.execute("INSERT INTO changeset_spec (changeset_id, spec_sha256, spec_json, ts) VALUES (?,?,?,?)",
                     (cid, "x", json.dumps({"operations": [{"op": "criteria_insert", "criteria": [{"code": code}]}]}), "2026-11-16"))
    sesion(f)

def borrar(cid):
    def f(conn):
        conn.execute("DELETE FROM changeset_spec WHERE changeset_id=?", (cid,))
        conn.execute("DELETE FROM changesets WHERE id=?", (cid,))
    sesion(f)

base = patron()
crear(9001, "abortado", "CRIT-FP")
fp = patron()
borrar(9001)
crear(9002, "aplicado", "CRIT-FN")
fn = patron()
borrar(9002)
crear(9003, "abortado", "CRIT-084-1")  # existe y EJECUTADO -> no debe disparar
anti_ok = patron()
borrar(9003)
res = {"base": {"ok": base[0], "detalle": base[1][:130]},
       "FP_abortada": {"expected": "VERDE", "ok": fp[0], "detalle": fp[1][:140]},
       "FN_aplicada": {"expected": "ROJO", "ok": fn[0], "detalle": fn[1][:160]},
       "ANTI_existente_ejecutado": {"expected": "VERDE", "ok": anti_ok[0], "detalle": anti_ok[1][:130]}}
res["veredicto"] = {"FP_verde": fp[0] is True, "FN_rojo": fn[0] is False, "ANTI_ok": anti_ok[0] is True}
os.chdir(R)
(R / "estado" / "CAP05_LADOS.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
