import json, hashlib, sqlite3
from pathlib import Path

TGD = Path(r'C:\Users\juancarlos\TGD')
c = sqlite3.connect(f'file:{TGD}/taller/02_Base_Datos/tgd_core.db?mode=ro', uri=True)
GSH = c.execute("SELECT state_hash_after FROM changesets WHERE estado='aplicado' ORDER BY id DESC LIMIT 1").fetchone()[0]
MAXID = c.execute("SELECT MAX(id) FROM changesets").fetchone()[0]
LOG = TGD / 'taller' / '04_Evidencia_Correcciones' / 'BATERIA_V62_FINAL8.log'
BAT_SHA = hashlib.sha256(LOG.read_bytes()).hexdigest()
CS = [r[0] for r in c.execute("SELECT id FROM changesets WHERE estado='aplicado' AND id>=2091 ORDER BY id")]
print('GSH', GSH, 'max', MAXID, 'bat_sha', BAT_SHA[:12])

gate = {"n": 72, "declaracion": 0, "pura": 0, "estructural": 0, "cumplimiento": 72,
        "gsh": GSH, "fuente": f"validate final tras mejoras V62 + molde genesis2 (#{CS[0]}-#{CS[-1]}; #2094 abortado registrado)",
        "detalle": "estado/SPECS_V62/V62_FINAL_validate_0.json", "conversiones": [], "pendientes": []}
(TGD / 'estado' / f'GATE_CHECKS_{MAXID}.json').write_text(json.dumps(gate, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print('GATE_CHECKS ok')

p = TGD / 'estado' / 'PACKAGE_FINAL.out'
lines = p.read_text(encoding='utf-8-sig').splitlines()
out = []
for l in lines:
    if l.startswith('GSH_CERTIFICADO:'):
        out.append('GSH_CERTIFICADO: ' + GSH)
    elif l.startswith('BATERIA:'):
        out.append(f'BATERIA: 97/97 conformes RE-EJECUTADA tras mejoras V62 (#2091 extraer-tree, #2092/#2097 familias en paralelo, #2093 workers=nucleos, #2095/#2101 perfil agnostico, #2096 genesis v2, #2098 hash-pyc, #2099 check54-tree, #2102 molde sync, #2103/#2104 flow) (tgd_package.py --solo-pruebas --workers 8; log BATERIA_V62_FINAL8.log sha256 {BAT_SHA}; GSH {GSH})')
    else:
        out.append(l)
p.write_text('\n'.join(out) + '\n', encoding='utf-8')
print('PACKAGE_FINAL ok')

h = TGD / 'estado' / 'HANDOFF_234.json'
x = json.loads(h.read_text(encoding='utf-8'))
x['gsh'] = GSH
x['nota'] = ('Handoff V62 final · bateria por subconjunto (#2080-2083) + micro-test vivo reparado (#2084) + derivar FK-seguro (#2085, arbiter #2086-2089) '
             '+ molde vivo (#2090) + mejoras sin perder amplitud (#2091 extraer-tree, #2092/#2097 familias en paralelo (solape con pool descartado por timeout medido), #2093 workers=nucleos, #2098 hash-pyc, #2099 check54-tree (+#2100 deriva OBS-2)) '
             '+ checks de perfil (#2095/#2101: dominio NO_APLICA agnostico con opt-in PERFIL_EXIGIR_DOMINIO; #2094 abortado por techo, registrado) + genesis v2 (#2096) + molde sincronizado (#2102: hijo fresco 72/72 VERDE, DEUDA-MOLDE-VIVO-72 cerrada) + vista Flujo en llano (#2103/#2104/#2105 flow llano y baseline canonica). '
             'Bateria 97/97 re-ejecutada; validate 72/72; faro/build al cierre.')
x['bateria_v62_final'] = f"97/97 RE-EJECUTADA post-mejoras (BATERIA_V62_FINAL8.log sha256 {BAT_SHA})"
x['correccion_v62_mejoras'] = {
    "changesets": CS + [2094],
    "resumen": "Mejoras probadas sin degradar amplitud: extraer_contrato reusa arbol (89/90 huellas identicas), familias f15/f16 en paralelo entre si antes del pool (solape con pool descartado por timeout medido en corrida final), workers por defecto = nucleos. Pycache en snapshot: timestamp descartado por rancio medido; hash-pyc (PEP552) implementado #2098. Deudas hijo: estructurales resueltas en genesis v2 (#2096); AGENTS-NUCLEO/HIJO-VERIFIED adaptados por perfil (#2095); dominio A01/A03/CAP-01/CAP-05 queda en cada hijo (sin plantillas). Hijo fresco 72/72 VERDE medido tras sync (#2102) y deuda cerrada; hijo en vivo NO arrancado (pendiente de autorizacion y eleccion). Vista Flujo reorientada al usuario no tecnico (#2103/#2104: etapas por defecto, strip con artefacto vencido declarado, rechazos traducidos).",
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

cand = TGD / 'estado' / 'HQ_234' / 'CANDIDATOS_ALGORITMO.md'
cand.write_text(cand.read_text(encoding='utf-8') + f"""

## Cierre mejoras + deudas (2026-12-10, tras el lote V62)

- #2091 extraer-tree (1,36→0,92 s, huellas 89/90), #2092 familias solapadas (sandbox 5/5, 208 s),
  #2093 workers=núcleos (A/B 238→225 s sin regresión). Pycache de snapshot: descartado por medido (0,37 s/validate).
- #2095 checks de perfil agnóstico (AGENTS-NUCLEO NO_APLICA declarado con SEMILLA+MANUAL; HIJO-VERIFIED
  verifica la raíz real del hijo) — en el taller sin cambio de exigencia; excepción de techo para
  tgd_checks_v2.py declarada. #2094 abortó por ese techo y quedó registrado como abortado.
- #2096 molde génesis v2: manifiesto publicado de verdad, entrega ZIP en el padre (OBS-1), dataset
  reconciliado con reset de secuencia, vistas/manifiesto finales, ADAPTER_MIGRADOS en fundación.
  Hijo fresco **68/72**: solo quedan A01/A03/CAP-01/CAP-05 (dominio propio, sin plantillas).
- Batería final RE-EJECUTADA post-mejoras: 97/97 (log `BATERIA_V62_FINAL8.log`, sha `{BAT_SHA}`).
  GSH `{GSH}`.
""", encoding='utf-8')
print('CANDIDATOS ok')
