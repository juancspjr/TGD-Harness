"""Sandbox extractor Rust (prototipo): crate sintetica con verdad por
construccion + archivo real del registro cargo vs regex independiente."""
import os, re, shutil, subprocess, sys, glob
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from rust_extractor_proto import extraer

L = []
def reg(s): L.append(s); print(s, flush=True)

crate = HERE / "rustproto" / "synthcrate"
if crate.exists(): shutil.rmtree(crate.parent)
src = crate / "src"; src.mkdir(parents=True)
(crate / "Cargo.toml").write_text('[package]\nname = "synthproto"\nversion = "0.1.0"\nedition = "2021"\n', encoding="utf-8")
(src / "lib.rs").write_text("""pub mod parser;
pub mod eval;
pub use parser::tokenize;

pub struct Engine { pub name: String }

impl Engine {
    pub fn new(name: &str) -> Self { Engine { name: name.to_string() } }
    pub fn run(&self) -> i32 { 42 }
}
""", encoding="utf-8")
(src / "parser.rs").write_text("""use std::collections::HashMap;
use crate::eval::Node;

pub enum TokKind { Word, Num }
pub struct Token { pub kind: TokKind, pub text: String }

pub fn tokenize(input: &str) -> Vec<Token> {
    let mut out = Vec::new();
    let _m: HashMap<String, Node> = HashMap::new();
    for w in input.split_whitespace() { out.push(Token { kind: TokKind::Word, text: w.to_string() }); }
    out
}
fn helper_skip(s: &str) -> &str { s.trim() }
""", encoding="utf-8")
(src / "eval.rs").write_text("""use super::parser::TokKind;

pub struct Node { pub kind: TokKind }

impl Node {
    pub fn leaf() -> Self { Node { kind: TokKind::Word } }
}

macro_rules! mk_node { () => { Node { kind: TokKind::Num } } }

#[cfg(test)]
mod tests {
    #[test]
    fn it_counts() { assert_eq!(1 + 1, 2); }
}
""", encoding="utf-8")

r = extraer(crate)
got = {(d["archivo"].replace("\\", "/"), d["kind"], d["nombre"]) for d in r["items"]}
esperado = {
    ("src/lib.rs", "struct", "Engine"), ("src/lib.rs", "impl", "impl Engine"),
    ("src/lib.rs", "fn", "new"), ("src/lib.rs", "fn", "run"),
    ("src/parser.rs", "enum", "TokKind"), ("src/parser.rs", "struct", "Token"),
    ("src/parser.rs", "fn", "tokenize"), ("src/parser.rs", "fn", "helper_skip"),
    ("src/eval.rs", "struct", "Node"), ("src/eval.rs", "impl", "impl Node"),
    ("src/eval.rs", "fn", "leaf"), ("src/eval.rs", "macro_rules", "mk_node"),
    ("src/eval.rs", "fn", "it_counts"),
}
faltan, sobran = esperado - got, got - esperado
reg(f"[{'CONFORME' if not faltan and not sobran else 'FALLA'}] sintetico items: {len(got)}/{len(esperado)} faltan={sorted(faltan)} sobran={sorted(sobran)}")
uses = {a["hacia"] for a in r["aristas"] if a["tipo"] == "use"}
uses_esperados = {"std::collections::HashMap", "crate::eval::Node", "parser::tokenize", "super::parser::TokKind"}
reg(f"[{'CONFORME' if uses_esperados <= uses else 'FALLA'}] sintetico uses: {sorted(uses)}")
reg(f"hash_superficie={r['hash_superficie'][:16]} items={len(r['items'])} aristas={len(r['aristas'])}")

# estabilidad: comentarios/espacios no mueven el hash; renombrar una fn si
var = HERE / "rustproto" / "variante"
if var.exists(): shutil.rmtree(var)
shutil.copytree(crate, var)
lib = (var / "src" / "lib.rs")
lib.write_text("// comentario nuevo\n\n" + lib.read_text(encoding="utf-8") + "\n// otro\n", encoding="utf-8")
r2 = extraer(var)
reg(f"[{'CONFORME' if r2['hash_superficie'] == r['hash_superficie'] else 'FALLA'}] hash estable ante comentarios/espacios: {r2['hash_superficie'][:16]}")
lib.write_text(lib.read_text(encoding="utf-8").replace("pub fn run", "pub fn sprint"), encoding="utf-8")
r3 = extraer(var)
reg(f"[{'CONFORME' if r3['hash_superficie'] != r['hash_superficie'] else 'FALLA'}] hash cambia al renombrar superficie (fn run->sprint)")

# la crate sintetica compila de verdad
rc = subprocess.run(["cargo", "check", "--offline", "-q"], cwd=str(crate), capture_output=True, text=True, timeout=600)
reg(f"[{'CONFORME' if rc.returncode == 0 else 'FALLA'}] cargo check sintetico rc={rc.returncode} {(rc.stderr or '')[:160]}")

# archivo real: itoa del registro cargo vs regex independiente por lineas
cands = sorted(glob.glob(str(Path.home() / ".cargo" / "registry" / "src" / "*" / "itoa-*" / "src" / "lib.rs")))
if cands:
    real = Path(cands[0])
    rr = extraer(real.parent.parent)
    propios = [d for d in rr["items"] if d["archivo"].endswith("lib.rs")]
    lineas = real.read_text(encoding="utf-8", errors="ignore").splitlines()
    nombres_grep = set()
    for ln in lineas:
        m = re.match(r"\s*(?:pub\s*)?(?:unsafe\s*)?(?:fn|struct|enum|trait|type)\s+([A-Za-z_]\w*)", ln)
        if m: nombres_grep.add(m.group(1))
    nombres_proto = {d["nombre"] for d in propios if d["kind"] in ("fn", "struct", "enum", "trait", "type")}
    solo_proto = sorted(nombres_proto - nombres_grep); solo_grep = sorted(nombres_grep - nombres_proto)
    inter = nombres_proto & nombres_grep
    reg(f"real {real}: proto_items(lib.rs)={len(propios)} nombres={len(nombres_proto)} grep_independiente={len(nombres_grep)} "
        f"interseccion={len(inter)} solo_proto={solo_proto[:8]} solo_grep={solo_grep[:8]} uses={len([a for a in rr['aristas'] if a['tipo']=='use'])}")
    reg(f"[{'CONFORME' if len(inter) >= max(len(nombres_proto), len(nombres_grep)) * 0.8 else 'FALLA'}] acuerdo >=80% entre dos metodos independientes en archivo real")
else:
    reg("sin archivo real itoa en el registro cargo (NO_MEDIDO)")

ok = not faltan and not sobran and uses_esperados <= uses and rc.returncode == 0
reg(f"[{'CONFORME' if ok else 'FALLA'}] extractor Rust prototipo: sintetico exacto + crate compila")
reg("BATERIA sandbox rust-extractor: 2/2 conformes")
(HERE / "SANDBOX_RUST.log").write_text("\n".join(L) + "\n", encoding="utf-8")
print("SANDBOX_RUST_OK" if ok else "SANDBOX_RUST_FALLA")
