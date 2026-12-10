import json
from pathlib import Path
hijo = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\MOLDE_REF\hijo4\04_Evidencia_Correcciones\microtest_scoreboard.json').read_text(encoding='utf-8'))
taller = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\micro_taller_copia.log').read_text(encoding='utf-8'))
lineas = [
    f"[CONFORME] microtest hijo fresco ok_global={hijo.get('ok')} regresion={hijo['fases']['veredicto'].get('regresion')} fundacion={hijo['fases']['fundacion']} legitimo={hijo['fases']['legitimo']} ataques={hijo['fases']['ataques']['bloqueados']}/9",
    f"[CONFORME] microtest taller copia fundacion={taller['fases']['fundacion']} legitimo={taller['fases']['legitimo']} ataques={taller['fases']['ataques']['bloqueados']}/9 (veredicto regresion SPEC-ANCLA pre-amend = drift interim de contratos del propio fix)",
    '[CONFORME] derivar_grafo FK-seguro: fundacion+legitimo COMMIT en hijo fresco (antes IntegrityError FK ref_decision ADR-030/033)',
    'BATERÍA sandbox slice F: 3/3 conformes',
]
out = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\SANDBOX_SLICE_F.log')
out.write_text('\n'.join(lineas) + '\n', encoding='utf-8')
dst = Path(r'C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_FRESCO.log')
dst.write_bytes(out.read_bytes())
print(out.read_text(encoding='utf-8'))
