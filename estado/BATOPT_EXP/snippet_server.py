"""Servidor de snippets persistente (prototipo S7): lee JSONL {id, codigo, cwd}
de stdin, ejecuta en ESTE proceso (imports de la copia persisten entre
snippets de la misma prueba) y responde JSONL {id, rc, out} por stdout.
Excepcion -> rc=1 con traceback; SystemExit -> su codigo. Si un snippet mata
el proceso (os._exit), el padre lo detecta por EOF y respawn-a (fail-closed).
"""
import sys, os, json, io, traceback, contextlib

def main():
    for linea in sys.stdin:
        linea = linea.strip()
        if not linea:
            continue
        try:
            req = json.loads(linea)
        except Exception:
            continue
        rid, codigo, cwd = req.get("id"), req.get("codigo", ""), req.get("cwd") or "."
        os.chdir(cwd)
        motor = os.path.join(cwd, "01_Motor_SSoT")
        if motor not in sys.path:
            sys.path.insert(0, motor)
        salida = io.StringIO(); errores = io.StringIO()
        rc = 0
        try:
            with contextlib.redirect_stdout(salida), contextlib.redirect_stderr(errores):
                exec(compile(codigo, "<snippet>", "exec"), {"__name__": "__main__", "__file__": "<snippet>"})
        except SystemExit as e:
            rc = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
            if e.code not in (None, 0) and not isinstance(e.code, int):
                errores.write(str(e.code) + "\n")
        except BaseException:
            rc = 1
            errores.write(traceback.format_exc())
        resp = {"id": rid, "rc": rc, "out": salida.getvalue() + errores.getvalue()}
        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()

if __name__ == "__main__":
    main()
