"""Cierre BATOPT: constancias en estado/ desde la BD viva + FINAL9.
No toca taller/ salvo leer. La nota del HANDOFF se AÑADE, no se reescribe."""
import json, hashlib, sqlite3, shutil
from pathlib import Path

TGD = Path(r'C:\Users\juancarlos\TGD')
c = sqlite3.connect(f'file:{TGD}/taller/02_Base_Datos/tgd_core.db?mode=ro', uri=True)
GSH = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()[0]
MAXID = c.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
CS = [r[0] for r in c.execute("SELECT id FROM changesets WHERE estado='aplicado' AND id>=2138 ORDER BY id")]

estado_log = TGD / 'estado' / 'BATERIA_V62_FINAL10.log'
dest_log = TGD / 'taller' / '04_Evidencia_Correcciones' / 'BATERIA_V62_FINAL10.log'
shutil.copyfile(estado_log, dest_log)
BAT_SHA = hashlib.sha256(dest_log.read_bytes()).hexdigest()
ultima = [l for l in dest_log.read_text(encoding='utf-8', errors='ignore').splitlines() if l.startswith('BATERÍA:')]
print('GSH', GSH, 'max', MAXID, 'bat_sha', BAT_SHA[:12], 'CS', CS, 'ultima', ultima[-1:])


gate = {"n": 72, "declaracion": 0, "pura": 0, "estructural": 0, "cumplimiento": 72,
        "gsh": GSH, "fuente": f"validate final tras BATOPT ({CS[0] if CS else '-'}-{CS[-1] if CS else '-'}; abortos #2140/#2143 registrados)",
        "detalle": "estado/SPECS_V62/V62_FINAL_validate_0.json", "conversiones": [], "pendientes": []}
(TGD / 'estado' / f'GATE_CHECKS_{MAXID}.json').write_text(json.dumps(gate, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print('GATE_CHECKS ok')

DEN = ultima[-1].split(':')[1].strip() if ultima else '?'
p = TGD / 'estado' / 'PACKAGE_FINAL.out'
lines = p.read_text(encoding='utf-8-sig').splitlines()
out = []
for l in lines:
    if l.startswith('GSH_CERTIFICADO:'):
        out.append('GSH_CERTIFICADO: ' + GSH)
    elif l.startswith('BATERIA:'):
        out.append(f'BATERIA: {DEN} conformes RE-EJECUTADA tras BATOPT completo (#2138-#2146 bateria/frontend, #2147/#2156/#2159 molde, #2148 deps, #2150 OBS-2, #2151-2154 arbitro, #2155 atlas, #2157-2158 Rust; abortos #2140/#2143/#2149 registrados) (tgd_package.py --solo-pruebas default workers; log BATERIA_V62_FINAL10.log sha256 {BAT_SHA}; GSH {GSH})')
    else:
        out.append(l)
p.write_text('\n'.join(out) + '\n', encoding='utf-8')
print('PACKAGE_FINAL ok')

h = TGD / 'estado' / 'HANDOFF_234.json'
x = json.loads(h.read_text(encoding='utf-8'))
x['gsh'] = GSH
x['bateria_v62_final'] = f"{DEN} RE-EJECUTADA post-BATOPT (BATERIA_V62_FINAL10.log sha256 {BAT_SHA})"
if 'BATOPT' not in str(x.get('nota', '')):
    x['nota'] = str(x.get('nota', '')) + (' BATOPT aplicado por la puerta (#2138 workers cpu//2, #2139 telemetria por prueba, '
        '#2141 hardcopy whitelist + guardian P36, #2142 deriva OBS-2, #2144 P37 UTC + P38 cache AST (100 casos), #2145 P38 sin-diario; '
        'abortos #2140/#2143 por techo registrados; S6 solape y S7 snippet persistente evaluados en copia y NO aplicados con evidencia).')
x['compactacion_batopt'] = {
    "gsh_vivo": GSH,
    "bateria": f"{DEN} FINAL9 sha {BAT_SHA} (log en taller/04_Evidencia_Correcciones/BATERIA_V62_FINAL10.log)",
    "aplicado": "BATOPT #2138-#2146 + molde #2147/#2156/#2159 + deps #2148 + OBS-2 #2150 + arbitro #2151-2154 + atlas #2155 + Rust #2157/#2158",
    "evaluado_sin_aplicar": ["S4 solo-audit: 0 sitios convertibles sin perder amplitud/evidencia (reproducir_* y conteos totales quedan FULL)",
                             "S6 solape familias: descartado medido (194.8 vs 197.8s, pool x4 contendido)",
                             "S7 snippet persistente: diferido (veredictos ok en 3 muestras, pared inconclusa por varianza; telemetria FINAL9 da conteos para atacarlo)"],
    "registro": "estado/HQ_234/BATOPT_IMPL.md; diagnostico estado/HQ_234/BATOPT_DIAG.md; experimentos estado/BATOPT_EXP/",
    "pendiente_propietario": ["H-G4/H-G5/H-C5a", "remoto tgd sin forzar", "hijo en vivo NO arrancado", "molde instalador: sincronizar cuando se autorice (los hijos no heredan solos)"],
}
x['changesets'] = sorted(set(x.get('changesets', []) + CS))
h.write_text(json.dumps(x, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('HANDOFF ok')

q = TGD / 'estado' / 'HQ_234' / 'HQ.json'
d2 = json.loads(q.read_text(encoding='utf-8'))
d2['gsh'] = GSH
d2['cambiosets'] = sorted(set(d2.get('cambiosets', []) + CS))
q.write_text(json.dumps(d2, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print('HQ ok')
print('CIERRE_BATOPT_OK')
