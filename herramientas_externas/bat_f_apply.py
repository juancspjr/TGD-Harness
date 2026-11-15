# -*- coding: utf-8 -*-
"""BAT-F · aplica #529 por la puerta: frescura del proof + check 61 UTC-EXPLICITO."""
import hashlib, json, os, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "BAT_fix"
E = R / "estado"
OUT = E / "BAT_F_EVIDENCIA"
OUT.mkdir(parents=True, exist_ok=True)
GSH = "d7f14009c54084dada3ef68cb342bb90f488ddb2ca0df978ae06b929e564a4e5"

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def run(args, cwd=T, timeout=1800):
    r = subprocess.run(["python", "-B"] + args, cwd=str(cwd), capture_output=True, text=True,
                       timeout=timeout, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")

# 1 · seed con el criterio nuevo
seed = {"criterios_estado": {"CRIT-075-1": ["EJECUTADO", "N1 (ADV_G1)"],
                             "CRIT-076-1": ["EJECUTADO", "F2/F3/F4 + UTC naive (BAT_F)"]},
        "nota": "ADV+BAT-F: criterios con negativa ejecutada"}
raw = json.dumps(seed, ensure_ascii=False, indent=1).encode("utf-8")
(S / "02_Base_Datos" / "CRITERIOS_ADV.json").write_bytes(raw)
print("seed:", len(raw), "B | sha", hashlib.sha256(raw).hexdigest()[:16])

# 2 · traspaso
ARCH = ["01_Motor_SSoT/tgd_diagnostic_check.py", "02_Base_Datos/CRITERIOS_ADV.json"]
for rel in ARCH:
    if (T / rel).is_file():
        b = R / "custodia" / "backup_batf" / rel
        b.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(T / rel, b)
    shutil.copy2(S / rel, T / rel)
    assert sha(T / rel) == sha(S / rel), rel
    print("traspaso OK", rel, sha(T / rel)[:16])

# 3 · log de bateria (fresco) como proof
log_src = S / "04_Evidencia_Correcciones" / "BATTERY_BAT_F.log"
log_dst = T / "04_Evidencia_Correcciones" / "BATTERY_BAT_F.log"
shutil.copy2(log_src, log_dst)
print("log:", log_dst.stat().st_size, "B | sha", sha(log_dst)[:16])

adr = ("FRESCURA DEL PROOF Y UTC EXPLICITO (enmienda de ADR-075). (1) El proof de bateria no solo se "
       "enlaza al estado por gsh: declara log_sha256 y el archivo debe existir, cotejar el sha y haberse "
       "escrito ENTRE el estado padre y el commit del changeset (mtime en [ts(padre), ts(changeset)]): un "
       "log de otra corrida es ROJO aunque el gsh sea correcto. (2) La ventana de la regla es "
       "ADV_FRESCURA_DESDE, independiente de ADV_UMBRAL, para no crear ROJO retroactivo. (3) Toda "
       "comparacion temporal del motor normaliza a UTC explicito antes de .timestamp() (check 61): el "
       "defecto medido en BAT-F v1 fue interpretar un ts UTC como hora local (4 h de desplazamiento) y lo "
       "cazo la propia positiva. (4) INTEGRIDAD: no lee llaves; solo coteja archivos, specs y relojes.")
cr = [("CRIT-076-1",
       "FRESCURA: el battery_proof declara log_sha256 y su mtime cae entre el padre y el commit; toda "
       "conversion temporal usa UTC explicito (check 61) — negativas F2/F3/F4 y naive ejecutadas",
       "check 60 (frescura) + check 61 (UTC); ver estado/BAT_F_NEGATIVAS.json y BAT_F_UTC.json")]
spec = {
    "spec_version": "1.0", "expect_hash": GSH,
    "motivo": ("F22-Q-V8.5 r3: BAT-F — frescura del proof (log_sha256 + ventana temporal) y check 61 "
               "UTC-EXPLICITO; cierra DEUDA-PROOF-FRESCURA"),
    "operations": [
        {"op": "decision_upsert", "id": "ADR-076", "domain": "proceso",
         "title": "Frescura del proof de bateria y UTC explicito en el motor",
         "estado": "accepted", "fecha": "2026-11-15", "decision_txt": adr},
        {"op": "criteria_insert", "criteria": [
            {"code": c, "decision_id": "ADR-076", "criterion": t, "severity": "bloqueante", "cotejo": co}
            for c, t, co in cr]},
        {"op": "meta_set", "key": "ADV_FRESCURA_DESDE", "value": "#529"},
        {"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
         "fuente_sha256": hashlib.sha256(raw).hexdigest()},
        {"op": "task_upsert", "tareas": [{
            "id": "F22QV85R3-BATF", "fase": "F22-Q-V8.5",
            "objetivo": "BAT-F: frescura del proof + UTC explicito (check 61)",
            "estado": "completada", "prioridad": 1, "changeset_id": 529,
            "criterio_completitud": "positiva VERDE + F2/F3/F4 ROJO + naive UTC ROJO + 59/61 con solo PATTERN",
            "evidencia": "estado/BAT_F_NEGATIVAS.json · estado/BAT_F_UTC.json"}]},
        {"op": "debt_update", "id": "DEUDA-PROOF-FRESCURA", "estado": "cerrada",
         "nota": (" — CERRADA 2026-11-15 por ADR-076/checks 60-61: log_sha256 + ventana temporal UTC y "
                  "prohibicion de conversiones naive")},
    ],
    "contract_sync": True,
    "battery_proof": {"bateria": "BAT_F", "log": "BATTERY_BAT_F.log", "gsh": GSH,
                      "log_sha256": sha(log_dst)},
}
os.chdir(T); sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_preflight as PF
import tgd_common as C
conn = C.connect(readonly=True)
a = PF._analisis_de_impacto(conn, spec); conn.close()
os.chdir(R)
spec["impacto"] = {"nodos": sorted(set(a.get("requeridos", []))),
                   "no_visibles": sorted(set(a.get("no_visibles_requeridos", []))),
                   "nodos_transitivos": sorted(set(a.get("nodos_transitivos", [])))}
sp = R / "spec_batf_live.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec:", sp.stat().st_size, "B | impacto", len(spec["impacto"]["nodos"]))

c, out = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)])
(OUT / "01_preflight.txt").write_text(out[-3000:], encoding="utf-8")
print("PREFLIGHT:", c, "|", out.strip().splitlines()[-1][:90] if out.strip() else "")
if c != 0:
    print(out[-900:]); raise SystemExit(1)
c, out = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", GSH])
(OUT / "02_amend.txt").write_text(out[-3000:], encoding="utf-8")
print("AMEND:", c, "|", out.strip().splitlines()[-1][:120] if out.strip() else "")
if c != 0:
    print(out[-900:]); raise SystemExit(1)

os.chdir(T); sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_audit as A
sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash", "BAT-F: frescura + UTC")
A.registrar_hallazgo(sid, "TEST-BAT-F-CS529", "test",
    "Bateria BAT_F (74/95) y negativas F2/F3/F4 + UTC cubren el changeset #529",
    "si la frescura o el check UTC rompen el motor, la bateria debe caer bajo 74/95",
    "python -B herramientas_externas/bat_f_run.py + bat_f_utc.py",
    sha(log_dst), "REPRODUCIDO", antes={"log": "04_Evidencia_Correcciones/BATTERY_BAT_F.log"},
    despues={"checks": "60 frescura + 61 UTC"})
A.cerrar_sesion(sid, "VERDE")
os.chdir(R)
print("finding:", sid)

res = {"validate": [], "cierre": {}}
for args in (["01_Motor_SSoT/tgd_generate_views.py"], ["01_Motor_SSoT/tgd_connections_index.py"],
             ["01_Motor_SSoT/tgd_generate_estado.py"],
             ["06_Herramientas_Auditor/tgd_agents_card.py", "--generar"],
             ["06_Herramientas_Auditor/tgd_agents_card.py", "--check", "stale", "--salir"],
             ["01_Motor_SSoT/tgd_manifest.py"]):
    c, out = run(args)
    res["cierre"][args[0] + str(args[1:])] = c
    print("CIERRE", args[0].split("/")[-1], "->", c, "|", out.strip().splitlines()[-1][:90] if out.strip() else "")
for k in (1, 2):
    c, out = run(["01_Motor_SSoT/tgd_validate.py"])
    (OUT / f"03_validate{k}.txt").write_text(out, encoding="utf-8")
    ls = out.splitlines()
    rojos = [l.split()[1] for l in ls if l.startswith("[ROJO]")]
    ver = next((l for l in ls if l.startswith("VEREDICTO")), "")
    res["validate"].append({"exit": c, "veredicto": ver, "rojos": rojos})
    print(f"VALIDATE{k}:", ver, "| ROJOS:", rojos)
res["A_igual_B"] = res["validate"][0]["veredicto"] == res["validate"][1]["veredicto"]
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
res["gsh"] = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
res["frescura_desde"] = x.execute("SELECT value FROM ssot_meta WHERE key='ADV_FRESCURA_DESDE'").fetchone()[0]
res["deuda"] = x.execute("SELECT estado FROM debts WHERE id='DEUDA-PROOF-FRESCURA'").fetchone()[0]
x.close()
(E / "BAT_F_RESULTADO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("GSH:", res["gsh"], "| FRESCURA_DESDE:", res["frescura_desde"], "| deuda:", res["deuda"], "| A==B:", res["A_igual_B"])
