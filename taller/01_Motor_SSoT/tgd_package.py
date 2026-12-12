#!/usr/bin/env python3
# Autoriza: ADR-014, ADR-015, ADR-016
# -*- coding: utf-8 -*-
# tgd_package.py — P7: empaquetado de auditoría con prueba de aceptación y
# batería adversarial (la batería vive en tgd_battery.py desde #42). Flujo v6
# (fail-closed de punta a punta): publica (vistas + manifiesto firmado), corre
# la aceptación completa (validate / dict_check / contract_scan), ejecuta las
# 16 pruebas activas sobre COPIAS desechables, construye el núcleo reutilizable
# (tgd_sanitize.py, Fase F), regenera el MANIFEST.json del paquete con números
# REALES calculados, RE-PUBLICA (las vistas frescas y el manifiesto firman el
# MANIFEST.json nuevo y el núcleo — el pliego anclado NEW-D), valida el estado
# final (VERDE 31/31 exigido), reproduce los ataques cerrados de la fase
# (D1/S1/C5b: ROJO exigido) y produce el zip con los tres valores externos.
# Cabecera de conexiones: sqlite3 -> tgd_core.db (SOLO LECTURA, query_only, vía
# tgd_common); filesystem -> 04_Evidencia_Correcciones/tgd_logs_v6_fix/,
# MANIFEST.json y zip; subprocesos -> los scripts del motor sobre el paquete.
# Autoriza: ADR-010 (SSoT), ADR-015 (fase 5 y fase 6), ADR-016 (handoff del
# Auditor 6), ADR-014 (límites), PDR-009 (tests por batería).
import argparse
import datetime
import json
import os
import sys
import zipfile

import tgd_common as C
from tgd_battery import (EVID, _linea_veredicto, correr, pruebas_activas,
                         reproducir_ataques)

MOTOR = C.BASE_DIR
RAIZ = os.path.dirname(MOTOR)


# ─────────────────────────── manifiesto del paquete ───────────────────────────

def construir_manifiesto_paquete(aceptacion, bateria, log=print):
    """MANIFEST.json con números REALES calculados desde la base y los archivos:
    la generación de esta evidencia vive en el motor, no en la mano del operador
    (el paquete v2 declaró 12 contratos siendo 11 y 77 rutas siendo 76)."""
    conn = C.connect(readonly=True)
    estado = C.state_hash(conn)
    cs = dict(conn.execute("SELECT estado, COUNT(*) FROM changesets GROUP BY estado").fetchall())
    tablas = {}
    for (t,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table' "
                             "AND name NOT LIKE 'sqlite_%' ORDER BY name"):
        tablas[t] = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    integridad = conn.execute("PRAGMA integrity_check").fetchone()[0]
    n_trg = conn.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='trigger' "
                         "AND name LIKE 'trg_guard_%'").fetchone()[0]
    db_sha = C.file_sha256(C.DB_PATH)
    C.cerrar_lector(conn)

    archivos = []
    for raiz, _dirs, ficheros in os.walk(RAIZ):
        for nombre in sorted(ficheros):
            ruta = os.path.join(raiz, nombre)
            rel = os.path.relpath(ruta, RAIZ).replace(os.sep, "/")
            es_nucleo = rel.startswith("04_Evidencia_Correcciones/onboarding/") and rel.endswith(".zip")
            if rel == "00_Instrucciones_Auditor/MANIFEST.json" or rel.endswith(".pyc"):
                continue  # este manifiesto no puede firmarse a sí mismo
            if rel.endswith(".zip") and not es_nucleo:
                continue  # artefactos de trabajo; el núcleo SÍ se inventaría
            archivos.append({"ruta": rel, "bytes": os.path.getsize(ruta),
                             "sha256": C.file_sha256(ruta)})
    archivos.sort(key=lambda a: a["ruta"])

    manifiesto = {
        "paquete": os.path.basename(RAIZ),
        "generado": datetime.date.today().isoformat(),
        "remedacion_de": "Handoff del Auditor 6 (AUDIT_REPORT fase 6, ROJO reparable): NEW-C "
                         "VISTA-FALSA-PUBLICADA (D1/S3: la vista falsa publicada por la puerta "
                         "legítima escapaba a la iteración de H01) + NEW-D PLIEGO-REPROGRAMABLE "
                         "(S1: la orden de trabajo del auditor no estaba anclada y el paquete "
                         "podía reprogramar al siguiente juez) + C5b (vista que miente sobre el "
                         "estado + re-firma) + S2 (dict_check/contract_scan morían con traceback "
                         "ante un esquema malformado) + Fase F (DEUDA-H20: nada de esto era "
                         "reutilizable sin el paquete completo) + auto-superación fase 6 "
                         "(COLISIÓN-DE-CLAVE-CANÓNICA: 'mermaid/mermaid/x.mmd' colisionaba con "
                         "la clave canónica y publicaba contenido falso con los tres cotejos en "
                         "VERDE; y archivos de otra extensión invisibles para H01 y para el ancla "
                         "de vistas)",
        "estructura_obligatoria": [d for d in ("00_Instrucciones_Auditor", "01_Motor_SSoT",
                                                 "02_Base_Datos", "03_Documentacion_Vistas",
                                                 "04_Evidencia_Correcciones")
                                   if os.path.isdir(os.path.join(RAIZ, d))],
        "ssot": {
            "db_file": "02_Base_Datos/tgd_core.db",
            "global_state_hash": estado,
            "global_state_hash_def": "sha256 del dump canónico de las tablas gobernadas; "
                                     "debe coincidir con la línea GLOBAL_STATE_HASH de tgd_validate.py "
                                     "y con el ancla firmada de STATE_MANIFEST.json",
            "db_file_sha256": db_sha,
            "db_file_bytes": os.path.getsize(C.DB_PATH),
            "integrity_check": integridad,
            "transacciones": {"aplicadas": cs.get("aplicado", 0), "abortadas": cs.get("abortado", 0)},
            "guard_total": f"{n_trg} disparadores BEFORE INSERT/UPDATE/DELETE sobre 18 tablas "
                           "(14 gobernadas + 4 diarios: ssot_meta, changesets, views, defect_log) — ADR-015",
            "sello_procedencia": "PRAGMA application_id = 1413956659 (0x54474433, 'TGD3') — ADR-015",
            "manifiesto_firmado": "02_Base_Datos/STATE_MANIFEST.json · HMAC-SHA256 (ADR-015, NEW-02)",
            "tablas": tablas,
        },
        "prueba_aceptacion": aceptacion,
        "bateria_adversarial": {"conformes": bateria[0], "total": bateria[1],
                                "evidencia": "04_Evidencia_Correcciones/tgd_logs_v6_fix/11_pruebas_activas_v6.log"},
        "registro_de_remediacion": "04_Evidencia_Correcciones/FIX_REPORT_PHASE_6.json — biyección de "
                                   "publicaciones (NEW-C), pliego del auditor anclado (NEW-D), protocolo "
                                   "de publicación atómica con amnistía aritmética (C5b), veredictos "
                                   "estructurados (S2), núcleo reutilizable con clave nueva (Fase F, "
                                   "DEUDA-H20) y colisión de clave canónica cerrada (auto-superación)",
        "nucleo_reutilizable": "04_Evidencia_Correcciones/onboarding/TGD_Core_Evolution.zip — motor "
                               "completo con clave raíz nueva, base sin datos, contratos AST y manifiesto "
                               "firmado por el núcleo; hoja de onboarding: onboarding/SKILL_TGD_ONBOARDING.md "
                               "(nace ROJO en checks de datos por diseño, DEUDA-H20; NEW-01/02/03 en VERDE)",
        "errata_v2": "El FIX_REPORT de la fase 3 declaraba 77 rutas y 12/12 contratos cuando la "
                     "base tenía 76 y 11/11 (contadores desfasados, incongruencia 3 y 8 del informe): "
                     "queda marcado en su campo errata_fase_4; los números de ESTE manifiesto los "
                     "calcula el motor desde la base y los archivos reales.",
        "como_verificar": [
            "python3 01_Motor_SSoT/tgd_validate.py            # VERDE N/N, cifra dinámica (exit 0) — córrelo DOS veces: sin falso ROJO",
            "python3 01_Motor_SSoT/tgd_dict_check.py          # VERDE (exit 0)",
            "python3 01_Motor_SSoT/tgd_contract_scan.py --verificar   # VERDE, 0 drifts",
            "python3 01_Motor_SSoT/tgd_generate_views.py      # vistas byte a byte idénticas",
            "python3 01_Motor_SSoT/tgd_package.py --solo-pruebas    # batería adversarial 16/16 sobre copias",
            "sqlite3 02_Base_Datos/tgd_core.db 'SELECT id, substr(motivo,1,60), estado FROM changesets;'  # cadena completa",
            "COTEJE EXTERNO (imprescindible): GLOBAL_STATE_HASH, digest del manifiesto y sha256 de este zip "
            "por un canal SEPARADO del propio zip — sin él, todo esto es re-firmable por el propietario (⑤b)",
        ],
        "archivos": archivos,
    }
    salida = os.path.join(RAIZ, "00_Instrucciones_Auditor", "MANIFEST.json")
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(manifiesto, f, ensure_ascii=False, indent=2)
    log(f"[PKG] MANIFEST.json del paquete regenerado con números reales: "
        f"{len(archivos)} archivos inventariados · hash {estado[:12]}… · "
        f"transacciones {cs.get('aplicado', 0)} aplicadas / {cs.get('abortado', 0)} abortadas · "
        f"guard {n_trg} disparadores · contratos {tablas.get('contracts')}")
    return manifiesto


def empaquetar(salida_zip, log=print):
    if os.path.exists(salida_zip):
        os.remove(salida_zip)
    with zipfile.ZipFile(salida_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for raiz, _dirs, ficheros in os.walk(RAIZ):
            for nombre in sorted(ficheros):
                ruta = os.path.join(raiz, nombre)
                rel = os.path.relpath(ruta, RAIZ).replace(os.sep, "/")
                # Fase 6: el núcleo reutilizable SÍ viaja dentro del paquete
                # (04_Evidencia_Correcciones/onboarding/TGD_Core_Clean.zip);
                # los demás .zip son artefactos de trabajo y no se entregan.
                es_nucleo = rel.startswith("04_Evidencia_Correcciones/onboarding/") and rel.endswith(".zip")
                if (ruta.endswith((".zip", ".pyc")) and not es_nucleo) or "__pycache__" in ruta:
                    continue
                z.write(ruta, os.path.join(os.path.basename(RAIZ),
                                            os.path.relpath(ruta, RAIZ)))
    log(f"[PKG] zip de auditoría: {salida_zip} ({os.path.getsize(salida_zip)} bytes)")


def _valores_externos(salida_zip):
    """Los tres valores del canal externo (ADR-014 ⑤b): sin un canal separado
    del propio zip, todo lo anterior es re-firmable por el propietario."""
    conn = C.connect(readonly=True)
    estado = C.state_hash(conn)
    C.cerrar_lector(conn)
    with open(os.path.join(RAIZ, "02_Base_Datos", "STATE_MANIFEST.json"), encoding="utf-8") as f:
        digest = json.load(f)["firma"]["digest"]
    print("=" * 78)
    print("[PKG] VALORES EXTERNOS — cotejar por un canal SEPARADO del zip (ADR-014 ⑤b):")
    print(f"   GLOBAL_STATE_HASH          : {estado}")
    print(f"   firma STATE_MANIFEST (HMAC): {digest}")
    print(f"   sha256 del zip             : {C.file_sha256(salida_zip)}")
    print("=" * 78)


def _poblar_cache_viva():
    """B6 calidad (2026-12-11): la seleccion de la bateria se resuelve contra
    la BD VIVA antes de correr (resolver escribe cache_access en cada llamada;
    poblar_desde_bateria ya corria en cada amend via preparar_cache, pero
    nadie resolvia en vivo y cache_access llevaba 0 filas). Devuelve el
    motivo de la resolucion; un fallo aqui se declara y NO bloquea la bateria
    (la cache es telemetria de seleccion, no la prueba)."""
    import tgd_battery as _B
    import tgd_cache as _cache
    import tgd_testsel as _TS
    conn = C.connect()
    C.abrir_sesion_escritura(conn)
    try:
        _cache.preparar_schema(conn)
        cur = conn.cursor()
        _cache.poblar_desde_bateria(cur, C.state_hash(conn))
        tests = [{"id": pid, "estado": "active"} for pid, _d, _f in _B.PRUEBAS]
        impacto = {"grafo_ok": True, "impacto_hash": C.state_hash(conn),
                   "seleccion": [t["id"] for t in tests]}
        r = _TS.seleccionar_con_cache(tests, impacto, cur)
        conn.commit()
        return r["motivo"]
    finally:
        C.cerrar_sesion_escritura(conn)
        C.checkpoint_cerrado(conn)


def _correr_bateria(workers=1):
    """Serial por defecto; paralelo solo si el invocador lo pide (H1)."""
    try:
        _m = _poblar_cache_viva()
        print(f"[PKG] cache de seleccion en vivo: {_m} (cache_access poblado)")
    except Exception as _e:
        print(f"[PKG] cache de seleccion en vivo NO poblada ({type(_e).__name__}: {_e}); la bateria corre igual")
    if workers and int(workers) > 1:
        import tgd_battery_parallel as _P
        return _P.pruebas_paralelas(int(workers))
    return pruebas_activas()


def main():
    ap = argparse.ArgumentParser(description="Empaquetado de auditoría TGD con prueba de aceptación")
    ap.add_argument("--salida", default=os.path.join(os.path.dirname(RAIZ), "TGD_Audit_Package_v6.zip"))
    ap.add_argument("--solo-pruebas", action="store_true",
                    help="solo corre la batería adversarial sobre copias (no re-empaqueta)")
    ap.add_argument("--workers", type=int, default=max(1, min(4, (os.cpu_count() or 4) // 2)),
                    help="pruebas de batería en procesos paralelos (default: cpu//2, tope 4 — BATOPT S1 medido; 1 = serial)")
    ap.add_argument("--solo-zip", action="store_true",
                    help="re-empaqueta sin re-correr aceptación/batería/ataques: para incluir "
                         "evidencia viva acumulada DESPUÉS de una corrida completa (tgd_logs_v6_fix "
                         "está fuera del ancla; el manifiesto firmado no cambia)")
    args = ap.parse_args()
    os.makedirs(EVID, exist_ok=True)

    if args.solo_pruebas:
        conformes, total, _ = _correr_bateria(args.workers)
        sys.exit(0 if conformes == total else 1)

    if args.solo_zip:
        empaquetar(args.salida)
        _valores_externos(args.salida)
        return

    def publicar(paso):
        for script in paso:
            argv = [sys.executable, os.path.join("01_Motor_SSoT", script)]
            if script == "tgd_manifest.py":
                argv.append("--publicar")
            code, out = correr(argv)
            print(out.rstrip())
            if code != 0:
                print(f"[PKG] ABORT: {script} falló (exit {code}) — no se empaqueta un estado "
                      "no publicado (fail-closed).")
                sys.exit(1)

    # 1) publicar el estado vigente (vistas frescas + manifiesto firmado):
    #    la aceptación y la batería corren sobre un estado YA publicado.
    publicar(("tgd_generate_views.py", "tgd_manifest.py"))

    # 2) aceptación sobre el paquete real (logs a evidencia)
    aceptacion = []
    for nombre, cmd, esperado in (
        ("01_validate_VERDE.log", ["tgd_validate.py"], "exit 0 · VERDE N/N (cifra dinámica del validador)"),
        ("02_dict_check_VERDE.log", ["tgd_dict_check.py"], "exit 0 · VERDE"),
        ("03_contract_verify.log", ["tgd_contract_scan.py", "--verificar"], "exit 0 · 0 drifts"),
    ):
        code, out = correr([sys.executable, os.path.join("01_Motor_SSoT", cmd[0])] + cmd[1:])
        with open(os.path.join(EVID, nombre), "w", encoding="utf-8") as f:
            f.write(out)
        comando = "python3 01_Motor_SSoT/" + " ".join(cmd)
        conforme = code == 0
        aceptacion.append({"comando": comando, "exit": code,
                           "linea_veredicto": _linea_veredicto(out), "esperado": esperado,
                           "conforme": conforme})
        print(f"[PKG] {'OK ' if conforme else 'ROJO'} {comando} → {_linea_veredicto(out)}")
        if not conforme:
            print(f"[PKG] ABORT: la aceptación falló en {comando}; nada se empaqueta (fail-closed).")
            sys.exit(1)

    # 3) batería adversarial sobre copias (evidencia acumulativa)
    conformes, total, _ = _correr_bateria(args.workers)
    if conformes != total:
        print(f"[PKG] ABORT: la batería adversarial no es {total}/{total}; nada se empaqueta (fail-closed).")
        sys.exit(1)

    # 4) Fase F: construir el núcleo reutilizable (clave nueva, sin datos,
    #    manifiesto firmado por el núcleo) — viaja dentro del paquete.
    code, out = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_evolve.py")])
    with open(os.path.join(EVID, "05_fase_f_vaciador_evolutivo.log"), "w", encoding="utf-8") as f:
        f.write(out)
    print(out.rstrip())
    if code != 0:
        print("[PKG] ABORT: el Vaciador Evolutivo falló; nada se empaqueta (fail-closed).")
        sys.exit(1)

    # 5) RE-publicar (fase 6, protocolo atómico): el MANIFEST.json del paquete
    #    (paso 6) está bajo el ancla del pliego (NEW-D) y debe firmarse DESPUÉS
    #    de escribirse; las vistas se regeneran para que TGD_07 lleve los
    #    contadores vivos tras la aceptación y la batería (STALE_PUBLICATION).
    publicar(("tgd_generate_views.py",))
    construir_manifiesto_paquete(aceptacion, (conformes, total))
    publicar(("tgd_manifest.py",))

    # 6) validación FINAL del estado entregado: VERDE con la CIFRA DINÁMICA del
    #    propio validador (NEW-I: 31/31 era la cifra del taller; un paquete con
    #    más checks — NEW-04/NEW-05 — no debe falsificar su esperado).
    code, out = correr([sys.executable, os.path.join("01_Motor_SSoT", "tgd_validate.py")])
    with open(os.path.join(EVID, "12_validate_final_publicado.log"), "w", encoding="utf-8") as f:
        f.write(out)
    print(out.rstrip())
    import re as _re
    m = _re.search(r"VEREDICTO: VERDE — (\d+)/(\d+) verificaciones conformes", out)
    if code != 0 or not m or m.group(1) != m.group(2):
        print("[PKG] ABORT: el estado final publicado no es VERDE N/N; nada se empaqueta "
              "(fail-closed).")
        sys.exit(1)

    # 7) reproducción de los ataques cerrados sobre el estado final: D1 (NEW-C),
    #    S1 (NEW-D) y C5b (protocolo de publicación). Todos deben dar ROJO.
    ok_ataques, _ = reproducir_ataques()
    if not ok_ataques:
        print("[PKG] ABORT: algún ataque de la fase 6 NO está cerrado; nada se empaqueta "
              "(fail-closed).")
        sys.exit(1)

    # 8) empaquetar + valores del canal externo
    empaquetar(args.salida)
    _valores_externos(args.salida)
    print(f"[PKG] PAQUETE COMPLETO: aceptación {len(aceptacion)}/{len(aceptacion)} · batería "
          f"{conformes}/{total} · ataques D1/S1/C5b cerrados · núcleo en onboarding/ · "
          f"zip en {args.salida}")


if __name__ == "__main__":
    main()
