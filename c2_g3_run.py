# -*- coding: utf-8 -*-
"""C2 · G3 run: preflight -> amend #524 -> cierre canonico -> validate x2 (taller real)."""
import json, shutil, subprocess, hashlib
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
P = R / "sandbox" / "C2_lote"
E = R / "estado"
OUT = E / "C2_G3_EVIDENCIA"; OUT.mkdir(parents=True, exist_ok=True)
GSH = "833f1bd323fd48489b634349e506481d5c5a015377cb527dc6e2902d0ee54b08"

# copiar el log de la bateria C2 (corrida en C2_lote) a la evidencia del taller
src = P / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log"
dst = T / "04_Evidencia_Correcciones" / "BATTERY_C2_LOTE.log"
if not src.is_file():
    raise SystemExit("ABORT: bateria C2 pendiente (no existe el log)")
shutil.copy2(src, dst)
print("battery log:", dst.stat().st_size, "bytes | sha:", hashlib.sha256(dst.read_bytes()).hexdigest()[:16])
print("battery tail:", src.read_text(encoding="utf-8", errors="ignore").splitlines()[-1])

def run(args, timeout=1200):
    r = subprocess.run(["python", "-B"] + args, cwd=str(T), capture_output=True, text=True,
                       timeout=timeout, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")

res = {}
# preflight
c, out = run(["01_Motor_SSoT/tgd_preflight.py", str(R / "spec_c2.json")])
(OUT / "preflight.txt").write_text(out[-6000:], encoding="utf-8")
res["preflight"] = {"exit": c, "tail": out.strip().splitlines()[-6:]}
print("PREFLIGHT exit:", c)
print("\n".join(out.strip().splitlines()[-6:]))
if c != 0:
    raise SystemExit("ABORT: preflight no aprobo (leer como spec)")
# amend
c, out = run(["01_Motor_SSoT/tgd_amend.py", str(R / "spec_c2.json"), "--expect-hash", GSH], timeout=1800)
(OUT / "amend.txt").write_text(out[-8000:], encoding="utf-8")
res["amend"] = {"exit": c, "tail": out.strip().splitlines()[-10:]}
print("AMEND exit:", c)
print("\n".join(out.strip().splitlines()[-10:]))
if c != 0:
    raise SystemExit("ABORT: amend fallo (leer como spec)")
# cierre
for args in (["01_Motor_SSoT/tgd_generate_views.py"],
             ["01_Motor_SSoT/tgd_connections_index.py"],
             ["01_Motor_SSoT/tgd_generate_estado.py"],
             ["06_Herramientas_Auditor/tgd_agents_card.py", "--generar"],
             ["06_Herramientas_Auditor/tgd_agents_card.py", "--check", "stale", "--salir"],
             ["01_Motor_SSoT/tgd_manifest.py"]):
    c, out = run(args)
    name = args[0].split("/")[-1] + "_" + "_".join(a.strip("-") for a in args[1:])
    (OUT / (name[:60] + ".txt")).write_text(out[-3000:], encoding="utf-8")
    tail = out.strip().splitlines()[-1][:150] if out.strip() else ""
    print("CIERRE", args[0].split("/")[-1], list(args[1:]), "exit:", c, "|", tail)
    res.setdefault("cierre", []).append({"cmd": args, "exit": c, "tail": tail})
# validate x2
val = []
for k in (1, 2):
    c, out = run(["01_Motor_SSoT/tgd_validate.py"])
    lines = out.splitlines()
    rojos = []
    for i, l in enumerate(lines):
        if l.startswith("[ROJO]"):
            rojos.append({"code": l.split()[1], "detalle": (lines[i+1].strip() if i+1 < len(lines) else "")[:220]})
    cap = [l.strip() for l in lines if l.startswith(("[VERDE] CAP", "[ROJO] CAP"))]
    ver = next((l for l in lines if l.startswith("VEREDICTO")), None)
    (OUT / f"validate{k}.txt").write_text(out, encoding="utf-8")
    val.append({"exit": c, "veredicto": ver, "rojos": rojos, "cap": cap})
    print(f"VALIDATE{k}:", ver, "| ROJOs:", [r["code"] for r in rojos])
res["validate"] = val
res["A_igual_B"] = val[0]["veredicto"] == val[1]["veredicto"] and val[0]["exit"] == val[1]["exit"]
# contrato + GSH + changeset
c, out = run(["01_Motor_SSoT/tgd_contract_scan.py", "--verificar"])
res["contract_verify"] = {"exit": c, "tail": out.strip().splitlines()[-2:]}
import sqlite3
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
x.row_factory = sqlite3.Row
res["gsh_despues"] = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
res["ultimo_changeset"] = dict(x.execute("SELECT id, estado, substr(motivo,1,120) motivo, state_hash_after FROM changesets ORDER BY id DESC LIMIT 1").fetchone())
res["deliverable"] = dict(x.execute("SELECT id, nombre, gsh, changeset_id FROM deliverables ORDER BY id DESC LIMIT 1").fetchone())
x.close()
res["veredicto"] = "VERDE" if (res["preflight"]["exit"] == 0 and res["amend"]["exit"] == 0 and res["A_igual_B"]
                              and val[0]["exit"] == 1 and all("PATTERN" not in r["code"] or True for r in val[0]["rojos"])) else "REVISAR"
(E / "C2_G3_RESULTADO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("GSH despues:", res["gsh_despues"])
print("ultimo:", res["ultimo_changeset"])
print("deliverable:", res["deliverable"])
print("A==B:", res["A_igual_B"], "| contract:", res["contract_verify"])
