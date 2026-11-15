# -*- coding: utf-8 -*-
"""O-D · ESTADO-VERAZ + GOBERNADOR-VIVO.
El checkpoint se DERIVA del SSoT en cada escritura; el verificador compara las
afirmaciones persistidas contra la fuente y nombra las falsas.
El gobernador cuenta eslabones de verificador sin resultado pagado (a/b/c), acumula
entre sesiones y dispara al tercero."""
import json, sqlite3, subprocess, sys, datetime
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
E = R / "estado"
DB = T / "02_Base_Datos" / "tgd_core.db"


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
    r = subprocess.run([sys.executable, "-B", "01_Motor_SSoT/tgd_validate.py", "--json", "--sin-diario"],
                       cwd=str(T), capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        return json.loads((r.stdout or "").strip().splitlines()[-1])
    except Exception:
        return {"veredicto": "NO_VERIFICADO", "error": (r.stderr or "")[-120:]}


def derivar():
    v = validar_json()
    d = {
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
                     "n_total": v.get("n_total"), "rojos": [r.get("code") for r in v.get("rojos", [])]},
        "denominador": ("fijo: len(PRUEBAS)=95 (SIN registro de ciclo de vida: O-C pendiente)"),
        "generado": datetime.datetime.now().isoformat(timespec="seconds"),
        "derivado_de": ["ssot_meta", "changesets", "capabilities", "criteria", "debts", "contracts",
                        "tgd_validate --json"],
    }
    return d


def verificar(afirmado, real):
    """Devuelve las afirmaciones falsas (D: afirmar algo que la fuente contradice)."""
    falsas = []
    for k in ("gsh", "max_changeset", "adv_umbral", "adv_frescura_desde", "capacidades", "criterios"):
        if k in afirmado and afirmado[k] != real[k]:
            falsas.append({"claim": k, "afirmado": afirmado[k], "real": real[k],
                           "code": "ESTADO_FALSO"})
    v = afirmado.get("validate") or {}
    if v.get("n_total") and v.get("n_total") != real["validate"]["n_total"]:
        falsas.append({"claim": "validate.n_total", "afirmado": v.get("n_total"),
                       "real": real["validate"]["n_total"], "code": "ESTADO_FALSO"})
    return falsas


def escanear_prosa(obj, real, path=""):
    """Afirmaciones en prosa que la fuente contradice (el defecto medido del checkpoint viejo)."""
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
                               "real": f"ADV_UMBRAL={real['adv_umbral']} (aplicado)", "code": "ESTADO_FALSO"})
    return falsas


real = derivar()
(E / "CHECKPOINT_VERAZ.json").write_text(json.dumps(real, ensure_ascii=False, indent=1), encoding="utf-8")
(E / "ADV_CHECKPOINT.json").write_text(json.dumps(real, ensure_ascii=False, indent=1), encoding="utf-8")
print("CHECKPOINT_VERAZ:", json.dumps({k: real[k] for k in ("gsh", "max_changeset", "adv_umbral", "validate")},
                                      ensure_ascii=False))

# el checkpoint viejo afirma cosas: ¿miente?
viejo = json.loads((E / "ADV_CHECKPOINT.json").read_text(encoding="utf-8"))
ult = viejo.get("ultimo") or viejo
falsas_viejo = []
if ult.get("gsh_vivo") and ult["gsh_vivo"] != real["gsh"]:
    falsas_viejo.append({"claim": "gsh_vivo", "afirmado": ult["gsh_vivo"][:16], "real": real["gsh"][:16],
                         "code": "ESTADO_FALSO"})
if ult.get("max_changeset") and ult["max_changeset"] != real["max_changeset"]:
    falsas_viejo.append({"claim": "max_changeset", "afirmado": ult["max_changeset"],
                         "real": real["max_changeset"], "code": "ESTADO_FALSO"})
if (ult.get("adv_umbral") or ult.get("ADV_UMBRAL")) is None and real["adv_umbral"]:
    falsas_viejo.append({"claim": "ADV_UMBRAL", "afirmado": None, "real": real["adv_umbral"],
                         "code": "ESTADO_FALSO"})
falsas_viejo += escanear_prosa(viejo, real)

# gobernador: resultados por fase (persistido, acumula entre sesiones)
gov_p = E / "GOBERNADOR.json"
gov = json.loads(gov_p.read_text(encoding="utf-8")) if gov_p.is_file() else {"fases": []}
if not gov["fases"]:
    gov["fases"] = [
        {"fase": "C2", "changeset": 525, "resultado": "a", "nota": "ROJO H01/NEW-02/SPEC-ANCLA/ADV cerrados"},
        {"fase": "ADV", "changeset": 528, "resultado": "c", "nota": "CRIT-075-1 ejecutable"},
        {"fase": "BAT-F", "changeset": 529, "resultado": "c", "nota": "CRIT-076-1 ejecutable"},
        {"fase": "INSTRUMENTO", "changeset": 533, "resultado": "c", "nota": "CRIT-077-1 y CRIT-078-1 ejecutables"},
        {"fase": "O1-sandbox", "changeset": None, "resultado": "none", "nota": "P24.8 resuelto en sandbox sin aplicar"},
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

# negativa: un checkpoint manipulado debe ser cazado
mal = dict(real); mal["adv_umbral"] = None; mal["max_changeset"] = real["max_changeset"] - 1
detectadas = verificar(mal, real)
res = {"real": real, "viejo_afirmado": ult, "falsas_del_viejo": falsas_viejo,
       "gobernador": {"sin_pago_consecutivos": sin_pago, "dispara": gov["dispara"]},
       "negativa": {"manipulado": {"adv_umbral": None, "max_changeset": mal["max_changeset"]},
                    "detectadas": detectadas, "armada": len(detectadas) >= 2}}
(E / "OD_ESTADO_GOBERNADOR.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("falsas del checkpoint viejo:", [(f["claim"], f["afirmado"], f["real"]) for f in falsas_viejo])
print("gobernador:", res["gobernador"])
print("negativa armada:", res["negativa"]["armada"], "| detectadas:", [d["claim"] for d in detectadas])
