import json, hashlib
from pathlib import Path

TGD = Path(r'C:\Users\juancarlos\TGD')
GSH = '67349a3dac12c9c6e37a0ab40757b4119c95b57afb8999e6b9625a58dbac740e'
BAT_SHA = 'cecde06e8db5710fdcd3fb1ddd498bf9be4c9e764686739b2b5753faa19590ae'
CS = [2080, 2081, 2082, 2083, 2084, 2085, 2086, 2087, 2088, 2089, 2090]

gate = {"n": 72, "declaracion": 0, "pura": 0, "estructural": 0, "cumplimiento": 72,
        "gsh": GSH, "fuente": "validate final tras lote V62 bateria+molde (#2080-2090)",
        "detalle": "estado/SPECS_V62/V62_FINAL_validate_0.json", "conversiones": [], "pendientes": []}
(TGD / 'estado' / 'GATE_CHECKS_2090.json').write_text(json.dumps(gate, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print('GATE_CHECKS_2090 ok')

p = TGD / 'estado' / 'PACKAGE_FINAL.out'
lines = p.read_text(encoding='utf-8-sig').splitlines()
out = []
for l in lines:
    if l.startswith('GSH_CERTIFICADO:'):
        out.append('GSH_CERTIFICADO: ' + GSH)
    elif l.startswith('BATERIA:'):
        out.append(f'BATERIA: 97/97 conformes RE-EJECUTADA tras lote V62 (#2080 validate --solo, #2081-2083 bateria migrada por caso, #2084 micro-test reparado, #2085 derivar FK-seguro + micro-test autocontenido, #2086-2089 arbiter, #2090 molde vivo) (tgd_package.py --solo-pruebas --workers 8; pared 903.8s; suma por test 5412.6s vs 7826.3s pre-solo; log BATERIA_V62_FINAL2.log sha256 {BAT_SHA}; GSH {GSH})')
    else:
        out.append(l)
p.write_text('\n'.join(out) + '\n', encoding='utf-8')
print('PACKAGE_FINAL ok')

h = TGD / 'estado' / 'HANDOFF_234.json'
x = json.loads(h.read_text(encoding='utf-8'))
x['gsh'] = GSH
x['nota'] = ('Handoff V62 · bateria por subconjunto (--solo gobernado #2080-2083: pared ~22min->15.1min, suma 7826->5413s, '
             '97/97 re-ejecutada x2) + micro-test vivo reparado (#2084) + derivar FK-seguro en bases frescas (#2085, arbiter #2086-2089) '
             '+ molde del instalador refrescado al motor vivo (#2090, hijo fresco 61/72, deuda DEUDA-MOLDE-VIVO-72). '
             'GSH 67349a3d; validate 72/72 ~10.7s; faro y build al cierre en estado/SPECS_V62 + HQ_234/regresiones.')
x['bateria_v62'] = f"97/97 RE-EJECUTADA post-lote V62 (BATERIA_V62_FINAL2.log sha256 {BAT_SHA}; pared 903.8s; suma 5412.6s, mediana 44.0s, >120s: 8)"
x['correccion_v62'] = {
    "changesets": CS,
    "resumen": "Bateria migrada a validate --solo por caso (default 72 intacto); micro-test vivo reparado (revisores + E3c en operacion); derivar_grafo FK-seguro en bases frescas; molde instalador refrescado con genesis adaptada (hijo 61/72, deuda DEUDA-MOLVE-VIVO-72).",
    "molde": "Instalacion fresca medida desde staging: rc=0, pared negativa cazada + positiva aplicada, refuerzos R1-R8 VERDE, microtest 9/9. Hijos existentes sin cambios.",
    "nota": "Bloque siguiente original conservado; se anade esta correccion, no se reescribe el historial.",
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

c = TGD / 'estado' / 'HQ_234' / 'CANDIDATOS_ALGORITMO.md'
txt = c.read_text(encoding='utf-8')
txt += f"""

## Lote V62 · batería por subconjunto + molde vivo (2026-12-10)

- #2080 `tgd_validate.py --solo` (default 72 intacto; excepción de techo 60000 declarada). #2081–#2083 migración
  de la batería por caso (P01/P06–P15, P24.7-H02, P25.18-PREFLIGHT, familias HONESTY/PATTERN); los sitios que
  asertan VERDE total quedan FULL por diseño. #2084 micro-test vivo reparado (revisores ADR-MT-F11 + E3c en
  operación PARED-SQL-PROSA). #2085 derivar_grafo FK-seguro + micro-test autocontenido (Parte 0/T.11 en bases
  frescas); #2086–#2089 árbitro por formas stale. #2090 molde del instalador refrescado al motor vivo
  (hijo fresco 61/72; deuda DEUDA-MOLDE-VIVO-72; instalación fail-closed verificada en staging).
- Batería completa RE-EJECUTADA dos veces tras la migración (97/97): pared 1021 s y **903,8 s** final
  (log `BATERIA_V62_FINAL2.log`, sha `{BAT_SHA}`); suma por test 7826→5413 s (−31 %), mediana 66→44 s,
  tests >120 s: 23→8. La pared anterior (~22 min) era derivada por timestamps; declarar el rango, no un número único.
- Validate final ×2: VERDE 72/72 (~10,7 s), GSH `{GSH}`. Detalle del diagnóstico en `estado/HQ_234/BATERIA_DIAG_2.md`.
"""
c.write_text(txt, encoding='utf-8')
print('CANDIDATOS ok')
