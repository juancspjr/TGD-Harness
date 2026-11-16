# -*- coding: utf-8 -*-
"""OBJ 2 · CAP-05 con EFECTO + ventana: filtra aplicados, ignora pre-existentes,
y anti-amnistia si un criterio post-ventana existe con su changeset abortado."""
import json, shutil, sqlite3, subprocess, sys
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
D = R / "sandbox" / "CAP05"
if D.exists():
    shutil.rmtree(D)
shutil.copytree(T, D)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(D / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()
P = D / "01_Motor_SSoT" / "tgd_capability_check.py"
s = P.read_text(encoding="utf-8")
i = s.find("def check_cap_05(cur):")
j = s.find("CHECKS_CAP = [", i)
assert i > 0 and j > i
NUEVO = '''def check_cap_05(cur):
    """CRITERIO-SIN-NEGATIVA (hacia adelante, ADR-074 + ADR-085). La ley habla del EFECTO:
    una fila NUEVA en criteria insertada por un changeset APLICADO post-ventana exige
    contraejemplo EJECUTADO. (1) Solo cuentan changesets APLICADOS: la spec de un abortado
    no inserto nada (antes se leia y daba falso positivo). (2) Un criterio PRE-EXISTENTE
    citado en una spec post-ventana no es nuevo: se ignora. (3) ANTI-AMNISTIA: si un
    criterio post-ventana EXISTE en criteria sin contraejemplo y su changeset insertor
    esta ABORTADO, algo salto la puerta: ROJO."""
    import json as _j
    v = cur.execute("SELECT value FROM ssot_meta WHERE key='CAPACIDADES_SIN_NEGATIVA_DESDE'").fetchone()
    desde = 0
    if v and v[0]:
        try:
            desde = int(str(v[0]).lstrip('#'))
        except ValueError:
            desde = 0
    aplicados = {r[0] for r in cur.execute("SELECT id FROM changesets WHERE estado='aplicado'")}
    # codigos PRE-EXISTENTES: los citados por specs hasta la ventana (incluida)
    previos = set()
    for (sj,) in cur.execute("SELECT spec_json FROM changeset_spec WHERE changeset_id <= ?", (desde,)):
        try:
            sp = _j.loads(sj)
        except (TypeError, ValueError):
            continue
        for op in sp.get("operations", []):
            if isinstance(op, dict) and op.get("op") == "criteria_insert":
                for cr in op.get("criteria", []):
                    if isinstance(cr, dict) and cr.get("code"):
                        previos.add(cr["code"])
    malos, amnistia = [], []
    for cid, sj in cur.execute("SELECT changeset_id, spec_json FROM changeset_spec WHERE changeset_id > ?", (desde,)):
        try:
            sp = _j.loads(sj)
        except (TypeError, ValueError):
            continue
        for op in sp.get("operations", []):
            if not (isinstance(op, dict) and op.get("op") == "criteria_insert"):
                continue
            for cr in op.get("criteria", []):
                code = cr.get("code") if isinstance(cr, dict) else None
                if not code or code in previos:
                    continue  # FP2: pre-existente citado, no insertado aqui
                est = cur.execute("SELECT contraejemplo_estado FROM criteria WHERE code=?", (code,)).fetchone()
                estado = est[0] if est else None
                if cid in aplicados:
                    if estado != "EJECUTADO":
                        malos.append(f"#{cid}:{code}")
                elif est is not None:
                    # spec ABORTADA pero la fila EXISTE: atomicidad rota
                    if estado != "EJECUTADO":
                        amnistia.append(f"#{cid}:{code}")
    if malos:
        return False, f"CAP-05 CRITERIO-SIN-NEGATIVA: {malos[:5]} sin contraejemplo EJECUTADO (changeset aplicado)"
    if amnistia:
        return False, (f"CAP-05 ANTI-AMNISTIA: {amnistia[:5]} existen en criteria con su changeset ABORTADO "
                       "y sin contraejemplo — la puerta fue saltada")
    return True, (f"CAP-05: 0 criterios NUEVOS post-{desde} sin negativa ejecutada "
                  f"({len(aplicados)} aplicados evaluados; pre-existentes exentos)")
'''
s = s[:i] + NUEVO + s[j:]
P.write_text(s, encoding="utf-8")
print("cap05 parcheado:", P.stat().st_size, "B")
import py_compile
py_compile.compile(str(P), doraise=True)
print("compila")
