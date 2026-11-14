# -*- coding: utf-8 -*-
# probe_discovery.py — SOLO LECTURA (mode=ro). Diagnostico de descubrimiento TGD.
# NO abre con escritura. NO imprime valores de llaves.
import sqlite3, sys, json, os

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "taller", "02_Base_Datos", "tgd_core.db")

def q(sql, params=()):
    c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        cur = c.execute(sql, params)
        rows = cur.fetchall()
        cols = [d[0] for d in cur.description] if cur.description else []
        return cols, rows
    finally:
        c.close()

def show(title, sql, params=()):
    cols, rows = q(sql, params)
    print(f"== {title} == ({len(rows)} filas)")
    if cols:
        print("COLS:", json.dumps(cols))
    for r in rows:
        print("  " + json.dumps([str(x)[:80] for x in r], ensure_ascii=False))
    print()

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "schema"
    if mode == "schema":
        cols, rows = q("SELECT type, name FROM sqlite_master ORDER BY type, name")
        for r in rows:
            print(r[0], r[1])
    elif mode == "counts":
        cols, rows = q("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        for (t,) in rows:
            try:
                _, n = q(f"SELECT COUNT(*) FROM \"{t}\"")
                print(f"{t}\t{n[0][0]}")
            except Exception as e:
                print(f"{t}\tERROR {e}")
