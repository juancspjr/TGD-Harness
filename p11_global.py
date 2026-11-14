# -*- coding: utf-8 -*-
"""P11 · sandbox global con el lote P01-P10 unido. Ataque como sistema, kill/resume, A==B, validate x2.
MODO_AUTONOMO_SEGURO: solo copia desechable. La llave se hereda del entorno (no se lee).
"""
import subprocess, shutil, json, hashlib, sqlite3, time
from pathlib import Path

ROOT = Path(r"C:\Users\juancarlos\TGD")
TALLER = ROOT / "taller"
SB = ROOT / "sandbox"
EV = ROOT / "evidencias" / "P11"; EV.mkdir(parents=True, exist_ok=True)
dst = SB / "P11"
if dst.exists(): shutil.rmtree(dst)
shutil.copytree(TALLER, dst)

def run(args, timeout=400):
    r = subprocess.run(["python", "-B"] + args, cwd=str(dst), capture_output=True, text=True,
                       timeout=timeout, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or ""), (r.stderr or "")

def patch(rel, old, new):
    p = dst / rel
    s = p.read_text(encoding="utf-8")
    assert old in s, f"no encontrado en {rel}: {old[:50]!r}"
    p.write_text(s.replace(old, new, 1), encoding="utf-8")
    return hashlib.sha256(p.read_bytes()).hexdigest()

def defectos():
    c = sqlite3.connect(f"file:{(dst/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
    n = c.execute("SELECT COUNT(*) FROM defect_log").fetchone()[0]; c.close(); return n

res = {"parches": {}}

# P01 · separador Windows en contract_scan
res["parches"]["P01_contract_scan"] = patch("01_Motor_SSoT/tgd_contract_scan.py",
 '''    huerfanos = set(almacenados) - {os.path.relpath(r, os.path.dirname(C.DB_PATH))
                                    for r in archivos_motor(directorio)}''',
 '''    huerfanos = set(almacenados) - {os.path.relpath(r, os.path.dirname(C.DB_PATH)).replace(os.sep, "/")
                                    for r in archivos_motor(directorio)}''')

# P02 · router: guard para flujo no clasificable con --json
res["parches"]["P02_router"] = patch("06_Herramientas_Auditor/tgd_router_intencion.py",
 '''    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    else:''',
 '''    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
        if r["flujo"] is None:
            return 1
    else:''')

# P03 · validate --sin-diario (early-exit antes de escribir)
res["parches"]["P03_validate"] = patch("01_Motor_SSoT/tgd_validate.py",
 "    C.cerrar_lector(conn)\n    # Event sourcing: la observación queda en el diario (fuera del hash de estado).",
 "    C.cerrar_lector(conn)\n    if \"--sin-diario\" in sys.argv:\n        print(\"[MEDICION] --sin-diario: diario no escrito (defect_log intacto)\")\n        sys.exit(0 if veredicto == \"VERDE\" else 1)\n    # Event sourcing: la observación queda en el diario (fuera del hash de estado).")

# P04 · pattern hardening
res["parches"]["P04_arbiter_a"] = patch("01_Motor_SSoT/tgd_pattern_arbiter.py",
 "    n_ops = 0\n    for cs_id, spec_s in cur.execute(",
 "    n_ops = 0\n    n_unidades = 0\n    for cs_id, spec_s in cur.execute(")
res["parches"]["P04_arbiter_b"] = patch("01_Motor_SSoT/tgd_pattern_arbiter.py",
 "        for op, otype in unidades:\n            if otype not in mapa:\n                continue\n            n_ops += 1",
 "        for op, otype in unidades:\n            n_unidades += 1\n            if otype not in mapa:\n                continue\n            n_ops += 1")
res["parches"]["P04_arbiter_c"] = patch("01_Motor_SSoT/tgd_pattern_arbiter.py",
 '    if problemas:\n        return False, "; ".join(problemas[:3]) + (" …" if len(problemas) > 3 else "")',
 '    if n_unidades > 0 and not formas:\n        return False, (f"PATTERN_SIN_FORMAS: {n_unidades} unidad(es) post-umbral (>{umbral}) "\n                       "y 0 patrón(es) de forma registrados (operation_type NULL) — el gate "\n                       "no puede certificar conformidad (prohibición 7: VERDE sin denominador real)")\n    if problemas:\n        return False, (f"[{n_unidades} unidad(es) post-umbral (>{umbral}) · {len(formas)} forma(s)] "\n                       + "; ".join(problemas[:3]) + (" …" if len(problemas) > 3 else ""))')

# P06 · tarjeta cuenta PENDIENTES
res["parches"]["P06_card_q"] = patch("06_Herramientas_Auditor/tgd_agents_card.py",
 '''        no_existe = con.execute(
            "SELECT COUNT(*) FROM tasks WHERE estado='en_progreso'"
        ).fetchone()[0]''',
 '''        no_existe = con.execute(
            "SELECT COUNT(*) FROM tasks WHERE estado='pendiente'"
        ).fetchone()[0]''')
res["parches"]["P06_card_lbl"] = patch("06_Herramientas_Auditor/tgd_agents_card.py",
 'f"- **Deudas abiertas**: {debts_abiertas} · **Tareas vivas**: "',
 'f"- **Deudas abiertas**: {debts_abiertas} · **Tareas pendientes**: "')

# P07 · r""" en las 3 copias del padre del domain_runner
for rel in ("06_Herramientas_Auditor/tgd_domain_runner.py",
            "07_Mecanismos_Dominio/tgd_domain_runner.py",
            "06_Herramientas_Auditor/kit_dominios/tgd_domain_runner.py"):
    res["parches"]["P07_" + rel.split("/")[0] + "_" + rel.split("/")[-1]] = patch(rel,
     '    """Etiqueta de FASE del motor: el PATRON_FASE del GATE-PLAN',
     '    r"""Etiqueta de FASE del motor: el PATRON_FASE del GATE-PLAN')

# P09 · view_progreso sagas por motivo (metodo del gate)
res["parches"]["P09_view_progreso"] = patch("06_Herramientas_Auditor/tgd_view_progreso.py",
 '''    sagas = {}
    for r in con.execute("SELECT t.fase fase, COUNT(*) n FROM changesets c "
                          "LEFT JOIN tasks t ON t.changeset_id = c.id "
                          "GROUP BY t.fase"):
        if r["fase"] and r["fase"].startswith("F22-Q-V"):
            sagas[r["fase"]] = r["n"]''',
 '''    sagas = {}
    import re as _re
    _patron = _re.compile(r"(F\\d2[A-Z0-9]*(?:-[A-Z0-9]+)*(?:\\.\\d+)?)", _re.ASCII)
    for r in con.execute("SELECT motivo FROM changesets"):
        _m = _patron.search(r["motivo"] or "")
        if _m and _m.group(1).startswith("F22-Q-V"):
            sagas[_m.group(1)] = sagas.get(_m.group(1), 0) + 1''')

# secuencia de cierre: contract sync -> vistas -> tarjeta -> manifiesto
c1, o1, _ = run(["01_Motor_SSoT/tgd_contract_scan.py", "--sincronizar"])
c2, _, _ = run(["01_Motor_SSoT/tgd_generate_views.py"])
c3, o3, _ = run(["06_Herramientas_Auditor/tgd_agents_card.py", "--generar"])
c4, o4, _ = run(["01_Motor_SSoT/tgd_manifest.py"])
res["secuencia"] = {"sincronizar": c1, "views": c2, "card": c3, "manifest": c4}
print("secuencia:", res["secuencia"])

# A==B: dos validates completos
ca, oa, _ = run(["01_Motor_SSoT/tgd_validate.py"])
cb, ob, _ = run(["01_Motor_SSoT/tgd_validate.py"])
va = [l for l in oa.splitlines() if l.startswith("VEREDICTO")]
vb = [l for l in ob.splitlines() if l.startswith("VEREDICTO")]
res["A_igual_B"] = {"exit_a": ca, "exit_b": cb, "veredicto_a": va, "veredicto_b": vb, "iguales": va == vb and ca == cb}
print("A==B:", res["A_igual_B"]["iguales"], va)

# kill/resume: matar validate a mitad y verificar que no deja escritura parcial
n0 = defectos()
proc = subprocess.Popen(["python", "-B", "01_Motor_SSoT/tgd_validate.py"], cwd=str(dst),
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(2.0)
proc.kill(); proc.wait()
n1 = defectos()
ck, ok_, _ = run(["01_Motor_SSoT/tgd_validate.py"])
vk = [l for l in ok_.splitlines() if l.startswith("VEREDICTO")]
res["kill_resume"] = {"defect_log_antes": n0, "defect_log_tras_kill": n1,
                      "sin_escritura_parcial": n0 == n1, "veredicto_resume": vk, "resume_igual": vk == va}
print("kill/resume: sin escritura parcial:", n0 == n1, "| resume igual:", vk == va)

# ataque como sistema: FIX_REPORT reescrito -> ROJO; restaurar -> mismo veredicto
fr = dst / "FIX_REPORT_PHASE_6.json"; b = fr.read_bytes(); fr.write_bytes(b + b"\n")
cx, ox, _ = run(["01_Motor_SSoT/tgd_validate.py"])
rojo = "[ROJO] NEW-02" in ox
fr.write_bytes(b)
cz, oz, _ = run(["01_Motor_SSoT/tgd_validate.py"])
vz = [l for l in oz.splitlines() if l.startswith("VEREDICTO")]
res["ataque_sistema"] = {"fix_report_rojo": rojo, "restaurado_igual": vz == va}
print("ataque sistema: FIX_REPORT ROJO:", rojo, "| restaurado igual:", vz == va)

# tarjeta dice 17
ag = (dst/"AGENTS.md").read_text(encoding="utf-8")
linea = [l.strip() for l in ag.splitlines() if "Tareas pendientes" in l]
res["tarjeta"] = linea
res["new02_verde"] = "[VERDE] NEW-02" in oa
res["contract_verde"] = run(["01_Motor_SSoT/tgd_contract_scan.py", "--verificar"])[0] == 0
print("tarjeta:", linea, "| NEW-02 VERDE:", res["new02_verde"], "| contracts VERDE:", res["contract_verde"])

res["veredicto"] = "VERDE" if (res["A_igual_B"]["iguales"] and res["kill_resume"]["sin_escritura_parcial"]
    and res["kill_resume"]["resume_igual"] and rojo and res["ataque_sistema"]["restaurado_igual"]
    and any("17" in l for l in linea) and res["new02_verde"] and res["contract_verde"]) else "ROJO"
(EV/"P11_global_resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("VEREDICTO P11:", res["veredicto"])
