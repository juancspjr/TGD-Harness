# -*- coding: utf-8 -*-
"""V86 · verificacion final del estado aplicado (read-only)."""
import sqlite3, hashlib, json, re
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
DB = T / "02_Base_Datos" / "tgd_core.db"
b = DB.read_bytes()
print("db_sha256:", hashlib.sha256(b).hexdigest())
print("db_bytes:", len(b))
c = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
c.row_factory = sqlite3.Row
gsh = c.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
print("gsh:", gsh)
print("eslabones:", dict(c.execute("SELECT estado, COUNT(*) n FROM changesets GROUP BY estado").fetchall()))
print("ultimo changeset:", dict(c.execute("SELECT id, estado, motivo, state_hash_before, state_hash_after FROM changesets ORDER BY id DESC LIMIT 1").fetchone()))
print("contratos:", c.execute("SELECT COUNT(*) FROM contracts").fetchone()[0])
print("criterios:", c.execute("SELECT COUNT(*) FROM criteria").fetchone()[0])
print("decisiones:", c.execute("SELECT COUNT(*) FROM decisions").fetchone()[0])
print("deudas:", dict(c.execute("SELECT estado, COUNT(*) n FROM debts GROUP BY estado").fetchall()))
print("ADR-073:", dict(c.execute("SELECT id, estado, title FROM decisions WHERE id='ADR-073'").fetchone()))
print("tareas pendientes:", c.execute("SELECT COUNT(*) FROM tasks WHERE estado='pendiente'").fetchone()[0])
print("criterios nuevos:", [r[0] for r in c.execute("SELECT code FROM criteria WHERE code LIKE '%-V2' ORDER BY code")])
print("TEST finding:", dict(c.execute("SELECT finding_id, tipo, resultado FROM audit_findings WHERE finding_id LIKE 'TEST-%CS522'").fetchone()))
print("journal entradas #522:", c.execute("SELECT COUNT(*) FROM audit_findings WHERE finding_id LIKE 'TEST-%CS522'").fetchone()[0])
c.close()
ag = (T / "AGENTS.md").read_text(encoding="utf-8")
for l in ag.splitlines():
    if "Tareas pendientes" in l or "Eslabones" in l or "GSH" in l:
        print("TARJETA:", l.strip())
