"""Slice Atlas BATOPT: inspector por direccion (inferiores/superiores/
horizontales + transitivos), boton para-el-agente (copia tgd_deps), Enter en
busqueda abre el nodo, enlace directo #/atlas?nodo=<id>. Patron govern_front."""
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
    print('atlas BATOPT cid', cid, 'gsh', gsh[:12], flush=True)
    atlas = TALLER / '10_Frontend' / 'ui' / 'views' / 'atlas.mjs'
    base = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2106_battery97.json').read_text(encoding='utf-8'))['impacto']
    impacto = {"no_visibles": base["no_visibles"],
               "nodos": sorted(set(base["nodos"]) | {"ADR-HQ-BATOPT-WORKERS", "ADR-HQ-BATOPT-TELEMETRIA", "ADR-HQ-BATOPT-HARDCOPY", "ADR-HQ-BATOPT-DERIVA", "ADR-HQ-BATOPT-CASOS-NUEVOS", "ADR-HQ-BATOPT-P38-SIN-DIARIO", "ADR-HQ-BATOPT-FRONTEND", "ADR-HQ-CACHE-FIRMADA", "ADR-HQ-FLOW-BATTERY97", "ADR-HQ-AMEND-PRELOAD", "ADR-HQ-ARBOL-COMPARTIDO", "ADR-HQ-BATERIA-PALANCAS", "ADR-HQ-CHECK54-REGEX", "ADR-HQ-CHECKPOINTS-PRELOAD", "ADR-HQ-EXTRAER-HASH", "ADR-HQ-HASH-STREAM", "ADR-HQ-IMPACT-1PASS", "ADR-HQ-MEMO-RO", "ADR-HQ-PRELOAD-MENOR", "ADR-HQ-DEPS-CLI", "ADR-HQ-OBS2-TRUNCADO", "ADR-HQ-MOLDE-SYNC-BATOPT", "tgd_deps.py", "tgd_graph.py"}),
               "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py", "tgd_deps.py"})}
    fin = TALLER / '04_Evidencia_Correcciones' / 'BATERIA_V62_ATLAS.log'
    spec = {
        "battery_proof": {"bateria": "2/2", "gsh": gsh, "log": "BATERIA_V62_ATLAS.log",
                          "log_sha256": hashlib.sha256(fin.read_bytes()).hexdigest()},
        "expect_hash": gsh, "impacto": impacto,
        "motivo": "BATOPT atlas: dependencias por direccion para humanos y agentes (depsOf == tgd_deps en grafo real) + enlace directo por nodo",
        "operations": [
            {"op": "decision_upsert", "id": "ADR-HQ-ATLAS-DEPS", "estado": "accepted",
             "domain": "arquitectura", "fecha": "2026-12-11",
             "proponente_id": "auditor-hq@fase62", "evaluador_id": "auditor-dominio@fase236",
             "title": "Atlas: el inspector separa inferiores/superiores/horizontales y entrega el comando del agente",
             "decision_txt": (
                 "El inspector del Atlas agrupaba las aristas en una lista plana truncada a 12 sin direccion: "
                 "un agente (o una persona) no podia ver de un vistazo de que depende un nodo, quien depende de "
                 "el (directo y en cadena) ni sus pares. Ahora depsOf() clasifica salientes (inferiores), "
                 "entrantes (superiores) con cierre transitivo, y horizontales (co-dependientes), con la misma "
                 "semantica que tgd_deps.py: verificado en sandbox contra el grafo real del gateway "
                 "(tgd_battery.py: 8 salientes, 13 entrantes, 182 transitivos, identicos en ambas surface) y "
                 "con grafo sintetico dirigido. El boton «para el agente» copia el comando tgd_deps del nodo; "
                 "Enter en la busqueda abre el nodo en el inspector; el enlace #/atlas?nodo=<id> abre directo "
                 "en el nodo. La procedencia ya no cita un validate rancio (decía 70/70).")},
            {"op": "dependency_add", "edges": [{"origen": "ADR-HQ-ATLAS-DEPS", "destino": "tgd_taller_write", "tipo_arista": "autoriza"}]},
            {"op": "store_record_upsert", "store_id": "tgd_taller_write",
             "registro": "file:10_Frontend/ui/views/atlas.mjs",
             "composicion": json.dumps({"sha256": sha(atlas), "changeset_id": cid,
                 "motivo": "inspector por direccion (depsOf) + transitivos/horizontales + copiar comando tgd_deps + Enter abre nodo + deep-link ?nodo=",
                 "ref_decision": "ADR-HQ-ATLAS-DEPS"}, ensure_ascii=False)},
            {"op": "task_upsert", "tareas": [{
                "id": "TAREA-HQ-ATLAS-DEPS", "changeset_id": cid, "fase": "F22-Q-V62",
                "objetivo": "Que Atlas responda en una vista quien depende de que, y entregue el comando del agente",
                "criterio_completitud": "node --check ok; depsOf sintetico y real == tgd_deps; servidor 7431 sirve el archivo nuevo; validate VERDE post-amend",
                "evidencia": "estado/BATOPT_EXP/SANDBOX_ATLAS.log", "estado": "completada", "prioridad": 1}]},
        ],
        "rentabilidad": {"negativa": "Si el inspector agrupara mal una direccion frente al grafo real, la agrupacion vuelve a la lista plana con la evidencia del cruce corregida.",
                          "unidad_util": True},
        "spec_version": "1.0"}
    spath = Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_{cid}_slice_ATLAS.json')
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
    cfg = {"evidencia": "estado/BATOPT_EXP/SANDBOX_ATLAS.log", "title": spec["operations"][0]["title"]}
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
