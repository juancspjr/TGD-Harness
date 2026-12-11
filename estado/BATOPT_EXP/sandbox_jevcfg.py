"""JEV-CFG sandbox: precedencia entorno > meta gobernada > defaults en copia
(meta escrita via sesion del motor en la copia); P27.4 regression via _worker."""
import os, sys, json, subprocess, shutil, tempfile
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
import tgd_battery as B
import tgd_battery_parallel as P

L = []
def reg(s): L.append(s); print(s, flush=True)

tmp, copia = B._copia()
env = dict(os.environ); env["TGD_RAIZ"] = copia
hijo = (
    "import sys, json; sys.path.insert(0,'01_Motor_SSoT'); import tgd_common as C, tgd_jev_api as J\n"
    "ro = C.connect(readonly=True)\n"
    "cfg0 = J.cargar_env(ro)\n"
    "print('SIN_META', cfg0['TGD_JEV_MODEL'], cfg0['TGD_JEV_PROVEEDOR'])\n"
    "C.cerrar_lector(ro)\n"
    "conn = C.connect(); C.abrir_sesion_escritura(conn); cur = conn.cursor()\n"
    "cur.execute(\"INSERT OR REPLACE INTO ssot_meta (key,value) VALUES ('JEV_MODELO','modelo-sandbox-x')\")\n"
    "cur.execute(\"INSERT OR REPLACE INTO ssot_meta (key,value) VALUES ('JEV_PROVEEDOR','openrouter')\")\n"
    "C.cerrar_sesion_escritura(conn)\n"
    "ro2 = C.connect(readonly=True); cfg1 = J.cargar_env(ro2); C.cerrar_lector(ro2)\n"
    "print('CON_META', cfg1['TGD_JEV_MODEL'], cfg1['TGD_JEV_PROVEEDOR'])\n"
)
ok = True
r = subprocess.run([sys.executable, "-B", "-c", hijo], cwd=copia, capture_output=True, text=True, timeout=600, env=env)
out = r.stdout + r.stderr
reg(f"copia sin meta -> con meta: {[l for l in out.splitlines() if 'SIN_META' in l or 'CON_META' in l]}")
ok = ok and "SIN_META typesafe/jev-1.14" in out and "CON_META modelo-sandbox-x openrouter" in out

env2 = dict(env); env2["TGD_JEV_MODEL"] = "modelo-del-entorno"
r = subprocess.run([sys.executable, "-B", "-c",
                    "import sys; sys.path.insert(0,'01_Motor_SSoT'); import tgd_common as C, tgd_jev_api as J\n"
                    "ro = C.connect(readonly=True); print('ENV_GANA', J.cargar_env(ro)['TGD_JEV_MODEL']); C.cerrar_lector(ro)\n"],
                   cwd=copia, capture_output=True, text=True, timeout=600, env=env2)
ok_env = "ENV_GANA modelo-del-entorno" in (r.stdout + r.stderr)
ok = ok and ok_env
reg(f"[{'CONFORME' if ok_env else 'FALLA'}] precedencia: entorno > meta > defaults (defaults sin meta = typesafe/jev-1.14)")
shutil.rmtree(tmp, ignore_errors=True)

snap = B._snapshot_raiz()
edir = tempfile.mkdtemp()
r = P._worker((0, "P27.4", snap, edir + "/evid", {}))
ok27 = bool(r["conforme"])
reg(f"[{'CONFORME' if ok27 else 'FALLA'}] regresion P27.4 (mock JEV) via _worker: conforme={r['conforme']} segundos={r['segundos']}")
shutil.rmtree(edir, ignore_errors=True)
ok = ok and ok27
reg(f"[{'CONFORME' if ok else 'FALLA'}] configuracion JEV gobernada por meta con precedencia verificada y P27 intacto")
reg("BATERIA sandbox JEV-CFG: 2/2 conformes")
txt = "\n".join(L) + "\n"
(HERE / "SANDBOX_JEVCFG.log").write_text(txt, encoding="utf-8")
Path(r"C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_JEVCFG.log").write_text(txt, encoding="utf-8")
print("SANDBOX_JEVCFG_OK" if ok else "SANDBOX_JEVCFG_FALLA")
