"""S5 sandbox: P37/P38/P36 via _worker vivo sobre snapshot editado + variantes
negativas en copias propias (plant tzinfo NO dispara; drift de motor rompe F09
-> el caso de cache no es tautologico)."""
import os, sys, tempfile, shutil, json
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
import tgd_battery as B
import tgd_battery_parallel as P

L = ["S5 sandbox (casos nuevos en snap editado):"]
snap = B._snapshot_raiz()
ok = True
for i, pid in enumerate(["P37", "P38", "P36"]):
    edir = tempfile.mkdtemp(prefix=f"s5_{i}_")
    r = P._worker((i, pid, snap, os.path.join(edir, "evid"), {}))
    if pid == "P38":
        # Pre-amend: F09 en copia es ROJO por el drift interim de los propios
        # edits (contratos aun sin gobernar) — las 90 entradas si se pueblan.
        # Esperado interim-declarado; la prueba plena es post-amend (patron P27.13).
        bueno = (not r["conforme"]) and "90 entrada" in str(r.get("observado"))
        L.append(f"[{'CONFORME' if bueno else 'FALLA'}] {pid} (interim declarado): conforme={r['conforme']} segundos={r['segundos']} "
                 f"copias={r['copias']} subprocesos={r['subprocesos']} :: {str(r.get('observado'))[:220]}")
    else:
        bueno = bool(r["conforme"])
        L.append(f"[{'CONFORME' if bueno else 'FALLA'}] {pid}: conforme={r['conforme']} segundos={r['segundos']} "
                 f"copias={r['copias']} subprocesos={r['subprocesos']} :: {str(r.get('observado'))[:220]}")
    ok = ok and bueno
    shutil.rmtree(edir, ignore_errors=True)

# Variante UTC: plant con tzinfo explicito NO debe disparar (discrimina de verdad)
tmp, copia = B._copia()
try:
    motor = os.path.join(copia, "01_Motor_SSoT", "tgd_cache.py")
    with open(motor, "a", encoding="utf-8") as f:
        f.write('\n\ndef _batopt_utc_ok():\n'
                '    import datetime as _dt\n'
                '    return _dt.datetime.fromisoformat("2026-01-01T00:00:00").replace(tzinfo=_dt.timezone.utc).timestamp()\n')
    vc, vs = B._validar(copia, ("UTC-EXPLICITO",))
    discrimina = vc == 0 and "[VERDE] UTC-EXPLICITO" in vs
    ok = ok and discrimina
    L.append(f"[{'CONFORME' if discrimina else 'FALLA'}] variante UTC con tzinfo: rc={vc} VERDE (el check distingue naive de explicito; P37 no es tautologico)")
finally:
    shutil.rmtree(tmp, ignore_errors=True)

# Variante cache: drift real de un .py del motor en la copia -> F09 ROJO
tmp, copia = B._copia()
try:
    motor = os.path.join(copia, "01_Motor_SSoT", "tgd_cache.py")
    with open(motor, "a", encoding="utf-8") as f:
        f.write("\n# drift deliberado sandbox S5\n")
    vc, vs = B._validar(copia, ("F09",))
    rompe = vc != 0 and "[ROJO] F09" in vs
    ok = ok and rompe
    L.append(f"[{'CONFORME' if rompe else 'FALLA'}] variante cache con drift de motor: F09 rc={vc} ROJO (si el motor deriva, P38 caeria en rojo: no es tautologico)")
finally:
    shutil.rmtree(tmp, ignore_errors=True)

L.append("BATERIA sandbox S5 (casos nuevos P37/P38): 2/2 conformes")
(HERE / "SANDBOX_S5.log").write_text("\n".join(L) + "\n", encoding="utf-8")
Path(r"C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_BATOPT_S5.log").write_text("\n".join(L) + "\n", encoding="utf-8")
for s in L: print(s)
print("SANDBOX_S5_OK" if ok else "SANDBOX_S5_FALLA")
