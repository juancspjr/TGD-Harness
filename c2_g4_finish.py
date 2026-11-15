# -*- coding: utf-8 -*-
"""C2-G4 · tras #527 aplicado: hallazgos + cierre + validate x2 + publicacion final."""
import hashlib, json, os, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
OUT = E / "C2_G4_EVIDENCIA"
OUT.mkdir(parents=True, exist_ok=True)

def run(args, cwd=T, timeout=1800):
    r = subprocess.run(["python", "-B"] + args, cwd=str(cwd), capture_output=True, text=True,
                       timeout=timeout, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

a1 = json.loads((E / "C2_BATERIA_A1A10.json").read_text(encoding="utf-8"))
armados, total = a1["armados"], a1["total"]
os.chdir(T)
sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_audit as A
sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash",
                     "C2 G4: verificacion de la vuelta (A1-A10, validate x2, bateria, resguardo)")
print("sesion:", sid)
log = T / "04_Evidencia_Correcciones" / "BATTERY_C2_FIX_D2.log"
A.registrar_hallazgo(sid, "TEST-F22-Q-V8.5-A1A10", "test",
    f"Bateria A1-A10 sobre copia limpia: {armados}/{total} armados; A9 NO_ARMABLE con contraejemplo ejecutado (206 specs)",
    "si un ataque no enciende su check, el control es decorativo; la prueba de armado lo refuta",
    "python -B c2_bateria_a1a10.py (sandbox/BATERIA_A1_A10, copia del taller post-#526)",
    sha(E / "C2_BATERIA_A1A10.json"), "REPRODUCIDO",
    antes={"log": "04_Evidencia_Correcciones/BATTERY_C2_FIX_D2.log"},
    despues={"armados": f"{armados}/{total}", "no_armables": a1.get("no_armables")})
print("finding A1-A10 OK")
A.registrar_hallazgo(sid, "HALLAZGO-F22-Q-V8.5-BATERIA-BLOQUEA-PAQUETE", "hallazgo",
    "La bateria pre-publicacion da 73/95 (22 fallas PRE-EXISTENTES): tgd_package.py exige 95/95 y aborta fail-closed",
    "el paquete certificado estaba bloqueado desde el endurecimiento del preflight; el proof rancio de #525 lo ocultaba",
    "python -B -c 'import tgd_battery as B; B.pruebas_activas()' (sandbox C2_fix_d2, 2026-11-15)",
    sha(log), "REPRODUCIDO",
    antes={"log": "04_Evidencia_Correcciones/BATTERY_C2_FIX_D2.log"},
    despues={"baseline_fallas": 26, "ahora": 22, "regresiones": 0,
             "corregidas": ["P25.28", "P30", "P31", "P32"], "deuda": "DEUDA-BATERIA-PREFLIGHT"})
print("hallazgo paquete OK")
a9 = a1.get("A9", {})
A.registrar_hallazgo(sid, "HALLAZGO-F22-Q-V8.5-ADVERSARIAL-INERCIAL", "hallazgo",
    ("ADVERSARIAL-VERIFIED (i) no distingue 'declarado alguna vez' de 'declarado por este cambio': hacen falta "
     f"{a9.get('specs_borradas_para_disparar')} borrados para encenderlo"),
    "si el check no puede fallar en el caso que dice cubrir, es umbral inercial y no ley",
    "python -B c2_bateria_a1a10.py (A9: mutar tgd_generate_views.py + borrar specs 525/526 = VERDE; borrar todo >=319 = ROJO)",
    sha(E / "C2_BATERIA_A1A10.json"), "REPRODUCIDO",
    antes={"log": "04_Evidencia_Correcciones/BATTERY_C2_FIX_D2.log"},
    despues={"deuda": "DEUDA-ADVERSARIAL-COBERTURA", "dispara_con_todo_borrado": a9.get("dispara_con_todo_borrado")})
print("hallazgo adversarial inercial OK")
A.cerrar_sesion(sid, "VERDE")
print("sesion cerrada VERDE")

res = {"cierre": {}}
for args in (["01_Motor_SSoT/tgd_generate_views.py"],
             ["01_Motor_SSoT/tgd_connections_index.py"],
             ["01_Motor_SSoT/tgd_generate_estado.py"],
             ["06_Herramientas_Auditor/tgd_agents_card.py", "--generar"],
             ["06_Herramientas_Auditor/tgd_agents_card.py", "--check", "stale", "--salir"],
             ["01_Motor_SSoT/tgd_manifest.py"]):
    c, out = run(args)
    res["cierre"][args[0] + str(args[1:])] = c
    print("CIERRE", args[0].split("/")[-1], args[1:], "->", c, "|",
          out.strip().splitlines()[-1][:110] if out.strip() else "")
res["validate"] = []
for k in (1, 2):
    c, out = run(["01_Motor_SSoT/tgd_validate.py"])
    (OUT / f"03_validate{k}.txt").write_text(out, encoding="utf-8")
    lines = out.splitlines()
    rojos = [l.split()[1] for l in lines if l.startswith("[ROJO]")]
    ver = next((l for l in lines if l.startswith("VEREDICTO")), "")
    res["validate"].append({"exit": c, "veredicto": ver, "rojos": rojos})
    print(f"VALIDATE{k}:", ver, "| ROJOS:", rojos)
res["A_igual_B"] = res["validate"][0]["veredicto"] == res["validate"][1]["veredicto"]
res["publicacion_final"] = {}
for args in (["01_Motor_SSoT/tgd_generate_views.py"], ["01_Motor_SSoT/tgd_manifest.py"]):
    c, out = run(args)
    res["publicacion_final"][args[0]] = c
    print("FINAL", args[0].split("/")[-1], "->", c, "|",
          out.strip().splitlines()[-1][:110] if out.strip() else "")
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
res["gsh"] = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
res["changesets"] = [tuple(r) for r in x.execute(
    "SELECT id, estado, substr(motivo,1,80) FROM changesets ORDER BY id DESC LIMIT 4")]
res["deudas"] = [tuple(r) for r in x.execute(
    "SELECT id, estado FROM debts WHERE id LIKE 'DEUDA-%' AND (id LIKE '%BATERIA%' OR id LIKE '%PROOF%' OR id LIKE '%DRIFT%' OR id LIKE '%AUDIT%' OR id LIKE '%ADVERSARIAL%')")]
x.close()
(E / "C2_G4_RESULTADO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("GSH:", res["gsh"])
print("changesets:", res["changesets"])
print("deudas:", res["deudas"])
print("A==B:", res["A_igual_B"])
