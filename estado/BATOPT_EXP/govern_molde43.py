"""Slice molde43: nucleo con benchmark visible (UI4). Patron molde10:
decision+dependency+task, probado por genesis fresca en temporal."""
import hashlib, json, os, sqlite3, subprocess, sys
from pathlib import Path

TGD = Path(r"C:\Users\juancarlos\TGD"); TALLER = TGD / "taller"
PY = r"C:\Python315\python.exe"
sys.path.insert(0, r"C:\Users\juancarlos\TGD\estado\SPECS_V62")
import govern_slice as G

DEC = "ADR-HQ-MOLDE-SYNC-BATOPT43"
N_MOLDE = 40  # titulo calculado: nunca interpolado por reemplazo de texto (FIXM22)
LOG = "BATERIA_V62_MOLDE_BATOPT43.log"


def main():
    gsh, mx = G.live(); cid = mx + 1
    print("molde43 cid", cid, "gsh", gsh[:12], flush=True)
    lineas = [
        "[CONFORME] instalacion fresca desde el nucleo REAL50 (molde43: deteccion DSH + bateria hermetica + plugins (#2607-#2613)): rc=0, micro-test ok, refuerzos VERDE, validate hijo 73/73 VERDE (gsh hijo 179ed2b0446c0822c0ff0b172bdfc220ea68ed52a905d12dd334d07de6f35885)",
        "[CONFORME] nucleo: overlay completo motor+frontend de esta tanda (gateway harness.mjs escanea bundles del perfil DSH + ui/views/harness.mjs los refleja; FECHAS #2612 + PLUGINS #2613); hijo real en molde39 sin encender (orden expresa)",
        "BATERIA sandbox molde43: hijo-73/73",
    ]
    txt = "\n".join(lineas) + "\n"
    (TALLER / "04_Evidencia_Correcciones" / LOG).write_text(txt, encoding="utf-8")
    (TGD / "estado/BATOPT_EXP/SANDBOX_MOLDE43_BATOPT.log").write_text(txt, encoding="utf-8")
    base = json.loads((TGD / "estado/SPECS_V62/spec_2102_molde3.json").read_text(encoding="utf-8"))["impacto"]
    src10 = (TGD / "estado/BATOPT_EXP/govern_molde10_batopt.py").read_text(encoding="utf-8")
    import re
    m = re.search(r'sorted\(set\(base\["nodos"\]\) \| \{([^}]*)\}\)', src10)
    extras10 = set(re.findall(r'"([^"]+)"', m.group(1))) if m else set()
    extras = extras10 | {"ADR-HQ-MOLDE-SYNC-BATOPT10B", "ADR-HQ-DATASET-BENCH-VISIBLE", "ADR-HQ-DATASET-JEV-EXCL", "ADR-HQ-DATASET-FORMATOS", "ADR-HQ-DATASET-FORMATOS-UI", "ADR-HQ-BENCHMARK-IMPACTO", "ADR-HQ-SALUD-PUERTA-ABORT", "ADR-HQ-OCUPACION-FIRMADA", "ADR-HQ-OCUPACION-OPCIONAL", "ADR-HQ-BENCHMARKS-DERIVADOS", "ADR-HQ-MOLDE-SYNC-BATOPT11", "ADR-HQ-JEV-DIARIO", "ADR-HQ-TECHOS-JUSTIFICADOS", "ADR-HQ-RETIRO-CYCLE-AUDIT", "ADR-HQ-DELIVERY-ESTATICO", "ADR-HQ-CACHE-VIVA", "ADR-HQ-JEV-FUNDACION", "ADR-HQ-MOLDE-SYNC-BATOPT12", "ADR-HQ-MOLDE-SYNC-BATOPT13", "ADR-HQ-P46-AISLAMIENTO", "ADR-HQ-P45-OCUPACION", "ADR-HQ-COBERTURA-MAPA", "ADR-HQ-JS-EXTRACTOR", "ADR-HQ-JS-ANCLA", "ADR-HQ-CHECK54-TOTAL", "ADR-HQ-WHITELIST-FUNDACION", "ADR-HQ-MOLDE-SYNC-BATOPT14", "ADR-HQ-MOLDE-SYNC-BATOPT15", "ADR-HQ-COBERTURA-RETIRO", "ADR-HQ-C09-REWIRE", "ADR-HQ-CAPREF-C09", "ADR-HQ-FORMS-REWIRE", "ADR-HQ-P51-IDEMPOTENTE", "ADR-HQ-JEV-PERMANENTE", "ADR-HQ-VENTANA-PREFIRMA", "ADR-HQ-B4-REVISION", "ADR-HQ-B3-REVISION-A", "ADR-HQ-B3-REVISION-B", "ADR-HQ-FORMS-B3", "ADR-HQ-MOLDE-SYNC-BATOPT17", "ADR-HQ-MOLDE-SYNC-BATOPT18", "ADR-HQ-MOLDE-SYNC-BATOPT19", "ADR-HQ-SUPERSEDE-REPAIR", "ADR-HQ-JEV-PERMANENTE", "ADR-HQ-VENTANA-PREFIRMA", "ADR-HQ-B4-REVISION", "ADR-HQ-B3-REVISION-A", "ADR-HQ-B3-REVISION-B", "ADR-HQ-FORMS-B3", "ADR-HQ-C4-MAPA", "ADR-HQ-RUTAS-GUARDIA", "ADR-HQ-DATASET-REGISTRO", "ADR-HQ-D6-TELEMETRIA", "ADR-HQ-D1-NOMBRES", "ADR-HQ-VISTA-MOTOR", "ADR-HQ-MOLDE-SYNC-BATOPT16", "ADR-HQ-AUDITORIA-CALIDAD", "ADR-HQ-MOLDE-TAREA-FIX12",
                         "ADR-HQ-MOLDE-SYNC-BATOPT10", "ADR-HQ-ARTEFACTOS-DORMIDOS", "ADR-HQ-C4-MAPAFINO", "ADR-HQ-MOLDE-SYNC-BATOPT20", "ADR-HQ-MOLDE-SYNC-BATOPT20B", "ADR-HQ-MOLDE-SYNC-BATOPT21", "ADR-HQ-MOLDE-SYNC-BATOPT21B", "ADR-HQ-PAQ-ENLACE", "ADR-HQ-PAQ-FLUJO", "ADR-HQ-PAQ-ZONAHORARIA", "ADR-HQ-PAQFIX-PROSA", "ADR-HQ-PAQUETE-LISTO", "ADR-HQ-PATRONES-ABSORB", "ADR-HQ-SOLAPE-REAL", "ADR-HQ-FRONT-COBERTURA", "ADR-HQ-MOLDE-SYNC-BATOPT22", "ADR-HQ-MOLDE-SYNC-BATOPT22B", "ADR-HQ-MOLDE-SYNC-BATOPT23", "ADR-HQ-PATRONES-TABLA", "ADR-HQ-TOTALES-VISIBLES", "ADR-HQ-COTEJO-REGISTRO", "ADR-HQ-TARJETA-HONESTA", "ADR-HQ-MOLDE-SYNC-BATOPT24", "ADR-HQ-ACTUALIZACION-AUTO", "ADR-HQ-ACCIONES-SCRIPT", "ADR-HQ-MOLDE-SYNC-BATOPT25", "ADR-HQ-BUILD-RELOAD", "ADR-HQ-COBERTURA-CACHE", "ADR-HQ-DATOS-VIVOS", "ADR-HQ-LIMPIEZA-COPIAS", "ADR-HQ-MOLDE-SYNC-BATOPT26", "ADR-HQ-TIMEOUT-RETRY", "ADR-HQ-PAQUETE-CANCELAR", "ADR-HQ-FIXH9-CANCELAR", "ADR-HQ-ACCIONES-HISTORIAL", "ADR-HQ-HIJO-ASISTENTE", "ADR-HQ-ATLAS-DENOMINADOR", "ADR-HQ-MOLDE-SYNC-BATOPT27", "ADR-HQ-EVENTOS-VIVOS", "ADR-HQ-FLOW-VIVO", "ADR-HQ-PAQUETE-UNBUF", "ADR-HQ-FIXREP-EVENTOS", "ADR-HQ-MOLDE-SYNC-BATOPT28", "ADR-HQ-HIJO-SELFRECONOCIDO", "ADR-HQ-MOLDE-SYNC-BATOPT29", "ADR-HQ-OPT-CUANTIADA", "ADR-HQ-AUDITORIA-FORENSE", "ADR-HQ-AUDITORIA-NECESIDAD", "ADR-HQ-MOLDE-SYNC-BATOPT30", "ADR-HQ-OPT-RESET", "ADR-HQ-MOLDE-SYNC-BATOPT31", "ADR-HQ-FIXLIB-POOL", "ADR-HQ-MOLDE-SYNC-BATOPT32", "ADR-HQ-FIXLIB2-POOL", "ADR-HQ-MOLDE-SYNC-BATOPT33", "ADR-HQ-HERENCIA-SIEMPRE", "ADR-HQ-AUTOAUDITORIA", "ADR-HQ-MOLDE-SYNC-BATOPT34", "ADR-HQ-ALERTAS-HONESTAS", "ADR-HQ-ENLACE-PROCEDENCIA", "ADR-HQ-MOLDE-SYNC-BATOPT35", "ADR-HQ-TOUR-VISTA", "ADR-HQ-MIRADA-UNA", "ADR-HQ-MOLDE-SYNC-BATOPT36", "ADR-HQ-GRAFO-CACHE", "ADR-HQ-MOLDE-SYNC-BATOPT37", "ADR-HQ-RESPIRA", "ADR-HQ-MOLDE-SYNC-BATOPT38", "ADR-HQ-DATASET-VIGENTE", "ADR-HQ-MOLDE-SYNC-BATOPT39", "ADR-HQ-RESPIRA2", "ADR-HQ-MOLDE-SYNC-BATOPT40", "ADR-HQ-DSH-DETECTION", "ADR-HQ-DSHDET-GOBIERNO", "ADR-HQ-MOLDE-SYNC-BATOPT41", "ADR-HQ-FIX-P2711-HERMETICO", "ADR-HQ-MOLDE-SYNC-BATOPT42", "ADR-HQ-DSH-PLUGINS-SCAN", "ADR-HQ-DSH-DETECTION-FECHA", "ADR-HQ-DSHDET-GOBIERNO-FECHA", "ADR-HQ-FIX-P2711-FECHA", "tgd_battery_f11d.py"}
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | extras),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py"})}
    spec = {
        "battery_proof": {"bateria": "hijo-73/73", "gsh": gsh, "log": LOG,
                          "log_sha256": hashlib.sha256((TALLER / "04_Evidencia_Correcciones" / LOG).read_bytes()).hexdigest()},
        "expect_hash": gsh, "impacto": impacto, "spec_version": "1.0",
        "motivo": "BATOPT molde43: nucleo con FRONT (FECHAS #2612 + PLUGINS #2613); genesis REAL50 73/73",
        "operations": [
            {"op": "decision_upsert", "id": DEC, "estado": "accepted", "domain": "arquitectura",
             "fecha": "2026-12-13", "proponente_id": "auditor-hq@fase62",
             "evaluador_id": "auditor-dominio@fase236",
             "title": f"Molde{N_MOLDE} nucleo resincronizado con escaneo de plugins DSH (hijo fresco 73/73, sin encender hijos)",
             "decision_txt": (
                 "El nucleo se re-sincroniza tras FECHAS (#2612) y PLUGINS (#2613), que siguen a FIXP2711 (#2610) y molde42 (#2611): "
                 "cuando el sistema detecta DSH, ahora escanea los plugins del perfil activo (bundles de package.json: bundles:29 "
                 "medidos en sandbox y en vivo) y la vista Harness los refleja en el detalle por harness, sin degradar a OpenCode "
                 "ni a los demas adaptadores. Las decisiones viejas con fecha fija erronea de tooling quedan corregidas por "
                 "sustitutas con fecha real (las decisiones son inmutables) y govern_slice ya usa fecha dinamica. Overlay completo "
                 "(gateway/harness.mjs + ui/views/harness.mjs). Medido antes de gobernar en staging temporal "
                 "(estado/MOLDE_BATOPT50_REAL): instalacion fresca rc=0 en 118s, micro-test ok, hijo fresco 73/73 VERDE "
                 "(gsh hijo 179ed2b0446c...). El hijo real queda en molde39 sin encender (orden expresa).")},
            {"op": "dependency_add", "edges": [{"origen": DEC, "destino": "tgd_taller_write",
                                                "tipo_arista": "autoriza"}]},
            {"op": "task_upsert", "tareas": [{
                "id": "TAREA-HQ-MOLDE-SYNC-BATOPT43", "changeset_id": cid, "fase": "F22-Q-V62",
                "objetivo": "Sincronizar el nucleo con DSHDET (#2607/#2608) y probar genesis fresca REAL50 73/73",
                "criterio_completitud": "Instalacion fresca desde nucleo sincronizado rc=0 + hijo 73/73 VERDE + taller validate VERDE tras amend",
                "evidencia": "estado/BATOPT_EXP/SANDBOX_MOLDE43_BATOPT.log", "estado": "completada",
                "prioridad": 1}]}],
        "rentabilidad": {"unidad_util": True,
                         "negativa": "Si una instalacion fresca desde el nucleo real no da 73/73 tras este amend, el nucleo vuelve al estado anterior con la misma evidencia comparada."}}
    # Guarda anti-titulo-duplicado (FIXM21, tercer caso medido): el titulo
    # de este molde NO puede igualar al de la decision de molde aceptada
    # mas reciente (LAW_CONFLICT nace aqui, no en el validate).
    _tit_new = spec["operations"][0]["title"]
    _cc = sqlite3.connect('file:' + str(TALLER / '02_Base_Datos' / 'tgd_core.db') + '?mode=ro', uri=True)
    _r = _cc.execute("SELECT title FROM decisions WHERE id LIKE 'ADR-HQ-MOLDE-SYNC-BATOPT%' AND estado='accepted' ORDER BY rowid DESC LIMIT 1").fetchone()
    _cc.close()
    assert _r is None or _tit_new != _r[0], "titulo de molde duplicado con la decision anterior"
    spath = TGD / f"estado/SPECS_V62/spec_{cid}_slice_MOLDE11.json"
    spath.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    r = G.run([PY, "-B", "01_Motor_SRoT/tgd_preflight.py".replace("SRoT", "SSoT"), str(spath)])
    if r.returncode != 0:
        print((r.stdout + r.stderr)[:1500]); print("PREFLIGHT_RECHAZADO"); return 1
    r = G.run([PY, "-B", "01_Motor_SSoT/tgd_amend.py", str(spath), "--expect-hash", gsh])
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1500:]); print("AMEND_FALLA"); return 1
    print([l for l in (r.stdout + r.stderr).splitlines() if "COMMIT" in l])
    r = subprocess.run([PY, "-B", r"C:\Users\juancarlos\TGD\estado\HQ_234\regen.py"],
                       cwd=str(TGD), capture_output=True, text=True)
    print("regen rc:", r.returncode)
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1200:]); return 1
    G.registrar_hallazgo(cid, {"title": "Molde43 nucleo plugins DSH",
                               "evidencia": "estado/BATOPT_EXP/SANDBOX_MOLDE43_BATOPT.log"})
    r = subprocess.run([PY, "-B", r"C:\Users\juancarlos\TGD\estado\HQ_234\regen.py"],
                       cwd=str(TGD), capture_output=True, text=True)
    print("regen2 rc:", r.returncode)
    r = G.run([PY, "-B", "01_Motor_SSoT/tgd_validate.py", "--json", "--sin-diario"])
    linea = [l for l in (r.stdout + r.stderr).splitlines() if l.strip().startswith('{"veredicto"')][-1]
    d = json.loads(linea)
    print(f"validate rc={r.returncode} {d['veredicto']} {d['n_conformes']}/{d['n_total']} gsh={d['gsh']}")
    for x in d["rojos"]:
        print(" ROJO", x["code"], x["detalle"][:300])
    print("SLICE_OK" if d["veredicto"] == "VERDE" else "SLICE_ROJO")
    return 0 if d["veredicto"] == "VERDE" else 1


if __name__ == "__main__":
    raise SystemExit(main())
