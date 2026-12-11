"""Hijo in-process: importa el motor DE LA COPIA una vez y corre un check N veces.
Uso: python exp1_inproc.py <copia> <CHECKID> <reps>"""
import os, sys, time, json
copia, cid, reps = sys.argv[1], sys.argv[2], int(sys.argv[3])
sys.path.insert(0, os.path.join(copia, "01_Motor_SSoT"))
os.chdir(copia)
os.environ["TGD_RAIZ"] = copia
import tgd_validate as V

fn = {c: f for c, _n, f in V.CHECKS}[cid]
out = []
for i in range(reps):
    conn = V.C.connect(readonly=True)
    cur = conn.cursor()
    cur.execute("BEGIN")
    t0 = time.time()
    ok, det = fn(cur)
    dt = round(time.time() - t0, 3)
    cur.execute("COMMIT")
    try:
        V.C.cerrar_lector(conn)
    except Exception:
        conn.close()
    out.append({"i": i, "ok": bool(ok), "dt": dt, "detalle": str(det)[:120]})
print("INPROC_JSON " + json.dumps(out))
