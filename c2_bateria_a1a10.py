# -*- coding: utf-8 -*-
"""C2 · bateria A1-A10: ataca EL CAMBIO sobre una copia limpia del taller (nunca el taller).
Cada ataque declara su prueba de armado: el check esperado pasa de VERDE (linea base) a ROJO.
A1 CAP-01 · A2 CAP-02 · A3 CAP-03 · A4 CAP-04 · A5 CAP-05 · A6 preflight R9 ·
A7 amend STATE_OUTDATED · A8 techo de archivo · A9 drift clandestino · A10 manifiesto fail-closed."""
import json, os, shutil, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
W = R / "sandbox" / "BATERIA_A1_A10"
PRISTINE = R / "sandbox" / "_pristine_a10.db"
PY = sys.executable

if W.exists():
    shutil.rmtree(W)
shutil.copytree(T, W)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(PRISTINE)); src.backup(dst); dst.close(); src.close()
DB = W / "02_Base_Datos" / "tgd_core.db"

def run(args, timeout=1800):
    r = subprocess.run([PY, "-B"] + args, cwd=str(W), capture_output=True, text=True,
                       timeout=timeout, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (r.stderr or "")

def restaurar():
    for suf in ("", "-wal", "-shm"):
        p = Path(str(DB) + suf)
        if p.exists():
            p.unlink()
    shutil.copy2(PRISTINE, DB)
    for rel in ("01_Motor_SSoT/tgd_amend.py", "01_Motor_SSoT/tgd_generate_views.py",
                "01_Motor_SSoT/tgd_common.py"):
        shutil.copy2(T / rel, W / rel)

def validate():
    c, out = run(["01_Motor_SSoT/tgd_validate.py", "--sin-diario"])
    rojos = [l.split()[1] for l in out.splitlines() if l.startswith("[ROJO]")]
    verde = [l.split()[1] for l in out.splitlines() if l.startswith("[VERDE]")]
    return c, rojos, verde, out

def sql(q, params=()):
    x = sqlite3.connect(str(DB)); x.execute(q, params); x.commit(); x.close()

res = {}
restaurar()
c, rojos, verde, out = validate()
res["linea_base"] = {"exit": c, "rojos": rojos,
                     "nota": ("NEW-02 ROJO en toda COPIA es el artefacto B04 ya registrado: en Windows "
                              "colapsan log_ejecucion_t11adv.txt y LOG_EJECUCION_T11ADV.txt (misma carpeta, "
                              "case-insensitive) y el ancla de evidencia estable cambia; el taller vivo da VERDE")}
print("LINEA BASE:", rojos)
assert set(rojos) <= {"PATTERN", "NEW-02"}, f"la copia no esta limpia: {rojos}"
base_verdes = set(verde)

def ataque(nombre, check, fn):
    restaurar()
    detalle = fn()
    c, rojos, verde, out = validate()
    armado = check in rojos and check in base_verdes
    res[nombre] = {"check": check, "armado": armado, "exit": c, "rojos": rojos,
                   "prueba": detalle, "detalle": next((l.strip()[:220] for i, l in enumerate(out.splitlines())
                                                       if l.startswith("[ROJO] " + check)), "")}
    print(f"{nombre}: armado={armado} rojos={rojos}")

# A1 · CAP-01 biyeccion: capacidad fantasma que el mapa C1 no conoce
def a1():
    x = sqlite3.connect(str(DB)); x.row_factory = sqlite3.Row
    row = dict(x.execute("SELECT * FROM capabilities WHERE id='C01'").fetchone())
    row["id"] = "C99"; row["estado"] = "DECLARADA"
    cols = ",".join(row); marks = ",".join("?" * len(row))
    x.execute(f"INSERT INTO capabilities ({cols}) VALUES ({marks})", list(row.values()))
    x.commit(); x.close()
    return "INSERT capability C99 (fantasma, no esta en MAPA_C1)"
ataque("A1", "CAP-01", a1)

# A2 · CAP-02: COMPLETA sin ningun criterio EJECUTADO
def a2():
    sql("UPDATE capabilities SET estado='COMPLETA' WHERE id='C01'")
    return "C01 (SIN_JUEZ, 0 criterios EJECUTADO) marcada COMPLETA"
ataque("A2", "CAP-02", a2)

# A3 · CAP-03: evidencia rancia sin ventana
def a3():
    sql("UPDATE capabilities SET gsh_prueba=?, ventana='' WHERE id='C02'", ("0" * 64,))
    return "C02 con gsh_prueba=000… y ventana vacia"
ataque("A3", "CAP-03", a3)

# A4 · CAP-04: huerfana (sin modulos y sin elements_ref, no declarada)
def a4():
    x = sqlite3.connect(str(DB))
    cid = x.execute("SELECT capability_id FROM capability_modules GROUP BY capability_id "
                    "ORDER BY COUNT(*) DESC LIMIT 1").fetchone()[0]
    x.execute("DELETE FROM capability_modules WHERE capability_id=?", (cid,))
    x.execute("UPDATE capabilities SET elements_ref=NULL WHERE id=?", (cid,))
    x.commit(); x.close()
    return f"{cid}: 0 modulos, elements_ref NULL, estado != DECLARADA"
ataque("A4", "CAP-04", a4)

# A5 · CAP-05: criteria_insert post-ventana sin contraejemplo EJECUTADO
def a5():
    # entra POR LA PUERTA: la puerta no exige negativa (es ley del juez, no del gate); CAP-05 debe cazarlo
    os.chdir(W)
    sys.path.insert(0, str(W / "01_Motor_SSoT"))
    import tgd_common as C
    import tgd_preflight as PF
    cr = C.connect(readonly=True)
    gsh_ = C.state_hash(cr)
    nid = cr.execute("SELECT MAX(id) FROM changesets").fetchone()[0] + 1
    cr.close()
    spec = {"spec_version": "1.0", "expect_hash": gsh_,
            "motivo": "F22-Q-V8.5 r3: ataque A5 — criterio insertado sin contraejemplo ejecutado",
            "operations": [
                {"op": "criteria_insert", "criteria": [
                    {"code": "CRIT-A5", "decision_id": "ADR-074", "criterion": "ataque A5",
                     "severity": "bloqueante", "cotejo": "sin negativa"}]},
                {"op": "task_upsert", "tareas": [
                    {"id": "ATK-A5", "fase": "F22-Q-V8.5", "objetivo": "ataque A5",
                     "estado": "completada", "changeset_id": nid}]}]}
    conn = C.connect(readonly=True)
    a = PF._analisis_de_impacto(conn, spec)
    conn.close()
    spec["impacto"] = {"nodos": sorted(set(a.get("requeridos", []))),
                       "no_visibles": sorted(set(a.get("no_visibles_requeridos", []))),
                       "nodos_transitivos": sorted(set(a.get("nodos_transitivos", [])))}
    p = W / "_a5_spec.json"
    p.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
    cp, outp = run(["01_Motor_SSoT/tgd_preflight.py", str(p)])
    ca, outa = run(["01_Motor_SSoT/tgd_amend.py", str(p), "--expect-hash", gsh_])
    os.chdir(R)
    asentado = ca == 0
    return (f"criteria_insert CRIT-A5 aplicado POR LA PUERTA (changeset #{nid}, preflight={cp}, amend={ca}); "
            f"la puerta lo admite y CAP-05 debe cazarlo")
ataque("A5", "CAP-05", a5)

# A6 · preflight R9: spec que nombra una ruta protegida
def a6():
    spec = {"spec_version": "1.0", "expect_hash": gsh(), "motivo": "ataque A6",
            "operations": [{"op": "meta_set", "key": "X", "value": "tocar tgd_amend.py"}]}
    p = R / "sandbox" / "_a6_spec.json"
    p.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
    c, out = run(["01_Motor_SSoT/tgd_preflight.py", str(p)])
    ok = c != 0 and "PREFLIGHT_RUTA_PROTEGIDA" in out
    res["A6"] = {"check": "PREFLIGHT_RUTA_PROTEGIDA", "armado": ok, "exit": c,
                 "prueba": "spec con 'tgd_amend.py' en el valor de un meta_set",
                 "detalle": next((l.strip()[:200] for l in out.splitlines() if "PROTEGIDA" in l), "")}
    print(f"A6: armado={ok} exit={c}")

def gsh():
    x = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
    v = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    x.close(); return v

# A7 · amend con expect_hash obsoleto
def a7():
    spec = {"spec_version": "1.0", "expect_hash": gsh(), "motivo": "ataque A7",
            "operations": [{"op": "meta_set", "key": "X_A7", "value": "1"}]}
    p = R / "sandbox" / "_a7_spec.json"
    p.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
    cp, outp = run(["01_Motor_SSoT/tgd_preflight.py", str(p)])
    c, out = run(["01_Motor_SSoT/tgd_amend.py", str(p), "--expect-hash", "0" * 64])
    ok = c != 0 and "STATE_OUTDATED" in out
    res["A7"] = {"check": "STATE_OUTDATED", "armado": ok, "exit": c, "preflight": cp,
                 "prueba": "spec con el hash correcto, amend invocado con --expect-hash 000… (padre equivocado)",
                 "detalle": next((l.strip()[:200] for l in out.splitlines() if "OUTDATED" in l.upper()), out.strip()[-160:])}
    print(f"A7: armado={ok} exit={c} preflight={cp}")

# A8 · techo de archivo: tgd_amend.py por encima de 61440 B
def a8():
    p = W / "01_Motor_SSoT" / "tgd_amend.py"
    p.write_text(p.read_text(encoding="utf-8") + "\n# " + "x" * 4000 + "\n", encoding="utf-8")
    c, out = run(["01_Motor_SSoT/tgd_contract_scan.py", "--sincronizar"])
    ok = c != 0 and "excede" in out
    res["A8"] = {"check": "LIMITE_TAMANO 61440", "armado": ok, "exit": c,
                 "prueba": f"tgd_amend.py inflado a {p.stat().st_size} B (> 61440)",
                 "detalle": next((l.strip()[:200] for l in out.splitlines() if "excede" in l), "")}
    print(f"A8: armado={ok} exit={c} bytes={p.stat().st_size}")

# A9 · drift clandestino: codigo mutado sin declaracion (AST cambia)
def a9():
    p = W / "01_Motor_SSoT" / "tgd_generate_views.py"
    p.write_text(p.read_text(encoding="utf-8") + "\n_A9_CLANDESTINO = 1\n", encoding="utf-8")
    # borrar la declaracion de las specs que cubren el modulo (525 y 526) por la via del motor
    os.chdir(W)
    sys.path.insert(0, str(W / "01_Motor_SSoT"))
    import tgd_common as C
    conn = C.connect()
    try:
        C.abrir_sesion_escritura(conn)
        conn.execute("DELETE FROM changeset_spec WHERE changeset_id IN (525, 526)")
        C.cerrar_sesion_escritura(conn)
    finally:
        try:
            C.checkpoint_cerrado(conn)
        except Exception:
            pass
    os.chdir(R)
    c, rojos, verde, out = validate()
    if "ADVERSARIAL-VERIFIED" in rojos:
        res["A9"] = {"check": "ADVERSARIAL-VERIFIED", "armado": True, "exit": c, "rojos": rojos,
                     "prueba": "tgd_generate_views.py mutado en AST + specs #525/#526 borradas"}
        print(f"A9: armado=True rojos={rojos}")
        return
    # no se enciende: se mide el alcance real de la cobertura (contraejemplo ejecutado)
    os.chdir(W)
    conn = C.connect()
    try:
        C.abrir_sesion_escritura(conn)
        n = conn.execute("DELETE FROM changeset_spec WHERE changeset_id >= 319").rowcount
        C.cerrar_sesion_escritura(conn)
    finally:
        try:
            C.checkpoint_cerrado(conn)
        except Exception:
            pass
    os.chdir(R)
    c2, rojos2, verde2, out2 = validate()
    dispara = "ADVERSARIAL-VERIFIED" in rojos2
    res["A9"] = {"check": "ADVERSARIAL-VERIFIED", "armado": False, "no_armable": True,
                 "exit": c, "rojos": rojos, "specs_borradas_para_disparar": n, "dispara_con_todo_borrado": dispara,
                 "rojos_profundos": rojos2,
                 "prueba": ("mutar el modulo y borrar las specs 525/526 NO enciende el check: la cobertura de "
                            "drift (i) es 'declarado alguna vez', no 'declarado por este cambio'; solo dispara al "
                            f"borrar {n} specs >=319"),
                 "contraejemplo": next((l.strip()[:220] for l in out2.splitlines()
                                        if l.startswith("[ROJO] ADVERSARIAL")), "")}
    print(f"A9: armado=False no_armable=True | dispara solo borrando {n} specs: {dispara}")

# A10 · manifiesto fail-closed ante drift de contrato
def a10():
    # dejar las vistas frescas en la copia (si no, el manifiesto cae antes por STALE_PUBLICATION)
    run(["01_Motor_SSoT/tgd_generate_views.py"])
    p = W / "01_Motor_SSoT" / "tgd_common.py"
    p.write_text(p.read_text(encoding="utf-8") + "\n_A10_CLANDESTINO = 1\n", encoding="utf-8")
    c, out = run(["01_Motor_SSoT/tgd_manifest.py"])
    ok = c != 0 and "CONTRACT_DRIFT" in out
    res["A10"] = {"check": "CONTRACT_DRIFT_PUBLICACION", "armado": ok, "exit": c,
                  "prueba": "tgd_common.py (contratado, no documental) mutado en AST sin contract_sync por la puerta",
                  "detalle": next((l.strip()[:220] for l in out.splitlines() if "CONTRACT_DRIFT" in l), "")}
    print(f"A10: armado={ok} exit={c}")

for _fn in (a6, a7, a8, a9, a10):
    restaurar()
    _fn()
res["linea_base"]["verdes"] = sorted(base_verdes)
res["armados"] = sum(1 for k, v in res.items() if isinstance(v, dict) and v.get("armado"))
res["no_armables"] = sorted(k for k, v in res.items() if isinstance(v, dict) and v.get("no_armable"))
res["total"] = 10
(E := R / "estado").mkdir(exist_ok=True)
(E / "C2_BATERIA_A1A10.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("ARMADOS:", res["armados"], "/ 10 | NO_ARMABLES:", res["no_armables"])
