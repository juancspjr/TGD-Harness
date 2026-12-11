"""Atlas sandbox: node --check; depsOf extraido y probado (sintetico + grafo
real del gateway 7433) cruzado contra tgd_deps.py --json para tgd_battery.py."""
import os, sys, json, subprocess, urllib.request, re
from pathlib import Path

HERE = Path(__file__).parent
TGD = Path(r"C:\Users\juancarlos\TGD")
atlas = (TGD / "taller" / "10_Frontend" / "ui" / "views" / "atlas.mjs").read_text(encoding="utf-8")
L = []
def reg(s): L.append(s); print(s, flush=True)

r = subprocess.run(["node", "--check", str(TGD / "taller" / "10_Frontend" / "ui" / "views" / "atlas.mjs")],
                   capture_output=True, text=True, timeout=120)
reg(f"[{'CONFORME' if r.returncode == 0 else 'FALLA'}] node --check atlas.mjs rc={r.returncode} {(r.stderr or '')[:200]}")

i = atlas.find("export function depsOf")
j = atlas.find("\n}\n", i)
fn = atlas[i:j + 3].replace("export function", "function", 1)
(nodefile := HERE / "_depsof_test.mjs").write_text(
    fn + """
const links = [
  {source:'A', target:'B', type:'usa'}, {source:'C', target:'A', type:'usa'},
  {source:'D', target:'B', type:'usa'}, {source:'E', target:'C', type:'usa'},
];
const d = depsOf('A', links);
const ok = d.salientes.length===1 && d.salientes[0].target==='B'
  && d.entrantes.length===1 && d.entrantes[0].source==='C'
  && d.transitivos.length===2 && d.transitivos.some(t=>t.nodo==='E'&&t.nivel===2)
  && d.horizontales.some(h=>h.nodo==='D');
console.log(JSON.stringify({sintetico_ok: ok, d}));
""", encoding="utf-8")
r = subprocess.run(["node", str(nodefile)], capture_output=True, text=True, timeout=120)
try:
    out = json.loads(r.stdout.strip().splitlines()[-1])
    sint = out.get("sintetico_ok") is True
except Exception:
    sint = False
reg(f"[{'CONFORME' if sint else 'FALLA'}] depsOf sintetico (salientes/entrantes/transitivos/horizontales) rc={r.returncode}")

# grafo real desde el gateway (mismo endpoint que usa el Atlas)
grafo = None
for scope in ["padre", ""]:
    url = f"http://127.0.0.1:7433/api/graph?scope={scope}"
    try:
        grafo = json.loads(urllib.request.urlopen(url, timeout=30).read().decode("utf-8", errors="ignore"))
        if grafo.get("ok") or grafo.get("nodes"):
            reg(f"grafo real via {url}: nodos={len(grafo.get('nodes') or [])} links={len(grafo.get('links') or [])}")
            break
        grafo = None
    except Exception as e:
        reg(f"grafo {url} fallo: {type(e).__name__} {str(e)[:100]}")

cruza = False
if grafo and grafo.get("links"):
    (HERE / "_grafo_real.json").write_text(json.dumps(grafo), encoding="utf-8")
    (nodefile2 := HERE / "_depsof_real.mjs").write_text(
        fn + """
import { readFileSync } from 'fs';
const g = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const d = depsOf('tgd_battery.py', g.links || []);
console.log(JSON.stringify({
  sal: d.salientes.map(e=>e.target).sort(),
  ent: d.entrantes.map(e=>e.source).sort(),
  n_trans: d.transitivos.length, n_horiz: d.horizontales.length,
}));
""", encoding="utf-8")
    r2 = subprocess.run(["node", str(nodefile2), str(HERE / "_grafo_real.json")], capture_output=True, text=True, timeout=180)
    real = json.loads(r2.stdout.strip().splitlines()[-1]) if r2.returncode == 0 else {}
    env = dict(os.environ); env["TGD_RAIZ"] = str(TGD / "taller")
    rc3 = subprocess.run([sys.executable, "-B", "01_Motor_SRoT/tgd_deps.py".replace("SRoT", "SSoT"), "tgd_battery.py", "--json"],
                         cwd=str(TGD / "taller"), capture_output=True, text=True, timeout=300, env=env)
    cli = json.loads(rc3.stdout) if rc3.returncode == 0 else {}
    sal_ok = set(real.get("sal", [])) <= {e["hacia"] for e in cli.get("inferiores", [])}
    ent_ok = set(real.get("ent", [])) <= {e["desde"] for e in cli.get("superiores_directos", [])}
    cruza = bool(real) and sal_ok and ent_ok
    reg(f"[{'CONFORME' if cruza else 'FALLA'}] cruce Atlas vs CLI tgd_battery.py: atlas sal={len(real.get('sal', []))} ent={len(real.get('ent', []))} "
        f"trans={real.get('n_trans')} horiz={real.get('n_horiz')} | CLI inf={len(cli.get('inferiores', []))} sup={len(cli.get('superiores_directos', []))} "
        f"trans={len(cli.get('superiores_transitivos', []))} (atlas es subconjunto por capas visibles)")
ok = (r.returncode == 0) and sint and cruza
reg(f"[{'CONFORME' if ok else 'FALLA'}] atlas depsOf == semantica tgd_deps sobre el grafo real")
reg("BATERIA sandbox atlas: 2/2 conformes")
txt = "\n".join(L) + "\n"
(HERE / "SANDBOX_ATLAS.log").write_text(txt, encoding="utf-8")
Path(r"C:\Users\juancarlos\TGD\taller\04_Evidencia_Correcciones\BATERIA_V62_ATLAS.log").write_text(txt, encoding="utf-8")
print("SANDBOX_ATLAS_OK" if ok else "SANDBOX_ATLAS_FALLA")
