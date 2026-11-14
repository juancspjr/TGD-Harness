# -*- coding: utf-8 -*-
import sqlite3
c = sqlite3.connect(r"file:C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db?mode=ro", uri=True)
c.row_factory = sqlite3.Row
print("findings V8.6:", c.execute("SELECT COUNT(*) FROM audit_findings WHERE objetivo LIKE '%V8.6%' OR objetivo LIKE '%V8_6%'").fetchone()[0])
print("max changeset:", c.execute("SELECT MAX(id) FROM changesets").fetchone()[0])
print("--- Parte 0 / T.11 / T.12 recientes ---")
for r in c.execute("SELECT finding_id, substr(objetivo,1,90) o FROM audit_findings WHERE objetivo LIKE '%Parte 0%' OR objetivo LIKE '%T.11%' OR objetivo LIKE '%T.12%' ORDER BY finding_id DESC LIMIT 12"):
    print(r["finding_id"], "|", r["o"])
print("--- fases distintas en audit_findings (columna fase) ---")
for r in c.execute("SELECT fase, COUNT(*) n FROM audit_findings GROUP BY fase ORDER BY fase"):
    print(tuple(r))
c.close()
