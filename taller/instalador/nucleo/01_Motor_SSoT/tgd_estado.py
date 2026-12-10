# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> tgd_core.db (lectura); filesystem -> estado/checkpoint.
"""O-D · ESTADO-VERAZ + GOBERNADOR-VIVO (O4).

El checkpoint se DERIVA de un único snapshot del SSoT. Antes de escribir,
lee el checkpoint anterior y nombra todas las afirmaciones que la fuente
contradice. Los artefactos de otro GSH se publican como HISTORICOS; nunca
se copian sus cifras como si fueran el estado vivo.

Uso:
  python od_estado.py                 # lee -> compara -> escribe
  python od_estado.py --dry-run       # lee -> compara -> NO escribe
  python od_estado.py --verificar     # re-deriva y comprueba el checkpoint
  --estado-dir <dir>                  # aísla lectura/escritura de estado/
"""
import argparse
import ast
import copy
import datetime
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

import tgd_common as _C
R = Path(_C.BASE_DIR).parents[1]
T = Path(_C.BASE_DIR).parents[0]
DB = T / "02_Base_Datos" / "tgd_core.db"
E_DEFECTO = R / "estado"


def sha_archivo(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def generador():
    return {"ruta": "taller/01_Motor_SSoT/tgd_estado.py",
            "sha256": sha_archivo(Path(__file__).resolve())}


def _estado_dir(estado_dir):
    return Path(estado_dir).resolve() if estado_dir else E_DEFECTO


def validar_json():
    r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py",
                        "--json", "--sin-diario"],
                       cwd=str(T), capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    try:
        return json.loads((r.stdout or "").strip().splitlines()[-1])
    except Exception:
        return {"veredicto": "NO_VERIFICADO", "error": (r.stderr or "")[-160:]}


def verificar_contratos():
    r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_contract_scan.py",
                        "--verificar"], cwd=str(T), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    txt = ((r.stdout or "") + (r.stderr or "")).strip()
    return {"exit": r.returncode,
            "veredicto": "VERDE" if r.returncode == 0 and "VEREDICTO: VERDE" in txt else "ROJO",
            "tail": txt.splitlines()[-1][:200] if txt else ""}


def verificar_registro():
    r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_verif_reg.py", "verify"],
                       cwd=str(T), capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    try:
        d = json.loads((r.stdout or "").strip().splitlines()[-1])
    except Exception:
        return {"estado": "NO_VERIFICADO", "exit": r.returncode,
                "error": (r.stderr or r.stdout or "")[-160:]}
    d["exit"] = r.returncode
    return d


def _numero_nombre(p):
    m = re.search(r"(\d+)", p.stem)
    return int(m.group(1)) if m else -1


def _ultimo(pat, estado_dir):
    ps = sorted(Path(estado_dir).glob(pat), key=lambda p: (_numero_nombre(p), p.name))
    return ps[-1] if ps else None


def _inventario(pat, estado_dir):
    p = _ultimo(pat, estado_dir)
    if not p:
        return {"estado": "NO_MEDIDO"}
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        return {"nid": d.get("nid"), "total": d.get("total"),
                "fuera": d.get("fuera_de_casa"), "sin_clase": d.get("sin_clase"),
                "en_casa": d.get("en_casa"), "excepciones": d.get("excepcion_declarada"),
                "archivo": p.name, "sha256": sha_archivo(p), "gsh": d.get("gsh"),
                "estado": "ACTUAL" if d.get("gsh") else "HISTORICO_SIN_GSH"}
    except ValueError:
        return {"estado": "ILEGIBLE", "archivo": p.name}


def _bateria(gsh, estado_dir):
    p = Path(estado_dir) / "PACKAGE_FINAL.out"
    if not p.is_file():
        return {"estado": "NO_MEDIDO"}
    t = p.read_text(encoding="utf-8", errors="replace")
    g = re.search(r"GSH_CERTIFICADO:\s*([0-9a-f]{64})", t)
    b = re.search(r"BATER[IÍ]A:\s*(\d+)/(\d+)", t)
    z = re.search(r"sha256 del zip\s*:\s*([0-9a-f]{64})", t)
    ga = g.group(1) if g else None
    return {"gsh_archivo": ga, "gsh_vivo": gsh,
            "estado": "ACTUAL" if ga and ga == gsh else ("HISTORICA" if ga else "SIN_GSH"),
            "bateria": f"{b.group(1)}/{b.group(2)}" if b else None,
            "zip_sha256": z.group(1) if z else None,
            "archivo": p.name, "sha256": sha_archivo(p)}


def _faro(cur):
    _old = os.getcwd()
    try:
        sys.path.insert(0, str(T / "01_Motor_SSoT"))
        os.chdir(str(T))
        import tgd_faro as F
        return F.derivar(cur)
    except Exception as exc:
        return {"estado": "NO_MEDIDO", "error": str(exc)[:200]}
    finally:
        os.chdir(_old)


def _clasificacion_gate():
    """Conteo estructural de las descripciones declaradas por el validador."""
    fuentes = (("tgd_validate.py", "CHECKS"),
               ("tgd_diagnostic_check.py", "CHECKS_ADV"),
               ("tgd_diagnostic_check.py", "CHECKS_CAP"),
               ("tgd_capability_check.py", "CHECKS_CAP"))
    conteo = {"declaracion": 0, "cumplimiento": 0, "sin_etiqueta": 0, "total": 0}
    vistos = set()
    for fn, nombre in fuentes:
        p = T / "01_Motor_SSoT" / fn
        if not p.is_file():
            continue
        tree = ast.parse(p.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            vals = []
            if isinstance(node, ast.Assign) and isinstance(node.value, (ast.List, ast.Tuple)):
                if any(isinstance(t, ast.Name) and t.id == nombre for t in node.targets):
                    vals = node.value.elts
            elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                  and isinstance(node.func.value, ast.Name) and node.func.value.id == "CHECKS"
                  and node.func.attr == "append" and node.args):
                vals = [node.args[0]]
            for el in vals:
                if not isinstance(el, ast.Tuple) or len(el.elts) < 2:
                    continue
                try:
                    code = ast.literal_eval(el.elts[0])
                    desc = ast.literal_eval(el.elts[1])
                except Exception:
                    continue
                clave = (fn, str(code))
                if clave in vistos:
                    continue
                vistos.add(clave)
                conteo["total"] += 1
                if desc.startswith("[DECLARACION]"):
                    conteo["declaracion"] += 1
                elif desc.startswith("[CUMPLIMIENTO]"):
                    conteo["cumplimiento"] += 1
                else:
                    conteo["sin_etiqueta"] += 1
    conteo["fuente"] = "AST de CHECKS/CHECKS_ADV/CHECKS_CAP + CHECKS.append(PANEL-SSOT)"
    return conteo


def _historico(estado_dir):
    p = Path(estado_dir) / "DENOMINADOR_EXAMEN.json"
    if not p.is_file():
        return {"estado": "AUSENTE", "archivo": p.name}
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        return {"estado": "HISTORICO", "archivo": p.name,
                "sha256": sha_archivo(p), "gsh": d.get("gsh"),
                "changeset": d.get("changeset")}
    except ValueError:
        return {"estado": "ILEGIBLE", "archivo": p.name, "sha256": sha_archivo(p)}


def derivar(estado_dir=None):
    E = _estado_dir(estado_dir)
    v = validar_json()
    contratos = verificar_contratos()
    registro = verificar_registro()
    x = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
    try:
        x.execute("PRAGMA query_only=ON")
        x.execute("BEGIN")
        cur = x.cursor()
        gsh = cur.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
        max_cs = cur.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
        aplicados = cur.execute("SELECT COUNT(*) FROM changesets WHERE estado='aplicado'").fetchone()[0]
        adv_umbral = cur.execute("SELECT value FROM ssot_meta WHERE key='ADV_UMBRAL'").fetchone()[0]
        adv_frescura = cur.execute("SELECT value FROM ssot_meta WHERE key='ADV_FRESCURA_DESDE'").fetchone()[0]
        cap_desde = cur.execute("SELECT value FROM ssot_meta WHERE key='CAPACIDADES_SIN_NEGATIVA_DESDE'").fetchone()[0]
        capacidades_total = cur.execute("SELECT COUNT(*) FROM capabilities").fetchone()[0]
        capacidades_activas = cur.execute("SELECT COUNT(*) FROM capabilities WHERE COALESCE(estado,'')!='RETIRADA'").fetchone()[0]
        criterios_total = cur.execute("SELECT COUNT(*) FROM criteria WHERE superseded_by IS NULL").fetchone()[0]
        criterios_superseded = cur.execute("SELECT COUNT(*) FROM criteria WHERE superseded_by IS NOT NULL").fetchone()[0]
        criterios_estado = dict(cur.execute("SELECT contraejemplo_estado,COUNT(*) FROM criteria WHERE superseded_by IS NULL GROUP BY contraejemplo_estado"))
        criterios_ejecutado = criterios_estado.get("EJECUTADO", 0)
        deudas_abiertas = cur.execute("SELECT COUNT(*) FROM debts WHERE estado!='cerrada'").fetchone()[0]
        deudas_estado = dict(cur.execute("SELECT estado,COUNT(*) FROM debts WHERE estado!='cerrada' GROUP BY estado"))
        contratos_total = cur.execute("SELECT COUNT(*) FROM contracts").fetchone()[0]
        enlaces_total = cur.execute(
            "SELECT COUNT(*) FROM capability_criteria cc JOIN capabilities c ON c.id=cc.capability_id "
            "JOIN criteria cr ON cr.code=cc.criterion_code WHERE cr.superseded_by IS NULL "
            "AND COALESCE(c.estado,'')!='RETIRADA'").fetchone()[0]
        enlaces_ejecutados = cur.execute(
            "SELECT COUNT(*) FROM capability_criteria cc JOIN criteria cr ON cr.code=cc.criterion_code "
            "JOIN capabilities c ON c.id=cc.capability_id WHERE cr.superseded_by IS NULL "
            "AND cr.contraejemplo_estado='EJECUTADO' "
            "AND COALESCE(c.estado,'')!='RETIRADA'").fetchone()[0]
        criterios_enlazados = cur.execute(
            "SELECT COUNT(*) FROM criteria c WHERE c.superseded_by IS NULL AND EXISTS (SELECT 1 FROM capability_criteria cc WHERE cc.criterion_code=c.code)").fetchone()[0]
        sys.path.insert(0, str(T / "01_Motor_SSoT"))
        import tgd_capability_registry as REG
        nn = cur.execute(
            "SELECT COUNT(*) FROM capabilities c WHERE COALESCE(c.estado,'')!='RETIRADA' AND EXISTS ("
            " SELECT 1 FROM capability_criteria cc WHERE cc.capability_id=c.id) AND NOT EXISTS ("
            " SELECT 1 FROM capability_criteria cc JOIN criteria cr ON cr.code=cc.criterion_code "
            " WHERE cc.capability_id=c.id AND NOT " + REG.COBERTURA + ")").fetchone()[0]
        hallazgos = cur.execute("SELECT COUNT(*) FROM audit_findings").fetchone()[0]
        hallazgos_log = cur.execute("SELECT COUNT(*) FROM audit_findings WHERE json_extract(antes,'$.log') IS NOT NULL").fetchone()[0]
        faro = _faro(cur)
        gsh_despues = cur.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()[0]
    finally:
        x.close()

    gate = _clasificacion_gate()
    _ep_path = E / "GATE_EPISTEMIC_STATUS.json"
    if _ep_path.is_file():
        try:
            _ep = json.loads(_ep_path.read_text(encoding="utf-8"))
            gate["epistemico"] = {"gsh": _ep.get("gsh"), "conteo": _ep.get("conteo"),
                                  "denominador": _ep.get("denominador")}
        except (OSError, ValueError):
            gate["epistemico"] = {"estado": "ILEGIBLE"}
    inventario = _inventario("INVENTARIO_CASAS_*.json", E)
    inventario_crudo = _inventario("INVENTARIO_CRUDO_*.json", E)
    bateria = _bateria(gsh, E)
    consistente = (gsh == gsh_despues == v.get("gsh") == faro.get("gsh")
                   and not v.get("toctou", True))
    if not consistente and v.get("veredicto") == "VERDE":
        v["veredicto"] = "NO_VERIFICADO"
        v["error_snapshot"] = "GSH/TOCTOU no coincide entre BD, validate y faro"
    n6 = (faro.get("termino") or {}).get("n6")
    examen = {
        "criterios": (f"{criterios_ejecutado}/{criterios_total} EJECUTADO; "
                      f"{criterios_estado.get('TECHO_DECLARADO', 0)} TECHO_DECLARADO; "
                      f"{criterios_total - criterios_ejecutado - criterios_estado.get('TECHO_DECLARADO', 0)} no ejecutados; "
                      f"{criterios_superseded} superseded"),
        "capacidades_completas": (f"N/N {nn}/{capacidades_activas} activas; "
                                  f"{capacidades_total} en registro; {deudas_abiertas} deudas abiertas"),
        "cobertura": (f"{criterios_ejecutado}/{criterios_total} criterios EJECUTADO; "
                      f"enlaces {enlaces_ejecutados}/{enlaces_total}; "
                      f"criterios enlazados {criterios_enlazados}/{criterios_total}"),
        "faro": {"compuesto": faro.get("compuesto"), "cuello": faro.get("cuello"),
                 "funcion": (faro.get("indices") or {}).get("funcion", {}).get("actual"),
                 "autonomia": (faro.get("indices") or {}).get("autonomia", {}).get("actual"),
                 "n6": n6},
        "gate": gate,
        "registro": registro,
        "auditoria": {"hallazgos": hallazgos, "con_log": hallazgos_log,
                      "sin_log": hallazgos - hallazgos_log},
        "n6": n6,
        "casas": inventario,
    }
    return {
        "gsh": gsh,
        "max_changeset": max_cs,
        "changesets_aplicados": aplicados,
        "adv_umbral": adv_umbral,
        "adv_frescura_desde": adv_frescura,
        "cap_desde": cap_desde,
        "capacidades": capacidades_total,
        "capacidades_activas": capacidades_activas,
        "capacidades_nn": nn,
        "criterios": criterios_total,
        "criterios_ejecutado": criterios_ejecutado,
        "criterios_superseded": criterios_superseded,
        "criterios_estado": criterios_estado,
        "deudas_abiertas": deudas_abiertas,
        "deudas_estado": deudas_estado,
        "enlaces": {"total": enlaces_total, "ejecutados": enlaces_ejecutados,
                    "criterios_enlazados": criterios_enlazados},
        "contratos": contratos,
        "contratos_total": contratos_total,
        "validate": {"veredicto": v.get("veredicto"), "n_conformes": v.get("n_conformes"),
                     "n_total": v.get("n_total"), "rojos": [r.get("code") for r in v.get("rojos", [])],
                     "gsh": v.get("gsh"), "toctou": v.get("toctou")},
        "snapshot_consistente": consistente,
        "denominador": (f"criterios {criterios_ejecutado}/{criterios_total}; "
                        f"capacidades N/N {nn}/{capacidades_activas}; "
                        f"deudas abiertas {deudas_abiertas}; gate {v.get('n_conformes')}/{v.get('n_total')}; "
                        f"N6={n6}"),
        "faro": faro,
        "inventario": inventario,
        "inventario_crudo": inventario_crudo,
        "bateria": bateria,
        "examen": examen,
        "historico": {"denominador_examen": _historico(E)},
        "generador": generador(),
        "generado": datetime.datetime.now().isoformat(timespec="seconds"),
        "derivado_de": ["ssot_meta", "changesets", "capabilities", "capability_criteria",
                        "criteria", "debts", "contracts", "audit_findings",
                        "tgd_validate --json", "tgd_contract_scan --verificar",
                        "tgd_faro.derivar", "tgd_verif_reg verify"],
    }


def _diff(afirmado, real, path=""):
    falsas = []
    if isinstance(afirmado, dict) and isinstance(real, dict):
        for k in sorted(set(afirmado) | set(real)):
            if not path and k in ("generado", "generador"):
                continue
            ruta = f"{path}.{k}" if path else k
            falsas += _diff(afirmado.get(k), real.get(k), ruta)
    elif afirmado != real:
        falsas.append({"claim": path or "(raiz)", "afirmado": afirmado, "real": real,
                       "code": "ESTADO_FALSO"})
    return falsas


def verificar(afirmado, real):
    """Todas las afirmaciones actuales que la fuente contradice."""
    if not isinstance(afirmado, dict) or not afirmado:
        return []
    falsas = _diff(afirmado, real)
    ga = afirmado.get("generador") or {}
    if ga.get("sha256") and ga["sha256"] != real["generador"]["sha256"]:
        falsas.append({"claim": "generador.sha256", "afirmado": ga["sha256"],
                       "real": real["generador"]["sha256"],
                       "code": "GENERADOR_NO_REGISTRADO"})
    return falsas


def _escribir_json(path, dato):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(dato, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, path)


def ejecutar(estado_dir=None, dry_run=False, modo_verificar=False):
    E = Path(estado_dir) if estado_dir else E_DEFECTO
    check = E / "CHECKPOINT_VERAZ.json"
    previo = {}
    if check.is_file():
        try:
            previo = json.loads(check.read_text(encoding="utf-8"))
        except ValueError:
            previo = {"_ilegible": True}

    real = derivar(E)
    falsas = verificar(previo, real)
    if modo_verificar:
        print(json.dumps({"ok": not falsas, "falsas": falsas,
                          "gsh": real.get("gsh"), "snapshot_consistente": real.get("snapshot_consistente")},
                         ensure_ascii=False, indent=1))
        return 0 if not falsas and real.get("snapshot_consistente") else 1

    for bloque in ("faro", "inventario", "inventario_crudo", "bateria"):
        r = real.get(bloque) or {}
        if r.get("estado") in ("NO_MEDIDO", "ILEGIBLE", "SIN_GSH"):
            falsas.append({"claim": f"{bloque}.estado", "afirmado": "medido",
                           "real": r.get("estado"), "code": "NO_MEDIDO"})
    if not real.get("snapshot_consistente"):
        falsas.append({"claim": "snapshot_consistente", "afirmado": True,
                       "real": False, "code": "SNAPSHOT_NO_CONSISTENTE"})

    if not dry_run:
        texto = json.dumps(real, ensure_ascii=False, indent=1)
        _escribir_json(check, real)
        _escribir_json(E / "ADV_CHECKPOINT.json", real)
        gov_p = E / "GOBERNADOR.json"
        gov = json.loads(gov_p.read_text(encoding="utf-8")) if gov_p.is_file() else {"fases": []}
        if not gov["fases"]:
            gov["fases"] = [
                {"fase": "C2", "changeset": 525, "resultado": "a",
                 "nota": "ROJO H01/NEW-02/SPEC-ANCLA/ADV cerrados"},
                {"fase": "ADV", "changeset": 528, "resultado": "c", "nota": "CRIT-075-1 ejecutable"},
                {"fase": "BAT-F", "changeset": 529, "resultado": "c", "nota": "CRIT-076-1 ejecutable"},
                {"fase": "INSTRUMENTO", "changeset": 533, "resultado": "c",
                 "nota": "CRIT-077-1 y CRIT-078-1 ejecutables"},
                {"fase": "O1-sandbox", "changeset": None, "resultado": "none",
                 "nota": "P24.8 resuelto en sandbox sin aplicar"},
            ]
        sin_pago = 0
        for f in reversed(gov["fases"]):
            if f.get("resultado") in ("a", "b", "c"):
                break
            sin_pago += 1
        gov["sin_pago_consecutivos"] = sin_pago
        gov["dispara"] = sin_pago >= 3
        gov["regla"] = "al tercer eslabon de verificador sin (a/b/c): parar y re-planificar"
        _escribir_json(gov_p, gov)

    mal = copy.deepcopy(real)
    mal["adv_umbral"] = None
    mal["max_changeset"] = (real["max_changeset"] or 1) - 1
    mal["criterios_ejecutado"] = real["criterios_ejecutado"] - 1
    mal["deudas_abiertas"] = real["deudas_abiertas"] + 1
    mal["examen"]["criterios"] = "cifra envenenada"
    mal["examen"]["faro"]["compuesto"] = -1
    mal["validate"]["gsh"] = "0" * 64
    detectadas = verificar(mal, real)
    claims = {d["claim"] for d in detectadas}
    esperadas = {"adv_umbral", "max_changeset", "criterios_ejecutado", "deudas_abiertas",
                 "examen.criterios", "examen.faro.compuesto", "validate.gsh"}
    res = {"falsas_del_previo": falsas,
           "negativa": {"manipulado": {k: mal[k] for k in sorted(esperadas) if k in mal},
                        "detectadas": detectadas, "armada": esperadas <= claims},
           "escritura": "NO (--dry-run)" if dry_run else "SI"}
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0 if not falsas else 1


def main():
    ap = argparse.ArgumentParser(description="Estado veraz: leer antes de escribir (O4)")
    ap.add_argument("--dry-run", action="store_true", help="compara y NO escribe")
    ap.add_argument("--verificar", action="store_true",
                    help="re-deriva y comprueba todas las afirmaciones del checkpoint")
    ap.add_argument("--estado-dir", default=str(E_DEFECTO),
                    help="directorio de estado (pruebas; por defecto estado/ real)")
    args = ap.parse_args()
    return ejecutar(args.estado_dir, args.dry_run, args.verificar)


if __name__ == "__main__":
    sys.exit(main())
