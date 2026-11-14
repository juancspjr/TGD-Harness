# -*- coding: utf-8 -*-
"""P03 · regimen de validate (escribe 54 filas defect_log/corrida) — G0/G1 en sandbox.
Demuestra la escritura, aplica flag --sin-diario (medicion pura) y prueba A/B.
"""
import subprocess, shutil, hashlib, json, sqlite3
from pathlib import Path

ROOT = Path(r"C:\Users\juancarlos\TGD")
TALLER = ROOT / "taller"
SB = ROOT / "sandbox"
EV = ROOT / "evidencias" / "P03"; EV.mkdir(parents=True, exist_ok=True)

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def fresh(name):
    dst = SB / name
    if dst.exists(): shutil.rmtree(dst)
    shutil.copytree(TALLER, dst)
    return dst

def defectos(copy):
    c = sqlite3.connect(f"file:{(copy/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
    n = c.execute("SELECT COUNT(*) FROM defect_log").fetchone()[0]
    c.close(); return n

def validate(copy, extra=()):
    r = subprocess.run(["python", "-B", "01_Motor_SSoT/tgd_validate.py", *extra], cwd=str(copy),
                       capture_output=True, text=True, timeout=180, encoding="utf-8", errors="replace")
    out = (r.stdout or "") + (r.stderr or "")
    ver = [l for l in out.splitlines() if l.startswith("VEREDICTO")]
    return r.returncode, (ver[0] if ver else ""), out

res = {}
copy = fresh("P03")
db0_sha, db0_n = sha(copy/"02_Base_Datos"/"tgd_core.db"), defectos(copy)
code, ver, out = validate(copy)
db1_sha, db1_n = sha(copy/"02_Base_Datos"/"tgd_core.db"), defectos(copy)
res["G0_escribe"] = {"exit": code, "veredicto": ver, "defect_log_antes": db0_n, "defect_log_despues": db1_n,
                     "delta": db1_n - db0_n, "db_sha_cambia": db0_sha != db1_sha}
print("G0 validate exit:", code, "| defect_log:", db0_n, "->", db1_n, "| delta:", db1_n - db0_n)

# Parche --sin-diario (early-exit antes de la conexion de escritura)
p = copy / "01_Motor_SSoT" / "tgd_validate.py"
s = p.read_text(encoding="utf-8")
target = "    C.cerrar_lector(conn)\n    # Event sourcing: la observación queda en el diario (fuera del hash de estado)."
repl = ("    C.cerrar_lector(conn)\n"
        "    if \"--sin-diario\" in sys.argv:\n"
        "        print(\"[MEDICION] --sin-diario: diario no escrito (defect_log intacto)\")\n"
        "        sys.exit(0 if veredicto == \"VERDE\" else 1)\n"
        "    # Event sourcing: la observación queda en el diario (fuera del hash de estado).")
assert target in s
p.write_text(s.replace(target, repl, 1), encoding="utf-8")
res["patch_sha256"] = sha(p)

# G1: --sin-diario -> defect_log NO cambia; veredicto igual
n_before, sha_before = defectos(copy), sha(copy/"02_Base_Datos"/"tgd_core.db")
code2, ver2, out2 = validate(copy, ("--sin-diario",))
n_after, sha_after = defectos(copy), sha(copy/"02_Base_Datos"/"tgd_core.db")
res["G1_sin_diario"] = {"exit": code2, "veredicto": ver2, "defect_log_antes": n_before,
                        "defect_log_despues": n_after, "delta": n_after - n_before,
                        "db_sha_igual": sha_before == sha_after,
                        "medicion_linea": "[MEDICION]" in out2}
print("G1 --sin-diario exit:", code2, "| delta defect_log:", n_after - n_before, "| db sha igual:", sha_before == sha_after)

# A==B: dos corridas --sin-diario -> mismo veredicto y DB intacta
code3, ver3, _ = validate(copy, ("--sin-diario",))
n_after2 = defectos(copy)
res["A_igual_B"] = {"veredicto_a": ver2, "veredicto_b": ver3, "mismo_veredicto": ver2 == ver3,
                    "db_intacta": n_after2 == n_after}
print("A==B veredicto:", ver2 == ver3, "| db intacta:", n_after2 == n_after)

res["veredicto"] = "VERDE" if (db1_n - db0_n > 0 and res["G1_sin_diario"]["delta"] == 0
                              and res["G1_sin_diario"]["db_sha_igual"] and ver2 == ver3) else "ROJO"
(EV / "P03_G0_G1_resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("VEREDICTO P03:", res["veredicto"])
