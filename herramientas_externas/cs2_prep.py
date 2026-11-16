# -*- coding: utf-8 -*-
"""CS2 · fix fase_heredada (busca hacia atras) + seed CRIT-079-1. Sandbox -> puerta."""
import hashlib, json, os, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "CS2"
OUT = R / "estado" / "LOTE1_CS2_EVIDENCIA"
OUT.mkdir(parents=True, exist_ok=True)

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(a, cwd=T):
    r = subprocess.run(["python", "-B"] + a, cwd=str(cwd), capture_output=True, text=True,
                       timeout=2400, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")
def gsh(root=T):
    x = sqlite3.connect(f"file:{(root/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
    v = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    x.close(); return v

if S.exists():
    shutil.rmtree(S)
shutil.copytree(T, S)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(S / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()

H = S / "01_Motor_SSoT" / "tgd_spec_gob.py"
h = H.read_text(encoding="utf-8")
OLD = '''def fase_heredada(root):
    """Fase del ultimo changeset APLICADO (la del trabajo en curso)."""
    C = _con(root)
    conn = C.connect(readonly=True)
    try:
        r = conn.execute("SELECT motivo FROM changesets WHERE estado='aplicado' "
                         "ORDER BY id DESC LIMIT 1").fetchone()
    finally:
        conn.close()
    return fase_de_motivo(r[0]) if r else "SIN-FASE"'''
NEW = '''def fase_heredada(root):
    """Fase del trabajo en curso: el changeset aplicado mas reciente que la DECLARE.
    Un eslabon auxiliar sin fase (fixture, telemetria, prueba) no borra la fase
    del trabajo: se retrocede hasta encontrarla (CS2, regresion P31)."""
    C = _con(root)
    conn = C.connect(readonly=True)
    try:
        filas = conn.execute("SELECT motivo FROM changesets WHERE estado='aplicado' "
                             "ORDER BY id DESC LIMIT 200").fetchall()
    finally:
        conn.close()
    for (motivo,) in filas:
        f = fase_de_motivo(motivo)
        if f != "SIN-FASE":
            return f
    return "SIN-FASE"'''
assert OLD in h, "no se encontro fase_heredada"
H.write_text(h.replace(OLD, NEW, 1), encoding="utf-8")
print("helper parcheado:", H.stat().st_size, "B")

# N-a · con un changeset sin fase al final, hereda la fase anterior
x = sqlite3.connect(str(S / "02_Base_Datos" / "tgd_core.db"))
x.execute("UPDATE changesets SET motivo='prueba CS2: eslabon auxiliar sin fase' WHERE id=(SELECT MAX(id) FROM changesets)")
x.commit(); x.close()
code = ("import sys; sys.path.insert(0,'01_Motor_SSoT'); import tgd_spec_gob as G; "
        "print('FASE', G.fase_heredada(r'" + str(S).replace("\\", "\\\\") + "'))")
r = subprocess.run([sys.executable, "-B", "-c", code], cwd=str(S), capture_output=True, text=True,
                   encoding="utf-8", errors="replace")
na = r.stdout.strip()
print("N-a:", na)
# N-b · sin ninguna fase en la historia -> SpecSinFase/ARBITER_SIN_FASE sin eslabon
code2 = ("import sys; sys.path.insert(0,'01_Motor_SSoT'); import tgd_pattern_arbiter as A, tgd_spec_gob as G; "
         "G.fase_heredada=lambda r: 'SIN-FASE'; "
         "\ntry:\n A._por_puerta({'spec_version':'1.0','expect_hash':'x','motivo':'x','operations':[]})\n print('NO_ABORTA')\n"
         "except RuntimeError as e:\n print('ABORTA', 'ARBITER_SIN_FASE' in str(e), str(e)[:50])")
antes = sqlite3.connect(f"file:{(S/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
n0 = antes.execute("SELECT MAX(id) FROM changesets").fetchone()[0]; antes.close()
r2 = subprocess.run([sys.executable, "-B", "-c", code2], cwd=str(S), capture_output=True, text=True,
                    encoding="utf-8", errors="replace")
desp = sqlite3.connect(f"file:{(S/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
n1 = desp.execute("SELECT MAX(id) FROM changesets").fetchone()[0]; desp.close()
nb = {"fired": r2.stdout.strip()[:70], "sin_eslabon": n0 == n1}
print("N-b:", nb)
res = {"N-a": {"fired": na, "ok": na == "FASE F22-Q-V8.5"},
       "N-b": {"expected": "ARBITER_SIN_FASE", "fired": nb["fired"], "sin_eslabon": nb["sin_eslabon"],
               "ok": "ABORTA True" in nb["fired"] and nb["sin_eslabon"]}}
json.dump(res, open(OUT / "01_negativas.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
if not (res["N-a"]["ok"] and res["N-b"]["ok"]):
    raise SystemExit("ABORT: negativas no armadas")
