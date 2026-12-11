"""S7 prototipo: corre P01/P06/P09 con correr() despachando snippets -c a un
servidor persistente por prueba (copia). Compara con E0 pristine:
P01 ok pared18.4 (copia7.6 sub9.6/3) | P06 ok 6.7 (4.2/1.6/2) | P09 ok 5.4 (3.1/1.5/1)."""
import os, sys, json, subprocess, shutil, time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
os.environ.setdefault("TGD_RAIZ", r"C:\Users\juancarlos\TGD\taller")
import tgd_battery as B

class Servidor:
    def __init__(self):
        self.proc = None; self.n = 0; self.respawns = 0
    def _start(self):
        self.proc = subprocess.Popen([sys.executable, "-B", str(HERE / "snippet_server.py")],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    def correr_snippet(self, codigo, cwd):
        for intento in range(2):
            if self.proc is None or self.proc.poll() is not None:
                if self.proc is not None:
                    self.respawns += 1
                self._start()
            self.n += 1
            req = {"id": self.n, "codigo": codigo, "cwd": cwd}
            try:
                self.proc.stdin.write(json.dumps(req) + "\n"); self.proc.stdin.flush()
                linea = self.proc.stdout.readline()
            except (BrokenPipeError, ValueError):
                linea = ""
            if linea:
                r = json.loads(linea)
                return r["rc"], r["out"]
            self.proc = None  # servidor murio ejecutando (os._exit): respawn y fail-closed
        return -99, "SNIPPET_SERVER_MURIO (fail-closed)"
    def close(self):
        if self.proc:
            try: self.proc.stdin.close(); self.proc.terminate()
            except Exception: pass
            self.proc = None

orig_correr = B.correr
srv = Servidor()
def correr_persistente(cmd, cwd=None):
    if len(cmd) >= 3 and cmd[1] == "-c":
        return srv.correr_snippet(cmd[2], cwd or B.RAIZ)
    return orig_correr(cmd, cwd=cwd) if cwd is not None else orig_correr(cmd)

L = ["S7 prototipo snippet persistente (por prueba, en copia):"]
PR = {p: f for p, _d, f in B.PRUEBAS}
tmp, copia = B._copia()
os.chdir(copia)
B.correr = correr_persistente
ok_todo = True
for pid in ["P01", "P06", "P09"]:
    srv.n = 0; srv.respawns = 0
    if srv.proc: srv.close()
    t0 = time.time()
    try:
        ok, det = PR[pid]()
        err = ""
    except Exception as e:
        ok, err = False, f"{type(e).__name__}: {e}"
    wall = round(time.time() - t0, 1)
    srv.close()
    ok_todo = ok_todo and bool(ok)
    L.append(f"[{'CONFORME' if ok else 'FALLA'}] {pid} persistente: ok={ok} pared={wall}s snippets_servidos={srv.n} respawns={srv.respawns} err={err[:100]}")
    L.append(f"  detalle: {str(det)[:220]}")
L.append(f"[{'CONFORME' if ok_todo else 'FALLA'}] veredictos persistentes == E0 (P01/P06/P09 ok=True) solo si las 3 lineas de arriba son ok=True")
(HERE / "SANDBOX_S7.log").write_text("\n".join(L) + "\n", encoding="utf-8")
for s in L: print(s)
shutil.rmtree(tmp, ignore_errors=True)
print("EXP7_OK" if ok_todo else "EXP7_FALLA")
