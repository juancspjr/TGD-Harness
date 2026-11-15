# -*- coding: utf-8 -*-
"""C2 · G1b: lote con techo 61440 en sandbox C2_lote + 5 negativas + sync + fit."""
import json, shutil, sqlite3, hashlib, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
P = R / "sandbox" / "C2_lote"
OUT = E / "C2_G1B_EVIDENCIA"; OUT.mkdir(parents=True, exist_ok=True)
if P.exists(): shutil.rmtree(P)
shutil.copytree(T, P)
print("copia:", P)

def patch(rel, old, new):
    p = P / rel; s = p.read_text(encoding="utf-8")
    assert old in s, f"no encontrado en {rel}: {old[:60]!r}"
    p.write_text(s.replace(old, new, 1), encoding="utf-8")

# modulos nuevos
shutil.copy2(R / "c2_tgd_capability_check.py", P / "01_Motor_SSoT" / "tgd_capability_check.py")
shutil.copy2(R / "c2_tgd_capability_registry.py", P / "01_Motor_SSoT" / "tgd_capability_registry.py")

# common: v12
patch("01_Motor_SSoT/tgd_common.py", "SCHEMA_VERSION_SOPORTADA = 11", "SCHEMA_VERSION_SOPORTADA = 12")
# contract_scan: cap por archivo
patch("01_Motor_SSoT/tgd_contract_scan.py",
      'LIMITES = {"limite_tamano": 57344, "limite_exports": 34, "limite_fanout": 8}',
      'LIMITES = {"limite_tamano": 57344, "limite_exports": 34, "limite_fanout": 8}\n'
      '# C2 (ADR-074): excepcion de techo para el dispatch de tgd_amend (precedente ADR-058)\n'
      'LIMITES_POR_ARCHIVO = {"tgd_amend.py": 61440}')
patch("01_Motor_SSoT/tgd_contract_scan.py",
      '"limite_tamano": LIMITES["limite_tamano"],',
      '"limite_tamano": LIMITES_POR_ARCHIVO.get(os.path.basename(ruta), LIMITES["limite_tamano"]),')
# telemetry: op
op = '''

def op_capability_upsert(cur, op):
    """C2 (ADR-074): siembra/actualiza el registro de capacidades y sus junctions.
    Op en tgd_telemetry por el techo de exports de tgd_amend (precedente #84/#97)."""
    import tgd_capability_registry as _reg
    for cap in op["capacidades"]:
        _reg.upsert(cur, cap)
    if op.get("criterios_estado"):
        _reg.sembrar_criterios(cur, op["criterios_estado"])
'''
p = P / "01_Motor_SSoT" / "tgd_telemetry.py"
p.write_text(p.read_text(encoding="utf-8") + op, encoding="utf-8")
# amend: registro + migracion
patch("01_Motor_SSoT/tgd_amend.py",
      'OPERACIONES["absorcion_cerrar"] = tgd_telemetry.op_absorcion_cerrar',
      'OPERACIONES["absorcion_cerrar"] = tgd_telemetry.op_absorcion_cerrar\n'
      '# C2 (ADR-074): registro de capacidades (op en telemetria por techo de exports)\n'
      'OPERACIONES["capability_upsert"] = tgd_telemetry.op_capability_upsert')
patch("01_Motor_SSoT/tgd_amend.py",
      "    _preparar_schema_v11(conn)",
      "    _preparar_schema_v11(conn)\n"
      "    import tgd_capability_registry as _reg_c2\n"
      "    _reg_c2.preparar_schema_v12(conn)")
# validate: import + extend
patch("01_Motor_SSoT/tgd_validate.py",
      "import tgd_diagnostic_check  # F22-Q-T04 (Q-T04-09): checks 45/46/47 práctica→gate C07 (límite F13)",
      "import tgd_diagnostic_check  # F22-Q-T04 (Q-T04-09): checks 45/46/47 práctica→gate C07 (límite F13)\n"
      "import tgd_capability_check  # C2 (ADR-074): checks CAP-01..05 (aditivos, límite F13)")
patch("01_Motor_SSoT/tgd_validate.py",
      "]\n\n\ndef main():",
      "]\n\nCHECKS.extend(tgd_capability_check.CHECKS_CAP)\n\n\ndef main():")
print("parches aplicados")

# seed
c1 = json.loads((E / "C1_CAPACIDADES.json").read_text(encoding="utf-8"))
c17 = json.loads((E / "C1_7_FORMAS.json").read_text(encoding="utf-8"))
ev = json.loads((E / "C1_EVIDENCIA.json").read_text(encoding="utf-8"))
DB = P / "02_Base_Datos" / "tgd_core.db"
c = sqlite3.connect(str(DB)); c.create_function("tgd_tx_valid", 1, lambda x: 1)
c.create_function("tgd_vista_ruta_valida", 1, lambda x: 1)
sys.path.insert(0, str(P / "01_Motor_SSoT"))
import tgd_capability_registry as REG
import tgd_capability_check as CHK
REG.preparar_schema_v12(c)
GSH = c.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
c.execute("INSERT OR REPLACE INTO ssot_meta VALUES ('CAPACIDADES_SIN_NEGATIVA_DESDE','#524')")
for x in c1["top_down"]:
    refs = ",".join(f"CAP:EXTRACTOR_{k}_STDLIB" for k in ("CSV","JSON","MARKDOWN")) if x["id"] == "C13" else None
    evsha = next((ev[s]["sha256"] for s in x.get("evidencia", []) if s in ev), None)
    REG.upsert(c.cursor(), {"id": x["id"], "nombre": x["nombre"], "capa": x["capa"], "adrs": x.get("adrs", []),
                            "estado": x["estado"], "funcional": x["funcional"], "evidencia": evsha,
                            "gsh_prueba": GSH, "ventana": x.get("ventana", ""),
                            "motivo_estado": (x.get("hueco") or "")[:200], "elements_ref": refs,
                            "criteria": x.get("criterios", []), "modules": x.get("modulos", []),
                            "ops": x.get("ops", []), "checks": x.get("checks", []),
                            "edges": [d for d in x.get("depende_de", []) if d.startswith("C")]})
REG.sembrar_criterios(c.cursor(), {f["code"]: [f["contraejemplo_estado"], f["contraejemplo_fuente"]] for f in c17["criterios"]})
c.commit()
print("seed: caps", c.execute("SELECT COUNT(*) FROM capabilities").fetchone()[0],
      "| criteria con estado", c.execute("SELECT COUNT(*) FROM criteria WHERE contraejemplo_estado IS NOT NULL").fetchone()[0])
c.close()

# test CAP checks
def ro():
    return sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
def rw():
    x = sqlite3.connect(str(DB)); x.create_function("tgd_tx_valid", 1, lambda z: 1)
    x.create_function("tgd_vista_ruta_valida", 1, lambda z: 1); return x
def log(name, txt):
    p = OUT / f"{name}.txt"; p.write_text(txt, encoding="utf-8")
    h = hashlib.sha256(txt.encode()).hexdigest(); print(f"--- {name} sha={h[:16]}")
    print("\n".join(txt.splitlines()[:6])); return h

res = {}
c = ro(); pos = [CHK.check_cap_01(c.cursor()), CHK.check_cap_02(c.cursor()), CHK.check_cap_03(c.cursor()),
                 CHK.check_cap_04(c.cursor()), CHK.check_cap_05(c.cursor())]; c.close()
res["positiva"] = {"ok": all(x[0] for x in pos), "checks": [{"ok": a, "detalle": b} for a, b in pos]}

# N1..N4
x = rw(); x.execute("INSERT OR REPLACE INTO capabilities VALUES ('CAP:FANTASMA','fantasma',2,'ninguno','SIN_JUEZ','AUSENTE',NULL,?,'','negativa CAP-01',NULL)", (GSH,)); x.commit(); x.close()
c = ro(); r1 = CHK.check_cap_01(c.cursor()); c.close()
x = rw(); x.execute("DELETE FROM capabilities WHERE id='CAP:FANTASMA'"); x.commit(); x.close()
res["N1"] = {"ok": not r1[0], "salida": r1[1]}
x = rw(); x.execute("UPDATE capabilities SET estado='COMPLETA' WHERE id='C04'"); x.commit(); x.close()
c = ro(); r2 = CHK.check_cap_02(c.cursor()); c.close()
x = rw(); x.execute("UPDATE capabilities SET estado='PARCIAL' WHERE id='C04'"); x.commit(); x.close()
res["N2"] = {"ok": not r2[0], "salida": r2[1]}
c = ro(); orig = c.execute("SELECT gsh_prueba, ventana FROM capabilities WHERE id='C11'").fetchone(); c.close()
x = rw(); x.execute("UPDATE capabilities SET gsh_prueba='c5e8ed8dfe1b3f5328cc1af6e8e6e40c5d477a2e8f53b811267e462d7789d112', ventana='' WHERE id='C11'"); x.commit(); x.close()
c = ro(); r3 = CHK.check_cap_03(c.cursor()); c.close()
x = rw(); x.execute("UPDATE capabilities SET gsh_prueba=?, ventana=? WHERE id='C11'", orig); x.commit(); x.close()
res["N3"] = {"ok": not r3[0], "salida": r3[1]}
x = rw(); x.execute("INSERT OR REPLACE INTO capabilities VALUES ('CAP:HUERFANA','huerfana',4,'ninguno','SIN_JUEZ','AUSENTE',NULL,?,'','negativa CAP-04',NULL)", (GSH,)); x.commit(); x.close()
c = ro(); r4 = CHK.check_cap_04(c.cursor()); c.close()
x = rw(); x.execute("DELETE FROM capabilities WHERE id='CAP:HUERFANA'"); x.commit(); x.close()
res["N4"] = {"ok": not r4[0], "salida": r4[1]}
# N5: spec post-ventana con criteria_insert de un criterio no ejecutado
fake = json.dumps({"spec_version": "1.0", "expect_hash": "x", "motivo": "N5 CAP-05",
                   "operations": [{"op": "criteria_insert", "criteria": [
                       {"code": "GRAPH_CYCLE", "decision_id": "ADR-004", "criterion": "x",
                        "severity": "bloqueante", "cotejo": "x"}]}]})
x = rw(); x.execute("INSERT OR REPLACE INTO changeset_spec (changeset_id, spec_sha256, spec_json) VALUES (600,?,?)",
                    (hashlib.sha256(fake.encode()).hexdigest(), fake)); x.commit(); x.close()
c = ro(); r5 = CHK.check_cap_05(c.cursor()); c.close()
x = rw(); x.execute("DELETE FROM changeset_spec WHERE changeset_id=600"); x.commit(); x.close()
res["N5"] = {"ok": not r5[0], "salida": r5[1]}
# limpia
c = ro(); limp = [CHK.check_cap_01(c.cursor()), CHK.check_cap_02(c.cursor()), CHK.check_cap_03(c.cursor()),
                  CHK.check_cap_04(c.cursor()), CHK.check_cap_05(c.cursor())]; c.close()
res["limpia"] = {"ok": all(x[0] for x in limp), "checks": [{"ok": a, "detalle": b} for a, b in limp]}
for k in ("positiva", "N1", "N2", "N3", "N4", "N5", "limpia"):
    log(k, json.dumps(res[k], ensure_ascii=False, indent=1))
res["veredicto"] = "VERDE" if all(res[k]["ok"] for k in ("positiva", "N1", "N2", "N3", "N4", "N5", "limpia")) else "ROJO"

# sync + verify en la copia
def run(args):
    r = subprocess.run(["python", "-B"] + args, cwd=str(P), capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=900)
    return r.returncode, (r.stdout or "") + (r.stderr or "")
rc, out = run(["01_Motor_SSoT/tgd_contract_scan.py", "--sincronizar"]); log("sync", out[-2000:])
rv, out2 = run(["01_Motor_SSoT/tgd_contract_scan.py", "--verificar"]); log("verify", out2[-2000:])
res["sync"] = {"exit": rc, "verify_exit": rv, "verify_tail": out2.strip().splitlines()[-2:]}
# py_compile
mods = ["01_Motor_SSoT/tgd_capability_check.py", "01_Motor_SSoT/tgd_capability_registry.py",
        "01_Motor_SSoT/tgd_telemetry.py", "01_Motor_SSoT/tgd_amend.py", "01_Motor_SSoT/tgd_validate.py",
        "01_Motor_SSoT/tgd_common.py", "01_Motor_SSoT/tgd_contract_scan.py"]
comp = []
for m in mods:
    r = subprocess.run(["python", "-B", "-m", "py_compile", m], cwd=str(P), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    comp.append({"archivo": m, "exit": r.returncode, "stderr": (r.stderr or "")[:120]})
res["py_compile"] = comp
# sizes vs caps (contratos de la copia tras sync)
x = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True); x.row_factory = sqlite3.Row
sizes = []
for m in mods:
    r = x.execute("SELECT limite_tamano FROM contracts WHERE ruta_archivo=?", (f"../{m}",)).fetchone()
    size = (P/m).stat().st_size
    sizes.append({"archivo": m, "bytes": size, "cap": r["limite_tamano"] if r else None,
                  "headroom": (r["limite_tamano"]-size) if r else None, "cabe": bool(r and size <= r["limite_tamano"])})
x.close()
res["tamanos"] = sizes
# validate: capturar CAP + ROJOs
rv2, out3 = run(["01_Motor_SSoT/tgd_validate.py"]); log("validate", out3[-4000:])
lines = out3.splitlines()
res["validate"] = {"exit": rv2,
                   "cap": [l.strip() for l in lines if l.startswith(("[VERDE] CAP", "[ROJO] CAP"))],
                   "rojos": [l.split()[1] for l in lines if l.startswith("[ROJO]")],
                   "veredicto": next((l for l in lines if l.startswith("VEREDICTO")), None)}
(E / "C2_G1B_RESULTADO.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("VEREDICTO G1b:", res["veredicto"])
print("sync:", res["sync"])
print("tamanos:", [(s["archivo"].split("/")[-1], s["bytes"], s["cap"], s["cabe"]) for s in sizes])
print("validate CAP:", res["validate"]["cap"])
print("validate ROJOs:", res["validate"]["rojos"], "|", res["validate"]["veredicto"])
