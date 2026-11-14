#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# tgd_unificar_vistas.py — F22-Q-V8.3 (B-1, pliego §3.4).
# Unifica TODAS las vistas en un solo archivo con detección de mojibake:
# reemplaza la unión manual por PowerShell que destruye lo que unifica
# (Get-Content sin -Encoding UTF8 lee cp1252 → Set-Content UTF8 → doble
# codificación: cÃ³digo, â†', Â·). Esta función NO puede propagar la
# corrupción: un byte inválido aborta (errors='strict'), un mojibake
# conocido es defecto nombrado VISTAS_MOJIBAKE con archivo y línea.
# Vive en 06_Herramientas_Auditor/ (observador, precedente #338/339).
# Autoriza: ADR-053 · N-7 del pliego. argparse obligatorio (lección CAL).
import argparse
import hashlib
import json
import sys
from pathlib import Path, PurePath

# Las firmas de mojibake que produce la doble codificación UTF-8→cp1252→UTF-8
FIRMAS_MOJIBAKE = ("Ã", "â†", "Â·", "Ã³", "Ã­", "ã€", "â€")

EXIT_OK = 0
EXIT_MOJIBAKE = 1
EXIT_NO_VERIFICADO = 2


def canon(p) -> str:
    """IDENTIDAD: POSIX puro (misma frontera del motor, ADR-068)."""
    return PurePath(str(p).replace("\\", "/")).as_posix()


def descubrir_raiz(inicio=None):
    """Sube buscando marcadores del taller (pliego §3.3)."""
    p = Path(inicio or __file__).resolve()
    for c in [p, *p.parents]:
        if (c / "02_Base_Datos" / "tgd_core.db").exists():
            return c
    return None


def _linea_de(texto: str, idx: int) -> int:
    return texto.count("\n", 0, idx) + 1


def unificar(raiz: Path, salida: Path, verificar: bool = False):
    """Devuelve (exit, informe). Recorre .md/.mmd recursivo y determinista."""
    vistas = raiz / "03_Documentacion_Vistas"
    if not vistas.is_dir():
        return EXIT_NO_VERIFICADO, {
            "error": "NO_VERIFICADO: 03_Documentacion_Vistas no hallado",
            "rutas_busadas": [str(vistas), str(raiz)],
        }
    propios = {canon(Path(__file__).name)}  # nunca a sí mismo
    archivos, defectos = [], []
    for ext in (".md", ".mmd"):
        for p in sorted(vistas.rglob(f"*{ext}"),
                        key=lambda x: canon(x.relative_to(raiz))):
            rel = canon(p.relative_to(raiz))
            if rel in propios:
                continue
            try:
                texto = p.read_text(encoding="utf-8", errors="strict")
            except UnicodeDecodeError as e:
                defectos.append({"archivo": rel, "defecto": "BYTE_INVALIDO",
                                 "detalle": f"byte {e.start}: {e.reason}"})
                continue
            except FileNotFoundError:
                defectos.append({"archivo": rel, "defecto": "AUSENTE"})
                continue
            for firma in FIRMAS_MOJIBAKE:
                i = texto.find(firma)
                if i >= 0:
                    defectos.append({"archivo": rel, "defecto": "VISTAS_MOJIBAKE",
                                     "linea": _linea_de(texto, i),
                                     "firma": firma})
                    break
            archivos.append((rel, texto))
    if defectos:
        return EXIT_MOJIBAKE, {"defectos": defectos, "n_archivos": len(archivos)}

    cuerpo = []
    for rel, texto in archivos:
        cuerpo.append(f"# Archivo: {rel}")
        cuerpo.append("")
        cuerpo.append(texto.rstrip("\n"))
        cuerpo.append("")
        cuerpo.append("---")
        cuerpo.append("")
    contenido = "\n".join(cuerpo)
    sha = hashlib.sha256(contenido.encode("utf-8")).hexdigest()
    informe = {
        "n_archivos": len(archivos),
        "sha256": sha,
        "indice": {rel: hashlib.sha256(t.encode("utf-8")).hexdigest()
                   for rel, t in archivos},
        "orden": "sorted() por ruta relativa canónica POSIX",
        "encoding": "utf-8 strict · newline=\\n · sin BOM",
    }
    if not verificar:
        salida.parent.mkdir(parents=True, exist_ok=True)
        with open(salida, "w", encoding="utf-8", newline="\n") as f:
            f.write(contenido)
        informe["salida"] = canon(salida)
        informe["bytes"] = len(contenido.encode("utf-8"))
    return EXIT_OK, informe


def main():
    ap = argparse.ArgumentParser(
        description="Unifica las vistas en un archivo, con detección de mojibake")
    ap.add_argument("--raiz", help="raíz del taller (default: descubierta)")
    ap.add_argument("--salida", default=None, help="archivo de salida")
    ap.add_argument("--json", action="store_true", help="emite el informe JSON")
    ap.add_argument("--verificar", action="store_true",
                    help="solo chequea, no escribe")
    args = ap.parse_args()
    raiz = Path(args.raiz) if args.raiz else descubrir_raiz()
    if raiz is None:
        if args.json:
            print(json.dumps({"exit": EXIT_NO_VERIFICADO,
                              "error": "raíz no descubierta"}, ensure_ascii=False))
        print("NO_VERIFICADO: raíz del taller no hallada (buscó desde "
              f"{Path(__file__).resolve()})", file=sys.stderr)
        return EXIT_NO_VERIFICADO
    salida = Path(args.salida) if args.salida else raiz / "vistas_unificadas.md"
    code, informe = unificar(raiz, salida, args.verificar)
    if args.json:
        print(json.dumps({"exit": code, **informe}, ensure_ascii=False, indent=1))
    else:
        if code == EXIT_OK:
            print(f"[VISTAS-UNIFICADAS] {informe['n_archivos']} archivos · "
                  f"sha256 {informe['sha256'][:16]}… · "
                  + ("verificación" if args.verificar else f"escrito {informe.get('salida', '')}"))
        else:
            print(json.dumps(informe, ensure_ascii=False, indent=1), file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
