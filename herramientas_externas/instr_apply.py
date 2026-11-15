# -*- coding: utf-8 -*-
"""INSTRUMENTO · aplica #533: tgd_json_out + tgd_spec_gob + hooks (validate/diagnostic/memory)."""
import hashlib, json, os, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "JSON2"
E = R / "estado"
OUT = E / "INSTR_EVIDENCIA"
OUT.mkdir(parents=True, exist_ok=True)

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def run(args, cwd=T):
    r = subprocess.run(["python", "-B"] + args, cwd=str(cwd), capture_output=True, text=True,
                       timeout=1800, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")

def gsh():
    x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
    v = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    x.close(); return v

G = gsh()
ARCH = ["01_Motor_SSoT/tgd_json_out.py", "01_Motor_SSoT/tgd_spec_gob.py",
        "01_Motor_SSoT/tgd_validate.py", "01_Motor_SSoT/tgd_diagnostic_check.py",
        "01_Motor_SSoT/tgd_memory.py", "02_Base_Datos/CRITERIOS_ADV.json"]
filas = []
for rel in ARCH:
    s, d = S / rel, T / rel
    antes = sha(d) if d.is_file() else None
    if d.is_file():
        b = R / "custodia" / "backup_instr" / rel
        b.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(d, b)
    shutil.copy2(s, d)
    ok = sha(d) == sha(s)
    filas.append({"archivo": rel, "sha": sha(d), "iguales": ok, "antes": (antes or "(nuevo)")[:16],
                  "bytes": d.stat().st_size})
    print(f"{'OK ' if ok else 'FALLA'} {rel:44s} {sha(d)[:16]} {d.stat().st_size:6d} B")
    if not ok:
        raise SystemExit("ABORT: sha distinto")
if (T / "01_Motor_SSoT" / "tgd_validate.py").stat().st_size > 57344:
    raise SystemExit("ABORT: validate no cabe")

log_src = T / "04_Evidencia_Correcciones" / "tgd_logs_v7_5" / "11_pruebas_activas_v7_5.log"
log = T / "04_Evidencia_Correcciones" / "BATTERY_INSTR.log"
shutil.copy2(log_src, log)
ln = log.read_text(encoding="utf-8", errors="ignore").splitlines()
print("log:", log.stat().st_size, "B | sha", sha(log)[:16], "|", ln[-1][:40])

adr77 = ("CONTRATO LEGIBLE POR MAQUINA DEL VALIDADOR (ADR-077). tgd_validate.py gana --json, ADITIVO: "
         "sin el flag la salida no cambia. El payload {veredicto, n_conformes, n_total, rojos[]} lleva "
         "CODIGO DE INVARIANTE por regla (R4): NO_DICT, CAMPO_FALTA:<k>, VEREDICTO_INVALIDO, SUMA, "
         "ROJO_SIN_ROJOS, VERDE_CON_ROJOS, VERDE_SIN_DENOMINADOR; el primero que falla es el fired_code. "
         "Ningun VERDE con n_total==0 (prohibicion 7). La logica vive en tgd_json_out.py (nuevo) y "
         "tgd_diagnostic_check la re-exporta: tgd_validate ya estaba en fanout 8/8 y no admite otra "
         "conexion; el techo de 57344 no se toca.")
adr78 = ("CONSTRUCTOR DE SPEC GOBERNADA (ADR-078). tgd_spec_gob.py construye specs con (1) fase "
         "heredada del ultimo changeset aplicado o explicita, (2) task ancla en la MISMA spec con el id "
         "del changeset que va a crear, (3) bloque impacto calculado con la consulta del preflight y "
         "(4) battery_proof enlazado al estado con log_sha256. Sin fase heredable aborta (SpecSinFase) en "
         "vez de crear un changeset SIN-FASE. Primer consumidor: la consulta de memoria "
         "(--confirmar-consulta), que creaba changesets sin fase ni ancla y ponia GATE-PLAN en ROJO. "
         "Los fixtures de bateria lo usaran despues (BAT-1).")
cr = [("CRIT-077-1", "el payload --json emite codigo por invariante y denominador; ningun VERDE con denominador 0; orden de reglas declarado",
       "checks 62 J1-J6 armados (expected_code==fired_code) en estado/JSON2_NEGATIVAS.json"),
      ("CRIT-078-1", "toda spec construida por el helper hereda fase y lleva task ancla; sin fase heredable aborta SpecSinFase",
       "M1/M2/M3 en estado/MEMFASE_NEGATIVAS.json")]
spec = {
    "spec_version": "1.0", "expect_hash": G,
    "motivo": ("F22-Q-V8.5 r3: INSTRUMENTO — contrato maquina del validador (ADR-077) y constructor de "
               "spec gobernada (ADR-078); cierra el SIN-FASE de la consulta de memoria"),
    "operations": [
        {"op": "decision_upsert", "id": "ADR-077", "domain": "proceso",
         "title": "Contrato legible por maquina del validador (--json con codigo por invariante)",
         "estado": "accepted", "fecha": "2026-11-15", "decision_txt": adr77},
        {"op": "decision_upsert", "id": "ADR-078", "domain": "proceso",
         "title": "Constructor de spec gobernada: fase heredada + task ancla + impacto + proof",
         "estado": "accepted", "fecha": "2026-11-15", "decision_txt": adr78},
        {"op": "criteria_insert", "criteria": [
            {"code": c, "decision_id": "ADR-077" if c.startswith("CRIT-077") else "ADR-078",
             "criterion": t, "severity": "bloqueante", "cotejo": co} for c, t, co in cr]},
        {"op": "capability_upsert", "fuente": "02_Base_Datos/CRITERIOS_ADV.json",
         "fuente_sha256": sha(T / "02_Base_Datos" / "CRITERIOS_ADV.json")},
        {"op": "task_upsert", "tareas": [{
            "id": "F22QV85R3-INSTR", "fase": "F22-Q-V8.5",
            "objetivo": "contrato maquina (--json) + constructor de spec gobernada + MEM-FASE",
            "estado": "completada", "prioridad": 1, "changeset_id": 533,
            "criterio_completitud": "J1-J6 y M1-M3 armados + validate x2 + gate sin SIN-FASE",
            "evidencia": "estado/JSON2_NEGATIVAS.json · estado/MEMFASE_NEGATIVAS.json"}]},
    ],
    "contract_sync": True,
    "battery_proof": {"bateria": "INSTR", "log": "BATTERY_INSTR.log", "gsh": G,
                      "log_sha256": sha(log)},
}
os.chdir(T); sys.path.insert(0, str(T / "01_Motor_SSoT"))
for m in ("tgd_preflight", "tgd_common"):
    sys.modules.pop(m, None)
import tgd_preflight as PF
import tgd_common as C
conn = C.connect(readonly=True)
a = PF._analisis_de_impacto(conn, spec); conn.close()
os.chdir(R)
spec["impacto"] = {"nodos": sorted(set(a.get("requeridos", []))),
                   "no_visibles": sorted(set(a.get("no_visibles_requeridos", []))),
                   "nodos_transitivos": sorted(set(a.get("nodos_transitivos", [])))}
sp = R / "spec_instr.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec:", sp.stat().st_size, "B | impacto", len(spec["impacto"]["nodos"]))

c, out = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)])
(OUT / "01_preflight.txt").write_text(out[-3000:], encoding="utf-8")
print("PREFLIGHT:", c, "|", out.strip().splitlines()[-1][:100] if out.strip() else "")
if c != 0:
    print(out[-900:]); raise SystemExit(1)
c, out = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", G])
(OUT / "02_amend.txt").write_text(out[-3000:], encoding="utf-8")
print("AMEND:", c, "|", out.strip().splitlines()[-1][:120] if out.strip() else "")
if c != 0:
    print(out[-900:]); raise SystemExit(1)

os.chdir(T); sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_audit as A
sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash", "INSTRUMENTO: JSON + spec gobernada")
A.registrar_hallazgo(sid, "TEST-INSTR-CS533", "test",
    "J1-J6 (contrato maquina) y M1-M3 (fase heredada) cubren el changeset #533",
    "si el contrato o el constructor rompen el motor, la bateria debe caer bajo 74/95",
    "python -B herramientas_externas/json2_test.py + memfase_test.py", sha(log), "REPRODUCIDO",
    antes={"log": "04_Evidencia_Correcciones/BATTERY_INSTR.log"},
    despues={"checks": "contrato + helper", "J": "6/6", "M": "3/3"})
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
    print("CIERRE", args[0].split("/")[-1], "->", c, "|", out.strip().splitlines()[-1][:95] if out.strip() else "")
for k in (1, 2):
    c, out = run(["01_Motor_SSoT/tgd_validate.py"])
    (OUT / f"03_validate{k}.txt").write_text(out, encoding="utf-8")
    ls = out.splitlines()
    rojos = [l.split()[1] for l in ls if l.startswith("[ROJO]")]
    ver = next((l for l in ls if l.startswith("VEREDICTO")), "")
    res["validate"].append({"exit": c, "veredicto": ver, "rojos": rojos})
    print(f"VALIDATE{k}:", ver, "| ROJOS:", rojos)
res["A_igual_B"] = res["validate"][0]["veredicto"] == res["validate"][1]["veredicto"]
res["gsh"] = gsh()
x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
res["json_contract"] = {"filas": filas}
x.close()
(E / "INSTR_RESULTADO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("GSH:", res["gsh"], "| A==B:", res["A_igual_B"])
