# -*- coding: utf-8 -*-
"""Diagnóstico NEW-02: comparar la firma REAL (tgd_manifest.hash_evidencia_estable)
y la del verificador (tgd_checks_v2._hash_evidencia_estable) contra el manifiesto."""
import json, os, sys, time
from pathlib import Path

T = Path(r"C:\Users\juancarlos\TGD\taller")
os.chdir(T)
sys.path.insert(0, str(T / "01_Motor_SSoT"))
import tgd_common as C
import tgd_manifest as M
import tgd_checks_v2 as V

man = json.loads((T / "02_Base_Datos" / "STATE_MANIFEST.json").read_text(encoding="utf-8"))
firmado = man["anclajes"]["evidencia"]["archivos"]
a = M.hash_evidencia_estable()
b = V._hash_evidencia_estable()
res = {
    "n_firmado": len(firmado), "n_manifest_impl": len(a), "n_verificador": len(b),
    "firmado_vs_manifest_impl": firmado == a,
    "firmado_vs_verificador": firmado == b,
    "dif_manifest_impl": sorted(set(a) ^ set(firmado))[:5],
    "dif_verificador_agrega": sorted(set(b) - set(firmado))[:5],
    "dif_verificador_quita": sorted(set(firmado) - set(b))[:5],
    "modificados_verificador": sorted(k for k in set(b) & set(firmado) if b[k] != firmado[k])[:5],
    "mtime_manifest": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(T / "02_Base_Datos" / "STATE_MANIFEST.json"))),
    "mtime_ob_run1": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(T / "04_Evidencia_Correcciones" / "OB_RUN1.log"))),
    "mtime_ob_run2": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(T / "04_Evidencia_Correcciones" / "OB_RUN2.log"))),
    "mtime_battery_ob": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(T / "04_Evidencia_Correcciones" / "BATTERY_OB.log"))),
    "en_firmado_ob1": "OB_RUN1.log" in firmado, "en_firmado_ob2": "OB_RUN2.log" in firmado,
    "en_firmado_battery_ob": "BATTERY_OB.log" in firmado,
    "hash_ob1_igual": firmado.get("OB_RUN1.log") == b.get("OB_RUN1.log"),
    "hash_ob2_igual": firmado.get("OB_RUN2.log") == b.get("OB_RUN2.log"),
}
print(json.dumps(res, ensure_ascii=False, indent=1))
(Path(r"C:\Users\juancarlos\TGD\estado") / "CTX_NEW02.json").write_text(
    json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
