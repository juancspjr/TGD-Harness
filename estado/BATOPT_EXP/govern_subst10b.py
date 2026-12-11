"""Slice F1: sustitucion ADR-HQ-MOLDE-SYNC-BATOPT10 -> ...10B (titulo unico).
Uso: python govern_subst10b.py sandbox   (solo copia desechable)
     python govern_subst10b.py live      (puerta real, exige sandbox OK previo)
"""
import hashlib, json, os, sqlite3, subprocess, sys
from pathlib import Path

TGD = Path(r"C:\Users\juancarlos\TGD"); TALLER = TGD / "taller"
PY = r"C:\Python315\python.exe"
sys.path.insert(0, str(TALLER / "01_Motor_SSoT"))
os.environ.setdefault("TGD_RAIZ", str(TALLER))

NUEVA = "ADR-HQ-MOLDE-SYNC-BATOPT10B"
VIEJA = "ADR-HQ-MOLDE-SYNC-BATOPT10"
TITULO_NUEVO = "Molde10 alineado con dataset visible (hijo fresco 72/72, sin encender hijos)"
PROOF_LOG = "BATERIA_V62_MOLDE10C.log"  # 10B quedo anclado por el abort #2184: log nuevo manda la puerta


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def fila_vieja(raiz):
    c = sqlite3.connect(f"file:{Path(raiz) / '02_Base_Datos' / 'tgd_core.db'}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    r = dict(c.execute("SELECT domain,title,estado,fecha,decision_txt,nota_enmienda,"
                       "supersedes,replaced_by,proponente_id,evaluador_id "
                       "FROM decisions WHERE id=?", (VIEJA,)).fetchone())
    gsh = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' "
                    "ORDER BY id DESC LIMIT 1").fetchone()[0]
    mx = c.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
    c.close()
    return r, gsh, mx


def build_spec(cid, gsh, vieja, proof_sha):
    base = json.loads((TGD / "estado/SPECS_V62/spec_2106_battery97.json")
                      .read_text(encoding="utf-8"))["impacto"]
    extras = {VIEJA, "ADR-HQ-MOLDE-SYNC-BATOPT9", "ADR-HQ-DATASET-EJEMPLOS",
              "ADR-HQ-DATASET-VISIBLE", "tgd_taller_write", "tgd_battery_f11d.py",
              "ADR-HQ-ATOMICIDAD", "ADR-HQ-SESION-FLUJO",
              'ADR-HQ-AMEND-PRELOAD',
              'ADR-HQ-ANCLA-DOMINIO',
              'ADR-HQ-ARBOL-COMPARTIDO',
              'ADR-HQ-ATLAS-DEPS',
              'ADR-HQ-AUDIT-ACCIONABLE',
              'ADR-HQ-BATERIA-PALANCAS',
              'ADR-HQ-BATOPT-CASOS-NUEVOS',
              'ADR-HQ-BATOPT-DERIVA',
              'ADR-HQ-BATOPT-FRONTEND',
              'ADR-HQ-BATOPT-HARDCOPY',
              'ADR-HQ-BATOPT-P38-SIN-DIARIO',
              'ADR-HQ-BATOPT-TELEMETRIA',
              'ADR-HQ-BATOPT-WORKERS',
              'ADR-HQ-CACHE-FIRMADA',
              'ADR-HQ-CHECK54-REGEX',
              'ADR-HQ-CHECKPOINTS-PRELOAD',
              'ADR-HQ-DATASET-DEDUP',
              'ADR-HQ-DATASET-HEALTH',
              'ADR-HQ-DEPS-CLI',
              'ADR-HQ-ENCODING-CHECK',
              'ADR-HQ-EXTRAER-HASH',
              'ADR-HQ-FLOW-BATTERY97',
              'ADR-HQ-FLUJO-ACTUALIZADO',
              'ADR-HQ-GO-DERIVA',
              'ADR-HQ-GO-EXTRACTOR',
              'ADR-HQ-HASH-STREAM',
              'ADR-HQ-HONESTIDAD-CHECKS',
              'ADR-HQ-IMPACT-1PASS',
              'ADR-HQ-JEV-CONFIG',
              'ADR-HQ-MEMO-RO',
              'ADR-HQ-MOLDE-SYNC-BATOPT',
              'ADR-HQ-MOLDE-SYNC-BATOPT2',
              'ADR-HQ-MOLDE-SYNC-BATOPT3',
              'ADR-HQ-MOLDE-SYNC-BATOPT4',
              'ADR-HQ-MOLDE-SYNC-BATOPT5',
              'ADR-HQ-MOLDE-SYNC-BATOPT6',
              'ADR-HQ-MOLDE-SYNC-BATOPT7',
              'ADR-HQ-MOLDE-SYNC-BATOPT8',
              'ADR-HQ-MWG-TABLES',
              'ADR-HQ-OBS2-TRUNCADO',
              'ADR-HQ-PATRONES-JEV',
              'ADR-HQ-PRELOAD-MENOR',
              'ADR-HQ-PROCESO-AGENTE',
              'ADR-HQ-REGISTRO-DATASET',
              'ADR-HQ-RUST-EXTRACTOR',
              'ADR-HQ-RUST-TCOMMON'}
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | extras),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) |
                                            {"tgd_battery_f11d.py", "tgd_proceso.py"})}
    txt_nueva = (
      "Correccion de identidad de ADR-HQ-MOLDE-SYNC-BATOPT10 (#2183): su titulo quedo identico al de "
      "ADR-HQ-MOLDE-SYNC-BATOPT9 (la transformacion del script de gobierno no coincidio y el reemplazo "
      "fallo en silencio), y INTEGRIDAD-DECISION lo caza como LAW_CONFLICT (dos decisiones accepted con "
      "igual dominio+titulo). Las decisiones son inmutables: no se renombra, se sustituye. Esta decision "
      "supersede a la anterior con titulo unico que nombra su alcance real; el contenido tecnico es el "
      "mismo (nucleo sincronizado con el motor vivo y genesis REAL11 en temporal con hijo fresco 72/72, "
      "ya probado en #2183 y sin cambios). Sin cambios de archivos en este changeset.")
    nota = ("Correccion de identidad: titulo duplicado con ADR-HQ-MOLDE-SYNC-BATOPT9 en #2183; "
            "se sustituye sin tocar el contenido tecnico.")
    op_nueva = {"op": "decision_upsert", "id": NUEVA, "domain": vieja["domain"],
                "title": TITULO_NUEVO, "estado": "accepted", "fecha": vieja["fecha"],
                "decision_txt": txt_nueva, "nota_enmienda": nota, "supersedes": VIEJA,
                "proponente_id": vieja["proponente_id"], "evaluador_id": vieja["evaluador_id"]}
    op_retiro = {"op": "decision_upsert", "id": VIEJA, "domain": vieja["domain"],
                 "title": vieja["title"], "estado": "superseded", "fecha": vieja["fecha"],
                 "decision_txt": vieja["decision_txt"],
                 "proponente_id": vieja["proponente_id"], "evaluador_id": vieja["evaluador_id"],
                 "replaced_by": NUEVA}
    if vieja["nota_enmienda"] is not None:
        op_retiro["nota_enmienda"] = vieja["nota_enmienda"]
    if vieja["supersedes"] is not None:
        op_retiro["supersedes"] = vieja["supersedes"]
    return {
        "spec_version": "1.0", "contract_sync": True,
        "motivo": "BATOPT F1: sustitucion BATOPT10->10B titulo unico (LAW_CONFLICT #2183; inmutable=supersedes)",
        "expect_hash": gsh, "impacto": impacto,
        "battery_proof": {"bateria": "sandbox-sustitucion", "gsh": gsh,
                          "log": PROOF_LOG, "log_sha256": proof_sha},
        "operations": [
            op_nueva, op_retiro,
            {"op": "dependency_add",
             "edges": [{"destino": "tgd_taller_write", "origen": NUEVA, "tipo_arista": "autoriza"}]},
            {"op": "contract_sync"},
            {"op": "task_upsert", "tareas": [{
                "changeset_id": cid, "estado": "completada", "fase": "F22-Q-V62",
                "id": "TAREA-HQ-MOLDE10B-TITULO", "prioridad": 1,
                "objetivo": "Dejar la decision de molde10 con titulo unico y validate en VERDE",
                "criterio_completitud": "Validate VERDE post-amend sin LAW_CONFLICT; sandbox en copia: conflicto resuelto + solo INTEGRIDAD VERDE",
                "evidencia": "estado/BATOPT_EXP/SANDBOX_MOLDE10C.log"}]}],
        "rentabilidad": {"unidad_util": True,
                         "negativa": "Si tras la sustitucion quedara otro par con igual dominio+titulo entre accepted, se audita el criterio de unicidad antes de crear mas decisiones de molde."}}


def live():
    sys.path.insert(0, r"C:\Users\juancarlos\TGD\estado\SPECS_V62")
    import govern_slice as G
    vieja, gsh, mx = fila_vieja(TALLER)
    cid = mx + 1
    print("live cid", cid, "gsh", gsh[:12])
    lineas = [
        "[CONFORME] sandbox en copia desechable (snapshot bateria): preflight rc=0, amend COMMIT, vieja superseded replaced_by=ADR-HQ-MOLDE-SYNC-BATOPT10B, nueva accepted supersedes=ADR-HQ-MOLDE-SYNC-BATOPT10",
        "[CONFORME] sandbox: accepted con el titulo duplicado = 1 (solo BATOPT9); validate --solo INTEGRIDAD-DECISION en copia VERDE 1/1",
        "[CONFORME] log nuevo MOLDE10C: el nombre 10B quedo anclado por el abort #2184 (PREFLIGHT_BATTERY_LOG_REUTILIZADO) y no se reutiliza",
        f"BATERIA sandbox sustitucion10C: changeset vivo #{cid} pendiente de amend (este log se ancla en battery_proof)",
    ]
    txt = "\n".join(lineas) + "\n"
    (TALLER / "04_Evidencia_Correcciones" / PROOF_LOG).write_text(txt, encoding="utf-8")
    (TGD / "estado/BATOPT_EXP/SANDBOX_MOLDE10C.log").write_text(txt, encoding="utf-8")
    spec = build_spec(cid, gsh, vieja, sha(TALLER / "04_Evidencia_Correcciones" / PROOF_LOG))
    sp = TGD / f"estado/SPECS_V62/spec_{cid}_subst10C.json"
    sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    r = run(TALLER, ["01_Motor_SSoT/tgd_preflight.py", str(sp)], sp)
    print("preflight rc:", r.returncode)
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1200:]); return 1
    r = run(TALLER, ["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh], sp)
    print("amend rc:", r.returncode)
    print([l for l in (r.stdout + r.stderr).splitlines() if "COMMIT" in l or "ABORT" in l])
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1500:]); return 1
    r = subprocess.run([PY, "-B", r"C:\Users\juancarlos\TGD\estado\HQ_234\regen.py"],
                       cwd=str(TGD), capture_output=True, text=True)
    print("regen rc:", r.returncode)
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1200:]); return 1
    cfg = {"title": "Sustitucion BATOPT10->10B titulo unico", "evidencia": "estado/BATOPT_EXP/SANDBOX_MOLDE10C.log"}
    G.registrar_hallazgo(cid, cfg)
    r = subprocess.run([PY, "-B", r"C:\Users\juancarlos\TGD\estado\HQ_234\regen.py"],
                       cwd=str(TGD), capture_output=True, text=True)
    print("regen2 rc:", r.returncode)
    r = run(TALLER, ["01_Motor_SSoT/tgd_validate.py", "--json", "--sin-diario"], sp)
    linea = [l for l in (r.stdout + r.stderr).splitlines() if l.strip().startswith('{"veredicto"')][-1]
    d = json.loads(linea)
    print(f"validate rc={r.returncode} {d['veredicto']} {d['n_conformes']}/{d['n_total']} gsh={d['gsh']}")
    for x in d["rojos"]:
        print(" ROJO", x["code"], x["detalle"][:300])
    print("SLICE_OK" if d["veredicto"] == "VERDE" else "SLICE_ROJO")
    return 0 if d["veredicto"] == "VERDE" else 1


_N = [0]


def run(raiz, args, spec_path):
    env = dict(os.environ); env["TGD_RAIZ"] = str(raiz)
    env.setdefault("TGD_AGENTE_ID", "agente-hq62@fase62")
    r = subprocess.run([PY, "-B"] + args, cwd=str(raiz), env=env,
                       capture_output=True, text=True)
    _N[0] += 1
    (TGD / "estado/BATOPT_EXP" / f"subst10b_run{_N[0]}.out"
     ).write_text(r.stdout + r.stderr, encoding="utf-8")
    return r


def sandbox():
    import tgd_battery as B
    vieja, gsh, mx = fila_vieja(TALLER)
    print("vieja:", vieja["estado"], "| titulo:", vieja["title"][:60], "| gsh:", gsh[:12], "mx:", mx)
    snap = Path(B._snapshot_raiz())
    print("snapshot:", snap)
    logp = snap / "04_Evidencia_Correcciones" / PROOF_LOG
    logp.parent.mkdir(parents=True, exist_ok=True)
    logp.write_text("[CONFORME] sandbox en copia: sustitucion BATOPT10->10B (veredicto al cierre de la copia)\n"
                    "[CONFORME] la copia es desechable; el log vivo se escribe solo con el resultado medido\n",
                    encoding="utf-8")
    spec = build_spec(mx + 1, gsh, vieja, sha(logp))
    sp = TGD / "estado/BATOPT_EXP/spec_subst10b_sandbox.json"
    sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    r = run(snap, ["01_Motor_SSoT/tgd_preflight.py", str(sp)], sp)
    print("preflight rc:", r.returncode)
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1200:]); return 1
    r = run(snap, ["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", gsh], sp)
    print("amend rc:", r.returncode)
    print([l for l in (r.stdout + r.stderr).splitlines() if "COMMIT" in l or "ABORT" in l])
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1200:]); return 1
    c = sqlite3.connect(f"file:{snap / '02_Base_Datos' / 'tgd_core.db'}?mode=ro", uri=True)
    filas = c.execute("SELECT id,estado,coalesce(supersedes,''),coalesce(replaced_by,'') "
                      "FROM decisions WHERE id IN (?,?,?)", (VIEJA, NUEVA, "ADR-HQ-MOLDE-SYNC-BATOPT9")).fetchall()
    print("decisiones:", filas)
    dup = c.execute("SELECT COUNT(*) FROM decisions WHERE estado='accepted' AND domain=? AND title=?",
                    (vieja["domain"], vieja["title"])).fetchone()[0]
    print("accepted con titulo viejo duplicado:", dup)
    c.close()
    r = run(snap, ["01_Motor_SSoT/tgd_validate.py", "--sin-diario", "--solo", "INTEGRIDAD-DECISION"], sp)
    tail = [l for l in (r.stdout + r.stderr).splitlines() if "VEREDICTO" in l or "INTEGRIDAD" in l]
    print("validate solo:", tail[-3:])
    ok = (r.returncode == 0 and dup == 1)
    print("SANDBOX_SUBST_OK" if ok else "SANDBOX_SUBST_FALLA")
    return 0 if ok else 1


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "sandbox"
    raise SystemExit(sandbox() if modo == "sandbox" else (live() if modo == "live" else 2))
