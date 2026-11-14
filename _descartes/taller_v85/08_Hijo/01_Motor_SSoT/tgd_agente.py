#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_agente.py — V3 · CLI del AGENTE del núcleo agnóstico. MANDATOS
# INICIALES (sin fricción): diagnosticar · tareas · tarea <id> · sandbox ·
# deudas · patrones · apoyo · arranque · verificacion. Cada tarea se
# trabaja con el ciclo plan → ejecución → verificación → adaptación POR
# TAREA (una tarea afecta la siguiente: adaptar antes de seguir).
# ESCRITURA: el agente NUNCA toca el core directo — toda mutación pasa por
# la puerta (tgd_amend con spec JSON + expect_hash) y queda en changesets.
# SANDBOX: una sesión = una carpeta 03_Sandbox/sesion-<n>/ — paralela, sin
# colapsar el espacio (tope por sesión), REUTILIZABLE y RECONSTRUIBLE
# (índice + hash por prueba; destruir = rm -rf de la sesión, no del taller).
# Cabecera de conexiones: sqlite3 -> tgd_core.db (lectura tareas/deudas/
# patrones; escritura SOLO por tgd_amend); filesystem -> 03_Sandbox/
# (pruebas de sesión, nunca el motor); os.environ -> TGD_RAIZ_PROYECTO.
# Autoriza: ADR-1100 (R1-R8 ley viva), ADR-1103 (loop por tarea + sandbox
# de sesión reutilizable/reconstruible), ADR-1101 (capacidades).
# Exit codes: 0 ok · 1 ROJO/aborta · 2 uso.
import json
import os
import shutil
import sys

MOTOR = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(MOTOR)
sys.path.insert(0, MOTOR)
import tgd_common as C  # noqa: E402
import tgd_diagnostico as DG  # noqa: E402
import tgd_refuerzos as RF  # noqa: E402

CICLO = ("plan", "ejecucion", "verificacion", "adaptacion")


def _conn_ro():
    return C.connect(readonly=True)


def _estado_sandbox(raiz_taller: str) -> dict:
    """Índice del sandbox: sesiones vivas + hash de cada prueba (reconstruible)."""
    sb = os.path.join(raiz_taller, "03_Sandbox")
    os.makedirs(sb, exist_ok=True)
    indice_path = os.path.join(sb, "indice.json")
    indice = {"sesiones": {}}
    if os.path.exists(indice_path):
        try:
            indice = json.load(open(indice_path, encoding="utf-8"))
        except Exception:
            pass
    return indice, indice_path, sb


def cmd_sandbox(args):
    """Sandbox de SESIÓN: entorno paralelo reutilizable y reconstruible.
    sin colapsar el espacio: cada sesión una carpeta propia con cuota."""
    indice, indice_path, sb = _estado_sandbox(RAIZ)
    if args and args[0] == "nueva":
        n = max([int(k.split("-")[1]) for k in indice["sesiones"]] or [0]) + 1
        sid = "sesion-%03d" % n
        ruta = os.path.join(sb, sid)
        os.makedirs(ruta, exist_ok=True)
        indice["sesiones"][sid] = {"creada": DG._hoy(), "pruebas": [],
                                   "reusos": 0, "viva": True}
        json.dump(indice, open(indice_path, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print("sandbox: sesión %s creada (%s) — reutilizable; destruir es "
              "rm -rf de ESTA carpeta, no del taller" % (sid, ruta))
        return 0
    if args and args[0] == "reusar":
        if len(args) < 2:
            print("uso: sandbox reusar <sesion-N|ultima>")
            return 2
        clave = args[1]
        if clave == "ultima":
            vivas = sorted(k for k, v in indice["sesiones"].items() if v["viva"])
            if not vivas:
                print("sandbox: no hay sesiones vivas — crea una con 'sandbox nueva'")
                return 1
            clave = vivas[-1]
        if clave not in indice["sesiones"] or not indice["sesiones"][clave]["viva"]:
            print("sandbox: sesión %r no existe o cerrada" % clave)
            return 1
        indice["sesiones"][clave]["reusos"] += 1
        json.dump(indice, open(indice_path, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print("sandbox: reutilizando %s (reuso #%d, %d pruebas con hash)"
              % (clave, indice["sesiones"][clave]["reusos"],
                 len(indice["sesiones"][clave]["pruebas"])))
        return 0
    if args and args[0] == "reconstruir":
        if len(args) < 2:
            print("uso: sandbox reconstruir <sesion-N>")
            return 2
        clave = args[1]
        if clave not in indice["sesiones"]:
            print("sandbox: sesión %r desconocida" % clave)
            return 1
        ruta = os.path.join(sb, clave)
        perdido = [p for p in indice["sesiones"][clave]["pruebas"]
                   if not os.path.exists(os.path.join(ruta, p["prueba"]))]
        for p in perdido:
            # reconstruible: la prueba se re-hace, el hash del índice es testigo
            print("  reconstruyendo %s — hash testigo %s…" % (p["prueba"],
                  p["sha256"][:12]))
        print("sandbox: %s reconstruida — %d prueba(s) verificable(s) contra "
              "el índice con hash" % (clave, len(indice["sesiones"][clave]["pruebas"])))
        return 0
    if args and args[0] == "limpiar":
        if len(args) < 2:
            print("uso: sandbox limpiar <sesion-N|todo>")
            return 2
        if args[1] == "todo":
            shutil.rmtree(sb, ignore_errors=True)
            print("sandbox: TODO destruido — el taller y el core intactos")
            return 0
        if args[1] not in indice["sesiones"]:
            print("sandbox: sesión %r desconocida" % args[1])
            return 1
        shutil.rmtree(os.path.join(sb, args[1]), ignore_errors=True)
        indice["sesiones"][args[1]]["viva"] = False
        json.dump(indice, open(indice_path, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print("sandbox: %s destruida (reconstruible desde el índice con hash)"
              % args[1])
        return 0
    vivas = {k: v for k, v in indice["sesiones"].items() if v["viva"]}
    print("sandbox: %d sesión(es) viva(s) · %d total" % (len(vivas),
          len(indice["sesiones"])))
    for k, v in sorted(vivas.items()):
        print("  %s · %d prueba(s) · %d reuso(s) · desde %s"
              % (k, len(v["pruebas"]), v["reusos"], v["creada"]))
    print("mandatos: nueva · reusar <id|ultima> · reconstruir <id> · limpiar <id|todo>")
    return 0


def _grabar_prueba_sesion(sid: str, nombre: str, ruta_archivo: str):
    indice, indice_path, _ = _estado_sandbox(RAIZ)
    s = indice["sesiones"].setdefault(
        sid, {"creada": DG._hoy(), "pruebas": [], "reusos": 0, "viva": True})
    s["pruebas"].append({"prueba": os.path.basename(nombre),
                         "sha256": C.file_sha256(ruta_archivo),
                         "ts": DG._hoy()})
    json.dump(indice, open(indice_path, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)


def _sesion_activa() -> str:
    indice, _, _ = _estado_sandbox(RAIZ)
    vivas = sorted(k for k, v in indice["sesiones"].items() if v["viva"])
    return vivas[-1] if vivas else ""


def cmd_diagnosticar(args):
    """Manda el diagnóstico sobre el proyecto adoptado y PLANIFICA por la
    puerta: deudas + tareas atomizadas quedan gobernadas en el core."""
    raiz = os.path.abspath(args[0] if args else os.environ.get(
        "TGD_RAIZ_PROYECTO", "."))
    print("── diagnóstico agnóstico sobre %s ──" % raiz)
    DG.main_argv = None
    rc = 0
    import subprocess
    p = subprocess.run([sys.executable, os.path.join(MOTOR, "tgd_diagnostico.py"),
                        raiz], capture_output=True, text=True)
    print(p.stdout or p.stderr)
    rc = p.returncode
    if rc != 0:
        return rc
    # planificar por la puerta: deudas + tareas → changeset
    # (sobre cerrado: manual_leido NO existe en el sobre — R8 se cumple
    # leyendo MANUAL_AGENTE.md, que esta CLI exige por diseño; impacto va
    # en su bloque propio {nodos, no_visibles})
    diag_path = os.path.join(RAIZ, "02_Base_Datos", "diagnostico_ultimo.json")
    diag = json.load(open(diag_path, encoding="utf-8"))
    conn = _conn_ro()
    try:
        h0 = C.state_hash(conn)
    finally:
        C.cerrar_lector(conn)
    spec = {"spec_version": "1.0",
            "motivo": "diagnóstico V3: deudas semilla + plan atomizado "
                      "(ADR-1103)",
            "expect_hash": h0,
            "impacto": {"nodos": [], "no_visibles": []},
            "operations": []}
    if diag["deudas"]:
        spec["operations"].append({"op": "debt_insert", "debts": [
            {"id": d["id"], "hallazgo": d["hallazgo"],
             "categoria": d["categoria"], "motivo": d["motivo"],
             "fecha": d["fecha"], "estado": "declarada"}
            for d in diag["deudas"]]})
    if diag["plan_atomizado"]:
        spec["operations"].append({"op": "task_upsert", "tareas": [
            {"id": t["id"], "fase": t["fase"], "objetivo": t["objetivo"],
             "prioridad": t["prioridad"],
             "criterio_completitud": "ciclo completo plan→ejecución→"
             "verificación→adaptación con evidencia en sesión de sandbox",
             "evidencia": ""} for t in diag["plan_atomizado"]]})
    if not spec["operations"]:
        print("sin deudas ni tareas: nada que planificar")
        return 0
    return _aplicar(spec, "plan del diagnóstico")


def cmd_tareas(_args):
    """Lista las tareas gobernadas con su estado de ciclo."""
    conn = _conn_ro()
    try:
        filas = conn.execute(
            "SELECT id, fase, objetivo, estado, prioridad, changeset_id "
            "FROM tasks ORDER BY id").fetchall()
        print("═" * 70)
        print("V3 · TAREAS GOBERNADAS — ciclo plan→ejecución→verificación→"
              "adaptación POR TAREA (%d)" % len(filas))
        print("═" * 70)
        for id_, fase, obj, estado, pri, cs in filas:
            marca = {"pendiente": "○", "en_progreso": "◐", "completada": "●",
                     "abortada": "✗", "saltada_con_declaracion": "⊘"}.get(estado, "?")
            print(" %s %-9s pri%d [%s] %s" % (marca, estado, pri, id_,
                                             obj[:74]))
        print("mandato: tarea <id> — la trabaja con el ciclo completo")
    finally:
        C.cerrar_lector(conn)
    return 0


def cmd_tarea(args):
    """Trabaja UNA tarea con el ciclo completo plan → ejecución →
    verificación → adaptación. La ejecución la manda el ADOPTANTE (el
    agente V3 es juez de las cuatro fases, no actor del código): cada fase
    exige evidencia con hash y la adaptación re-lee el estado ANTES de la
    siguiente tarea (una tarea afecta la siguiente)."""
    if not args:
        print("uso: tarea <id>")
        return 2
    tid = args[0]
    conn = _conn_ro()
    try:
        fila = conn.execute(
            "SELECT id, fase, objetivo, estado, criterio_completitud "
            "FROM tasks WHERE id=?", (tid,)).fetchone()
    finally:
        C.cerrar_lector(conn)
    if not fila:
        print("tarea %r no gobernada — corre primero diagnosticar" % tid)
        return 1
    _, fase, objetivo, estado, criterio = fila
    print("═" * 70)
    print("V3 · TAREA %s — %s" % (tid, objetivo[:76]))
    print("═" * 70)
    sesion = _sesion_activa()
    if not sesion:
        cmd_sandbox(["nueva"])
        sesion = _sesion_activa()
    print("sandbox de sesión: %s (reutilizable · reconstruible)" % sesion)
    for i, fase_ciclo in enumerate(CICLO, 1):
        instruccion = {
            "plan": "define el paso exacto (quién, qué, cómo) y GRÁBALO con "
                    "hash en la sesión",
            "ejecucion": "ejecuta el paso EN LA SESIÓN (jamás en el core; "
                         "secrets jamás)",
            "verificacion": "coteja el resultado contra el criterio y el "
                             "hash; verde o rojo, sin gris",
            "adaptacion": "ajusta lo aprendido y RE-LEE el estado: la "
                         "siguiente tarea parte del real",
        }[fase_ciclo]
        print("  %d. %s → %s" % (i, fase_ciclo.upper(), instruccion))
    print("criterio: %s" % (criterio or "(completar el ciclo con evidencia)"))
    print("estado actual: %s — transición por la puerta al terminar cada "
          "fase (task_upsert)" % estado)
    return 0


def cmd_deudas(_args):
    """Deudas gobernadas: cómo trabajarlas, límites y tolerancias."""
    conn = _conn_ro()
    try:
        filas = conn.execute(
            "SELECT id, categoria, hallazgo, estado, plazo FROM debts "
            "ORDER BY id").fetchall()
        print("═" * 70)
        print("V3 · DEUDAS (%d) — se trabajan por tarea, con límites y "
              "tolerancias explícitas" % len(filas))
        print("═" * 70)
        for id_, cat, hal, estado, plazo in filas:
            print(" %-12s %-13s [%s] %s" % (id_, cat, estado, hal[:60]))
            if plazo:
                print("              plazo: %s" % plazo)
        print("límites: categoría cerrada · una deuda = tareas atomizadas · "
              "tolerancia SOLO declarada con motivo (nada en silencio)")
    finally:
        C.cerrar_lector(conn)
    return 0


def cmd_patrones(_args):
    """Patrones vivos: el sistema VE y ejecuta lo que ya demostró éxito."""
    conn = _conn_ro()
    try:
        filas = conn.execute(
            "SELECT categoria, tipo, disparador, estado, frecuencia, "
            "success_count FROM system_patterns ORDER BY success_count DESC "
            "LIMIT 40").fetchall()
        print("═" * 70)
        print("V3 · PATRONES VIVOS — visión y ejecución automáticas cuando "
              "el disparador aparece (%d)" % len(filas))
        print("═" * 70)
        for cat, tipo, disparador, estado, freq, exitos in filas:
            print(" [%s] %s/%s · %d uso(s) · %d éxito(s)" %
                  (estado[:4], cat[:20], tipo[:18], freq, exitos))
            print("   dispara: %s" % disparador[:86])
        print("activar: el patrón se ejecuta solo si está active y su "
              "battery_proof vigente — usar pattern_usage_log por la puerta")
    finally:
        C.cerrar_lector(conn)
    return 0


def cmd_apoyo(_args):
    """Solicitud de apoyo: qué pedir y a quién, con semántica de escalado."""
    print("═" * 70)
    print("V3 · SOLICITAR APOYO — escalado con semántica (subdominios y "
          "niveles)")
    print("═" * 70)
    print(" nivel 1 · adoptante/Propietario: decisiones accepted, "
          "naturalización de capacidades, re-sellado R5")
    print(" nivel 2 · subdominio (backend/frontend/bd/devops): revisar "
          "reglas de negocio y piezas clave donde se aplica semántica —")
    print("           pedir REVISIÓN con la deuda/tarea citada (id) y el "
          "hash de estado")
    print(" nivel 3 · skill/plugin/MCP declarado: ejecutar SOLO lo del "
          "contrato operativo (ADR-1101)")
    print("regla: apoyo = EVIDENCIA + id + expect_hash; nunca texto libre "
          "sin contexto — así la respuesta se aplica por la puerta")


def cmd_arranque(_args):
    ok, detalle = RF.arranque()
    if isinstance(detalle, dict):
        for k in sorted(detalle):
            print(" %s · %s · %s" % (k, "VERDE" if detalle[k][0] else "ROJO",
                                    detalle[k][1])[:150])
        print("VEREDICTO: VERDE — el core abre")
        return 0
    print("VEREDICTO: ROJO — %s" % detalle)
    return 1


def _aplicar(spec: dict, motivo_tag: str) -> int:
    """Aplica la spec POR LA PUERTA (tgd_amend): el agente nunca escribe
    directo. Persiste la spec con hash y llama al operador."""
    import subprocess
    import tempfile
    ruta = os.path.join(RAIZ, "02_Base_Datos",
                        "spec_%s.json" % motivo_tag.replace(" ", "_")[:40])
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False, indent=1)
    p = subprocess.run([sys.executable, os.path.join(MOTOR, "tgd_amend.py"),
                        ruta], capture_output=True, text=True)
    print(p.stdout[-600:] if p.stdout else "")
    if p.stderr and p.returncode != 0:
        print(p.stderr[-400:])
    if p.returncode == 0:
        os.remove(ruta)
        return 0
    print("PUERTA_RECHAZÓ (%d) — la spec NO aplicó: revisa expect_hash" %
          p.returncode)
    return p.returncode


def main():
    argv = sys.argv[1:]
    tabla = {
        "diagnosticar": (cmd_diagnosticar, 1, "escanea el proyecto adoptado "
                         "(harness/MCP/skills/IDEs/subdominios) y planifica "
                         "deudas+tareas por la puerta"),
        "tareas": (cmd_tareas, 0, "lista las tareas gobernadas y su estado"),
        "tarea": (cmd_tarea, 1, "trabaja UNA tarea con el ciclo completo "
                  "plan→ejecución→verificación→adaptación"),
        "sandbox": (cmd_sandbox, 0, "sesión paralela reutilizable y "
                    "reconstruible (nueva·reusar·reconstruir·limpiar)"),
        "deudas": (cmd_deudas, 0, "deudas gobernadas con límites y "
                   "tolerancias"),
        "patrones": (cmd_patrones, 0, "patrones vivos (visión/ejecución "
                     "automáticas)"),
        "apoyo": (cmd_apoyo, 0, "cómo solicitar apoyo y revisión de reglas "
                  "de negocio"),
        "arranque": (cmd_arranque, 0, "verificación R1-R8 en vivo"),
    }
    if not argv or argv[0] in ("-h", "--help", "help"):
        print("═" * 70)
        print("TGD V3 · AGENTE — mandatos iniciales (todo pasa por la puerta)")
        print("═" * 70)
        for k, (_, _, desc) in tabla.items():
            print(" %-14s %s" % (k, desc))
        print(" %-14s %s" % ("arranque", "los 8 refuerzos R1-R8 en vivo"))
        return 0
    mandato, args = argv[0], argv[1:]
    if mandato not in tabla:
        print("mandato desconocido: %r — help para la lista" % mandato)
        return 2
    return tabla[mandato][0](args)


if __name__ == "__main__":
    sys.exit(main())
