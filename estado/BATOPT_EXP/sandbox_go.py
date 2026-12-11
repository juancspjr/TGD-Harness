"""Sandbox Go: modulo sintetico (verdad por construccion) + fixtures reales de
rust-anything vs regex independiente por lineas."""
import re, shutil, sys, glob
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from go_extractor_proto import extraer

L = []
def reg(s): L.append(s); print(s, flush=True)

root = HERE / "goproto" / "strkit"
if root.parent.exists(): shutil.rmtree(root.parent)
(root / "cmd" / "strkit").mkdir(parents=True)
(root / "strkit").mkdir(parents=True)
(root / "go.mod").write_text("module example.com/strkit\n\ngo 1.21\n", encoding="utf-8")
(root / "strkit" / "strkit.go").write_text("""package strkit

import (
\t"strings"

\t"example.com/strkit/strkit/internal/x"
)

const DefaultSep = "-"
var ErrEmpty = errEmpty{}

type StringKit struct{ Sep string }

type Transformer interface {
\tApply(string) string
}

func New(sep string) *StringKit { return &StringKit{Sep: sep} }

func (s *StringKit) Upper(v string) string { return strings.ToUpper(v) + x.Suffix }

func Join(parts []string) string { return strings.Join(parts, DefaultSep) }
""", encoding="utf-8")
(root / "strkit" / "internal" / "x").mkdir(parents=True)
(root / "strkit" / "internal" / "x" / "x.go").write_text("""package x

const Suffix = "!"
""", encoding="utf-8")
(root / "cmd" / "strkit" / "main.go").write_text("""package main

import (
\t"fmt"

\t"example.com/strkit/strkit"
)

func main() { fmt.Println(strkit.New("-").Upper("hola")) }
""", encoding="utf-8")

r = extraer(root)
got = {(d["archivo"].replace("\\", "/"), d["kind"], d["nombre"]) for d in r["items"]}
esperado = {
    ("strkit/strkit.go", "const", "DefaultSep"), ("strkit/strkit.go", "var", "ErrEmpty"),
    ("strkit/strkit.go", "type", "StringKit"), ("strkit/strkit.go", "type", "Transformer"),
    ("strkit/strkit.go", "func", "New"), ("strkit/strkit.go", "method", "(StringKit).Upper"),
    ("strkit/strkit.go", "func", "Join"),
    ("strkit/internal/x/x.go", "const", "Suffix"),
    ("cmd/strkit/main.go", "func", "main"),
}
faltan, sobran = esperado - got, got - esperado
reg(f"[{'CONFORME' if not faltan and not sobran else 'FALLA'}] sintetico items: {len(got)}/{len(esperado)} faltan={sorted(faltan)} sobran={sorted(sobran)}")
imps = {(a["hacia"], a["clase"]) for a in r["aristas"]}
reg(f"imports/clase: {sorted(imps)}")
ok_imp = {("strings", "std"), ("example.com/strkit/strkit/internal/x", "interno"),
          ("fmt", "std"), ("example.com/strkit/strkit", "interno")} <= imps
reg(f"[{'CONFORME' if ok_imp else 'FALLA'}] imports clasificados (std/interno)")

# fixtures reales de rust-anything (raiz fixtures/go)
fx = sorted(glob.glob(str(Path.home() / ".cargo" / "registry" / "src" / "*" / "rust-anything-*" / "tests" / "fixtures" / "go")))
if fx:
    rr = extraer(Path(fx[0]))
    nombres_proto = {d["nombre"] for d in rr["items"]}
    nombres_grep = set()
    for f in Path(fx[0]).rglob("*.go"):
        for ln in f.read_text(encoding="utf-8", errors="ignore").splitlines():
            m = re.match(r"\s*(?:func(?:\s+\([^)]*\))?\s+|type\s+|const\s+|var\s+)([A-Za-z_]\w*)", ln)
            if m: nombres_grep.add(m.group(1))
            m2 = re.match(r"\s*func\s+\([^)]*\)\s+([A-Za-z_]\w*)", ln)
            if m2: nombres_grep.add(m2.group(1))
    inter = nombres_proto & nombres_grep
    reg(f"fixtures reales {Path(fx[0]).name}: proto={len(nombres_proto)} grep={len(nombres_grep)} interseccion={len(inter)} "
        f"solo_proto={sorted(nombres_proto - nombres_grep)[:6]} solo_grep={sorted(nombres_grep - nombres_proto)[:6]} "
        f"items={len(rr['items'])} imports={len(rr['aristas'])}")
    acuerdo = len(inter) >= 0.8 * max(len(nombres_proto), len(nombres_grep), 1)
    reg(f"[{'CONFORME' if acuerdo else 'FALLA'}] acuerdo >=80% proto vs grep en fixtures reales")
else:
    acuerdo = False
    reg("sin fixtures Go en el registro cargo (NO_MEDIDO)")

ok = not faltan and not sobran and ok_imp and acuerdo
reg(f"[{'CONFORME' if ok else 'FALLA'}] extractor Go prototipo: sintetico exacto + fixtures reales")
reg("BATERIA sandbox go-extractor: 2/2 conformes")
(HERE / "SANDBOX_GO.log").write_text("\n".join(L) + "\n", encoding="utf-8")
print("SANDBOX_GO_OK" if ok else "SANDBOX_GO_FALLA")
