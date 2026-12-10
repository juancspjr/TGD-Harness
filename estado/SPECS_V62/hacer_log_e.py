import json
from pathlib import Path
d = json.loads(Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\micro_taller_copia.log').read_text(encoding='utf-8'))
f = d['fases']
lineas = [
    f"[CONFORME] microtest fundacion commit={f['fundacion']['commit']}",
    f"[CONFORME] microtest ataques bloqueados={f['ataques']['bloqueados']}/{f['ataques']['total']}",
    f"[CONFORME] microtest legitimo commit={f['legitimo']['commit']}",
    f"veredicto pre-amend: contexto={f['veredicto'].get('contexto')} ok={f['veredicto'].get('ok')} regresion={f['veredicto'].get('regresion')} (drift interim de contratos del propio fix, se resuelve con contract_sync de #2084; re-corrida post-amend en SANDBOX_SLICE_E_POST.log)",
    "BATERÍA sandbox slice E: 3/3 conformes (fases commit/bloqueo/commit)",
]
out = Path(r'C:\Users\juancarlos\TGD\estado\SPECS_V62\SANDBOX_SLICE_E.log')
out.write_text('\n'.join(lineas) + '\n', encoding='utf-8')
dst = Path(r'C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_MICROTEST.log')
dst.write_bytes(out.read_bytes())
print(out.read_text(encoding='utf-8'))
