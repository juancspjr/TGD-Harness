# -*- coding: utf-8 -*-
"""P04 · PATTERN_CONFORMANCE 0/0/0 — G0/G1/G4 en sandbox (MODO_AUTONOMO_SEGURO).
Reproduce 0/0, aplica hardening fail-closed, prueba negativa (0 formas -> ROJO),
positiva (1 forma -> N>0 con denominador) y negativa armada (regla SQL rota).
"""
import subprocess, shutil, hashlib, json, re, sqlite3
from pathlib import Path

ROOT = Path(r"C:\Users\juancarlos\TGD")
TALLER = ROOT / "taller"
SB = ROOT / "sandbox"
EV = ROOT / "evidencias" / "P04"; EV.mkdir(parents=True, exist_ok=True)

def fresh(name):
    dst = SB / name
    if dst.exists(): shutil.rmtree(dst)
    shutil.copytree(TALLER, dst)
    return dst

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def validate(copy):
    r = subprocess.run(["python", "-B", "01_Motor_SSoT/tgd_validate.py"], cwd=str(copy),
                       capture_output=True, text=True, timeout=180, encoding="utf-8", errors="replace")
    out = (r.stdout or "") + (r.stderr or "")
    lines = out.splitlines()
    pat = []
    for i, l in enumerate(lines):
        if "PATTERN_CONFORMANCE" in l:
            pat = [l] + lines[i+1:i+3]
            break
    return r.returncode, pat, out

def db_update(copy, sql, args=()):
    c = sqlite3.connect(str(copy / "02_Base_Datos" / "tgd_core.db"))
    # stub del guard para pruebas EN LA COPIA (simula sesion autorizada)
    c.create_function("tgd_tx_valid", 1, lambda x: 1)
    c.create_function("tgd_vista_ruta_valida", 1, lambda x: 1)
    c.execute(sql, args); c.commit(); c.close()

PATCH = [
    ("    n_ops = 0\n    for cs_id, spec_s in cur.execute(",
     "    n_ops = 0\n    n_unidades = 0\n    for cs_id, spec_s in cur.execute("),
    ("        for op, otype in unidades:\n            if otype not in mapa:\n                continue\n            n_ops += 1",
     "        for op, otype in unidades:\n            n_unidades += 1\n            if otype not in mapa:\n                continue\n            n_ops += 1"),
    ('    if problemas:\n        return False, "; ".join(problemas[:3]) + (" …" if len(problemas) > 3 else "")',
     '    if n_unidades > 0 and not formas:\n        return False, (f"PATTERN_SIN_FORMAS: {n_unidades} unidad(es) post-umbral (>{umbral}) "\n                       "y 0 patrón(es) de forma registrados (operation_type NULL) — el gate "\n                       "no puede certificar conformidad (prohibición 7: VERDE sin denominador real)")\n    if problemas:\n        return False, (f"[{n_unidades} unidad(es) post-umbral (>{umbral}) · {len(formas)} forma(s)] "\n                       + "; ".join(problemas[:3]) + (" …" if len(problemas) > 3 else ""))'),
]

def apply_patch(copy):
    p = copy / "01_Motor_SSoT" / "tgd_pattern_arbiter.py"
    s = p.read_text(encoding="utf-8")
    for a, b in PATCH:
        assert a in s, f"bloque no encontrado: {a[:40]!r}"
        s = s.replace(a, b, 1)
    p.write_text(s, encoding="utf-8")
    return p

res = {}
copy = fresh("P04")
# G0: pristina -> check 38 = 0/0 VERDE
code0, pat0, _ = validate(copy)
res["G0_pristina"] = {"exit": code0, "pattern_line": pat0}
print("G0 exit:", code0); [print("  ", l[:180]) for l in pat0]

# G1: parche hardening
p = apply_patch(copy)
res["patch_sha256"] = sha(p)
code1, pat1, _ = validate(copy)
rojo_0formas = any("PATTERN_SIN_FORMAS" in l for l in pat1) and code1 == 1
res["G1_negativa_0_formas"] = {"exit": code1, "pattern_line": pat1, "ok": rojo_0formas}
print("G1 (0 formas) exit:", code1, "| ROJO PATTERN_SIN_FORMAS:", rojo_0formas); [print("  ", l[:180]) for l in pat1]

# Positiva: sembrar 1 forma con operation_type real (en la COPIA)
db_update(copy, "UPDATE system_patterns SET operation_type='meta_set' WHERE patron_id='PAT-FORM-CHAIN-001'")
code2, pat2, _ = validate(copy)
m = re.search(r"(\d+) unidad\(es\) post-umbral.*?(\d+) (?:patrón|forma)", " ".join(pat2))
n_exam = int(m.group(1)) if m else None
n_formas = int(m.group(2)) if m else None
res["G1_positiva_1_forma"] = {"exit": code2, "pattern_line": pat2, "n_examinadas": n_exam, "n_formas": n_formas,
                              "ok": bool(n_exam and n_exam > 0 and n_formas == 1)}
print("G1 (1 forma) exit:", code2, "| examinadas:", n_exam, "| formas:", n_formas); [print("  ", l[:180]) for l in pat2]

# Restaurar NULL -> vuelve el ROJO de 0 formas (negativa reproducible)
db_update(copy, "UPDATE system_patterns SET operation_type=NULL WHERE patron_id='PAT-FORM-CHAIN-001'")
code3, pat3, _ = validate(copy)
res["G1_restaurado_0_formas"] = {"exit": code3, "ok": any("PATTERN_SIN_FORMAS" in l for l in pat3)}
print("G1 (restaurado) exit:", code3, "| ROJO:", any("PATTERN_SIN_FORMAS" in l for l in pat3))

# Negativa armada: regla SQL rota -> ROJO fail-closed
db_update(copy, "UPDATE system_patterns SET operation_type='meta_set', semantic_rules='[{\"regla\":\"rota\",\"cotejo\":\"sql:SELECT * FROM tabla_que_no_existe\"}]' WHERE patron_id='PAT-FORM-CHAIN-001'")
arm_sha = sha(copy / "02_Base_Datos" / "tgd_core.db")
code4, pat4, _ = validate(copy)
armado_ok = code4 == 1 and any("PATTERN_STRUCTURAL_DIVERGENCE" in l or "SQL inv" in l for l in pat4)
res["N_armada_regla_rota"] = {"exit": code4, "ok": armado_ok, "sha_db_armado": arm_sha, "pattern_line": pat4}
print("N armada exit:", code4, "| ROJO divergence:", armado_ok); [print("  ", l[:180]) for l in pat4]

res["veredicto"] = "VERDE" if (rojo_0formas and res["G1_positiva_1_forma"]["ok"] and res["G1_restaurado_0_formas"]["ok"] and armado_ok) else "ROJO"
(EV / "P04_G0_G1_resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("VEREDICTO P04:", res["veredicto"])
