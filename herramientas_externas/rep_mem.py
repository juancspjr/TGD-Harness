# -*- coding: utf-8 -*-
"""REPARACION · el op de telemetria de memoria creo #530/#531 sin fase ni ancla (GATE-PLAN).
Se anclan por la puerta + deuda del defecto. No es el lote BAT: es dano propio del instrumento R1."""
import hashlib, json, os, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
OUT = E / "REP_MEM_EVIDENCIA"
OUT.mkdir(parents=True, exist_ok=True)

def run(args, cwd=T):
    r = subprocess.run(["python", "-B"] + args, cwd=str(cwd), capture_output=True, text=True,
                       timeout=1800, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")

def gsh():
    x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
    v = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    x.close(); return v

# 1 · hallazgos de la fase SIN-FASE (diario)
os.chdir(T); sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_audit as A
_sha_mem = hashlib.sha256((E / "BAT_JSON_R1_MEMORY.json").read_bytes()).hexdigest()
sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash", "REP: anclar telemetria de memoria")
A.registrar_hallazgo(sid, "PARTE0-SIN-FASE", "hallazgo",
    "Parte 0 · SIN-FASE: no hubo plan de obra — #530 y #531 los crea el op de telemetria de memoria (ADR-019), no una spec",
    "un changeset sin fase rastreable rompe GATE-PLAN; se declara en vez de disimularlo",
    "python -B 01_Motor_SSoT/tgd_memory.py --pre <spec> --confirmar-consulta", _sha_mem,
    "REPRODUCIDO", despues={"deuda": "DEUDA-MEM-TELEMETRIA"})
A.registrar_hallazgo(sid, "T11-SIN-FASE", "hallazgo",
    "T.11 · SIN-FASE: lo que no medi — el op de memoria no declara fase ni task ancla; que cambiaria: que tome la fase de la sesion",
    "si el op no puede declarar fase, la ley debe excluirlo o el op debe crearla",
    "medicion: changesets #530/#531 con motivo Fase 8 y fase SIN-FASE", _sha_mem,
    "REPRODUCIDO")
A.cerrar_sesion(sid, "VERDE")
os.chdir(R)
print("hallazgos Parte0/T.11 registrados")

G = gsh()
spec = {
    "spec_version": "1.0", "expect_hash": G,
    "motivo": ("F22-Q-V8.5 r3: reparacion — ancla de los changesets de telemetria #530/#531 (GATE-PLAN) "
               "y deuda del op de memoria"),
    "operations": [
        {"op": "task_upsert", "tareas": [
            {"id": "MEM-TELEMETRIA-530", "fase": "SIN-FASE",
             "objetivo": "telemetria de consulta de memoria (ADR-019): changeset creado por tgd_memory --confirmar-consulta",
             "estado": "completada", "prioridad": 3, "changeset_id": 530,
             "criterio_completitud": "consulta registrada en system_pattern_usage",
             "evidencia": "system_pattern_usage"},
            {"id": "MEM-TELEMETRIA-531", "fase": "SIN-FASE",
             "objetivo": "telemetria de consulta de memoria (ADR-019): changeset creado por tgd_memory --confirmar-consulta",
             "estado": "completada", "prioridad": 3, "changeset_id": 531,
             "criterio_completitud": "consulta registrada en system_pattern_usage",
             "evidencia": "system_pattern_usage"},
            {"id": "F22QV85R3-REP-MEM", "fase": "F22-Q-V8.5",
             "objetivo": "anclar #530/#531 y registrar la deuda del op de telemetria",
             "estado": "completada", "prioridad": 1, "changeset_id": 532,
             "criterio_completitud": "GATE-PLAN VERDE y validate 60/61 (solo PATTERN)",
             "evidencia": "estado/REP_MEM_RESULTADO.json"}]},
        {"op": "debt_insert", "debts": [{
            "id": "DEUDA-MEM-TELEMETRIA",
            "hallazgo": ("tgd_memory --confirmar-consulta crea un changeset por consulta con motivo 'Fase 8 · "
                         "telemetria...' — sin fase rastreable (cae en SIN-FASE), sin task ancla y sin spec; "
                         "GATE-PLAN lo caza como eslabon sin cierre (medido: #530 y #531)"),
            "categoria": "ley_motor",
            "motivo": ("Cierre: que el op (a) herede la fase del changeset/sesion en curso, (b) cree su propia task "
                       "ancla, o (c) registre la consulta sin crear changeset. Mientras: cada consulta confirmada "
                       "exige ancla manual (este changeset)."),
            "fecha": "2026-11-15", "plazo": "proximo uso de --confirmar-consulta",
            "estado": "declarada"}]},
    ],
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
sp = R / "spec_rep_mem.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("spec:", sp.stat().st_size, "B | GSH", G[:16], "| impacto", len(spec["impacto"]["nodos"]))

c, out = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)])
(OUT / "01_preflight.txt").write_text(out[-3000:], encoding="utf-8")
print("PREFLIGHT:", c, "|", out.strip().splitlines()[-1][:90] if out.strip() else "")
if c != 0:
    print(out[-800:]); raise SystemExit(1)
c, out = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", G])
(OUT / "02_amend.txt").write_text(out[-3000:], encoding="utf-8")
print("AMEND:", c, "|", out.strip().splitlines()[-1][:120] if out.strip() else "")
if c != 0:
    print(out[-800:]); raise SystemExit(1)

res = {"validate": []}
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
(E / "REP_MEM_RESULTADO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("GSH:", res["gsh"], "| A==B:", res["A_igual_B"])
