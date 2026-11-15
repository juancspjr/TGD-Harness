# -*- coding: utf-8 -*-
"""P · PRECISIONES read-only: 56/61 vs 57/61, ADR-076, renombre de campo."""
import json, sqlite3
from pathlib import Path
R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"

c = sqlite3.connect(f"file:{(T/'02_Base_Datos'/'tgd_core.db').as_posix()}?mode=ro", uri=True)
adrs = [r[0] for r in c.execute("SELECT id FROM decisions WHERE id LIKE 'ADR-07%' ORDER BY id")]
c.close()

# momentos medidos
momentos = {
    "56_61": ("tras las consultas de memoria (#530/#531) y antes de la reparacion: "
              "H01, NEW-02, PATTERN, SPEC-ANCLA, GATE-PLAN", "estado/REP_MEM_EVIDENCIA/03_validate1.txt"),
    "57_61": ("tras #532 (GATE-PLAN cerrado) y antes de re-publicar: "
              "H01, NEW-02, PATTERN, SPEC-ANCLA", "estado/REP_MEM_RESULTADO.json"),
    "60_61": ("tras re-publicar (views+manifest): solo PATTERN", "medicion en vivo"),
}
# verificar 56/61 leyendo el archivo si existe
f = E / "REP_MEM_EVIDENCIA" / "03_validate1.txt"
v56 = None
if f.is_file():
    for l in f.read_text(encoding="utf-8", errors="ignore").splitlines():
        if l.startswith("VEREDICTO"):
            v56 = l.strip()
res = {"adr_07x": adrs,
       "ADR-076_existe": "ADR-076" in adrs,
       "hueco_numeracion": ("si 076 no existe y se inserta 077 → NUMBERING_GAP (ADR-001)"
                            if "ADR-076" not in adrs else "sin hueco"),
       "momentos": momentos, "veredicto_en_03_validate1": v56}
print(json.dumps(res, ensure_ascii=False, indent=1))

# renombre del campo en la auditoria
a = json.loads((E / "BAT_JSON_AUDITORIA.json").read_text(encoding="utf-8"))
if "split_roto vs json" in a.get("coinciden", {}):
    a["coinciden"]["veredicto_derivado_coincide (split_roto→json)"] = a["coinciden"].pop("split_roto vs json")
a["nota_renombre"] = ("el campo comparaba el VEREDICTO DERIVADO (rojo/verde), no el string; se renombra para que "
                      "la etiqueta diga lo que mide")
(E / "BAT_JSON_AUDITORIA.json").write_text(json.dumps(a, ensure_ascii=False, indent=1), encoding="utf-8")
print("renombrado:", list(a["coinciden"]))
