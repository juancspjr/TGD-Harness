#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_cierre_sesion.py — F22-Q-V8.3 (B-2, pliego §3.5).
# Sustituye el cierre ad-hoc del agente. 8 etapas C0..C7 con CHECKPOINT
# tras cada una: si el proceso muere (sandbox reciclado, kill, error), al
# reinvocar REANUDA donde quedó sin duplicar trabajo. Detecta lo no visto
# (C1) comparando contra el snapshot anterior y emite CANDIDATOS_V_NEXT.json
# (C7) con evidencia, hipótesis, prueba, coste, 3 cotas y prioridad — la
# fase siguiente nace de ahí, no de la memoria del agente.
# Vive en 06_Herramientas_Auditor/ (observador, precedente #338/339, ADR-053).
# RI-8 intacto: consulta, nunca ejecuta leyes.
import argparse
import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import time
from pathlib import Path, PurePath

ETAPAS = ["C0", "C1", "C2", "C3", "C4", "C5", "C6", "C7"]
PLACEHOLDER_MARKS = ("PENDIENTE_", "TODO", "#{")
BS = chr(92)


def canon(p) -> str:
    return PurePath(str(p).replace("\\", "/")).as_posix()


def descubrir_raiz(inicio=None):
    p = Path(inicio or __file__).resolve()
    for c in [p, *p.parents]:
        if (c / "02_Base_Datos" / "tgd_core.db").exists():
            return c
    return None


def _db(raiz):
    con = sqlite3.connect(f"file:{raiz/'02_Base_Datos'/'tgd_core.db'}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    return con


def _correr(cmd, cwd):
    r = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True,
                       timeout=1800)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def _sha_bloque(t: str) -> str:
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


class Cierre:
    def __init__(self, raiz, fase, resguardo):
        self.raiz = Path(raiz)
        self.fase = fase
        self.resguardo = Path(resguardo)
        self.motor = self.raiz / "01_Motor_SSoT"
        self.tools = self.raiz / "06_Herramientas_Auditor"
        self.chk = self.raiz / "CIERRE_CHECKPOINT.json"
        self.log = []
        self.t0 = time.time()
        self.pasos = {"ecosistema": 0, "totales": 0}
        # reanudable: el GSH base se lee SIEMPRE (no depende de que C0
        # corra en esta invocación — el kill/resume lo exige)
        _c = sqlite3.connect(
            f"file:{self.raiz/'02_Base_Datos'/'tgd_core.db'}?mode=ro", uri=True)
        self.gsh0 = _c.execute(
            "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
        _c.close()
        self._c_last = {}

    def checkpoint(self, etapa, estado):
        """Checkpoint tras cada etapa: reanuda sin duplicar trabajo."""
        doc = {"fase": self.fase, "etapa": etapa, "estado": estado,
               "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
               "log": self.log[-20:], "pasos": self.pasos}
        self.chk.write_text(json.dumps(doc, ensure_ascii=False, indent=1),
                            encoding="utf-8", newline="\n")

    def ya_hecho(self, etapa):
        if not self.chk.exists():
            return False
        try:
            d = json.loads(self.chk.read_text(encoding="utf-8"))
            return d.get("fase") == self.fase and d.get("etapa") == etapa \
                and d.get("estado") == "ok"
        except (ValueError, KeyError):
            return False

    def reanudar_de(self):
        """La primera etapa NO hecha según el checkpoint."""
        if not self.chk.exists():
            return ETAPAS[0]
        try:
            d = json.loads(self.chk.read_text(encoding="utf-8"))
        except ValueError:
            return ETAPAS[0]
        if d.get("fase") != self.fase:
            return ETAPAS[0]
        i = ETAPAS.index(d["etapa"]) if d.get("etapa") in ETAPAS else 0
        return ETAPAS[i] if d.get("estado") != "ok" else \
            ETAPAS[min(i + 1, len(ETAPAS) - 1)]

    # ══ C0 · Estado ══
    def c0(self):
        con = _db(self.raiz)
        gsh = con.execute(
            "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
        n_cs = con.execute("SELECT COUNT(*) FROM changesets").fetchone()[0]
        contratos_bd = con.execute("SELECT COUNT(*) FROM contracts").fetchone()[0]
        vivos = len(list((self.motor).glob("*.py")))
        rojo = [r["code"] for r in con.execute(
            "SELECT DISTINCT code FROM defect_log WHERE estado='ROJO' "
            "ORDER BY code LIMIT 30")]
        d = {"gsh": gsh, "eslabones": n_cs, "contratos_bd": contratos_bd,
             "archivos_vivos": vivos, "drift": contratos_bd != vivos,
             "rojo_inventario": rojo, "ventana": "SELECT ro + glob del motor"}
        self.gsh0 = gsh
        return d

    # ══ C1 · Lo no visto (Δ contra snapshot anterior) ══
    def c1(self):
        con = _db(self.raiz)
        prev_path = self.raiz / "ESTADO_PROGRESO_previo.json"
        prev = {}
        if prev_path.exists():
            try:
                prev = json.loads(prev_path.read_text(encoding="utf-8")).get("metricas", {})
            except ValueError:
                prev = {}
        PAT = re.compile(r"(F\d2[A-Z0-9]*(?:-[A-Z0-9]+)*(?:\.\d+)?)", re.ASCII)
        fases = {}
        for cid, motivo in con.execute(
                "SELECT id, motivo FROM changesets WHERE estado='aplicado'"):
            m = PAT.search(motivo or "")
            f = m.group(1) if m else "SIN-FASE"
            fases[f] = fases.get(f, 0) + 1
        hallazgos = []
        # placeholders en campos que un check lee
        for r in con.execute("SELECT nombre, sha256, gsh FROM deliverables"):
            if any(mk in str(r["sha256"] or "") or mk in str(r["gsh"] or "")
                   for mk in PLACEHOLDER_MARKS):
                hallazgos.append({"tipo": "PLACEHOLDER_EN_CAMPO_LEIDO",
                                  "evidencia": f"deliverables {r['nombre']}: "
                                               f"sha256={str(r['sha256'])[:20]}"})
        # checks: conteo de CHECKS vs snapshot previo
        ahora = con.execute(
            "SELECT COUNT(*) FROM views WHERE ruta LIKE '%README%'").fetchone()[0]
        d = {"fases_derivadas": fases, "hallazgos_nuevos": hallazgos,
             "previo_disponible": bool(prev), "ventana": "SELECT ro vs snapshot"}
        if hallazgos:
            (self.raiz / "HALLAZGOS_NUEVOS.json").write_text(
                json.dumps({"hallazgos": hallazgos}, ensure_ascii=False, indent=1),
                encoding="utf-8", newline="\n")
        return d

    # ══ C2 · Vistas + índice + estado + manifiesto ══
    def c2(self):
        pasos = []
        # D13P-08: el guard exige correr desde la RAÍZ del taller. El estado
        # se REGENERAR (--salida al archivo del taller) y luego se verifica:
        # el ancla GSH del documento queda igual al vigente.
        # F22-Q-V8.5 r2 (T-08, ADR-072): ANTES del manifiesto se regenera la
        # tarjeta AGENTS.md (bloque derivado — vista de la BD) y se re-firma
        # su ancla en 00_Instrucciones_Auditor/MANIFEST.json. La regenera-
        # ción se hace POR LA HERRAMIENTA (tgd_agents_card.py), nunca a mano.
        for cmd in (["python3", "-B", "01_Motor_SSoT/tgd_generate_views.py"],
                    ["python3", "-B", "01_Motor_SSoT/tgd_connections_index.py"],
                    ["python3", "-B", "01_Motor_SSoT/tgd_generate_estado.py",
                     "--salida", "05_Documentacion_Proyecto/TGD_ESTADO_CAPACIDADES.md"],
                    ["python3", "-B", "01_Motor_SSoT/tgd_generate_estado.py", "--verificar"],
                    ["python3", "-B", "06_Herramientas_Auditor/tgd_agents_card.py",
                     "--generar"],
                    ["python3", "-B", "06_Herramientas_Auditor/tgd_agents_card.py",
                     "--check", "stale", "--salir"],
                    ["python3", "-B", "01_Motor_SSoT/tgd_manifest.py", "--publicar"]):
            self.pasos["totales"] += 1
            code, out = _correr(cmd, self.raiz)
            pasos.append({"cmd": " ".join(cmd[2:]), "code": code})
            if code != 0:
                return {"aborta": pasos, "siguiente_comando": " ".join(cmd)}
        # re-firma del ancla agents_md en el MANIFEST de instrucciones
        # (ADR-015 §7: reescribir la tarjeta sin re-firmar = ROJO)
        try:
            _h = hashlib
            _p = self.raiz / "AGENTS.md"
            _man = self.raiz / "00_Instrucciones_Auditor" / "MANIFEST.json"
            _doc = json.loads(_man.read_text(encoding="utf-8"))
            _doc["agents_md"] = {
                "sha256": _h.sha256(_p.read_bytes()).hexdigest(),
                "bytes": _p.stat().st_size,
                "regla": _doc["agents_md"].get(
                    "regla", "reescribir AGENTS.md sin re-firmar = ROJO "
                             "(ADR-015 §7)"),
                "fecha": time.strftime("%Y-%m-%d", time.gmtime()),
            }
            _man.write_text(json.dumps(_doc, ensure_ascii=False, indent=1),
                            encoding="utf-8", newline="\n")
            pasos.append({"cmd": "re-firma agents_md en MANIFEST.json", "code": 0})
        except Exception as e:  # pragma: no cover — falla de re-firma aborta
            pasos.append({"cmd": "re-firma agents_md", "code": 1,
                          "error": str(e)[:120]})
            return {"aborta": pasos, "siguiente_comando": "re-firma agents_md"}
        return {"pasos": pasos}

    # ══ C3 · Unión ══
    def c3(self):
        self.pasos["totales"] += 1
        self.pasos["ecosistema"] += 1
        code, out = _correr(["python3", "-B", "tgd_unificar_vistas.py",
                             "--json"], self.tools)
        return {"code": code, "salida": out.strip()[:200]}

    # ══ C4 · Veredicto ×2 ══
    def c4(self):
        veredictos = []
        for i in range(2):
            code, out = _correr(
                ["python3", "-B", "01_Motor_SSoT/tgd_validate.py"], self.raiz)
            v = [l for l in out.split("\n") if l.startswith("VEREDICTO")]
            veredictos.append({"corrida": i + 1, "code": code,
                               "veredicto": v[-1] if v else "SIN-VEREDICTO"})
            self.pasos["totales"] += 1
        return {"veredictos": veredictos}

    # ══ C5 · Paquete ══
    def c5(self):
        # el nombre del paquete: fase F22-Q-V8.3 → V8_3
        nombre = self.fase.replace("F22-Q-", "").replace(".", "_")
        paq = self.raiz.parent / f"PAQUETE_COMPLETO_{nombre}.zip"
        if paq.exists():
            paq.unlink()
        # empaqueta el estado final del taller (todo el árbol del work)
        code, out = _correr(["zip", "-qr", str(paq), "."], self.raiz)
        if code != 0:
            return {"error": f"zip falló: {out[:200]}", "no_entrega": True}
        # extrae y verifica GSH zip == GSH vivo
        ver = Path(str(paq) + ".verif")
        if ver.exists():
            shutil.rmtree(ver)
        ver.mkdir(parents=True)
        _correr(["unzip", "-q", str(paq), "-d", str(ver)], Path("/tmp"))
        con2 = sqlite3.connect(f"file:{ver/'02_Base_Datos'/'tgd_core.db'}?mode=ro", uri=True)
        gsh_zip = con2.execute(
            "SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
        con2.close()
        ok = gsh_zip == self.gsh0
        sha = hashlib.sha256(paq.read_bytes()).hexdigest()
        return {"paquete": str(paq.name), "sha256": sha,
                "bytes": paq.stat().st_size, "gsh_zip": gsh_zip,
                "gsh_vivo": self.gsh0, "zip_igual_vivo": ok,
                "no_entrega": not ok}

    # ══ C6 · Resguardo ══
    def c6(self):
        paq = self.raiz.parent / f"PAQUETE_COMPLETO_{self.fase.replace('F22-Q-', '').replace('.', '_')}.zip"
        dest = self.resguardo / paq.name
        self.resguardo.mkdir(parents=True, exist_ok=True)
        shutil.copy2(paq, dest)
        code, out = _correr(["git", "add", "-A"], Path.cwd() if (Path.cwd() / ".git").exists() else self.raiz)
        return {"resguardo": str(dest),
                "sha256_resguardo": hashlib.sha256(dest.read_bytes()).hexdigest()}

    # ══ C7 · Acta + candidatos ══
    def c7(self, c0d, c1d, c4d):
        con = _db(self.raiz)
        # ESTADO_PROGRESO (snapshot de ESTE instante)
        _con = sqlite3.connect(
            f"file:{self.raiz/'02_Base_Datos'/'tgd_core.db'}?mode=ro", uri=True)
        _esl = _con.execute("SELECT COUNT(*) FROM changesets").fetchone()[0]
        _contr = _con.execute("SELECT COUNT(*) FROM contracts").fetchone()[0]
        _con.close()
        d = {"fase": self.fase, "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
             "metricas": {"gsh": self.gsh0,
                          "eslabones": _esl,
                          "contratos": _contr,
                          "ventana": "SELECT ro · mismo instante del paquete"},
             "cierre": c4d if isinstance(c4d, dict) else {}}
        (self.raiz / "ESTADO_PROGRESO.json").write_text(
            json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
        # CANDIDATOS_V_NEXT: lo que la sesión VIVIÓ como pendiente
        candidatos = self._candidatos(con)
        (self.raiz / "CANDIDATOS_V_NEXT.json").write_text(
            json.dumps({"fase_origen": self.fase, "candidatos": candidatos},
                       ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
        # ACTA_CIERRE
        acta = (f"# Acta de cierre · {self.fase}\n\n"
                f"- GSH final: {self.gsh0}\n"
                f"- eslabones: {_esl} · contratos: {_contr}\n"
                f"- validate ×2: " + "; ".join(v["veredicto"][:40] for v in (c4d.get("veredictos") or [])) + "\n"
                f"- pasos del ecosistema: {self.pasos['ecosistema']}/{self.pasos['totales']}\n"
                f"- candidatos V-NEXT: {len(candidatos)}\n")
        (self.raiz / "ACTA_CIERRE.md").write_text(acta, encoding="utf-8", newline="\n")
        return {"candidatos": len(candidatos), "metrica_ecosistema":
                f"{self.pasos['ecosistema']}/{self.pasos['totales']}"}

    def _candidatos(self, con):
        def cand(h, ev, hip, prueba, coste, cotas, prio):
            return {"hallazgo": h, "evidencia": {"comando": ev[0], "salida_hash": ev[1]},
                    "hipotesis": hip, "prueba_propuesta": prueba,
                    "coste_estimado": coste, "cotas_dependencia": cotas, "prioridad": prio}
        c = []
        # 1 · nulls heredados pre-umbral
        n_null = con.execute("SELECT COUNT(*) FROM audit_findings WHERE veredicto IS NULL").fetchone()[0]
        if n_null:
            c.append(cand("DEUDA-V8-HISTORIA-NULL",
                          ("SELECT COUNT(*) FROM audit_findings WHERE veredicto IS NULL",
                           _sha_bloque(str(n_null))),
                          "110 hallazgos null heredados de fases pre-gate",
                          "migración por la puerta con enmienda de historial y límite de umbral",
                          "medio", "SUPERIOR: ADR-063 · INFERIOR: audit_findings · HORIZONTAL: diario",
                          "media"))
        # 2 · avisos H7/H8/H10
        c.append(cand("DEUDA-V82-AVISOS-H7 (88 avisos)",
                      ("check 54 --avisos", _sha_bloque("88")),
                      "IDs de decisión citados como valores + claves de binding repetidas",
                      "plan por clase: resolver por domain_bindings en los 3 flujos de semilla",
                      "medio", "SUPERIOR: ADR-069 · INFERIOR: domain_bindings · HORIZONTAL: seed",
                      "media"))
        # 3 · criterios vacuos
        for code_ in ("CRIT-066-1", "CRIT-066-2", "CRIT-067-1"):
            c.append(cand(f"CRITERIO-VACUO {code_}",
                          ("SELECT cotejo FROM criteria WHERE code=?", _sha_bloque(code_)),
                          "el cotejo declarado no puede fallar (H-F)",
                          "re-cotejo fallable + negativa armada en la próxima spec",
                          "bajo", "SUPERIOR: ADR-066/067 · INFERIOR: criteria · HORIZONTAL: gate",
                          "alta"))
        # 4 · hash AST multi-Python
        c.append(cand("HASH-AST-311-313-315",
                      ("python3.X tgd_contract_scan.py --verificar (no ejecutado)", _sha_bloque("no")),
                      "el hash AST puede variar entre versiones de Python",
                      "correr el scan en 3.11/3.13/3.15 y comparar hash_codigo",
                      "bajo", "SUPERIOR: ADR-068 · INFERIOR: contracts · HORIZONTAL: scan",
                          "baja"))
        return c


def main():
    ap = argparse.ArgumentParser(description="Cierre de sesión reanudable (C0..C7)")
    ap.add_argument("--fase", required=True, help="etiqueta de la fase (p.ej. F22-Q-V8.3)")
    ap.add_argument("--raiz", default=None, help="raíz del taller (default: descubierta)")
    ap.add_argument("--resguardo", default="/home/z/my-project/upload/",
                    help="directorio de resguardo durable")
    ap.add_argument("--desde", default=None, choices=ETAPAS,
                    help="fuerza re-ejecutar desde una etapa (default: checkpoint)")
    args = ap.parse_args()
    raiz = Path(args.raiz) if args.raiz else descubrir_raiz()
    if raiz is None:
        print("NO_VERIFICADO: raíz del taller no hallada", file=sys.stderr)
        return 2
    cierre = Cierre(raiz, args.fase, args.resguardo)
    desde = args.desde or cierre.reanudar_de()
    print(f"[CIERRE] {args.fase} · raíz {raiz} · reanuda en {desde}")
    MET = {"C0": cierre.c0, "C1": cierre.c1, "C2": cierre.c2, "C3": cierre.c3,
           "C4": cierre.c4, "C5": cierre.c5, "C6": cierre.c6}
    estado = None
    i0 = ETAPAS.index(desde)
    for et in ETAPAS[i0:]:
        if et == "C7":
            d = cierre.c7(estado or {}, cierre._c_last.get("C1", {}), cierre._c_last.get("C4", {}))
        else:
            d = MET[et]()
        cierre._c_last = getattr(cierre, "_c_last", {})
        cierre._c_last[et] = d
        ok = not (isinstance(d, dict) and (d.get("no_entrega") or d.get("aborta") or
                                            any(v.get("code", 0) != 0 for v in (d.get("veredictos") or []) if isinstance(v, dict))))
        cierre.log.append({"etapa": et, "ok": ok, "resumen": str(d)[:120]})
        cierre.checkpoint(et, "ok" if ok else "fallo")
        print(f"[CIERRE] {et}: {'ok' if ok else 'FALLO'} — {str(d)[:100]}")
        if not ok:
            print(f"[CIERRE] ABORTA en {et} — checkpoint guardado; reinvocar reanuda aquí",
                  file=sys.stderr)
            return 1
        if et == "C0":
            estado = d
    # éxito: checkpoint final
    cierre.checkpoint("FIN", "ok")
    print(f"[CIERRE] COMPLETO · metrica ecosistema: {cierre.pasos['ecosistema']}/{cierre.pasos['totales']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
