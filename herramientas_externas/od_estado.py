# -*- coding: utf-8 -*-
"""O-D · ESTADO-VERAZ + GOBERNADOR-VIVO (O4).

El checkpoint se DERIVA del SSoT. Antes de escribir, se LEE el checkpoint
anterior y se compara contra la fuente: las afirmaciones falsas se nombran.
El generador declara su sha256; --verificar detecta una herramienta editada
sin volver a registrar (GENERADOR_NO_REGISTRADO).

Uso:
  python od_estado.py                 # lee -> compara -> escribe
  python od_estado.py --dry-run       # lee -> compara -> NO escribe
  python od_estado.py --verificar     # comprueba el sha del generador
  --estado-dir <dir>                  # aisla la prueba (no toca estado/ real)
"""
import argparse
import datetime
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
DB = T / "02_Base_Datos" / "tgd_core.db"
E_DEFECTO = R / "estado"


def sha_archivo(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def generador():
    return {"ruta": "herramientas_externas/od_estado.py",
            "sha256": sha_archivo(Path(__file__).resolve())}


def q1(sql, *a):
    x = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
    try:
        r = x.execute(sql, a).fetchone()
        return r[0] if r else None
    finally:
        x.close()


def meta(k):
    return q1("SELECT value FROM ssot_meta WHERE key=?", k)


def validar_json():
    r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py",
                        "--json", "--sin-diario"],
                       cwd=str(T), capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    try:
        return json.loads((r.stdout or "").strip().splitlines()[-1])
    except Exception:
        return {"veredicto": "NO_VERIFICADO", "error": (r.stderr or "")[-120:]}


def derivar():
    v = validar_json()
    return {
        "gsh": meta("GLOBAL_STATE_HASH"),
        "max_changeset": q1("SELECT MAX(id) FROM changesets"),
        "changesets_aplicados": q1("SELECT COUNT(*) FROM changesets WHERE estado='aplicado'"),
        "adv_umbral": meta("ADV_UMBRAL"),
        "adv_frescura_desde": meta("ADV_FRESCURA_DESDE"),
        "cap_desde": meta("CAPACIDADES_SIN_NEGATIVA_DESDE"),
        "capacidades": q1("SELECT COUNT(*) FROM capabilities"),
        "criterios": q1("SELECT COUNT(*) FROM criteria"),
        "criterios_ejecutado": q1("SELECT COUNT(*) FROM criteria WHERE contraejemplo_estado='EJECUTADO'"),
        "deudas_abiertas": q1("SELECT COUNT(*) FROM debts WHERE estado!='cerrada'"),
        "contratos": q1("SELECT COUNT(*) FROM contracts"),
        "validate": {"veredicto": v.get("veredicto"), "n_conformes": v.get("n_conformes"),
                     "n_total": v.get("n_total"),
                     "rojos": [r.get("code") for r in v.get("rojos", [])]},
        "denominador": "fijo: len(PRUEBAS)=95 (SIN registro de ciclo de vida: O-C pendiente)",
        "generador": generador(),
        "generado": datetime.datetime.now().isoformat(timespec="seconds"),
        "derivado_de": ["ssot_meta", "changesets", "capabilities", "criteria", "debts",
                        "contracts", "tgd_validate --json"],
    }


def verificar(afirmado, real):
    """Afirmaciones del checkpoint ANTERIOR que la fuente contradice (antes de escribir)."""
    falsas = []
    if not isinstance(afirmado, dict) or not afirmado:
        return falsas
    for k in ("gsh", "max_changeset", "adv_umbral", "adv_frescura_desde", "capacidades",
              "criterios", "deudas_abiertas", "contratos"):
        if k in afirmado and afirmado[k] != real[k]:
            falsas.append({"claim": k, "afirmado": afirmado[k], "real": real[k],
                           "code": "ESTADO_FALSO"})
    va = afirmado.get("validate") or {}
    vr = real["validate"]
    for k in ("veredicto", "n_conformes", "n_total"):
        if k in va and va[k] != vr[k]:
            falsas.append({"claim": f"validate.{k}", "afirmado": va[k], "real": vr[k],
                           "code": "ESTADO_FALSO"})
    if "rojos" in va and set(va["rojos"] or []) != set(vr["rojos"] or []):
        falsas.append({"claim": "validate.rojos", "afirmado": va["rojos"], "real": vr["rojos"],
                       "code": "ESTADO_FALSO"})
    ga = afirmado.get("generador") or {}
    if ga.get("sha256") and ga["sha256"] != real["generador"]["sha256"]:
        falsas.append({"claim": "generador.sha256", "afirmado": ga["sha256"],
                       "real": real["generador"]["sha256"],
                       "code": "GENERADOR_NO_REGISTRADO"})
    return falsas


def escanear_prosa(obj, real, path=""):
    falsas = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            falsas += escanear_prosa(v, real, f"{path}/{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            falsas += escanear_prosa(v, real, f"{path}[{i}]")
    elif isinstance(obj, str):
        s = obj.lower()
        if ("no aplicado" in s or "sin aplicar" in s or "preparado" in s and "g3" in s):
            if real.get("adv_umbral"):
                falsas.append({"claim": path or "(texto)", "afirmado": obj[:120],
                               "real": f"ADV_UMBRAL={real['adv_umbral']} (aplicado)",
                               "code": "ESTADO_FALSO"})
    return falsas


def main():
    ap = argparse.ArgumentParser(description="Estado veraz: leer antes de escribir (O4)")
    ap.add_argument("--dry-run", action="store_true", help="compara y NO escribe")
    ap.add_argument("--verificar", action="store_true",
                    help="solo comprueba el sha256 del generador contra el checkpoint")
    ap.add_argument("--estado-dir", default=str(E_DEFECTO),
                    help="directorio de estado (pruebas; por defecto estado/ real)")
    args = ap.parse_args()
    E = Path(args.estado_dir)
    check = E / "CHECKPOINT_VERAZ.json"
    previo = {}
    if check.is_file():
        try:
            previo = json.loads(check.read_text(encoding="utf-8"))
        except ValueError:
            previo = {"_ilegible": True}

    if args.verificar:
        g = previo.get("generador") or {}
        actual = generador()["sha256"]
        ok = bool(g.get("sha256")) and g["sha256"] == actual
        out = {"generador_actual": actual, "generador_declarado": g.get("sha256"),
               "ok": ok, "code": None if ok else "GENERADOR_NO_REGISTRADO"}
        print(json.dumps(out, ensure_ascii=False))
        return 0 if ok else 1

    real = derivar()
    falsas = verificar(previo, real)
    if not args.dry_run:
        E.mkdir(parents=True, exist_ok=True)
        (E / "CHECKPOINT_VERAZ.json").write_text(
            json.dumps(real, ensure_ascii=False, indent=1), encoding="utf-8")
        (E / "ADV_CHECKPOINT.json").write_text(
            json.dumps(real, ensure_ascii=False, indent=1), encoding="utf-8")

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
        gov_p.write_text(json.dumps(gov, ensure_ascii=False, indent=1), encoding="utf-8")

    mal = dict(real)
    mal["adv_umbral"] = None
    mal["max_changeset"] = (real["max_changeset"] or 1) - 1
    detectadas = verificar(mal, real)
    res = {"real": real, "previo_afirmado": previo, "falsas_del_previo": falsas,
           "negativa": {"manipulado": {"adv_umbral": None,
                                       "max_changeset": mal["max_changeset"]},
                        "detectadas": detectadas, "armada": len(detectadas) >= 2},
           "escritura": "NO (--dry-run)" if args.dry_run else "SI"}
    print(json.dumps({k: res[k] for k in ("falsas_del_previo", "negativa", "escritura")},
                     ensure_ascii=False, indent=1))
    return 0 if not falsas else 1


if __name__ == "__main__":
    sys.exit(main())
