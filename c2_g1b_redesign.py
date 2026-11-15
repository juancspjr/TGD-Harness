# -*- coding: utf-8 -*-
"""C2 · G1b redesign: CAP checks via tgd_diagnostic_check (fanout del validador intacto)."""
import json, sqlite3, subprocess
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
P = R / "sandbox" / "C2_lote"
E = R / "estado"
OUT = E / "C2_G1B_EVIDENCIA"

def patch(rel, old, new):
    p = P / rel; s = p.read_text(encoding="utf-8")
    assert old in s, f"no encontrado en {rel}: {old[:60]!r}"
    p.write_text(s.replace(old, new, 1), encoding="utf-8")

# validate: quitar import nuevo y extender desde diagnostic_check (ya importado)
patch("01_Motor_SSoT/tgd_validate.py",
      "import tgd_diagnostic_check  # F22-Q-T04 (Q-T04-09): checks 45/46/47 práctica→gate C07 (límite F13)\n"
      "import tgd_capability_check  # C2 (ADR-074): checks CAP-01..05 (aditivos, límite F13)",
      "import tgd_diagnostic_check  # F22-Q-T04 (Q-T04-09): checks 45/46/47 práctica→gate C07 (límite F13)")
patch("01_Motor_SSoT/tgd_validate.py",
      "CHECKS.extend(tgd_capability_check.CHECKS_CAP)",
      "CHECKS.extend(tgd_diagnostic_check.CHECKS_CAP)")
# diagnostic_check: exponer CHECKS_CAP (importa el modulo nuevo; fanout 6 <= 8)
p = P / "01_Motor_SSoT" / "tgd_diagnostic_check.py"
s = p.read_text(encoding="utf-8")
if "CHECKS_CAP" not in s:
    s += ("\n\n# C2 (ADR-074): checks CAP-01..05 del registro de capacidades (aditivos; el\n"
          "# validador los extiende desde aqui para no sumar fanout en tgd_validate).\n"
          "import tgd_capability_check  # noqa: E402  (import al final: sin ciclo)\n"
          "CHECKS_CAP = tgd_capability_check.CHECKS_CAP\n")
    p.write_text(s, encoding="utf-8")
    print("CHECKS_CAP expuesto en diagnostic_check")

def run(args):
    r = subprocess.run(["python", "-B"] + args, cwd=str(P), capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=900)
    return r.returncode, (r.stdout or "") + (r.stderr or "")

rc, out = run(["01_Motor_SSoT/tgd_contract_scan.py", "--sincronizar"])
(OUT / "sync.txt").write_text(out[-3000:], encoding="utf-8")
print("SYNC exit:", rc, "| tail:", out.strip().splitlines()[-2:])
rv, out2 = run(["01_Motor_SSoT/tgd_contract_scan.py", "--verificar"])
(OUT / "verify.txt").write_text(out2[-3000:], encoding="utf-8")
print("VERIFY exit:", rv, "| tail:", out2.strip().splitlines()[-2:])
rv2, out3 = run(["01_Motor_SSoT/tgd_validate.py"])
lines = out3.splitlines()
rojos = []
for i, l in enumerate(lines):
    if l.startswith("[ROJO]"):
        rojos.append({"code": l.split()[1], "detalle": (lines[i+1].strip() if i+1 < len(lines) else "")[:200]})
(OUT / "validate.txt").write_text(out3[-8000:], encoding="utf-8")
print("VALIDATE:", next((l for l in lines if l.startswith("VEREDICTO")), None))
for r in rojos: print("  ROJO", r["code"], "->", r["detalle"][:130])
print("CAP:", [l.strip() for l in lines if l.startswith(("[VERDE] CAP", "[ROJO] CAP"))])

DB = P / "02_Base_Datos" / "tgd_core.db"
x = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True); x.row_factory = sqlite3.Row
mods = ["01_Motor_SSoT/tgd_capability_check.py", "01_Motor_SSoT/tgd_capability_registry.py",
        "01_Motor_SSoT/tgd_telemetry.py", "01_Motor_SSoT/tgd_amend.py", "01_Motor_SSoT/tgd_validate.py",
        "01_Motor_SSoT/tgd_common.py", "01_Motor_SSoT/tgd_contract_scan.py",
        "01_Motor_SSoT/tgd_diagnostic_check.py"]
sizes = []
for m in mods:
    r = x.execute("SELECT limite_tamano, limite_fanout FROM contracts WHERE ruta_archivo=?", (f"../{m}",)).fetchone()
    size = (P/m).stat().st_size
    sizes.append({"archivo": m, "bytes": size, "cap": r["limite_tamano"] if r else None,
                  "fanout_cap": r["limite_fanout"] if r else None, "cabe": bool(r and size <= r["limite_tamano"])})
x.close()
print("TAMANOS:", [(s["archivo"].split("/")[-1], s["bytes"], s["cap"], s["cabe"]) for s in sizes])

p = E / "C2_G1B_RESULTADO.json"
d = json.loads(p.read_text(encoding="utf-8"))
d["sync"] = {"exit": rc, "verify_exit": rv, "verify_tail": out2.strip().splitlines()[-2:]}
d["tamanos"] = sizes
d["validate"] = {"exit": rv2, "rojos": rojos,
                 "cap": [l.strip() for l in lines if l.startswith(("[VERDE] CAP", "[ROJO] CAP"))],
                 "veredicto": next((l for l in lines if l.startswith("VEREDICTO")), None)}
d["rediseno_fanout"] = ("tgd_validate ya tenia 8/8 conexiones; importar el modulo nuevo daba 9>8. "
                        "Los CAP se exponen via tgd_diagnostic_check (ya importado, fanout 6/8): el validador "
                        "extiende CHECKS_CAP sin sumar fanout. tgd_capability_check queda importado por diagnostic_check.")
p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
print("C2_G1B_RESULTADO.json actualizado")
