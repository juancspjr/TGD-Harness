# -*- coding: utf-8 -*-
"""P06 · cierre completo en sandbox con llave: vistas + tarjeta (17 pendientes) + manifiesto.
Incluye el remedio P01 (separador + contract sync). NO toca taller.
"""
import subprocess, shutil, json, hashlib
from pathlib import Path

ROOT = Path(r"C:\Users\juancarlos\TGD")
TALLER = ROOT / "taller"
SB = ROOT / "sandbox"
EV = ROOT / "evidencias" / "P06"; EV.mkdir(parents=True, exist_ok=True)
dst = SB / "P06"
if dst.exists(): shutil.rmtree(dst)
shutil.copytree(TALLER, dst)

def run(args, timeout=400):
    r = subprocess.run(["python", "-B"] + args, cwd=str(dst), capture_output=True, text=True,
                       timeout=timeout, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or ""), (r.stderr or "")

res = {}
# P01 remedy: separador + contract sync
p = dst / "01_Motor_SSoT" / "tgd_contract_scan.py"
s = p.read_text(encoding="utf-8")
old = '''    huerfanos = set(almacenados) - {os.path.relpath(r, os.path.dirname(C.DB_PATH))
                                    for r in archivos_motor(directorio)}'''
new = '''    huerfanos = set(almacenados) - {os.path.relpath(r, os.path.dirname(C.DB_PATH)).replace(os.sep, "/")
                                    for r in archivos_motor(directorio)}'''
assert old in s
p.write_text(s.replace(old, new, 1), encoding="utf-8")
c1, o1, e1 = run(["01_Motor_SSoT/tgd_contract_scan.py", "--sincronizar"])
res["sincronizar"] = {"exit": c1, "tail": (o1 or e1).strip().splitlines()[-1:]}

# P06: tarjeta cuenta PENDIENTES (hoy cuenta en_progreso=0)
p = dst / "06_Herramientas_Auditor" / "tgd_agents_card.py"
s = p.read_text(encoding="utf-8")
old_q = '''        no_existe = con.execute(
            "SELECT COUNT(*) FROM tasks WHERE estado='en_progreso'"
        ).fetchone()[0]'''
new_q = '''        no_existe = con.execute(
            "SELECT COUNT(*) FROM tasks WHERE estado='pendiente'"
        ).fetchone()[0]'''
assert old_q in s
s = s.replace(old_q, new_q, 1)
old_lbl = 'f"- **Deudas abiertas**: {debts_abiertas} · **Tareas vivas**: "'
new_lbl = 'f"- **Deudas abiertas**: {debts_abiertas} · **Tareas pendientes**: "'
assert old_lbl in s
s = s.replace(old_lbl, new_lbl, 1)
p.write_text(s, encoding="utf-8")
res["card_patch_sha"] = hashlib.sha256(p.read_bytes()).hexdigest()

# cierre: vistas -> tarjeta -> manifiesto
c2, o2, e2 = run(["01_Motor_SSoT/tgd_generate_views.py"])
res["views"] = {"exit": c2}
c3, o3, e3 = run(["06_Herramientas_Auditor/tgd_agents_card.py", "--generar"])
res["card_generar"] = {"exit": c3, "tail": (o3 or e3).strip().splitlines()[-2:]}
c4, o4, e4 = run(["01_Motor_SSoT/tgd_manifest.py"])
res["manifest"] = {"exit": c4, "tail": (o4 or e4).strip().splitlines()[-2:]}
print("sincronizar:", c1, "| views:", c2, "| card:", c3, "| manifest:", c4)

# checks de la tarjeta
c5, o5, e5 = run(["06_Herramientas_Auditor/tgd_agents_card.py", "--check", "stale"])
res["stale"] = {"exit": c5, "salida": (o5 or e5).strip()}
c6, o6, e6 = run(["06_Herramientas_Auditor/tgd_agents_card.py", "--check", "nucleo"])
res["nucleo"] = {"exit": c6, "salida": (o6 or e6).strip()}
print("stale:", res["stale"]["salida"], "| nucleo:", res["nucleo"]["salida"])

# tarjeta dice 17 pendientes?
ag = (dst / "AGENTS.md").read_text(encoding="utf-8")
linea = [l.strip() for l in ag.splitlines() if "Tareas pendientes" in l or "Tareas vivas" in l]
res["tarjeta_tareas"] = linea
print("tarjeta:", linea)
c7, o7, e7 = run(["01_Motor_SSoT/tgd_validate.py"])
res["validate"] = {"exit": c7,
                   "veredicto": [l for l in o7.splitlines() if l.startswith("VEREDICTO")],
                   "new02": [l.strip() for l in o7.splitlines() if "NEW-02" in l]}
print("validate:", res["validate"]["veredicto"], "|", res["validate"]["new02"])

res["veredicto"] = "VERDE" if (c5 == 0 and c6 == 0 and any("Tareas pendientes**: 17" in l for l in linea)
                              and "[VERDE] NEW-02" in o7) else "ROJO"
(EV/"P06_cierre_resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("VEREDICTO P06:", res["veredicto"])
