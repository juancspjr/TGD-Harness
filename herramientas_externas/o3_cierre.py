# -*- coding: utf-8 -*-
"""O3 · cierre canonico + re-publicacion + validate x2 + bateria x2 con NEW-02 VERDE."""
import hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
MAN = T / "02_Base_Datos" / "STATE_MANIFEST.json"
LOG = T / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log"


def run(args, timeout=3600):
    r = subprocess.run([sys.executable, "-B"] + args, cwd=str(T), capture_output=True,
                       text=True, encoding="utf-8", errors="replace", timeout=timeout)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest() if Path(p).is_file() else None


def validar():
    c, o = run(["01_Motor_SSoT/tgd_validate.py", "--json", "--sin-diario"])
    d = None
    for line in reversed(o.splitlines()):
        if line.strip().startswith("{"):
            try:
                d = json.loads(line)
                break
            except Exception:
                pass
    return {"exit": c, "veredicto": (d or {}).get("veredicto"),
            "n_conformes": (d or {}).get("n_conformes"),
            "n_total": (d or {}).get("n_total"),
            "rojos": [r.get("code") for r in (d or {}).get("rojos", [])]}


def verificar_manifest():
    c, o = run(["01_Motor_SSoT/tgd_manifest.py", "--verificar"])
    return {"exit": c, "verde": c == 0, "linea": o.strip().splitlines()[-1][:160] if o.strip() else ""}


def bateria(nombre):
    r = subprocess.run([sys.executable, "-B", "-c",
                        "import sys; sys.path.insert(0,'01_Motor_SSoT'); import tgd_battery as B; B.pruebas_activas()"],
                       cwd=str(T), capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=3600)
    shutil.copy2(LOG, E / f"BATTERY_{nombre}.log")
    txt = LOG.read_text(encoding="utf-8", errors="ignore")
    fallas = re.findall(r"^\[FALLA\] (P\d+(?:\.\d+)?)", txt, re.M)
    m = re.search(r"BATERÍA: (\d+)/(\d+) conformes", txt)
    return {"exit": r.returncode, "conformes": int(m.group(1)) if m else None,
            "total": int(m.group(2)) if m else None, "fallas": sorted(set(fallas)),
            "n_fallas": len(set(fallas)), "sha": sha(E / f"BATTERY_{nombre}.log")}


fase = sys.argv[1] if len(sys.argv) > 1 else "A"
res_p = E / "O3_RESULTADO.json"
res = json.loads(res_p.read_text(encoding="utf-8")) if res_p.is_file() else {}

if fase == "A":
    pasos = []
    for cmd in (["01_Motor_SSoT/tgd_generate_views.py"],
                ["01_Motor_SSoT/tgd_connections_index.py"],
                ["01_Motor_SSoT/tgd_generate_estado.py"],
                ["06_Herramientas_Auditor/tgd_agents_card.py", "--generar"],
                ["06_Herramientas_Auditor/tgd_agents_card.py", "--check", "stale", "--salir"],
                ["01_Motor_SSoT/tgd_manifest.py", "--publicar"]):
        c, o = run(cmd)
        pasos.append({"cmd": " ".join(cmd), "exit": c,
                      "tail": o.strip().splitlines()[-1][:120] if o.strip() else ""})
        if c != 0:
            res["pasos"] = pasos
            res_p.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
            print(json.dumps(res, ensure_ascii=False, indent=1)); raise SystemExit(1)
    res["pasos"] = pasos
    res["manifest_sha"] = sha(MAN)
    res["validate1"] = validar()
    res["validate2"] = validar()
    res["verificar1"] = verificar_manifest()
elif fase in ("B", "C"):
    n = "RUN2" if fase == "B" else "RUN3"
    res[n] = bateria(n)
    res[n]["manifest_sha_antes"] = sha(MAN)
    res[n]["verificar"] = verificar_manifest()
    res[n]["manifest_sha_despues"] = sha(MAN)
    res[n]["validate"] = validar()
res_p.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
