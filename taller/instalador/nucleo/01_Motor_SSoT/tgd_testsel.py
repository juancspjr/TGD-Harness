#!/usr/bin/env python3
# Autoriza: PDR-003 (seleccion de tests por grafo de impacto), ADR-026 (sandbox), ADR-016 (nucleo)
# Cabecera de conexiones: ninguna (seleccion pura sobre un manifiesto en memoria; no toca la DB).
# -*- coding: utf-8 -*-
"""tgd_testsel.py — motor minimo de seleccion de tests (C07, PDR-003).

Cinco procedimientos ejecutables, cada uno con su error nombrado:
  · GRAPH_FAIL_CLOSED: si el grafo no valida, la seleccion es la suite completa
    (active + probation; los retired no se ejecutan).
  · IMPACT_CACHE_STALE: la seleccion deriva del impacto VIGENTE; una cache con
    hash distinto se descarta y se usa la seleccion vigente (o la suite completa).
  · SILENT_RETIRE: ningun test del historico desaparece sin registro de retiro.
  · TEST_STATE_INVALID: todo test esta en active|probation|retired.
  · TIMEOUT_AS_PASS: un timeout no cuenta como pasada ni como cobertura.
No escribe: recibe el manifiesto y devuelve la decision; el llamante persiste.
BATOPT S3 (2026-12-10): la version de la cache de seleccion es el sha de
ESTE archivo (ver seleccionar_con_cache). Cambiar la poblacion de pruebas
(p. ej. PRUEBAS 97->98 con P36) sin tocar este archivo colisiona la clave
(CACHE_KEY_AMBIGUOUS, fail-closed en el amend): toda nueva poblacion debe
venir con un cambio en este modulo que la re-clavee deliberadamente.
BATOPT S5 (2026-12-10): la poblacion crece a 100 (P37 UTC y P38 cache AST);
este parrafo es el cambio deliberado que re-clavea la cache (hash de este
archivo) para la nueva poblacion, conforme a la regla anterior.
BATOPT R1 (2026-12-11): la poblacion crece a 101 (P39 extractor Rust);
este parrafo re-clavea la cache para la nueva poblacion.
BATOPT G1 (2026-12-11): la poblacion crece a 102 (P40 extractor Go);
este parrafo re-clavea la cache para la nueva poblacion.
BATOPT E1 (2026-12-11): la poblacion crece a 103 (P41 detector de encoding);
este parrafo re-clavea la cache para la nueva poblacion.
BATOPT P1 (2026-12-11): la poblacion crece a 104 (P42 proceso del agente);
este parrafo re-clavea la cache para la nueva poblacion.
BATOPT D1 (2026-12-11): la poblacion crece a 105 (P43 salud del dataset);
este parrafo re-clavea la cache para la nueva poblacion.
BATOPT F4b (2026-12-11): la poblacion crece a 106 (P44 benchmark de impacto);
este parrafo re-clavea la cache para la nueva poblacion.
BATOPT F5 (2026-12-11): la poblacion crece a 107 (P45 abort atribuido);
este parrafo re-clavea la cache para la nueva poblacion.
BATOPT F6 (2026-12-11): la poblacion crece a 108 (P46 ocupacion firmada);
este parrafo re-clavea la cache para la nueva poblacion.
BATOPT G (2026-12-11): la poblacion crece a 109 (P47 benchmarks derivados);
este parrafo re-clavea la cache para la nueva poblacion.
BATOPT B6 (2026-12-11): la poblacion crece a 110 (P48 cache viva poblada);
este parrafo re-clavea la cache para la nueva poblacion.
BATOPT COB (2026-12-11): la poblacion crece a 111 (P49 mapa de cobertura);
este parrafo re-clavea la cache para la nueva poblacion.
BATOPT A4 (2026-12-11): la poblacion crece a 112 (P50 extractor JS);
este parrafo re-clavea la cache para la nueva poblacion.
BATOPT C5 (2026-12-11): la poblacion crece a 113 (P51 rewire C09->C20);
este parrafo re-clavea la cache para la nueva poblacion.
BATOPT C5b (2026-12-11): la poblacion crece a 114 (P52 elements_ref);
este parrafo re-clavea la cache para la nueva poblacion.
BATOPT B3 (2026-12-12): la poblacion crece a 115 (P53 veredictos);
este parrafo re-clavea la cache para la nueva poblacion.
BATOPT C4 (2026-12-12): la poblacion crece a 116 (P54 mapa criterios);
este parrafo re-clavea la cache para la nueva poblacion.
BATOPT C6 (2026-12-12): la poblacion crece a 117 (P55 solape real);
este parrafo re-clavea la cache para la nueva poblacion.
BATOPT SUP (2026-12-12): la poblacion crece a 118 (P56 supersede);
este parrafo re-clavea la cache para la nueva poblacion.
"""

ESTADOS = ("active", "probation", "retired")
EJECUTABLES = ("active", "probation")


class TestselError(RuntimeError):
    """Error de seleccion con codigo estable (el gate lo cita por nombre)."""


def validar_estados(tests):
    """TEST_STATE_INVALID: devuelve los ids fuera del alfabeto (vacio = conforme)."""
    malos = [t.get("id") for t in tests if t.get("estado") not in ESTADOS]
    if malos:
        raise TestselError(f"TEST_STATE_INVALID: {malos} fuera de {ESTADOS}")
    return []


def validar_retiros(actuales, historico, retiros):
    """SILENT_RETIRE: ids del historico ausentes del manifiesto actual sin retiro."""
    vivos = {t.get("id") for t in actuales}
    reg = {r.get("id") for r in (retiros or []) if r.get("changeset") and r.get("motivo")}
    desaparecidos = [i for i in (historico or []) if i not in vivos]
    sin_registro = [i for i in desaparecidos if i not in reg]
    if sin_registro:
        raise TestselError(f"SILENT_RETIRE: {sin_registro} desaparecieron sin registro "
                           f"(changeset + motivo)")
    return desaparecidos


def seleccionar(tests, impacto):
    """Selecciona por grafo de impacto vigente; fail-closed a la suite completa."""
    ejecutables = [t.get("id") for t in tests if t.get("estado") in EJECUTABLES]
    if not impacto.get("grafo_ok"):
        return {"seleccion": ejecutables, "motivo": "grafo_invalido"}
    vigente = impacto.get("impacto_hash")
    if impacto.get("cache_hash") != vigente:
        actual = impacto.get("seleccion_vigente")
        if not isinstance(actual, list):
            return {"seleccion": ejecutables, "motivo": "cache_stale_sin_vigente"}
        return {"seleccion": [i for i in actual if i in ejecutables],
                "motivo": "cache_stale_recalculado"}
    return {"seleccion": [i for i in impacto.get("seleccion", []) if i in ejecutables],
            "motivo": "cache"}


def seleccionar_con_cache(tests, impacto, cur):
    """Consumidor real de cach?: HIT, MISS o STALE quedan registrados."""
    import tgd_common as C
    import tgd_cache as cache
    vigente = impacto.get("impacto_hash") or ""
    version = C.file_sha256(__file__)[:12]
    r = cache.resolver(cur, "bateria", "tgd_package", "seleccion", {}, vigente, "1", version)
    if r["estado"] == "HIT":
        return {"seleccion": r["salida"], "motivo": "cache_hit"}
    seleccion = seleccionar(tests, impacto)
    cache.almacenar(cur, "bateria", "tgd_package", "seleccion", {}, vigente,
                    seleccion["seleccion"], "1", version)
    return {"seleccion": seleccion["seleccion"],
            "motivo": "cache_stale_recalculado" if r["estado"] == "CACHE_STALE" else "cache_miss"}


def resumen(resultados):
    """TIMEOUT_AS_PASS: timeout no es pass; si viene marcado pass, aborta."""
    pass_ok = timeout = 0
    for r in resultados:
        if r.get("timeout"):
            if r.get("passed"):
                raise TestselError(f"TIMEOUT_AS_PASS: {r.get('id')} timeout marcado como pasado")
            timeout += 1
        elif r.get("passed"):
            pass_ok += 1
    total = len(resultados)
    return {"pass": pass_ok, "timeout": timeout,
            "cobertura": (pass_ok / total) if total else 0.0,
            "timeout_no_cuenta": timeout > 0}
