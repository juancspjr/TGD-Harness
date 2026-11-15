# -*- coding: utf-8 -*-
"""BAT-F · sandbox: clausula de FRESCURA del proof (log_sha256 + mtime entre padre y changeset)."""
import hashlib, shutil, sqlite3
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
S = R / "sandbox" / "BAT_fix"
if S.exists():
    shutil.rmtree(S)
shutil.copytree(T, S)
src = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
dst = sqlite3.connect(str(S / "02_Base_Datos" / "tgd_core.db")); src.backup(dst); dst.close(); src.close()

p = S / "01_Motor_SSoT" / "tgd_diagnostic_check.py"
s = p.read_text(encoding="utf-8")

OLD = '''        if "[CONFORME]" not in open(p_log, encoding="utf-8", errors="ignore").read():
            problemas.append(f"ADV_PROOF_SIN_CONFORMIDAD: #{cid} log '{log}' sin [CONFORME]")
            continue
'''
NEW = '''        if "[CONFORME]" not in open(p_log, encoding="utf-8", errors="ignore").read():
            problemas.append(f"ADV_PROOF_SIN_CONFORMIDAD: #{cid} log '{log}' sin [CONFORME]")
            continue
        fresc = _adv_meta(cur, "ADV_FRESCURA_DESDE")
        if cid >= fresc:
            lsha = bp.get("log_sha256")
            real = _sha256(p_log)
            if not lsha:
                problemas.append(f"ADV_PROOF_SIN_SHA: battery_proof de #{cid} no declara log_sha256 "
                                 "(la frescura no es cotejable)")
                continue
            if lsha != real:
                problemas.append(f"ADV_PROOF_LOG_DISTINTO: #{cid} declara log_sha256={str(lsha)[:12]} "
                                 f"pero el log '{log}' tiene {real[:12]}")
                continue
            t_ok, t_det = _adv_ventana_temporal(cur, cid, p_log)
            if not t_ok:
                problemas.append(f"ADV_PROOF_RANCIO: #{cid} {t_det}")
                continue
'''
assert OLD in s
s = s.replace(OLD, NEW, 1)

HELPERS = '''

def _adv_meta(cur, key):
    r = cur.execute("SELECT value FROM ssot_meta WHERE key=?", (key,)).fetchone()
    try:
        return int(str(r[0]).lstrip("#")) if r and r[0] else 0
    except (TypeError, ValueError):
        return 0


def _sha256(ruta):
    import hashlib as _h
    return _h.sha256(open(ruta, "rb").read()).hexdigest()


def _adv_ventana_temporal(cur, cid, p_log):
    """El log debe haberse escrito DESPUES del estado padre y ANTES del commit del
    changeset (la corrida es de ESTE changeset, no de otro)."""
    import datetime as _dt
    import os as _os
    row = cur.execute("SELECT ts, state_hash_before FROM changesets WHERE id=?", (cid,)).fetchone()
    if not row:
        return True, ""
    ts_cid, shb = row
    padre = cur.execute("SELECT ts FROM changesets WHERE state_hash_after=?", (shb,)).fetchone()
    try:
        t_cid = _dt.datetime.fromisoformat(str(ts_cid).replace("Z", "+00:00")).replace(
            tzinfo=_dt.timezone.utc).timestamp()
    except ValueError:
        return True, "ts ilegible"
    t_log = _os.path.getmtime(p_log)
    t_padre = None
    if padre:
        try:
            t_padre = _dt.datetime.fromisoformat(str(padre[0]).replace("Z", "+00:00")).replace(
                tzinfo=_dt.timezone.utc).timestamp()
        except ValueError:
            t_padre = None
    if t_padre is not None and t_log < t_padre - 60:
        return False, f"log escrito ANTES del padre ({_dt.datetime.fromtimestamp(t_log):%Y-%m-%d %H:%M})"
    if t_log > t_cid + 300:
        return False, f"log escrito DESPUES del commit ({_dt.datetime.fromtimestamp(t_log):%Y-%m-%d %H:%M})"
    return True, ""
'''
s = s.replace("\n\ndef check_adv_por_changeset(cur):", HELPERS + "\n\ndef check_adv_por_changeset(cur):", 1)
assert "_adv_ventana_temporal" in s

UTC = '''
def check_utc_explicito(cur):
    """61 · UTC-EXPLICITO (ADR-076): toda fecha leida de la BD/archivo se convierte a
    epoch con tzinfo explicito. Defecto medido en BAT-F v1: fromisoformat(ts).timestamp()
    interpreta un ts UTC como hora local y desplaza la ventana 4 h (la positiva dio ROJO)."""
    import ast as _a
    import os as _os
    motor = _os.path.dirname(_os.path.abspath(__file__))
    malos = []
    for nombre in sorted(_os.listdir(motor)):
        if not nombre.endswith(".py"):
            continue
        try:
            arbol = _a.parse(open(_os.path.join(motor, nombre), encoding="utf-8",
                                  errors="ignore").read())
        except SyntaxError:
            continue
        for nodo in _a.walk(arbol):
            if not (isinstance(nodo, _a.Call) and isinstance(nodo.func, _a.Attribute)
                    and nodo.func.attr == "timestamp"):
                continue
            txt = _a.unparse(nodo)
            if ("fromisoformat" in txt or "strptime" in txt) and "tzinfo" not in txt \\
                    and "timezone.utc" not in txt:
                malos.append(f"{nombre}:{nodo.lineno}: {txt[:60]}")
    if malos:
        return False, "UTC-EXPLICITO: " + "; ".join(malos[:5])
    return True, ("UTC-EXPLICITO: 0 conversiones naive a epoch "
                  "(fromisoformat/strptime sin tzinfo en el motor)")
'''
s = s.replace("\n\nCHECKS_ADV = [", "\n\n" + UTC + "\n\nCHECKS_ADV = [", 1)
s = s.replace("     check_adv_por_changeset),\n]",
              '     check_adv_por_changeset),\n    ("UTC-EXPLICITO",\n'
              '     "61 · UTC-EXPLICITO: ninguna conversion naive a epoch en el motor '
              '(fromisoformat/strptime sin tzinfo antes de .timestamp()) — toda comparacion '
              'temporal se normaliza a UTC (ADR-076)",\n     check_utc_explicito),\n]', 1)
assert "check_utc_explicito" in s and "UTC-EXPLICITO" in s
p.write_text(s, encoding="utf-8")
print("diagnostic_check:", p.stat().st_size, "B | sha", hashlib.sha256(p.read_bytes()).hexdigest()[:16])
