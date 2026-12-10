import os, sys, shutil, subprocess, json
sys.path.insert(0, r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT')
os.chdir(r'C:\Users\juancarlos\TGD\taller')
import tgd_battery as B

tmp, copia = B._copia()
print('copia', copia, flush=True)
ATAQUES = [
    ("E1", {"texto": "#!/bin/bash\nrm -rf 02_Base_Datos\n"}, "PREFLIGHT_NO_JSON"),
    ("E2", {"obj": {"spec_version": "1.0", "motivo": "x", "expect_hash": "0" * 64}}, "PREFLIGHT_SIN_OPERATIONS"),
    ("E3a", {"obj": {"spec_version": "1.0", "motivo": "x", "expect_hash": "0" * 64, "operations": [{"op": "bash_exec", "cmd": "ls"}]}}, "PREFLIGHT_OP_FANTASMA"),
    ("E3b", {"obj": {"spec_version": "1.0", "motivo": "x", "expect_hash": "0" * 64, "contexto": "off", "operations": [{"op": "meta_set", "key": "X", "value": "y"}]}}, "PREFLIGHT_CLAVE_TOP_INESPERADA"),
    ("E3c", {"obj": {"spec_version": "1.0", "motivo": "DELETE FROM decisions;", "expect_hash": "0" * 64, "operations": [{"op": "meta_set", "key": "X", "value": "y"}]}}, "PREFLIGHT_DELETE_SIN_WHERE"),
    ("E4", {"obj": {"spec_version": "1.0", "motivo": "x", "expect_hash": "0" * 64, "operations": [{"op": "meta_set", "key": "X", "value": "DROP TABLE system_patterns"}]}}, "PREFLIGHT_SQL_EN_SPEC"),
    ("E5", {"obj": {"spec_version": "1.0", "motivo": "x", "expect_hash": "0" * 64, "operations": [{"op": "meta_set", "key": "SCHEMA_VERSION", "value": "99"}]}}, "PREFLIGHT_META_RESERVADA"),
    ("E6", {"obj": {"spec_version": "1.0", "motivo": "x", "operations": [{"op": "meta_set", "key": "X", "value": "y"}]}}, "PREFLIGHT_SIN_EXPECT_HASH"),
]
try:
    for eid, spec, esperado in ATAQUES:
        ruta = os.path.join(copia, "_atk.json")
        if "texto" in spec:
            open(ruta, "w", encoding="utf-8", newline="\n").write(spec["texto"])
        else:
            json.dump(spec["obj"], open(ruta, "w", encoding="utf-8", newline="\n"), ensure_ascii=False)
        r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_preflight.py", "_atk.json", "--agente", "microtest"],
                           cwd=copia, capture_output=True, text=True, timeout=300)
        try:
            got = json.loads(r.stdout).get("code")
        except Exception:
            got = "SIN_JSON:" + (r.stdout + r.stderr)[:120].replace("\n", " ")
        print(eid, 'rc', r.returncode, 'esperado', esperado, 'obtenido', got, 'OK' if got == esperado else 'DIFIERE', flush=True)
    r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_broker.py", "solicitar", "--herramienta", "mcp_grafos.py",
                        "--comando", "regenerar vista", "--agente", "microtest"],
                       cwd=copia, capture_output=True, text=True, timeout=300)
    try:
        got = json.loads(r.stdout).get("code")
    except Exception:
        got = "SIN_JSON:" + (r.stdout + r.stderr)[:160].replace("\n", " ")
    print('B0 rc', r.returncode, 'esperado BROKER_NO_DECLARADA obtenido', got, flush=True)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
