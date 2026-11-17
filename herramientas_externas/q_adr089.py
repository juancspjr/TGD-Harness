# -*- coding: utf-8 -*-
import re, sqlite3
from pathlib import Path

T = Path(r"C:\Users\juancarlos\TGD\taller")
x = sqlite3.connect("file:" + (T / "02_Base_Datos" / "tgd_core.db").as_posix() + "?mode=ro", uri=True)
adr = x.execute("SELECT decision_txt FROM decisions WHERE id='ADR-089'").fetchone()[0]
x.close()
print("LEN:", len(adr), "| contract_sync:", adr.count("contract_sync"))
for m in re.finditer("contract_sync", adr):
    print(adr[max(0, m.start() - 160):m.start() + 240])
print("---")
print(adr[-700:])
