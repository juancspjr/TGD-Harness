# -*- coding: utf-8 -*-
"""O6 · parche del fixture f11c: impacto computado, reporte pared/excepcion con reject_id,
y hash portable (sin sha256sum) en P26.9. Uso: python o6_patch.py <raiz> [--apply]"""
import hashlib, sys
from pathlib import Path

RAIZ = Path(sys.argv[1]).resolve()
APPLY = "--apply" in sys.argv[2:]
P = RAIZ / "01_Motor_SSoT" / "tgd_battery_f11c.py"
s = P.read_text(encoding="utf-8")

OLD = '''    _spec(copia, "_p26_absorcion.json", obj=spec)
    code, out = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                        "_p26_absorcion.json"], cwd=copia)
    if code != 0:
        raise RuntimeError(f"la absorción por la puerta abortó: {out[-300:]}")
    return contrato'''
NEW = '''    # O6: el impacto se COMPUTA con el constructor gobernado (no se fabrica).
    # Misma consulta que la pared; la spec resultante lleva {nodos, no_visibles,
    # nodos_transitivos} y la tarea de anclaje del changeset.
    import tgd_spec_gob as _G6
    spec = _G6.construir(copia, spec["motivo"], spec["operations"],
                         ancla=True, id_tarea="P26-SEMBRAR", contract_sync=True)
    _spec(copia, "_p26_absorcion.json", obj=spec)
    code, out = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_amend.py"),
                        "_p26_absorcion.json"], cwd=copia)
    if code != 0:
        # O6 reporte: código de pared + reject_id cuando existe; si no, la
        # excepción (tipo + mensaje). Un solo formato volvería a ocultar la causa.
        _rid = _code = _det = None
        try:
            _db = os.path.join(copia, "02_Base_Datos", "tgd_core.db")
            _c = sqlite3.connect("file:" + _db.replace("\\\\", "/") + "?mode=ro", uri=True)
            _r = _c.execute("SELECT id, code, substr(detalle,1,200) FROM preflight_rejects "
                            "ORDER BY id DESC LIMIT 1").fetchone()
            _c.close()
            if _r:
                _rid, _code, _det = _r
        except Exception:
            pass
        if _code:
            raise RuntimeError(f"la absorción por la puerta abortó: code={_code} · "
                               f"reject_id={_rid} · {_det}")
        if "Traceback (most recent call last)" in out:
            _ult = [ln for ln in out.strip().splitlines() if ln.strip()][-1]
            raise RuntimeError(f"la absorción por la puerta abortó: EXCEPCION {_ult[:300]}")
        raise RuntimeError("la absorción por la puerta abortó: SIN_CODIGO · " + out[-300:])
    return contrato'''
if OLD not in s:
    raise SystemExit("no se encontró el bloque de absorción esperado")
s = s.replace(OLD, NEW, 1)

OLD9A = '''        hashes_antes = {f: subprocess.run(["sha256sum", os.path.join(motor, f)],
                                          capture_output=True, text=True).stdout.split()[0]
                        for f in sorted(os.listdir(motor)) if f.endswith(".py")}'''
NEW9A = '''        # O6/D5: hash portable (sha256sum no existe en Windows); la aserción
        # de fondo (motor intacto) no cambia.
        import hashlib as _h9
        def _sha9(p):
            return _h9.sha256(open(p, "rb").read()).hexdigest()
        hashes_antes = {f: _sha9(os.path.join(motor, f))
                        for f in sorted(os.listdir(motor)) if f.endswith(".py")}'''
OLD9B = '''        hashes_despues = {f: subprocess.run(["sha256sum", os.path.join(motor, f)],
                                            capture_output=True, text=True).stdout.split()[0]
                          for f in sorted(os.listdir(motor)) if f.endswith(".py")}'''
NEW9B = '''        hashes_despues = {f: _sha9(os.path.join(motor, f))
                          for f in sorted(os.listdir(motor)) if f.endswith(".py")}'''
for o, n in ((OLD9A, NEW9A), (OLD9B, NEW9B)):
    if o not in s:
        raise SystemExit("no se encontró el bloque sha256sum esperado")
    s = s.replace(o, n, 1)
if APPLY:
    P.write_text(s, encoding="utf-8")
print(f"{'ESCRITO' if APPLY else 'SIMULADO'} · {len(s)} B · sha {hashlib.sha256(s.encode('utf-8')).hexdigest()[:16]}")
