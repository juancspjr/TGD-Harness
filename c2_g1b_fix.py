# -*- coding: utf-8 -*-
"""C2 · G1b fix: cabecera de conexiones en los modulos nuevos + sync/verify/validate."""
import json, sqlite3, subprocess
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
P = R / "sandbox" / "C2_lote"
E = R / "estado"
OUT = E / "C2_G1B_EVIDENCIA"

for f, hdr in (
    (P / "01_Motor_SSoT" / "tgd_capability_check.py",
     "# Cabecera de conexiones: sqlite3 -> 02_Base_Datos/tgd_core.db (SOLO lectura; checks del registro)"),
    (P / "01_Motor_SSoT" / "tgd_capability_registry.py",
     "# Cabecera de conexiones: sqlite3 -> 02_Base_Datos/tgd_core.db (DDL v12 y seed por la puerta)"),
):
    s = f.read_text(encoding="utf-8")
    if hdr not in s:
        lines = s.splitlines()
        # insertar tras la linea de coding (linea 1)
        lines.insert(1, hdr)
        f.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("cabecera añadida:", f.name)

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
        rojos.append({"code": l.split()[1], "detalle": (lines[i+1].strip() if i+1 < len(lines) else "")[:160]})
(OUT / "validate.txt").write_text(out3[-6000:], encoding="utf-8")
print("VALIDATE:", next((l for l in lines if l.startswith("VEREDICTO")), None))
for r in rojos: print("  ROJO", r["code"], "->", r["detalle"][:120])
print("CAP:", [l.strip() for l in lines if l.startswith(("[VERDE] CAP", "[ROJO] CAP"))])

# tamanos vs contrato tras sync
DB = P / "02_Base_Datos" / "tgd_core.db"
x = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True); x.row_factory = sqlite3.Row
mods = ["01_Motor_SSoT/tgd_capability_check.py", "01_Motor_SSoT/tgd_capability_registry.py",
        "01_Motor_SSoT/tgd_telemetry.py", "01_Motor_SSoT/tgd_amend.py", "01_Motor_SSoT/tgd_validate.py",
        "01_Motor_SSoT/tgd_common.py", "01_Motor_SSoT/tgd_contract_scan.py"]
sizes = []
for m in mods:
    r = x.execute("SELECT limite_tamano FROM contracts WHERE ruta_archivo=?", (f"../{m}",)).fetchone()
    size = (P/m).stat().st_size
    sizes.append({"archivo": m, "bytes": size, "cap": r["limite_tamano"] if r else None,
                  "cabe": bool(r and size <= r["limite_tamano"])})
x.close()
print("TAMANOS:", [(s["archivo"].split("/")[-1], s["bytes"], s["cap"], s["cabe"]) for s in sizes])

# actualizar resultado
p = E / "C2_G1B_RESULTADO.json"
d = json.loads(p.read_text(encoding="utf-8"))
d["sync"] = {"exit": rc, "verify_exit": rv, "verify_tail": out2.strip().splitlines()[-2:]}
d["tamanos"] = sizes
d["validate"] = {"exit": rv2, "rojos": rojos,
                 "cap": [l.strip() for l in lines if l.startswith(("[VERDE] CAP", "[ROJO] CAP"))],
                 "veredicto": next((l for l in lines if l.startswith("VEREDICTO")), None)}
p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
print("C2_G1B_RESULTADO.json actualizado")
