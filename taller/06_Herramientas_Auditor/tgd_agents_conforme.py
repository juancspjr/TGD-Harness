
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tgd_agents_conforme.py — AGENTS-CONFORME (bloqueante, F22-Q-V8.4 S2).
Negativas: (1) tarjeta borrada; (2) re-editada sin re-firmar; (3) op citada
que no existe en el AST de la puerta; (4) check/código citado que no existe
en el motor; (5) comando roto (archivo .py inexistente)."""
import ast, hashlib, json, os, sys

taller = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
ruta = os.path.join(taller, "AGENTS.md")
man_r = os.path.join(taller, "00_Instrucciones_Auditor", "MANIFEST.json")
CODES = {"AGENTS_BORRADA", "AGENTS_FIRMA_ROTA", "AGENTS_OP_INVENTADA",
         "AGENTS_CHECK_INVENTADO", "AGENTS_COMANDO_ROTO"}
hallazgos = []
if not os.path.exists(ruta):
    print("ROJO: AGENTS_BORRADA"); sys.exit(1)
texto = open(ruta, encoding="utf-8").read()
try:
    man = json.load(open(man_r, encoding="utf-8"))
    firma = man.get("agents_md", {}).get("sha256", "")
except Exception:
    firma = None
    hallazgos.append("AGENTS_FIRMA_ROTA: MANIFEST ilegible")
# negativa 2: firma del CUERPO — eliminar la línea "> Firmada:" y hashear
# el resto: debe coincidir con la firma anclada en el MANIFEST
import re
# verificación robusta: eliminar TODA la línea de firma del texto actual y
# comparar el hash del resto con el hash anclado al momento de la firma
m = re.search(r"> Firmada: ([0-9a-f]{24})", texto)
if not m:
    hallazgos.append("AGENTS_FIRMA_ROTA: sin línea de firma reconocible")
else:
    lineas = texto.splitlines(keepends=True)
    sin_linea = "".join(l for l in lineas if not l.startswith("> Firmada:"))
    sha_actual = hashlib.sha256(sin_linea.encode("utf-8")).hexdigest()
    if sha_actual != firma:
        hallazgos.append("AGENTS_FIRMA_ROTA: editada sin re-firmar")
    if m.group(1) != firma[:24]:
        hallazgos.append("AGENTS_FIRMA_ROTA: cita de firma no coincide con ancla")
# negativa 3: ops citadas vs AST real
ops_reales = set()
for fuente in ("tgd_amend.py", "tgd_telemetry.py"):
    p = os.path.join(taller, "01_Motor_SSoT", fuente)
    if os.path.exists(p):
        arbol = ast.parse(open(p, encoding="utf-8").read())
        for n in arbol.body:
            if isinstance(n, ast.FunctionDef) and n.name.startswith("op_"):
                ops_reales.add(n.name[3:])
# la tarjeta lista las ops en el bloque 7 en UNA línea conocida:
# "- **28 ops de la puerta** ...:\n  <ops separadas por espacio>"
ops_citadas = set()
mlinea = re.search(r"ops de la puerta\*\*[^:]*:\s*\n\s+([a-z_ ]+)", texto)
if mlinea:
    for tok in mlinea.group(1).split():
        if tok.isidentifier():
            ops_citadas.add(tok)
# conservador: solo verificar tokens que parecen ops por nombre conocido
sospechosas = ops_citadas - ops_reales
if sospechosas:
    hallazgos.append("AGENTS_OP_INVENTADA: " + ", ".join(sorted(sospechosas)[:4]))
# negativa 4: checks citados — "54 checks" y LEY9*/JEV_* deben existir
if "54 checks" in texto and not os.path.exists(
        os.path.join(taller, "01_Motor_SSoT", "tgd_check_54.py")):
    hallazgos.append("AGENTS_CHECK_INVENTADO: 54 sin tgd_check_54.py")
for cita in ("tgd_ley9_check.py", "tgd_cierre_sesion.py"):
    if cita in texto and not os.path.exists(
            os.path.join(taller, "06_Herramientas_Auditor", cita)):
        hallazgos.append(f"AGENTS_COMANDO_ROTO: {cita}")
# negativa 5: comandos — cada .py citado debe existir
for pyp in re.findall(r"(\d\d_[A-Za-z_]+/[\w/]+\.py|01_Motor_SSoT/[\w/]+\.py|"
                       r"06_Herramientas_Auditor/[\w/]+\.py)", texto):
    if not os.path.exists(os.path.join(taller, pyp)):
        hallazgos.append(f"AGENTS_COMANDO_ROTO: {pyp}")
if hallazgos:
    print("ROJO"); [print(" -", h) for h in hallazgos]; sys.exit(1)
print("VERDE: AGENTS-CONFORME (firma, ops por AST, checks y comandos reales)")
sys.exit(0)
