import json, hashlib, subprocess, sys, time
from pathlib import Path
TGD = Path(r"C:\Users\juancarlos\TGD"); TALLER = TGD / "taller"
PY = r"C:\Python315\python.exe"
sys.path.insert(0, r"C:\Users\juancarlos\TGD\estado\SPECS_V62")
import govern_slice as G
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
gsh, mx = G.live(); cid = mx + 1
base = json.loads(Path(r"C:\Users\juancarlos\TGD\estado\SPECS_V62\spec_2106_battery97.json").read_text(encoding="utf-8"))["impacto"]
VIEJA = {"domain": 'arquitectura', "title": 'Molde re-sincronizado tras registro/dataset visible (hijo fresco 72/72, sin encender hijos)', "fecha": '2026-12-11', "decision_txt": 'El nucleo de taller/instalador se re-sincroniza con el motor vivo tras deps/atlas/arbiter (#2148 tgd_deps, #2150 OBS-2 truncado, #2151-2154 revalidacion PATTERN, #2155 Atlas) (incluye lo de BATOPT #2138-#2146 y #2141 hardcopy+guardian, #2142 deriva, #2144 casos P37/P38, #2145 P38 sin-diario, #2146 frontend): los 93 modulos vivos + los 4 de genesis con sus parches de la genesis v2 intactos + frontend vivo (77 archivos). Medido ANTES de gobernar en staging temporal (estado/MOLDE_BATOPT11_REAL, nunca el hijo real): instalacion fresca rc=0, micro-test 9/9, refuerzos R1-R8 VERDE y validate del hijo fresco 72/72 VERDE (dominio NO_APLICA declarado por perfil, exigible con PERFIL_EXIGIR_DOMINIO=1). Asi todo proyecto hijo nuevo nace con el motor actual y puede trabajar su propio dominio (p. ej. Rust) sin sembrar el del taller. Hijos existentes sin cambios: no heredan solos. El hijo real NO fue arrancado (orden expresa).', "nota_enmienda": 'None', "supersedes": 'None', "proponente_id": 'auditor-hq@fase62', "evaluador_id": 'auditor-dominio@fase236'}
impacto = {"no_visibles": base["no_visibles"],
  "nodos": sorted(set(base["nodos"]) | {"ADR-HQ-MOLDE-SYNC-BATOPT10", "ADR-HQ-MOLDE-SYNC-BATOPT9", "ADR-HQ-ATOMICIDAD", "ADR-HQ-SESION-FLUJO", "ADR-HQ-AUDIT-ACCIONABLE", "ADR-HQ-DATASET-EJEMPLOS", "ADR-HQ-DATASET-VISIBLE", "ADR-HQ-REGISTRO-DATASET", "tgd_battery_f11d.py", "tgd_proceso.py"}),
  "nodos_transitivos": sorted(set(base["nodos_transitivos"]) | {"tgd_battery_f11d.py", "tgd_proceso.py"})}
