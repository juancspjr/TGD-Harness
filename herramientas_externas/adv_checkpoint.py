# -*- coding: utf-8 -*-
"""ADV · checkpoint persistente (tras cada puerta)."""
import json, sqlite3, datetime
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
DB = R / "taller" / "02_Base_Datos" / "tgd_core.db"
E = R / "estado"
prev = E / "ADV_CHECKPOINT.json"
d = json.loads(prev.read_text(encoding="utf-8")) if prev.is_file() else {"fase": "ADV", "pasos": []}

c = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
gsh = c.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
maxcs = c.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
adv = c.execute("SELECT value FROM ssot_meta WHERE key='ADV_UMBRAL'").fetchone()
c.close()

paso = {"ts": datetime.datetime.now().isoformat(timespec="seconds"),
        "gsh_vivo": gsh, "max_changeset": maxcs,
        "ADV_UMBRAL": adv[0] if adv else None,
        "hecho": ["G0-pre: 9/9 congelado en git (DIF = CRLF del filtro)",
                  "G0: hipotesis parcialmente confirmada (0/69 proofs con gsh; 29/29 post-319 sin enlace; 206 specs para encender (i))",
                  "G2: impacto 87 = superior 44 + inferior 42 + horizontal 1",
                  "G1 sandbox: #528 aplicado en sandbox/ADV_fix (accecec5); check 60 VERDE en ventana #528",
                  "G1: N1 ROJO (nombra #528) / N2 VERDE / N3 ROJO (gsh ajeno) / N4 VERDE / limpia VERDE — 6/6",
                  "R3: ADV_UMBRAL=#319 da ROJO retroactivo (el umbral trabaja)",
                  "G3 PREPARADO (spec_adv_live + adv_g3_apply con guarda de autorizacion): NO aplicado"],
        "pendiente": ["G3: aplicar en vivo (requiere linea del Propietario en estado/ADV_AUTORIZACION.txt)",
                      "G4-G6: validate x2, N1-N4 post, bateria completa, cierre, resguardo, GIT"]}
d["pasos"].append(paso)
d["ultimo"] = paso
prev.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
print("checkpoint:", prev, "| paso", len(d["pasos"]), "| GSH", gsh[:16], "| max cs", maxcs, "| ADV_UMBRAL", paso["ADV_UMBRAL"])
