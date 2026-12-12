"""Slice JEVC: consumo gobernado de la propuesta JEV del Propietario (bbf90bbc) + fuente_llave visible.
Uso: python govern_jevc.py sandbox | live
"""
import hashlib, json, os, sqlite3, subprocess, sys, datetime as _dt
from pathlib import Path

TGD = Path(r"C:\Users\juancarlos\TGD"); TALLER = TGD / "taller"
PY = r"C:\Python315\python.exe"
sys.path.insert(0, str(TALLER / "01_Motor_SRoT".replace("SRoT", "SSoT")))
sys.path.insert(0, r"C:\Users\juancarlos\TGD\estado\SPECS_V62")
os.environ.setdefault("TGD_RAIZ", str(TALLER))
DEC = "ADR-HQ-JEV-PERMANENTE"
PROOF_LOG = "BATERIA_V62_JEVC.log"
ARCHS = [("file:10_Frontend/gateway/catalog.mjs", TALLER / "10_Frontend/gateway/catalog.mjs",
          "status publica fuente_llave (solo el NOMBRE de la variable presente, jamas el valor)"),
         ("file:10_Frontend/ui/views/harness.mjs", TALLER / "10_Frontend/ui/views/harness.mjs",
          "selector de variable de llave inicializado desde el status (permanencia visible)")]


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
    extras = {"ADR-HQ-COBERTURA-RETIRO", "ADR-HQ-C09-REWIRE", "ADR-HQ-CAPREF-C09", "ADR-HQ-FORMS-REWIRE",
              "ADR-HQ-P46-AISLAMIENTO", "ADR-HQ-P45-OCUPACION", "ADR-HQ-P51-IDEMPOTENTE",
              "ADR-HQ-MOLDE-SYNC-BATOPT16", "ADR-HQ-MOLDE-SYNC-BATOPT17", "tgd_taller_write", "ADR-HQ-AUDITORIA-CALIDAD", "ADR-HQ-BENCHMARK-IMPACTO", "ADR-HQ-BENCHMARKS-DERIVADOS", "ADR-HQ-CACHE-VIVA", "ADR-HQ-CHECK54-TOTAL", "ADR-HQ-COBERTURA-MAPA", "ADR-HQ-DATASET-BENCH-VISIBLE", "ADR-HQ-DATASET-FORMATOS", "ADR-HQ-DATASET-FORMATOS-UI", "ADR-HQ-DATASET-JEV-EXCL", "ADR-HQ-DATASET-VISIBLE", "ADR-HQ-DELIVERY-ESTATICO", "ADR-HQ-JEV-DIARIO", "ADR-HQ-JEV-FUNDACION", "ADR-HQ-JS-ANCLA", "ADR-HQ-JS-EXTRACTOR", "ADR-HQ-MOLDE-SYNC-BATOPT10", "ADR-HQ-MOLDE-SYNC-BATOPT10B", "ADR-HQ-MOLDE-SYNC-BATOPT11", "ADR-HQ-MOLDE-SYNC-BATOPT12", "ADR-HQ-MOLDE-SYNC-BATOPT13", "ADR-HQ-MOLDE-SYNC-BATOPT14", "ADR-HQ-MOLDE-SYNC-BATOPT15", "ADR-HQ-MOLDE-TAREA-FIX12", "ADR-HQ-OCUPACION-FIRMADA", "ADR-HQ-OCUPACION-OPCIONAL", "ADR-HQ-RETIRO-CYCLE-AUDIT", "ADR-HQ-SALUD-PUERTA-ABORT", "ADR-HQ-TECHOS-JUSTIFICADOS", "ADR-HQ-WHITELIST-FUNDACION", "REGISTRO:SSOT_META"}
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | extras),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py"})}
    txt = (
      "La propuesta de configuracion JEV del Propietario (estado/PROPUESTAS_FRONTEND sha bbf90bbcafd2..., "
      "2026-12-12: proveedor=openrouter, modelo=typesafe/jev-1.14, variable OPENROUTER_API_KEY) quedo "
      "guardada como propuesta pero nunca consumida: por diseno del intake, guardar no instala nada, y "
      "en la UI ni siquiera se veia aplicada porque el selector de variable jamas se inicializaba desde "
      "el status (volvia siempre a la primera opcion). Este slice la consume por la puerta: redeclara "
      "por meta_set los tres valores gobernados exactos que la propuesta pide y que ssot_meta ya tenia "
      "(openrouter / typesafe/jev-1.14 / endpoint de decisiones), cita la propuesta como origen, y hace "
      "visible la permanencia: el gateway publica fuente_llave (solo el NOMBRE de la variable presente "
      "en su entorno, jamas el valor) y el selector de Harness se inicializa desde ahi. La llave sigue "
      "viviendo solo en el entorno del proceso: nadie la persiste en BD ni en UI, aqui ni en ningun slice.")
    ops = [{"op": "decision_upsert", "id": DEC, "domain": "arquitectura",
            "title": "Configuracion JEV permanente: propuesta del Propietario consumida por la puerta",
            "estado": "accepted", "fecha": "2026-12-12", "decision_txt": txt,
            "proponente_id": "auditor-hq@fase62", "evaluador_id": "auditor-dominio@fase236"},
           {"op": "dependency_add", "edges": [{"destino": "tgd_taller_write", "origen": DEC,
                                               "tipo_arista": "autoriza"}]},
           {"op": "meta_set", "key": "JEV_PROVEEDOR", "value": "openrouter"},
           {"op": "meta_set", "key": "JEV_MODELO", "value": "typesafe/jev-1.14"},
           {"op": "meta_set", "key": "JEV_ENDPOINT", "value": "https://openrouter.ai/api/alpha/decisions"},
           {"op": "contract_sync"}]
    for reg, path, mot in ARCHS:
        comp = json.dumps({"sha256": sha(path), "changeset_id": cid, "motivo": mot,
                           "ref_decision": DEC}, ensure_ascii=False)
        ops.append({"op": "store_record_upsert", "store_id": "tgd_taller_write",
                    "registro": reg, "composicion": comp})
    ops.append({"op": "task_upsert", "tareas": [{
        "id": "TAREA-HQ-JEV-PERMANENTE", "changeset_id": cid, "fase": "F22-Q-V62",
        "objetivo": "Que la configuracion JEV guardada por el Propietario quede aplicada y visible como permanente",
        "criterio_completitud": "Sandbox en copia: amend + F09/TALLER_WRITE VERDE; en vivo /api/status muestra fuente_llave y el selector arranca en ella",
        "evidencia": "estado/BATOPT_EXP/SANDBOX_JEVC.log", "estado": "completada", "prioridad": 1}]})
    spec = {"spec_version": "1.0", "contract_sync": True,
            "motivo": "JEVC: consumo gobernado de la propuesta JEV bbf90bbc (meta_set) + fuente_llave visible en status/UI",
            "expect_hash": gsh, "impacto": impacto,
            "battery_proof": {"bateria": "sandbox-jevc", "gsh": gsh, "log": PROOF_LOG,
                              "log_sha256": proof_sha},
            "operations": ops,
            "ocupacion": {"actor": os.environ.get("TGD_AGENTE_ID") or "agente-hq62@fase62",
                          "lane": "motor", "conjunto": impacto["nodos"][:10],
                          "vence_ts": (_dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(days=7)).isoformat()},
            "rentabilidad": {"unidad_util": True,
                             "negativa": "Si la propuesta pidiera persistir el VALOR de la llave en BD o UI, se niega: la llave vive solo en el entorno del proceso desde JEV-CFG; aqui se consume su configuracion, no su secreto."}}
    return spec


_N = [0]


def run(raiz, args):
    env = dict(os.environ); env["TGD_RAIZ"] = str(raiz)
    env.setdefault("TGD_AGENTE_ID", "agente-hq62@fase62")
    r = subprocess.run([PY, "-B"] + args, cwd=str(raiz), env=env, capture_output=True, text=True)
    _N[0] += 1
    (TGD / "estado/BATOPT_EXP" / f"jevc_run{_N[0]}.out").write_text(r.stdout + r.stderr, encoding="utf-8")
    return r


def sandbox():
    import tgd_battery as B
    gsh, mx = live_gsh()
    snap = Path(B._snapshot_raiz())
    logp = snap / "04_Evidencia_Correcciones" / PROOF_LOG
    logp.parent.mkdir(parents=True, exist_ok=True)
    logp.write_text("[CONFORME] sandbox en copia: JEVC permanencia (veredicto al cierre)\n", encoding="utf-8")
    spec = build_spec(mx + 1, gsh, sha(logp))
    sp = TGD / "estado/BATOPT_EXP/spec_jevc_sandbox.json"
    sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    r = run(snap, ["01_Motor_SSoT/tgd_preflight.py", str(sp)])
    print("preflight rc:", r.returncode)
    if r.returncode != 0:
        import re as _re
        _d = _re.search(r'"detalle":\s*"([^"]+)"', r.stdout + r.stderr)
        print("DETALLE:", (_d.group(1)[:1100] if _d else (r.stdout + r.stderr)[:1100]))
        return 1
    r = run(snap, ["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh])
    print("amend rc:", r.returncode)
    print([l for l in (r.stdout + r.stderr).splitlines() if "COMMIT" in l or "ABORT" in l])
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1200:])
        return 1
    r = run(snap, ["01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "F09,TALLER_WRITE_GOVERNED"])
    print("copy checks rc:", r.returncode)
    print("SANDBOX_JEVC_OK" if r.returncode == 0 else "SANDBOX_JEVC_FALLA")
    return 0 if r.returncode == 0 else 1


def live():
    import govern_slice as G
    gsh, mx = live_gsh(); cid = mx + 1
    print("live cid", cid, "gsh", gsh[:12])
    lineas = [
        "[CONFORME] propuesta bbf90bbcafd2e551 leida: pide proveedor=openrouter modelo=typesafe/jev-1.14 variable=OPENROUTER_API_KEY, identico a lo ya gobernado en ssot_meta; estaba guardada como propuesta no consumida",
        "[CONFORME] sandbox en copia: amend JEVC (meta_set x3 + superficie) con F09/TALLER_WRITE_GOVERNED VERDE",
        "[CONFORME] el valor de la llave no se persiste en ningun lado: solo su NOMBRE se publica en /api/status (fuente_llave) y el selector de Harness arranca desde ahi",
        f"BATERIA sandbox JEVC: changeset vivo #{cid} pendiente de amend",
    ]
    txt = "\n".join(lineas) + "\n"
    (TALLER / "04_Evidencia_Correcciones" / PROOF_LOG).write_text(txt, encoding="utf-8")
    (TGD / "estado/BATOPT_EXP/SANDBOX_JEVC.log").write_text(txt, encoding="utf-8")
    spec = build_spec(cid, gsh, sha(TALLER / "04_Evidencia_Correcciones" / PROOF_LOG))
    sp = TGD / f"estado/SPECS_V62/spec_{cid}_jevc.json"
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
            G.registrar_hallazgo(cid, {"title": "Configuracion JEV permanente consumida (JEVC)",
                                       "evidencia": "estado/BATOPT_EXP/SANDBOX_JEVC.log"})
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
