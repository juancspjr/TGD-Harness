# -*- coding: utf-8 -*-
"""P08 · trigger_journal congelado en #340 — G0/G1 en sandbox.
Prueba --evaluar (actualiza journal), anti-cascada (no duplica) y 2 negativas armadas.
"""
import subprocess, shutil, hashlib, json, sqlite3
from pathlib import Path

ROOT = Path(r"C:\Users\juancarlos\TGD")
TALLER = ROOT / "taller"
SB = ROOT / "sandbox"
EV = ROOT / "evidencias" / "P08"; EV.mkdir(parents=True, exist_ok=True)

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def fresh(name):
    dst = SB / name
    if dst.exists(): shutil.rmtree(dst)
    shutil.copytree(TALLER, dst)
    return dst

def run(copy, args):
    r = subprocess.run(["python", "-B", "06_Herramientas_Auditor/tgd_trigger_engine.py"] + args,
                       cwd=str(copy), capture_output=True, text=True, timeout=120,
                       encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or ""), (r.stderr or "")

def journal(copy):
    return json.loads((copy / "06_Herramientas_Auditor" / "trigger_journal.json").read_text(encoding="utf-8"))

def db_exec(copy, sql, args=()):
    c = sqlite3.connect(str(copy / "02_Base_Datos" / "tgd_core.db"))
    c.create_function("tgd_tx_valid", 1, lambda x: 1)
    c.create_function("tgd_vista_ruta_valida", 1, lambda x: 1)
    c.execute(sql, args); c.commit(); c.close()

res = {}
# G0: estado actual (taller, solo lectura del journal)
j0 = journal(TALLER)
ids0 = [e["changeset_id"] for e in j0["entradas"]]
res["G0"] = {"n_entradas": len(ids0), "max": max(ids0), "actual": 521, "brecha": 521 - max(ids0)}
print("G0 journal:", res["G0"])

# G1: --evaluar en copia
copy = fresh("P08")
code, out, err = run(copy, ["--evaluar"])
j1 = journal(copy)
ids1 = [e["changeset_id"] for e in j1["entradas"]]
res["G1_evaluar"] = {"exit": code, "n_antes": len(ids0), "n_despues": len(ids1),
                     "max_despues": max(ids1), "brecha_despues": 521 - max(ids1),
                     "salida": out.strip().splitlines()[:6], "sha_journal": sha(copy / "06_Herramientas_Auditor" / "trigger_journal.json")}
print("G1 --evaluar exit:", code, "| entradas:", len(ids0), "->", len(ids1), "| max:", max(ids1))

# Anti-cascada: re-evaluar -> omite, no duplica
code2, out2, err2 = run(copy, ["--evaluar"])
j2 = journal(copy)
res["ANTI_CASCADA"] = {"exit": code2, "n_entradas": len(j2["entradas"]), "sin_duplicar": len(j2["entradas"]) == len(ids1),
                       "salida": out2.strip().splitlines()[:3]}
print("Anti-cascada: entradas", len(ids1), "->", len(j2["entradas"]), "| no duplica:", len(j2["entradas"]) == len(ids1))

# Negativa A: journal corrupto -> fail-closed
copy_a = fresh("P08_a")
jp = copy_a / "06_Herramientas_Auditor" / "trigger_journal.json"
jp.write_text("{ esto no es json", encoding="utf-8")
codeA, outA, errA = run(copy_a, ["--estado"])
res["N_A_journal_corrupto"] = {"exit": codeA, "fail_closed": "JOURNAL_ILEGIBLE" in (outA + errA),
                               "salida": (outA + errA).strip().splitlines()[-2:]}
print("N A journal corrupto: exit", codeA, "| fail-closed:", "JOURNAL_ILEGIBLE" in (outA + errA))

# Negativa B: spec post-319 con nodo contratado y SIN battery_proof -> TRG-01 GAPS
copy_b = fresh("P08_b")
fake = json.dumps({"impacto": {"nodos": ["tgd_common.py"], "no_visibles": []}, "operations": []})
db_exec(copy_b, "INSERT INTO changeset_spec (changeset_id, spec_sha256, spec_json, ts) VALUES (?,?,?,?)",
        (99999, "fake", fake, "2026-11-14"))
codeB, outB, errB = run(copy_b, ["--cotejo-trg01"])
res["N_B_mutacion_sin_bateria"] = {"exit": codeB, "gaps": "GAPS" in outB, "salida": outB.strip().splitlines()[:4]}
print("N B mutacion sin bateria: exit", codeB, "| GAPS:", "GAPS" in outB)

res["veredicto"] = "VERDE" if (max(ids1) == 521 and res["ANTI_CASCADA"]["sin_duplicar"]
                              and res["N_A_journal_corrupto"]["fail_closed"]
                              and res["N_B_mutacion_sin_bateria"]["gaps"]) else "ROJO"
(EV / "P08_G0_G1_resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("VEREDICTO P08:", res["veredicto"])
