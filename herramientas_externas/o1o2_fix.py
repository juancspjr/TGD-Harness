# -*- coding: utf-8 -*-
"""Cierra los dos ROJOS del amend #554: hallazgo 'test' que lo cite + tarea de cierre #554.
#555 es DB-only (tasks): no toca modulos contratados, no exige battery_proof."""
import hashlib, json, os, sqlite3, subprocess, sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
LOG = T / "04_Evidencia_Correcciones" / "BATTERY_O1O2.log"
sha_log = hashlib.sha256(LOG.read_bytes()).hexdigest()
sys.path.insert(0, str(T / "01_Motor_SSoT"))
os.chdir(T)
import tgd_audit as A

sid = A.abrir_sesion(22, "auditor", "opencode:deepseek-flash",
                     "O1/O2: manifiesto verificar/publicar y medicion fuera del ancla")
A.registrar_hallazgo(
    sid, "TEST-O1O2-554", "test",
    "Bateria O1/O2 cubre el changeset #554: --verificar no escribe, --publicar es explicito, "
    "la salida de medicion va a evidencia viva",
    "si el manifiesto escribe al verificar o la medicion cae en el set estable, NEW-02 vuelve",
    "pruebas_activas() en taller (75/95, 20 fallas preexistentes)", sha_log, "REPRODUCIDO",
    antes={"log": "04_Evidencia_Correcciones/BATTERY_O1O2.log"})
A.cerrar_sesion(sid, "VERDE")
print("hallazgo TEST-O1O2-554 registrado en", sid)

x = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
G = x.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
nid = x.execute("SELECT COALESCE(MAX(id),0) FROM changesets").fetchone()[0] + 1
x.close()
spec = {
    "spec_version": "1.0", "expect_hash": G,
    "motivo": "F22-Q-V8.5 · O1/O2: cierre GATE-PLAN del #554 (tarea anclada) — DB-only",
    "operations": [
        {"op": "task_upsert", "tareas": [{
            "id": "O1O2-554", "fase": "F22-Q-V8.5",
            "objetivo": "O1/O2: manifiesto verificar/publicar + medicion fuera del set (changeset 554)",
            "estado": "completada", "prioridad": 1, "changeset_id": 554,
            "criterio_completitud": "gate 61/61 con NEW-02 VERDE",
            "evidencia": "estado/O3_RESULTADO.json"}]},
        {"op": "task_upsert", "tareas": [{
            "id": f"O1O2-{nid}", "fase": "F22-Q-V8.5",
            "objetivo": "O1/O2: anclaje del changeset de cierre",
            "estado": "completada", "prioridad": 1, "changeset_id": nid,
            "criterio_completitud": "GATE-PLAN sin eslabones sin cierre",
            "evidencia": "estado/O3_RESULTADO.json"}]},
    ],
}
sp = R / "spec_o1o2_fix.json"
sp.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
os.chdir(R)


def run(args):
    r = subprocess.run([sys.executable, "-B"] + args, cwd=str(T), capture_output=True,
                       text=True, encoding="utf-8", errors="replace", timeout=2400)
    return r.returncode, ((r.stdout or "") + (r.stderr or ""))


c, o = run(["01_Motor_SSoT/tgd_preflight.py", str(sp)])
print("PREFLIGHT:", c, "|", o.strip().splitlines()[-1][:100] if o.strip() else "")
if c != 0:
    print(o[-1200:]); raise SystemExit(1)
c, o = run(["01_Motor_SSoT/tgd_amend.py", str(sp), "--expect-hash", G])
print("AMEND:", c, "|", o.strip().splitlines()[-1][:140] if o.strip() else "")
if c != 0:
    print(o[-1200:])
