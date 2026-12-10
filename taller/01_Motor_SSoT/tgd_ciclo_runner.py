# -*- coding: utf-8 -*-
# Cabecera de conexiones: filesystem -> estado/TREN_*.jsonl; subprocess -> unidad.step/comando.
"""Contratos puros del runner F1 (sin acceso a SSoT ni red).

Mantiene fuera de tgd_ciclo.py la lógica de presupuesto, pruebas e historial
para respetar los límites F13. Todas las rutas se resuelven contra la raíz
que recibe el runner; nada se escribe fuera de ella.
"""
import copy
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

BUDGET_KEYS = ("max_ciclos", "max_cambios_por_ciclo", "parar_si_sin_avance",
               "parar_si_rojo_nuevo", "max_contexto_chars",
               "max_salida_herramienta", "max_subagentes", "max_llamadas_jev")
PROOF_SIDES = ("positiva", "negativa", "ausencia", "rollback")
CONSUMO_KEYS = ("ciclos", "cambios", "contexto_chars", "salida_herramienta_chars",
                "subagentes", "llamadas_jev")


class RunnerError(RuntimeError):
    """Parada fail-closed con código estable."""

    def __init__(self, code):
        super().__init__(code)
        self.code = code


def escribir_cierre(nid, datos, estado_dir):
    # Import diferido: el runner no suma una conexión local por esta escritura.
    import tgd_cierre
    return tgd_cierre.escribir_cierre(nid, datos, estado_dir)


def verificar_casas(cierre, inventario, supersede, estado_dir):
    import tgd_cierre
    return tgd_cierre.verificar_casas(cierre, inventario, supersede, estado_dir)


def canon(d):
    return json.dumps(d, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha_file(path):
    return sha_bytes(Path(path).read_bytes())


def resolver(ruta, raiz):
    if not isinstance(ruta, (str, os.PathLike)) or not str(ruta).strip():
        raise RunnerError("RUTA_INVALIDA")
    p = Path(ruta)
    return p if p.is_absolute() else Path(raiz) / p


def relativa(path, raiz):
    p = Path(path).resolve()
    try:
        return p.relative_to(Path(raiz).resolve()).as_posix()
    except ValueError:
        return p.name


def spec_canonica(path, raiz, gsh):
    p = resolver(path, raiz)
    if not p.is_file():
        raise RunnerError("F4_SPEC_AUSENTE:" + p.name)
    try:
        spec = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise RunnerError("SPEC_ILEGIBLE:" + p.name) from exc
    if not isinstance(spec, dict) or not isinstance(spec.get("operations"), list):
        raise RunnerError("SPEC_SCHEMA_INVALIDO:" + p.name)
    spec = copy.deepcopy(spec)
    spec["expect_hash"] = gsh
    return spec, sha_bytes(canon(spec).encode("utf-8")), p


def _evidencia(ref, raiz, etiqueta):
    if not isinstance(ref, dict) or not ref.get("archivo") or not ref.get("sha256"):
        raise RunnerError("PRUEBA_SIN_ARCHIVO_O_SHA:" + etiqueta)
    p = resolver(ref["archivo"], raiz)
    if not p.is_file():
        raise RunnerError("PRUEBA_AUSENTE:" + etiqueta + ":" + p.name)
    real = sha_file(p)
    if real != ref["sha256"]:
        raise RunnerError("PRUEBA_SHA_DISTINTO:" + etiqueta)
    return {"archivo": relativa(p, raiz), "sha256": real}


def validar_prueba(unidad, raiz, gsh, spec_sha):
    proof = unidad.get("proof") or unidad.get("evidencia")
    if not isinstance(proof, dict):
        raise RunnerError("PRUEBA_CONTRACTUAL_AUSENTE:" + str(unidad.get("id")))
    faltan = [k for k in PROOF_SIDES + ("veredicto", "gsh", "spec_sha") if k not in proof]
    if faltan:
        raise RunnerError("PRUEBA_CONTRACTUAL_INCOMPLETA:" + str(unidad.get("id"))
                          + ":" + ",".join(faltan))
    if proof["veredicto"] != "VERDE":
        raise RunnerError("PRUEBA_VEREDICTO_NO_VERDE:" + str(unidad.get("id")))
    if proof["gsh"] != gsh:
        raise RunnerError("PRUEBA_GSH_DISTINTO:" + str(unidad.get("id")))
    if proof["spec_sha"] != spec_sha:
        raise RunnerError("PRUEBA_SPEC_SHA_DISTINTO:" + str(unidad.get("id")))
    lados = {k: _evidencia(proof[k], raiz, str(unidad.get("id")) + ":" + k)
             for k in PROOF_SIDES}
    return {"veredicto": "VERDE", "gsh": gsh, "spec_sha": spec_sha, **lados}


def spec_sha_unidad(unidad, raiz, gsh):
    if unidad.get("spec"):
        return spec_canonica(unidad["spec"], raiz, gsh)[1]
    firma = {"ciclo": unidad.get("ciclo"), "id": unidad.get("id"),
             "step": unidad.get("step"), "comando": unidad.get("comando")}
    return sha_bytes(canon(firma).encode("utf-8"))


def derivar_lado_registro(unidad):
    """Deriva el lado del artefacto; nunca hay un FN silencioso."""
    proof = unidad.get("proof") or unidad.get("evidencia") or {}
    for contenedor, clave in ((unidad, "lado_registro"), (unidad, "lado"),
                              (proof, "lado_registro"), (proof, "lado")):
        valor = contenedor.get(clave) if isinstance(contenedor, dict) else None
        if isinstance(valor, str) and valor.strip():
            valor = valor.strip().upper()
            if not re.fullmatch(r"[A-Z0-9_/-]+", valor):
                raise RunnerError("REGISTRO_LADO_INVALIDO:" + str(unidad.get("id")))
            return valor
    raise RunnerError("REGISTRO_LADO_NO_DERIVABLE:" + str(unidad.get("id")))


def validar_presupuesto(pres):
    if not isinstance(pres, dict):
        raise RunnerError("PRESUPUESTO_AUSENTE")
    for k in BUDGET_KEYS:
        v = pres.get(k)
        if isinstance(v, bool) or not isinstance(v, int):
            raise RunnerError("PRESUPUESTO_INVALIDO:" + k)
        minimo = 1 if k.startswith("parar_si_") else 0
        if v < minimo:
            raise RunnerError("PRESUPUESTO_INVALIDO:" + k)
    return copy.deepcopy(pres)


def consumo_inicial():
    return {k: 0 for k in CONSUMO_KEYS}


def normalizar_tren(dato, pres):
    if not isinstance(dato, dict) or dato.get("schema") not in (
            "TREN_RUNNER_V1", "TREN_RUNNER_V2"):
        raise RunnerError("TREN_SCHEMA_INCOMPATIBLE")
    viejo = dato.get("presupuesto")
    if not isinstance(viejo, dict):
        raise RunnerError("TREN_PRESUPUESTO_AUSENTE")
    for k in BUDGET_KEYS[:4]:
        if viejo.get(k) != pres[k]:
            raise RunnerError("TREN_PRESUPUESTO_DISTINTO:" + k)
    fusion = dict(viejo)
    fusion.update(pres)
    dato["presupuesto"] = fusion
    dato["schema"] = "TREN_RUNNER_V2"
    consumo = dato.setdefault("consumo", {})
    for k in CONSUMO_KEYS:
        if k not in consumo:
            consumo[k] = 0
            continue
        if isinstance(consumo.get(k), bool) or not isinstance(consumo.get(k), int) \
                or consumo[k] < 0:
            raise RunnerError("TREN_CONSUMO_INVALIDO:" + k)
    if not isinstance(dato.get("historial"), list):
        raise RunnerError("TREN_HISTORIAL_INVALIDO")
    return dato


def _leer_jsonl(path):
    if not path.is_file():
        return []
    eventos = []
    for i, linea in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not linea.strip():
            continue
        try:
            e = json.loads(linea)
        except ValueError as exc:
            raise RunnerError("TREN_HISTORIAL_ILEGIBLE:%d" % i) from exc
        eventos.append(e)
    return eventos


def _verificar_cadena(eventos):
    prev = "GENESIS"
    for i, evento in enumerate(eventos):
        if evento.get("paso") != i or evento.get("prev_sha") != prev:
            raise RunnerError("TREN_HISTORIAL_CADENA_ROTA:%d" % i)
        cuerpo = {k: v for k, v in evento.items() if k != "entry_sha"}
        if evento.get("entry_sha") != sha_bytes(canon(cuerpo).encode("utf-8")):
            raise RunnerError("TREN_HISTORIAL_SHA_DISTINTO:%d" % i)
        prev = evento["entry_sha"]
    return prev


def verificar_historial(tren_path, estado):
    """El snapshot es prefijo del JSONL; si hubo crash, hidrata sin reescribir."""
    path = Path(tren_path).with_suffix(".jsonl")
    eventos = _leer_jsonl(path)
    if not eventos:
        return
    _verificar_cadena(eventos)
    hist = estado.get("historial", [])
    espejo = [{k: v for k, v in e.items()
               if k not in ("paso", "prev_sha", "entry_sha")} for e in eventos]
    if len(hist) > len(espejo) or hist != espejo[:len(hist)]:
        raise RunnerError("TREN_HISTORIAL_DIVERGE")
    estado["historial"] = copy.deepcopy(espejo)
    estado["historial_sha256"] = eventos[-1]["entry_sha"]


def append_historial(tren_path, estado, evento):
    """Append-only real: JSONL encadenado + espejo en el snapshot TREN."""
    evento = copy.deepcopy(evento)
    evento.setdefault("evento", "pago")
    if evento.get("pago") in ("a", "b", "c"):
        previos = sum(1 for h in estado.get("historial", [])
                      if h.get("ciclo") == evento.get("ciclo")
                      and h.get("pago") in ("a", "b", "c"))
        evento.setdefault("intento", previos + 1)
        if previos:
            evento["evento"] = "reintento"
    path = Path(tren_path).with_suffix(".jsonl")
    eventos = _leer_jsonl(path)
    if not eventos and estado.get("historial"):
        prev = "GENESIS"
        for i, viejo in enumerate(estado["historial"]):
            cuerpo = copy.deepcopy(viejo)
            cuerpo.update({"paso": i, "prev_sha": prev, "evento":
                           cuerpo.get("evento", "historico")})
            cuerpo["entry_sha"] = sha_bytes(canon(cuerpo).encode("utf-8"))
            eventos.append(cuerpo)
            prev = cuerpo["entry_sha"]
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "x", encoding="utf-8") as f:
            for e in eventos:
                f.write(canon(e) + "\n")
            f.flush()
            os.fsync(f.fileno())
    prev = _verificar_cadena(eventos)
    evento = {"paso": len(eventos), "prev_sha": prev, **evento}
    evento["entry_sha"] = sha_bytes(canon(evento).encode("utf-8"))
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(canon(evento) + "\n")
        f.flush()
        os.fsync(f.fileno())
    estado.setdefault("historial", []).append(
        {k: v for k, v in evento.items() if k not in ("paso", "prev_sha", "entry_sha")})
    estado["historial_sha256"] = evento["entry_sha"]
    return evento


def medir_contexto(estado, tren_path, ciclo, contexto=None):
    """Mide el contexto persistido (TREN + CONTEXTO), no una variable local."""
    estado_dir = Path(tren_path).parent
    ctx_path = estado_dir / ("CONTEXTO_CICLO_%d.json" % int(ciclo))
    ctx = 0
    if contexto is not None:
        ctx = len(canon(contexto))
    elif ctx_path.is_file():
        try:
            ctx = len(canon(json.loads(ctx_path.read_text(encoding="utf-8"))))
        except (OSError, ValueError):
            ctx = ctx_path.stat().st_size
    consumo = estado.setdefault("consumo", consumo_inicial())
    for _ in range(4):
        consumo["contexto_chars"] = len(canon(estado)) + ctx
        total = len(canon(estado)) + ctx
        if consumo["contexto_chars"] == total:
            break
    return consumo["contexto_chars"]


def verificar_presupuesto_contexto(estado, tren_path, ciclo, contexto=None):
    total = medir_contexto(estado, tren_path, ciclo, contexto)
    limite = estado["presupuesto"]["max_contexto_chars"]
    if total > limite:
        raise RunnerError("PRESUPUESTO_CONTEXTO:%d>%d" % (total, limite))
    return total


def consumir_recursos(estado, unidades):
    consumo = estado.setdefault("consumo", consumo_inicial())
    pres = estado["presupuesto"]
    for clave, maximo in (("subagentes", "max_subagentes"),
                          ("llamadas_jev", "max_llamadas_jev")):
        pedido = 0
        for u in unidades:
            v = u.get(clave, 0)
            if isinstance(v, bool) or not isinstance(v, int) or v < 0:
                raise RunnerError("UNIDAD_RECURSO_INVALIDO:%s:%s" % (u.get("id"), clave))
            pedido += v
        if consumo[clave] + pedido > pres[maximo]:
            raise RunnerError("PRESUPUESTO_%s:%d>%d" %
                              (clave.upper(), consumo[clave] + pedido, pres[maximo]))
        consumo[clave] += pedido


def recortar(texto, limite):
    texto = texto or ""
    if len(texto) <= limite:
        return texto, False
    if limite <= 0:
        return "", True
    marca = "\n...[SALIDA_RECORTADA]..."
    return texto[:max(0, limite - len(marca))] + marca[:limite], True


def ejecutar_herramienta(comando, cwd, env, timeout, max_salida):
    """Ejecuta el comando exacto y recorta sólo su representación persistida."""
    es_texto = isinstance(comando, str)
    argv = comando if es_texto else [str(x) for x in comando]
    if not argv:
        raise RunnerError("COMANDO_VACIO")
    r = subprocess.run(argv, cwd=str(cwd), env=env, shell=es_texto,
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=timeout)
    completo = (r.stdout or "") + (r.stderr or "")
    texto, truncada = recortar(completo, max_salida)
    return {"exit": r.returncode, "salida": texto, "salida_completa": completo,
            "salida_chars": len(completo), "persistido_chars": len(texto),
            "truncada": truncada, "salida_sha256": sha_bytes(completo.encode("utf-8"))}


def resolver_paso(unidad, fallback, raiz):
    valor = unidad.get("step") or fallback
    p = resolver(valor, raiz)
    if not p.is_file():
        raise RunnerError("STEP_AUSENTE:" + str(unidad.get("id")) + ":" + p.name)
    return p


def verificar_comando(resultado, unidad):
    problemas = []
    esperado = unidad.get("comando_exit", 0)
    if isinstance(esperado, bool) or not isinstance(esperado, int):
        problemas.append("COMANDO_EXIT_INVALIDO")
    elif resultado["exit"] != esperado:
        problemas.append("COMANDO_EXIT_DISTINTO:%s!=%s" % (resultado["exit"], esperado))
    sha = unidad.get("comando_salida_sha256")
    if sha and resultado["salida_sha256"] != sha:
        problemas.append("COMANDO_SHA_DISTINTO")
    contiene = unidad.get("comando_contiene", [])
    if isinstance(contiene, str):
        contiene = [contiene]
    if not isinstance(contiene, list) or any(not isinstance(x, str) for x in contiene):
        problemas.append("COMANDO_CONTIENE_INVALIDO")
    else:
        # La verificación usa el texto completo; el resumen puede estar recortado.
        for x in contiene:
            if x not in resultado.get("salida_completa", ""):
                problemas.append("COMANDO_TEXTO_AUSENTE:" + x[:40])
    veredicto = unidad.get("comando_veredicto")
    if veredicto and veredicto not in resultado.get("salida_completa", ""):
        problemas.append("COMANDO_VEREDICTO_AUSENTE:" + str(veredicto))
    return problemas


def ejecutar_unidades_plan(unidades, paso, ciclo, plan_path, estado_dir, presupuesto,
                           raiz, guardar_cierres, escribir_json):
    """Consume step y comando de cada unidad; ninguno queda como prosa."""
    E = Path(estado_dir)
    env_base = dict(os.environ)
    env_base.update({"TGD_CICLO_N": str(ciclo), "TGD_PLAN": str(Path(plan_path).resolve()),
                     "TGD_UNIDADES": json.dumps(unidades, ensure_ascii=False),
                     "TGD_RUNNER_CIERRE": "1"})
    specs = [u.get("spec") for u in unidades if u.get("spec")]
    if len(specs) == 1:
        env_base["TGD_STEP_SPEC"] = str(resolver(specs[0], raiz))
    resultados, problemas = [], []
    antes = {p.name: p.read_bytes() for p in E.glob("CIERRE_*.json")}
    for i, u in enumerate(unidades, 1):
        try:
            step = resolver_paso(u, paso, raiz)
        except RunnerError as exc:
            problemas.append(exc.code)
            break
        env = dict(env_base)
        if u.get("spec"):
            env["TGD_STEP_SPEC"] = str(resolver(u["spec"], raiz))
        try:
            rs = ejecutar_herramienta([sys.executable, "-B", str(step)], raiz, env,
                                      int(u.get("timeout", 7200)),
                                      presupuesto["max_salida_herramienta"])
        except (OSError, subprocess.TimeoutExpired) as exc:
            problemas.append(f"STEP_FALLO:{u['id']}:{type(exc).__name__}")
            break
        escribir_json(E / f"PASO_{ciclo}_{i}.out",
                      {k: v for k, v in rs.items() if k != "salida_completa"})
        ok_cierre, prob_cierre = guardar_cierres(E, antes)
        if not ok_cierre:
            problemas.append("CIERRE_INMUTABLE_ROTO:" + ";".join(prob_cierre))
            break
        if rs["exit"] != 0:
            problemas.append(f"STEP_EXIT:{u['id']}:{rs['exit']}")
            break
        try:
            rc = ejecutar_herramienta(u["comando"], raiz, env,
                                      int(u.get("timeout_comando", 7200)),
                                      presupuesto["max_salida_herramienta"])
        except (OSError, subprocess.TimeoutExpired) as exc:
            problemas.append(f"COMANDO_FALLO:{u['id']}:{type(exc).__name__}")
            break
        escribir_json(E / f"COMANDO_{ciclo}_{i}.out",
                      {k: v for k, v in rc.items() if k != "salida_completa"})
        prob_cmd = verificar_comando(rc, u)
        if prob_cmd:
            problemas.extend(f"{u['id']}:{x}" for x in prob_cmd)
            break
        resultados.append({"id": u["id"], "step": relativa(step, raiz),
                           "step_exit": rs["exit"], "step_sha256": rs["salida_sha256"],
                           "step_persistido_chars": rs["persistido_chars"],
                           "comando": u["comando"], "comando_exit": rc["exit"],
                           "comando_sha256": rc["salida_sha256"],
                           "comando_persistido_chars": rc["persistido_chars"],
                           "salida": rc["salida"][-min(len(rc["salida"]), 240):]})
    return {"ok": not problemas, "resultados": resultados, "problemas": problemas}


def _json(path, code):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise RunnerError(code + ":" + Path(path).name) from exc


def derivar_siguiente_ciclo(estado_dir, ciclos, tren=None, desde=None,
                            permitir_reintento=False):
    """Deriva F0 desde CIERRE/CONTEXTO/TREN y aborta ante divergencia."""
    if not ciclos:
        raise RunnerError("PLAN_SIN_CICLOS")
    e = Path(estado_dir)
    cierres, contextos = [], []
    for p in e.glob("CIERRE_*.json"):
        m = re.fullmatch(r"CIERRE_([0-9]+)[.]json", p.name)
        if not m:
            continue
        d = _json(p, "CIERRE_ILEGIBLE")
        n, c = int(m.group(1)), d.get("ciclo")
        # Cierres legacy anteriores al runner pueden no declarar ciclo y
        # además tener nombres no coincidentes con el changeset (p. ej.
        # CIERRE_611.json -> changeset 612). No participan en la derivación
        # moderna; se preservan intactos en disco.
        if c is None:
            continue
        if d.get("changeset") != n or not isinstance(c, int) or isinstance(c, bool) or c < 1:
            raise RunnerError("CIERRE_IDENTIDAD_INVALIDA:" + p.name)
        cierres.append((c, d))
    for p in e.glob("CONTEXTO_CICLO_*.json"):
        m = re.fullmatch(r"CONTEXTO_CICLO_([0-9]+)[.]json", p.name)
        if not m:
            continue
        d = _json(p, "CONTEXTO_ILEGIBLE")
        n, c = int(m.group(1)), d.get("ciclo")
        if c != n:
            raise RunnerError("CONTEXTO_IDENTIDAD_INVALIDA:" + p.name)
        cerrado = d.get("fase") == "F6" and isinstance(d.get("cierre"), dict) \
            and d["cierre"].get("pago") in ("a", "b", "c")
        contextos.append((c, d, cerrado))
    cierre_max = max([c for c, _ in cierres], default=None)
    contexto_max = max([c for c, _, ok in contextos if ok], default=None)
    # Migración: los ciclos manuales posteriores al último contexto del runner
    # tienen CIERRE moderno pero no CONTEXTO_CICLO. Sin un TREN cargado, el
    # cierre más reciente es la autoridad; el contexto runner viejo no debe
    # bloquear la reanudación del tren.
    tren_sin_ciclos = (not tren or (
        tren.get("ciclo_actual") is None
        and tren.get("ultimo_ciclo_cerrado") is None
        and not tren.get("historial")))
    if tren_sin_ciclos and cierre_max is not None and contexto_max is not None \
            and cierre_max > contexto_max:
        contexto_max = None
    tren_cerrado = None
    tren_abierto = None
    pago = None
    if tren:
        if tren.get("ultimo_ciclo_cerrado") is not None:
            tren_cerrado = int(tren["ultimo_ciclo_cerrado"])
        elif tren.get("ciclo_actual") is not None and tren.get("fase_actual") != "F6":
            tren_abierto = int(tren["ciclo_actual"])
        pago = tren.get("ultimo_pago")
    ctx_max = next((d for c, d, ok in reversed(contextos)
                    if ok and c == contexto_max), None)
    pago = (ctx_max or {}).get("cierre", {}).get("pago", pago)
    if tren and tren_cerrado is not None:
        finales = [h for h in tren.get("historial", [])
                   if h.get("pago") in ("a", "b", "c")]
        if finales and finales[-1].get("ciclo") != tren_cerrado:
            raise RunnerError("TREN_HISTORIAL_INCONSISTENTE")
        if finales and tren.get("ultimo_pago") not in (None, finales[-1]["pago"]):
            raise RunnerError("TREN_PAGO_INCONSISTENTE")
    valores = [v for v in (cierre_max, contexto_max, tren_cerrado) if v is not None]
    ciclo = max(valores) if valores else None
    if valores and len(set(valores)) != 1:
        # Un pago c no produce CIERRE definitivo: el último cierre verde puede
        # quedar exactamente un ciclo atrás. Cualquier otra divergencia aborta.
        if not (pago == "c" and set(valores) <= {ciclo, ciclo - 1}):
            raise RunnerError("CICLO_INCONSISTENTE:" +
                              ",".join(map(str, sorted(set(valores)))))
    if ciclo is not None and len(set(valores)) == 1:
        cierre_max_dato = next((d for c, d in cierres if c == ciclo), {})
        pagos = [d.get("pago") for d in (cierre_max_dato, ctx_max or {}, tren or {})
                 if d and d.get("pago") in ("a", "b", "c")]
        if len(set(pagos)) > 1:
            raise RunnerError("CICLO_PAGO_INCONSISTENTE:" +
                              ",".join(sorted(set(pagos))))
        if pagos:
            pago = pagos[-1]
    abiertos = [c for c, d, ok in contextos if not ok and
                (ciclo is None or c > ciclo)]
    if tren_abierto is not None and (ciclo is None or tren_abierto > ciclo):
        abiertos.append(tren_abierto)
    if abiertos and len(set(abiertos)) != 1:
        raise RunnerError("CICLO_ABIERTO_INCONSISTENTE:" +
                          ",".join(map(str, sorted(set(abiertos)))))
    fuentes = {"cierre": cierre_max, "contexto": contexto_max, "tren": tren_cerrado}
    if abiertos:
        ciclo, modo = abiertos[0], "reanudar"
    elif ciclo is not None:
        if pago == "c" and permitir_reintento:
            modo = "reintento"
        else:
            ciclo, modo = ciclo + 1, "nuevo"
    else:
        ciclo, modo = min(ciclos), "nuevo"
    if desde is not None and int(desde) != ciclo:
        raise RunnerError("CICLO_NO_DERIVADO:%s!=%s" % (desde, ciclo))
    if ciclo not in ciclos:
        raise RunnerError("UNIDAD_AUSENTE:" + str(ciclo))
    return {"ciclo": ciclo, "modo": modo, "fuentes": fuentes, "pago_previo": pago}
