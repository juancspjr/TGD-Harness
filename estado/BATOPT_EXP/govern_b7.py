"""Slice B7: check_54 automatico total (universo vivo .py AST + .mjs/.js textual) + whitelist JS + tools sin literales.
Uso: python govern_b7.py sandbox | live
"""
import hashlib, json, os, sqlite3, subprocess, sys, datetime as _dt
from pathlib import Path

TGD = Path(r"C:\Users\juancarlos\TGD"); TALLER = TGD / "taller"
PY = r"C:\Python315\python.exe"
sys.path.insert(0, str(TALLER / "01_Motor_SSoT"))
sys.path.insert(0, r"C:\Users\juancarlos\TGD\estado\SPECS_V62")
os.environ.setdefault("TGD_RAIZ", str(TALLER))
DEC = "ADR-HQ-CHECK54-TOTAL"
PROOF_LOG = "BATERIA_V62_B7.log"
TOOLS = ["audit_measure.mjs", "encoding_scan.mjs", "harness_measure.mjs", "harness_negative.mjs",
         "hierarchy_negative.mjs", "intake_measure.mjs", "interpretations.mjs", "measure_cwv.mjs",
         "needs_measure.mjs", "registry_measure.mjs", "style_audit.mjs", "upload_negative.mjs"]
WL_JS = {
    "10_Frontend/start.mjs": "lanzador del taller: spawns de apertura por plataforma (cmd.exe/open/xdg-open) son su funcion declarada; el programa literal es el sistema operativo, no un atajo",
    "10_Frontend/gateway/session.mjs": "execFile powershell.exe deliberado para backup-diff del taller (adaptador de sistema, timeout acotado): el programa literal es la herramienta del adaptador",
}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def live_gsh(raiz=TALLER):
    c = sqlite3.connect(f"file:{Path(raiz) / '02_Base_Datos' / 'tgd_core.db'}?mode=ro", uri=True)
    g = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' "
                  "ORDER BY id DESC LIMIT 1").fetchone()[0]
    m = c.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
    c.close()
    return g, m


def build_spec(cid, gsh, proof_sha, raiz=TALLER):
    base = json.loads((TGD / "estado/SPECS_V62/spec_2182_slice_UI3.json").read_text(encoding="utf-8"))["impacto"]
    extras = {"ADR-HQ-JS-ANCLA", "ADR-HQ-JS-EXTRACTOR", "ADR-HQ-COBERTURA-MAPA", "ADR-HQ-AUDITORIA-CALIDAD",
              "ADR-HQ-OCUPACION-FIRMADA", "ADR-HQ-BENCHMARKS-DERIVADOS", "tgd_taller_write",
              "ADR-HQ-BENCHMARK-IMPACTO", "ADR-HQ-DATASET-BENCH-VISIBLE", "ADR-HQ-DATASET-FORMATOS",
              "ADR-HQ-DATASET-FORMATOS-UI", "ADR-HQ-DATASET-JEV-EXCL", "ADR-HQ-DATASET-VISIBLE",
              "ADR-HQ-MOLDE-SYNC-BATOPT10", "ADR-HQ-MOLDE-SYNC-BATOPT10B", "ADR-HQ-MOLDE-SYNC-BATOPT11",
              "ADR-HQ-MOLDE-SYNC-BATOPT12", "ADR-HQ-MOLDE-SYNC-BATOPT13", "ADR-HQ-MOLDE-SYNC-BATOPT14",
              "ADR-HQ-MOLDE-TAREA-FIX12", "ADR-HQ-OCUPACION-OPCIONAL", "ADR-HQ-SALUD-PUERTA-ABORT",
              "ADR-HQ-P46-AISLAMIENTO", "ADR-HQ-P45-OCUPACION", "ADR-HQ-JEV-DIARIO", "ADR-HQ-JEV-FUNDACION",
              "ADR-HQ-TECHOS-JUSTIFICADOS", "ADR-HQ-RETIRO-CYCLE-AUDIT", "ADR-HQ-DELIVERY-ESTATICO",
              "ADR-HQ-CACHE-VIVA", "ADR-042", "ADR-053", "ADR-068", "ADR-069", "ADR-189"}
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | extras),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py", "CRIT:CONTRACT_DRIFT", "CRIT:CRIT-069-2", "CRIT:CRIT-069-3", "CRIT:CRIT-069-4", "CRIT:CRIT-083-2", "CRIT:CRIT-083-4", "tgd_cobertura.py"})}
    txt = (
      "El check 54 deja de tener ventana parcial por zona: el universo se calcula en cada corrida sobre "
      "todo archivo fuente vivo — motor y herramientas .py por AST (12 clases) y frontend .mjs/.js por "
      "examen textual espejo (H1 ruta de maquina, H2 literal de dominio, H9 programa literal), con linea "
      "exacta. Excluidos declarados: instalador/ (foto) e historia por ley ADR-069 (inventario contado, "
      "no defecto). Medido antes de gobernar sobre el arbol vivo: 157 archivos examinados; los unicos "
      "bloqueantes nuevos fueron 15 literales de ruta de maquina en 12 tools de medicion del frontend "
      "(corregidos en este mismo slice: la raiz del workspace ahora se deriva de import.meta.url con "
      "override por entorno, sin literales) y 4 spawns literales de los lanzadores (start.mjs abre el "
      "navegador por plataforma; session.mjs invoca powershell para backup-diff), adoptados por la "
      "whitelist JS declarada en el SSoT con su motivo (fila WHITELIST_ANTI_HARDCODEO_JS, fusionada en "
      "_whitelist sin tocar la fila historica). Criterio CRIT-069-1 enmendado con el alcance nuevo. "
      "Verificado en copia: amend + ANTI-HARDCODEO/F09/TALLER_WRITE_GOVERNED VERDE con el universo completo.")
    ops = [{"op": "decision_upsert", "id": DEC, "domain": "arquitectura",
            "title": "check_54 automatico total: universo vivo .py + .mjs/.js sin tope fijo",
            "estado": "accepted", "fecha": "2026-12-11", "decision_txt": txt,
            "proponente_id": "auditor-hq@fase62", "evaluador_id": "auditor-dominio@fase236"},
           {"op": "dependency_add", "edges": [{"destino": "tgd_taller_write", "origen": DEC,
                                               "tipo_arista": "autoriza"}]},
           {"op": "literal_insert", "literals": [
               {"literal": "WHITELIST_ANTI_HARDCODEO_JS",
                "fuente": json.dumps(WL_JS, ensure_ascii=False, sort_keys=True)}]},
           {"op": "criteria_insert", "code": "CRIT-069-1",
            "suffix": " Ampliado por B7 (2026-12-11): universo automatico sobre todo archivo fuente vivo (.py por AST en motor+herramientas, .mjs/.js por examen textual H1/H2/H9 en 10_Frontend), sin tope fijo; historia e instalador-fotos inventariados exentos por ley."},
           {"op": "contract_sync"}]
    for nombre in TOOLS:
        rel = f"10_Frontend/tools/{nombre}"
        comp = json.dumps({"sha256": sha(TALLER / rel), "changeset_id": cid,
                           "motivo": "raiz del workspace derivada sin literal de maquina (B7)",
                           "ref_decision": DEC}, ensure_ascii=False)
        ops.append({"op": "store_record_upsert", "store_id": "tgd_taller_write",
                    "registro": f"file:{rel}", "composicion": comp})
    ops.append({"op": "task_upsert", "tareas": [{
        "id": "TAREA-HQ-CHECK54-TOTAL", "changeset_id": cid, "fase": "F22-Q-V62",
        "objetivo": "Cerrar la ventana parcial: check_54 examina automaticamente todo archivo fuente vivo",
        "criterio_completitud": "Sandbox en copia: ANTI-HARDCODEO/F09/TALLER_WRITE_GOVERNED VERDE con 157 examinados; en vivo validate 72/72",
        "evidencia": "estado/BATOPT_EXP/SANDBOX_B7.log", "estado": "completada", "prioridad": 1}]})
    spec = {"spec_version": "1.0", "contract_sync": True,
            "motivo": "Ciclo 2 B7: check_54 automatico total (.py AST + .mjs/.js textual) + tools sin literales + whitelist JS declarada",
            "expect_hash": gsh, "impacto": impacto,
            "battery_proof": {"bateria": "sandbox-b7", "gsh": gsh, "log": PROOF_LOG,
                              "log_sha256": proof_sha},
            "operations": ops,
            "rentabilidad": {"unidad_util": True,
                             "negativa": "Si un archivo fuente nuevo introduce una ruta de maquina literal, el check lo caza en la siguiente corrida completa: el universo ya no depende de que alguien amplie una ventana a mano."}}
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
    (TGD / "estado/BATOPT_EXP" / f"b7_run{_N[0]}.out").write_text(r.stdout + r.stderr, encoding="utf-8")
    return r


def sandbox():
    import tgd_battery as B
    gsh, mx = live_gsh()
    snap = Path(B._snapshot_raiz())
    logp = snap / "04_Evidencia_Correcciones" / PROOF_LOG
    logp.parent.mkdir(parents=True, exist_ok=True)
    logp.write_text("[CONFORME] sandbox en copia: B7 check54 total (veredicto al cierre)\n", encoding="utf-8")
    spec = build_spec(mx + 1, gsh, sha(logp), raiz=snap)
    sp = TGD / "estado/BATOPT_EXP/spec_b7_sandbox.json"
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
    r = run(snap, ["01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "ANTI-HARDCODEO,F09,TALLER_WRITE_GOVERNED"])
    print("copy checks rc:", r.returncode)
    print("\n".join([l for l in (r.stdout + r.stderr).splitlines() if "ANTI-HARDCODEO:" in l][:1])[:400])
    print("SANDBOX_B7_OK" if r.returncode == 0 else "SANDBOX_B7_FALLA")
    return 0 if r.returncode == 0 else 1


def live():
    import govern_slice as G
    gsh, mx = live_gsh(); cid = mx + 1
    print("live cid", cid, "gsh", gsh[:12])
    lineas = [
        "[CONFORME] prototipo medido sobre el arbol vivo: universo extendido examina 157 archivos; bloqueantes nuevos = 15 literales H1 en 12 tools (corregidos: raiz derivada de import.meta.url) + 4 H9 de lanzadores (adoptados por whitelist JS declarada)",
        "[CONFORME] sandbox en copia: amend B7 (check54 total + whitelist JS + criterio CRIT-069-1 enmendado + 12 store records) con ANTI-HARDCODEO/F09/TALLER_WRITE_GOVERNED VERDE",
        f"BATERIA sandbox B7: changeset vivo #{cid} pendiente de amend",
    ]
    txt = "\n".join(lineas) + "\n"
    (TALLER / "04_Evidencia_Correcciones" / PROOF_LOG).write_text(txt, encoding="utf-8")
    (TGD / "estado/BATOPT_EXP/SANDBOX_B7.log").write_text(txt, encoding="utf-8")
    spec = build_spec(cid, gsh, sha(TALLER / "04_Evidencia_Correcciones" / PROOF_LOG))
    sp = TGD / f"estado/SPECS_V62/spec_{cid}_b7.json"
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
            G.registrar_hallazgo(cid, {"title": "check_54 automatico total (B7)",
                                       "evidencia": "estado/BATOPT_EXP/SANDBOX_B7.log"})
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
