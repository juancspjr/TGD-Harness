"""Slice frontend BATOPT: gobierna flow.mjs (panel de bateria: titulo sin
denominador tecleado, columnas copias/subprocesos desde el artefacto,
BAT_CHECK P36-P38) y help.mjs (ejemplos 100/100) con store_record_upsert.
Preflight -> amend -> regen -> hallazgo -> validate (mismo patron que govern_generic)."""
import json, hashlib, sqlite3, subprocess, sys, time
from pathlib import Path

TGD = Path(r'C:\Users\juancarlos\TGD')
TALLER = TGD / 'taller'
PY = r'C:\Python315\python.exe'
sys.path.insert(0, r'C:\Users\juancarlos\TGD\estado\SPECS_V62')
import govern_slice as G

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    gsh, mx = G.live(); cid = mx + 1
    print('front BATOPT cid', cid, 'gsh', gsh[:12], flush=True)
    flow = TALLER / '10_Frontend' / 'ui' / 'views' / 'flow.mjs'
    helpm = TALLER / '10_Frontend' / 'ui' / 'help.mjs'
    base = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2106_battery97.json').read_text(encoding='utf-8'))['impacto']
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | {"ADR-HQ-BATOPT-WORKERS", "ADR-HQ-BATOPT-TELEMETRIA", "ADR-HQ-BATOPT-HARDCOPY", "ADR-HQ-BATOPT-DERIVA", "ADR-HQ-BATOPT-CASOS-NUEVOS", "ADR-HQ-BATOPT-P38-SIN-DIARIO", "ADR-HQ-CACHE-FIRMADA", "ADR-HQ-FLOW-BATTERY97", "ADR-HQ-AMEND-PRELOAD", "ADR-HQ-ARBOL-COMPARTIDO", "ADR-HQ-BATERIA-PALANCAS", "ADR-HQ-CHECK54-REGEX", "ADR-HQ-CHECKPOINTS-PRELOAD", "ADR-HQ-EXTRAER-HASH", "ADR-HQ-HASH-STREAM", "ADR-HQ-IMPACT-1PASS", "ADR-HQ-MEMO-RO", "ADR-HQ-PRELOAD-MENOR"}),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py"})}
    fin9 = TALLER / '04_Evidencia_Correcciones' / 'BATERIA_V62_FINAL9.log'
    bat_line = [l for l in fin9.read_text(encoding='utf-8', errors='ignore').splitlines() if l.startswith('BATERÍA:')]
    den = bat_line[-1].split(':')[1].strip() if bat_line else '?'
    spec = {
        "battery_proof": {"bateria": den, "gsh": gsh, "log": "BATERIA_V62_FINAL9.log",
                          "log_sha256": hashlib.sha256(fin9.read_bytes()).hexdigest()},
        "expect_hash": gsh, "impacto": impacto,
        "motivo": "BATOPT frontend: panel de bateria sin denominador tecleado (100 casos) + telemetria copias/subprocesos visible",
        "operations": [
            {"op": "decision_upsert", "id": "ADR-HQ-BATOPT-FRONTEND", "estado": "accepted",
             "domain": "arquitectura", "fecha": "2026-12-10",
             "proponente_id": "auditor-hq@fase62", "evaluador_id": "auditor-dominio@fase236",
             "title": "Flujo: la bateria se lee del artefacto (100 casos, copias y subprocesos por prueba)",
             "decision_txt": (
                 "El panel de la bateria en Flujo ya no lleva el denominador tecleado en el titulo (Las 97) "
                 "sino el total del artefacto de la ultima corrida, y cada fila muestra copias y subprocesos "
                 "lanzados por esa prueba (telemetria gobernada en S2), con el check que ejerce incluido P36 "
                 "(guardian hardlink), P37 (UTC-EXPLICITO solo) y P38 (F09 solo en tres corridas de cache). "
                 "Sin artefacto legible el panel declara sin-dato, jamas un numero inventado. La ayuda usa los "
                 "ejemplos Bueno/Malo con el denominador vigente (100). La interpretacion INT-BATERIA-97 queda "
                 "intacta: describe su corrida historica congelada, no la vigente.")},
            {"op": "dependency_add", "edges": [{"origen": "ADR-HQ-BATOPT-FRONTEND", "destino": "tgd_taller_write", "tipo_arista": "autoriza"}]},
            {"op": "store_record_upsert", "store_id": "tgd_taller_write",
             "registro": "file:10_Frontend/ui/views/flow.mjs",
             "composicion": json.dumps({"sha256": sha(flow), "changeset_id": cid,
                 "motivo": "panel bateria: titulo/summary sin denominador fijo, columnas copias/subprocesos del artefacto, BAT_CHECK P36-P38, grupo BATOPT",
                 "ref_decision": "ADR-HQ-BATOPT-FRONTEND"}, ensure_ascii=False)},
            {"op": "store_record_upsert", "store_id": "tgd_taller_write",
             "registro": "file:10_Frontend/ui/help.mjs",
             "composicion": json.dumps({"sha256": sha(helpm), "changeset_id": cid,
                 "motivo": "ejemplos Bueno/Malo de bateria con denominador vigente 100 (100/100 y 99/100)",
                 "ref_decision": "ADR-HQ-BATOPT-FRONTEND"}, ensure_ascii=False)},
            {"op": "task_upsert", "tareas": [{
                "id": "TAREA-HQ-BATOPT-FRONTEND", "changeset_id": cid, "fase": "F22-Q-V62",
                "objetivo": "Panel de bateria en Flujo gobernado por el artefacto FINAL9: total real, telemetria por prueba y checks P36-P38",
                "criterio_completitud": "node --check ok en ambos archivos; el HTML servido en 7431 trae el titulo nuevo; validate VERDE post-amend",
                "evidencia": "estado/BATOPT_EXP/SANDBOX_FRONT_BATOPT.log", "estado": "completada", "prioridad": 1}]},
        ],
        "rentabilidad": {"negativa": "Si el panel mostrara un total distinto al del artefacto FINAL9, el titulo vuelve a construirse solo desde el JSON con prueba en navegador.",
                          "unidad_util": True},
        "spec_version": "1.0"}
    spath = HERE_PATH = Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_{cid}_slice_BATFRONT.json')
    spath.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    r = G.run([PY, '-B', '01_Motor_SSoT/tgd_preflight.py', str(spath)])
    Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\preflight_{cid}.out').write_text(r.stdout + r.stderr, encoding='utf-8')
    if r.returncode != 0:
        print((r.stdout + r.stderr)[:1500]); print('PREFLIGHT_RECHAZADO'); return 1
    r = G.run([PY, '-B', '01_Motor_SSoT/tgd_amend.py', str(spath), '--expect-hash', gsh])
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1500:]); print('AMEND_FALLA'); return 1
    print([l for l in (r.stdout + r.stderr).splitlines() if 'COMMIT' in l])
    r = G.run([PY, '-B', r'C:\Users\juancarlos\TGD\estado\HQ_234\regen.py'])
    if r.returncode != 0:
        print('REGEN_FALLA'); return 1
    cfg = {"evidencia": "estado/BATOPT_EXP/SANDBOX_FRONT_BATOPT.log", "title": spec["operations"][0]["title"]}
    G.registrar_hallazgo(cid, cfg)
    r = G.run([PY, '-B', r'C:\Users\juancarlos\TGD\estado\HQ_234\regen.py'])
    if r.returncode != 0:
        print('REGEN2_FALLA'); return 1
    t0 = time.time()
    r = G.run([PY, '-B', '01_Motor_SSoT/tgd_validate.py', '--json', '--sin-diario'])
    import re
    m = re.search(r'\{"veredicto".*?\}\s*$', r.stdout.strip(), re.S)
    d = json.loads(m.group(0)) if m else {}
    print(f"validate {time.time()-t0:.1f}s rc={r.returncode} {d.get('veredicto')} {d.get('n_conformes')}/{d.get('n_total')} gsh={d.get('gsh')}")
    for x in d.get('rojos', []):
        print(' ROJO', x.get('code'), str(x.get('detalle'))[:300])
    print('SLICE_OK' if d.get('veredicto') == 'VERDE' else 'SLICE_ROJO')
    return 0 if d.get('veredicto') == 'VERDE' else 1

if __name__ == '__main__':
    raise SystemExit(main())
