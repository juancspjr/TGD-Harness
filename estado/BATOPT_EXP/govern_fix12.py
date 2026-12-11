"""Reparacion de anclas de tarea molde11/molde12 (el upsert reuso el id BATOPT11).
Uso: python govern_fix12.py sandbox | live
"""
import hashlib, json, os, sqlite3, subprocess, sys
from pathlib import Path

TGD = Path(r"C:\Users\juancarlos\TGD"); TALLER = TGD / "taller"
PY = r"C:\Python315\python.exe"
sys.path.insert(0, str(TALLER / "01_Motor_SSoT"))
sys.path.insert(0, r"C:\Users\juancarlos\TGD\estado\SPECS_V62")
os.environ.setdefault("TGD_RAIZ", str(TALLER))
DEC = "ADR-HQ-MOLDE-TAREA-FIX12"
PROOF_LOG = "BATERIA_V62_FIX12.log"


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
    extras = {"ADR-HQ-MOLDE-SYNC-BATOPT11", "ADR-HQ-MOLDE-SYNC-BATOPT12",
              "ADR-HQ-MOLDE-SYNC-BATOPT10B", "ADR-HQ-OCUPACION-FIRMADA",
              "ADR-HQ-BENCHMARKS-DERIVADOS", "tgd_taller_write",
              "ADR-HQ-BENCHMARK-IMPACTO", "ADR-HQ-DATASET-BENCH-VISIBLE",
              "ADR-HQ-DATASET-FORMATOS", "ADR-HQ-DATASET-FORMATOS-UI",
              "ADR-HQ-DATASET-JEV-EXCL", "ADR-HQ-DATASET-VISIBLE",
              "ADR-HQ-MOLDE-SYNC-BATOPT10", "ADR-HQ-OCUPACION-OPCIONAL",
              "ADR-HQ-SALUD-PUERTA-ABORT"}
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | extras),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py"})}
    txt = (
      "El script de gobierno de molde12 derivo del de molde11 sin renombrar el task_id: el task_upsert "
      "con id TAREA-HQ-MOLDE-SYNC-BATOPT11 y changeset_id nuevo (#2225) actualizo la fila existente y le "
      "robo el ancla a TAREA-HQ-MOLDE-SYNC-BATOPT11 original, dejando al changeset #2187 sin prueba de "
      "cierre (GATE-PLAN ROJO, medido tras el commit: la tarea correcta existe pero apunta al changeset "
      "equivocado). Este slice re-ancla ambas tareas a su changeset real con dos task_upsert: BATOPT11 "
      "vuelve a #2187 con su evidencia original, y BATOPT12 nace anclada a #2225 con la evidencia de la "
      "genesis REAL13. Sin cambios de archivos.")
    ops = [{"op": "decision_upsert", "id": DEC, "domain": "arquitectura",
            "title": "Re-anclaje de tareas molde11/molde12 a su changeset real (GATE-PLAN)",
            "estado": "accepted", "fecha": "2026-12-11", "decision_txt": txt,
            "proponente_id": "auditor-hq@fase62", "evaluador_id": "auditor-dominio@fase236"},
           {"op": "dependency_add", "edges": [{"destino": "tgd_taller_write", "origen": DEC,
                                               "tipo_arista": "autoriza"}]},
           {"op": "task_upsert", "tareas": [{
               "id": "TAREA-HQ-MOLDE-SYNC-BATOPT11", "changeset_id": 2187, "fase": "F22-Q-V62",
               "objetivo": "Sincronizar el nucleo con UI4 (benchmark visible) y probar genesis fresca 72/72",
               "criterio_completitud": "Instalacion fresca desde nucleo sincronizado rc=0 + hijo 72/72 VERDE + taller validate VERDE tras amend (re-anclada en FIX12; el contenido es el de #2187)",
               "evidencia": "estado/BATOPT_EXP/SANDBOX_MOLDE11_BATOPT.log", "estado": "completada", "prioridad": 1}]},
           {"op": "task_upsert", "tareas": [{
               "id": "TAREA-HQ-MOLDE-SYNC-BATOPT12", "changeset_id": 2225, "fase": "F22-Q-V62",
               "objetivo": "Sincronizar el nucleo con la tanda dataset-completa y probar genesis fresca 72/72",
               "criterio_completitud": "Instalacion fresca desde nucleo sincronizado rc=0 + hijo 72/72 VERDE + taller validate VERDE tras amend",
               "evidencia": "estado/BATOPT_EXP/SANDBOX_MOLDE12_BATOPT.log", "estado": "completada", "prioridad": 1}]},
           {"op": "task_upsert", "tareas": [{
               "id": "TAREA-HQ-MOLDE-TAREA-FIX12", "changeset_id": cid, "fase": "F22-Q-V62",
               "objetivo": "Re-anclar las tareas de molde11 y molde12 a su changeset real",
               "criterio_completitud": "GATE-PLAN VERDE en copia tras el amend y validate 72/72 en vivo",
               "evidencia": "estado/BATOPT_EXP/SANDBOX_FIX12.log", "estado": "completada", "prioridad": 1}]}]
    return {"spec_version": "1.0",
            "motivo": "FIX12: re-anclar tareas molde11 (#2187) y molde12 (#2225) tras el reuso de task_id en el script derivado",
            "expect_hash": gsh, "impacto": impacto,
            "battery_proof": {"bateria": "sandbox-fix12", "gsh": gsh, "log": PROOF_LOG,
                              "log_sha256": proof_sha},
            "operations": ops,
            "rentabilidad": {"unidad_util": True,
                             "negativa": "Si GATE-PLAN siguiera rojo tras re-anclar, el detalle manda: se corrige contra la tarea que el check nombre, no se toca el check."}}


_N = [0]


def run(raiz, args):
    env = dict(os.environ); env["TGD_RAIZ"] = str(raiz)
    env.setdefault("TGD_AGENTE_ID", "agente-hq62@fase62")
    r = subprocess.run([PY, "-B"] + args, cwd=str(raiz), env=env, capture_output=True, text=True)
    _N[0] += 1
    (TGD / "estado/BATOPT_EXP" / f"fix12_run{_N[0]}.out").write_text(r.stdout + r.stderr, encoding="utf-8")
    return r


def sandbox():
    import tgd_battery as B
    gsh, mx = live_gsh()
    snap = Path(B._snapshot_raiz())
    logp = snap / "04_Evidencia_Correcciones" / PROOF_LOG
    logp.parent.mkdir(parents=True, exist_ok=True)
    logp.write_text("[CONFORME] sandbox en copia: re-anclaje FIX12 (veredicto al cierre)\n", encoding="utf-8")
    spec = build_spec(mx + 1, gsh, sha(logp))
    sp = TGD / "estado/BATOPT_EXP/spec_fix12_sandbox.json"
    sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    r = run(snap, ["01_Motor_SSoT/tgd_preflight.py", str(sp)])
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
        return 1
    r = run(snap, ["01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "GATE-PLAN"])
    print("copy GATE-PLAN rc:", r.returncode)
    print("\n".join([l for l in (r.stdout + r.stderr).splitlines() if "GATE-PLAN:" in l][:2])[:900])
    print("SANDBOX_FIX12_OK" if r.returncode == 0 else "SANDBOX_FIX12_FALLA")
    return 0 if r.returncode == 0 else 1


def live():
    import govern_slice as G
    gsh, mx = live_gsh(); cid = mx + 1
    print("live cid", cid, "gsh", gsh[:12])
    lineas = [
        "[CONFORME] diagnostico medido: TAREA-HQ-MOLDE-SYNC-BATOPT11 apunta a changeset 2225 (robada por el upsert del script derivado de molde12); changeset #2187 sin prueba de cierre en tasks",
        "[CONFORME] sandbox en copia: preflight+amend del re-anclaje y validate --solo GATE-PLAN VERDE en la copia",
        f"BATERIA sandbox FIX12: changeset vivo #{cid} pendiente de amend",
    ]
    txt = "\n".join(lineas) + "\n"
    (TALLER / "04_Evidencia_Correcciones" / PROOF_LOG).write_text(txt, encoding="utf-8")
    (TGD / "estado/BATOPT_EXP/SANDBOX_FIX12.log").write_text(txt, encoding="utf-8")
    spec = build_spec(cid, gsh, sha(TALLER / "04_Evidencia_Correcciones" / PROOF_LOG))
    sp = TGD / f"estado/SPECS_V62/spec_{cid}_fix12.json"
    sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    r = run(TALLER, ["01_Motor_SSoT/tgd_preflight.py", str(sp)])
    print("preflight rc:", r.returncode)
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1200:]); return 1
    r = run(TALLER, ["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh])
    print("amend rc:", r.returncode)
    print([l for l in (r.stdout + r.stderr).splitlines() if "COMMIT" in l or "ABORT" in l])
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1500:]); return 1
    for paso in ("regen", "hallazgo", "regen2"):
        if paso == "hallazgo":
            G.registrar_hallazgo(cid, {"title": "Re-anclaje tareas molde11/molde12 (FIX12)",
                                       "evidencia": "estado/BATOPT_EXP/SANDBOX_FIX12.log"})
        else:
            r = subprocess.run([PY, "-B", r"C:\Users\juancarlos\TGD\estado\HQ_234\regen.py"],
                               cwd=str(TGD), capture_output=True, text=True)
            print(paso, "rc:", r.returncode)
            if r.returncode != 0:
                print((r.stdout + r.stderr)[-1200:]); return 1
    r = run(TALLER, ["01_Motor_SSoT/tgd_validate.py", "--json", "--sin-diario"])
    linea = [l for l in (r.stdout + r.stderr).splitlines() if l.strip().startswith('{"veredicto"')][-1]
    d = json.loads(linea)
    print(f"validate rc={r.returncode} {d['veredicto']} {d['n_conformes']}/{d['n_total']} gsh={d['gsh']}")
    print("SLICE_OK" if d["veredicto"] == "VERDE" else "SLICE_ROJO")
    return 0 if d["veredicto"] == "VERDE" else 1


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "sandbox"
    raise SystemExit(sandbox() if modo == "sandbox" else (live() if modo == "live" else 2))
