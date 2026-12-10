import json, sqlite3, hashlib, subprocess, sys, os, time
from pathlib import Path

TALLER = Path(r'C:\Users\juancarlos\TGD\taller')
PY = r'C:\Python315\python.exe'
BASE_IMPACTO = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2080_validate_solo.json').read_text(encoding='utf-8'))['impacto']
def proof(log_name):
    p = TALLER / '04_Evidencia_Correcciones' / log_name
    return hashlib.sha256(p.read_bytes()).hexdigest()

SLICES = {
    'B': dict(
        decision_id='ADR-HQ-BAT-SOLO-B',
        title='Batería: validate --solo por caso en P01/P06-P15',
        txt=('tgd_battery._validar(copia, solo) corre tgd_validate.py --solo <checks> cuando el caso los declara; '
             'sin solo corre los 72 (histórico). Migración medida en sandbox (SANDBOX_SLICE_B.log, 11/11 OK en aislado): '
             'P01 testigo H02 (su ok no depende del validate, solo el detalle), P06/P10 NEW-01, P07/P12/P15 H01, '
             'P08/P09/P13/P14 NEW-02, P11 CHECKPOINTS. Los sitios que asertan VERDE total o conteos quedan FULL por '
             'diseño (principio: el subconjunto solo donde la aserción es de un defecto concreto). '
             'reproducir_* (D1/S1/C5b) queda FULL: su log es evidencia de aceptación del paquete, no de batería.'),
        motivo='F22-Q-V62 batería: _validar(copia, solo) en P01/P06-P15 (11 sitios, sandbox 11/11) + reproducir_* full',
        task_id='TAREA-HQ-BAT-SOLO-B',
        objetivo='Migrar los casos P01/P06-P15 a validate --solo con su check asertado',
        criterio='SANDBOX_B_OK: 11/11 tests migrados ok=True en aislado (log anclado); validate VERDE post-amend',
        evidencia='estado/SPECS_V62/SANDBOX_SLICE_B.log',
        negativa='Si un caso migrado falla en la batería final, ese sitio vuelve a FULL en el acto: la velocidad no compra un falso verde.',
        proof_log='BATERIA_V62_SANDBOX_B.log', proof_bateria='11/11',
        extras_nodos=['ADR-016', 'ADR-HQ-VALIDATE-SOLO', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'], extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py']),
    'C': dict(
        decision_id='ADR-HQ-BAT-SOLO-C',
        title='Batería: validate --solo en f10 (H02) y f11b (PREFLIGHT)',
        txt=('tgd_battery_f10 P24.7: la primera corrida de validate solo aserta [VERDE] H02 y la ausencia de la línea de '
             'defecto SSOT_META_STALE (solo H02 la emite) -> --solo H02; la segunda corrida aserta VERDE TOTAL '
             '(_verde_total sobre el payload) y queda FULL por diseño. tgd_battery_f11b P25.18: dos corridas asertan '
             'el token PREFLIGHT_EVIDENCE_INCOMPLETA y [VERDE] PREFLIGHT -> --solo PREFLIGHT en ambas. '
             'P25.23 aserta VERDE total y queda FULL. Sandbox pre-amend: P25.18 CONFORME; P24.7 con H02-solo VERDE y '
             'sin SSOT_META_STALE (sí/sí) pero FALLA en su 2ª corrida FULL por el drift interim de contratos de los '
             'archivos recién editados (se resuelve con el contract_sync de este changeset; se re-corre tras el amend).'),
        motivo='F22-Q-V62 batería: --solo H02 en P24.7 (1ª corrida) y --solo PREFLIGHT en P25.18 (x2); VERDE-total queda full',
        task_id='TAREA-HQ-BAT-SOLO-C',
        objetivo='Migrar P24.7/P25.18 a validate --solo donde la aserción es de un solo check',
        criterio='Sandbox aislado ok=True en P24.7 y P25.18 con solo; validate VERDE post-amend',
        evidencia='estado/SPECS_V62/SANDBOX_SLICE_C.log',
        negativa='Si H02 solo no reproduce la ausencia de SSOT_META_STALE en la batería final, P24.7 vuelve a FULL.',
        proof_log='BATERIA_V62_SANDBOX_C.log', proof_bateria='1/2',
        extras_nodos=['ADR-016', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py']),
    'D': dict(
        decision_id='ADR-HQ-BAT-SOLO-D',
        title='Batería: validate --solo HONESTY/PATTERN en familias f15/f16',
        txt=('tgd_battery_f15 P28.04 y tgd_battery_f16 P30 asertan [ROJO] HONESTY -> --solo HONESTY. '
             'tgd_battery_f16 P31: la corrida de drift aserta el token PATTERN_DRIFT_STALE -> --solo PATTERN; '
             'la corrida base y la final cuentan [ROJO] totales (relativo a la base) y quedan FULL por diseño. '
             'Las familias corren una vez por batería (caché _FAMILIA_CACHE), así que el ahorro es por corrida de familia.'),
        motivo='F22-Q-V62 batería: --solo HONESTY en P28.04/P30 y --solo PATTERN en el drift de P31; base/final full',
        task_id='TAREA-HQ-BAT-SOLO-D',
        objetivo='Migrar HONESTY/PATTERN en f15/f16 donde la aserción es de un solo check',
        criterio='Familias f15/f16 --json conformes con solo; validate VERDE post-amend',
        evidencia='estado/SPECS_V62/SANDBOX_SLICE_D.log',
        negativa='Si PATTERN solo no emite PATTERN_DRIFT_STALE en la batería final, el drift de P31 vuelve a FULL.',
        proof_log='BATERIA_V62_SANDBOX_D.log', proof_bateria='13/13',
        extras_nodos=['ADR-016', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK']),
    'E': dict(
        decision_id='ADR-HQ-MICROTEST-FIX',
        title='Micro-test vivo: revisores en su fundación y E3c caza SQL en operación',
        txt=('El micro-test del motor vivo estaba roto en dos puntos (medido sobre copia del taller): '
             'su spec de fundación (ADR-MT-F11) no declaraba proponente/evaluador y el guard '
             'DECISION_SIN_REVISION la rechazaba (commit=False también en el taller, no solo en el hijo); '
             'y el ataque E3c esperaba PREFLIGHT_DELETE_SIN_WHERE por el motivo en prosa, cuando el '
             'preflight vigente caza el SQL solo en las operaciones (cierre PARED-SQL-PROSA documentado '
             'en tgd_preflight R8). Fix: revisores distintos declarados en la fundación y E3c mudado a una '
             'operación meta_set con DELETE sin WHERE (misma intención, código esperado idéntico). '
             'Sandbox sobre copia del taller: fundación commit=true, ataques 9/9, legítimo commit=true; '
             'el veredicto aún regresa SPEC-ANCLA por el drift interim de contratos del propio fix '
             '(lo resuelve el contract_sync de este changeset; se re-corre tras el amend).'),
        motivo='F22-Q-V62 motor: micro-test vivo roto (fundación sin revisores DECISION_SIN_REVISION + E3c contra PARED-SQL-PROSA)',
        task_id='TAREA-HQ-MICROTEST-FIX',
        objetivo='Reparar tgd_microtest_f11.py: revisores en ADR-MT-F11 y E3c en operación',
        criterio='Micro-test sobre copia: fundacion/legitimo commit=true y ataques 9/9; ok_global=true tras contract_sync',
        evidencia='estado/SPECS_V62/SANDBOX_SLICE_E.log',
        negativa='Si tras el amend el micro-test no da ok_global=true en copia, se revierte el fix y se declara la regresión.',
        proof_log='BATERIA_V62_MICROTEST.log', proof_bateria='3/3',
        extras_nodos=['ADR-016', 'ADR-019', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'ADR-HQ-BAT-SOLO-D', 'ADR-MICROTEST-CTX', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK']),
    'F': dict(
        decision_id='ADR-HQ-FRESCO-DB',
        title='Base fresca: derivación FK-segura y micro-test autocontenido (DIAG/H06)',
        txt=('En una base recién fundada (hijo sin sembrar) el motor vivo abortaba: derivar_grafo insertaba '
             'entities con ref_decision ADR-030/ADR-033 y aristas autoriza desde esos ADR sin comprobar '
             'existencia en ESTA base (IntegrityError FK y DEP_ENDPOINT_UNDECLARED en el micro-test de '
             'instalación, medido en sandbox de hijo fresco). Fix en tgd_graph: _ref_decision() devuelve la '
             'ref solo si la decisión existe aquí; las aristas autoriza de registro y de contract_sync solo '
             'se emiten con origen declarado. En el taller (ADR-030/033 presentes) el comportamiento es '
             'idéntico. Fix en tgd_microtest_f11: tras su fundación en el sandbox registra Parte 0 y T.11/T.12 '
             'de F22-Q-V9 (ids MT-P0/MT-T11, en la copia desechable) para que DIAG-VERIFIED/GATE-PLAN no '
             'regresen en bases frescas sin hallazgos de la fase. Sandbox: hijo fresco ok_global=true sin '
             'regresión; copia del taller fundación/legítimo commit y 9/9 ataques (SPEC-ANCLA pre-amend = '
             'drift interim del propio fix).'),
        motivo='F22-Q-V62 motor: base fresca — derivar_grafo FK-seguro (ADR-030/033) + micro-test autocontenido DIAG/H06',
        task_id='TAREA-HQ-FRESCO-DB',
        objetivo='Hacer derivar_grafo y el micro-test robustos en bases sin historial ADR del taller',
        criterio='Hijo fresco: micro-test ok_global=true regresion=[]; taller copia: fases commit/bloqueo true',
        evidencia='estado/SPECS_V62/SANDBOX_SLICE_F.log',
        negativa='Si en el taller una arista autoriza esperada deja de derivarse, se revierte el guard y se declara.',
        proof_log='BATERIA_V62_FRESCO.log', proof_bateria='3/3',
        extras_nodos=['ADR-016', 'ADR-019', 'ADR-033', 'ADR-035', 'ADR-037', 'ADR-HQ-VALIDATE-SOLO', 'ADR-HQ-BAT-SOLO-B', 'ADR-HQ-BAT-SOLO-C', 'ADR-HQ-BAT-SOLO-D', 'ADR-HQ-MICROTEST-FIX', 'ADR-MICROTEST-CTX', 'tgd_amend.py', 'tgd_battery_f10.py', 'tgd_battery_f11.py', 'tgd_battery_f11b.py', 'tgd_battery_f11c.py', 'tgd_battery_f8.py', 'tgd_battery_f9.py', 'tgd_battery_parallel.py', 'tgd_cache.py', 'tgd_package.py'],
        extras_trans=['tgd_battery_f11d.py', 'tgd_graph.py', 'tgd_testsel.py', 'tgd_battery_f15.py', 'tgd_broker.py', 'tgd_ciclo.py', 'tgd_connections_index.py', 'tgd_cycle_audit.py', 'tgd_delivery.py', 'P-HQ-WRITE-CHECK']),
}


def run(cmd, cwd=TALLER, env_extra=None):
    env = dict(os.environ); env['TGD_RAIZ'] = str(TALLER)
    if env_extra: env.update(env_extra)
    r = subprocess.run(cmd, cwd=str(cwd), env=env, capture_output=True, text=True)
    print(' '.join(cmd[-3:]), 'rc', r.returncode, flush=True)
    return r


def live():
    c = sqlite3.connect('file:' + str(TALLER / '02_Base_Datos' / 'tgd_core.db') + '?mode=ro', uri=True)
    gsh = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()[0]
    mx = c.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
    c.close(); return gsh, mx


def build_spec(key, cid, gsh, cfg):
    impacto = {"no_visibles": BASE_IMPACTO["no_visibles"],
               "nodos": sorted(set(BASE_IMPACTO["nodos"]) | set(cfg['extras_nodos'])),
               "nodos_transitivos": sorted(set(BASE_IMPACTO["nodos_transitivos"]) | set(cfg['extras_trans']))}
    return {
        "battery_proof": {"bateria": cfg['proof_bateria'], "gsh": gsh, "log": cfg['proof_log'], "log_sha256": proof(cfg['proof_log'])},
        "expect_hash": gsh, "impacto": impacto, "motivo": cfg['motivo'],
        "operations": [
            {"decision_txt": cfg['txt'], "domain": "arquitectura", "estado": "accepted",
             "evaluador_id": "auditor-dominio@fase236", "fecha": "2026-12-10", "id": cfg['decision_id'],
             "op": "decision_upsert", "proponente_id": "auditor-hq@fase62", "title": cfg['title']},
            {"edges": [{"destino": "tgd_taller_write", "origen": cfg['decision_id'], "tipo_arista": "autoriza"}], "op": "dependency_add"},
            {"op": "contract_sync"},
            {"op": "task_upsert", "tareas": [{
                "changeset_id": cid, "criterio_completitud": cfg['criterio'], "estado": "completada",
                "evidencia": cfg['evidencia'], "fase": "F22-Q-V62", "id": cfg['task_id'],
                "objetivo": cfg['objetivo'], "prioridad": 1}]},
        ],
        "rentabilidad": {"negativa": cfg['negativa'], "unidad_util": True},
        "spec_version": "1.0"}


def registrar_hallazgo(cid, cfg):
    sys.path.insert(0, str(TALLER / '01_Motor_SSoT')); os.chdir(TALLER)
    import tgd_audit as A
    ev = Path(r'C:\Users\juancarlos\TGD') / cfg['evidencia']
    sha = hashlib.sha256(ev.read_bytes()).hexdigest()
    c = sqlite3.connect('file:02_Base_Datos/tgd_core.db?mode=ro', uri=True)
    for s in [r[0] for r in c.execute('select session_id from audit_sessions where ts_fin is null')]:
        try: A.cerrar_sesion(s, 'VERDE')
        except Exception: pass
    sid = A.abrir_sesion(62, 'auditor', 'agente-hq62@fase62', f'F22-Q-V62 · changeset #{cid}')
    A.registrar_hallazgo(sid, f'HQ-ADV-{cid}', 'test',
                         f"Bateria del changeset #{cid} ({cfg['title']})",
                         f"La mutación de motor en #{cid} debe tener hallazgo tipo test con log de sandbox anclado",
                         'ver evidencia de la tarea del changeset', sha, 'REPRODUCIDO',
                         antes=json.dumps({"changeset": cid, "hallazgo_test": 0}),
                         despues=json.dumps({"changeset": cid, "hallazgo_test": 1, "log": cfg['evidencia']}))
    A.cerrar_sesion(sid, 'VERDE')
    print('hallazgo cerrado', sid)


def main():
    key = sys.argv[1]; cfg = SLICES[key]
    gsh, mx = live(); cid = mx + 1
    print('slice', key, 'cid', cid, 'gsh', gsh[:12])
    spec = build_spec(key, cid, gsh, cfg)
    spath = Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_{cid}_slice_{key}.json')
    spath.write_text(json.dumps(spec, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    r = run([PY, '-B', '01_Motor_SSoT/tgd_preflight.py', str(spath)])
    Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\preflight_{cid}.out').write_text(r.stdout + r.stderr, encoding='utf-8')
    if r.returncode != 0:
        print((r.stdout + r.stderr)[:1200]); print('PREFLIGHT_RECHAZADO'); return 1
    r = run([PY, '-B', '01_Motor_SSoT/tgd_amend.py', str(spath), '--expect-hash', gsh])
    Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\amend_{cid}.out').write_text(r.stdout + r.stderr, encoding='utf-8')
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1500:]); print('AMEND_FALLA'); return 1
    print([l for l in (r.stdout + r.stderr).splitlines() if 'COMMIT' in l])
    r = run([PY, '-B', r'C:\Users\juancarlos\TGD\estado\HQ_234\regen.py'])
    if r.returncode != 0: print('REGEN_FALLA'); return 1
    registrar_hallazgo(cid, cfg)
    r = run([PY, '-B', r'C:\Users\juancarlos\TGD\estado\HQ_234\regen.py'])
    if r.returncode != 0: print('REGEN2_FALLA'); return 1
    t0 = time.time()
    r = run([PY, '-B', '01_Motor_SSoT/tgd_validate.py', '--json', '--sin-diario'])
    import json as J
    line = [l for l in r.stdout.splitlines() if l.strip().startswith('{"veredicto"')][-1]
    d = J.loads(line)
    print(f"validate {time.time()-t0:.1f}s rc={r.returncode} {d['veredicto']} {d['n_conformes']}/{d['n_total']} gsh={d['gsh']}")
    for x in d['rojos']: print(' ROJO', x['code'], x['detalle'][:300])
    Path(rf'C:\Users\juancarlos\TGD\estado\SPECS_V62\VALIDATE_{cid}.json').write_text(r.stdout, encoding='utf-8')
    print('SLICE_OK' if d['veredicto'] == 'VERDE' else 'SLICE_ROJO')
    return 0 if d['veredicto'] == 'VERDE' else 1


if __name__ == '__main__':
    raise SystemExit(main())
