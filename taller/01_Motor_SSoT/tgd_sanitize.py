#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_sanitize.py — Vaciador de Core (Fase F, DEUDA-H20): produce TGD_Core_Clean.zip
# a partir del paquete actual. El núcleo sale con ESQUEMA intacto (v1+v2),
# SIN DATOS del proyecto auditado, CLAVE RAÍZ NUEVA (os.urandom(32)) escrita en
# su propio tgd_common.py, contratos AST del propio núcleo y STATE_MANIFEST
# firmado por el núcleo CON SU CLAVE NUEVA (fundación + publicación vacía).
# Cabecera de conexiones: sqlite3 -> TGD_Core_Clean/02_Base_Datos/tgd_core.db
# (nueva, creada aquí); filesystem -> 04_Evidencia_Correcciones/onboarding/
# (SKILL_TGD_ONBOARDING.md + TGD_Core_Clean.zip). Autoriza: ADR-010 (SSoT),
# ADR-012 (contract-first), ADR-013 (gate de absorción), ADR-015 (raíz de
# confianza), ADR-016 (4) — enmendados en #35.
# Verificaciones fail-closed antes de entregar el zip:
#   (1) la clave del taller NO aparece en ningún archivo del núcleo;
#   (2) las tablas gobernadas quedan vacías (excepto contracts);
#   (3) la raíz de confianza del núcleo nace VERDE (NEW-01/02/03) — los checks
#       de datos nacen ROJO por diseño (DEUDA-H20) y se verifica ESO mismo;
#   (4) la firma del manifiesto del núcleo verifica con la clave nueva;
#   (5) contract_scan --verificar da 0 drifts sobre el núcleo.
# El núcleo se entrega junto a SKILL_TGD_ONBOARDING.md (onboarding en 4 pasos).
import datetime
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgd_common as C

RAIZ = os.path.abspath(os.path.join(os.path.dirname(C.DB_PATH), ".."))
MOTOR = os.path.join(RAIZ, "01_Motor_SSoT")
ONBOARDING = os.path.join(RAIZ, "04_Evidencia_Correcciones", "onboarding")
SKILL = os.path.join(ONBOARDING, "SKILL_TGD_ONBOARDING.md")
SALIDA_DEFAULT = os.path.join(ONBOARDING, "TGD_Core_Clean.zip")
CLAVE_VIEJA = b"TGD3-SSoT-CLAVE-RAIZ-2026-DECLARATIVA-H15"


def _correr(cmd, cwd, env=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def _migrados_vivos():
    try:
        _c = C.connect(readonly=True)
        _f = _c.execute("SELECT value FROM ssot_meta WHERE key='ADAPTER_MIGRADOS'").fetchone()
        C.cerrar_lector(_c)
        return _f[0] if _f else "[]"
    except Exception:
        return "[]"


_MIGRADOS_VAL = _migrados_vivos()


def _construir_db(staging, dump_esquema, env=None):
    """Crea la base del núcleo con el PROPIO motor del núcleo (clave nueva):
    el ESQUEMA VIVO del taller (DDL completo evolucionado por todos los
    changesets — las constantes SCHEMA/SCHEMA_V2 históricas no bastan porque
    enmiendas posteriores añadieron columnas que el motor actual lee, p.ej.
    dependencies.estado), ssot_meta de fundación, sello, guard total,
    contratos AST y changeset de fundación — en UNA sesión atómica."""
    codigo = (
        "import sys\n"
        "sys.path.insert(0, '01_Motor_SSoT')\n"
        "import tgd_common as C\n"
        "import tgd_contract_scan as S\n"
        "conn = C.connect()\n"
        "C._DDL_PERMITIDO += 1  # fase 12 (A11-H05): ventana DDL de la fundación\n"
        "conn.executescript(open(" + repr(dump_esquema) + ", encoding='utf-8').read())\n"
        "C._DDL_PERMITIDO -= 1\n"
        "# metadatos de fundación ANTES del guard (la fila TX_OWNER='' exige el ciclo)\n"
        "conn.execute(\"INSERT INTO ssot_meta VALUES ('GLOBAL_STATE_HASH', '')\")\n"
        "conn.execute(\"INSERT INTO ssot_meta VALUES ('SSOT_VERSION', '3.0')\")\n"
        "conn.execute(\"INSERT INTO ssot_meta VALUES ('FUNDACION', "
        + repr(datetime.date.today().isoformat()) + ")\")\n"
        "conn.execute(\"INSERT INTO ssot_meta VALUES ('TX_OWNER', '')\")\n"
        "conn.execute(\"INSERT INTO ssot_meta VALUES ('ADAPTER_MIGRADOS', ?)\", "
        + repr((_MIGRADOS_VAL,)) + ")\n"
        "C.sellar_app_id(conn)\n"
        "conn.commit()\n"
        "C.crear_guard_triggers(conn)\n"
        "conn.commit()\n"
        "h0 = C.state_hash(conn)\n"
        "C.abrir_sesion_escritura(conn)\n"
        "n = S.sincronizar(conn, '01_Motor_SSoT')\n"
        "h1 = C.state_hash(conn)\n"
        "conn.execute(\"INSERT INTO changesets (ts, motivo, state_hash_before, state_hash_after, "
        "cambios, estado) VALUES (datetime('now'), ?, ?, ?, ?, 'aplicado')\",\n"
        "             ('Fundacion del nucleo reutilizable (tgd_sanitize): esquema vivo completo, "
        "contratos AST, clave raiz nueva, sin datos del taller', h0, h1, n))\n"
        "conn.execute(\"UPDATE ssot_meta SET value=? WHERE key='GLOBAL_STATE_HASH'\", (h1,))\n"
        "C.cerrar_sesion_escritura(conn)\n"
        "C.checkpoint_cerrado(conn)\n"
        "print('NUCLEO_DB_OK contratos=%d hash=%s' % (n, h1[:16]))\n")
    code, out = _correr([sys.executable, "-c", codigo], cwd=staging, env=env)
    if code != 0 or "NUCLEO_DB_OK" not in out:
        raise RuntimeError(f"la construcción de la base del núcleo falló:\n{out[-800:]}")
    return out.strip().splitlines()[-1]


def _verificar(staging, env=None, clave_taller=b"", clave_nueva=b""):
    """Chequeos fail-closed sobre una COPIA (el núcleo entregado queda
    prístino: el validador escribe en el diario del juez)."""
    chequeo = tempfile.mkdtemp(prefix="tgd_core_check_")
    copia = os.path.join(chequeo, "TGD_Core_Clean")
    shutil.copytree(staging, copia,
                    ignore=shutil.ignore_patterns("__pycache__", "*.db-wal", "*.db-shm"))
    try:
        # (1) la clave del taller no viaja en el núcleo (ni la nueva en el zip)
        claves = [CLAVE_VIEJA] + [c for c in (clave_taller, clave_nueva) if c]
        for raiz, _dirs, archivos in os.walk(copia):
            for nombre in archivos:
                with open(os.path.join(raiz, nombre), "rb") as f:
                    dato = f.read()
                for clave in claves:
                    if clave and clave in dato:
                        raise RuntimeError(f"una clave raíz aparece en {nombre} — "
                                           "el núcleo NO puede salir con claves en el zip")
        # (2) tablas gobernadas vacías (excepto contracts) y diarios limpios
        import tgd_persistence_adapter as _PERS
        conn = _PERS.connect(readonly=False, raiz=copia)
        for tabla, _orden in C.TABLES:
            n = conn.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
            if tabla == "contracts":
                continue
            if n:
                raise RuntimeError(f"{tabla} tiene {n} fila(s): el núcleo debe salir SIN datos")
        if conn.execute("SELECT COUNT(*) FROM changesets").fetchone()[0] != 1:
            raise RuntimeError("el núcleo debe tener exactamente el changeset de fundación")
        if conn.execute("SELECT COUNT(*) FROM defect_log").fetchone()[0] != 0:
            raise RuntimeError("el núcleo debe salir sin historia del juez")
        if conn.execute("SELECT COUNT(*) FROM views").fetchone()[0] != 0:
            raise RuntimeError("el núcleo debe salir sin publicaciones")
        conn.close()
        # (3) raíz de confianza VERDE; los checks de datos ROJO por diseño (H20)
        cv, ov = _correr([sys.executable, "01_Motor_SSoT/tgd_validate.py"], cwd=copia, env=env)
        for nuevo in ("NEW-01", "NEW-02", "NEW-03"):
            if f"[VERDE] {nuevo}" not in ov:
                raise RuntimeError(f"la raíz de confianza del núcleo no nace VERDE: {nuevo}\n"
                                   f"{ov[-600:]}")
        if cv == 0:
            raise RuntimeError("el validador del núcleo dio VERDE global: un núcleo sin datos "
                               "debe nacer ROJO en los checks de datos (DEUDA-H20)")
        # (4) firma del manifiesto del núcleo verifica con la clave nueva
        codigo = (
            "import json, sys\n"
            "sys.path.insert(0, '01_Motor_SSoT')\n"
            "import tgd_common as C\n"
            "man = json.load(open('02_Base_Datos/STATE_MANIFEST.json'))\n"
            "cuerpo = {k: v for k, v in man.items() if k != 'firma'}\n"
            "canon = json.dumps(cuerpo, sort_keys=True, ensure_ascii=False, "
            "separators=(',', ':'))\n"
            "ok = C.verificar_firma_manifiesto(canon, man['firma']['digest'])\n"
            "print('FIRMA_NUCLEO_OK' if ok else 'FIRMA_NUCLEO_ROTA')\n")
        cf, of = _correr([sys.executable, "-c", codigo], cwd=copia, env=env)
        if cf != 0 or "FIRMA_NUCLEO_OK" not in of:
            raise RuntimeError(f"la firma del manifiesto del núcleo no verifica:\n{of[-400:]}")
        # (5) contratos del núcleo sin drift
        cc, oc = _correr([sys.executable, "01_Motor_SSoT/tgd_contract_scan.py", "--verificar"],
                         cwd=copia, env=env)
        if cc != 0 or "0 drift(s)" not in oc:
            raise RuntimeError(f"contract_scan del núcleo con drifts:\n{oc[-400:]}")
        linea_rojo = next((l for l in ov.splitlines() if l.startswith("VEREDICTO:")), "")
        return linea_rojo
    finally:
        shutil.rmtree(chequeo, ignore_errors=True)


def main():
    if not os.path.isfile(SKILL):
        print(f"[SANITIZE] ABORT: falta {os.path.relpath(SKILL, RAIZ)} — el núcleo se entrega "
              "con su hoja de onboarding (Fase F).")
        sys.exit(1)
    staging_padre = tempfile.mkdtemp(prefix="tgd_core_clean_")
    staging = os.path.join(staging_padre, "TGD_Core_Clean")
    os.makedirs(os.path.join(staging, "01_Motor_SSoT"))
    os.makedirs(os.path.join(staging, "02_Base_Datos"))
    os.makedirs(os.path.join(staging, "03_Documentacion_Vistas"))
    try:
        # 0) volcar el ESQUEMA VIVO del taller (DDL completo de sqlite_master:
        #    tablas e índices, sin disparadores — el guard del núcleo se crea
        #    fresco con el mismo guard_esperado)
        import tgd_persistence_adapter as _PERS
        con_w = _PERS.connect(readonly=True)
        ddl = [f[0] + ";" for f in con_w.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' "
            "AND sql IS NOT NULL ORDER BY name")]
        con_w.close()
        if not ddl:
            raise RuntimeError("no se pudo volcar el esquema vivo del taller")
        dump_esquema = os.path.join(staging_padre, "_schema_dump.sql")
        with open(dump_esquema, "w", encoding="utf-8") as f:
            f.write("\n".join(ddl) + "\n")
        # 1) motor completo, sin pycache; la clave nueva viaja SOLO por entorno
        #    (v17): no se escribe en el código ni en el zip.
        clave_nueva = os.urandom(32)
        clave_hex = clave_nueva.hex()
        env_nueva = dict(os.environ, TGD_CLAVE_RAIZ=clave_hex)
        for nombre in sorted(os.listdir(MOTOR)):
            if not nombre.endswith(".py") or nombre == "tgd_sanitize.py":
                continue
            shutil.copyfile(os.path.join(MOTOR, nombre),
                            os.path.join(staging, "01_Motor_SSoT", nombre))
        shutil.copyfile(SKILL, os.path.join(staging, "SKILL_TGD_ONBOARDING.md"))
        # 2) base del núcleo con su propio motor y su clave nueva (por entorno)
        resumen_db = _construir_db(staging, dump_esquema, env_nueva)
        # 3) manifiesto firmado por el núcleo (publicación vacía, DEUDA-H20)
        code, out = _correr([sys.executable, "01_Motor_SSoT/tgd_manifest.py", "--publicar"],
                            cwd=staging, env=env_nueva)
        if code != 0:
            raise RuntimeError(f"el núcleo no pudo firmar su manifiesto:\n{out[-800:]}")
        # 4) verificaciones fail-closed sobre copia (clave del taller y nueva)
        linea_rojo = _verificar(staging, env_nueva,
                                os.environ.get("TGD_CLAVE_RAIZ", "").encode(), clave_hex.encode())
        # 5) zip (el núcleo prístino, sin la corrida de verificación)
        os.makedirs(ONBOARDING, exist_ok=True)
        salida = sys.argv[1] if len(sys.argv) > 1 else SALIDA_DEFAULT
        if os.path.exists(salida):
            os.remove(salida)
        with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
            for raiz, _dirs, archivos in os.walk(staging):
                _dirs[:] = [d for d in _dirs if d != "__pycache__"]
                for nombre in sorted(archivos):
                    ruta = os.path.join(raiz, nombre)
                    z.write(ruta, os.path.relpath(ruta, staging_padre))
        print("[SANITIZE] TGD_Core_Clean.zip listo (Fase F, DEUDA-H20):")
        print(f"   {resumen_db}")
        print("   clave raíz del taller   : AUSENTE del núcleo (verificado byte a byte)")
        clave_path = salida + ".key"
        if os.path.exists(clave_path):
            os.remove(clave_path)
        with open(clave_path, "w", encoding="utf-8") as f:
            f.write(clave_hex + "\n")
        print(f"   clave raíz del núcleo   : nueva, os.urandom(32), en "
              f"{os.path.relpath(clave_path, RAIZ)} (canal separado; NO viaja en el zip)")
        print("   datos del taller        : 0 filas en tablas gobernadas; diarios limpios "
              "(1 changeset de fundación)")
        print(f"   validador sobre el núcleo: {linea_rojo or '(sin veredicto)'} — "
              "NEW-01/NEW-02/NEW-03 en VERDE (raíz de confianza); checks de datos ROJO por "
              "diseño hasta el onboarding (DEUDA-H20)")
        print(f"   salida                  : {os.path.relpath(salida, RAIZ)} "
              f"({os.path.getsize(salida)} bytes)")
        print(f"   sha256                  : {C.file_sha256(salida)}")
    finally:
        shutil.rmtree(staging_padre, ignore_errors=True)


if __name__ == "__main__":
    main()
