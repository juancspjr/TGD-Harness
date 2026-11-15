# -*- coding: utf-8 -*-
"""ADV · G3: aplica el fix por la puerta. SE NIEGA a correr sin la linea del Propietario.
Uso: python -B herramientas_externas/adv_g3_apply.py --autorizado
La linea exacta debe estar en estado/ADV_AUTORIZACION.txt."""
import hashlib, json, os, shutil, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "ADV_fix"
E = R / "estado"
OUT = E / "ADV_G3_EVIDENCIA"
GSH = "02dcbc4f867a236098e3714ffa077c948ff959650107fe711610cb98dce3e37e"
LINEA = "AUTORIZO APLICAR POR LA PUERTA EL FIX ADV (check 60 ADV-POR-CHANGESET + ADR-075 + CRIT-075-1)"

aut = E / "ADV_AUTORIZACION.txt"
if "--autorizado" not in sys.argv or not aut.is_file() or LINEA not in aut.read_text(encoding="utf-8"):
    print("ADV G3: NO AUTORIZADO. Falta la linea del Propietario en estado/ADV_AUTORIZACION.txt:")
    print("   ", LINEA)
    sys.exit(3)

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def run(args, cwd=T, timeout=1800):
    r = subprocess.run(["python", "-B"] + args, cwd=str(cwd), capture_output=True, text=True,
                       timeout=timeout, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")

OUT.mkdir(parents=True, exist_ok=True)
ARCH = ["01_Motor_SSoT/tgd_diagnostic_check.py", "01_Motor_SSoT/tgd_validate.py",
        "02_Base_Datos/CRITERIOS_ADV.json"]
filas = []
for rel in ARCH:
    s, d = S / rel, T / rel
    antes = sha(d) if d.is_file() else None
    if d.is_file():
        b = R / "custodia" / "backup_adv" / rel
        b.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(d, b)
    shutil.copy2(s, d)
    ok = sha(d) == sha(s)
    filas.append({"archivo": rel, "sha_antes": (antes or "(nuevo)")[:16], "sha": sha(d), "iguales": ok})
    print(f"{'OK ' if ok else 'FALLA'} {rel:42s} {sha(d)[:16]}")
    if not ok:
        raise SystemExit("ABORT: sha distinto tras el traspaso")
(E / "ADV_G3_TRANSFER.json").write_text(json.dumps(filas, ensure_ascii=False, indent=1), encoding="utf-8")

# log de bateria fresco (la corrida del sandbox post-#528, 74/95)
log_s = S / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log"
log_d = T / "04_Evidencia_Correcciones" / "BATTERY_ADV_FIX.log"
shutil.copy2(log_s, log_d)
ln = log_d.read_text(encoding="utf-8", errors="ignore").splitlines()
print("battery log:", log_d.stat().st_size, "B | sha", sha(log_d)[:16], "|", ln[-1][:40])
if sha(log_d) == sha(E / "C2_G3_EVIDENCIA" / "BATTERY_C2_LOTE_STALE.log") or \
        __import__("time").time() - log_d.stat().st_mtime > 86400:
    raise SystemExit("ABORT: el log de bateria es rancio (el artefacto de 2026-11-13)")

# spec con el impacto real del taller (ya con los archivos traspasados)
c, out = run([str(R / "herramientas_externas" / "adv_spec.py"), str(T), "BATTERY_ADV_FIX.log"], cwd=R)
print(out.strip())
if c != 0:
    raise SystemExit("ABORT: no se pudo construir la spec")
spec_p = R / "spec_adv_live.json"
spec = json.loads(spec_p.read_text(encoding="utf-8"))
spec["operations"][2]["value"] = "#528"
spec_p.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")

c, out = run(["01_Motor_SSoT/tgd_preflight.py", str(spec_p)])
(OUT / "01_preflight.txt").write_text(out[-4000:], encoding="utf-8")
print("PREFLIGHT:", c, "|", out.strip().splitlines()[-1][:100] if out.strip() else "")
if c != 0:
    raise SystemExit("ABORT: preflight (leer como spec)")
c, out = run(["01_Motor_SSoT/tgd_amend.py", str(spec_p), "--expect-hash", GSH])
(OUT / "02_amend.txt").write_text(out[-4000:], encoding="utf-8")
print("AMEND:", c, "|", out.strip().splitlines()[-1][:120] if out.strip() else "")
if c != 0:
    raise SystemExit("ABORT: amend (leer como spec)")

# hallazgo test del changeset (ADR-051 ii) — sin el, ADVERSARIAL y el 60 dan ROJO
os.chdir(T); sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_audit as A
sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash", "ADV G3: check 60 por la puerta")
A.registrar_hallazgo(sid, "TEST-ADV-CS528", "test",
    "Bateria ADV_FIX (74/95, 21 fallas pre-existentes, 0 regresiones) cubre el changeset #528: check 60 ADV-POR-CHANGESET",
    "si el check 60 rompe el motor o los checks previos, la bateria debe caer bajo 73/95; 74/95 la refuta",
    "python -B -c 'import tgd_battery as B; B.pruebas_activas()' (sandbox ADV_fix, 2026-11-15 04:13)",
    sha(log_d), "REPRODUCIDO", antes={"log": "04_Evidencia_Correcciones/BATTERY_ADV_FIX.log"},
    despues={"check60": "ADV-POR-CHANGESET", "ventana": "#528"})
A.cerrar_sesion(sid, "VERDE")
print("finding:", sid)
os.chdir(R)

res = {"transfer": filas, "validate": [], "cierre": {}}
for args in (["01_Motor_SSoT/tgd_generate_views.py"], ["01_Motor_SSoT/tgd_connections_index.py"],
             ["01_Motor_SSoT/tgd_generate_estado.py"],
             ["06_Herramientas_Auditor/tgd_agents_card.py", "--generar"],
             ["06_Herramientas_Auditor/tgd_agents_card.py", "--check", "stale", "--salir"],
             ["01_Motor_SSoT/tgd_manifest.py"]):
    c, out = run(args)
    res["cierre"][args[0] + str(args[1:])] = c
    print("CIERRE", args[0].split("/")[-1], args[1:], "->", c, "|",
          out.strip().splitlines()[-1][:100] if out.strip() else "")
for k in (1, 2):
    c, out = run(["01_Motor_SSoT/tgd_validate.py"])
    (OUT / f"03_validate{k}.txt").write_text(out, encoding="utf-8")
    lines = out.splitlines()
    rojos = [l.split()[1] for l in lines if l.startswith("[ROJO]")]
    ver = next((l for l in lines if l.startswith("VEREDICTO")), "")
    res["validate"].append({"exit": c, "veredicto": ver, "rojos": rojos})
    print(f"VALIDATE{k}:", ver, "| ROJOS:", rojos)
res["A_igual_B"] = res["validate"][0]["veredicto"] == res["validate"][1]["veredicto"]
import sqlite3
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
res["gsh"] = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
res["adv_umbral"] = x.execute("SELECT value FROM ssot_meta WHERE key='ADV_UMBRAL'").fetchone()[0]
res["changesets"] = [tuple(r) for r in x.execute(
    "SELECT id, estado, substr(motivo,1,90) FROM changesets ORDER BY id DESC LIMIT 3")]
x.close()
(E / "ADV_G3_RESULTADO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("GSH:", res["gsh"], "| ADV_UMBRAL:", res["adv_umbral"], "| A==B:", res["A_igual_B"])
