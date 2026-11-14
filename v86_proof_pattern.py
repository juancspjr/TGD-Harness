# -*- coding: utf-8 -*-
import sqlite3, json
c = sqlite3.connect(r"file:C:\Users\juancarlos\TGD\taller\02_Base_Datos\tgd_core.db?mode=ro", uri=True)
c.row_factory = sqlite3.Row
print("specs con battery_proof:")
n = 0
for r in c.execute("SELECT changeset_id, spec_json FROM changeset_spec ORDER BY changeset_id DESC"):
    s = json.loads(r["spec_json"])
    if isinstance(s.get("battery_proof"), dict):
        n += 1
        if n <= 3:
            print(" #", r["changeset_id"], "->", json.dumps(s.get("battery_proof"), ensure_ascii=False))
print(" total:", n)
print("--- audit_findings tipo 'test' recientes ---")
for r in c.execute("SELECT finding_id, fase, tipo, objetivo, resultado FROM audit_findings WHERE tipo='test' ORDER BY finding_id DESC LIMIT 8"):
    print(dict(r))
print("--- audit_findings con battery_proof en resultado ---")
for r in c.execute("SELECT finding_id, substr(resultado,1,160) r FROM audit_findings WHERE resultado LIKE '%battery_proof%' ORDER BY finding_id DESC LIMIT 5"):
    print(dict(r))
c.close()
