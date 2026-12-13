#!/usr/bin/env python3
# Autoriza: ADR-HQ-PROCESO-AGENTE, ADR-HQ-ATOMICIDAD
# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> resumen de la BD (solo lectura, via
# tgd_common); filesystem -> inventario de copias temporales y del arbol;
# tgd_encoding_check/tgd_dataset_health -> sub-chequeos (import perezoso).
# No escribe nada salvo --limpiar-copias (solo directorios temporales viejos
# que el propio usuario confirma con el flag).
"""tgd_proceso.py — el proceso completo del agente, en una sola pasada.

El usuario no tiene que pedirlo: la tarjeta de arranque ordena correrlo.
Imprime cada proceso obligatorio con su estado medido (OK/INFO/PENDIENTE):
prompt mejorado, plan atomico, dependencias previas (tgd_deps), revision
JEV, sandbox en copia, negativas y ataques constantes, suficiencia de
ataques, revision de los propios tests y herramientas, limpieza de copias
que llenan el disco, recordatorio de patrones segun el caso, capacidades
que faltan, deteccion de rechazos/correcciones, memoria y estrategias
(handoff), encoding, salud del dataset y herencia al molde. Es consultivo
(sale 0); con --estricto sale 1 si algo queda PENDIENTE.

Uso: python3 -B 01_Motor_SSoT/tgd_proceso.py [archivos...] [--json]
     python3 -B 01_Motor_SRoT/tgd_proceso.py --limpiar-copias
"""
import argparse
import json
import os
import shutil
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C

# Solo directorios TEMP con prefijo inequívoco del propio motor (medido
# 2026-12-12: broker 412 y p28_/p29_ de las familias de batería quedaban
# fuera del inventario; el proyecto nunca se toca, solo TEMP).
_PREFIJOS_COPIA = ("tgd_adversarial_", "tgd_snap_", "tgd_evid_", "tgd_broker", "p28_", "p29_")
_SKIP_DIRS = {"node_modules", ".git", "__pycache__", "target", "venv_juez", "venv", ".venv"}


def inventario_copias(raiz_temp=None, dias=1):
    raiz_temp = raiz_temp or tempfile.gettempdir()
    ahora = time.time()
    out = []
    try:
        nombres = os.listdir(raiz_temp)
    except OSError:
        return out
    for nombre in sorted(nombres):
        if not nombre.startswith(_PREFIJOS_COPIA):
            continue
        ruta = os.path.join(raiz_temp, nombre)
        if not os.path.isdir(ruta):
            continue
        try:
            st = os.stat(ruta)
        except OSError:
            continue
        edad_d = (ahora - st.st_mtime) / 86400
        out.append({"ruta": ruta, "edad_dias": round(edad_d, 1), "vieja": edad_d >= dias})
    return out


def limpiar_copias(raiz_temp=None, dias=1):
    borradas = []
    for c in inventario_copias(raiz_temp, dias):
        if c["vieja"]:
            shutil.rmtree(c["ruta"], ignore_errors=True)
            borradas.append(c["ruta"])
    return borradas


_EXT_A_LENGUAJE = {".rs": "rust", ".go": "go", ".tsx": "tsx-react", ".jsx": "jsx-react",
                   ".vue": "vue", ".svelte": "svelte", ".astro": "astro", ".swift": "swift",
                   ".py": "python", ".mjs": "node"}


def capacidades_faltantes(raiz_taller, cubiertos):
    conteos = {}
    for root, dirs, files in os.walk(raiz_taller):
        dirs[:] = [d for d in dirs if d not in _SKIP_DIRS and not d.startswith(".")]
        if "instalador" in root.split(os.sep):
            dirs[:] = []
            continue
        for f in files:
            ext = os.path.splitext(f)[1].lower()
            if ext in _EXT_A_LENGUAJE:
                conteos[ext] = conteos.get(ext, 0) + 1
    faltan = [{"extension": e, "lenguaje": _EXT_A_LENGUAJE[e], "archivos": n}
              for e, n in sorted(conteos.items()) if _EXT_A_LENGUAJE[e] not in cubiertos]
    return faltan, conteos


def _ts_norm(s):
    return str(s or "").replace(" ", "T").rstrip("Z")


def cotejo_registro(conn, raiz=None):
    """Punto unico cambio->registro (ADR-HQ-COTEJO-REGISTRO): coteja en una
    pasada el ultimo changeset aplicado contra el ultimo hallazgo, los
    archivos del frontend vivo contra su sha gobernado en store_records, y
    los modulos sobre el techo por defecto contra su excepcion declarada.
    Solo lectura: dice que falta registrar ANTES de seguir, no lo inventa."""
    raiz = raiz or os.path.dirname(os.path.dirname(C.DB_PATH))
    ultimo_cs = conn.execute(
        "SELECT id, ts FROM changesets WHERE estado='aplicado' "
        "ORDER BY id DESC LIMIT 1").fetchone()
    ultimo_fnd = conn.execute(
        "SELECT f.finding_id, s.ts_fin FROM audit_findings f "
        "LEFT JOIN audit_sessions s ON s.session_id=f.session_id "
        "ORDER BY f.rowid DESC LIMIT 1").fetchone()
    al_dia = bool(ultimo_cs and ultimo_fnd
                  and _ts_norm(ultimo_fnd[1]) >= _ts_norm(ultimo_cs[1]))
    import hashlib as _h
    delta = 0
    revisados = 0
    try:
        filas = conn.execute(
            "SELECT registro, composicion FROM store_records "
            "WHERE registro LIKE 'file:10_Frontend/%'").fetchall()
    except Exception:
        filas = []
    for registro, composicion in filas:
        ruta = os.path.join(raiz, *registro[5:].split("/"))
        if not os.path.isfile(ruta):
            continue
        revisados += 1
        try:
            want = json.loads(composicion or "{}").get("sha256")
        except Exception:
            want = None
        if want and _h.sha256(open(ruta, "rb").read()).hexdigest() != want:
            delta += 1
    sobre = 0
    con_exc = 0
    sin_exc = []
    try:
        import tgd_contract_scan as _CS
        motor = os.path.join(raiz, "01_Motor_SSoT")
        for nombre in sorted(os.listdir(motor)):
            if not nombre.endswith(".py"):
                continue
            if os.path.getsize(os.path.join(motor, nombre)) > _CS.LIMITES["limite_tamano"]:
                sobre += 1
                if nombre in _CS.LIMITES_POR_ARCHIVO:
                    con_exc += 1
                else:
                    sin_exc.append(nombre)
    except Exception:
        pass
    return {"ultimo_changeset": ultimo_cs[0] if ultimo_cs else None,
            "ultimo_hallazgo": ultimo_fnd[0] if ultimo_fnd else None,
            "al_dia": al_dia, "delta_frontend": delta,
            "frontend_revisados": revisados, "sobre_default": sobre,
            "con_excepcion": con_exc, "sin_excepcion": sin_exc}


def resumen(conn=None, raiz_temp=None, archivos=()):
    """Checklist completa con evidencia medida. conn=None -> solo lectura propia."""
    propia = conn is None
    if propia:
        conn = C.connect(readonly=True)
    cur = conn.cursor()
    def q(sql, *a):
        try:
            return cur.execute(sql, a).fetchone()
        except Exception:
            return None
    def n(sql, *a):
        r = q(sql, *a)
        return r[0] if r else 0
    S = []
    def add(proceso, estado, evidencia):
        S.append({"proceso": proceso, "estado": estado, "evidencia": evidencia})
    add("prompt_mejorado", "INFO",
        "plantilla: objetivo + criterio medible + negativa + dependencias (tgd_deps) antes de ejecutar")
    add("plan_atomico", "INFO",
        "descomponer en slices atomicos con criterio por slice (ADR-HQ-ATOMICIDAD); un slice = una preocupacion")
    for f in archivos:
        add("deps_previo", "INFO", f"correr antes de tocarlo: tgd_deps.py {f}")
    # JEV (sin secretos: solo presencia de llave por nombre de variable)
    try:
        import tgd_jev_api as _J
        cfg = _J.cargar_env(conn)
        add("jev_revision", "OK" if cfg.get("TGD_JEV_API_KEY") else "PENDIENTE",
            f"proveedor={cfg.get('TGD_JEV_PROVEEDOR')} modelo={cfg.get('TGD_JEV_MODEL')} "
            f"llave={'presente en entorno' if cfg.get('TGD_JEV_API_KEY') else 'ausente (sin clave en el entorno)'}")
    except Exception as e:
        add("jev_revision", "PENDIENTE", f"no consultable: {type(e).__name__}")
    # bateria / negativas / suficiencia
    evid_dir = os.path.join(os.path.dirname(C.DB_PATH), "..", "04_Evidencia_Correcciones")
    logs = []
    try:
        logs = sorted((f for f in os.listdir(evid_dir) if f.startswith("BATERIA_V62_FINAL")),
                      key=lambda f: os.stat(os.path.join(evid_dir, f)).st_mtime)
    except OSError:
        pass
    add("sandbox_copia", "INFO", "toda equivalencia se prueba en copia desechable ANTES de la puerta (sandbox por slice)")
    add("negativas_ataques", "OK" if logs else "PENDIENTE",
        f"ultima bateria registrada: {logs[-1] if logs else 'ninguna'}; negativas acumuladas en BD: {n('SELECT COUNT(*) FROM preflight_rejects')}")
    try:
        import tgd_battery as _B
        add("suficiencia_ataques", "INFO",
            f"{len(_B.PRUEBAS)} casos en el denominador; la suficiencia se revisa caso por caso en la bateria (no solo el total)")
    except Exception as e:
        add("suficiencia_ataques", "PENDIENTE", f"denominador no legible: {type(e).__name__}")
    add("revision_tests", "INFO", "los propios tests se revisan: cada herramienta nueva nace con su caso de bateria")
    inv = inventario_copias(raiz_temp)
    viejas = [c for c in inv if c["vieja"]]
    add("limpieza_copias", "PENDIENTE" if viejas else "OK",
        f"{len(inv)} copias temporales en disco ({len(viejas)} de >=1 dias); limpiar con --limpiar-copias")
    # patrones segun el caso
    try:
        vault = os.path.join(os.path.dirname(os.path.dirname(C.DB_PATH)), "TGD_Pattern_Vault.json")
        import json as _j
        formas = len(_j.loads(open(vault, encoding="utf-8-sig").read()).get("patrones", []))
        add("patrones_caso", "OK", f"{formas} formas en el vault; el drift se marca y se re-extrae con el arbiter (check PATTERN)")
    except Exception as e:
        add("patrones_caso", "PENDIENTE", f"vault no legible: {type(e).__name__}")
    # capacidades faltantes
    cubiertos = {"python", "node"}
    for (g,) in cur.execute("SELECT DISTINCT generador FROM contracts WHERE generador LIKE 'extractor-%'").fetchall():
        cubiertos.add(g.replace("extractor-", ""))
    faltan, conteos = capacidades_faltantes(os.path.dirname(os.path.dirname(C.DB_PATH)), cubiertos)
    add("capacidades_faltantes", "PENDIENTE" if faltan else "OK",
        ("sin extractor gobernado para: " + ", ".join(f"{f['lenguaje']} ({f['archivos']} archivos)" for f in faltan)) if faltan
        else "todo lenguaje presente en el arbol tiene extractor gobernado")
    _n_abort = n("SELECT COUNT(*) FROM changesets WHERE estado='abortado'")
    add("rechazos_correcciones", "INFO",
        f"rechazos de preflight en BD: {n('SELECT COUNT(*) FROM preflight_rejects')} · "
        f"abortados registrados: {_n_abort}")
    # memoria: handoff contra el vivo
    gsh_vivo = (q("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'") or [None])[0]
    handoff_ok = "sin handoff legible"
    try:
        raiz = os.path.dirname(os.path.dirname(C.DB_PATH))
        hj = json.loads(open(os.path.join(raiz, "..", "estado", "HANDOFF_234.json"), encoding="utf-8-sig").read())
        handoff_ok = (f"fecha={hj.get('fecha')} gsh={str(hj.get('gsh'))[:12]} "
                      f"{'== vivo' if hj.get('gsh') == gsh_vivo else '!= vivo (actualizar en el cierre)'}")
    except Exception:
        pass
    add("memoria_estrategias", "INFO", f"handoff: {handoff_ok}; estrategia vigente: puerta + deps + sandbox + bateria (tarjeta de arranque)")
    # encoding
    try:
        import tgd_encoding_check as _E
        hall = _E.escanear(os.path.dirname(os.path.dirname(C.DB_PATH)))
        add("encoding", "PENDIENTE" if hall else "OK",
            f"{len(hall)} hallazgo(s) de encoding en el arbol" + (" (baseline declarada en el ledger; limpiar por slice)" if hall else ""))
    except Exception as e:
        add("encoding", "PENDIENTE", f"detector no disponible: {type(e).__name__}")
    # dataset (opcional, D1)
    try:
        import tgd_dataset_health as _D
        rd = _D.resumen(conn)
        add("dataset_health", "INFO", rd.get("resumen", "dataset medido"))
    except Exception:
        add("dataset_health", "PENDIENTE", "modulo de salud del dataset aun no gobernado (slice D1)")
    # herencia al molde
    try:
        vivo = os.path.join(os.path.dirname(os.path.abspath(__file__)))
        nucleo = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "instalador", "nucleo", "01_Motor_SSoT")
        import hashlib
        def hs(d):
            return {f: hashlib.sha256(open(os.path.join(d, f), "rb").read()).hexdigest()
                    for f in os.listdir(d) if f.endswith(".py")} if os.path.isdir(d) else {}
        hv, hm = hs(vivo), hs(nucleo)
        diff = [k for k in hv if k in hm and hv[k] != hm[k]]
        add("herencia_molde", "OK" if not diff and set(hv) <= set(hm) else "PENDIENTE",
            f"motor vivo==nucleo en {len([k for k in hv if k in hm and hv[k]==hm[k]])}/{len(hv)} modulos"
            + (f"; difieren: {diff[:6]}" if diff else ""))
    except Exception as e:
        add("herencia_molde", "PENDIENTE", f"molde no comparable: {type(e).__name__}")
    # PAQ (2026-12-12): paquete listo para instalar cuando el Propietario
    # decida ? el zip existe y es posterior al ultimo changeset de molde
    # (prepararlo es parte de cada actualizacion, no un favor posterior).
    try:
        import datetime as _dtp
        _ws = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        _zip = os.path.join(_ws, "TGD_Audit_Package_v6.zip")
        _ult_molde = q("SELECT MAX(ts) FROM changesets WHERE lower(motivo) LIKE '%molde%'")
        _ult_molde = _ult_molde[0] if _ult_molde else None
        if os.path.exists(_zip):
            _zm = _dtp.datetime.fromtimestamp(os.path.getmtime(_zip), _dtp.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
            _ok = _ult_molde is None or _zm >= _ult_molde
            add("paquete_listo", "OK" if _ok else "PENDIENTE",
                f"zip {_zip} ({os.path.getsize(_zip)}B, {_zm})"
                + ("" if _ok else f" anterior al ultimo molde ({_ult_molde}): re-empaquetar con tgd_package"))
        else:
            add("paquete_listo", "PENDIENTE", f"sin paquete en {_zip}: correr tgd_package.py completo")
    except Exception as e:
        add("paquete_listo", "PENDIENTE", f"paquete no verificable: {type(e).__name__}")
    # COTEJO (2026-12-12): un solo punto donde cualquier cambio se coteja
    # contra su registro antes de seguir — hallazgo del ultimo changeset,
    # sha gobernado del frontend vivo y techos con excepcion declarada.
    try:
        cot = cotejo_registro(conn)
        _okc = cot["al_dia"] and cot["delta_frontend"] == 0 and not cot["sin_excepcion"]
        add("cotejo_registro", "OK" if _okc else "PENDIENTE",
            f"ultimo changeset #{cot['ultimo_changeset']} vs ultimo hallazgo {cot['ultimo_hallazgo']} "
            f"(al dia: {cot['al_dia']}); frontend vivo delta {cot['delta_frontend']}/{cot['frontend_revisados']} "
            f"sin gobernar; modulos sobre techo default {cot['sobre_default']} "
            f"({cot['con_excepcion']} con excepcion declarada verificada por F09"
            + (f"; SIN excepcion: {cot['sin_excepcion']}" if cot["sin_excepcion"] else "") + ")")
    except Exception as e:
        add("cotejo_registro", "PENDIENTE", f"cotejo no ejecutable: {type(e).__name__}")
    # HERENCIA-HIJO (ADR-HQ-HERENCIA-SIEMPRE): el hijo junto al workspace debe
    # llevar el mismo motor que el nucleo vigente del molde; si va atras, el
    # proceso lo declara PENDIENTE en cada corrida hasta reinstalarlo.
    try:
        import hashlib as _hh
        _ws3 = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        _hijo3 = os.path.join(os.path.dirname(_ws3), "TGD_NUEVO_PROYECTO", "01_Motor_SSoT")
        _nuc3 = os.path.join(_ws3, "taller", "instalador", "nucleo", "01_Motor_SSoT")
        if not os.path.isdir(_hijo3):
            add("herencia_hijo", "INFO", "sin hijo junto al workspace: nada que heredar todavia")
        else:
            def _hs3(d):
                return {f: _hh.sha256(open(os.path.join(d, f), "rb").read()).hexdigest()
                        for f in os.listdir(d) if f.endswith(".py")} if os.path.isdir(d) else {}
            _hv, _hn = _hs3(_hijo3), _hs3(_nuc3)
            _dif3 = [k for k in _hn if _hv.get(k) != _hn[k]]
            add("herencia_hijo", "OK" if not _dif3 and set(_hv) == set(_hn) else "PENDIENTE",
                f"hijo==nucleo en {len(_hn) - len(_dif3)}/{len(_hn)} modulos"
                + ("" if not _dif3 else f"; atras en {len(_dif3)} (ej. {_dif3[:4]}): reinstalar el hijo desde el zip vigente para que herede"))
    except Exception as e:
        add("herencia_hijo", "PENDIENTE", f"herencia no verificable: {type(e).__name__}")
    # DATASET-VIVO (ADR-HQ-DATASET-VIVO): el exportado no se congela — si la
    # BD acumula >10 specs unicas nuevas desde la version vigente, el proceso
    # lo declara PENDIENTE hasta reexportar (boton de la Vista Motor).
    try:
        _ws4 = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        _vers = []
        try:
            _vers = sorted((f for f in os.listdir(os.path.join(_ws4, "estado"))
                            if f.startswith("DATASET_v") and f[len("DATASET_v"):].isdigit()),
                           key=lambda f: int(f[len("DATASET_v"):]))
        except OSError:
            _vers = []
        _filas_exp = 0
        _ver_exp = "ninguna"
        if _vers:
            _ver_exp = _vers[-1]
            try:
                _man = json.loads(open(os.path.join(_ws4, "estado", _ver_exp, "manifiesto.json"), encoding="utf-8-sig").read())
                _filas_exp = int(_man.get("archivos", {}).get("specs.jsonl", {}).get("filas", 0))
            except Exception:
                _filas_exp = 0
        _live_uni = n("SELECT COUNT(DISTINCT spec_sha256) FROM changeset_spec")
        _lag = _live_uni - _filas_exp
        add("dataset_vigente", "OK" if _vers and _lag <= 10 else "PENDIENTE",
            f"exportado {_ver_exp} con {_filas_exp} specs unicas; BD viva con {_live_uni} (Δ{_lag})"
            + ("" if _vers and _lag <= 10 else "; reexportar dataset depurado (Vista Motor) para acumular lo nuevo"))
    except Exception as e:
        add("dataset_vigente", "PENDIENTE", f"dataset no verificable: {type(e).__name__}")
    if propia:
        try:
            C.cerrar_lector(conn)
        except Exception:
            pass
    return S


def main():
    ap = argparse.ArgumentParser(description="checklist obligatoria del proceso del agente (consultiva)")
    ap.add_argument("archivos", nargs="*", help="archivos que vas a tocar (recuerda tgd_deps por cada uno)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--estricto", action="store_true", help="sale 1 si algun proceso queda PENDIENTE")
    ap.add_argument("--limpiar-copias", action="store_true", help="borra copias temporales de >=1 dias")
    ap.add_argument("--dias", type=int, default=1)
    a = ap.parse_args()
    borradas = limpiar_copias(dias=a.dias) if a.limpiar_copias else []
    S = resumen(archivos=a.archivos)
    if borradas:
        S.append({"proceso": "limpieza_ejecutada", "estado": "OK",
                  "evidencia": f"{len(borradas)} copia(s) temporal(es) eliminada(s)"})
    if a.json:
        print(json.dumps({"procesos": S, "limpieza": borradas}, ensure_ascii=False, indent=1))
    else:
        for s in S:
            print(f"[{s['estado']}] {s['proceso']}: {s['evidencia']}")
        pend = [s for s in S if s["estado"] == "PENDIENTE"]
        print(f"resumen: {len(S) - len(pend)} sin pendiente bloqueante de informacion · {len(pend)} pendiente(s) nombrado(s)")
    return 1 if (a.estricto and any(s["estado"] == "PENDIENTE" for s in S)) else 0


if __name__ == "__main__":
    sys.exit(main())
