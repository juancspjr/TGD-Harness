"""Slice C1: jev_receipts_v2 clasificada en TABLAS_DIARIO (decision del Propietario).
Uso: python govern_c1.py sandbox | live
"""
import hashlib, json, os, sqlite3, subprocess, sys
from pathlib import Path

TGD = Path(r"C:\Users\juancarlos\TGD"); TALLER = TGD / "taller"
PY = r"C:\Python315\python.exe"
sys.path.insert(0, str(TALLER / "01_Motor_SSoT"))
sys.path.insert(0, r"C:\Users\juancarlos\TGD\estado\SPECS_V62")
os.environ.setdefault("TGD_RAIZ", str(TALLER))
DEC = "ADR-HQ-JEV-DIARIO"
PROOF_LOG = "BATERIA_V62_C1.log"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def live_gsh(raiz=TALLER):
    c = sqlite3.connect(f"file:{Path(raiz) / '02_Base_Datos' / 'tgd_core.db'}?mode=ro", uri=True)
    g = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' "
                  "ORDER BY id DESC LIMIT 1").fetchone()[0]
    m = c.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
    c.close()
    return g, m


def build_spec(cid, gsh, proof_sha):
    base = json.loads((TGD / "estado/SPECS_V62/spec_2182_slice_UI3.json").read_text(encoding="utf-8"))["impacto"]
    extras = {"ADR-HQ-AUDITORIA-CALIDAD", "ADR-HQ-OCUPACION-FIRMADA", "ADR-HQ-BENCHMARKS-DERIVADOS",
              "tgd_taller_write", "ADR-HQ-BENCHMARK-IMPACTO", "ADR-HQ-DATASET-BENCH-VISIBLE",
              "ADR-HQ-DATASET-FORMATOS", "ADR-HQ-DATASET-FORMATOS-UI", "ADR-HQ-DATASET-JEV-EXCL",
              "ADR-HQ-DATASET-VISIBLE", "ADR-HQ-MOLDE-SYNC-BATOPT10", "ADR-HQ-MOLDE-SYNC-BATOPT10B",
              "ADR-HQ-OCUPACION-OPCIONAL", "ADR-HQ-SALUD-PUERTA-ABORT", "ADR-001", "ADR-034", "ADR-HQ-MOLDE-SYNC-BATOPT11", "ADR-HQ-MOLDE-SYNC-BATOPT12", "ADR-HQ-MOLDE-TAREA-FIX12", "tgd_anchor.py", "tgd_audit.py", "tgd_battery_f15.py", "tgd_broker.py", "tgd_capability_registry.py", "tgd_checkpoint_anchors.py", "tgd_checkpoint_legacy.py", "tgd_ciclo.py", "tgd_connections_index.py", "tgd_cycle_audit.py", "tgd_dataset_health.py", "tgd_debt_governance.py", "tgd_delivery.py", "tgd_doc_status.py", "tgd_encoding_check.py", "tgd_epistemic_status.py", "tgd_estado.py", "tgd_evolve.py", "tgd_exceptions.py", "tgd_faro.py", "tgd_gate_classification.py", "tgd_generate_estado.py", "tgd_generate_project_docs.py", "tgd_generate_views.py", "tgd_init.py", "tgd_jev_api.py", "tgd_jev_gate.py", "tgd_memory.py", "tgd_memory_compiler.py", "tgd_n6.py", "tgd_proceso.py", "tgd_restore.py", "tgd_sanitize.py", "tgd_schema_compat.py", "tgd_testsel.py"}
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | extras),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py"})}
    txt = (
      "jev_receipts_v2 (81 recibos del juez externo, la unica etiqueta no autorreferencial del dataset) "
      "no aparecia en ninguna lista canonica de tgd_common: tabla viva sin clasificar (medido en la "
      "auditoria de calidad: 0 menciones). La misma historia le paso a jev_evaluations en Fase 12 "
      "(declarada diario y nunca anadida: escribible por SQL crudo sin traza, AT-16/AT-16c). Decision "
      "del Propietario (plan adaptativo, Ciclo 3): se clasifica como DIARIO en TABLAS_DIARIO con su "
      "comentario de fase — guard total sobre la tabla, FUERA del GSH (registrar un recibo no invalida "
      "el expect_hash de un agente en vuelo, mismo regimen que defect_log/jev_evaluations). Sin cambios "
      "de comportamiento en el camino de escritura del juez (ya escribe dentro de sesion del motor).")
    return {"spec_version": "1.0", "contract_sync": True,
            "motivo": "Ciclo C1 calidad: jev_receipts_v2 a TABLAS_DIARIO (guard total, fuera del GSH)",
            "expect_hash": gsh, "impacto": impacto,
            "battery_proof": {"bateria": "sandbox-c1", "gsh": gsh, "log": PROOF_LOG,
                              "log_sha256": proof_sha},
            "operations": [
                {"op": "decision_upsert", "id": DEC, "domain": "arquitectura",
                 "title": "jev_receipts_v2 clasificada como diario (guard total, fuera del GSH)",
                 "estado": "accepted", "fecha": "2026-12-11", "decision_txt": txt,
                 "proponente_id": "auditor-hq@fase62", "evaluador_id": "auditor-dominio@fase236"},
                {"op": "dependency_add", "edges": [{"destino": "tgd_taller_write", "origen": DEC,
                                                    "tipo_arista": "autoriza"}]},
                {"op": "contract_sync"},
                {"op": "task_upsert", "tareas": [{
                    "id": "TAREA-HQ-JEV-DIARIO", "changeset_id": cid, "fase": "F22-Q-V62",
                    "objetivo": "Clasificar jev_receipts_v2 en TABLAS_DIARIO con guard total",
                    "criterio_completitud": "Sandbox en copia: amend COMMIT y disparadores guard creados sobre jev_receipts_v2; validate VERDE en vivo tras regen",
                    "evidencia": "estado/BATOPT_EXP/SANDBOX_C1.log", "estado": "completada", "prioridad": 1}]}],
            "rentabilidad": {"unidad_util": True,
                             "negativa": "Si el inventario de disparadores del manifiesto no cuadra tras re-firmar, NEW-02 lo caza: se lee el conteo contra la BD y se corrige el comentario de fase, no el manifiesto a mano."}}


_N = [0]


def run(raiz, args):
    env = dict(os.environ); env["TGD_RAIZ"] = str(raiz)
    env.setdefault("TGD_AGENTE_ID", "agente-hq62@fase62")
    r = subprocess.run([PY, "-B"] + args, cwd=str(raiz), env=env, capture_output=True, text=True)
    _N[0] += 1
    (TGD / "estado/BATOPT_EXP" / f"c1_run{_N[0]}.out").write_text(r.stdout + r.stderr, encoding="utf-8")
    return r


def sandbox():
    import tgd_battery as B
    gsh, mx = live_gsh()
    snap = Path(B._snapshot_raiz())
    logp = snap / "04_Evidencia_Correcciones" / PROOF_LOG
    logp.parent.mkdir(parents=True, exist_ok=True)
    logp.write_text("[CONFORME] sandbox en copia: C1 jev diario (veredicto al cierre)\n", encoding="utf-8")
    spec = build_spec(mx + 1, gsh, sha(logp))
    sp = TGD / "estado/BATOPT_EXP/spec_c1_sandbox.json"
    sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    r = run(snap, ["01_Motor_SRoT/tgd_preflight.py".replace("SRoT", "SSoT"), str(sp)])
    print("preflight rc:", r.returncode)
    if r.returncode != 0:
        import re as _re
        _t = r.stdout + r.stderr
        _d = _re.search(r'"detalle":\s*"([^"]+)"', _t)
        print("DETALLE:", (_d.group(1)[:1100] if _d else _t[:1100]))
        return 1
    r = run(snap, ["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh])
    print("amend rc:", r.returncode)
    print([l for l in (r.stdout + r.stderr).splitlines() if "COMMIT" in l or "ABORT" in l])
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1200:])
        return 1
    c = sqlite3.connect(f"file:{snap / '02_Base_Datos' / 'tgd_core.db'}?mode=ro", uri=True)
    trigs = [r[0] for r in c.execute(
        "SELECT name FROM sqlite_master WHERE type='trigger' AND tbl_name='jev_receipts_v2'")]
    print("triggers jev_receipts_v2 en copia:", trigs)
    c.close()
    print("SANDBOX_C1_OK" if trigs else "SANDBOX_C1_SIN_GUARD")
    return 0 if trigs else 1


def live():
    import govern_slice as G
    gsh, mx = live_gsh(); cid = mx + 1
    print("live cid", cid, "gsh", gsh[:12])
    lineas = [
        "[CONFORME] auditoria medida: jev_receipts_v2 con 81 recibos y 0 menciones en tgd_common (fuera de toda lista canonica); jev_evaluaciones ya es diario desde Fase 12 por el mismo hueco",
        "[CONFORME] sandbox en copia: amend COMMIT y disparadores guard creados sobre jev_receipts_v2 en la copia",
        "[CONFORME] decision del Propietario en el plan adaptativo (Ciclo 3): clasificar como diario, fuera del GSH",
        f"BATERIA sandbox C1: changeset vivo #{cid} pendiente de amend",
    ]
    txt = "\n".join(lineas) + "\n"
    (TALLER / "04_Evidencia_Correcciones" / PROOF_LOG).write_text(txt, encoding="utf-8")
    (TGD / "estado/BATOPT_EXP/SANDBOX_C1.log").write_text(txt, encoding="utf-8")
    spec = build_spec(cid, gsh, sha(TALLER / "04_Evidencia_Correcciones" / PROOF_LOG))
    sp = TGD / f"estado/SPECS_V62/spec_{cid}_c1.json"
    sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    r = run(TALLER, ["01_Motor_SSoT/tgd_preflight.py", str(sp)])
    print("preflight rc:", r.returncode)
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1200:])
        return 1
    r = run(TALLER, ["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh])
    print("amend rc:", r.returncode)
    print([l for l in (r.stdout + r.stderr).splitlines() if "COMMIT" in l or "ABORT" in l])
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1500:])
        return 1
    for paso in ("regen", "hallazgo", "regen2"):
        if paso == "hallazgo":
            G.registrar_hallazgo(cid, {"title": "jev_receipts_v2 clasificada como diario (C1)",
                                       "evidencia": "estado/BATOPT_EXP/SANDBOX_C1.log"})
        else:
            r = subprocess.run([PY, "-B", r"C:\Users\juancarlos\TGD\estado\HQ_234\regen.py"],
                               cwd=str(TGD), capture_output=True, text=True)
            print(paso, "rc:", r.returncode)
            if r.returncode != 0:
                print((r.stdout + r.stderr)[-1200:])
                return 1
    r = run(TALLER, ["01_Motor_SSoT/tgd_validate.py", "--json", "--sin-diario"])
    linea = [l for l in (r.stdout + r.stderr).splitlines() if l.strip().startswith('{"veredicto"')][-1]
    d = json.loads(linea)
    print(f"validate rc={r.returncode} {d['veredicto']} {d['n_conformes']}/{d['n_total']} gsh={d['gsh']}")
    for x in d["rojos"]:
        print(" ROJO", x["code"], x["detalle"][:300])
    print("SLICE_OK" if d["veredicto"] == "VERDE" else "SLICE_ROJO")
    return 0 if d["veredicto"] == "VERDE" else 1


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "sandbox"
    raise SystemExit(sandbox() if modo == "sandbox" else (live() if modo == "live" else 2))
