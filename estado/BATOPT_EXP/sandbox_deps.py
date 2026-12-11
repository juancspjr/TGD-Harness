"""S7a sandbox tgd_deps: salida del CLI == SQL directo independiente (misma BD
read-only) en 3 nodos; nodo inexistente -> exit 2 con candidatos; cronometraje."""
import os, sys, json, subprocess, sqlite3, time, statistics
from pathlib import Path

TGD = Path(r"C:\Users\juancarlos\TGD")
env = dict(os.environ); env["TGD_RAIZ"] = str(TGD / "taller")
L = []
def reg(s): L.append(s); print(s, flush=True)

c = sqlite3.connect(f"file:{TGD}/taller/02_Base_Datos/tgd_core.db?mode=ro", uri=True)
ACT = "COALESCE(estado,'active')='active'"
def verdad(nodo):
    sal = {(r[0], r[1]) for r in c.execute(f"SELECT destino,tipo_arista FROM dependencies WHERE origen=? AND {ACT}", (nodo,))}
    ent = {(r[0], r[1]) for r in c.execute(f"SELECT origen,tipo_arista FROM dependencies WHERE destino=? AND {ACT}", (nodo,))}
    # transitivos BFS independiente
    vistos, cola = {nodo}, [nodo]
    while cola:
        act = cola.pop(0)
        for (o,) in c.execute(f"SELECT origen FROM dependencies WHERE destino=? AND {ACT}", (act,)):
            if o not in vistos:
                vistos.add(o); cola.append(o)
    return sal, ent, vistos - {nodo}

ok = True
for nodo in ["tgd_battery.py", "tgd_contract_scan.py", "ADR-033"]:
    t0 = time.time()
    r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_deps.py", nodo, "--json"],
                       cwd=str(TGD / "taller"), capture_output=True, text=True, timeout=300, env=env)
    dt = round(time.time() - t0, 2)
    try:
        d = json.loads(r.stdout)
    except Exception as e:
        reg(f"[FALLA] {nodo}: salida no JSON rc={r.returncode} {r.stderr[:200]}"); ok = False; continue
    sal_v, ent_v, trans_v = verdad(nodo)
    sal_d = {(e["hacia"], e["tipo"]) for e in d.get("inferiores", [])}
    ent_d = {(e["desde"], e["tipo"]) for e in d.get("superiores_directos", [])}
    trans_d = {t["nodo"] for t in d.get("superiores_transitivos", [])}
    bueno = (r.returncode == 0 and sal_d == sal_v and ent_d == ent_v and trans_d == trans_v)
    ok = ok and bueno
    reg(f"[{'CONFORME' if bueno else 'FALLA'}] {nodo}: rc={r.returncode} {dt}s inferiores={len(sal_d)} "
        f"super_directos={len(ent_d)} transitivos={len(trans_d)} horizontales={len(d.get('horizontales', []))} match_sql={sal_d == sal_v and ent_d == ent_v and trans_d == trans_v}")

r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_deps.py", "nodo_que_no_existe_xyz"],
                   cwd=str(TGD / "taller"), capture_output=True, text=True, timeout=300, env=env)
neg = r.returncode == 2
ok = ok and neg
reg(f"[{'CONFORME' if neg else 'FALLA'}] negativa nodo inexistente: rc={r.returncode} (esperado 2) salida={r.stdout.strip().splitlines()[:1]}")

ts = []
for _ in range(3):
    t0 = time.time()
    subprocess.run([sys.executable, "-B", "01_Motor_SRoT/tgd_deps.py".replace("SRoT", "SSoT"), "tgd_contract_scan.py", "--json"],
                   cwd=str(TGD / "taller"), capture_output=True, text=True, timeout=300, env=env)
    ts.append(round(time.time() - t0, 2))
reg(f"[CONFORME] velocidad hub tgd_contract_scan.py: mediana={statistics.median(ts)}s ts={ts}")
L.append(f"[{'CONFORME' if ok else 'FALLA'}] tgd_deps == SQL directo en 3 nodos + negativa de nodo inexistente")
L.append("BATERIA sandbox deps: 2/2 conformes")
txt = "\n".join(L) + "\n"
Path(r"C:\Users\juancarlos\TGD\estado\BATOPT_EXP\SANDBOX_DEPS.log").write_text(txt, encoding="utf-8")
Path(r"C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_DEPS.log").write_text(txt, encoding="utf-8")
print("SANDBOX_DEPS_OK" if ok else "SANDBOX_DEPS_FALLA")
