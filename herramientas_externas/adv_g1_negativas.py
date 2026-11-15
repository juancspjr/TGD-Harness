# -*- coding: utf-8 -*-
"""ADV · G1: N1-N4 sobre copias frescas del sandbox post-#528. Cada ataque con su sha de armado."""
import hashlib, json, os, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
BASE = R / "sandbox" / "ADV_fix"
PY = sys.executable
res = {}

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def copia(nombre):
    D = R / "sandbox" / f"ADV_{nombre}"
    if D.exists():
        shutil.rmtree(D)
    shutil.copytree(BASE, D)
    src = sqlite3.connect(f"file:{(BASE/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
    dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()
    return D

def run(args, cwd, timeout=1200):
    r = subprocess.run([PY, "-B"] + args, cwd=str(cwd), capture_output=True, text=True,
                       timeout=timeout, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")

def estado_check(out, cid="ADV-POR-CHANGESET"):
    lineas = out.splitlines()
    for i, l in enumerate(lineas):
        if l.startswith("[VERDE] " + cid) or l.startswith("[ROJO] " + cid):
            return l.split()[0].strip("[]"), (lineas[i + 1].strip() if i + 1 < len(lineas) else "")
    return "AUSENTE", ""

def gsh_de(D):
    x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
    v = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    nid = x.execute("SELECT MAX(id) FROM changesets").fetchone()[0] + 1
    x.close(); return v, nid

def finding(D, cid, nombre):
    os.chdir(D); sys.path.insert(0, str(D / "01_Motor_SSoT"))
    for m in ("tgd_audit", "tgd_common", "tgd_telemetry"):
        sys.modules.pop(m, None)
    import tgd_audit as A
    sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash", f"ADV {nombre}")
    A.registrar_hallazgo(sid, f"TEST-ADV-{nombre}", "test",
        f"corrida del ataque {nombre} (changeset #{cid})", "ataque controlado",
        f"python -B herramientas_externas/adv_g1_negativas.py {nombre}",
        sha(D / "04_Evidencia_Correcciones" / "BATTERY_C2_FIX_D2.log"), "REPRODUCIDO",
        antes={"log": "04_Evidencia_Correcciones/BATTERY_C2_FIX_D2.log"})
    A.cerrar_sesion(sid, "VERDE")
    os.chdir(R)

def declarado(nombre, gsh_forzado=None):
    D = copia(nombre)
    p = D / "01_Motor_SSoT" / "tgd_common.py"
    p.write_text(p.read_text(encoding="utf-8") + f"\n_ADV_{nombre} = 1\n", encoding="utf-8")
    gsh, nid = gsh_de(D)
    spec = {"spec_version": "1.0", "expect_hash": gsh,
            "motivo": f"F22-Q-V8.5 r3: ataque {nombre} — declara el modulo sin re-anclar",
            "operations": [{"op": "task_upsert", "tareas": [
                {"id": f"ADV-{nombre}", "fase": "F22-Q-V8.5", "objetivo": f"ataque {nombre}",
                 "estado": "completada", "changeset_id": nid}]}],
            "impacto": {"nodos": [], "no_visibles": ["tgd_common.py"], "nodos_transitivos": []},
            "battery_proof": {"bateria": "ADV_N", "log": "BATTERY_C2_FIX_D2.log",
                              "gsh": gsh_forzado or gsh}}
    sp = D / f"_spec_{nombre}.json"
    sp.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
    cp, outp = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)], D)
    ca, outa = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh], D)
    if ca == 0:
        finding(D, nid, nombre)
    c, out = run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"], D)
    return {"preflight": cp, "amend": ca, "changeset": nid if ca == 0 else None,
            "gsh_proof": (gsh_forzado or gsh)[:16], "gsh_padre": gsh[:16], "sha_mutado": sha(p),
            "check60": estado_check(out), "detalle": estado_check(out)[1][:220],
            "check51": estado_check(out, "ADVERSARIAL-VERIFIED")[0]}

# N1 · mutar sin changeset
D = copia("N1")
p = D / "01_Motor_SSoT" / "tgd_common.py"
p.write_text(p.read_text(encoding="utf-8") + "\n_ADV_N1 = 1\n", encoding="utf-8")
c, out = run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"], D)
res["N1"] = {"mutado": "01_Motor_SSoT/tgd_common.py", "sha_mutado": sha(p),
             "check60": estado_check(out), "detalle": estado_check(out)[1][:300],
             "check51_actual": estado_check(out, "ADVERSARIAL-VERIFIED"),
             "prueba": "mutacion de 1 byte sin changeset: el 51 (existencia) debe seguir VERDE y el 60 ROJO"}
res["N2"] = declarado("N2")
res["N3"] = declarado("N3", "1" * 64)
res["N4"] = declarado("N4", None) if False else None

# N4 · changeset sin modulos ni proof
D = copia("N4")
gsh, nid = gsh_de(D)
spec = {"spec_version": "1.0", "expect_hash": gsh,
        "motivo": "F22-Q-V8.5 r3: ataque N4 — changeset sin mutacion de motor",
        "operations": [{"op": "task_upsert", "tareas": [
            {"id": "ADV-N4", "fase": "F22-Q-V8.5", "objetivo": "ataque N4",
             "estado": "completada", "changeset_id": nid}]}]}
sp = D / "_spec_N4.json"
sp.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
cp, _ = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)], D)
ca, _ = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh], D)
c, out = run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"], D)
res["N4"] = {"preflight": cp, "amend": ca, "changeset": nid if ca == 0 else None,
             "check60": estado_check(out), "detalle": estado_check(out)[1][:200],
             "prueba": "changeset sin modulos declarados ni battery_proof"}
res["limpia"] = {"check60": estado_check(run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"], BASE)[1])}
res["veredicto"] = {"N1_rojo": res["N1"]["check60"][0] == "ROJO",
                    "N1_check51_verde": res["N1"]["check51_actual"][0] == "VERDE",
                    "N2_verde": res["N2"]["check60"][0] == "VERDE",
                    "N3_rojo": res["N3"]["check60"][0] == "ROJO",
                    "N4_verde": res["N4"]["check60"][0] == "VERDE",
                    "limpia_verde": res["limpia"]["check60"][0] == "VERDE"}
(R / "estado" / "ADV_G1_NEGATIVAS.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
for k in ("N1", "N2", "N3", "N4", "limpia"):
    print(k, res[k].get("check60"), "|", (res[k].get("prueba") or "")[:90])
print("VEREDICTO:", json.dumps(res["veredicto"], ensure_ascii=False))
