# -*- coding: utf-8 -*-
"""O1/O2 · anti alcanzable + profundidad 3/3 + denominador de iteracion."""
import json, os, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
D = R / "sandbox" / "CAP05"
sys.path.insert(0, str(D / "01_Motor_SSoT"))
os.chdir(D)
import tgd_common as C
import tgd_capability_check as K

def sesion(f):
    conn = C.connect()
    try:
        C.abrir_sesion_escritura(conn)
        f(conn)
        C.cerrar_sesion_escritura(conn)
    finally:
        try:
            C.checkpoint_cerrado(conn)
        except Exception:
            pass

def check():
    conn = C.connect(readonly=True)
    cur = conn.cursor()
    try:
        cur.execute("BEGIN")
        ok, det = K.check_cap_05(cur)
        cur.execute("COMMIT")
        return ok, det
    finally:
        C.cerrar_lector(conn)

def limpia(cids):
    def f(conn):
        for c in cids:
            conn.execute("DELETE FROM changeset_spec WHERE changeset_id=?", (c,))
            conn.execute("DELETE FROM changesets WHERE id=?", (c,))
            conn.execute("DELETE FROM criteria WHERE code LIKE ?", (f"CRIT-ANTI%",))
    sesion(f)

# (i) ¿CRIT-083-1 es pre-existente (spec <= 525)?
conn = C.connect(readonly=True)
n = 0
for (sj,) in conn.execute("SELECT spec_json FROM changeset_spec WHERE changeset_id <= 525").fetchall():
    try:
        sp = json.loads(sj)
    except Exception:
        continue
    for op in sp.get("operations", []):
        for cr in (op.get("criteria") or []) if isinstance(op, dict) else []:
            if isinstance(cr, dict) and cr.get("code") == "CRIT-083-1":
                n += 1
C.cerrar_lector(conn)
print("(i) CRIT-083-1 declarado en specs <=525:", n, "-> exento" if n else "-> NO exento")

# anti alcanzable: criterio post-525 que EXISTE sin EJECUTADO y su spec es ABORTADA
def crear_anti(conn):
    conn.execute("DELETE FROM changeset_spec WHERE changeset_id=9005")
    conn.execute("DELETE FROM changesets WHERE id=9005")
    conn.execute("DELETE FROM criteria WHERE code='CRIT-ANTI-1'")
    conn.execute("INSERT INTO changesets (id, ts, motivo, state_hash_before, state_hash_after, cambios, estado, agente_id) "
                 "VALUES (9005,'2026-11-16','abortado anti alcanzable','x','x','0','abortado','t')")
    conn.execute("INSERT INTO changeset_spec (changeset_id, spec_sha256, spec_json, ts) VALUES (9005,'x',?,'2026-11-16')",
                 (json.dumps({"operations": [{"op": "criteria_insert", "criteria": [{"code": "CRIT-ANTI-1"}]}]}),))
    # la fila EXISTE (atomicidad rota: el inserto sobrevivio al abort)
    conn.execute("INSERT INTO criteria (code, decision_id, criterion, severity, cotejo) "
                 "VALUES ('CRIT-ANTI-1','ADR-084','x','bloqueante','x')")
sesion(crear_anti)
anti = check()
print("ANTI alcanzable:", anti[0], anti[1][:160])

# profundidad: 3 violaciones aplicadas (primera/media/ultima posicion del barrido)
def crear3(conn):
    for i, cid in enumerate((9010, 9011, 9012), 1):
        conn.execute("DELETE FROM changeset_spec WHERE changeset_id=?", (cid,))
        conn.execute("DELETE FROM changesets WHERE id=?", (cid,))
        conn.execute("DELETE FROM criteria WHERE code=?", (f"CRIT-DEP-{i}",))
        conn.execute("INSERT INTO changesets (id, ts, motivo, state_hash_before, state_hash_after, cambios, estado, agente_id) "
                     "VALUES (?,?,?,?,?,?,?,?)", (cid, "2026-11-16", f"dep {i}", "x", "x", "0", "aplicado", "t"))
        conn.execute("INSERT INTO changeset_spec (changeset_id, spec_sha256, spec_json, ts) VALUES (?,?,?,?)",
                     (cid, "x", json.dumps({"operations": [{"op": "criteria_insert", "criteria": [{"code": f"CRIT-DEP-{i}"}]}]}), "2026-11-16"))
sesion(crear3)
dep = check()
nal = sum(1 for i in (1, 2, 3) if f"CRIT-DEP-{i}" in dep[1])
print("PROFUNDIDAD:", dep[0], "| nombradas:", nal, "/3 |", dep[1][:200])
# limpieza
sesion(lambda conn: [conn.execute("DELETE FROM changeset_spec WHERE changeset_id IN (9005,9010,9011,9012)"),
                     conn.execute("DELETE FROM changesets WHERE id IN (9005,9010,9011,9012)"),
                     conn.execute("DELETE FROM criteria WHERE code LIKE 'CRIT-ANTI-%' OR code LIKE 'CRIT-DEP-%'")])
os.chdir(R)
res = {"anti_alcanzable": {"ok": anti[0], "detalle": anti[1][:200],
                           "armada": anti[0] is False and "ANTI-AMNISTIA" in anti[1]},
       "profundidad": {"ok": dep[0], "nombradas": nal, "armada": nal == 3},
       "crit_083_1_en_specs_le_525": n}
(R / "estado" / "CAP05_O1O2.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
