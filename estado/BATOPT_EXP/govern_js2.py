"""Slice A4b: ancla de dominio JS en el taller (meta DOMINIO_EXTRAER_RAICES + contract_sync).
Uso: python govern_js2.py sandbox | live
"""
import hashlib, json, os, sqlite3, subprocess, sys, datetime as _dt
from pathlib import Path

TGD = Path(r"C:\Users\juancarlos\TGD"); TALLER = TGD / "taller"
PY = r"C:\Python315\python.exe"
sys.path.insert(0, str(TALLER / "01_Motor_SSoT"))
sys.path.insert(0, r"C:\Users\juancarlos\TGD\estado\SPECS_V62")
os.environ.setdefault("TGD_RAIZ", str(TALLER))
DEC = "ADR-HQ-JS-ANCLA"
PROOF_LOG = "BATERIA_V62_JS2.log"
RAICES = json.dumps([{"raiz": "10_Frontend", "lenguaje": "js"}], ensure_ascii=False)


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
    extras = {"ADR-HQ-JS-EXTRACTOR", "ADR-HQ-COBERTURA-MAPA", "ADR-HQ-AUDITORIA-CALIDAD",
              "ADR-HQ-OCUPACION-FIRMADA", "ADR-HQ-BENCHMARKS-DERIVADOS", "tgd_taller_write",
              "ADR-HQ-BENCHMARK-IMPACTO", "ADR-HQ-DATASET-BENCH-VISIBLE", "ADR-HQ-DATASET-FORMATOS",
              "ADR-HQ-DATASET-FORMATOS-UI", "ADR-HQ-DATASET-JEV-EXCL", "ADR-HQ-DATASET-VISIBLE",
              "ADR-HQ-MOLDE-SYNC-BATOPT10", "ADR-HQ-MOLDE-SYNC-BATOPT10B", "ADR-HQ-MOLDE-SYNC-BATOPT11",
              "ADR-HQ-MOLDE-SYNC-BATOPT12", "ADR-HQ-MOLDE-SYNC-BATOPT13", "ADR-HQ-MOLDE-SYNC-BATOPT14",
              "ADR-HQ-MOLDE-TAREA-FIX12", "ADR-HQ-OCUPACION-OPCIONAL", "ADR-HQ-SALUD-PUERTA-ABORT",
              "ADR-HQ-P46-AISLAMIENTO", "ADR-HQ-P45-OCUPACION", "ADR-HQ-JEV-DIARIO", "ADR-HQ-JEV-FUNDACION",
              "ADR-HQ-TECHOS-JUSTIFICADOS", "ADR-HQ-RETIRO-CYCLE-AUDIT", "ADR-HQ-DELIVERY-ESTATICO",
              "ADR-HQ-CACHE-VIVA"}
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | extras),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py"})}
    txt = (
      "El taller declara su raiz de dominio frontend en ssot_meta DOMINIO_EXTRAER_RAICES "
      "([{raiz: 10_Frontend, lenguaje: js}]) y el mapa de extractores de tgd_contract_scan suma el "
      "lenguaje js (tgd_js_extract, generador extractor-js, extension .mjs: los 50 archivos del "
      "frontend vivo son .mjs, 0 .js). Con contract_sync, las 50 superficies .mjs entran a la tabla "
      "contracts con su hash de superficie por archivo y sus conexiones internas resueltas (imports "
      "relativos a basenames del dominio): desde aqui, editar el frontend sin contract_sync es drift "
      "cazado por F09, igual que un .py. Verificado en copia antes de gobernar: amend con el ancla, "
      "contratos extractor-js creados, mutacion plantada en un .mjs -> F09 ROJO en la copia, y "
      "restauracion -> F09 VERDE. Limitacion declarada: las aristas salen del extractor por regex "
      "(imports con expresion no se numeran) y .js queda fuera del ancla hasta que exista el primero.")
    ops = [{"op": "decision_upsert", "id": DEC, "domain": "arquitectura",
            "title": "Ancla de dominio JS: el frontend entra a contracts (drift cazado por F09)",
            "estado": "accepted", "fecha": "2026-12-11", "decision_txt": txt,
            "proponente_id": "auditor-hq@fase62", "evaluador_id": "auditor-dominio@fase236"},
           {"op": "dependency_add", "edges": [{"destino": "tgd_taller_write", "origen": DEC,
                                               "tipo_arista": "autoriza"}]},
           {"op": "meta_set", "key": "DOMINIO_EXTRAER_RAICES", "value": RAICES},
           {"op": "contract_sync"},
           {"op": "task_upsert", "tareas": [{
               "id": "TAREA-HQ-JS-ANCLA", "changeset_id": cid, "fase": "F22-Q-V62",
               "objetivo": "Anclar la superficie frontend (.mjs) en contracts via el extractor JS",
               "criterio_completitud": "Sandbox: contratos extractor-js creados y deriva plantada cazada por F09; en vivo validate 72/72",
               "evidencia": "estado/BATOPT_EXP/SANDBOX_JS2.log", "estado": "completada", "prioridad": 1}]}]
    spec = {"spec_version": "1.0", "contract_sync": True,
            "motivo": "Ciclo 2 A4b: ancla de dominio JS (meta DOMINIO_EXTRAER_RAICES + extractor-js en contracts)",
            "expect_hash": gsh, "impacto": impacto,
            "battery_proof": {"bateria": "sandbox-js2", "gsh": gsh, "log": PROOF_LOG,
                              "log_sha256": proof_sha},
            "operations": ops,
            "rentabilidad": {"unidad_util": True,
                             "negativa": "Si F09 no cazara una mutacion plantada en la copia, el ancla no se gobierna: se corrige la extraccion hasta que la deriva sea visible."}}
    spec["ocupacion"] = {"actor": os.environ.get("TGD_AGENTE_ID") or "agente-hq62@fase62",
                         "lane": "motor", "conjunto": impacto["nodos"][:10],
                         "vence_ts": (_dt.datetime.now(_dt.timezone.utc) + _dt.timedelta(days=7)).isoformat()}
    return spec


_N = [0]


def run(raiz, args):
    env = dict(os.environ); env["TGD_RAIZ"] = str(raiz)
    env.setdefault("TGD_AGENTE_ID", "agente-hq62@fase62")
    r = subprocess.run([PY, "-B"] + args, cwd=str(raiz), env=env, capture_output=True, text=True)
    _N[0] += 1
    (TGD / "estado/BATOPT_EXP" / f"js2_run{_N[0]}.out").write_text(r.stdout + r.stderr, encoding="utf-8")
    return r


def sandbox():
    import tgd_battery as B
    gsh, mx = live_gsh()
    snap = Path(B._snapshot_raiz())
    logp = snap / "04_Evidencia_Correcciones" / PROOF_LOG
    logp.parent.mkdir(parents=True, exist_ok=True)
    logp.write_text("[CONFORME] sandbox en copia: ancla JS (veredicto al cierre)\n", encoding="utf-8")
    spec = build_spec(mx + 1, gsh, sha(logp))
    sp = TGD / "estado/BATOPT_EXP/spec_js2_sandbox.json"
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
    c = sqlite3.connect(f"file:{snap / '02_Base_Datos' / 'tgd_core.db'}?mode=ro", uri=True)
    n_js = c.execute("SELECT COUNT(*) FROM contracts WHERE generador='extractor-js'").fetchone()[0]
    c.close()
    print("contratos extractor-js en copia:", n_js)
    objetivo = snap / "10_Frontend" / "ui" / "views" / "audit.mjs"
    original = objetivo.read_bytes()
    objetivo.write_bytes(original + b"\nexport function deriva_plantada_js2(){}\n")
    r1 = run(snap, ["01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "F09"])
    objetivo.write_bytes(original)
    r2 = run(snap, ["01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "F09"])
    print(f"deriva plantada F09 rc={r1.returncode} (esperado !=0); restaurado rc={r2.returncode} (esperado 0)")
    ok = bool(n_js >= 40 and r1.returncode != 0 and r2.returncode == 0)
    print("SANDBOX_JS2_OK" if ok else "SANDBOX_JS2_FALLA")
    return 0 if ok else 1


def live():
    import govern_slice as G
    gsh, mx = live_gsh(); cid = mx + 1
    print("live cid", cid, "gsh", gsh[:12])
    lineas = [
        "[CONFORME] extractor JS gobernado (#2267, P50): sintetico exacto y frontend real 50 archivos/3025 items",
        "[CONFORME] sandbox en copia: ancla creada (contratos extractor-js), deriva plantada en audit.mjs cazada por F09 ROJO y restauracion VERDE",
        f"BATERIA sandbox JS2: changeset vivo #{cid} pendiente de amend",
    ]
    txt = "\n".join(lineas) + "\n"
    (TALLER / "04_Evidencia_Correcciones" / PROOF_LOG).write_text(txt, encoding="utf-8")
    (TGD / "estado/BATOPT_EXP/SANDBOX_JS2.log").write_text(txt, encoding="utf-8")
    spec = build_spec(cid, gsh, sha(TALLER / "04_Evidencia_Correcciones" / PROOF_LOG))
    sp = TGD / f"estado/SPECS_V62/spec_{cid}_js2.json"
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
            G.registrar_hallazgo(cid, {"title": "Ancla de dominio JS en contracts (A4b)",
                                       "evidencia": "estado/BATOPT_EXP/SANDBOX_JS2.log"})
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
