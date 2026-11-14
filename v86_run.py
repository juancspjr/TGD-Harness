# -*- coding: utf-8 -*-
"""V86 · runner de aplicacion del lote (sandbox o taller segun --target).
Pasos: GSH pre-check -> traspaso byte-a-byte de los 9 -> impacto (funcion del
preflight) -> battery_proof -> spec unica -> preflight -> amend --expect-hash ->
hallazgo TEST -> journal -> cierre -> validate x2.
NO lee ni imprime la llave. Uso: python -B v86_run.py --target <dir> [--execute]
"""
import argparse, hashlib, json, shutil, sqlite3, subprocess, sys
from pathlib import Path

ROOT = Path(r"C:\Users\juancarlos\TGD")
SRC = ROOT / "sandbox" / "P11"
GSH_ESPERADO = "c5e8ed8dfe1b3f5328cc1af6e8e6e40c5d477a2e8f53b811267e462d7789d112"
LOG_BATERIA = "BATTERY_V86_LOTE.log"
ARCHIVOS = [
 "01_Motor_SSoT/tgd_contract_scan.py", "01_Motor_SSoT/tgd_validate.py",
 "01_Motor_SSoT/tgd_pattern_arbiter.py",
 "06_Herramientas_Auditor/tgd_router_intencion.py", "06_Herramientas_Auditor/tgd_agents_card.py",
 "06_Herramientas_Auditor/tgd_view_progreso.py", "06_Herramientas_Auditor/tgd_domain_runner.py",
 "07_Mecanismos_Dominio/tgd_domain_runner.py", "06_Herramientas_Auditor/kit_dominios/tgd_domain_runner.py",
]

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def gsh_y_max(target):
    db = Path(target) / "02_Base_Datos" / "tgd_core.db"
    c = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    try:
        gsh = c.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
        mx = c.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
        return gsh, mx
    finally:
        c.close()

def build_spec(gsh, next_id):
    adr = ("Zona ciega pre-#156 declarada como techo permanente con ventana #1..#155. "
           "Reinsertar specs historicas seria reconstruir evidencia (prohibicion 2), no recuperarla. "
           "Todo changeset desde #156 viaja con spec anclada (SPEC-ANCLA). Candidatos priorizados en CANDIDATOS_V_NEXT.json.")
    return {
      "spec_version": "1.0",
      "expect_hash": gsh,
      "motivo": "F22-Q-V8.5 r3: lote de remediacion H1-H9 — NEW-02 VERDE (evidencia/contratos), router sin crash, PATTERN_CONFORMANCE fail-closed, tarjeta veraz, journal fresco, criterios vacuos re-derivados",
      "contract_sync": True,
      "operations": [
        {"op": "criteria_insert", "criteria": [
          {"code": "CRIT-066-1-V2", "decision_id": "ADR-066", "criterion": "hash_codigo de todo contrato es no vacio (AST re-anclado)", "severity": "bloqueante", "cotejo": "SELECT COUNT(*) FROM contracts WHERE hash_codigo IS NULL OR TRIM(hash_codigo)=''"},
          {"code": "CRIT-064-1-V2", "decision_id": "ADR-064", "criterion": "las vistas publicadas cubren al menos las 16 canonicas", "severity": "bloqueante", "cotejo": "SELECT CASE WHEN COUNT(DISTINCT ruta) >= 16 THEN 0 ELSE 1 END FROM views"},
          {"code": "CRIT-064-2-V2", "decision_id": "ADR-064", "criterion": "las 6 MMD nuevas existen en graph_derivations (>=6)", "severity": "bloqueante", "cotejo": "SELECT CASE WHEN COUNT(*) >= 6 THEN 0 ELSE 1 END FROM graph_derivations"},
          {"code": "CRIT-065-1-V2", "decision_id": "ADR-065", "criterion": "jev_evaluations conserva su conteo publicado (>=13)", "severity": "bloqueante", "cotejo": "SELECT CASE WHEN COUNT(*) >= 13 THEN 0 ELSE 1 END FROM jev_evaluations"},
          {"code": "CRIT-067-1-V2", "decision_id": "ADR-067", "criterion": "deliverables conserva los manuales publicados (>=3)", "severity": "bloqueante", "cotejo": "SELECT CASE WHEN COUNT(*) >= 3 THEN 0 ELSE 1 END FROM deliverables"}
        ]},
        {"op": "decision_upsert", "id": "ADR-073", "domain": "proceso",
         "title": "Zona ciega pre-#156 aceptada como techo con ventana declarada",
         "estado": "accepted", "fecha": "2026-11-14", "decision_txt": adr},
        {"op": "dependency_add", "edges": [
          {"origen": "ADR-073", "destino": "ADR-025", "tipo_arista": "deriva"}
        ]},
        {"op": "task_upsert", "tareas": [{
          "id": "F22QV85R3-LOTE", "fase": "F22-Q-V8.5",
          "objetivo": "cierre del lote P01-P10: contract_sync + criterios + ADR-073 + NEW-02/router/PATTERN/tarjeta/journal",
          "estado": "completada", "prioridad": 1, "changeset_id": next_id,
          "criterio_completitud": "changeset aplicado + validate x2 + NEW-02 VERDE + contratos VERDE",
          "evidencia": "lote F22-Q-V8.5 r3 (sandbox P11 VERDE; traspaso byte-a-byte)"
        }]}
      ]
    }

def run(cwd, args, timeout=900):
    r = subprocess.run(["python", "-B"] + args, cwd=str(cwd), capture_output=True, text=True,
                       timeout=timeout, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or ""), (r.stderr or "")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True)
    ap.add_argument("--execute", action="store_true")
    args = ap.parse_args()
    target = Path(args.target).resolve()
    gsh, mx = gsh_y_max(target)
    print("target:", target)
    print("GSH:", gsh, "| max changeset:", mx, "| next id:", mx + 1)
    if gsh != GSH_ESPERADO:
        sys.exit(f"ABORT: GSH {gsh} != esperado {GSH_ESPERADO}")
    spec = build_spec(gsh, mx + 1)
    spec_path = ROOT / "spec_lote_v86.json"
    if not args.execute:
        print("DRY-RUN: spec con", [o["op"] for o in spec["operations"]], "+ contract_sync + impacto + battery_proof")
        return
    # 2 · traspaso byte-a-byte
    for rel in ARCHIVOS:
        s = SRC / rel; d = target / rel
        antes = sha(d)
        shutil.copy2(s, d)
        if sha(d) != sha(s):
            sys.exit(f"ABORT: sha distinto tras copiar {rel}")
        print(f"TRASPASO {rel}  {antes[:12]} -> {sha(d)[:12]}")
    # 2b · impacto calculado con la MISMA funcion del preflight
    spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    c, o, e = run(ROOT, ["v86_impacto.py", str(target), str(spec_path)])
    if c != 0:
        sys.exit("ABORT: no se pudo calcular impacto: " + e[-500:])
    imp = json.loads(o)
    spec["impacto"] = {
        "nodos": imp["requeridos"],
        "no_visibles": imp["no_visibles_requeridos"],
        "nodos_transitivos": imp["nodos_transitivos"],
    }
    # 2c · battery_proof (log debe existir en la evidencia del target)
    log_target = target / "04_Evidencia_Correcciones" / LOG_BATERIA
    if not log_target.is_file():
        sys.exit(f"ABORT: falta {log_target} — correr la bateria y copiar el log antes de aplicar")
    txt = log_target.read_text(encoding="utf-8", errors="ignore")
    if "[CONFORME]" not in txt:
        sys.exit("ABORT: el log de bateria no contiene [CONFORME]")
    spec["battery_proof"] = {"bateria": "V86_LOTE", "log": LOG_BATERIA}
    spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    print("IMPACTO nodos:", len(spec["impacto"]["nodos"]), "| transitivos:", len(spec["impacto"]["nodos_transitivos"]))
    print("BATTERY_PROOF:", spec["battery_proof"])
    # 3 · preflight + amend
    c, o, e = run(target, ["01_Motor_SSoT/tgd_preflight.py", str(spec_path)])
    print("PREFLIGHT exit:", c)
    print((o or e).strip()[-900:])
    if c != 0:
        sys.exit("ABORT: preflight no aprobo")
    c, o, e = run(target, ["01_Motor_SSoT/tgd_amend.py", str(spec_path), "--expect-hash", gsh])
    print("AMEND exit:", c)
    print((o or e).strip()[-900:])
    if c != 0:
        sys.exit("ABORT: amend fallo")
    # 3b · hallazgo TEST que cita el changeset (check 51)
    c, o, e = run(ROOT, ["v86_audit_test.py", str(target), str(mx + 1), LOG_BATERIA])
    print("AUDIT_TEST exit:", c, (o or e).strip()[:300])
    if c != 0:
        sys.exit("ABORT: no se pudo registrar el hallazgo TEST")
    # 4 · journal
    c, o, e = run(target, ["06_Herramientas_Auditor/tgd_trigger_engine.py", "--evaluar"])
    print("JOURNAL exit:", c, (o or e).strip()[:300])
    # 5 · cierre
    for args2 in (["01_Motor_SSoT/tgd_generate_views.py"],
                  ["01_Motor_SSoT/tgd_connections_index.py"],
                  ["06_Herramientas_Auditor/tgd_agents_card.py", "--generar"],
                  ["06_Herramientas_Auditor/tgd_agents_card.py", "--check", "stale", "--salir"],
                  ["01_Motor_SSoT/tgd_manifest.py"]):
        c, o, e = run(target, args2)
        tail = (o or e).strip().splitlines()[-1][:160] if (o or e).strip() else ""
        print("CIERRE", args2[0].split("/")[-1], list(args2[1:]), "exit:", c, "|", tail)
    # 6 · validate x2
    for k in (1, 2):
        c, o, e = run(target, ["01_Motor_SSoT/tgd_validate.py"])
        rojos = [l.split()[1] for l in o.splitlines() if l.startswith("[ROJO]")]
        ver = [l for l in o.splitlines() if l.startswith("VEREDICTO")]
        print(f"VALIDATE{k}:", ver, "| ROJOs:", rojos)
    print("FIN")

if __name__ == "__main__":
    main()
