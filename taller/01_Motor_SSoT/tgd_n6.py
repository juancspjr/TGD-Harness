#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Autoriza: ADR-027 (N6a: el término del agente se mide, no se declara)
# Cabecera de conexiones: sqlite3 -> tgd_core.db (ro; el llamador abre el cursor)
"""N6 medido — dominios absorbidos por el runner T14, gobernados y entregados
con recibo externo. Sin listas de dominios en código: los dominios salen de los
descriptores de 07_Mecanismos_Dominio y de las decisiones ADR-T14-*; los estados
salen de criteria, changeset_spec y deliverables. Si falta un recibo o la
procedencia del runner, N6 no cuenta y la razón se publica.
"""
import argparse
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DESCRIPTORES = RAIZ / "07_Mecanismos_Dominio"


def _norm(s):
    return "".join(c if (c.isalnum() or c == "_") else "_" for c in str(s).lower()).strip("_")


def _descriptores():
    out = {}
    if not DESCRIPTORES.is_dir():
        return out
    for p in sorted(DESCRIPTORES.glob("*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        dom = d.get("dominio") if isinstance(d, dict) else None
        if dom:
            out[_norm(dom)] = {"archivo": p.name, "dominio": dom}
    return out


def _recibos(cur, tag):
    cols = [r[1] for r in cur.execute("PRAGMA table_info(deliverables)")]
    if "recibo" not in cols or "dominio" not in cols:
        return 0, "sin modelo de recibo"
    n = 0
    for (raw,) in cur.execute("SELECT recibo FROM deliverables WHERE dominio=? AND recibo IS NOT NULL",
                              (tag,)).fetchall():
        try:
            r = json.loads(raw)
        except (TypeError, ValueError):
            continue
        if all(str(r.get(k) or "").strip() for k in ("asset_id", "url", "digest", "created_at")):
            n += 1
    return n, None


def evaluar(cur):
    adrs = cur.execute("SELECT id, title FROM decisions WHERE id LIKE 'ADR-T14-%' "
                       "AND estado='accepted' ORDER BY id").fetchall()
    descs = _descriptores()
    dominios = {k: {"clave": k, "descriptor": v["archivo"], "dominio": v["dominio"],
                    "adr": None, "title": None} for k, v in descs.items()}
    for adr, title in adrs:
        tag = adr[len("ADR-T14-"):]
        if tag.endswith("-001"):
            tag = tag[:-4]
        key = _norm(tag)
        d = dominios.setdefault(key, {"clave": key, "descriptor": None, "dominio": title,
                                      "adr": None, "title": None})
        d["adr"] = adr
        d["title"] = title
    salida = []
    for key, d in sorted(dominios.items()):
        adr = d.get("adr")
        n_crit = n_eje = 0
        runner = 0
        if adr:
            row = cur.execute("SELECT COUNT(*), COALESCE(SUM(contraejemplo_estado='EJECUTADO'),0) "
                              "FROM criteria WHERE decision_id=? AND superseded_by IS NULL",
                              (adr,)).fetchone()
            n_crit, n_eje = int(row[0]), int(row[1])
            runner = cur.execute("SELECT COUNT(*) FROM changeset_spec WHERE spec_json LIKE ? "
                                 "AND spec_json LIKE '%runner T14%'",
                                 ("%" + adr + "%",)).fetchone()[0]
        recibos, rec_nota = _recibos(cur, d.get("clave"))
        falta = []
        if not d.get("descriptor"):
            falta.append("descriptor")
        if not adr:
            falta.append("ADR-T14")
        if n_crit == 0 or n_eje < n_crit:
            falta.append(f"criterios {n_eje}/{n_crit}")
        if not runner:
            falta.append("plan runner T14")
        if not recibos:
            falta.append(rec_nota or "recibo externo")
        salida.append({
            "clave": d.get("clave"), "dominio": d.get("dominio") or d.get("title"),
            "adr": adr, "descriptor": d.get("descriptor"),
            "criterios": f"{n_eje}/{n_crit}", "runner_t14": bool(runner),
            "recibos_externos": recibos, "faltan": falta, "n6": not falta,
        })
    ok = [x for x in salida if x["n6"]]
    nota = (f"N6={len(ok)}: todos los dominios con descriptor, criterios ejecutados, "
            "procedencia runner T14 y recibo externo" if len(ok) else
            "N6=0: " + "; ".join(f"{x['dominio']} ({', '.join(x['faltan'])})" for x in salida))
    return {"n6": len(ok), "dominios": salida, "nota": nota,
            "suficiencia": "AGENTE DE DOMINIO" if ok else "CAPA DE INTEGRIDAD"}


def main():
    ap = argparse.ArgumentParser(description="N6 medido (descriptor + criterios + runner + recibo)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    import sys
    sys.path.insert(0, str(RAIZ / "01_Motor_SSoT"))
    import tgd_common as C
    conn = C.connect(readonly=True)
    try:
        d = evaluar(conn.cursor())
        gsh = conn.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
        maxcs = conn.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
    finally:
        C.cerrar_lector(conn)
    d = {**d, "gsh": gsh, "changeset": maxcs, "fecha": "2026-12-02",
         "schema": "N6_DISTANCIA_V1"}
    out = Path(args.out) if args.out else (RAIZ.parent / "estado" / f"N6_DISTANCIA_{maxcs}.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(d, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
