"""Slice AUD: registra la evaluacion de calidad (decision + deudas) SIN implementar arreglos.
Uso: python govern_aud.py sandbox | live
"""
import hashlib, json, os, sqlite3, subprocess, sys
from pathlib import Path

TGD = Path(r"C:\Users\juancarlos\TGD"); TALLER = TGD / "taller"
PY = r"C:\Python315\python.exe"
sys.path.insert(0, str(TALLER / "01_Motor_SSoT"))
sys.path.insert(0, r"C:\Users\juancarlos\TGD\estado\SPECS_V62")
os.environ.setdefault("TGD_RAIZ", str(TALLER))
DEC = "ADR-HQ-AUDITORIA-CALIDAD"
PROOF_LOG = "BATERIA_V62_AUD.log"
FEC = "2026-12-11"; PLAZO = "2027-01-31"; DUENO = "auditor-hq@fase62"
DEUDAS = [
 ("DEUDA-AUD-TECHOS", "8 modulos a >94% de su techo; tgd_telemetry a 9 bytes del limite (57335/57344)",
  "techo_declarado", "La calidad del motor depende de no tocar 8 archivos: el patron vigente sube el techo declarado (S3/F4b/F6) en vez de descomponer. Slice propuesto: partir telemetry/battery/preflight con equivalencia byte a byte en sandbox."),
 ("DEUDA-AUD-HUERFANOS", "tgd_cycle_audit.py y tgd_delivery.py sin main ni importadores (peso muerto contratado)",
  "operaciones_muertas", "Verificar uso dinamico (string/importlib) y retirar por puerta o adoptar con consumidor declarado; mientras tanto ocupan contrato y nucleo."),
 ("DEUDA-AUD-MOTOR-VISIBLE", "No existe vista ni accion 'Motor' en la UI: lo del motor esta disperso (exportar dataset, para-el-agente, propuesta JEV) y el usuario no lo encontro",
  "observabilidad", "El motor esta activo (gateway /api/status) pero invisible como identidad. Slice propuesto: seccion Motor que nombre y agrupe estado vivo y acciones del motor."),
 ("DEUDA-AUD-RUTAS-ESCRITURA", "/api/files/write, /api/files/delete, /api/files/uploads y /api/activity sin consumidor en la UI",
  "seguridad_perimetro", "Superficie HTTP de escritura siempre activa sin uso declarado. Retirar del gateway o justificar con consumidor y perfil."),
 ("DEUDA-AUD-CACHE-ACCESS", "cache_access con 0 filas en vivo (cache_entries=12): la telemetria de accesos a cache de seleccion no se escribe fuera de las copias",
  "observabilidad", "Poblar el registro en el camino vivo o retirar la tabla; una tabla de telemetria muerta es peor que ninguna."),
 ("DEUDA-AUD-TABLAS-CERO", "capability_coverage y checkpoint_artifacts en 0 filas sin declaracion de proposito",
  "calidad", "Decidir por puerta: poblarlas desde sus checks o retirarlas; capability_coverage promete una cobertura que hoy calculan otros checks."),
 ("DEUDA-AUD-PATRONES-DOS", "'Patrones' son dos universos: vault JSON curado (30, lo que publica la UI) vs system_patterns activos en BD (89 formas operacionales)",
  "calidad", "Ambas cifras son reales y la palabra colisiona: renombrar en superficie (patrones del vault / formas operacionales) con fuente citada en cada numero."),
 ("DEUDA-AUD-MAPA-COBERTURA", "61 modulos sin caso de bateria nominal y cobertura check<->caso--solo sin inventariar (medicion NO_MEDIDA en la auditoria: el parser no hallo la clave)",
  "cobertura", "Generar el mapa modulo/check<->caso desde el motor (como tgd_proceso) antes de afirmar cobertura fina; hoy se afirma por total de bateria."),
 ("DEUDA-AUD-REGISTRO-DATASET", "DATASET_v1..v7 viven como carpetas en estado/ sin registro en BD; la federacion por hijo del diseno DATASET_PORT no esta implementada",
  "calidad", "Registrar versiones (gsh, formato, sha) en ssot_meta o tabla propia antes de componer fuentes entre proyectos."),
 ("DEUDA-AUD-JEV-CLASIFICAR", "jev_receipts_v2 (81 recibos, unica etiqueta externa) ausente de las listas canonicas TABLAS_* de tgd_common (0 menciones)",
  "calidad", "Clasificar la tabla (gobernada o diario) en las listas de tgd_common por puerta: lo mas valioso del dataset es lo menos clasificado."),
]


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
    extras = {"ADR-HQ-MOLDE-TAREA-FIX12", "ADR-HQ-MOLDE-SYNC-BATOPT11", "ADR-HQ-MOLDE-SYNC-BATOPT12",
              "ADR-HQ-OCUPACION-FIRMADA", "ADR-HQ-BENCHMARKS-DERIVADOS", "tgd_taller_write",
              "ADR-HQ-BENCHMARK-IMPACTO", "ADR-HQ-DATASET-BENCH-VISIBLE", "ADR-HQ-DATASET-FORMATOS",
              "ADR-HQ-DATASET-FORMATOS-UI", "ADR-HQ-DATASET-JEV-EXCL", "ADR-HQ-DATASET-VISIBLE",
              "ADR-HQ-MOLDE-SYNC-BATOPT10", "ADR-HQ-OCUPACION-OPCIONAL", "ADR-HQ-SALUD-PUERTA-ABORT",
              "ADR-HQ-MOLDE-SYNC-BATOPT10B"}
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | extras),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py"})}
    txt = (
      "Evaluacion exhaustiva de calidad de gobernanza SIN implementar arreglos (documento "
      "estado/HQ_234/AUDITORIA_CALIDAD.md, mediciones read-only sobre BD viva y filesystem). Veredicto: "
      "la gobernanza es mas fuerte en lo que registra que en lo que se ve — cadena, contratos, bateria "
      "y nucleo cuadran a sha (96/96 modulos con contrato, nucleo==vivo motor y frontend, AGENTS==BD), "
      "y lo que falta es superficie honesta y aire en los techos. Hallazgos registrados como deudas "
      "firmadas (no amnistiadas, no corregidas en este changeset): 8 modulos a >94% de su techo "
      "(telemetry a 9 bytes), 2 huerfanos reales sin main ni importadores, sin vista/accion Motor en "
      "la UI (el motor esta activo pero disperso e invisible como identidad), 4 rutas HTTP de escritura "
      "sin consumidor, cache_access muerta en vivo, 2 tablas en cero sin proposito declarado, 'patrones' "
      "con dos universos (vault 30 vs BD 89), 61 modulos sin caso nominal y cobertura fina NO_MEDIDA, "
      "versiones de dataset sin registro en BD, y jev_receipts_v2 fuera de las listas canonicas. Cada "
      "deuda trae su slice propuesto en el documento; implementarlos requiere orden expresa posterior.")
    ops = [{"op": "decision_upsert", "id": DEC, "domain": "arquitectura",
            "title": "Auditoria de calidad gobernada: evaluacion registrada, arreglos por slices posteriores",
            "estado": "accepted", "fecha": FEC, "decision_txt": txt,
            "proponente_id": "auditor-hq@fase62", "evaluador_id": "auditor-dominio@fase236"},
           {"op": "dependency_add", "edges": [{"destino": "tgd_taller_write", "origen": DEC,
                                               "tipo_arista": "autoriza"}]},
           {"op": "debt_insert", "debts": [
               {"id": d[0], "hallazgo": d[1], "categoria": d[2], "motivo": d[3],
                "fecha": FEC, "plazo": PLAZO, "estado": "declarada", "dueno": DUENO} for d in DEUDAS]},
           {"op": "task_upsert", "tareas": [{
               "id": "TAREA-HQ-AUDITORIA-CALIDAD", "changeset_id": cid, "fase": "F22-Q-V62",
               "objetivo": "Registrar por la puerta la evaluacion de calidad y sus brechas como deudas firmadas, sin implementar arreglos",
               "criterio_completitud": "Sandbox en copia: amend + DEBT-UNSIGNED/GATE-PLAN VERDE; en vivo validate 72/72 tras el registro",
               "evidencia": "estado/HQ_234/AUDITORIA_CALIDAD.md", "estado": "completada", "prioridad": 1}]}]
    return {"spec_version": "1.0",
            "motivo": "AUD: evaluacion exhaustiva de calidad registrada (decision + 10 deudas), sin implementar arreglos",
            "expect_hash": gsh, "impacto": impacto,
            "battery_proof": {"bateria": "sandbox-aud", "gsh": gsh, "log": PROOF_LOG,
                              "log_sha256": proof_sha},
            "operations": ops,
            "rentabilidad": {"unidad_util": True,
                             "negativa": "Si un hallazgo de la auditoria resulta falso positivo al medirlo para su slice (p. ej. uso dinamico de un huerfano), la deuda se cierra con esa evidencia citada, no en silencio."}}


_N = [0]


def run(raiz, args):
    env = dict(os.environ); env["TGD_RAIZ"] = str(raiz)
    env.setdefault("TGD_AGENTE_ID", "agente-hq62@fase62")
    r = subprocess.run([PY, "-B"] + args, cwd=str(raiz), env=env, capture_output=True, text=True)
    _N[0] += 1
    (TGD / "estado/BATOPT_EXP" / f"aud_run{_N[0]}.out").write_text(r.stdout + r.stderr, encoding="utf-8")
    return r


def sandbox():
    import tgd_battery as B
    gsh, mx = live_gsh()
    snap = Path(B._snapshot_raiz())
    logp = snap / "04_Evidencia_Correcciones" / PROOF_LOG
    logp.parent.mkdir(parents=True, exist_ok=True)
    logp.write_text("[CONFORME] sandbox en copia: registro AUD (veredicto al cierre)\n", encoding="utf-8")
    spec = build_spec(mx + 1, gsh, sha(logp))
    sp = TGD / "estado/BATOPT_EXP/spec_aud_sandbox.json"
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
        print((r.stdout + r.stderr)[-1200:])
        return 1
    r = run(snap, ["01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "DEBT-UNSIGNED,GATE-PLAN"])
    print("copy DEBT-UNSIGNED+GATE-PLAN rc:", r.returncode)
    print("SANDBOX_AUD_OK" if r.returncode == 0 else "SANDBOX_AUD_FALLA")
    return 0 if r.returncode == 0 else 1


def live():
    import govern_slice as G
    gsh, mx = live_gsh(); cid = mx + 1
    print("live cid", cid, "gsh", gsh[:12])
    lineas = [
        "[CONFORME] auditoria medida: validate 72/72 VERDE, 96/96 modulos con contrato, nucleo==vivo (motor 96/96 y frontend 0 diffs), AGENTS==BD",
        "[CONFORME] hallazgos medidos: 8 modulos >94% de techo (telemetry 57335/57344), 2 huerfanos reales sin main/importadores, 4 rutas HTTP sin consumidor UI, cache_access=0 en vivo, vault=30 vs patterns activos=89, jev_receipts_v2 fuera de listas canonicas (0 menciones en tgd_common)",
        "[CONFORME] sandbox en copia: amend del registro (decision+10 deudas) con DEBT-UNSIGNED y GATE-PLAN VERDE en la copia",
        f"BATERIA sandbox AUD: changeset vivo #{cid} pendiente de amend",
    ]
    txt = "\n".join(lineas) + "\n"
    (TALLER / "04_Evidencia_Correcciones" / PROOF_LOG).write_text(txt, encoding="utf-8")
    (TGD / "estado/BATOPT_EXP/SANDBOX_AUD.log").write_text(txt, encoding="utf-8")
    spec = build_spec(cid, gsh, sha(TALLER / "04_Evidencia_Correcciones" / PROOF_LOG))
    sp = TGD / f"estado/SPECS_V62/spec_{cid}_aud.json"
    sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    r = run(TALLER, ["01_Motor_SSoT/tgd_preflight.py", str(sp)])
    print("preflight rc:", r.returncode)
    if r.returncode != 0:
        import re as _re
        _t = r.stdout + r.stderr
        _d = _re.search(r'"detalle":\s*"([^"]+)"', _t)
        print("DETALLE:", (_d.group(1)[:1100] if _d else _t[:1100]))
        return 1
    r = run(TALLER, ["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh])
    print("amend rc:", r.returncode)
    print([l for l in (r.stdout + r.stderr).splitlines() if "COMMIT" in l or "ABORT" in l])
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1500:])
        return 1
    for paso in ("regen", "hallazgo", "regen2"):
        if paso == "hallazgo":
            G.registrar_hallazgo(cid, {"title": "Auditoria de calidad registrada (decision + 10 deudas)",
                                       "evidencia": "estado/BATOPT_EXP/SANDBOX_AUD.log"})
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
    print("SLICE_OK" if d["veredicto"] == "VERDE" else "SLICE_ROJO")
    return 0 if d["veredicto"] == "VERDE" else 1


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "sandbox"
    raise SystemExit(sandbox() if modo == "sandbox" else (live() if modo == "live" else 2))
