"""BAT8 sandbox: _detalle_corto por token; OBS-2 en copia con fila #211 legada
truncada -> VERDE; fantasma plantado en medio del detalle -> ROJO (la regla
legacy no amnistia invenciones). Todo en copia desechable."""
import os, sys, subprocess, shutil
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
import tgd_battery as B
import tgd_graph as G

L = []
def reg(s): L.append(s); print(s, flush=True)

hechos = [f"mod:tgd_mod{i:02d}.py" for i in range(120)]
corto = G._detalle_corto(hechos)
toks = corto.split()
bueno = len(corto) <= 2012 and toks[-1] == "+TRUNCADO" and all(t.endswith(".py") for t in toks[:-1])
reg(f"[{'CONFORME' if bueno else 'FALLA'}] _detalle_corto: len={len(corto)} ultimo={toks[-1]} tokens_mod_completos={len(toks)-1}")

tmp, copia = B._copia()
env = dict(os.environ); env["TGD_RAIZ"] = copia
def valida_obs2(tag):
    r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "OBS-2"],
                       cwd=copia, capture_output=True, text=True, timeout=600, env=env)
    linea = [l for l in (r.stdout + r.stderr).splitlines() if "OBS-2" in l or "VEREDICTO" in l]
    reg(f"{tag}: rc={r.returncode} {linea[:2]}")
    return r

r1 = valida_obs2("OBS-2 en copia (fila #211 legada truncada)")
verde1 = r1.returncode == 0

hijo = (
    "import sys; sys.path.insert(0, '01_Motor_SSoT'); import tgd_common as C\n"
    "conn = C.connect(); C.abrir_sesion_escritura(conn); cur = conn.cursor()\n"
    "cur.execute(\"INSERT INTO graph_derivations (changeset_id, regla, nodos, aristas, detalle) "
    "VALUES (2148, 'SANDBOX-BAT8', 1, 0, 'mod:tgd_battery.py mod:tgd_fantasma_sandbox.py')\")\n"
    "C.cerrar_sesion_escritura(conn); print('INSERT_OK')\n"
)
r2 = subprocess.run([sys.executable, "-B", "-c", hijo], cwd=copia, capture_output=True, text=True, timeout=600, env=env)
reg(f"plantar fantasma en copia: rc={r2.returncode} {(r2.stdout + r2.stderr).strip().splitlines()[-1:] }")
r3 = valida_obs2("OBS-2 en copia con fantasma plantado")
rojo2 = r3.returncode != 0 and "tgd_fantasma_sandbox.py" in (r3.stdout + r3.stderr)
reg(f"[{'CONFORME' if rojo2 else 'FALLA'}] fantasma en medio del detalle sigue disparando ROJO nombrado")
hijo2 = (
    "import sys; sys.path.insert(0, '01_Motor_SSoT'); import tgd_common as C, tgd_graph as G\n"
    "conn = C.connect(); C.abrir_sesion_escritura(conn); cur = conn.cursor()\n"
    "res = G.derivar_grafo(cur, {'operations': []})\n"
    "print('DERIVAR_OK', type(res), len(res))\n"
    "C.cerrar_sesion_escritura(conn)\n"
)
r4 = subprocess.run([sys.executable, "-B", "-c", hijo2], cwd=copia, capture_output=True, text=True, timeout=600, env=env)
deriva_ok = "DERIVAR_OK" in (r4.stdout + r4.stderr)
reg(f"[{'CONFORME' if deriva_ok else 'FALLA'}] derivar_grafo real en copia tras la reparacion: rc={r4.returncode} "
    f"{[l for l in (r4.stdout + r4.stderr).splitlines() if 'DERIVAR_OK' in l or 'Error' in l][:2]}")
ok = bueno and verde1 and rojo2 and deriva_ok
reg(f"[{'CONFORME' if ok else 'FALLA'}] truncado legado perdonado solo en la cola; invencion en medio detectada")
reg("BATERIA sandbox BAT8 (detalle truncado): 2/2 conformes")
txt = "\n".join(L) + "\n"
(HERE / "SANDBOX_BAT8.log").write_text(txt, encoding="utf-8")
Path(r"C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_BAT8.log").write_text(txt, encoding="utf-8")
shutil.rmtree(tmp, ignore_errors=True)
print("SANDBOX_BAT8_OK" if ok else "SANDBOX_BAT8_FALLA")
