# -*- coding: utf-8 -*-
"""BAT-F · aplica #529 (frescura) en el sandbox y corre positiva + 3 negativas."""
import hashlib, json, os, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
BASE = R / "sandbox" / "BAT_fix"
PY = sys.executable
res = {}

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def run(args, cwd):
    r = subprocess.run([PY, "-B"] + args, cwd=str(cwd), capture_output=True, text=True,
                       timeout=1800, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")

def gsh(D):
    x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
    v = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    n = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0] + 1
    x.close(); return v, n

def estado(out, cid="ADV-POR-CHANGESET"):
    ls = out.splitlines()
    for i, l in enumerate(ls):
        if l.startswith("[VERDE] " + cid) or l.startswith("[ROJO] " + cid):
            return l.split()[0].strip("[]"), (ls[i + 1].strip() if i + 1 < len(ls) else "")
    return "AUSENTE", ""

def spec_frescura(D, cid, log, log_sha, meta=True):
    g, _ = gsh(D)
    ops = [{"op": "task_upsert", "tareas": [
        {"id": f"BAT-F-{cid}", "fase": "F22-Q-V8.5", "objetivo": f"BAT-F frescura {cid}",
         "estado": "completada", "changeset_id": cid}]}]
    if meta:
        ops.insert(0, {"op": "meta_set", "key": "ADV_FRESCURA_DESDE", "value": f"#{cid}"})
    spec = {"spec_version": "1.0", "expect_hash": g,
            "motivo": f"F22-Q-V8.5 r3: BAT-F frescura del proof (changeset {cid})",
            "operations": ops, "contract_sync": True,
            "battery_proof": {"bateria": "BAT_F", "log": log, "gsh": g, "log_sha256": log_sha}}
    os.chdir(D); sys.path.insert(0, str(D / "01_Motor_SSoT"))
    for m in ("tgd_preflight", "tgd_common"):
        sys.modules.pop(m, None)
    import tgd_preflight as PF
    import tgd_common as C
    conn = C.connect(readonly=True)
    a = PF._analisis_de_impacto(conn, spec); conn.close()
    os.chdir(R)
    spec["impacto"] = {"nodos": sorted(set(a.get("requeridos", []))),
                       "no_visibles": sorted(set(a.get("no_visibles_requeridos", []))),
                       "nodos_transitivos": sorted(set(a.get("nodos_transitivos", [])))}
    p = D / f"_spec_{cid}.json"
    p.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
    return p, g

# log fresco: la corrida de bateria del taller (post-#528), copiada al sandbox
log_fresco = R / "taller" / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log"
if not log_fresco.is_file():
    raise SystemExit("ABORT: falta el log fresco de la corrida post-#528")
dst = BASE / "04_Evidencia_Correcciones" / "BATTERY_BAT_F.log"
shutil.copy2(log_fresco, dst)
stale = BASE / "04_Evidencia_Correcciones" / "BATTERY_STALE.log"
shutil.copy2(R / "estado" / "C2_G3_EVIDENCIA" / "BATTERY_C2_LOTE_STALE.log", stale)
os.utime(stale, (1763000000, 1763000000))  # 2026-11-13
print("log fresco:", dst.stat().st_size, "B | sha", sha(dst)[:16], "| mtime", dst.stat().st_mtime)

# positiva: #529
sp, g = spec_frescura(BASE, 529, "BATTERY_BAT_F.log", sha(dst))
c, out = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)], BASE)
c2, out2 = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", g], BASE)
print("POSITIVA preflight", c, "| amend", c2)
if c2 != 0:
    print(out2[-600:]); raise SystemExit(1)
os.chdir(BASE); sys.path.insert(0, str(BASE / "01_Motor_SSoT"))
import tgd_audit as A
sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash", "BAT-F")
A.registrar_hallazgo(sid, "TEST-BAT-F-529", "test", "frescura #529", "x", "bat_f", sha(dst),
                     "REPRODUCIDO", antes={"log": "04_Evidencia_Correcciones/BATTERY_BAT_F.log"})
A.cerrar_sesion(sid, "VERDE")
os.chdir(R)
c, out = run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"], BASE)
res["positiva"] = estado(out)
print("POSITIVA:", res["positiva"])

def copia(nombre):
    D = R / "sandbox" / f"BAT_{nombre}"
    if D.exists(): shutil.rmtree(D)
    shutil.copytree(BASE, D)
    return D

# F2 · log de OTRA corrida (rancio)
D = copia("F2")
g2, n2 = gsh(D)
sp, _ = spec_frescura(D, n2, "BATTERY_STALE.log", sha(D / "04_Evidencia_Correcciones" / "BATTERY_STALE.log"))
c, _ = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)], D)
c2, out2 = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", g2], D)
c, out = run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"], D)
res["F2_log_rancio"] = {"amend": c2, "check60": estado(out)}
print("F2:", res["F2_log_rancio"])

# F3 · gsh correcto, log correcto, sha declarado FALSO
D = copia("F3")
g3, n3 = gsh(D)
sp, _ = spec_frescura(D, n3, "BATTERY_BAT_F.log", "0" * 64)
c, _ = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)], D)
c2, out2 = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", g3], D)
c, out = run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"], D)
res["F3_sha_falso"] = {"amend": c2, "check60": estado(out)}
print("F3:", res["F3_sha_falso"])

# F4 · sin meta de frescura → fail-closed (el #528 historico sin log_sha256 debe ROJO)
D = copia("F4")
os.chdir(D); sys.path.insert(0, str(D / "01_Motor_SSoT"))
for m in ("tgd_common",):
    sys.modules.pop(m, None)
import tgd_common as C
conn = C.connect(); C.abrir_sesion_escritura(conn)
conn.execute("DELETE FROM ssot_meta WHERE key='ADV_FRESCURA_DESDE'")
C.cerrar_sesion_escritura(conn); C.checkpoint_cerrado(conn)
os.chdir(R)
c, out = run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"], D)
res["F4_sin_meta"] = estado(out)
print("F4:", res["F4_sin_meta"])

res["veredicto"] = {"positiva_verde": res["positiva"][0] == "VERDE",
                    "F2_rojo": res["F2_log_rancio"]["check60"][0] == "ROJO",
                    "F3_rojo": res["F3_sha_falso"]["check60"][0] == "ROJO",
                    "F4_rojo": res["F4_sin_meta"][0] == "ROJO"}
(R / "estado" / "BAT_F_NEGATIVAS.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("VEREDICTO:", json.dumps(res["veredicto"], ensure_ascii=False))
