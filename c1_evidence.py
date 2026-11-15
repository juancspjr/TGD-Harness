# -*- coding: utf-8 -*-
"""C1 · recoleccion de evidencia por comando (safe): outputs + sha256. NO toca el core."""
import subprocess, hashlib, json
from pathlib import Path

R = Path(r"C:\Users\juancarlos\TGD")
T = R / "taller"
P = R / "sandbox" / "C0_probe"
OUT = R / "estado" / "C1_EVIDENCIA"
OUT.mkdir(parents=True, exist_ok=True)

# (slug, cwd, args)
CASOS = [
 ("contract_verificar", T, ["01_Motor_SSoT/tgd_contract_scan.py", "--verificar"]),
 ("unificar_verificar", T, ["06_Herramientas_Auditor/tgd_unificar_vistas.py", "--verificar"]),
 ("agents_card_stale", T, ["06_Herramientas_Auditor/tgd_agents_card.py", "--check", "stale"]),
 ("trigger_estado", T, ["06_Herramientas_Auditor/tgd_trigger_engine.py", "--estado"]),
 ("view_progreso", T, ["06_Herramientas_Auditor/tgd_view_progreso.py"]),
 ("router_json", T, ["06_Herramientas_Auditor/tgd_router_intencion.py", "cambiar el motor", "--json"]),
 ("pattern_arbiter_help", T, ["01_Motor_SSoT/tgd_pattern_arbiter.py", "--help"]),
 ("domain_runner_help", T, ["06_Herramientas_Auditor/tgd_domain_runner.py", "--help"]),
 ("orchestrator_help", T, ["01_Motor_SSoT/tgd_orchestrator.py", "--help"]),
 ("jev_api_help", T, ["01_Motor_SSoT/tgd_jev_api.py", "--help"]),
 ("broker_help", T, ["01_Motor_SSoT/tgd_broker.py", "--help"]),
 ("ley9_help", T, ["06_Herramientas_Auditor/tgd_ley9_check.py", "--help"]),
 ("agents_conforme_help", T, ["06_Herramientas_Auditor/tgd_agents_conforme.py", "--help"]),
 ("package_help", T, ["01_Motor_SSoT/tgd_package.py", "--help"]),
 ("sanitize_help", T, ["01_Motor_SSoT/tgd_sanitize.py", "--help"]),
 ("restore_help", T, ["01_Motor_SSoT/tgd_restore.py", "--help"]),
 ("evolve_help", T, ["01_Motor_SSoT/tgd_evolve.py", "--help"]),
 ("memory_help", T, ["01_Motor_SSoT/tgd_memory.py", "--help"]),
 ("memory_compiler_help", T, ["01_Motor_SSoT/tgd_memory_compiler.py", "--help"]),
 ("cierre_help", T, ["06_Herramientas_Auditor/tgd_cierre_sesion.py", "--help"]),
 ("generate_estado_help", T, ["01_Motor_SSoT/tgd_generate_estado.py", "--help"]),
 ("generate_docs_help", T, ["01_Motor_SSoT/tgd_generate_project_docs.py", "--help"]),
 ("scanner_mostrar", T, ["06_Herramientas_Auditor/tgd_scanner_contexto.py", "--mostrar"]),
 ("dict_check", P, ["01_Motor_SSoT/tgd_dict_check.py"]),
 ("tasks_check", P, ["01_Motor_SSoT/tgd_tasks_check.py"]),
 ("audit_verificar", P, ["01_Motor_SSoT/tgd_audit.py", "--verificar"]),
]

res = {}
for slug, cwd, args in CASOS:
    try:
        r = subprocess.run(["python", "-B"] + args, cwd=str(cwd), capture_output=True, text=True,
                           timeout=600, encoding="utf-8", errors="replace")
        out = (r.stdout or "") + (r.stderr or "")
        code = r.returncode
    except Exception as e:
        out = f"{type(e).__name__}: {e}"; code = None
    f = OUT / f"{slug}.txt"
    f.write_text(out, encoding="utf-8")
    res[slug] = {"exit": code, "sha256": hashlib.sha256(out.encode("utf-8")).hexdigest(),
                 "archivo": f"estado/C1_EVIDENCIA/{slug}.txt", "cola": out.strip().splitlines()[-2:] if out.strip() else []}
    print(f"{slug:24s} exit={code} sha={res[slug]['sha256'][:12]}")

(R / "estado" / "C1_EVIDENCIA.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("C1_EVIDENCIA.json escrito:", len(res), "comandos")
