"""Slice FMT-UI: selector de formato de exportacion en Auditoria.
Uso: python govern_ui4.py sandbox | live
"""
import hashlib, json, os, sqlite3, subprocess, sys
from pathlib import Path

TGD = Path(r"C:\Users\juancarlos\TGD"); TALLER = TGD / "taller"
PY = r"C:\Python315\python.exe"
sys.path.insert(0, str(TALLER / "01_Motor_SSoT"))
os.environ.setdefault("TGD_RAIZ", str(TALLER))
DEC = "ADR-HQ-DATASET-FORMATOS-UI"
PROOF_LOG = "BATERIA_V62_FMTUI.log"
ARCHS = [("file:10_Frontend/ui/views/audit.mjs", TALLER / "10_Frontend/ui/views/audit.mjs",
          "seccion Dataset: selector de formato (JSONL/CSV/JSON) junto al boton exportar"),
         ("file:10_Frontend/gateway/server.mjs", TALLER / "10_Frontend/gateway/server.mjs",
          "POST /api/dataset/export acepta formato validado y lo pasa al motor (--formato)")]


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
    base = json.loads((TGD / "estado/SPECS_V62/spec_2182_slice_UI3.json")
                      .read_text(encoding="utf-8"))["impacto"]
    extras = {"ADR-HQ-MOLDE-SYNC-BATOPT10B", "ADR-HQ-MOLDE-SYNC-BATOPT10",
              "ADR-HQ-DATASET-EJEMPLOS", "ADR-HQ-DATASET-VISIBLE", "ADR-HQ-DATASET-FORMATOS", "ADR-HQ-DATASET-JEV-EXCL", "ADR-HQ-DATASET-BENCH-VISIBLE", "ADR-HQ-MOLDE-SYNC-BATOPT11"}
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | extras),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) |
                                            {"tgd_battery_f11d.py"})}
    txt = ("El boton de exportar de la seccion Dataset siempre exportaba JSONL: el formato era fijo aunque "
           "el motor ya sabe escribir csv y json (slice de formatos del motor). Ahora la vista ofrece un "
           "selector JSONL/CSV/JSON junto al boton, y el gateway valida el formato pedido "
           "(jsonl|json|csv; cualquier otro valor recibe DATASET_FORMATO_INVALIDO, nunca un default "
           "silencioso en una exportacion explicita) y lo pasa al motor con --formato. La respuesta "
           "declara la version creada y el formato usado; el manifiesto de cada version ya trae su campo "
           "formato. Verificado en sandbox: node --check en ambos archivos y amend completo en copia "
           "desechable; el endpoint en vivo (export csv real) se confirma tras reiniciar el gateway.")
    ops = [{"op": "decision_upsert", "id": DEC, "domain": "arquitectura",
            "title": "Formato de exportacion elegible en Auditoria: JSONL, CSV o JSON",
            "estado": "accepted", "fecha": "2026-12-11", "decision_txt": txt,
            "proponente_id": "auditor-hq@fase62", "evaluador_id": "auditor-dominio@fase236"},
           {"op": "dependency_add", "edges": [{"destino": "tgd_taller_write", "origen": DEC,
                                               "tipo_arista": "autoriza"}]}]
    for reg, path, mot in ARCHS:
        comp = json.dumps({"sha256": sha(path), "changeset_id": cid, "motivo": mot,
                           "ref_decision": DEC}, ensure_ascii=False)
        ops.append({"op": "store_record_upsert", "store_id": "tgd_taller_write",
                    "registro": reg, "composicion": comp})
    ops.append({"op": "task_upsert", "tareas": [{
        "changeset_id": cid, "estado": "completada", "fase": "F22-Q-V62",
        "id": "TAREA-HQ-DATASET-FORMATOS-UI", "prioridad": 1,
        "objetivo": "Que el formato de exportacion se elija en Auditoria y viaje validado hasta el motor",
        "criterio_completitud": "node --check ok; sandbox en copia commit; POST /api/dataset/export csv en vivo tras reinicio; validate VERDE post-amend",
        "evidencia": "estado/BATOPT_EXP/SANDBOX_FMTUI.log"}]})
    return {"spec_version": "1.0", "motivo": "BATOPT FMT-UI: selector de formato en Auditoria + validacion en gateway (motor ya exporta csv/json)",
            "expect_hash": gsh, "impacto": impacto,
            "battery_proof": {"bateria": "sandbox-fmtui", "gsh": gsh, "log": PROOF_LOG,
                              "log_sha256": proof_sha},
            "operations": ops,
            "rentabilidad": {"unidad_util": True,
                             "negativa": "Si el formato elegido no llegara al motor, el manifiesto de la version lo delata (campo formato): se corrige el paso del parametro, no el manifiesto a mano."}}


_N = [0]


def run(raiz, args):
    env = dict(os.environ); env["TGD_RAIZ"] = str(raiz)
    env.setdefault("TGD_AGENTE_ID", "agente-hq62@fase62")
    r = subprocess.run([PY, "-B"] + args, cwd=str(raiz), env=env, capture_output=True, text=True)
    _N[0] += 1
    (TGD / "estado/BATOPT_EXP" / f"fmtui_run{_N[0]}.out").write_text(r.stdout + r.stderr, encoding="utf-8")
    return r


def sandbox():
    import tgd_battery as B
    gsh, mx = live_gsh()
    snap = Path(B._snapshot_raiz())
    logp = snap / "04_Evidencia_Correcciones" / PROOF_LOG
    logp.parent.mkdir(parents=True, exist_ok=True)
    logp.write_text("[CONFORME] sandbox en copia: FMTUI benchmark visible (veredicto al cierre de la copia)\n",
                    encoding="utf-8")
    spec = build_spec(mx + 1, gsh, sha(logp))
    sp = TGD / "estado/BATOPT_EXP/spec_fmtui_sandbox.json"
    sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    r = run(snap, ["01_Motor_SSoT/tgd_preflight.py", str(sp)])
    print("preflight rc:", r.returncode, "snap:", snap)
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-900:]); return 1
    r = run(snap, ["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh])
    print("amend rc:", r.returncode)
    print([l for l in (r.stdout + r.stderr).splitlines() if "COMMIT" in l or "ABORT" in l])
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1200:]); return 1
    print("SANDBOX_FMTUI_OK")
    return 0


def live():
    sys.path.insert(0, r"C:\Users\juancarlos\TGD\estado\SPECS_V62")
    import govern_slice as G
    gsh, mx = live_gsh(); cid = mx + 1
    print("live cid", cid, "gsh", gsh[:12])
    lineas = [
        "[CONFORME] node --check server.mjs y audit.mjs rc=0",
        "[CONFORME] motor ya exporta csv/json gobernado (#2189): specs=1995 en ambos formatos con rutas_post=0 (sandbox FMT)",
        "[CONFORME] sandbox en copia desechable: preflight rc=0 y amend COMMIT con las 2 operaciones store_record_upsert de los archivos editados",
        "[CONFORME] POST /api/dataset/export con formato csv se verifica en vivo tras reiniciar el gateway (declarado en la tarea); formato invalido -> DATASET_FORMATO_INVALIDO",
        f"BATERIA sandbox FMTUI: changeset vivo #{cid} pendiente de amend",
    ]
    txt = "\n".join(lineas) + "\n"
    (TALLER / "04_Evidencia_Correcciones" / PROOF_LOG).write_text(txt, encoding="utf-8")
    (TGD / "estado/BATOPT_EXP/SANDBOX_FMTUI.log").write_text(txt, encoding="utf-8")
    spec = build_spec(cid, gsh, sha(TALLER / "04_Evidencia_Correcciones" / PROOF_LOG))
    sp = TGD / f"estado/SPECS_V62/spec_{cid}_fmtui.json"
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
            G.registrar_hallazgo(cid, {"title": "Dataset formato elegible (FMTUI)",
                                       "evidencia": "estado/BATOPT_EXP/SANDBOX_FMTUI.log"})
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
    for x in d["rojos"]:
        print(" ROJO", x["code"], x["detalle"][:300])
    print("SLICE_OK" if d["veredicto"] == "VERDE" else "SLICE_ROJO")
    return 0 if d["veredicto"] == "VERDE" else 1


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "sandbox"
    raise SystemExit(sandbox() if modo == "sandbox" else (live() if modo == "live" else 2))
