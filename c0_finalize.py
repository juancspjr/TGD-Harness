# -*- coding: utf-8 -*-
"""C0 · finaliza: normaliza modulo de checks, anota artefacto de copia (B04), genera SUMAS."""
import hashlib, json
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
E = R / "estado"
T = R / "taller"
p = E / "C0_ELEMENTOS.json"
d = json.loads(p.read_text(encoding="utf-8"))

# normalizar modulo de checks (Attribute daba nombre pelado)
def normaliza(m):
    if not m or m.startswith(("01_", "06_", "07_")):
        return m
    for base in ("01_Motor_SSoT", "06_Herramientas_Auditor"):
        cand = T / base / m
        if cand.is_file():
            return f"{base}/{m}"
    return m

for ch in d["checks_gate"]:
    ch["modulo"] = normaliza(ch.get("modulo"))

# anotar el artefacto de copia (NEW-02 ROJO solo en C0_probe) y B04
d["validacion_sandbox"]["nota"] = (
    "NEW-02 ROJO en la COPIA C0_probe es artefacto de copia (B04): el set de evidencia "
    "tiene grafias que solo coexisten en el directorio case-sensitive del taller; al copiar "
    "a un directorio Windows normal se colapsan (255 firmadas vs 253 calculadas). En TALLER "
    "NEW-02 es VERDE (255/255 medido). El unico ROJO real del taller es PATTERN_SIN_FORMAS."
)
d["validacion_sandbox"]["taller_new02"] = "VERDE (255/255 evidencias, medido en c0_new02_taller.py)"
d["hallazgos_c0"] = {
    "B04": ("colapso de grafias de evidencia al copiar: LOG_EJECUCION_T11ADV.txt / "
            "log_ejecucion_t11adv.txt y log_sandbox_t11adv.txt solo coexisten en el dir "
            "case-sensitive del taller; una copia a dir Windows normal deja 253 claves y "
            "NEW-02 ROJO. No es defecto del lote; es portabilidad del ancla. Registrar, no ejecutar."),
    "B01": d.get("hallazgos_c0", {}).get("B01", "doble prefijo crit:CRIT:CRIT-* en graph_derivations #522 (5 nodos); pre-existente"),
    "B02": "UTF-8 de los logs: VERIFICADO limpio (sin BOM, 0 null, 0 U+FFFD)",
    "B03": ("db_sha256 de instante: C0 midio cc02960c (15.495.168 B) vs 3bd3e2e7 (15.482.880 B) "
            "porque validate escribe 54 filas entre capturas; el invariante es el GSH 833f1bd3"),
}
p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
print("C0_ELEMENTOS.json finalizado:", p.stat().st_size, "bytes")

files = [p, E / "C0_BEHAVIOR.json", E / "C0_VALIDATE.log", R / "c0_inventory.py",
         R / "c0_behavior.py", R / "c0_new02_taller.py"]
lines = []
for f in files:
    if not f.is_file(): print("FALTA", f); continue
    b = f.read_bytes(); h = hashlib.sha256(b).hexdigest()
    lines.append(f"{h}  {len(b)}  {f.relative_to(R).as_posix()}")
    print(f"{f.relative_to(R).as_posix():40s} {len(b):9d}  {h}")
(E / "C0_SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("C0_SHA256SUMS.txt:", len(lines), "archivos")
