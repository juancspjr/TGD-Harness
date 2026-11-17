# -*- coding: utf-8 -*-
"""V1 · O8 prueba directa: ¿la fila contracts del tool sobrevive a contract_sync?
Sin batería y sin retiro: consulta SQL antes/después en una copia fresca.
Declara sha de los archivos y si el D5 está presente."""
import hashlib, json, os, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "O8_V1"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db"))
src.backup(dst); dst.close(); src.close()

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

tool = "mcp_grafos_o8.py"
tool_path = D / "01_Motor_SSoT" / tool
tool_path.write_text(
    "#!/usr/bin/env python3\n"
    "# Cabecera de conexiones: filesystem -> 03_Documentacion_Vistas; "
    "sqlite3 -> tgd_core.db SOLO lectura. Autoriza: ADR-O8-TEST.\n"
    "import sys\n\n\ndef main():\n    print('o8')\n\n\n"
    "if __name__ == '__main__':\n    main()\n", encoding="utf-8")

tele = (D / "01_Motor_SSoT" / "tgd_telemetry.py").read_text(encoding="utf-8")
scan = (D / "01_Motor_SSoT" / "tgd_contract_scan.py").read_text(encoding="utf-8")
decl = {
    "sandbox": str(D),
    "sha_tgd_amend": sha(D / "01_Motor_SSoT" / "tgd_amend.py"),
    "sha_tgd_contract_scan": sha(D / "01_Motor_SSoT" / "tgd_contract_scan.py"),
    "sha_tgd_telemetry": sha(D / "01_Motor_SSoT" / "tgd_telemetry.py"),
    "sha_tool": sha(tool_path),
    "D5_presente_telemetry": '.replace(_os.sep, "/")' in tele,
    "contract_sync_code": "sincronizar(cur.connection, directorio)" in
                          (D / "01_Motor_SSoT" / "tgd_amend.py").read_text(encoding="utf-8"),
}

def build(nombre, ops, contract_sync):
    code = (
        "import json, sys\n"
        "sys.path.insert(0,'01_Motor_SSoT')\n"
        "import tgd_spec_gob as G\n"
        "ops=" + json.dumps(ops) + "\n"
        "s=G.construir('.', 'O8 directo', ops, fase='F22-Q-V8.5', ancla=False, "
        "contract_sync=" + ("True" if contract_sync else "False") + ", "
        "prueba={'log':'BATTERY_O1O2.log','bateria':'O8'})\n"
        "json.dump(s, open(%r,'w'), ensure_ascii=False)\n"
        "print(s['expect_hash'])\n" % nombre)
    r = subprocess.run([sys.executable, "-B", "-c", code], cwd=str(D), capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise SystemExit("build falló: " + (r.stderr or "")[-800:])
    return r.stdout.strip().splitlines()[-1]

def aplicar(spec, padre):
    p = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_preflight.py", spec],
                       cwd=str(D), capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    if p.returncode != 0:
        raise SystemExit(f"preflight {spec} falló: " + (p.stdout or "")[-800:])
    a = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_amend.py", spec,
                        "--expect-hash", padre], cwd=str(D), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if a.returncode != 0:
        raise SystemExit(f"amend {spec} falló: " + (a.stdout or "" + a.stderr or "")[-800:])
    return a.stdout.strip().splitlines()[-1]

def fila():
    x = sqlite3.connect(f"file:{(D/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
    r = x.execute("SELECT ruta_archivo, generador FROM contracts WHERE ruta_archivo LIKE ?",
                  (f"%{tool}",)).fetchall()
    x.close()
    return r

# A: decision + capability_declare (SIN contract_sync)
g0 = build("_a.json", [
    {"op": "decision_upsert", "id": "ADR-O8-TEST", "domain": "proceso",
     "title": "O8 test", "estado": "accepted", "fecha": "2026-11-17",
     "decision_txt": "decision de prueba para capability_declare"},
    {"op": "capability_declare", "capabilities": [{
        "archivo": tool, "autoriza": "ADR-O8-TEST", "name": "mcp_grafos_o8",
        "descripcion": "tool de prueba O8"}]}], False)
res_a = aplicar("_a.json", g0)
antes = fila()
# B: contract_sync SOLO
g1 = build("_b.json", [], True)
res_b = aplicar("_b.json", g1)
despues = fila()
out = {"declaracion": decl,
       "A_sin_contract_sync": {"amend": res_a, "contracts_tool": antes},
       "B_contract_sync_solo": {"amend": res_b, "contracts_tool": despues},
       "sobrevive": bool(antes and despues and antes == despues)}
Path(r"C:\Users\juancarlos\TGD\estado\V1_O8_DIRECTO.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1))
